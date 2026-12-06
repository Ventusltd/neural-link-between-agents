#!/usr/bin/env bash
# brun.sh <PKG-ID> <command...>
# Runs one browser test command machine-wide serialised:
#   waits while /tmp/vk/build/locks/GATE exists (integrator gate run has priority),
#   takes flock on /tmp/vk/build/locks/browser.lock, runs under nice + timeout 600,
#   logs to /tmp/vk/build/<PKG-ID>/runs/<UTC-time>.log. Exit code = command's (124 = timeout = FAIL).
# Integrators running gate.sh set BRUN_GATE=1 to skip the GATE wait.
set -u
if [ $# -lt 2 ]; then echo "usage: brun.sh <PKG-ID> <command...>" >&2; exit 2; fi
PKG=$1; shift
B=/tmp/vk/build; L=$B/locks
mkdir -p "$L" "$B/$PKG/runs"
LOG=$B/$PKG/runs/$(date -u +%Y%m%dT%H%M%SZ)-$$.log
exec 9>"$L/browser.lock"
announced=0
while :; do
  if [ "${BRUN_GATE:-0}" != 1 ]; then
    while [ -e "$L/GATE" ]; do
      [ $announced = 0 ] && echo "brun: gate run in progress ($(cat "$L/GATE" 2>/dev/null)), waiting..." >&2; announced=1; sleep 10; done
  fi
  echo "brun: waiting for browser lock (holder: $(cat "$L/browser.holder" 2>/dev/null || echo none))" >&2
  flock 9
  # a gate may have started while we queued: give way to it (gate runs have priority)
  if [ "${BRUN_GATE:-0}" != 1 ] && [ -e "$L/GATE" ]; then flock -u 9; continue; fi
  break
done
echo "$PKG pid=$$ since $(date -u +%H:%M:%SZ) cmd: $*" > "$L/browser.holder"
start=$(date +%s)
{ echo "# brun $PKG $(date -u +%FT%TZ) cwd=$PWD"; echo "# cmd: $*"; } > "$LOG"
nice -n 10 timeout 600 "$@" 9>&- 2>&1 | tee -a "$LOG"
rc=${PIPESTATUS[0]}
dur=$(( $(date +%s) - start ))
echo "# exit=$rc seconds=$dur$( [ $rc = 124 ] && echo ' TIMEOUT(=FAIL)')" | tee -a "$LOG"
echo -e "$(date -u +%FT%TZ)\t$PKG\t$rc\t${dur}s\t$*" >> "$L/browser-runs.tsv"
: > "$L/browser.holder"
exit $rc
