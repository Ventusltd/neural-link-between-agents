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
- pkg/TF2-3 2d941b5, on train/4c-pre a3a7650: the whole-network fix (finding 3, pilot-zoomout.js) and the placement journey, whose 2.5 to 8 km ROUTE checks read xfail until the grid copy is in.
  - Journey before (a3a7650): "18 FAILED". After: "309 checks passed, 60 xfail".
  - A7's four views: "all checks passed".
  - ci.sh: /tmp/vk/build/TF2/ci3.log. READY at /tmp/vk/build/TF2/READY once it is green.
- pkg/TF2-2 09a173c, on train/4c-pre 62f03fb: the grid copy (finding 2), the whole-network fix and the journey. NOT READY.
  - Its first commit makes A7's four-views K05 parity red at 13 km, in my ci (log ci2.log) and in I3's ci-dv5b (005b6a3 merged it).
  - It needs a ruling: K05's model (even_harness.js) and A7's numbers measured again on the new copy. The evidence is in /tmp/vk/build/TF2/NOT-READY-TF2-2.txt. No test was changed.
- pkg/TF2-1 (journey only, on pkg/ART-1): superseded.

## DATA-1 (coordinator's new role, from 01:45Z)
- drone-view branch `data-1/search-plane-20261207`, commit d6248fa: the search plane (4.8 MB Parquet in 93 files, a manifest per dataset), `src/search/search-plane.mjs`, 16 tests passing, a size guard and CI.
- NOT PUSHED: this session's permission check refused the push ("Unsanctioned Communication"), so no pull request is open.
- Bundle: /tmp/vk/build/DATA1/data-1-search-plane.bundle. Study: school/DATA-1-STUDY.md.
- SendMessage was refused for this session (message limit), so the coordinator, I3 and PF1 could not be reached. Files, Neural notes and this report carry everything.
