#!/bin/bash
# SHELL-2 browser ticket C: a second take of both builds at the cells of tickets A and B that differed, so that
# before-against-before (the rig's noise) can be set beside before-against-after. Sites are byte-identical copies:
# n-/n2-dv5-6a0a960 = dv5-6a0a960; n-/n2-shell2-cc25e14 = shell2-2b523de (same theme files).
export TF8_ROOT=/tmp/vk/build/SHELL-2/vr ART1_BENCH=/tmp/vk/build/TF8/scripts/art1_bench-8c882a6baa73.py
P=40,100,233,294,500,800,1500,2500,100:15,100:60,294:15,294:60,1500:15,1500:60; S=thorpe,abham,l132,l275
Q=dark,100,500,2500,25000; T=littlebrook,rochdale,burwell,thorpe,abham
python3 /tmp/vk/build/TF8/scripts/vr_sheet-124fc4a.py shoot "n-dv5-6a0a960@$P/$S" "n-shell2-cc25e14@$P/$S" "n2-dv5-6a0a960@$Q/$T" "n2-shell2-cc25e14@$Q/$T" --budget 560
