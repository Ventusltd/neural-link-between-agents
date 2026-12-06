#!/usr/bin/env bash
# slot-selftest.sh [path to brun.sh]: tries the ticket slot with sleep commands only, in a scratch folder.
# No browser, no build files, never the real lock. K02's four checks first, then the ones the build needed.
set -u
HERE=${SLOT_SRC:-$(cd "$(dirname "$0")" && pwd)}
SRC=${1:-$HERE/brun-ticket.sh}
OLD=${BRUN_OLD:-$HERE/brun-old.sh}
S=$(mktemp -d /tmp/a3-slot-test.XXXXXX)
mkdir -p "$S/locks" "$S/bin/lib" "$S/grants"
cp "$SRC" "$S/bin/brun.sh"; cp "$HERE"/lib/brun_only.py "$S/bin/lib/" 2>/dev/null
sed "s#^B=/tmp/vk/build;#B=$S;#" "$OLD" > "$S/bin/brun1.sh"
export BRUN_ROOT=$S BRUN_STRAYS=0 BRUN_SETTLE=1
X=$S/bin/brun.sh; L=$S/locks
fail=0
ok() { echo "$1 PASS: $2"; }
bad() { echo "$1 FAIL: $2"; fail=1; }
fresh() { rm -rf "$L"; mkdir -p "$L"; echo "${1:-99}" > "$L/budget"; [ "${2:-first}" = first ] && touch "$L/GATES-FIRST"; rm -f "$S"/grants/*; }
ids() { awk -F'\t' '$8 != "S" || 1 {print $5}' "$L/ticket-runs.tsv" 2>/dev/null | tr '\n' ' '; }       # ids in the order the runs ended
tix() { awk -F'\t' '{print $1}' "$L/ticket-runs.tsv" | tr '\n' ' '; }

# 1. thirty askers at random moments are served in the order they asked
fresh
for i in $(seq 1 30); do bash "$X" "A$i" sleep "0.$(( RANDOM % 3 ))$(( RANDOM % 9 + 1 ))" 2>/dev/null >/dev/null & sleep "0.0$(( RANDOM % 9 + 1 ))"; done; wait
n=$(wc -l < "$L/ticket-runs.tsv")
[ "$(tix)" = "$(tix | tr ' ' '\n' | grep . | sort -n | tr '\n' ' ')" ] && [ "$n" = 30 ] && ok 1 "30 of 30 served in the order asked" || bad 1 "$(tix)"
x=$(awk -F'\t' '$3 < $2 {b++} END {print b + 0}' "$L/ticket-runs.tsv"); y=$(grep -c . "$L/tickets.tsv")
[ "$x" = 0 ] && [ "$y" = 30 ] && ok 1b "every ask is in tickets.tsv before its run; no run granted before it was asked" || bad 1b "$x $y"

# 2. a waiter that is killed does not block the queue and nobody overtakes
fresh
bash "$X" K1 sleep 1.2 2>/dev/null >/dev/null & sleep 0.3
bash "$X" K2 sleep 0.2 2>/dev/null >/dev/null & sleep 0.3
bash "$X" K3 sleep 0.2 2>/dev/null >/dev/null & victim=$!; sleep 0.3
bash "$X" K4 sleep 0.2 2>/dev/null >/dev/null & sleep 0.3
bash "$X" K5 sleep 0.2 2>/dev/null >/dev/null & sleep 0.2
kill -9 $victim 2>/dev/null; wait 2>/dev/null
[ "$(ids)" = "K1 K2 K4 K5 " ] && ok 2 "the killed waiter K3 is skipped, order kept: $(ids)" || bad 2 "$(ids)"

# 3. one ticket per gate, plain order (GATES-FIRST absent): the gate waits its turn, then runs its three steps unbroken
fresh 99 plain
cat > "$S/gate.sh" <<EOG
for s in 1 2 3; do bash "$X" gate-9 sleep 0.3 2>/dev/null >/dev/null; done
EOG
bash "$X" G1 sleep 1.0 2>/dev/null >/dev/null & sleep 0.3
bash "$X" G2 sleep 0.3 2>/dev/null >/dev/null & sleep 0.3
bash "$X" --gate gate-9 bash "$S/gate.sh" 2>/dev/null >/dev/null & sleep 0.3
bash "$X" G3 sleep 0.3 2>/dev/null >/dev/null & sleep 0.3
bash "$X" G4 sleep 0.3 2>/dev/null >/dev/null & wait
[ "$(ids)" = "G1 G2 gate-9 gate-9 gate-9 gate-9 G3 G4 " ] && ok 3 "plain order: G1 G2, the gate's three steps, then G3 G4" || bad 3 "$(ids)"

# 3b. gates first (the coordinator's working rule): a gate that asks later goes in front of waiting builders, but does not cut a run short
fresh
bash "$X" R1 sleep 1.2 2>/dev/null >/dev/null & sleep 0.3
bash "$X" W1 sleep 0.3 2>/dev/null >/dev/null & sleep 0.2
bash "$X" W2 sleep 0.3 2>/dev/null >/dev/null & sleep 0.2
bash "$X" --gate gate-9 bash "$S/gate.sh" 2>/dev/null >/dev/null & sleep 0.2
bash "$X" W3 sleep 0.3 2>/dev/null >/dev/null & wait
[ "$(ids)" = "R1 gate-9 gate-9 gate-9 gate-9 W1 W2 W3 " ] && ok 3b "gates first: the running R1 ends, the gate's steps, then W1 W2 W3 in order" || bad 3b "$(ids)"
[ ! -e "$L/GATE" ] && ok 3c "the gate's marker is gone when it ends" || bad 3c "marker left: $(cat "$L/GATE")"

# 4. the budget: three runs an id, a fourth only with a grant file; the refusal is logged
fresh 3
for i in 1 2 3; do bash "$X" P1 true 2>/dev/null >/dev/null; done
bash "$X" P1 true 2>"$S/refuse.txt" >/dev/null; r4=$?
echo "main 19:00Z one more for the stick fix" > "$S/grants/P1"
bash "$X" P1 true 2>/dev/null >/dev/null; r5=$?
bash "$X" P1 true 2>/dev/null >/dev/null; r6=$?
echo "2 main two more" >> "$S/grants/P1"
bash "$X" P1 true 2>/dev/null >/dev/null; r7=$?; bash "$X" P1 true 2>/dev/null >/dev/null; r8=$?; bash "$X" P1 true 2>/dev/null >/dev/null; r9=$?
bash "$X" P2 true 2>/dev/null >/dev/null; rp2=$?
[ "$r4 $r5 $r6 $r7 $r8 $r9 $rp2" = "75 0 75 0 0 75 0" ] && ok 4 "fourth refused (75); one grant line = one run; a line '2 ...' = two; another id is not touched" || bad 4 "$r4 $r5 $r6 $r7 $r8 $r9 $rp2"
grep -q "grants/P1" "$S/refuse.txt" && [ "$(grep -c 'refused' "$L/tickets.tsv")" = 3 ] && ok 4b "the refusal names the grant file and each refused ask is logged" || bad 4b "$(cat "$S/refuse.txt")"
# old runs count: a run in the old log before the tickets is part of the three
fresh 3; echo "2026-12-06T10:00:00Z" > "$L/ticket.epoch"
printf '2026-12-06T09:00:00Z\tQ1\t0\t5s\tx\n2026-12-06T09:01:00Z\tgate-Q1\t1\t5s\tx\n2026-12-06T09:02:00Z\tQ1\t1\t5s\tx\n' > "$L/browser-runs.tsv"
bash "$X" Q1 true 2>/dev/null >/dev/null; q1=$?
echo "2026-12-06T09:01:30Z" > "$L/budget.from"; bash "$X" Q1 true 2>/dev/null >/dev/null; q2=$?
[ "$q1 $q2" = "75 0" ] && ok 4c "runs in the old log count (also as gate-<id>); locks/budget.from sets where the count starts" || bad 4c "$q1 $q2"

# 4d. a run asked through the old script counts whenever it ended, also after the tickets began; the ticket script's own rows in the old log are not counted twice
fresh 3
bash "$X" R1 true 2>/dev/null >/dev/null
printf '%s\tR1\t0\t5s\told-script run ended after the switch\n%s\tR1\t1\t5s\tanother\n' "$(date -u +%FT%TZ)" "$(date -u +%FT%TZ)" >> "$L/browser-runs.tsv"
u=$(bash "$X" --budget R1 | sed 's/ browser.*//'); bash "$X" R1 true 2>/dev/null >/dev/null; r=$?
bash "$X" --hold R2 bash -c "bash $X R2 true; bash $X R2 true" 2>/dev/null >/dev/null; u2=$(bash "$X" --budget R2 | sed 's/ browser.*//')
[ "$u" = "R1: 3" ] && [ $r = 75 ] && [ "$u2" = "R2: 1" ] && ok 4d "one ticket run and two old-script runs make three; a held ticket with two steps is one" || bad 4d "[$u] $r [$u2]"

# 5. stop at the first failure by default; --all opts out; a gate's steps are left alone
fresh
a=$(bash "$X" F1 bash -c 'echo "[$PYTEST_ADDOPTS][$BRUN_FAILFAST]"' 2>/dev/null | head -1)
b=$(bash "$X" --all F1 bash -c 'echo "[${PYTEST_ADDOPTS:-}][$BRUN_FAILFAST]"' 2>/dev/null | head -1)
c=$(BRUN_ALL=1 bash "$X" F1 bash -c 'echo "[${PYTEST_ADDOPTS:-}][$BRUN_FAILFAST]"' 2>/dev/null | head -1)
d=$(bash "$X" --gate g1 bash -c "bash $X g1 bash -c 'echo \"[\${PYTEST_ADDOPTS:-}][\$BRUN_FAILFAST]\"'" 2>/dev/null | head -1)
e=$(PYTEST_ADDOPTS="-q" bash "$X" F1 bash -c 'echo "[$PYTEST_ADDOPTS]"' 2>/dev/null | head -1)
[ "$a|$b|$c|$d|$e" = "[-x][1]|[][0]|[][0]|[][0]|[-q -x]" ] && ok 5 "-x by default; none with --all or BRUN_ALL=1; none in a gate's steps; added after the caller's own options" || bad 5 "$a|$b|$c|$d|$e"

# 6. rerun only what failed (real pytest, no browser)
fresh
mkdir -p "$S/proj"; cat > "$S/proj/test_demo.py" <<'EOT'
import pytest
def test_one(): assert True
def test_two(): assert False, 'two is red'
@pytest.mark.parametrize('k', ['sat', 'dark'])
def test_three(k): assert k != 'dark'
def test_four(): assert True
EOT
cd "$S/proj"
bash "$X" D1 python3 -m pytest -q -p no:cacheprovider test_demo.py > "$S/o1.txt" 2>&1; d1=$?
bash "$X" --failed D1 > "$S/o2.txt" 2>&1; d2=$?
bash "$X" --all D1 python3 -m pytest -q -p no:cacheprovider test_demo.py > "$S/o3.txt" 2>&1; d3=$?
bash "$X" --failed --all D1 python3 -m pytest -q -p no:cacheprovider test_demo.py > "$S/o6.txt" 2>&1; d6=$?
bash "$X" --failed D1 python3 -m pytest -q -p no:cacheprovider test_demo.py > "$S/o4.txt" 2>&1; d4=$?
cd "$HERE"
s1=$(grep -E '^[0-9]+ (failed|passed)' "$S/o1.txt" | tail -1); s2=$(grep -E '^[0-9]+ (failed|passed)' "$S/o2.txt" | tail -1)
s3=$(grep -E '^[0-9]+ (failed|passed)' "$S/o3.txt" | tail -1); s4=$(grep -E '^[0-9]+ (failed|passed)' "$S/o4.txt" | tail -1)
s6=$(grep -E '^[0-9]+ (failed|passed)' "$S/o6.txt" | tail -1)
case "$s1|$s2|$s3|$s4|$s6" in
  "1 failed, 1 passed in"*"|1 failed, 4 deselected in"*"|2 failed, 3 passed in"*"|1 failed, 3 deselected in"*"|2 failed, 3 deselected in"*) ok 6 "default stops at the first failure (1 failed, 1 passed); --failed reruns that one alone; --all shows both failures; --failed --all runs the two; --failed alone selects the two and stops at the first";;
  *) bad 6 "[$s1] [$s2] [$s3] [$s4] [$s6] rc $d1 $d2 $d3 $d4 $d6";; esac
grep -q -- "--failed D1" "$S/o1.txt" && grep -q -- "--all D1" "$S/o1.txt" && ok 6b "a red run tells the builder how to ask for each" || bad 6b "$(tail -5 "$S/o1.txt")"
bash "$X" --failed NOBODY > "$S/o5.txt" 2>&1; d5=$?; [ $d5 = 2 ] && ! grep -q NOBODY "$L/tickets.tsv" && ok 6c "--failed with no red run on record uses no run" || bad 6c "$d5"

# 7. the old GATE marker of a gate outside the tickets: builders wait while its writer lives; a stale one is ignored
fresh
sleep 30 & gp=$!; echo "train-9 tier C pid $gp since 00:00:00Z" > "$L/GATE"
bash "$X" M1 sleep 0.2 2>"$S/m1.txt" >/dev/null & sleep 1.5
before=$(wc -l < "$L/ticket-runs.tsv" 2>/dev/null || echo 0)
rm -f "$L/GATE"; wait %2 2>/dev/null; kill $gp 2>/dev/null; wait 2>/dev/null
after=$(wc -l < "$L/ticket-runs.tsv")
[ "$before" = 0 ] && [ "$after" = 1 ] && grep -q "gate outside the tickets" "$S/m1.txt" && ok 7 "a builder waits while the old marker's gate lives, runs when it goes, and is told why" || bad 7 "$before $after $(cat "$S/m1.txt")"
echo "train-9 tier C pid 999999 since 00:00:00Z" > "$L/GATE"
s=$(date +%s); bash "$X" M2 true 2>/dev/null >/dev/null; [ $(( $(date +%s) - s )) -le 2 ] && ok 7b "a marker whose writer is gone does not hold anyone" || bad 7b "waited"
rm -f "$L/GATE"
# 7c. a marker with no pid in it (gate2.sh) left behind by a gate that was killed: ignored once its gate shows no sign of life;
#     honoured while a gate script runs
fresh; export BRUN_GATE_GRACE=2 BRUN_GATEPROC="$S/gate2\\.sh"
echo "WP01 gate2 00:00Z sha abc" > "$L/GATE"; touch -d '5 minutes ago' "$L/GATE"
s=$(date +%s); bash "$X" M3 true 2>"$S/m3.txt" >/dev/null; d=$(( $(date +%s) - s ))
[ $d -le 3 ] && [ -e "$L/GATE" ] && ok 7c "a marker with no pid and no living gate behind it holds nobody (and is left where it is)" || bad 7c "waited $d s $(cat "$S/m3.txt")"
printf '#!/usr/bin/env bash\nsleep 3\n' > "$S/gate2.sh"; bash "$S/gate2.sh" & sleep 0.3
s=$(date +%s); bash "$X" M4 true 2>"$S/m4.txt" >/dev/null; d=$(( $(date +%s) - s )); wait
[ $d -ge 3 ] && [ $d -le 9 ] && grep -q "gate outside the tickets" "$S/m4.txt" && ok 7d "the same marker is honoured while a gate script is alive, then for the grace time, then let go ($d s)" || bad 7d "waited $d s $(cat "$S/m4.txt")"
rm -f "$L/GATE"; unset BRUN_GATE_GRACE BRUN_GATEPROC

# 8. the lock taken directly (the push holder's gate2.sh): its suites stay in front, back to back; the ticket takes the lock only when nobody waits on it
fresh
( for i in 1 2 3; do ( flock 9; echo "direct $i" >> "$S/order.txt"; sleep 0.7 ) 9>"$L/browser.lock"; done ) & sleep 0.3
: > "$S/order.txt.b"; bash "$X" D1 bash -c "echo ticket-D1 >> $S/order.txt" 2>"$S/d1.txt" >/dev/null & sleep 0.2
bash "$X" D2 bash -c "echo ticket-D2 >> $S/order.txt" 2>/dev/null >/dev/null & wait
o=$(tr '\n' ' ' < "$S/order.txt")
[ "$o" = "direct 1 direct 2 direct 3 ticket-D1 ticket-D2 " ] && ok 8 "three suites of a gate that locks directly run back to back, then the tickets in order" || bad 8 "$o"
grep -q "outside the tickets" "$S/d1.txt" && [ -s "$L/outside.tsv" ] && ok 8b "the builder is told, and the direct locker is logged in outside.tsv" || bad 8b "$(cat "$S/d1.txt")"
# 8c. several direct waiters blocked on the lock (the kernel queue of the old script): the ticket waits for all of them
fresh; rm -f "$S/order.txt"
for i in 1 2 3; do ( flock 9; echo "direct $i" >> "$S/order.txt"; sleep 0.6 ) 9>"$L/browser.lock" & sleep 0.15; done
bash "$X" D3 bash -c "echo ticket-D3 >> $S/order.txt" 2>"$S/d3.txt" >/dev/null; wait
o=$(tr '\n' ' ' < "$S/order.txt")
[ "$o" = "direct 1 direct 2 direct 3 ticket-D3 " ] && grep -q "waiting on the lock outside the tickets" "$S/d3.txt" && ok 8c "a ticket gives way to every process already blocked on the lock, and says who" || bad 8c "$o $(cat "$S/d3.txt")"

# 9. the switch: runs asked through the old script before it are all served, unbroken, before any ticket
fresh; rm -f "$S/order.txt"
bash "$S/bin/brun1.sh" O1 bash -c "echo old-O1 >> $S/order.txt; sleep 1.0" >/dev/null 2>&1 & sleep 0.3
bash "$S/bin/brun1.sh" O2 bash -c "echo old-O2 >> $S/order.txt; sleep 0.4" >/dev/null 2>&1 & sleep 0.2
bash "$S/bin/brun1.sh" O3 bash -c "echo old-O3 >> $S/order.txt; sleep 0.4" >/dev/null 2>&1 & sleep 0.2
bash "$X" N1 bash -c "echo new-N1 >> $S/order.txt" 2>/dev/null >/dev/null & sleep 0.2
bash "$X" N2 bash -c "echo new-N2 >> $S/order.txt" 2>/dev/null >/dev/null & wait
o=$(tr '\n' ' ' < "$S/order.txt"); oldrc=$(awk -F'\t' '$2 ~ /^O/ {printf "%s", $3}' "$L/browser-runs.tsv")
[ "$o" = "old-O1 old-O2 old-O3 new-N1 new-N2 " ] && [ "$oldrc" = 000 ] && ok 9 "old-script runs in flight finish first and exit 0; then the tickets in order" || bad 9 "$o rc=$oldrc"

# 10. --hold: one ticket and one run of the budget for a script whose steps call brun.sh; a stale BRUN_TICKET is not trusted
fresh 3
cat > "$S/tierA.sh" <<EOG
bash "$X" H1 sleep 0.2; bash "$X" H1 sleep 0.2; bash "$X" H1 sleep 0.2
EOG
bash "$X" --hold H1 bash "$S/tierA.sh" 2>/dev/null >/dev/null
bash "$X" H1 true 2>/dev/null >/dev/null; h2=$?; bash "$X" H1 true 2>/dev/null >/dev/null; h3=$?; bash "$X" H1 true 2>/dev/null >/dev/null; h4=$?
cls=$(awk -F'\t' '{printf "%s", $8}' "$L/ticket-runs.tsv")
[ "$h2 $h3 $h4" = "0 0 75" ] && [ "$cls" = SSSBBB ] && ok 10 "three steps under one held ticket count as one run (classes $cls)" || bad 10 "$h2 $h3 $h4 $cls"
fresh 3; BRUN_TICKET=4242 bash "$X" H2 true 2>"$S/h.txt" >/dev/null; grep -q "not a live ticket" "$S/h.txt" && [ "$(awk -F'\t' '{print $8}' "$L/ticket-runs.tsv")" = B ] && ok 10b "a BRUN_TICKET that is not live is not trusted: the run takes its own ticket" || bad 10b "$(cat "$S/h.txt")"

# 10c. a hold inside a hold (a gate script that calls gate.sh): no second ticket, no deadlock
fresh 3
timeout 20 bash "$X" --gate g3 bash -c "bash $X --hold g3 bash -c 'bash $X g3 true; bash $X g3 true'" >/dev/null 2>&1; r=$?
cls=$(awk -F'\t' '{printf "%s", $8}' "$L/ticket-runs.tsv"); nt=$(grep -c . "$L/tickets.tsv")
[ $r = 0 ] && [ "$cls" = SSSG ] && [ "$nt" = 1 ] && ok 10c "a held ticket inside a held ticket: one ticket, the steps run, nothing hangs ($cls)" || bad 10c "rc=$r cls=$cls tickets=$nt"

# 11. brun.sh told to stop while its command runs: the command dies with it, the lock and ticket are freed, the next goes
fresh
bash "$X" Z1 bash -c 'echo $$ > '"$S"'/z.pid; sleep 30' >/dev/null 2>&1 & zb=$!; sleep 1.0
bash "$X" Z2 bash -c "echo z2 > $S/z2.txt" >/dev/null 2>&1 & sleep 0.5
kill -TERM $zb; wait 2>/dev/null
zp=$(cat "$S/z.pid"); rcz=$(awk -F'\t' '$5 == "Z1" {print $6}' "$L/ticket-runs.tsv")
! kill -0 "$zp" 2>/dev/null && [ -s "$S/z2.txt" ] && [ "$rcz" = 143 ] && ok 11 "TERM to brun.sh kills its command, logs exit 143, and the next ticket runs" || bad 11 "alive=$(kill -0 "$zp" 2>&1) rc=$rcz"

# 12. the wait told at asking against the wait that happened (three 1 s runs in front, each known from the log)
fresh
for i in 1 2 3; do bash "$X" "E$i" sleep 1 >/dev/null 2>&1; done
for e in E1 E2 E3; do bash "$X" $e sleep 1 >/dev/null 2>&1 & c=$(( ${e#E} )); for i in $(seq 1 40); do [ "$(ls "$L/tickets" 2>/dev/null | grep -c '^[0-9]')" -ge "$c" ] && break; sleep 0.1; done; done   # each has its ticket before the next asks
bash "$X" E4 true 2>"$S/e4.txt" >/dev/null; wait
told=$(awk -F'\t' '$5 == "E4" {print $9}' "$L/ticket-runs.tsv"); was=$(awk -F'\t' '$5 == "E4" {print $10}' "$L/ticket-runs.tsv")
d=$(( told - was )); [ ${d#-} -le 12 ] && grep -qE "3 in front: E1( \(running\))?, E2, E3" "$S/e4.txt" && ok 12 "told ${told}s, waited ${was}s; the ask names who is in front" || bad 12 "told=$told was=$was $(cat "$S/e4.txt")"

# 13. --status and --budget answer without taking a ticket
fresh 3
bash "$X" S1 sleep 8 >/dev/null 2>&1 & sleep 0.5; bash "$X" S2 true >/dev/null 2>&1 &
for i in 1 2 3 4 5 6 7 8 9 10 11 12; do st=$(bash "$X" --status 2>&1); echo "$st" | grep -q "S1  running" && echo "$st" | grep -q "S2  waiting" && break; sleep 0.5; done   # a busy machine starts them late
bu=$(bash "$X" --budget S1 2>&1); wait
echo "$st" | grep -q "S1  running" && echo "$st" | grep -q "S2  waiting" && echo "$bu" | grep -q "1 browser runs used" && ok 13 "status shows the runner and the waiter; budget shows the count" || bad 13 "$st / $bu"

# 14. the command keeps the caller's standard input, output and exit code; a timeout is 124
fresh
o=$(echo hello-in | bash "$X" I1 cat 2>/dev/null | head -1); bash "$X" I1 bash -c 'exit 7' >/dev/null 2>&1; r7=$?
BRUN_TIMEOUT=1 bash "$X" I1 sleep 5 > "$S/t.txt" 2>&1; rt=$?
[ "$o" = hello-in ] && [ $r7 = 7 ] && [ $rt = 124 ] && grep -q 'TIMEOUT(=FAIL)' "$S/t.txt" && ok 14 "stdin passes through; exit code is the command's; a timeout exits 124 and says so" || bad 14 "[$o] $r7 $rt"

# 15. gate.sh on a made-up tree (plain pytest files, no browser): tier A is one ticket and one run, and stops at the first red browser step
if [ -f "$HERE/gate-ticket.sh" ]; then
  fresh 3; cp "$HERE/gate-ticket.sh" "$S/bin/gate.sh"; TR=$S/B77; TH=$TR/tools/explore/theme; mkdir -p "$TH" "$S/B77x"
  : > "$TH/inject.py"; echo 'def test_s(): assert True' > "$TH/test_pilot_static.py"
  echo 'def test_g(): assert True' > "$TH/test_pilot_gridoff.py"; echo 'def test_e(): assert False' > "$TH/test_pilot_events.py"
  echo 'def test_m(): assert True' > "$TH/test_mine.py"
  bash "$S/bin/gate.sh" A "$TR" tools/explore/theme/test_mine.py > "$S/ga.txt" 2>&1; ga=$?
  cls=$(awk -F'\t' '{printf "%s:%s ", $5, $8}' "$L/ticket-runs.tsv"); u=$(bash "$X" --budget B77 | sed 's/:.*//;q'); used=$(bash "$X" --budget B77)
  grep -q "^SKIP.*test_mine.py.*earlier browser step failed" "$S/ga.txt" && [ $ga = 1 ] && [ "$cls" = "B77:S B77:S B77:B " ] && echo "$used" | grep -q "1 browser runs used" \
    && ok 15 "gate.sh A: gridoff green, events red, own test skipped; one held ticket booked to B77 as one run" || bad 15 "rc=$ga cls=$cls $used $(cat "$S/ga.txt")"
  BRUN_ALL=1 bash "$S/bin/gate.sh" A "$TR" tools/explore/theme/test_mine.py > "$S/ga2.txt" 2>&1
  [ "$(grep -c '^PASS.*test_mine.py' "$S/ga2.txt")" = 1 ] && ok 15b "BRUN_ALL=1 gate.sh A runs every browser step" || bad 15b "$(cat "$S/ga2.txt")"
  # tier B: a gate ticket; a builder who asked first but is still waiting goes after the gate
  fresh 3; rm -f "$TH/test_pilot_events.py"
  bash "$X" R1 sleep 1.5 >/dev/null 2>&1 & sleep 0.3; bash "$X" W1 true >/dev/null 2>&1 & sleep 0.3
  GATE_LABEL=train-9 bash "$S/bin/gate.sh" B "$TR" > "$S/gb.txt" 2>&1; gb=$?; wait
  cls=$(awk -F'\t' '{printf "%s:%s ", $5, $8}' "$L/ticket-runs.tsv")
  [ "$cls" = "R1:B gate-train-9:S gate-train-9:G W1:B " ] && [ $gb = 0 ] && [ ! -e "$L/GATE" ] && ok 15c "gate.sh B: one gate ticket, its browser step, then the builder who was waiting ($cls)" || bad 15c "rc=$gb $cls $(cat "$S/gb.txt")"
fi

# 16. for the first hour the script says the change itself at every ask, also a refused one; not in a gate's steps; not after the hour
fresh 1; echo $(( $(date +%s) + 3600 )) > "$L/announce.until"
bash "$X" Y1 true 2>"$S/y1.txt" >/dev/null; bash "$X" Y1 true 2>"$S/y2.txt" >/dev/null; y2=$?
bash "$X" --gate g2 bash -c "bash $X g2 true" 2>"$S/y3.txt" >/dev/null
echo $(( $(date +%s) - 1 )) > "$L/announce.until"; bash "$X" Y3 true 2>"$S/y4.txt" >/dev/null
a=$(grep -c "brun: NEW\|--all <id>\|grant file" "$S/y1.txt"); b=$(grep -c "brun: NEW\|--all <id>\|grant file" "$S/y2.txt"); c=$(grep -c "brun: NEW" "$S/y3.txt"); d=$(grep -c "brun: NEW" "$S/y4.txt")
[ "$a $b $c $d $y2" = "3 3 1 0 75" ] && ok 16 "three lines at an ask and at a refused ask, once for a gate and not for its steps, none after the hour" || bad 16 "$a $b $c $d $y2 $(cat "$S/y2.txt")"

# 17. the command the ticket starts runs ahead of other work: niceness -10, whatever the caller's; locks/priority holds another value
fresh
a=$(bash "$X" Z5 nice 2>/dev/null | head -1); b=$(nice -n 7 bash "$X" Z5 nice 2>/dev/null | head -1)
c=$(bash "$X" --gate g5 bash -c "nice; bash $X g5 nice" 2>/dev/null | head -2 | tr '\n' ' ')
echo 10 > "$L/priority"; d=$(bash "$X" Z5 nice 2>/dev/null | head -1); rm -f "$L/priority"
if [ "$(id -u)" = 0 ]; then [ "$a|$b|$c|$d" = "-10|-10|$(nice) -10 |10" ] && ok 17 "a run and a gate's step run at niceness -10 also when the caller was niced; the gate script itself is left alone; locks/priority changes it" || bad 17 "$a|$b|$c|$d"
else echo "17 SKIP: not root, a negative niceness cannot be set here ($a|$b|$c|$d)"; fi

left=$(ls "$L/tickets" 2>/dev/null | wc -l)
echo "ticket files left behind: $left"
rm -rf "$S"
[ $fail = 0 ] && echo "ALL PASS" || echo "FAILED"
exit $fail
