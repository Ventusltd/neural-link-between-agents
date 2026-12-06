#!/usr/bin/env bash
# gate.sh A|B|C <tree> [extra test files...]      (INTEGRATION.md section 5)
#   A  builder tier: node --check changed .js, py_compile changed .py, test_pilot_static.py, test_gridnav_core.mjs,
#      then the extra (own) test files through brun.sh. "Changed" = vs newest base/<n> (plus uncommitted).
#      GATE_ALL=1 checks every .js/.py in the theme instead.
#      Plus, when present in the tree: test_pilot_gridoff.py, test_pilot_events.py (A_COMMON).
#   B  train tier (integrators): takes locks/GATE, tier A for the whole tree, then one at a time:
#      test_pilot_sheet.py, test_pilot_declutter.py, test_pilot_drawcalls.py, test_highway_rules.py (when present),
#      plus the test file of every module the tree changed vs base.
#   C  B plus the Highway set: flyhere horizon lines3d graph zoomout hyperjump compass offline arrival perf parity.
# Env: GATE_DRY=1 (list the steps, run nothing, no ticket), GATE_LABEL (log folder name, default: tree basename), GATE_BASE (compare ref, default newest base/<n>),
#      GATE_ID (the id the browser steps are booked to; default: the label when it is an agent's id and the tier is A, else gate-<label>).
# Logs: /tmp/vk/build/gate/<label>/<tier>-<time>/  summary.tsv + one log per step. Exit 0 only if every step passed.
# Browser slot (A3, 2026-12-06; the script as WP08 left it is gate-old.sh): one ticket for all the browser steps of a run.
#   Tier A: a builder's ticket, taken before the first browser step: the whole tier A is ONE of the id's three runs,
#           and after the first browser step that fails the rest are skipped (BRUN_ALL=1 runs them all).
#   Tier B, C: a gate ticket, taken at the start: in front of builders, who wait until the gate ends. A second gate queues behind it.
set -u
TIER=${1:?usage: gate.sh A|B|C <tree> [tests...]}; TREE=$(cd "${2:?tree}" && pwd); shift 2
EXTRA=("$@")
B=${BRUN_ROOT:-/tmp/vk/build}; BIN=$B/bin; T=$TREE/tools/explore/theme
[ -f "$T/inject.py" ] || { echo "gate: $T has no inject.py - not a cosmic tree" >&2; exit 2; }
LABEL=${GATE_LABEL:-$(basename "$TREE")}
OUT=$B/gate/$LABEL/$TIER-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$OUT"
SUM=$OUT/summary.tsv; : > "$SUM"
if [ -n "${GATE_ID:-}" ]; then PKG=$GATE_ID
elif [ "$TIER" = A ] && [[ $LABEL =~ ^[A-Z][A-Z0-9]*-?[0-9]+[A-Z]?$ ]] && [ -d "$B/$LABEL" ]; then PKG=$LABEL    # a builder's own tier A is booked to the builder
else case "$LABEL" in WP[0-9][0-9]) PKG=$LABEL;; *) PKG=gate-$LABEL;; esac; fi
# one ticket for every browser step of this run; the holder is a brun.sh that lives until this script ends
TK_PID=""; TKR=""; TKW=""; BFAIL=0
if [ -n "${BRUN_TICKET:-}" ] && { [ ! -e "$B/locks/tickets/$BRUN_TICKET" ] || flock -n "$B/locks/tickets/$BRUN_TICKET" true 2>/dev/null; }; then unset BRUN_TICKET; fi
ticket_open() {
  [ -n "${BRUN_TICKET:-}" ] && return 0                     # already inside a held ticket
  local how=--hold line; [ "$TIER" != A ] && how=--gate
  coproc TK { exec "$BIN/brun.sh" $how "$PKG" bash -c 'echo "ticket $BRUN_TICKET"; read -r _'; }
  TKR=${TK[0]}; TKW=${TK[1]}
  while read -r -u "$TKR" line; do case "$line" in "ticket "*) BRUN_TICKET=${line#ticket }; export BRUN_TICKET; return 0;; esac; done
  wait "$TK_PID" 2>/dev/null; TKR=""; TKW=""; return 1
}
ticket_close() {
  [ -n "$TKW" ] || return 0
  exec {TKW}>&-; while read -r -u "$TKR" _ 2>/dev/null; do :; done; wait 2>/dev/null; TKW=""
}
trap ticket_close EXIT; trap 'exit 130' INT; trap 'exit 143' TERM
BASE=${GATE_BASE:-$(git -C "$TREE" tag -l 'base/*' | sed 's#base/##' | grep -E '^[0-9]+$' | sort -n | tail -1 | sed 's#^#base/#')}
BASE=${BASE:-origin/main}
export PILOT_THEME=$T HWY_THEME=$T HWY_PILOT_THEME=$T THEME=$T PYTHONDONTWRITEBYTECODE=1
FAIL=0
step() { # step <name> <browser:0|1> <cmd...>
  local name=$1 br=$2; shift 2
  if [ "${GATE_DRY:-0}" = 1 ]; then printf 'DRY\t%s\t%s\t%s\n' "$name" "$([ $br = 1 ] && echo brun || echo nice)" "$*" | tee -a "$SUM"; return; fi
  local log=$OUT/$(echo "$name" | tr '/ ' '__').log s=$(date +%s) rc
  if [ "$br" = 1 ]; then
    if [ "$TIER" = A ] && [ $BFAIL = 1 ] && [ "${BRUN_ALL:-0}" != 1 ]; then
      printf 'SKIP\t%s\t-\tan earlier browser step failed (BRUN_ALL=1 runs them all)\n' "$name" | tee -a "$SUM"; return; fi
    if ! ticket_open; then FAIL=1; BFAIL=1; printf 'FAIL\t%s\t0s\tno browser ticket for %s (see the message above)\n' "$name" "$PKG" | tee -a "$SUM"; return; fi
    (cd "$TREE" && "$BIN/brun.sh" "$PKG" "$@") > "$log" 2>&1; rc=$?; [ $rc = 0 ] || BFAIL=1
  else (cd "$TREE" && nice -n 10 timeout 600 "$@") > "$log" 2>&1; rc=$?; fi
  local d=$(( $(date +%s) - s )); [ $rc = 0 ] && r=PASS || { r=FAIL; FAIL=1; }
  printf '%s\t%s\t%ss\t%s\n' "$r" "$name" "$d" "$log" | tee -a "$SUM"
}
if [ "$TIER" != A ] && [ "${GATE_DRY:-0}" != 1 ]; then
  ticket_open || { echo "gate: no gate ticket for $PKG" >&2; exit 3; }
fi
changed() { # files changed vs base under the theme, relative to TREE
  { git -C "$TREE" diff --name-only "$BASE" -- tools/explore/theme; git -C "$TREE" ls-files -o --exclude-standard -- tools/explore/theme; } | sort -u | while read -r f; do [ -f "$TREE/$f" ] && echo "$f"; done; }
if [ "${GATE_ALL:-0}" = 1 ] || [ "$TIER" != A ]; then
  JS=$(cd "$TREE" && ls tools/explore/theme/*.js 2>/dev/null); PY=$(cd "$TREE" && ls tools/explore/theme/*.py 2>/dev/null)
else
  JS=$(changed | grep '\.js$' || true); PY=$(changed | grep '\.py$' || true)
fi
echo "gate $TIER on $TREE (base $BASE) -> $OUT"
[ -n "$JS" ] && step "node --check ($(echo $JS | wc -w) js)" 0 bash -c 'r=0; for f in "$@"; do node --check "$f" || { echo "FAIL $f"; r=1; }; done; exit $r' _ $JS
[ -n "$PY" ] && step "py_compile ($(echo $PY | wc -w) py)" 0 python3 -c 'import sys
r=0
for f in sys.argv[1:]:
    try: compile(open(f, "rb").read(), f, "exec")
    except Exception as e: print("FAIL", f, e); r=1
sys.exit(r)' $PY
step test_pilot_static.py 0 python3 -m pytest -q -p no:cacheprovider tools/explore/theme/test_pilot_static.py
[ -f "$T/test_gridnav_core.mjs" ] && step test_gridnav_core.mjs 0 node tools/explore/theme/test_gridnav_core.mjs
# Tier lists (edit here). A_COMMON: every tier, run when the file exists in the tree (coordinator 16:09: gridoff, events).
# B_COMMON: tier B and C (drawcalls; owner-rules test R1-R21 incl. R18-R21).
A_COMMON=(test_pilot_gridoff.py test_pilot_events.py)
B_COMMON=(test_pilot_sheet.py test_pilot_declutter.py test_pilot_drawcalls.py test_highway_rules.py)
SUITES=()
for s in "${A_COMMON[@]}"; do [ -f "$T/$s" ] && SUITES+=("$s"); done
if [ "$TIER" = B ] || [ "$TIER" = C ]; then
  for s in "${B_COMMON[@]}"; do [ -f "$T/$s" ] && SUITES+=("$s"); done
  for f in $(changed); do b=$(basename "$f")
    case "$b" in test_*.py) SUITES+=("$b");; pilot-*.js|pilot-*.css) m=${b#pilot-}; m=${m%.*}; SUITES+=("test_pilot_${m//-/_}.py");; esac
  done
fi
[ "$TIER" = C ] && SUITES+=(test_pilot_flyhere.py test_pilot_horizon.py test_pilot_lines3d.py test_pilot_graph.py test_pilot_zoomout.py
  test_pilot_hyperjump.py test_pilot_compass.py test_pilot_offline.py test_pilot_arrival.py test_pilot_hwy_perf.py test_gridnav_parity.py)
for e in "${EXTRA[@]}"; do SUITES+=("$(basename "$e")"); done
seen=" "
for s in "${SUITES[@]}"; do
  case "$seen" in *" $s "*) continue;; esac; seen="$seen$s "
  case "$s" in test_pilot_static.py|test_gridnav_core.mjs) continue;; esac
  p=tools/explore/theme/$s
  if [ ! -f "$TREE/$p" ]; then
    if [ "$s" = test_pilot_arrival.py ] && [ -f /tmp/vk/hwy/ARRIVAL/test_pilot_arrival.py ]; then
      step "$s (lane copy)" 1 env ARRIVAL_TREE= python3 -m pytest -q -x -p no:cacheprovider /tmp/vk/hwy/ARRIVAL/test_pilot_arrival.py; continue; fi
    found=""; for e in "${EXTRA[@]}"; do [ "$(basename "$e")" = "$s" ] && [ -f "$e" ] && found=$e; done
    if [ -n "$found" ]; then p=$found; else printf 'SKIP\t%s\t-\tnot in tree\n' "$s" | tee -a "$SUM"; continue; fi
  fi
  case "$s" in
    test_pilot_hwy_perf.py) step "$s" 1 env HWY_PERF_STRICT=0 python3 -m pytest -q -x -p no:cacheprovider "$p";;
    test_highway_rules.py) step "$s" 1 python3 -m pytest -q -p no:cacheprovider -rxf "$p";;  # no -x: report every rule
    test_gridnav_parity.py) step "$s" 1 python3 -m pytest -q -p no:cacheprovider "$p";;
    *.mjs) step "$s" 0 node "$p";;
    *) step "$s" 1 python3 -m pytest -q -x -p no:cacheprovider "$p";;
  esac
done
echo "gate $TIER: $([ "${GATE_DRY:-0}" = 1 ] && echo DRY-RUN || { [ $FAIL = 0 ] && echo PASS || echo FAIL; })  ($SUM)"
exit $FAIL
