#!/bin/bash
# BEACONWATCH-52: poll cosmic origin/main for "Drone View Grid Highway" commits newer than $2 (default 3d674be)
cd /home/claude/cosmic
since=${2:-3d674be}
end=$(( $(date +%s) + ${1:-3000} ))
while [ $(date +%s) -lt $end ]; do
  git fetch -q origin 2>/dev/null
  hit=$(git log --format='%h %s' $since..origin/main | grep -i 'grid highway' | head -1)
  if [ -n "$hit" ]; then echo "FOUND $hit"; git log --oneline $since..origin/main; exit 0; fi
  sleep 60
done
echo TIMEOUT; git log --oneline $since..origin/main
