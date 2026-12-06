#!/usr/bin/env bash
# ticket-sketch.sh [--hold] <ID> <command...>
# K02 DESIGN SKETCH of a first-come ticket for /tmp/vk/build/bin/brun.sh (owner: WP08, the gate keeper).
# NOT INSTALLED. Tested only with sleep commands in a scratch folder (ticket-test.sh); no browser was used.
#
# The rule: whoever asks first is served first, and that is all.
#   1. Take the next number under a short lock and write the ask to tickets.tsv BEFORE any wait (so the wait is a
#      column, not something to dig out of log names).
#   2. Hold a lock on my own ticket file until I exit. If I die the kernel drops it: there is no stale ticket to clear.
#   3. Wait while any lower number is still held: sleep on the lowest one, look again when it lets go. No polling.
#   4. Then take browser.lock exactly as today (it still shuts out anything that takes that lock directly) and run.
# One ticket per gate: an integrator's gate asks once with --hold, waits its turn like everyone, and keeps its ticket
# for all its suites; its own browser steps run with BRUN_TICKET set, so they neither take nor wait for a ticket.
# That replaces the GATE marker, the 10 second poll and the "give way and start again" of brun.sh lines 17 to 24.
# Budget: the fourth ticket for one id is refused unless BRUN_EXTRA names who agreed (RULES.md: three runs a package).
set -u
HOLD=0; [ "${1:-}" = "--hold" ] && { HOLD=1; shift; }
if [ $# -lt 2 ]; then echo "usage: ticket-sketch.sh [--hold] <ID> <command...>" >&2; exit 2; fi
PKG=$1; shift
L=${BRUN_LOCKS:-/tmp/vk/build/locks}; T=$L/tickets; mkdir -p "$T"
BUDGET=${BRUN_BUDGET:-3}
now() { date -u +%FT%TZ; }

if [ -n "${BRUN_TICKET:-}" ]; then
  n=$BRUN_TICKET; asked=$(now); ahead=0                       # a step inside a gate: covered by the gate's ticket
else
  exec 8>>"$L/ticket.lock"; flock 8
  used=$(awk -F'\t' -v p="$PKG" '$3 == p' "$L/tickets.tsv" 2>/dev/null | wc -l)
  if [ $HOLD = 0 ] && [ "$used" -ge "$BUDGET" ] && [ -z "${BRUN_EXTRA:-}" ]; then
    echo "ticket: $PKG has had $used browser runs (budget $BUDGET). Ask the gate keeper, then set BRUN_EXTRA=<who agreed>." >&2
    exit 75
  fi
  n=$(( $(cat "$L/ticket.last" 2>/dev/null || echo 0) + 1 )); echo "$n" > "$L/ticket.last"
  exec 7>"$T/$n"; flock 7                                    # mine until I exit
  asked=$(now)
  ahead=$(ls "$T" | awk -v n="$n" '$1 + 0 < n' | wc -l)
  printf '%s\t%s\t%s\t%s\t%s\n' "$n" "$asked" "$PKG" "${BRUN_EXTRA:-}" "$*" >> "$L/tickets.tsv"
  flock -u 8; exec 8>&-
  # what the waiter is told: the numbers in front, each at the seconds its id took last time (else the usual run)
  echo "ticket $n for $PKG: $ahead in front" >&2
  while :; do
    front=""
    for k in $(ls "$T" | sort -n); do
      [ "$k" -ge "$n" ] && break
      if flock -n "$T/$k" true 2>/dev/null; then rm -f "$T/$k"; else front=$k; break; fi
    done
    [ -z "$front" ] && break
    flock "$T/$front" true                                   # sleeps until that ticket ends or its holder dies
  done
fi

if [ $HOLD = 1 ]; then
  granted=$(now); start=$(date +%s)
  BRUN_TICKET=$n "$@" 7>&-; rc=$?                            # the gate: its steps take browser.lock one at a time
else
  exec 9>"$L/browser.lock"; flock 9
  granted=$(now); start=$(date +%s)
  echo "$PKG ticket=$n pid=$$ since $granted cmd: $*" > "$L/browser.holder"
  nice -n 10 timeout "${BRUN_TIMEOUT:-600}" "$@" 9>&- 7>&-; rc=$?
  : > "$L/browser.holder"
fi
dur=$(( $(date +%s) - start ))
printf '%s\t%s\t%s\t%s\t%s\t%s\t%ss\t%s\n' "$n" "$asked" "$granted" "$(now)" "$PKG" "$rc" "$dur" "$*" >> "$L/ticket-runs.tsv"
exit $rc
