# TF2: placement accuracy in the model (VR-1 part A)

Lane TF2 of TESTFIX-20, narrowed at 00:35Z by owner addendum 59 (orders/VR-1.md) to placement accuracy: lines, pylons, substations and REPD against the data files in 10 km windows at Thorpe Marsh, Cleve Hill, Bicker Fen, Abham and Beauly, on train 4c and the ENGINE-1 previews. Times are by the machine clock, 7 December 2026.

## For the owner, in four lines
- Substations, REPD pins and pylons stand exactly on the points in the data files at every height we tried.
- From 2.5 km up the lines were drawn as much as 150 m to one side of where they really run, so they missed the line visible in the satellite picture. From 25 km up they were 7 to 10 pixels out. Both are fixed in pkg/TF2-2, and the lines now sit on their mapped route.
- For a short time the engine preview showed pylons beside their line at 2.5 km. ART-1 fixed that by keeping pylons below that height until pkg/TF2-2 is in.
- Nothing is taken away. The fix even draws a little more of the 132 and 66 kV network from high up.

## How it was measured
A2's headless harness runs the page's own scripts with the real GridAtlas atlas-v9 files and the tree's REPD source. Journey `headless/journeys/placement.mjs` (pkg/TF2-2; copy in reports/TF2-work/) projects every file point with the page's own camera and compares it with what each layer drew. It runs at 60, 20 and uneven frame rates (0 to 120 ms gaps, fixed sequence).
- SUBS: each substation marker sits on its own file point (1 px).
- LINES: each stroked vertex at 300 m and 1 km is on a file vertex of its voltage (1 px).
- REPD: each pin sits on its project's point (1 px).
- PYLONS: each tower stands on a mapped point of its own voltage (0.5 m), carries the highest voltage through that point, and never stands on a substation's own point.
- ON LINE: every standing pylon is within 3 px of its own voltage's stroke (600 m, 1.5, 2.5 and 4 km).
- ROUTE: lines are within 20 m of the mapped route at 2.5 to 8 km, within 1.5 px at 26 and 80 km, and within 3.5 px at 160 km.
Not proved: terrain (the harness has none), pixels, satellite registration, and frame time on a phone.

## Findings
1. pkg/ART-1 5525c43 ("pylons to 6 km") stood pylons up to 25.6 px (about 120 m) beside their line at level of detail 2, because the grid draws its simplified copy there. ON LINE gave 39 reds across all five sites. ART-1 fixed it in 1a87786 by keeping pylons below level 2. not a vaccine: geometry against the data needs the page in the harness.
2. pilot-grid.js, 2.5 to 25 km: the copy kept a vertex every 450 m and cut bends. Lines were up to 154 m off their route (Beauly 132 kV 154 m, Thorpe Marsh 400 kV 135 m). Fix: Douglas-Peucker 15 m with no chord over 1.5 km; the worst is now 10 to 13 m. not a vaccine: as 1.
3. pilot-zoomout.js, 25 km up: 400/275 kV kept a vertex every 1.5, 6 or 12 km, and the 132/66 kV packs used Douglas-Peucker at 500 m or coarser. At 26 km that gave 7 to 10 px; at 160 km, 6.5 px. Fix: Douglas-Peucker at 40 m, 1 km and 3 km, plus thin packs at 40 m and 150 m chosen by height. Now 0.8 px at 26 km, 0.9 at 80 km, 3.4 at 160 km (Beauly) and 1.3 at 400 km. The budget grants every want, and no new thinning words appear. not a vaccine: as 1.
4. pilot-budget.js snapM and thinSnapM have no reader in any module. not a vaccine: a one-off observation.
5. Triton Knoll's 220 kV export cables have 65 mapped sections in the Bicker Fen window, and no tree reads grid_220kv.geojson (D7's 220 kV row). not a vaccine: a data file the page does not read.
6. even_harness.js (test_pilot_even.py) still models the 450 m copy. Its K05 numbers are kept as the study's record. not a vaccine: a model in a test.

## Before the pivot (00:12 to 00:35Z)
Journey `survey_window.mjs` (reports/TF2-work/) compares each 10 km window with the files: substations, lines by voltage, REPD, and TF3's "This spot" card. It was green on live 7fde555 (140 checks), on 4c 52c91b4 (140) and on train/5-pre with pkg/TF3-1h (185). The only finding was the 220 kV in item 5.

## Packages
- **pkg/TF2-4 e7cdaf0**, on train/4c-pre a3a7650. Two commits: 2d941b5, the whole network and the journey; e7cdaf0, the grid copy plus A7's four-view counts re-pinned by the coordinator's ruling after 03:17Z.
  - It supersedes TF2-2 and TF2-3, and merges cleanly onto train/dv5-pre 6a0a960. There the four views give "all checks passed" and the journey "369 checks passed".
  - Journey: under HEADLESS_STRICT, 60 FAILED before, then 369 passed.
  - Re-pinned counts: 13 km over 52.5, -1.5 goes from 496/489/1019/566 to 497/683/1179/775; 13 km over London from 462/209/858/4 to 487/265/812/4.
  - A tree with the 450 m copy is still held to K05's numbers exactly.
  - ci.sh at 03:47:56Z: "ci.sh GREEN: 0 broken, 16 expected, 1 not run" and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)" (log /tmp/vk/build/TF2/ci5.log).
  - READY at /tmp/vk/build/TF2/READY, handed to I5.
- pkg/TF2-2 (not ready: four-views red before the ruling) and pkg/TF2-3 (its queued ci was stopped) are superseded by TF2-4.
- pkg/TF2-1 (journey only, on pkg/ART-1): superseded.

## DATA-1 (the coordinator's new role, from 01:45Z)
- **The search plane.** Branch `data-1/search-plane-20261207` d6248fa holds 4.8 MB of Parquet in 93 files with a manifest per dataset, the query module, 16 tests, a size guard and CI.
  - My push was refused at 02:16Z. The refusal, word for word: "Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Unsanctioned Communication]."
  - The owner then told the coordinator in chat at 03:26Z: "Push it". The coordinator pushed the branch, opened drone-view PR #7, merged main into it (a .gitignore conflict; both sets kept) and merged it at 642a730 once size-guard and tests were green.
- **The next pull request**, branch `data-1/search-page-20261207` f83f6e5, from main 642a730. It adds:
  - the search page: `search/index.html` and `search/search-page.mjs`;
  - `docs/SEARCH-PLANE-SERVING.md`: what serving needs (Range, no recompression, CORS), the options (GitHub Pages recommended, the owner's call; jsDelivr pinned by commit as a trial) and the `pilot-search.js` cartridge plan;
  - workers started through a same-origin blob for the CDN engine;
  - `lidar/` counted on the LiDAR budget line.
  - npm test: 22 pass. Size guard: GREEN.
  - Pushing it was refused at 03:34Z with the same words. It is not pushed, and the coordinator has been told. Bundle: /tmp/vk/build/DATA1/data-1-search-page.bundle.
- Study: school/DATA-1-STUDY.md.
- Not proven from this machine: DuckDB-WASM reading the Parquet in a browser (jsDelivr and extensions.duckdb.org are both refused through the proxy here); OS Open Names places (workflow not run); Range and CORS on the chosen host.
- SendMessage was refused between about 01:20Z and the 03:17Z restart (session message limit), so PF1 was not asked and phone frame time is unmeasured.
