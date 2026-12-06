#!/usr/bin/env bash
# brun.sh: one browser at a time on the build machine, by ticket.
# (A3, 2026-12-06. Design: K02's ticket. First version: WP08, kept beside this one as brun-old.sh.)
#
#   brun.sh <ID> <command...>             one browser run for agent <ID>. Stops at the first failing test.
#   brun.sh --all <ID> <command...>       the same, but the tests run to the end (the whole picture).
#   brun.sh --failed <ID> [<command...>]  only the tests that failed in <ID>'s last red run (same command, same folder).
#   brun.sh --hold <ID> <command...>      one ticket for a script whose browser steps call brun.sh themselves (gate.sh A).
#   brun.sh --gate <ID> <command...>      integrators: one ticket for a whole gate. Gates go in front of builders.
#   brun.sh --status                      who has the slot, who waits, how long a new ask should wait.
#   brun.sh --budget <ID>                 runs used and left for <ID>.
#
# The rule: a number is issued once, under a short lock, in the order of asking. The ask is written to
# locks/tickets.tsv before any wait, with the wait it was told. Each ticket is a file its owner keeps locked until it
# exits; if the owner dies the kernel drops the lock, so there is no stale ticket to clear. A waiter sleeps on the
# ticket in front of it: no polling, nobody overtakes.
#   Order     gates first while locks/GATES-FIRST exists (the coordinator's working rule), then strict ticket order.
#             Remove that file and gates wait their turn like everyone (K02's plain design).
#   Outside   the lock locks/browser.lock is still what shuts a second browser out. A gate that takes that lock
#             itself (the push holder's gate2.sh), the old GATE marker, and runs asked before this script was
#             installed all stay in front: a ticket takes the lock only when nobody else is waiting on it.
#   Frugal    PYTEST_ADDOPTS gets -x unless --all (or BRUN_ALL=1). Gates decide for themselves.
#   Ahead     the command runs at niceness -10 with timeout 600: the one browser goes ahead of other work on the machine.
#   Budget    three runs per <ID>, today's runs through the old script included (locks/budget holds another number;
#             locks/budget.from a time before which runs are not counted). A further run needs a grant from the
#             coordinator: a file <root>/grants/<ID>, one line per extra run saying who granted it and why
#             (a line that starts with a number grants that many). Refused asks exit 75 and are logged too.
#   Logs      <root>/<ID>/runs/<UTC of asking>-<pid>.log as before; locks/browser-runs.tsv as before;
#             locks/tickets.tsv (every ask) and locks/ticket-runs.tsv (every run: asked, granted, ended, told, waited).
# Exit code: the command's. 124 = timeout = failure, not a retry. 75 = no ticket (budget). 2 = usage.
set -u
B=${BRUN_ROOT:-/tmp/vk/build}; L=${BRUN_LOCKS:-$B/locks}; T=$L/tickets; BIN=${BRUN_BIN:-$B/bin}; GR=${BRUN_GRANTS:-$B/grants}
SETTLE=${BRUN_SETTLE:-2}
usage() { sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; }
now() { date -u +%FT%TZ; }
say() { echo "brun: $*" >&2; }
mmss() { printf '%d:%02d' $(( $1 / 60 )) $(( $1 % 60 )); }
tickets() { ls "$T" 2>/dev/null | grep -E '^[0-9]+$' | sort -n; }
gates_first() { [ -e "$L/GATES-FIRST" ]; }
live() { # live <n>: ticket n is held by a living process
  local fd; { exec {fd}<"$T/$1"; } 2>/dev/null || return 1
  if flock -n "$fd" 2>/dev/null; then exec {fd}<&-; return 1; fi
  exec {fd}<&-; return 0
}
ppid_of() { local s; PP=0; { read -r s < "/proc/$1/stat"; } 2>/dev/null || return 1; s=${s##*) }; set -- $s; PP=${2:-0}; }   # sets PP
descends_from() { # is <pid> me or one of the processes that started me?
  local p=$$ i; [ "${1:-0}" -gt 1 ] 2>/dev/null || return 1
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30; do
    [ "$p" = "$1" ] && return 0; ppid_of "$p" || return 1; p=$PP; [ "$p" -gt 1 ] || return 1
  done; return 1
}
LKEY=""
lock_users() { # "H <pid>" for the holder of the browser lock, "W <pid>" for each process blocked on it
  local a
  if [ -z "$LKEY" ]; then a=$(stat -c '%Hd %Ld %i' "$L/browser.lock" 2>/dev/null) || return 0; set -- $a; LKEY=$(printf '%02x:%02x:%s' "$1" "$2" "$3"); fi
  awk -v k="$LKEY" '/FLOCK/ { for (i = 2; i <= NF; i++) if ($i == k) print ($0 ~ /->/ ? "W" : "H"), $(i - 1) }' /proc/locks 2>/dev/null
}
declare -A WKIND=() WWHAT=()
outside_waiters() { # processes blocked on the browser lock that are not steps of a live ticket: "<pid>\t<what>"
  local p t e envs args
  for p in $(lock_users | awk '$1 == "W" {print $2}'); do
    if [ -z "${WKIND[$p]:-}" ]; then
      t=""; envs=(); { mapfile -d '' -t envs < "/proc/$p/environ"; } 2>/dev/null
      for e in "${envs[@]}"; do case "$e" in BRUN_TICKET=*) t=${e#BRUN_TICKET=};; esac; done
      if [[ $t =~ ^[0-9]+$ ]] && live "$t"; then WKIND[$p]=in
      else WKIND[$p]=out; args=(); ppid_of "$p"; { mapfile -d '' -t args < "/proc/$PP/cmdline"; } 2>/dev/null; WWHAT[$p]="${args[*]:-unknown}"; fi
    fi
    [ "${WKIND[$p]}" = out ] && printf '%s\t%s\n' "$p" "${WWHAT[$p]}"
  done
}
GATEPROC=${BRUN_GATEPROC:-'^(timeout [0-9]+ )?(/usr/bin/|/bin/)?(bash |sh )?([^ ]*/)?gate[^ /]*\.sh( |$)'}; GRACE=${BRUN_GATE_GRACE:-20}
legacy_gate() { # prints the old GATE marker and returns 0 while a gate outside the tickets holds it
  local g age nowS seen; g=$(cat "$L/GATE" 2>/dev/null) || return 1
  if [[ $g =~ ticket\ ([0-9]+) ]]; then return 1; fi                    # a gate with a ticket: the tickets handle it
  if [[ $g =~ pid\ ([0-9]+) ]]; then kill -0 "${BASH_REMATCH[1]}" 2>/dev/null || return 1    # its writer is gone
  else
    # No pid to check (gate2.sh). A gate killed by its timeout leaves such a marker behind, so it counts only while its
    # gate shows a sign of life: a gate script running, or the lock held or waited on. $GRACE s after the last sign
    # (any waiter's sighting, kept in locks/gate.seen) it is ignored; so is any marker older than 90 minutes.
    nowS=$(date +%s); age=$(( nowS - $(stat -c %Y "$L/GATE" 2>/dev/null || echo 0) )); [ "$age" -gt 5400 ] && return 1
    if pgrep -f "$GATEPROC" > /dev/null 2>&1 || [ -n "$(lock_users)" ]; then echo "$nowS" > "$L/gate.seen" 2>/dev/null
    else seen=$(cat "$L/gate.seen" 2>/dev/null); [[ ${seen:-} =~ ^[0-9]+$ ]] || seen=0
      [ $(( nowS - seen )) -gt "$GRACE" ] && [ "$age" -gt "$GRACE" ] && return 1; fi
  fi
  echo "${g:-no text}"; return 0
}
grants_for() { awk '/^[ \t]*(#|$)/ {next} { if ($1 ~ /^[0-9]+$/) s += $1; else s += 1 } END { print s + 0 }' "$GR/$1" 2>/dev/null || echo 0; }
used_for() { # budgeted runs of <id>: through the old script (its log, less the rows the ticket script wrote there itself),
  local id=$1 from a c=0 k cl tid   # with a ticket, and tickets alive now. A run asked through the old script counts whenever it ended.
  from=$(cat "$L/budget.from" 2>/dev/null)
  a=$(awk -F'\t' -v id="$id" -v from="$from" '
        FILENAME ~ /ticket-runs/ { if (NF >= 13 && $4 >= from && ($5 == id || $5 == "gate-" id)) { if ($11 ~ /^run/) own++; if ($8 == "B" && $5 == id) tick++ } next }
        NF >= 5 && $1 >= from && ($2 == id || $2 == "gate-" id) { all++ }
        END { o = all - own; if (o < 0) o = 0; print o + tick }' "$L/browser-runs.tsv" "$L/ticket-runs.tsv" 2>/dev/null)
  for k in $(tickets); do
    [ "$k" = "${n:-}" ] && continue
    IFS=$'\t' read -r cl tid _ < "$T/$k" 2>/dev/null || continue
    [ "$cl" = B ] && [ "$tid" = "$id" ] && live "$k" && c=$((c + 1))
  done
  echo $(( ${a:-0} + c ))
}
fronts() { # what is in front of ticket $n of class $CLASS: "F\t<id>\t<seconds running or -1>\t<class>\t<command>"
  local k cl id pid aiso aep st since mode hpp cmd nowS running=0 h hid hsince hcmd p what
  nowS=$(date +%s)
  for k in $(tickets); do
    [ "$k" = "${n:-}" ] && continue
    live "$k" || continue
    IFS=$'\t' read -r cl id pid aiso aep st since mode hpp cmd < "$T/$k" 2>/dev/null || continue
    [ "$st" = running ] && running=1
    if [ "${CLASS:-B}" = G ] && gates_first; then
      if [ "$cl" = G ] && [ "$k" -lt "${n:-999999999}" ]; then :; elif [ "$st" = running ]; then :; else continue; fi
    elif [ "$cl" = G ] && gates_first; then :
    elif [ "$k" -lt "${n:-999999999}" ]; then :
    else continue; fi
    if [ "$st" = running ]; then printf 'F\t%s\t%s\t%s\t%s\n' "$id" $(( nowS - since )) "$cl" "$cmd"
    else printf 'F\t%s\t-1\t%s\t%s\n' "$id" "$cl" "$cmd"; fi
  done
  # outside the tickets: a holder (a gate's own lock, or a run asked before the tickets) and whoever waits on the lock
  if [ $running = 0 ] && lock_users | grep -q '^H'; then
    h=$(cat "$L/browser.holder" 2>/dev/null)
    if [[ $h =~ ^([^ ]+)\ .*since\ ([0-9:]+)Z ]]; then
      hid=${BASH_REMATCH[1]}; hsince=$(date -u -d "today ${BASH_REMATCH[2]}" +%s 2>/dev/null || echo "$nowS"); hcmd=${h#*cmd: }
      printf 'F\t%s\t%s\tX\t%s\n' "$hid" $(( nowS - hsince > 0 ? nowS - hsince : 0 )) "$hcmd"
    else printf 'F\toutside\t0\tX\t\n'; fi
  fi
  while IFS=$'\t' read -r p what; do
    [ -n "$p" ] || continue
    if [[ $what =~ brun[0-9a-z-]*\.sh\ ([^ ]+)\ (.*) ]]; then printf 'F\t%s\t-1\tX\t%s\n' "${BASH_REMATCH[1]}" "${BASH_REMATCH[2]% }"
    else printf 'F\toutside\t-1\tX\t\n'; fi
  done < <(outside_waiters)
}
estimate() { # stdin: fronts. prints "<seconds>\t<count>\t<names>": each at its last run length, else the usual (mean) run
  awk -F'\t' '
    $1 == "F" { nf++; fid[nf] = $2; fel[nf] = $3 + 0; fcl[nf] = $4; fcmd[nf] = $5; next }
    $1 ~ /^[0-9]+$/ { if (NF < 13 || $8 == "S") next; last[$5 SUBSEP $13] = $7 + 0; lid[$5] = $7 + 0; next }
    NF >= 5 { last[$2 SUBSEP $5] = $4 + 0; lid[$2] = $4 + 0; hist[++nh] = $4 + 0 }
    END {
      m = 0; sum = 0; lo = nh > 40 ? nh - 39 : 1; for (i = lo; i <= nh; i++) { sum += hist[i]; m++ }
      usual = m ? sum / m : 60                                # the mean of the last 40 runs: waits add up, so the mean, not the median
      for (i = 1; i <= nf; i++) {
        k = fid[i] SUBSEP fcmd[i]
        e = (k in last) ? last[k] : ((fid[i] in lid) ? lid[fid[i]] : (fcl[i] == "G" ? 540 : usual))
        if (fel[i] >= 0) { r = e - fel[i]; if (r < e / 5) r = e / 5; if (r < 1) r = 1; e = r }
        tot += e; names = names (names == "" ? "" : ", ") fid[i] (fcl[i] == "G" ? " (gate)" : "") (fel[i] >= 0 ? " (running)" : "")
      }
      printf "%d\t%d\t%s\n", tot, nf, names
    }' - "$L/browser-runs.tsv" "$L/ticket-runs.tsv" 2>/dev/null
}
status() {
  local k cl id pid aiso aep st since mode hpp cmd nowS e told cnt names g
  nowS=$(date +%s); mkdir -p "$T"; touch "$L/browser-runs.tsv" "$L/ticket-runs.tsv" 2>/dev/null
  echo "browser slot at $(now)  (gates first: $(gates_first && echo yes || echo no); budget $BUDGET runs an id)"
  for k in $(tickets); do
    live "$k" || continue
    IFS=$'\t' read -r cl id pid aiso aep st since mode hpp cmd < "$T/$k" 2>/dev/null || continue
    if [ "$st" = running ]; then echo "  ticket $k  $id  $( [ "$cl" = G ] && echo 'GATE ' )running $(mmss $(( nowS - since )))  (asked $aiso)  $cmd"
    else echo "  ticket $k  $id  $( [ "$cl" = G ] && echo 'GATE ' )waiting $(mmss $(( nowS - aep )))  (asked $aiso)  $cmd"; fi
  done
  g=$(legacy_gate) && echo "  a gate outside the tickets holds the old marker: $g"
  echo "  lock: $(cat "$L/browser.holder" 2>/dev/null | cut -c1-160)"
  outside_waiters | while IFS=$'\t' read -r k cmd; do echo "  waiting on the lock outside the tickets: pid $k  ${cmd:0:140}"; done
  n=""; CLASS=B; e=$(fronts | estimate); IFS=$'\t' read -r told cnt names <<< "$e"
  echo "  a builder who asks now: ${cnt:-0} in front, expected wait about $(mmss "${told:-0}")"
}

mkdir -p "$T" 2>/dev/null
BUDGET=$(cat "$L/budget" 2>/dev/null); [[ ${BUDGET:-} =~ ^[0-9]+$ ]] || BUDGET=3
ALL=${BRUN_ALL:-0}; FAILED=0; MODE=run; CLASS=B
while [ $# -gt 0 ]; do case "$1" in
  --all) ALL=1; shift;;
  --failed) FAILED=1; shift;;
  --hold) MODE=hold; shift;;
  --gate) MODE=hold; CLASS=G; shift;;
  --status) status; exit 0;;
  --budget) [ $# -ge 2 ] || { usage >&2; exit 2; }
     u=$(used_for "$2"); x=$(grants_for "$2")
     echo "$2: $u browser runs used; budget $BUDGET plus $x granted ($GR/$2); $(( BUDGET + x - u > 0 ? BUDGET + x - u : 0 )) left"; exit 0;;
  -h|--help) usage; exit 0;;
  --) shift; break;;
  -*) say "unknown option $1"; usage >&2; exit 2;;
  *) break;;
esac; done
if [ $# -lt 1 ] || { [ $# -lt 2 ] && [ $FAILED = 0 ]; }; then usage >&2; exit 2; fi
PKG=$1; shift
[[ $PKG =~ ^[A-Za-z0-9][A-Za-z0-9_.-]{0,39}$ ]] || { say "bad id '$PKG'"; exit 2; }
mkdir -p "$B/$PKG/runs"
touch "$L/browser-runs.tsv" "$L/ticket-runs.tsv" "$L/tickets.tsv" 2>/dev/null

# --failed: the tests named FAILED or ERROR in the last red log of this id
ONLY=""
if [ $FAILED = 1 ]; then
  red=""
  for f in $(ls -t "$B/$PKG/runs"/*.log 2>/dev/null); do
    x=$(grep -a '^# exit=' "$f" | tail -1); [ -n "$x" ] || continue
    [ "$x" != "${x#\# exit=0 }" ] && continue
    red=$f; break
  done
  [ -n "$red" ] || { say "$PKG has no red run on record under $B/$PKG/runs; nothing to rerun. No run was used."; exit 2; }
  ONLY=$B/$PKG/runs/.only.$$
  grep -aE '^(FAILED|ERROR) [^ ]+::' "$red" | sed -E 's/^(FAILED|ERROR) //; s/ - .*$//' | sort -u > "$ONLY"
  if [ ! -s "$ONLY" ]; then
    rm -f "$ONLY"; say "the last red run of $PKG ($red) names no failed test (a timeout, a crash, or not pytest). Run the whole command again. No run was used."; exit 2
  fi
  if [ $# -eq 0 ]; then
    argv=$(grep -a -m1 '^# argv: ' "$red" | sed 's/^# argv: //'); cwd=$(sed -n '1s/.* cwd=//p' "$red")
    [ -n "$argv" ] && [ -d "$cwd" ] || { rm -f "$ONLY"; say "the last red run of $PKG was logged without its exact command; give it again: brun.sh --failed $PKG <command>. No run was used."; exit 2; }
    cd "$cwd" || exit 2; eval "set -- $argv"
  fi
  say "rerunning only what failed in $red: $(wc -l < "$ONLY") test(s)"
fi
CMDS=$(printf '%s ' "$@" | tr '\t\n' '  '); CMDS=${CMDS% }
ARGV=$(printf '%q ' "$@")
LOG=$B/$PKG/runs/$(date -u +%Y%m%dT%H%M%SZ)-$$.log

# a step inside a held ticket (a gate's or gate.sh A's), or of a gate started by the old gate.sh: no ticket of its own
NEST=0; HCLASS=B
if [ -n "${BRUN_TICKET:-}" ]; then
  if [[ $BRUN_TICKET =~ ^[0-9]+$ ]] && live "$BRUN_TICKET"; then
    IFS=$'\t' read -r hcl _ hpid _ _ _ _ _ hpp _ < "$T/$BRUN_TICKET" 2>/dev/null
    if descends_from "${hpid:-0}" || descends_from "${hpp:-0}"; then NEST=1; HCLASS=${hcl:-B}; fi
  fi
  [ $NEST = 0 ] && say "BRUN_TICKET=$BRUN_TICKET is not a live ticket of a process that started this one; asking for a ticket of its own"
fi
if [ $NEST = 0 ] && [ "${BRUN_GATE:-0}" = 1 ]; then NEST=1; HCLASS=G; BRUN_TICKET=old-gate; fi

n=""; asked=$(now); asked_s=$(date +%s); TOLD=0; AHEAD=0; NOTE=step
if [ $NEST = 0 ]; then
  # for the first hour after the switch the script says the change itself (locks/announce.until holds the end, in epoch seconds)
  { read -r until < "$L/announce.until"; } 2>/dev/null || until=0
  if [[ $until =~ ^[0-9]+$ ]] && [ "$asked_s" -lt "$until" ]; then
    since=$(cat "$L/ticket.epoch" 2>/dev/null); since=${since#*T}; since=${since%:*}; [ -n "$since" ] && since=" since ${since}Z"
    say "NEW$since: the browser slot goes by ticket, in the order of asking, gates in front, and tells you the wait. You type what you typed before."
    say "A run stops at the first failing test. Every failure in one run: brun.sh --all <id> <command>. Only what failed last time: brun.sh --failed <id>."
    say "Budget: three runs per id, today's runs count. A fourth needs the coordinator's grant file $GR/<id>. The queue: brun.sh --status."
  fi
  exec 7>>"$L/ticket.lock"; flock 7
  asked=$(now); asked_s=$(date +%s)
  [ -s "$L/ticket.epoch" ] || echo "$asked" > "$L/ticket.epoch"   # when the tickets began (for the record; the budget does not depend on it)
  if [ $CLASS = B ]; then
    used=$(used_for "$PKG"); extra=$(grants_for "$PKG"); allow=$(( BUDGET + extra ))
    if [ "$used" -ge "$allow" ]; then
      printf -- '-\t%s\t%s\t%s\t%s\t0\t0\trefused: %s runs used, %s allowed\t%s\n' "$asked" "$CLASS" "$PKG" "$MODE" "$used" "$allow" "$CMDS" >> "$L/tickets.tsv"
      flock -u 7; exec 7>&-; rm -f "$ONLY"
      say "no ticket. $PKG has used $used browser runs; the budget is $BUDGET$( [ "$extra" -gt 0 ] && echo " plus $extra granted" )."
      say "A further run needs a grant from the coordinator: a file $GR/$PKG, one line per extra run, saying who granted it and why."
      say "Nothing was run. Until then: static and node checks need no browser."
      exit 75
    fi
    NOTE="run $(( used + 1 )) of $allow"; [ $(( used + 1 )) -gt "$BUDGET" ] && NOTE="$NOTE, granted"
  else NOTE=gate; fi
  n=$(( $(cat "$L/ticket.last" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$L/ticket.last"
  exec 9>"$T/.new.$$"; flock 9                                  # mine until I exit; locked before it has its name
  wticket() { printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$CLASS" "$PKG" "$$" "$asked" "$asked_s" "$1" "$2" "$MODE" "$PPID" "$CMDS" > "$3"; }
  wticket waiting 0 "$T/.new.$$"; mv "$T/.new.$$" "$T/$n"
  IFS=$'\t' read -r TOLD AHEAD NAMES <<< "$(fronts | estimate)"; TOLD=${TOLD:-0}; AHEAD=${AHEAD:-0}
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$n" "$asked" "$CLASS" "$PKG" "$MODE" "$AHEAD" "$TOLD" "$NOTE" "$CMDS" >> "$L/tickets.tsv"
  flock -u 7; exec 7>&-
  if [ "$AHEAD" = 0 ]; then front="Nothing in front."
  else front="$AHEAD in front: $NAMES. Expected wait about $(mmss "$TOLD") (a start near $(date -u -d "@$(( asked_s + TOLD ))" +%H:%MZ))."; fi
  if [ $CLASS = G ]; then say "gate ticket $n for $PKG. $front Builders wait until this gate ends."
  else say "ticket $n for $PKG ($NOTE). $front$(gates_first && echo ' A gate that asks meanwhile goes first.')"; fi

  # wait for the turn: sleep on the ticket in front; then, with nobody in front, the lock
  [ $MODE = run ] && exec 8>"$L/browser.lock"
  last_out=0; told_gate=0; lastseen=""; declare -A seen=()
  while :; do
    FRONT=""; { read -r lastnow < "$L/ticket.last"; } 2>/dev/null || lastnow=0
    if [ "$lastnow" != "$lastseen" ]; then                      # look again only when a ticket was issued since
      lastseen=$lastnow
      for k in $(tickets); do
        [ "$k" = "$n" ] && continue
        { exec {fd}<"$T/$k"; } 2>/dev/null || continue
        if flock -n "$fd" 2>/dev/null; then exec {fd}<&-; rm -f "$T/$k"; continue; fi   # its owner is gone
        exec {fd}<&-
        IFS=$'\t' read -r cl _ < "$T/$k" 2>/dev/null || cl=B
        if [ $CLASS = G ] && gates_first; then [ "$cl" = G ] && [ "$k" -lt "$n" ] && { FRONT=$k; break; }
        elif [ "$cl" = G ] && gates_first; then FRONT=$k; break
        elif [ "$k" -lt "$n" ]; then FRONT=$k; break; fi
      done
    fi
    if [ -n "$FRONT" ]; then
      lastseen=""
      { exec {fd}<"$T/$FRONT"; } 2>/dev/null || continue
      flock -s "$fd" 8>&- 9>&-; exec {fd}<&-                    # sleeps until that ticket ends or its owner dies
      continue
    fi
    if g=$(legacy_gate); then
      [ $told_gate = 0 ] && { say "a gate outside the tickets is running ($g); it goes first"; told_gate=1; }
      last_out=$(date +%s); sleep 2 8>&- 9>&-; continue
    fi
    [ $CLASS = G ] && break                                     # a gate starts; its steps take the lock one at a time
    out=$(outside_waiters)
    if [ -n "$out" ]; then
      while IFS=$'\t' read -r p what; do
        [ -n "${seen[$p]:-}" ] && continue; seen[$p]=1
        printf '%s\t%s\t%s\t%s\t%s\n' "$(now)" "$n" "$PKG" "$p" "$what" >> "$L/outside.tsv"
        say "waiting on the lock outside the tickets, so in front: ${what:0:110}"
      done <<< "$out"
      last_out=$(date +%s); sleep 1 8>&- 9>&-; continue
    fi
    if [ $(( $(date +%s) - last_out )) -lt "$SETTLE" ]; then sleep 1 8>&- 9>&-; continue; fi
    if [ $MODE = hold ]; then
      lock_users | grep -q '^H' || break                        # a held ticket starts when the lock is free
    elif flock -n 8; then break; fi
    if [ -z "${seen[holder]:-}" ]; then                         # held from outside the tickets: that run goes first
      seen[holder]=1; h=$(cat "$L/browser.holder" 2>/dev/null); h=${h:-no holder line}
      say "the lock is held outside the tickets (${h:0:110}); it goes first"
      printf '%s\t%s\t%s\t-\tlock held: %s\n' "$(now)" "$n" "$PKG" "$h" >> "$L/outside.tsv"
    fi
    last_out=$(date +%s); sleep 1 8>&- 9>&-
  done
elif [ $MODE = run ]; then
  exec 8>"$L/browser.lock"; flock 8                             # a step: its ticket is already at the front
fi
LOCKED=0; [ $MODE = run ] && LOCKED=1                           # this process holds the browser lock (a held ticket does not: its steps do)

granted=$(now); gs=$(date +%s); waited=$(( gs - asked_s ))
[ -n "$n" ] && { wticket running "$gs" "$T/$n"; [ "$waited" -ge 2 ] && say "ticket $n: your turn after $(mmss "$waited") (told $(mmss "$TOLD"))"; }
MARK=""
if [ $NEST = 0 ] && [ $CLASS = G ]; then
  MARK="$PKG ticket $n pid $$ since $(date -u +%H:%M:%SZ)"
  g=$(cat "$L/GATE" 2>/dev/null); if [ -z "$g" ] || ! legacy_gate > /dev/null; then echo "$MARK" > "$L/GATE"; else MARK=""; fi
fi
# a browser that is already running now was started outside the slot (or leaked from an earlier run)
STRAY=0
if [ $LOCKED = 1 ] && [ "${BRUN_STRAYS:-1}" = 1 ]; then
  strays() { ps -eo pid=,etimes=,args= 2>/dev/null | awk '$3 ~ /(chrome|headless_shell)$/ && !/--type=/ && !/crashpad/ { print $1 " (" $2 " s old)" }'; }
  s=$(strays); [ -n "$s" ] && { sleep 1 8>&- 9>&-; s=$(strays); }
  if [ -n "$s" ]; then
    STRAY=$(echo "$s" | wc -l); s=$(echo "$s" | tr '\n' ' ')
    say "warning: $STRAY browser(s) already running outside the slot: pid $s. Timing tests may suffer; it is logged."
    printf '%s\t%s\t%s\tstray browser\t%s\n' "$granted" "${n:-$BRUN_TICKET}" "$PKG" "$s" >> "$L/outside.tsv"
  fi
fi
if [ $LOCKED = 1 ]; then
  printf '%s pid=%s since %s ticket=%s cmd: %s\n' "$PKG" "$$" "$(date -u +%H:%M:%SZ)" "${n:-$BRUN_TICKET}" "$CMDS" > "$L/browser.holder"
fi

# fail-fast, and the rerun of what failed
FF=0
if [ "$ALL" != 1 ] && { [ $NEST = 0 ] && [ $CLASS = B ] || [ $NEST = 1 ] && [ $HCLASS = B ]; }; then
  FF=1; export PYTEST_ADDOPTS="${PYTEST_ADDOPTS:+$PYTEST_ADDOPTS }-x"
fi
export BRUN_FAILFAST=$FF
if [ -n "$ONLY" ]; then
  export BRUN_ONLY=$ONLY PYTHONPATH="$BIN/lib${PYTHONPATH:+:$PYTHONPATH}" PYTEST_ADDOPTS="${PYTEST_ADDOPTS:+$PYTEST_ADDOPTS }-p brun_only"
fi
if [ $MODE = hold ]; then export BRUN_TICKET=${n:-$BRUN_TICKET}; TMO=$( [ $CLASS = G ] && echo 7200 || echo 1800 ); NICE=()
else TMO=${BRUN_TIMEOUT:-600}; [[ $TMO =~ ^[0-9]+$ ]] && [ "$TMO" -le 600 ] || TMO=600
  # the one browser on the machine goes ahead of other work: the command and what it starts run at niceness -10
  # (coordinator, RELAY-2040; locks/priority holds another value, 10 is how it was). Chromium sets its own threads' niceness.
  PRIO=$(cat "$L/priority" 2>/dev/null); [[ ${PRIO:-} =~ ^-?[0-9]+$ ]] || PRIO=-10
  cur=$(nice 2>/dev/null); [[ ${cur:-} =~ ^-?[0-9]+$ ]] || cur=0; NICE=(nice -n $(( PRIO - cur )))
fi
{ echo "# brun $PKG $granted cwd=$PWD"; echo "# cmd: $CMDS"
  echo "# ticket: ${n:-step of $BRUN_TICKET} asked=$asked waited=${waited}s told=${TOLD}s $NOTE$( [ $FF = 1 ] && echo ' stops-at-first-failure' )$( [ -n "$ONLY" ] && echo ' failed-only' )"
  echo "# argv: $ARGV"; } > "$LOG"

RCF=$B/$PKG/runs/.rc.$$; PIDF=$B/$PKG/runs/.pid.$$; rm -f "$RCF" "$PIDF"
{ exec 6<&0; } 2>/dev/null || exec 6</dev/null                  # the caller's standard input, kept for the command
(
  "${NICE[@]}" timeout "$TMO" "$@" <&6 6<&- 2>&1 &
  echo $! > "$PIDF"; wait $!; echo $? > "$RCF"
) 7>&- 8>&- 9>&- | tee -a "$LOG" 6<&- 7>&- 8>&- 9>&- &
TEE=$!; exec 6<&-
stop() { # brun was told to stop: take the command and its browser down with it, so the lock is not freed over a live browser
  local g i; trap '' TERM INT HUP
  for i in 1 2 3 4 5; do g=$(cat "$PIDF" 2>/dev/null); [ -n "$g" ] && break; sleep 0.2; done
  if [ -n "$g" ]; then
    kill -TERM -- "-$g" 2>/dev/null || kill -TERM "$g" 2>/dev/null
    for i in 1 2 3 4 5 6 7 8 9 10; do kill -0 -- "-$g" 2>/dev/null || kill -0 "$g" 2>/dev/null || break; sleep 0.3; done
    kill -KILL -- "-$g" 2>/dev/null
  fi
  STOPPED=$1
}
STOPPED=""
trap 'stop 143' TERM; trap 'stop 130' INT; trap 'stop 129' HUP
wait $TEE 2>/dev/null
trap '' TERM INT HUP
[ -n "$STOPPED" ] && wait $TEE 2>/dev/null                      # after a stop: let the pipe drain
rc=$(cat "$RCF" 2>/dev/null); rc=${STOPPED:-${rc:-143}}; rm -f "$RCF" "$PIDF"
ended=$(now); dur=$(( $(date +%s) - gs ))
echo "# exit=$rc seconds=$dur$( [ "$rc" = 124 ] && echo ' TIMEOUT(=FAIL)')" | tee -a "$LOG"

if [ $LOCKED = 1 ]; then
  printf '%s\t%s\t%s\t%ss\t%s\n' "$ended" "$PKG" "$rc" "$dur" "$CMDS" >> "$L/browser-runs.tsv"
  : > "$L/browser.holder"
  flock -u 8; exec 8>&-                                         # the lock goes before the ticket: the next finds it free
fi
[ -n "$MARK" ] && [ "$(cat "$L/GATE" 2>/dev/null)" = "$MARK" ] && rm -f "$L/GATE"
exec 7>>"$L/ticket.lock"; flock 7
printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "${n:-$BRUN_TICKET}" "$asked" "$granted" "$ended" "$PKG" "$rc" "$dur" \
  "$( [ $NEST = 1 ] && echo S || echo $CLASS )" "$TOLD" "$waited" "$MODE$( [ $FF = 1 ] && echo ',ff' )$( [ -n "$ONLY" ] && echo ',failed-only' )" "$STRAY" "$CMDS" >> "$L/ticket-runs.tsv"
[ -n "$n" ] && rm -f "$T/$n"
flock -u 7; exec 7>&-
rm -f "$ONLY"

if [ "$rc" != 0 ] && [ $NEST = 0 ] && [ $CLASS = B ]; then
  nf=$(grep -acE '^(FAILED|ERROR) [^ ]+::' "$LOG")
  left=$(( BUDGET + $(grants_for "$PKG") - $(used_for "$PKG") )); [ "$left" -lt 0 ] && left=0
  [ "$rc" = 124 ] && say "timed out after ${TMO} s: that is a failure, not a retry."
  if [ "$nf" -gt 0 ]; then
    say "$nf test(s) named as failed$( [ $FF = 1 ] && echo ' (the run stopped at the first failure)' ). Log: $LOG"
    say "only what failed:  $BIN/brun.sh --failed $PKG        every failure in one run:  $BIN/brun.sh --all $PKG <command>"
  fi
  say "$PKG has $left browser run(s) left."
fi
exit "$rc"
