# PF1 numbers for ART-1 (ENGINE-1 phone budget), third cut

PF1, 7 December 2026, about 02:25Z (machine clock). For ART-1's design note (H1's renderer question) and binding
numbers. Raw lines and scripts on the build machine: /tmp/vk/build/PF1/out/ (measure-*.jsonl, browser-1.jsonl,
browser-2.jsonl) and /tmp/vk/build/PF1/scripts/. SendMessage to ART-1 was refused by the session (its write limit), so
this file and the ledger carry the numbers. Correction to the second cut: the canvas ceiling is about 9,000 segments,
not 3,300 (that p90 was the host's load; three later measurements agree).

Trees: live 05bac4e; train/4c-pre 62f03fb and a3a7650 (with ART-1 65d9500); pkg/ART-1 1a87786; pkg/ENGINE-1 6909ce4;
pkg/ENGINE-1-D7 06d7a89 and 5d89924. Places: Thorpe Marsh (53.5755, -1.0894, hdg 240), Cleve Hill (51.3330, 0.9130,
hdg 90), Abham (50.4717, -3.7304, hdg 20); 35 degrees down; 25,000 to 40 m; 390x844 @3x.

## Binding numbers
- (a) First load <= 1,200,000: ENGINE-1 1,097,648; ENGINE-1-D7 1,100,245 / 1,101,703; 4c-pre 1,096,828. PASS.
- (b) Thorpe 294 m frame p90 <= 28 ms at the phone profile: not decidable on this machine. In browser run 2 the host's
  bench took 413 to 906 ms against the reference phone's 160, so scaled times are rough. What is robust is the ratio,
  measured interleaved (all four trees in each round, other pages frozen, quality pinned): ENGINE-1 costs 1.3 to 5.4
  times live per frame at q1 (pixel ratio 1.5; medians 144 against 54 ms raw) and 1.5 to 3.0 times at q3; train 4c
  without ART-1 1.1 to 3.3 times. In run 1 (governor free) ENGINE-1 sat at q3 at 20 fps while live ran at 60.
- (c) Pylons script time at 300 m <= 4 ms (harness, 15 samples x 3 frames): min 0.58 to 0.85 ms; p50 2.0 to 5.4; p90 8.7
  to 16.4 (load 8 to 12). PASS on the minimum.
- (d) frameGiven <= caps.seg (largest 1,841 of 4,000) and frameTower <= caps.towerSeg (largest 6,000 of 6,000). PASS.

## The 2D canvas's ceiling (software raster, scaled to the reference phone)
Chromium 158 headless, WebGL renderer llvmpipe; 390x844 CSS; a 1 px read-back ends each frame so raster counts.
- Strokes (1.2 px; one stroke call per 250 segments): 8,000 short (12 px) segments take 21.8, 23.8 and 25.0 ms at pixel
  ratio 1.5 in three measurements (run 1 median, run 2 start and end); 8,000 long (60 px) 17.2 to 32.3. About 2.9 to 3.1
  ms per 1,000, so **about 9,000 segments fill a 28 ms frame at pixel ratio 1.5, about 12,000 at 1**, with nothing else.
- Ground: a 256 px tile drawn with a tilted transform takes about 1.2 ms at pixel ratio 1.5 (12 tiles 10.9 to 15.2 ms;
  24 tiles 21.6 to 29.5) and 0.3 to 0.6 ms at 1. The page's ground makes 104 to 354 drawImage calls a frame (strips of
  tiles); the harness counts exactly what Chromium counts.
- Occlusion: no depth buffer: painter's order plus overdraw. A full-screen translucent layer about 0.7 ms; a half-screen
  ridge polygon 0.2 to 2.3 ms; a depth sort each frame about 0.6 ms per 1,000 items (20,000: 11.5 ms; 80,000: 41 ms).
- What the page asks: up to 8,374 segments a frame at full quality (ENGINE-1, Thorpe 1.5 km), 5,850 at q3; train 4c
  without ART-1 at most 2,864; the national view 7,828. So ENGINE-1's strokes alone fill a software canvas's 28 ms frame
  at pixel ratio 1.5 before the ground is drawn; at q3 (pixel ratio 1) the strokes take about half of it.
- A phone's GPU-backed canvas makes drawImage cheap but still tessellates paths on the CPU. A GPU renderer (WebGL,
  MapLibre GL) draws lines as meshes and the ground as textured terrain, with a depth buffer for occlusion. A real phone
  (Safari) is what settles it; WebKit is not installable here.

## Findings
1. The governor raised quality (pixel ratio 1.5 to 2) at 20 fps and with uneven frames when the script worked 10 ms, as
   at 60. Fixed in pkg/PF1 46bbc8b (pilot-budget.js endFrame only: a rise needs the interval p90 <= 22 ms; steps down
   unchanged; stats().frameGap). headless/test_pf1_governor.mjs fails on every tree without it, including a3a7650.
   Open for you: a step down when frames are slow but the script is light (raster-bound) would change pictures on slow
   phones, so it needs your ruling; it is not in the package.
2. Strokes exceed grants: grid about 1.9x (a casing pass), pylons up to 1.47x (the dark edge, at q0 and q1 only),
   horizon 350 to 505 never booked; national view 7,828 against 3,569 booked. At q3 only the pylons' dark edge goes.
3. Lazy data: whole-GB line points (1,692,914 bytes) and outlines (1,180,729) for a 6 km window: 2.87 MB raw, 1.12 MB
   gzip, below 5 km. Tiling by area would bring that to tens of KB.
4. 4c's ground (B06's tile windows) makes twice live's drawImage calls at 40 to 100 m (Thorpe 40 m 332 against 164;
   Abham 40 m 354), and far fewer at 1.5 to 2.5 km (164 to 214 against 510 to 640). For TF1 too.
5. Memory: retained JS heap 47.4 MB at boot (the GridAtlas files), 55.9 to 56.8 MB with the pylons' data; Chromium's
   JSHeapUsedSize 18 to 55 MB. Animations are time-based: the pylons' rise ends at 5.58 s at 60 fps, 5.65 s at 20, 5.68 s
   uneven (harness, Thorpe 1.5 km to 294 m, D7's 5d89924).
6. The Grid Highway layers (dark=10, darkg=wire, effects) add strokes: Thorpe 1.5 km 10,540 a frame on ENGINE-1 (10,471
   on ENGINE-1-D7 4e5e131: pylons 5,424, dark grid 1,953, grid 1,952, flow 534), above the canvas ceiling before the
   ground. The PF1 gate covers the default view only; the dark view's limit needs your ruling.
7. The governor fix in Chromium (browser run 3, control on the old build): with the main thread held 40 ms a frame
   outside the page's own frame (frames about 43 ms apart, page work 0.5 to 0.7 ms), a3a7650 rose to q0 (pixel ratio 2)
   at 2.8 s and the package held q1; with room (frames 16.6 ms) both rose (4.25 s and 5.25 s).

## Live Drone View 5 (main 5e6c11a, generation 202612070246-a6ce9a7): the new baseline
First load 1,116,845 of 1,200,000. Lazy code 77,946: pilot-pylons.js 51,697 (below 5 km), pilot-ground.js 20,938 (above
9 km, so at boot from 25 km), pilot-walkhere.js 5,311 (after 3 s). Lazy data on a descent 2,868,888 (unchanged). Draw
counts equal ENGINE-1's at all 24 poses (strokes up to 8,374, ground drawImage up to 354). Retained heap 47.6 MB at boot,
56.2 MB at 40 m. test_pf1_phone_budget 13 passed; test_pf1_governor fails (the governor fault is live). Main merged with
pkg/PF1 (clean): headless run.mjs 23 files, 0 failed; both PF1 gates green.

## Browser run 4, on a quiet machine (about 04:00Z; load 0.6 to 4.1; bench 107 to 185 ms against the phone's 160)
Interleaved, quality pinned, Thorpe Marsh, Chromium 390x844 @3x, raw ms (scale 0.87 to 1.49, so raw is close to the
reference phone):
- 294 m, q1 (pixel ratio 1.5, a phone's start): live Drone View 5 work p50 36 to 49, p90 49 to 73; frame interval p50
  50 ms (20 fps). Drone View 5 with PF1: the same within noise. Old live 4b (no pylons): p50 about 22, p90 27 to 37;
  interval 33 ms (30 fps). **ART-1's binding number (b), p90 <= 28 ms, fails for live Drone View 5 at q1 in every
  round** on a software canvas at about the reference phone's speed.
- 294 m, q3 (pixel ratio 1, the lowest step): Drone View 5 p50 16 to 25, p90 26 to 31; interval p50 17 to 33 ms. At the
  edge of 28 ms; the governor's lowest step brings it to about 30 fps.
- 1,500 m, q1: Drone View 5 p50 40 to 64, p90 66 to 100 (old live p90 45 to 58); q3: p50 20 to 27, p90 32 to 38.
- Canvas alone (same run): 8,000 short segments 19.1 to 25.1 ms at pixel ratio 1.5 (so about 9,000 to 10,000 in 28 ms);
  12 tilted tiles 12.3 to 14.6 ms (about 1.0 to 1.2 ms a tile).
A phone's GPU canvas may do better; a real phone was not measured, and WebKit is not installable here.

## Gates (pkg/PF1, 6 commits on train/4c-pre d84fb97, head 6d0c732, governor fix 2e79094; not pushed)
- headless/test_pf1_governor.mjs (with the fix): 60 fps / 40 ms steps down at 2 s and 4 s; 20 fps / 40 ms the same;
  60 fps / 10 ms rises after 4 s; 20 fps / 10 ms and uneven / 10 ms never rise; 20 fps / 20 ms holds.
- headless/test_pf1_phone_budget.mjs (tests only), 13 checks at 24 poses: pool and reserve use; tiers 4/2/1/0; no pylons
  at tier 2+; pylons at 1.5 km and below; nothing lazy fetched at 25 km; lazy data <= 3.2 MB; pilot-pylons.js <= 80 KB;
  heap <= 64 MB; pylons heap <= 12 MB; pylons script minimum <= 4 ms; strokes <= 9,000 at full quality and <= 6,300 at
  q3; ground drawImage <= 380. Green on 4c-pre (both heads), ART-1, ENGINE-1, ENGINE-1-D7 (both); live fails the ground
  check (640 at 2.5 km). Red on five mutations of ENGINE-1.
