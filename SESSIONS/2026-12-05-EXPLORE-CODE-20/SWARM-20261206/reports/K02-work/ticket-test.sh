#!/usr/bin/env bash
# ticket-test.sh: tries ticket-sketch.sh with sleep commands only, in a scratch lock folder. No browser, no build files.
# Checks: (1) 30 askers at random moments are served in the order they asked; (2) a waiter that is killed does not
# block the queue and nobody overtakes; (3) a gate with one ticket waits its turn, then runs its three steps before
# anyone who asked after it; (4) the fourth ticket for one id is refused without BRUN_EXTRA.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
S=$HERE/ticket-sketch.sh
D=$(mktemp -d /tmp/k02-ticket.XXXXXX); export BRUN_LOCKS=$D BRUN_BUDGET=99
fail=0
order() { awk -F'\t' '{print $1}' "$D/ticket-runs.tsv" | tr '\n' ' '; }      # tickets in the order they finished
sorted() { awk -F'\t' '{print $1}' "$D/ticket-runs.tsv" | sort -n | tr '\n' ' '; }

# 1. thirty askers, random gaps, random run lengths
for i in $(seq 1 30); do
  bash "$S" "A$i" sleep "0.$(( RANDOM % 3 ))$(( RANDOM % 9 + 1 ))" 2>/dev/null &
  sleep "0.0$(( RANDOM % 9 + 1 ))"
done
wait
n=$(wc -l < "$D/ticket-runs.tsv")
if [ "$(order)" = "$(sorted)" ] && [ "$n" = 30 ]; then echo "1 PASS: 30 of 30 served in the order asked"; else echo "1 FAIL: $(order)"; fail=1; fi
# the wait of each is asked -> granted, both in the log
awk -F'\t' '$3 < $2 {bad++} END {print "  log rows with granted before asked: " bad + 0}' "$D/ticket-runs.tsv"

# 2. a killed waiter
rm -f "$D/ticket-runs.tsv"
bash "$S" K1 sleep 1.0 2>/dev/null &
sleep 0.15; bash "$S" K2 sleep 0.2 2>/dev/null & sleep 0.15
bash "$S" K3 sleep 0.2 2>/dev/null & victim=$!
sleep 0.15; bash "$S" K4 sleep 0.2 2>/dev/null & sleep 0.15; bash "$S" K5 sleep 0.2 2>/dev/null &
sleep 0.2; kill -9 $victim 2>/dev/null
wait 2>/dev/null
ids=$(awk -F'\t' '{print $5}' "$D/ticket-runs.tsv" | tr '\n' ' ')
if [ "$ids" = "K1 K2 K4 K5 " ]; then echo "2 PASS: the killed waiter K3 is skipped, order kept: $ids"; else echo "2 FAIL: $ids"; fail=1; fi

# 3. one ticket per gate
rm -f "$D/ticket-runs.tsv"
cat > "$D/gate.sh" <<EOF
for s in 1 2 3; do bash "$S" gate-9 sleep 0.2 2>/dev/null; done
EOF
bash "$S" G1 sleep 0.8 2>/dev/null & sleep 0.15
bash "$S" G2 sleep 0.2 2>/dev/null & sleep 0.15
bash "$S" --hold gate-9 bash "$D/gate.sh" 2>/dev/null & sleep 0.15
bash "$S" G3 sleep 0.2 2>/dev/null & sleep 0.15
bash "$S" G4 sleep 0.2 2>/dev/null &
wait
ids=$(awk -F'\t' '{print $5}' "$D/ticket-runs.tsv" | tr '\n' ' ')
if [ "$ids" = "G1 G2 gate-9 gate-9 gate-9 gate-9 G3 G4 " ]; then echo "3 PASS: the gate waits for G1 and G2, runs its three steps, then G3 and G4: $ids"; else echo "3 FAIL: $ids"; fail=1; fi

# 4. the budget
export BRUN_BUDGET=3
for i in 1 2 3; do bash "$S" P1 true 2>/dev/null; done
bash "$S" P1 true 2>/dev/null; r4=$?
BRUN_EXTRA=gatekeeper bash "$S" P1 true 2>/dev/null; r5=$?
if [ $r4 = 75 ] && [ $r5 = 0 ]; then echo "4 PASS: fourth ticket refused (exit 75), allowed with BRUN_EXTRA"; else echo "4 FAIL: $r4 $r5"; fail=1; fi

left=$(ls "$D/tickets" | wc -l)
echo "ticket files left behind: $left (each is cleared by the next asker that passes it)"
rm -rf "$D"
[ $fail = 0 ] && echo "ALL PASS" || echo "FAILED"
exit $fail
