#!/bin/bash
# SHELL-2 browser ticket A: run 1 (start fault + boot, with control) then ART-1's poses before/after (TF8's tool, ART-1's
# bench pinned 8c882a6baa73): thorpe, abham, l132, l275 at 40, 100, 233, 294, 500, 800, 1500, 2500 m (tilt 35) and
# 100, 294, 1500 m at tilts 15 and 60, on Drone View 5 (6a0a960) and on the SHELL-2 tree (2b523de).
bash /tmp/vk/build/SHELL-2/scripts/browser1.sh; r1=$?
export TF8_ROOT=/tmp/vk/build/SHELL-2/vr ART1_BENCH=/tmp/vk/build/TF8/scripts/art1_bench-8c882a6baa73.py
P=40,100,233,294,500,800,1500,2500,100:15,100:60,294:15,294:60,1500:15,1500:60; S=thorpe,abham,l132,l275
python3 /tmp/vk/build/TF8/scripts/vr_sheet-124fc4a.py shoot "a1-dv5-6a0a960@$P/$S" "a1-shell2-2b523de@$P/$S" --budget 420; r2=$?
echo "SHELL-2 browserA: run1 rc=$r1, ART-1 poses shoot rc=$r2"
[ $r1 -ne 0 ] && exit $r1; exit $r2
