#!/bin/bash
# SHELL-2 browser ticket B: TF8's fixed-pose sheet, 20 sites x (the owner's dark view 233 m at 12 deg, 100 m, 500 m,
# 2.5 km, 25 km), on Drone View 5 (6a0a960) and on the SHELL-2 tree (2b523de), in one browser.
export TF8_ROOT=/tmp/vk/build/SHELL-2/vr ART1_BENCH=/tmp/vk/build/TF8/scripts/art1_bench-8c882a6baa73.py
python3 /tmp/vk/build/TF8/scripts/vr_sheet-124fc4a.py shoot dv5-6a0a960 shell2-2b523de --budget 560
