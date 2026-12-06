# WIDE-132 (builder B11, Opus): a voltage the visitor has switched on is drawn at every height

Why: owner addendum 21 (../briefs/OWNER-BRIEF-WITH-ADDENDA.md), with addenda 22 and 23. At 302,973 m with "132 kV lines" switched on and loaded, the live build draws no 132 kV line. GridAtlas draws every voltage at every zoom (contact sheet /tmp/vk/vid4/g01.jpg). Drone View may thin and dim from high up. It may not drop a layer the visitor asked for.

## Facts (train 3 tree /tmp/vk/hwy/wt at f7d2096; the same rules are live at cosmic 1b975ca)
- pilot.js:222 lodOf(agl, spd): level 0 under 800 m, 1 under 2,500 m, 2 under 6,000 m, 3 under 25 km, 4 under 150 km, 5 above; speed over 300 km/h lifts it to at least 1, over 900 km/h to at least 2.
- pilot-grid.js:173-175 lodKinds: level 3 and above draws 400 and 275 kV only; level 2 adds 132; levels 0 and 1 add 66. pilot-grid.js:177-181 clampBox: never more than about 100 km round the camera.
- pilot.js:865: from level 4 a layer that is not `wide` is not drawn, so the grid module stops at 25 km.
- pilot-zoomout.js:28 KINDS = ['400', '275']; :30 LVL (vertex step 1,500 m at level 4, 6,000 m at level 5); packLines from :41; load from :78 (the grid module's own sources through P.data.fetchJSON with cache); kindOn from :97 (reads localStorage 'p-grid-on'); the draw loop at :141.
- pilot-budget.js:55-77 (WP14, commit 4315227): each level has `kinds` (full strokes) and `thin` (one thin stroke each); kinds + thin is all four voltages at every level; THIN = 1 px, alpha 0.5, no glow; takeThin(id, n) gives from a reserve (thinSeg) and then from what the shared pool has left; thinSnapM is 5 km at level 4 and 10 km at level 5. WP14's counts (../reports/WP14.md lines 33-51 and 80): 132 kV is 5,617 segments country-wide at 2.5 km spacing, 2,672 at 5 km, 1,215 at 10 km; 66 kV 829, 355, 167.
- Nothing calls takeThin. grep finds it only in pilot-budget.js. That is the whole defect: the allowance exists and no drawing module asks for it.

## Build
1. pilot-zoomout.js is yours for this order. When the visitor has 132 or 66 kV switched on, the wide layer draws it: packed once per level from the grid module's own source through the same memoised fetch (no second download; if pilot-grid.js already holds the parsed lines, share them rather than parse twice, and say what memory you measured), one thin stroke per voltage in its GridAtlas colour, under 275 and 400 kV, segments taken with PILOT.budget.takeThin so that a spent pool drops 66 kV first, then 132, never 400 or 275. Never fetch 132 or 66 kV unless it is switched on. While it loads the row says so, as it does today ("loading 2.8 MB").
2. Judge the spacing by eye at phone size against the GridAtlas sheet: 10 km spacing at 150 to 300 km may read as zigzags. If a finer spacing fits the frame, measure it and propose the numbers; pilot-budget.js is not yours, send a hunk.
3. pilot-grid.js is not yours (WP15B is working in it). Send a hunk, /tmp/vk/build/B11/HUNKS/pilot-grid.js.diff: kinds and thin kinds come from PILOT.budget.caps(v) when the budget module is there (today's table as the fallback), thin kinds drawn as one thin stroke with takeThin, so 132 kV draws in full up to 25 km and 66 kV thinly above 2,500 m. The small print at :368 ("far away only the higher voltages draw") is replaced by a sentence that is true after your change, in plain words.
4. Never drop without words. If the pool cannot give a switched-on voltage any segments at some height, its row says so at that moment in plain words. Unknown, never zero: never let an empty map imply there are no lines.
5. Defaults do not change: 132 and 66 kV stay off until switched on. Picking a thin line from high up is not required.

## Tests
- No browser: for each of the six levels and each of the four voltages, kinds + thin contains it; pilot-zoomout.js and the pilot-grid.js hunk take their kinds from the caps; takeThin has at least one caller.
- One browser test, test_pilot_wide_kinds.py: with 132 kV switched on, ink in the 132 kV colour is on the canvas at 13 km and at 300 km over 52.5, -1.5; with it off there is none; the same for 66 kV at 4 km and 300 km. Assert on ink, not on internal counters.
- Frame time before and after at levels 3, 4 and 5 with all four voltages on, at phone size, with WP14's harness (test_pilot_hwy_perf.py). Report the numbers. Three browser runs at most, through /tmp/vk/build/bin/brun.sh.
- The same test in GridAtlas (addendum 23): say in your report what GridAtlas shows at the same two heights' worth of zoom, from the contact sheet; you need no browser for it.

## Base and delivery
Worktree /tmp/vk/build/wt/B11, branch pkg/B11, cut from the train 3 tree's head (git -C /tmp/vk/hwy/wt rev-parse HEAD), because takeThin lives there and not on base/2. pkg/B04 (7c4c027) changes other parts of pilot-zoomout.js (Back down, the address): keep your diff to the kinds, the packing and the draw loop, try a merge against pkg/B04 before READY and say in READY whether it is clean. Only WP01 pushes. For the first train after you are READY.


## Added 1828Z: this order takes the line part of WP19
The execution scope already holds a package for this, never started: WP19 "Whole network from height: 132 and 66 kV and all substations aggregated, coastline wire" (/tmp/vk/scope/PACKAGES.json, id WP19; it depends on WP14 and WP15 and names pilot-zoomout.js). B11: read WP19's prompt there before you build, and take from it what it says about 132 and 66 kV lines from height. Build the lines only. The aggregated substations and the coastline wire stay with WP19, which will start from your branch.
