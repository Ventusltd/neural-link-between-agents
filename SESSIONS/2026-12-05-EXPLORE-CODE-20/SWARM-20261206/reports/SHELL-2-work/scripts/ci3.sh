#!/bin/bash
# SHELL-2: ci.sh at priority 3 on a tree, with the pylons data exported (coordinator's brief for SHELL-2)
# usage: ci3.sh <tree> <label>
tree=$1; label=$2
export LINE_POINTS=/tmp/vk/build/I3/lp/data/line-points/202612061900
export PYLONS_FP=/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json
export CI_PRIORITY=3 CI_LOCK_WAIT=10800 CI_OUT=/tmp/vk/build/SHELL-2/ci-$label.d
echo "SHELL-2 ci3: $label tree $tree head $(git -C $tree rev-parse HEAD) queued $(date -u +%FT%TZ)"
cd /tmp && nice -n 10 bash /tmp/vk/build/wt/L01/tools/explore/theme/ci.sh "$tree"
rc=$?
echo "SHELL-2 ci3: $label rc=$rc ended $(date -u +%FT%TZ)"
exit $rc
