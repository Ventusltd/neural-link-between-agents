#!/bin/bash
# SHELL-2 browser run 1 (phone-size Chromium, through brun.sh): SHELL-1a's start-fault case and SHELL-1b's boot test.
#  CONTROL  Drone View 5's own theme (6a0a960, from wt/SHELL-1c-dv5, whose theme/ is 6a0a960's):
#           test_pilot_isolation.py must FAIL (no PILOT.cartridges: no boundary);
#           test_pilot_shell_boot.py should pass (DV5's shell already boots with nothing).
#  AFTER    the SHELL-2 tree (6a0a960 + SHELL-1a/b/c rebased): both files must pass, the start fault included.
# Exit: the AFTER run's pytest exit code; 1 as well if the control's isolation test did not fail.
O=/tmp/vk/build/SHELL-2/runs; mkdir -p $O; CTRL=/tmp/vk/build/SHELL-2/control
rm -rf $CTRL; mkdir -p $CTRL
cp /tmp/vk/build/wt/SHELL-2/tools/explore/theme/test_pilot_isolation.py /tmp/vk/build/wt/SHELL-2/tools/explore/theme/test_pilot_shell_boot.py $CTRL/
BASE=/tmp/vk/build/wt/SHELL-1c-dv5/tools/explore/theme
echo "=== CONTROL isolation: Drone View 5 theme $(git -C $BASE rev-parse --short HEAD) (expected FAIL) ==="
cd $CTRL && PILOT_THEME=$BASE python3 -m pytest -q -p no:cacheprovider -rA test_pilot_isolation.py > $O/b1-control-isolation.log 2>&1; ci=$?
grep -E "^(PASSED|FAILED|ERROR)|AssertionError|passed|failed" $O/b1-control-isolation.log | tail -8
echo "=== CONTROL shell boot: Drone View 5 theme (expected pass) ==="
cd $CTRL && PILOT_THEME=$BASE python3 -m pytest -q -p no:cacheprovider -rA test_pilot_shell_boot.py > $O/b1-control-boot.log 2>&1; cb=$?
grep -E "^(PASSED|FAILED|ERROR)|AssertionError|passed|failed" $O/b1-control-boot.log | tail -6
echo "=== AFTER: SHELL-2 tree $(git -C /tmp/vk/build/wt/SHELL-2 rev-parse --short HEAD) (expected: all pass) ==="
cd /tmp/vk/build/wt/SHELL-2 && python3 -m pytest -q -p no:cacheprovider -rA tools/explore/theme/test_pilot_isolation.py tools/explore/theme/test_pilot_shell_boot.py > $O/b1-after.log 2>&1; ra=$?
grep -E "^(PASSED|FAILED|ERROR)|AssertionError|passed|failed" $O/b1-after.log | tail -10
echo "SHELL-2 browser1: control isolation rc=$ci (want non-zero), control boot rc=$cb, after rc=$ra"
[ $ci -eq 0 ] && { echo "SHELL-2 browser1: CONTROL DID NOT FAIL: the test does not catch a missing boundary"; exit 1; }
exit $ra
