#!/usr/bin/env bash
# two-at-once.sh <outdir>: A3's measurement for a second browser lane. Run INSIDE the slot, as one run:
#     /tmp/vk/build/bin/brun.sh --all A3 /tmp/vk/build/A3/work/two-at-once.sh <outdir>
# Question: do two suites classed safe pass when they run at the same time, three times, and how does the wall time
# compare with running them in turn, on this two-core machine?
#   Pair 1 (class C: no clock, no short fixed sleep): test_pilot_fullscreen.py with test_pilot_lightning.py.
#   Pair 2 (class S: short fixed sleeps, no clock assertion): test_pilot_compass.py with test_pilot_offline.py.
# For each pair: each suite alone (in turn), then both at once three times; for pair 1, each alone once more after.
# It stops by itself after 450 s so that the run never comes near brun.sh's 600 s limit.
# Never beside a gate: it looks before every step and stops if a gate is running or waiting. DRY=1 uses sleeps.
set -u
OUT=${1:?outdir}; mkdir -p "$OUT"; R=$OUT/results.tsv
TREE=${TREE:-/tmp/vk/build/wt/A3}; T=$TREE/tools/explore/theme
cd "$TREE" || exit 2
export PYTHONDONTWRITEBYTECODE=1 PILOT_THEME=$T HWY_THEME=$T HWY_PILOT_THEME=$T THEME=$T
START=$(date +%s); LIMIT=${LIMIT:-450}
PRE='^(timeout [0-9]+ )?(/usr/bin/|/bin/)?(bash )?'
gate_about() {
  local f cl
  [ -e /tmp/vk/build/locks/GATE ] && { echo "marker: $(cat /tmp/vk/build/locks/GATE 2>/dev/null)"; return 0; }
  pgrep -f "$PRE(/tmp/vk/build/[^ ]*gate2\.sh|/tmp/vk/build/bin/gate(-old|-ticket)?\.sh [BC]) " > /dev/null && { echo "a gate process"; return 0; }
  for f in /tmp/vk/build/locks/tickets/[0-9]*; do
    [ -e "$f" ] || continue; IFS=$'\t' read -r cl _ < "$f" 2>/dev/null || continue
    [ "$cl" = G ] && { echo "gate ticket ${f##*/}"; return 0; }
  done
  return 1
}
may_go() { # may_go <seconds the next step needs>
  local g; [ "${DRY:-0}" != 1 ] && g=$(gate_about) && { echo "STOP: a gate is about ($g)" | tee -a "$R"; exit 0; }
  [ $(( $(date +%s) - START + $1 )) -gt "$LIMIT" ] && { echo "STOP: out of time before the next step" | tee -a "$R"; exit 0; }
  return 0
}
one() { # one <label> <suite>: pytest on one suite; a row: label, exit, wall ms, load, pytest's last line
  local lab=$1 suite=$2 s e rc
  s=$(date +%s%N)
  if [ "${DRY:-0}" = 1 ]; then sleep "0.$(( RANDOM % 9 + 1 ))" ; echo "1 passed in dry" > "$OUT/$lab.log"; rc=0
  else timeout 170 python3 -m pytest -q -p no:cacheprovider "$T/$suite" > "$OUT/$lab.log" 2>&1; rc=$?; fi
  e=$(date +%s%N)
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$lab" "$suite" "$rc" "$(( (e - s) / 1000000 ))" "$(cut -d' ' -f1-3 /proc/loadavg)" "$(tail -1 "$OUT/$lab.log" | cut -c1-90)" >> "$R"
  return $rc
}
both() { # both <label> <suiteA> <suiteB>: the two at the same time; a row with the wall time of the pair
  local s e pa pb ra rb
  s=$(date +%s%N)
  one "$1-a" "$2" & pa=$!
  one "$1-b" "$3" & pb=$!
  wait $pa; ra=$?; wait $pb; rb=$?
  e=$(date +%s%N)
  printf '%s\tboth\t%s\t%s\t%s\t-\n' "$1" "$(( ra + rb ))" "$(( (e - s) / 1000000 ))" "$(cut -d' ' -f1-3 /proc/loadavg)" >> "$R"
}
printf '# two-at-once %s tree %s (%s) cores %s\n' "$(date -u +%FT%TZ)" "$TREE" "$(git -C "$TREE" rev-parse --short HEAD 2>/dev/null)" "$(nproc)" >> "$R"
printf 'label\tsuite\texit\twall_ms\tload_1_5_15\tlast_line\n' >> "$R"
A=test_pilot_fullscreen.py; B=test_pilot_lightning.py
may_go 60; one p1-turn1-a $A; may_go 40; one p1-turn1-b $B
for i in 1 2 3; do may_go 70; both "p1-pair$i" $A $B; done
may_go 60; one p1-turn2-a $A; may_go 40; one p1-turn2-b $B
C=test_pilot_compass.py; D=test_pilot_offline.py
may_go 40; one p2-turn1-a $C; may_go 40; one p2-turn1-b $D
for i in 1 2 3; do may_go 50; both "p2-pair$i" $C $D; done
echo "DONE in $(( $(date +%s) - START )) s" >> "$R"
exit 0
