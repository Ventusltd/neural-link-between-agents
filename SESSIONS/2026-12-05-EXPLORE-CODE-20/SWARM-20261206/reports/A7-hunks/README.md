# A7 hunks: the level-of-detail law in the drawing modules (K05 packages 2 and 3)

pkg/A7 itself changes only tools/explore/theme/pilot-budget.js and its tests. Everything below is for a file another
lane owns. All apply to what is on main (base/3b, d60192d; the three module files are unchanged since base/3) and were
checked on A2's headless harness (the real core and modules in node). In a browser they have run once, together, in
WP14's frame-time harness (structural gates green); nobody has looked at them on a phone. Design: reports/K05.md and reports/K05-work/HUNKS.md (H2, H3). The budget's
names: /tmp/vk/build/A7/INTERFACE.md (Neural: reports/A7-work/INTERFACE.md).

Order to apply on base/3 (or on WP15B's pilot-grid.js): B11's hunk, then 1, then 2, then (if wanted) 3; 4, 5 and 6 are
independent. `/tmp/vk/build/A7/mkthemes.sh` builds the three trees the checks compare (A7_LABELS=1 adds hunk 3).

## 1. pilot-grid.js-lines-on-B11.diff (owner WP15 / WP15B; goes on top of /tmp/vk/build/B11/HUNKS/pilot-grid.js.diff)

Coordinator's ruling, relay 1935. B11's hunk as it stands falls back to the core's `v.wide` box when the budget has no
screen test; that box stops at four times the height (52 km at 13 km) while the data box reaches 100 km, so in a
pitched view it drew less than train 3 (400 kV 205 where train 3 draws 496). This diff replaces the gather, the share
and the cut of B11's line layer and leaves the rest of its hunk alone (kinds from the budget, thin strokes, row notes,
small print, `_api.col`):

- Budget without the law (no `seenSegLL`, `takeEvenN`, `thinRuns`): gather from the data box as train 3 does, 400 kV
  first, each list cut where the pool ends; the voltages train 3's table never asked for at that height (132 kV above
  6 km, 66 kV above 2.5 km) take what is left, the thin ones from the thin reserve. Nothing train 3 draws is lost. It
  is not the fix: at 13 km in a dense place 132 kV is asked and still granted none (K05's arithmetic), so B11's own
  ink case "132 kV at 13 km over 52.5, -1.5" needs pkg/A7 in the same train.
- Budget with the law: only segments that can touch the screen are gathered (`seenSegLL(ll, s, 50)`, the array form);
  one `takeEvenN('grid', wants, n, grants)` shares the pool and the reserve at one ratio. If the mapped vertices do
  not fit (below 2.5 km), every voltage goes to the 450 m copy together and comes back after 30 calm frames
  (`steady`). If a voltage is still short, its segments are sorted and `thinRuns` returns chords: every run on screen
  is drawn from end to end in fewer strokes, never single segments with gaps (B11's cut kept an even set of single
  segments). The row says "drawn with fewer points here, to keep the picture smooth", or how many stretches are shown
  when even that does not fit.
- `lineLayer._even = { wants, grants, drawn, law, step }` for tests and readouts; `evenShare` is gone.

Check, no browser: `node /tmp/vk/build/A7/headless/test_lines_four_views.mjs [trees]` (about 3 s; all checks pass;
ci.sh runs it with the tree under test as "after"). It says which after tree it found: wired (the grid module calls
the law: the numbers below), alone (the law is in the budget and nothing calls it: must draw exactly as train 3) or
none. A2's test_wide_kinds.mjs, strict, on the assembled tree: 29 checks pass in both views. Segments
stroked by the grid layer at 400/275/132/66 kV, a 390 x 844 phone pitched 28 degrees looking north, four voltages on:

| view | train 3 | B11 + this diff, budget without the law | on pkg/A7's budget |
|---|---|---|---|
| 13 km over 52.5, -1.5 | 501/4/0/0 | 501/4/0/566 | 496/489/1019/566 |
| 13 km over London | 352/0/0/0 | 352/0/0/4 | 462/209/858/4 |
| 2,400 m over central London | 415/408/3/0 | 415/408/3/0 | 414/407/369/2 |
| 2,400 m over Thorpe Marsh | 179/19/124/5 | 179/19/124/5 | 175/13/124/257 |

The last column is K05's model stroke for stroke. Train 3's few extra strokes at 400 kV (501 against 496) are
segments that cross the plane of the camera and end below the screen: stroked before, never visible.

## 2. pilot-grid.js-markers.diff (owner WP15 / WP15B)

K05 H3, markers. Every substation on screen gets a marker whatever its class (the class table by height hid a class
that was on screen in 21 of 31 views on the harness; now 0). Only when they outnumber `caps(v).nodes` are they
thinned, by rank with one kept for each class (`pickFloor`). Above 800 m candidates far off screen are dropped by the
budget's screen test before any projection. Markers are painted one path a class (two paints a class instead of two a
marker), 400 kV on top. `subLayer._even = { on, drawn }`; `PILOT.budget.even('grid-subs', ...)`; the row shows the
words when B11's `setGridNote` is there. Without the budget's law: the old table and sort.
Count to know before it ships: at 13 km over 52.5, -1.5 the markers go from 19 to 269.

## 3. pilot-grid.js-labels.diff (optional; owner WP15 / WP15B; applies after 2)

K05 H3, labels: in the same distance window the lowest rank of each class is named first (highest voltage first),
then the rest by rank, in place of class first and then nearest. K05 measured no change on a phone in its 13 views;
on the harness the names differ in 3 of 31 views, and those differences come from hunk 2 (33 kV class substations now
have markers, so two of them get a name). It changes which names win in a crowd (rank, not nearness): take it or
leave it separately.

## 4. pilot-lines3d.js.diff (owner WP15)

Two changes. (a) Beacons: when the markers outnumber the beacon cap, the beacons are the markers under the same law
at the smaller cap (`pickFloor`), not a second sort by class. Count to know: with hunk 2, beacons at 13 km over
52.5, -1.5 go from 19 to 115 (the phone cap is 120). If that reads as clutter, lower `BEACON_CAP.phone`; the law keeps
one of every class at any cap. (b) `strokeKind(..., now, ends)`: an optional array of end vertices, so hunk 1's chords
are drawn whole. Without (b) hunk 1 still works; a thinned voltage is then drawn in single segments, as B11's cut did.

## 5. pilot-ukpn.js.diff (owner WP23)

K05 H2. Below 2.5 km the secondaries drawn are those on screen, not the 1,500 nearest (a 2.4 km disc over central
London). Candidates come from the index cells under the core's data box through `seenAt`; `pick` thins them evenly
only above `caps(v).aggregate.secMax`. Dots are filled in two paths (near, far) instead of one fill a site; beyond
about 640 m a dot is a 3 px square. The six labels within 700 m stay. `PILOT.ukpn.inView()` and a line in the panel
say what is in view: "535 in view, all shown", "550 of 3,297 shown, evenly thinned", and outside the register's
footprint "unknown (no source registered for this area)", never 0.
Harness (points.mjs): central London 300 m 213 drawn before, 535 now (K05: 535 on screen); 1,500 m 264 to 1,759;
Croydon 1,500 m 253 to 3,349; Thorpe Marsh "unknown". Cost to watch in the browser: at 2,400 m over south London
6,199 dots are projected where 1,500 were.

## 6. LICENSE-MANIFEST.md.diff (owner WP01, hot file)

One row: kuiper-belt@2bc002f1 index.html (blob 57539a88), the one expression of `rank` in pilot-budget.js, Apache-2.0.

## Not built, for the next package (relay 1930)

Below 25 km the grid module gathers nothing beyond its data box (54 km ahead at 6 km, 100 km at 13 and 24 km).
Pitched 28 degrees the top 70, 81 and 142 px of ground under the horizon carry no line, though 8,000 to 12,000
segments of the 450 m copy lie there. The law does not need to change: give it the far band on a coarse geometry (the
wide layer's packs, or the 5 km grid: 700 to 1,400 segments) and it shares the pool as it does now. Numbers:
even_harness.js `horizon`, test_pilot_even.py::test_below_25_km_lines_end_at_the_data_box_not_at_the_horizon.
