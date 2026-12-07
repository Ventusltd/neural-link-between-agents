# PF1 numbers for ART-1 (ENGINE-1 phone budget), second cut

PF1, 7 December 2026, about 01:40Z (machine clock). For ART-1's design note (H1's renderer question) and ART-1's
binding numbers. Raw data and scripts on the build machine: /tmp/vk/build/PF1/out/ and /tmp/vk/build/PF1/scripts/.
SendMessage to ART-1 was refused by the session (its write limit), so this file and the ledger carry it.

Trees: live 05bac4e, train/4c-pre 62f03fb, pkg/ART-1 1a87786, pkg/ENGINE-1 6909ce4, pkg/ENGINE-1-D7 06d7a89 and 5d89924.
Places: Thorpe Marsh (53.5755, -1.0894, hdg 240), Cleve Hill (51.3330, 0.9130, hdg 90), Abham (50.4717, -3.7304, hdg
20); 35 degrees down; 25,000 / 2,500 / 1,500 / 500 / 294 / 233 / 100 / 40 m; 390x844.

## Binding numbers
| | number | result |
|---|---|---|
| (a) first load <= 1,200,000 | ENGINE-1 1,097,648; ENGINE-1-D7 1,100,245 (5d89924: 1,101,703); 4c-pre 1,096,828; live 1,239,050 (4b exception) | PASS on candidates |
| (b) Thorpe 294 m frame p90 <= 28 ms, phone profile | browser run 1, software canvas, loaded host, already at q3: ENGINE-1 37.8 (interval p50 50 ms, 20 fps); ENGINE-1-D7 25.3 (33 ms); 4c-pre 63.9 (50 ms); live 20.4 (16.7 ms, 60 fps) | ENGINE-1 FAIL on this host; noisy (bench scale varied 0.64 to 1.48 between pages); interleaved A/B is browser run 2 |
| (c) pylons script time at 300 m <= 4 ms (harness) | Thorpe 294 m, 15 samples x 3 frames: min 0.60 to 0.85 ms, p50 2.0 to 5.4, p90 8.7 to 16.4 (load 10 to 12) | PASS on the minimum |
| (d) frameGiven <= caps.seg; frameTower <= caps.towerSeg | largest 1,841 of 4,000; largest 6,000 of 6,000 (spent at Thorpe 1,500 m and 500 m) | PASS |

## The 2D canvas's ceiling (browser run 1, part B)
Chromium 158 headless, canvas rastered in software (WebGL renderer llvmpipe), 390x844 CSS; each frame ends with a 1 px
read-back so raster is counted; the host's bench took 245 ms against the reference phone's 160 ms, so times are scaled
by 0.715 (the perf suite's convention). Phone-equivalent ms, p50 / p90:
- Strokes, 1.2 px, one stroke call per 250 segments, pixel ratio 1.5. Short 12 px members (lattice): 1,000: 1.7 / 4.2;
  2,000: 7.7 / 9.6; 4,000: 11.9 / 36.8; 8,000: 23.8 / 30.2; 16,000: 45.9 / 50.1; 32,000: 129.7 / 172.4.
  Long 60 px segments (lines): 1,000: 7.4 / 10.9; 2,000: 10.0 / 20.9; 4,000: 15.7 / 30.5; 8,000: 32.3 / 36.1.
  **Segments a frame at 28 ms: about 3,300 to 3,500 by the p90 on this loaded host, about 9,500 short (7,000 long) by
  the median.** Pixel ratio 2: about 3,300 short and 2,300 long by the p90. A glow pass (3 px, alpha 0.5): 2,000
  segments 9.4 / 19.7, 8,000 22.5 / 36.1.
- Ground: a 256 px imagery tile drawn with a tilted transform costs about 1.2 ms at pixel ratio 1.5 (12 tiles 14.1 /
  16.4; 24: 34 / 38; 48: 55 / 64; 96: 112 / 132) and 2 to 4 ms at 2. The page's satellite ground makes 104 to 354
  drawImage calls a frame on 4c and later (118 at 25 km, 164 to 214 at 1.5 to 2.5 km, 330 to 354 at 40 m); live's
  older ground makes up to 640 (2.5 km).
- Occlusion: the 2D canvas has no depth buffer, so occlusion is painter's order plus overdraw. A full-screen
  translucent fill costs about 0.7 ms per layer (8 layers: 5.4 ms at 1.5, 6.6 ms at 2); a half-screen ridge polygon
  0.2 to 2.3 ms; sorting items by depth each frame 2.7 ms for 5,000, 11.5 ms for 20,000, 41 ms for 80,000 (about
  0.6 ms per 1,000).
- What the page asks of it (harness, all layers, full quality): up to 8,374 segments a frame on ENGINE-1 (Thorpe 1,500
  m: pylons 5,854, lines 1,952, horizon 472), 7,256 at Abham 500 m; at the lowest step q3 up to 5,850; 4c-pre at most
  2,864; the national view (600 km) 7,828.
- Reading: on a software canvas at the reference phone, the pylon art's strokes alone (5,000 to 6,300 segments at full
  quality) take about 15 to 25 ms by the median, and the ground's transformed tiles about as much again. In run 1 the
  governor sat at q3 (pixel ratio 1) on every tree, ENGINE-1 at 20 fps at Thorpe 294 m and live at 60. A phone's GPU-
  backed canvas makes drawImage cheap but still tessellates paths on the CPU; a GPU renderer (WebGL, MapLibre GL) would
  draw lines as meshes, the ground as textured terrain and give a depth buffer for occlusion. Not measured: a real
  phone; Safari's engine (WebKit is not installable here).

## Findings
1. Strokes exceed grants: grid about 1.9x (a casing pass and the line), pylons up to 1.47x (their dark edge, drawn at
   q0 and q1 only), horizon 350 to 505 never booked; national view 7,828 stroked against 3,569 booked. The pool books
   what layers ask for; raster follows strokes. At q3 the pylons' strokes fall by their dark edge (q3/full 0.61 to
   0.71); the lines and the horizon do not fall, because the halved pool still covers them.
2. Governor: at 20 fps or uneven frames with 10 ms of script it stepped quality up (q1 to q0, pixel ratio 1.5 to 2), as
   at 60. Fixed in pkg/PF1 ccbc66b (pilot-budget.js endFrame: no rise unless the interval p90 <= 22 ms; steps down
   unchanged; stats().frameGap). There is no step below q3: in run 1 the page stayed under 30 fps at q3.
3. Lazy data: the pylons fetch whole-GB line points (1,692,914 bytes) and outlines (1,180,729) for a 6 km window: 2.87 MB
   raw, 1.12 MB gzip, below 5 km. Tiling by area would bring that to tens of KB.
4. Memory: retained JS heap 47.4 MB at boot (the GridAtlas files), 55.9 MB with the pylons' data (harness, after GC);
   Chromium's own JSHeapUsedSize 25 to 55 MB through the descents.

## Gates (pkg/PF1 on train/4c-pre 6405368)
- ccbc66b pilot-budget.js governor fix + headless/test_pf1_governor.mjs (red on live, 4c-pre, ART-1, ENGINE-1,
  ENGINE-1-D7 06d7a89 and 5d89924; green after).
- 891af2e headless/test_pf1_phone_budget.mjs and 17c7b0d its stroke checks: pool use, tiers, no pylons at tier 2+,
  lazy at 25 km, lazy data <= 3.2 MB, lazy code <= 80 KB, heap <= 64 MB, pylons heap <= 12 MB, pylons script min <= 4
  ms, strokes <= 9,000 at full quality and <= 6,300 at q3. Green on every candidate (xfail: the reserve on 4c-pre; no
  pylons on live); red on five mutations (lazy declaration removed, LOD cut removed, reserve unlimited, dark edge at
  every quality, dark edge twice).
