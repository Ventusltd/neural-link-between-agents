# NEXT: VR-1, and Drone View 5 frozen by 03:00Z, published by 04:00Z (owner addendum 60)

Kept by H2 (what and how). **Pass 10, 01:30Z by GitHub's clock** (the machine clock equals GitHub's Date header; the coordinator's stated times run about 10 min ahead). The coordinator reads this table at every check-in, because agents cannot message the coordinator until the owner writes again.
**Convention (01:25Z):** a lane that needs a push or a merge writes `/tmp/vk/build/<ID>/PUSH-ME` (cosmic) or `MERGE-ME` (another repo): branch, sha, parent, files, proof, way back. H2 lists every request in the "request" column below, at each pass. The coordinator pushes as WP01 (Z2 has stopped).

## Requests waiting for the coordinator (in the order H2 suggests)
| # | file | what | proof | cost | suggestion |
|---|---|---|---|---|---|
| 1 | (I3 hand-over, no file yet) | **4c** = train/4c-pre 6405368: B14 first load, B06 ground, A6, N4/ART-1 pylons, on main 05bac4e | ci.sh GREEN, 0 broken, 16 expected; CVAA GREEN 470/472; browser run 2: 26 passed; one red, the A6 horizon ink seam 0.512 > 0.45 (Z2: keep A6 and name it) | 1 deploy (~20 min if full) | Push first, about 01:35. Preview generation, then the pointer move. I3 writes PUSH-ME |
| 2 | LIDAR-1/PUSH-ME 01:22 | pkg/LIDAR-1-UNPACK 3ccc464 (parent 05bac4e): explore-code.yml unpacks release `lidar-tr06` into _site/lidar/, and is fail-safe when the release is missing | prove_unpack 8/8 (a mutated step fails 6/8); tools/explore/ci 27 passed; seal verified after every case | 1 full deploy (it changes explore-code.yml) | Push alone, right after 4c's deploy ends (about 01:56), so TR06 data is served before the 02:30 cut. Way back: revert 3ccc464 |
| 3 | IG5/PUSH-ME 01:23 | pkg/IG5 b267599 (ff from 05bac4e): drone-view-browser.yml only: suites with Pillow/numpy, walk-mode suite, live Esri check, satellite picture sheet | actionlint per earlier runs; not in the deploy path | Every push to main runs explore-code too (IG6's fast path covers pilot* files only, so a workflow-only push means a full rebuild) | Option A: ride in 4c's push (a different workflow file; it does not change the site; it saves 20 min). Option B: alone at about 02:20. Coordinator decides; "one by one" (NIGHT item 3) argues for B |
| 4 | GE1/MERGE-ME 01:25 (globalgrid2050) | merge #253 (guard), then #258 (walk-fix candidate 202612070054, which contains #256), then close #256 | the guard verifies 14 protected trees; size-guard, gate and preserve-grid-explorer green (01:30Z); browser run 6 A-E, G PASS; TF4 7/7, TF20 10/10; **probe H (walk=1, bearing, back from Drone View) not yet run: brun ticket 104, near 02:00Z** | another repo, its own deploy | Merge #253 now (no wait). Merge #258 once probe H passes, because Drone View 5's "Walk here" depends on walk=1/bearing/back. latest/ and the homepage stay on 202612062324 until promoted separately |

## What Drone View 5 freezes at 03:00Z (NIGHT.md 00:55Z list plus the coordinator's additions)
| item | stream | owner | state at 01:30Z | request | lands by |
|---|---|---|---|---|---|
| 4c pylons with ART-1's lattice and black-frame fix | A | I3 | train/4c-pre 6405368 green except the A6 seam (named) | hand-over due (row 1) | 4c live 01:55 |
| ENGINE-1 facade (only if pictures are byte-identical) | A | ART-1 | pkg/ENGINE-1 1db60d3, grid-engine.mjs 0.1.2, layer hooks for TF15 (addendum 62); design section 5 now says rasters and polygons, no glTF until a GPU module exists | none yet | READY 02:15 |
| TF1 offline ground: slate, haze, "Dark navigator" view, label | A | TF1 | pkg/TF1-ground 6939d7b on 4c 6405368, test_ground 20/20, ci.sh p3 queued; told the coordinator at 01:21Z | READY for I3 | in, once ci is green |
| TF2 placement fix: lines 7-10 px off from 25 km (pilot-zoomout.js keeps a vertex every 1.5/6/12 km) | A | TF2 | finding 01:18Z; fix given by the coordinator 01:05Z | none yet | READY 02:15 |
| D7: only what is seen animates; 220 kV | A | D7 | READY, ci GREEN 00:41Z | none | in |
| Cleve Hill TR06 measured ground, on by default in its square, "survey years vary" | B | LIDAR-1 | data released (run 47726047913, 01:05Z, 19.0 MB tiles); relief package READY for I3 | PUSH-ME (row 2) | unpack live by about 02:16; relief into 5-vr by 02:30 |
| LiDAR substation models | B | LIDAR-1 | data-grid-gb run 47722099392, step 7 "Fetch and build (rule R5 pacing)" running since 00:23:56Z (66 min) | none | **not in Drone View 5**; the morning note must not claim them |
| "Walk here" into Grid Explorer walk at the same place and heading, with a way back | C | GE1 (TF4, TF7 under it) | cosmic wt/GE1 d252cba "Walk here" row; TF15 01:24Z: GridAtlas, Drone View, Walk here, then Back restores the exact pose (headless, with GE1 d252cba and TF15's fix) | MERGE-ME (row 4) for the walk build; cosmic package to I3 | READY 02:30, if I3 takes it by 02:45 |
| TF20 "not live" on substation and line cards | owner order | TF20 | pkg/TF20 d760170 + pilot.js hunk | READY | in |
| PO1 badges, streaks, praise out of Explore Code | owner order | PO1 | pkg/PO1 f452b16 READY | none | in |
| A5 (GridAtlas arrives at the right height; the way back) + TF15 back-label f7e70f2 | owner order | I3 | re-apply on 4c in progress | none | in |
Named: homepage listing, I4 or the coordinator (Z2 has stopped); morning summary I4; TF4 under GE1.

## Deploy windows, GitHub clock (each full deploy is about 20 min; one at a time)
01:35 4c (+ IG5 if option A) | 01:56 LIDAR unpack | (02:20 IG5 if option B) | 02:15-02:45 I3 assembles train/5-vr, ci.sh, browser gate, ART-1 sheet | **03:00 freeze** | 03:05 push Drone View 5 as a preview, check on its own link | by 03:25 pointer move | 03:41 scheduled full rebuild: must keep the pointer and seal | after about 04:00: I4 read-back, sheet, LIVE-LOG, homepage.

## Stuck or at risk
- **Z2 stopped.** The push holder is the coordinator alone, so the homepage listing needs a name (I4 suggested).
- **GE1's probe H** (walk=1/bearing/back) is queued on the one browser seat for about 02:00. If it slips past 02:30, the "Walk here" link waits for Drone View 6, or ships pointing at 202612062324 with an honest note.
- data-grid-gb run 47722099392: 66 min in fetch and build. It is not needed for Drone View 5. LIDAR-1 to say whether R5 pacing explains it.
- The browser seat is the narrowest resource from 02:00 to 03:00 (GE1 probe H, I3's 5-vr gate, ART-1's sheet). The coordinator should rule its order: I3's gate first.

## ChatGPT's independent reviews (hourly; evidence, never authority)
| note | checked against code | adopted | declined or unverified |
|---|---|---|---|
| reviews/CHATGPT-LIDAR-1-LETTER-20261207.md | s1 true (TR06 is EA Composite DTM, fetch_dtm.py:5). s2: the same five sites as the study. s3 true (a mosaic, and sources.json has no year). s4: sha256 per file, OGL credit. s5 true (pilot.js:85 is 2D canvas, no WebGL; the study planned glTF) | s1, s3 ("survey years vary"), s5 (ART-1 design section 5: rasters and polygons), s6 (versioned releases: done, release lidar-tr06), s8 as LIDAR-1's acceptance | s4 R5 rule text UNVERIFIED (repo not enabled); data-grid-gb's step says "rule R5 pacing". Nothing declined |
No new ChatGPT note since (checked 01:24Z).
