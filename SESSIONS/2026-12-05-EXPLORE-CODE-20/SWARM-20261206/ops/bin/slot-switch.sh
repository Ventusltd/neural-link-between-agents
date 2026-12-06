#!/usr/bin/env bash
# slot-switch.sh new|old|show [--wait SECONDS] [--force]        (A3, 2026-12-06)
#   new    point bin/brun.sh and bin/gate.sh at the ticket versions (brun-ticket.sh, gate-ticket.sh)
#   old    point them back at the scripts as WP08 left them (brun-old.sh, gate-old.sh): the one-line way back
#   show   which is live, and what is in the slot now
# The switch is two renames, each atomic. A script already running keeps the file it opened, so no run in flight
# changes under its feet. The switch is made only when the slot is idle: nobody holds the browser lock, nobody waits
# on it, no gate marker, no gate process. --wait N waits up to N seconds for that; without it a busy slot is refused.
# --no-gate asks for less: no gate of any kind in flight (no marker, no gate.sh, no gate2.sh). Runs asked through
# the other brun.sh may then be in flight: they finish first, because a ticket takes the lock only when nobody else
# waits on it (slot-selftest.sh check 9). --force switches at once whatever is in flight.
set -u
B=${BRUN_ROOT:-/tmp/vk/build}; BIN=$B/bin; L=$B/locks
what=${1:-show}; shift || true
WAIT=0; FORCE=0; NOGATE=0
while [ $# -gt 0 ]; do case "$1" in --wait) WAIT=${2:-0}; shift 2;; --force) FORCE=1; shift;; --no-gate) NOGATE=1; shift;; *) echo "slot-switch: unknown option $1" >&2; exit 2;; esac; done
PRE='^(timeout [0-9]+ )?(/usr/bin/|/bin/)?(bash )?'
key() { local a; a=$(stat -c '%Hd %Ld %i' "$L/browser.lock" 2>/dev/null) || return 1; set -- $a; printf '%02x:%02x:%s' "$1" "$2" "$3"; }
busy() { # prints why the slot is not idle; silent when it is
  local k hw g gp
  k=$(key) && hw=$(awk -v k="$k" '/FLOCK/ { for (i = 2; i <= NF; i++) if ($i == k) { if ($0 ~ /->/) w++; else h = 1 } } END { print h + 0, w + 0 }' /proc/locks)
  set -- ${hw:-0 0}
  [ "$1" = 1 ] && echo "the browser lock is held ($(cat "$L/browser.holder" 2>/dev/null | cut -c1-90))"
  [ "$2" != 0 ] && echo "$2 waiting on the browser lock"
  g=$(cat "$L/GATE" 2>/dev/null) && echo "gate marker: $g"
  # a process that IS one of these scripts (its command line starts with it), not one that merely names it
  gp=$(pgrep -f "$PRE($B/[^ ]*gate2\.sh|$BIN/gate(-old|-ticket)?\.sh [ABC]) " | wc -l); [ "$gp" != 0 ] && echo "$gp gate process(es) alive"
  gp=$(pgrep -f "$PRE$BIN/brun(-old|-ticket)?\.sh " | wc -l); [ "$gp" != 0 ] && echo "$gp brun.sh process(es) alive (running or waiting)"
  return 0
}
gate_about() { busy | grep -E '^gate marker|gate process'; }
live() { local b g; b=$(readlink "$BIN/brun.sh" 2>/dev/null || echo "a plain file (the script as WP08 left it)"); g=$(readlink "$BIN/gate.sh" 2>/dev/null || echo "a plain file"); echo "brun.sh -> $b; gate.sh -> $g"; }
point() { # point <name> <target>: atomic
  ln -s "$2" "$BIN/.$1.new.$$" && mv -T "$BIN/.$1.new.$$" "$BIN/$1"
}
case "$what" in
  show) live; why=$(busy); [ -n "$why" ] && { echo "slot busy:"; echo "$why" | sed 's/^/  /'; } || echo "slot idle"; exit 0;;
  new) bt=brun-ticket.sh; gt=gate-ticket.sh;;
  old) bt=brun-old.sh; gt=gate-old.sh;;
  *) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2;;
esac
for f in "$bt" "$gt"; do [ -x "$BIN/$f" ] || { echo "slot-switch: $BIN/$f is missing or not executable" >&2; exit 1; }; done
[ "$what" = new ] && { [ -f "$BIN/lib/brun_only.py" ] || { echo "slot-switch: $BIN/lib/brun_only.py is missing" >&2; exit 1; }; }
end=$(( $(date +%s) + WAIT ))
stop() { if [ $NOGATE = 1 ]; then gate_about; else busy; fi; }
why=$(stop)
while [ -n "$why" ] && [ $FORCE = 0 ] && [ "$(date +%s)" -lt "$end" ]; do sleep 0.5; why=$(stop); done
if [ -n "$why" ] && [ $FORCE = 0 ]; then
  echo "slot-switch: not switched, the slot is busy:" >&2; echo "$why" | sed 's/^/  /' >&2; exit 3
fi
why=$(busy)
mkdir -p "$L/tickets" "$B/grants"
if [ "$what" = new ] && [ ! -s "$L/ticket.epoch" ]; then
  date -u +%FT%TZ > "$L/ticket.epoch"                # runs in the old log before this moment count toward the three
  touch "$L/GATES-FIRST"                             # the coordinator's working rule; rm it for plain ticket order
fi
[ "$what" = new ] && echo $(( $(date +%s) + 3600 )) > "$L/announce.until"   # brun.sh says the change itself at every ask for an hour
point brun.sh "$bt" && point gate.sh "$gt" || { echo "slot-switch: the rename failed" >&2; exit 1; }
printf '%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$what" "$( [ $FORCE = 1 ] && echo forced || { [ -n "$why" ] && echo no-gate || echo idle; } )" "$(echo "${why:-idle}" | tr '\n' ';')" >> "$L/slot-switch.log"
echo "switched to $what at $(date -u +%FT%TZ): $(live)"
[ -n "$why" ] && { echo "in flight at the switch:"; echo "$why" | sed 's/^/  /'; }
exit 0
