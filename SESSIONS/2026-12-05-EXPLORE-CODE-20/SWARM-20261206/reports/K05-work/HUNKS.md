# K05 hunk notes: every switched-on voltage at every height; the survey window first

For builders: where each change goes, what replaces what, and the test. A specification, not a patch. The reasons and
the numbers are in the report (reports/K05.md) and in `results.txt` beside this file. Order of work: H1; then H3's
lines with B11's stop-gap (orders/WIDE-132.md); then H2 and the rest of H3; then H4.

Keys: B = cosmic@5a8ffe15 tools/explore/theme/pilot-budget.js (WP14, budget v2). G = cosmic@f55b395 .../pilot-grid.js and
.../pilot-lines3d.js (WP15). U = cosmic@1b975ca3 .../pilot-ukpn.js. Z = cosmic@1b975ca3 .../pilot-zoomout.js.
C = cosmic@1b975ca3 .../pilot.js. KB = kuiper-belt@2bc002f1 index.html (Apache-2.0).

## The rule

1. A cap is charged to what is on screen, never to a data box or to a disc round the camera.
2. If it still binds, an item is drawn when `rank(k) < T`: `rank` is the law on the item's permanent ordinal `k`, `T` is
   read from this frame's candidates so the count can never pass the cap, and each voltage class on screen keeps one.
3. Lines: one ratio for every voltage, and coarser geometry before any gap (mapped vertices, the 450 m copy, grids
   of 1 to 20 km); no voltage waits behind another.

## H1. The law and the cut: B (owner WP14)

After B:120, before `aggregate`. Nothing is stored; a rank is computed when asked.

- `rank(k)`: the expression of KB:251, verbatim, with its key in the comment:
  `Math.imul((k % 4294967296) >>> 0, G32) >>> 0`, `G32 = 2654435769` (KB:93). `k` is the ordinal K04 issues; until
  its registry exists, the row in the pinned file (substations: the row of `grid_substations:<row>`; UKPN: the row in
  site id order, U:64). Never an index into a filtered or sorted copy.
- `cut(n, cap, rankAt)`: `n <= cap` gives 4294967296 (everything). Otherwise count the candidates' ranks into 1,024
  bins by `rankAt(j) >>> 22`, walk the bins while the running count stays at or under `cap`, and return the bin index
  times 4194304. The text is in `parity.mjs`, checked against Python.
- Class floor, for callers that colour by class: read the cut at `cap` less one place for each class among the
  candidates, then add each class's lowest rank if none of it passed. The count stays at or under `cap`.
- `takeEven(id, wants)`, beside `take` (B:148) and `takeThin` (B:152), which stay for other callers. `wants` is
  `{kind: segments on screen}`. What is left of the pool and the thin reserve is one allowance. If the wants fit, each
  is granted in full; otherwise each kind gets `floor(want x allowance / all wants)`, at least 1 while any is left.
  Returns the grants and `ratio`. It books `S.pool`, `S.thinPool`, `S.want`, `S.given` as `take` does.
- `subsMin` becomes 33 in every tier and in JUMP (B:64-74, B:83). No module reads it; the class cut that hides markers
  is the grid module's own (H3). The field stays so nothing breaks.
- `even(id, onScreen, drawn)` records a layer's two counts for `stats().even`; K07's strip reads them. Wording when a
  cap binds: "2,997 of 4,445 shown, evenly thinned". When nothing is thinned, no extra words.
- Exports (B:304-316): `rank`, `cut`, `takeEven`, `even`.

Test `test_pilot_even.py` (node on the budget file, real data from `HWY_GA_DIR` and `HWY_UKPN_ZIP` as
`test_pilot_hwy_perf.py` finds them; no browser):
- `rank(0..7)` = 0, 2654435769, 1013904242, 3668340011, 2027808484, 387276957, 3041712726, 1401181199; sha256 of ranks
  0..5799 as little-endian uint32 starts 4bd9e717be6dd0da, of 0..54557 e8400eb4ad4c86fb (measure.py M0, parity.mjs).
- For caps 80 to 2,000 over 5,800 and 750 to 20,000 over 54,558 the count is at or under the cap and within 6 and 47
  of it; each smaller cap's set is inside the next (M2).
- The study's numbers, under this cut: UKPN caps 1,500 to 20,000 give rms z over 20 km cells under 1.0 (0.53 to 0.70)
  and no empty cell from 4,096; a cap of 100 substations holds all five classes (M8).
- The central London window (10 km square on 51.5074, -0.1278): 4,445 sites; cap 3,000 draws 2,997 or fewer, in 100
  of 100 one-km cells and at least 1,200 of 1,369 quarter-km cells; cap 1,500 is inside cap 3,000 (window.py W3).
- `takeEven`: grants never sum past the allowance; a kind that wants is never granted 0 while any is left.

## H2. Secondaries in the window: U (owner WP23)

- U:346-348 draws the 1,500 sites nearest the camera inside the layer's radius. Replace with: candidates are the sites
  on screen; `T = cut(n, caps(v).aggregate.secMax, rank of each)`; draw those under `T`. The site index is already a
  grid of cells (U:106-118), so the candidates come from the cells the screen covers.
- WP23's `pilot-cloud.js` (not built) makes the same call; so does a transit under the jump overlay, instead of
  switching the points off.
- Labels (U:386-390, the six nearest within 700 m) stay.
- A second operator is another die: its own ordinals, the same cut over all candidates on screen.

Test additions to `test_pilot_cloud.py` (browser, real archive): at the centre of that window at 300 m, heading 0,
pitch 28 degrees down, `stats().even.ukpn.drawn` equals `.on`; with `PILOT.budget.quality(3)` and the whole window on
screen, drawn is at or under the cap and every one-km cell that holds a site keeps one; at Thorpe Marsh (53.5886,
-1.0906) the readout says "unknown (no source registered for this area)", never 0.

## H3. Lines, markers and beacons: G (owner WP15; the lines hunk rides with B11's)

Lines, G:193-200. The first bullet must ride with B11's hunk for this file (orders/WIDE-132.md, Build 3). Without it
the pool grants 132 kV nothing at 13 km at B11's own test point, 52.5, -1.5, and over London, whichever way the camera
looks: 400 and 275 kV hold 3,559 segments or more in the data box against a pool of 3,000 (wide132_check.py).
- Gather as today. Then keep a segment only if one end is on screen, by a flat-ground test from the view alone
  (`v.cam` latitude, longitude, height, heading and pitch; `v.f`, `v.w`, `v.h`; the 50 px margin of G:214): no call to
  `v.project`. This is the step B11 needs.
- `grants = P.budget.takeEven('grid', {kind: count on screen})` for all four voltages the user has on, then stroke.
- If a grant is short: use the 450 m copy for that frame (the module's own, G:105-115); if it is still short, keep
  segment `s` when `rank(s) < T` or `s` is the first of its line on screen, and draw each kept vertex to the next kept
  vertex of its run. `T = cut(rest, grant - lines on screen, ...)`; if the grant is under the lines on screen, lines
  by the rank of their first vertex, at least one a voltage (measure.py M6c).
- `lodKinds` (G:173-175) follows `caps(v).kinds` and `caps(v).thin`: all four at every height (WP19's planned hunk).

Markers, G:253, G:258, G:263-264: drop the class test `S.cls[s] < minC` and the sort by class then distance. Markers
are the substations on screen under `cut(n, caps(v).nodes, ...)` with the class floor. Beacons, pilot-lines3d.js
G:171-172: the same set, not a second sort by class.

Labels, G:272-276: the distance window stays. Priority becomes `40 + 0.45` for the lowest rank of each class in the
window (highest voltage first by a small term) and `40 + 0.4 x (1 - rank / 2^32)` for the rest, in place of
`40 + class / 100`. The core's hold on last frame's labels (C:849, +0.5) still wins, so names do not flicker.

Test (browser, real data, `PILOT.layer('grid')` reporting on screen and drawn for each voltage): at 13 km over
52.5, -1.5 and over London, and at 2,400 m over central London and Thorpe Marsh, heading 0, pitch 28 degrees down, all
four voltages on, at quality 1 and 3: segments charged are at or under segments on screen; there is ink in the colour
of every switched-on voltage that is on screen; drawn equals on screen while on screen is under the pool. At Croydon (51.3762, -0.0982) at 1,000 m every substation on screen has a marker. With
the pool forced to half of what is on screen, every voltage on screen is still drawn and each grant is within one
segment of the common ratio.

## H4. From 25 km, the grid by the pool: Z (B11 first, then this; owner WP19)

Owner addendum 21: a voltage that is switched on is drawn at every height. B11 (orders/WIDE-132.md, Build 1) adds 132
and 66 kV to the wide layer through `takeThin`; that is on this path and comes first. This hunk follows it and replaces
three lines of scope: "a spent pool drops 66 kV first, then 132", "fill the cap 400 kV first" and "the 400 kV count
unchanged when the pool is halved". measure.py M3b and M7 and wide132_check.py are its acceptance.
- Lines, Z:141-156: count the segments on screen of every switched-on voltage on the current grid; `takeEven`; if a
  grant is short, step every voltage to the next coarser grid of 1, 1.4, 2.5, 3.5, 5, 7, 10, 14, 20 km
  (`P.budget.snap`, cached for each voltage and grid; thin strokes two steps coarser than full strokes, as the budget's
  5 and 10 km) and thin by rank only for the frame in between; step finer again when the finer grid has fitted with a
  tenth to spare for 30 frames. At 300 km over 52.5, -1.5 (B11's test height and point), with the pool charged 400 kV
  first as B11's added scope has it, 275 kV keeps 219 of its 1,465 segments on screen at the starting quality and none
  at the second step; on the 5 km grid, with 132 and 66 kV on 10 km, all four are whole (2,848 against 4,000), and on
  7 and 14 km at the lowest step. Whole network on screen above 400 km: 275 kV 386 of 885 and 66 kV none at the
  second step, 275 kV 11 of 885 in a jump; whole on 7 and 14 km, and on 10 and 20 km at the lowest step and in a jump
  (in a jump at the lowest step, 97% of each on the 20 km grid, by rank).
- Markers, Z:69 and Z:157-168: all classes, under the cut with the class floor. Caps of 250, 150 and 80 over 5,800 hold
  13/10/41/12/169, 7/4/25/5/101 and 1/3/13/3/54 by class (400 to 33 kV); class first holds 400 kV only.
- Labels, Z:163 and Z:170: lowest rank first after one for each class, not nearest first among 400 kV.

Test: B11's `test_pilot_wide_kinds.py` (ink, not counters) at 300 km and at the whole-network view, repeated with
`PILOT.budget.quality(2)`, `quality(3)` and during a jump: ink in the colour of every switched-on voltage each time.
In node: the grid chosen fits the allowance at each step; no voltage's grant is 0.
