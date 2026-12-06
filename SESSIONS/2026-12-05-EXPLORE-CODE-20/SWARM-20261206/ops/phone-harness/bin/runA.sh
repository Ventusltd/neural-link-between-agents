#!/bin/bash
# main (dd15421): journeys to arrival + reviewer checks; then the WP03 working tree: failure box versus the HUD
cd /tmp/vk/review2/T1
python3 bin/final.py m dismiss,goname,fly,tour > final-main.out 2>&1
echo "WP03 tree: $(git -C /tmp/vk/build/wt/WP03 log --oneline -1 | cut -c1-80) | uncommitted files: $(git -C /tmp/vk/build/wt/WP03 status --short | wc -l)" > final-wp03.out
PILOT_THEME=/tmp/vk/build/wt/WP03/tools/explore/theme python3 bin/final.py w3 fail >> final-wp03.out 2>&1
