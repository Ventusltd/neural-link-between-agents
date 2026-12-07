# PF1 numbers for ART-1 (ENGINE-1 phone budget), first cut

PF1, 7 December 2026, about 01:20Z (machine clock). For ART-1's design note and binding numbers. Raw data and scripts:
/tmp/vk/build/PF1/out/ and /tmp/vk/build/PF1/scripts/ on the build machine. SendMessage to ART-1 was refused by the
session ("agents have written as often as they may"), so this file and the ledger carry it.

Method: A2's headless harness, 390x844, 35 degrees down at the bench's headings, poses 25,000 / 2,500 / 1,500 / 500 /
294 / 233 / 100 / 40 m at Thorpe Marsh (53.5755, -1.0894, hdg 240), Cleve Hill (51.3330, 0.9130, hdg 90) and Abham
(50.4717, -3.7304, hdg 20); real pinned data (GridAtlas atlas-v9, line points gridatlas@e8a8017, outlines
globalgrid2050@9a12d0e2). Trees: live 05bac4e, train/4c-pre 62f03fb, pkg/ART-1 1a87786, pkg/ENGINE-1 6909ce4,
pkg/ENGINE-1-D7 06d7a89. Script time is this loaded 2-core host's, into a recording canvas: relative, never a phone's.

## Binding numbers
- (a) First load (B14's measure of the served site): ENGINE-1 1,097,648; ENGINE-1-D7 1,100,245; 4c-pre 1,096,828; live
  1,239,050 (live's own test still sums sources under the 4b exception). PASS on every candidate.
- (c) Pylons script time, Thorpe 294 m, 15 samples of 3 frames: min 0.60 ms, p50 4.95, p90 16.4 at load 10.8 (other runs
  p50 2.0 to 3.6). Gate on the minimum (load only adds time). PASS.
- (d) frameGiven <= caps.seg at all 24 poses (largest 1,841; the shared pool never binds at these poses); frameTower <=
  caps.towerSeg (largest 6,000). The reserve is spent at Thorpe 1,500 m (5,000 of 5,000) and 500 m (6,000 of 6,000).
- (b) Thorpe 294 m frame p90 at the phone profile: browser run 1 (below when it lands).

## Findings
1. Strokes exceed grants. Stroked/granted segments per layer: grid about 1.9x (Thorpe 1.5 km 1,952/1,050), pylons up to
   1.47x (Cleve 1.5 km 3,227/2,198; Abham 500 m 6,548/5,676), horizon 350 to 505 never booked. National view 600 km:
   7,828 stroked against 3,569 booked. Total stroked at Thorpe 1.5 km: about 8,400 on ENGINE-1, at most 2,900 on 4c-pre.
2. The governor stepped quality UP (q1 to q0, pixel ratio 1.5 to 2, 1.78 times the pixels) at 20 fps and with uneven
   frames when the script works 10 ms, exactly as at 60 fps. Fixed in pkg/PF1 ccbc66b (pilot-budget.js endFrame only);
   headless/test_pf1_governor.mjs is red before and green after; merges cleanly onto pkg/ENGINE-1 and pkg/ENGINE-1-D7.
3. Lazy data: below 5 km the pylons fetch whole-GB line points (1,692,914 bytes) and outlines (1,180,729): 2.87 MB raw,
   1.12 MB gzip, for a 6 km window. Tiling by area would bring it to tens of KB.
4. Memory: retained JS heap 47.4 MB at boot (the GridAtlas files), 55.9 MB with the pylons' data; ENGINE-1 equals 4c-pre.
5. Level of detail: tier 4 at 25 km, 2 at 2.5 km, 1 at 1.5 km, 0 at 500 m and below on every tree; no pylon stroke at
   tier 2 and above; pilot-pylons.js not fetched at 25 km.

## The 2D canvas's ceiling (browser run 1)
Pending.
