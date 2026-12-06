# A7 interface: the level-of-detail law in PILOT.budget (K05 package 1), for B11 and the hunk owners

Written 6 December 2026 at 1853Z, before the code was finished, so that B11 can draw against it. A specification in the
form of reports/K05-work/HUNKS.md (H1). The names below are firm: I add to them, never rename. This file is updated
in place when a name gains a detail; every change is listed at the foot with the machine's clock.

Keys: B = cosmic branch pkg/A7 (worktree /tmp/vk/build/wt/A7, 6480dc4 on base/3b)
tools/explore/theme/pilot-budget.js. K = reports/K05.md and reports/K05-work/HUNKS.md. KB = kuiper-belt@2bc002f1
index.html:251 (the law, Apache-2.0).

## Kept exactly as they are (everything B11 calls today)

`caps(v)` and every field (`seg`, `thinSeg`, `thinPx`, `thinAlpha`, `thinGlow`, `nodes`, `kinds`, `thin`, `snapM`,
`thinSnapM`, `labels`, `aggregate`, the rest), `take(id, n)`, `takeThin(id, n)`, `frameGiven()`, `frameThin()`,
`snap`, `snapFor`, `thinSnapFor`, `labelCap`, `allow`, `jumping`, `painted`, `quality`, `stats`, `statsExtra`,
`report`, `version` ('2'). Same meanings, same returns. `frameGiven()` stays at or under `caps(v).seg` and
`frameGiven() + frameThin()` is still everything granted this frame, whichever call granted it.
One value changes: `subsMin` is 33 in every tier and in JUMP (K, H1). No module reads it.

## The rule (K)

1. A cap is charged to what is on screen, never to a data box or a disc round the camera.
2. If it still binds, item k is drawn when `rank(k) < T`; `T` is read from this frame's candidates, so the count never
   passes the cap, and every class on screen keeps one.
3. Lines share one ratio and go to coarser geometry before any gap. A drop is said in words.

## Added to PILOT.budget (feature test: `P.budget && P.budget.takeEven`)

Plain functions of numbers and of the caller's own arrays. No call makes an array or an object. The forms marked
(arrays) take whole numbers and the caller's arrays only, and allocate nothing however the engine compiles them
(measured in node: 0 bytes a call). A form that takes or returns a fraction can cost the engine one boxed number a
call when it does not inline it, so in a loop over thousands of items call the array form.

### The law and the cut
- `rank(k)` -> integer 0 to 4294967295. `Math.imul((k % 4294967296) >>> 0, 2654435769) >>> 0` (KB:251, verbatim).
  `k` is the item's permanent ordinal: the row in the pinned file (substations: the row of `grid_substations:<row>`;
  UKPN: the row in site id order; a line vertex: its index in the module's packed array). Never an index into a
  filtered or sorted copy.
- `pick(keys, n, cap, out)` -> `m` (arrays). The cut in one call: `keys[0..n)` are the ordinals of this frame's
  candidates; `out[0..m)` receives the positions `j` of the candidates to draw, in ascending order; `m <= cap`.
  `out` is the caller's `Int32Array` of at least `min(n, cap)` places. When the candidates fit, all are returned.
- `pickFloor(keys, cls, n, cap, out)` -> `m` (arrays). The same with the class floor: `cls[j]` is the class index of
  candidate `j` (0 to 15, 0 the highest voltage). Each class among the candidates keeps at least its lowest rank;
  the count stays at or under `cap`; when `cap` is under the number of classes present, the highest voltages keep
  theirs.
- `cut(n, cap, rankAt)` -> `T`, a number from 0 to 4294967296, for callers that want the threshold itself. Draw
  candidate `j` when `rankAt(j) < T`. `n <= cap` gives 4294967296 (everything). Otherwise the ranks are counted into
  1,024 bins and `T` is the largest multiple of 4194304 with at most `cap` ranks under it. `rankAt` is a function
  `j -> rank` or an array of ranks. The same candidates under a smaller cap give a subset. `pick` draws exactly the
  candidates under `cut`'s `T`.
- `cutFloor(n, cap, rankAt, classAt, floor)` -> `T` with the class floor. `classAt` is a function `j -> class index`
  or an array; `floor` is the caller's `Int32Array` (one place a class). On return `floor[c]` is the candidate of
  class `c` to draw although its rank is not under `T`, or -1. `pickFloor` draws exactly that set.

### What is on screen (H3's first bullet; no call to `v.project`, no ground lookup)
- `screen(v, relief)` -> true when the view has a camera. It reads `v.cam.lat`, `v.cam.lon`, `v.cam.agl`,
  `v.cam.hdg` (degrees), `v.cam.pitch` (radians), `v.f`, `v.w`, `v.h` and nothing else, and sets the flat-ground
  screen test (ground level with the ground under the camera). The budget calls it itself at the start of every
  frame, before any other layer draws; calling it again is harmless. Hills: the real ground is not flat, so every
  margin is widened by what `relief` metres of ground (60 unless given) can move a point at that height: focal
  length x relief / height pixels, 250 at most. That is about 100 px at a 300 m hover and about 2 px from 13 km
  (20 more segments charged in 2,570). `screen(v, 0)` is the plain flat test, the one K's numbers use.
- `seenSegLL(ll, s, m)` -> 1 or 0 (arrays). The segment from vertex `s` to vertex `s + 1` of a flat
  `[lat, lon, lat, lon, ...]` array (the grid module's `ll` and `cll`; for an array of `[la1, lo1, la2, lo2]` quads
  pass `2 x the segment number`). 0 only when the segment cannot touch the screen grown by `m` pixels: both ends
  behind the camera, or both beyond the same edge after clipping at the near plane. This is the test to charge and
  to draw lines by: it keeps a span that crosses the screen with both ends off it, which "one end on screen" drops
  at a hover.
- `seenSeg(lat1, lon1, lat2, lon2, m)` -> the same from four numbers.
- `seenAt(lat, lon, i, m)` -> 1 or 0 (arrays): item `i` of two arrays (substations, secondaries) projects inside the
  screen grown by `m` pixels (the modules' own margins: 20 for substations, 10 for secondaries). `seenLL(ll, i, m)`:
  vertex `i` of a flat `[lat, lon, ...]` array. `seen(lat, lon, m)`: the same from two numbers.
- Before any `screen(v)` with a camera, every test answers 1, which is today's behaviour (the box is charged).
- K's counts use "either end on screen" (`seen(a) || seen(b)`, 50 px). In K's views the two tests give the same
  counts; the test file prints both.

### The pool, shared at one ratio
- `left()` -> segments the pool and the thin reserve can still give this frame (one allowance).
- `takeEvenN(id, wants, n, grants)` -> total granted (arrays). `wants[0..n)` are the segments on screen of each
  voltage the visitor has on, in the caller's order with index 0 the highest voltage; `grants[0..n)` is filled in
  place. A kind is short when `grants[i] < wants[i]`.
- `takeEven(id, wants, out)` -> `out`. The same from an object `{kind: segments on screen}`, for example
  `{'400': 496, '275': 489, '132': 1019, '66': 566}`; `out` is the caller's own object (made once; omit it and a new
  one is returned). `out[kind]` is each grant, `out.ratio` the common ratio (1 when everything fits, else allowance /
  all wants), `out.want`, `out.given`, `out.short` (true when the allowance bound). Kinds are ranked by the number in
  their name, not by key order. Reading an object's keys costs the engine a short list a call (48 bytes in node).
- Both: if the wants fit, each is granted in full. Otherwise each kind gets `floor(want x allowance / all wants)`;
  a kind that wants and got 0 is given 1 while any is left, taken from the largest grant if the floors used
  everything; when the allowance is under the number of kinds that want, the highest voltages keep their one. Grants
  never sum past the allowance. The reserve is used first, then the pool, so `take` and `takeThin` keep working
  after it and `frameGiven()` stays at or under `caps(v).seg`.
- `share(wants, n, allowance, grants)` -> ratio. The arithmetic alone on arrays, booking nothing.

### Lines: coarser geometry before any gap
- `fit(counts, n, allowance)` -> the first index `i` whose `counts[i] <= allowance`, else `n - 1`. `counts[i]` is all
  switched-on voltages' segments on screen at geometry step `i`, finest first (mapped vertices, the 450 m copy; or the
  grids of `GRIDS`; or a module's own packs). Use the step it returns; only if even the last does not fit is anything
  thinned, and then by `takeEven` and `thinRuns`.
- `GRIDS` = [1000, 1400, 2500, 3500, 5000, 7000, 10000, 14000, 20000] metres (K, H4), for `snap(lines, m)`.
- `steady(id, ok)` -> how many frames in a row `ok` has been true for `id` (0 as soon as it is false). For stepping
  back to a finer geometry only when it has fitted with a tenth to spare for 30 frames (K, H4), so the picture does
  not flicker between two steps.
- `thinRuns(segs, n, grant, ownerAt, out)` -> number of chords, at most `grant` (arrays, when `ownerAt` is an array).
  For one voltage whose grant is short on its coarsest geometry (K, H3 and measure.py M6c). `segs[0..n)` are the
  segment starts on screen in ascending order (vertex indices in the module's packed array); `ownerAt` is the
  module's `owner` / `cowner` array (or a function `s -> line index`); `out` is the caller's `Int32Array` of at least
  `2 x min(n, grant)` places. A run is consecutive segments of one line on screen. The first segment of each run is
  kept, the rest when the rank of their start vertex is under the cut read at `grant` less the runs; if the grant is
  under the runs, runs are kept by the rank of their first vertex, at least one. Chord `i` runs from vertex
  `out[2i]` to vertex `out[2i + 1]`: the next kept vertex of its run, else the end of the run, so a kept run is drawn
  from end to end in fewer strokes. Stroke `ll[out[2i]]` to `ll[out[2i + 1]]`; `out[2i]` is also the segment for a
  tap. (K keeps the first of each line; the first of each run is used so that a line that leaves the screen and
  comes back starts at the edge, not a few vertices in. K's chord counts are the same under both.)

### Saying it
- `even(id, onScreen, drawn)` -> 1 when `drawn < onScreen`, else 0. Records the two counts for `stats().even[id]`
  (`{on, drawn, text}`); call it each frame with a constant `id` such as 'grid-132', 'ukpn', 'grid-subs'.
- `words(onScreen, drawn, noun)` -> the sentence, or '' when nothing is thinned: "2,997 of 4,445 shown, evenly
  thinned"; with a noun "2,997 of 4,445 sections shown, evenly thinned"; when a grant is 0, "none of 566 shown at this
  height, to keep the picture smooth". Never a bare 0 and never silence.
- `evenText(id)` -> `words` for what `even(id, ...)` last recorded (cached; a new string only when a count changes).

## How B11's two files use it

Built: /tmp/vk/build/A7/HUNKS/pilot-grid.js-lines-on-B11.diff does the steps below on top of B11's hunk (relay 1935),
checked by /tmp/vk/build/A7/headless/test_lines_four_views.mjs on A2's harness.

pilot-grid.js, line layer (your hunk; H3's first bullet):
1. Gather each kind's segments from the cells as today, then keep `s` only when
   `P.budget.seenSegLL(ll, s, 50)` (`ll` being `Lk.cll` or `Lk.ll`). No take yet.
2. One call with all the kinds that are on and loaded: `P.budget.takeEvenN('grid', wants, n, grants)` with two small
   arrays you keep (400 kV at index 0), or `grants = P.budget.takeEven('grid', wantsObject, grantsObject)`.
3. A kind whose grant equals its want: stroke as today. If any grant is short: on mapped vertices, go to the 450 m
   copy for this frame and ask again from step 1 (`fit` says which); on the 450 m copy, sort that kind's `segs`
   ascending and stroke the chords of `thinRuns(segs, segs.length, grant, Lk.cowner, chordBuf)`.
4. `P.budget.even('grid-132', want, drawn)` (a constant id a voltage) and show `P.budget.evenText('grid-132')` in
   the row when it is not ''.
Thin kinds (`caps(v).thin`) keep their thin stroke; they no longer need `takeThin`: one `takeEven` shares the pool and
the reserve between every kind. Without `P.budget.takeEven` keep today's `take` / `takeThin` path as the fallback;
test_pilot_hwy_perf.py::test_budget_loads_first looks for the text `P.budget.take('grid'` in pilot-grid.js (my
package also lets that test accept `takeEven('grid'`).

pilot-zoomout.js, from 25 km: one `takeEvenN('zoom-wide', wants, 4, grants)` (or `takeEven` with the object) in place
of `take('zoom-wide', wantW)` followed by two `takeThin`. Count with your box test or with `seenSegLL(pack, 2 * i,
50)`. Coarser packs before any cut is already your loop: `fit(counts, 3, P.budget.left())` is the same decision. Do
not take 400 kV first (K, section 2: at 300 km it leaves 219 of 1,465 on-screen 275 kV segments).

## Tests (mine, no browser): tools/explore/theme/test_pilot_even.py with even_harness.js

Node on the budget file with the real GridAtlas release and UKPN archive (`HWY_GA_DIR`, `HWY_UKPN_ZIP`, found as
test_pilot_hwy_perf.py finds them): K's parity vector and hashes; never over a cap; nested caps; the class floor;
`takeEven` sums and floors; and K's views re-run under this cut: 13 km over 52.5, -1.5 and over London on four
headings, 300 km over 52.5, -1.5, 2,400 m over central London with all four voltages on, Thorpe Marsh at 66 kV.
K's numbers come out exactly (for example 496/489/1019/566 on screen at 13 km against 2629/1424/5121/979 charged).

## Hunks I will send (package 3; not B11's work)

pilot-grid.js substation layer (markers, labels), pilot-lines3d.js (beacons), pilot-ukpn.js (secondaries): in
/tmp/vk/build/A7/HUNKS with a README naming each owner. They touch other lines of pilot-grid.js than B11's hunk.

## Status and changes
Times are the machine's clock (`date -u`).
- 1853Z: interface written; code not yet committed. (The first copy was stamped 1905Z from a guess; corrected at
  1855Z, nothing else changed.)
- 1917Z: the code exists in the worktree and K's numbers are reproduced; not yet committed. Added, nothing renamed:
  `pick`, `pickFloor`, `seenAt`, `seenLL`, `seenSegLL`, `takeEvenN` (the forms that take the caller's arrays and
  allocate nothing; B11: call `seenSegLL(ll, s, 50)` in the segment loop, not `seenSeg` with four array reads).
  One detail changed: `thinRuns` keeps the first segment of each run on screen, not of each line (reason above).
  `takeEven` now uses the reserve first, then the pool (it used the reserve for thin kinds only): grants are the same.
  `screen(v)` is called by the budget itself each frame.
- 1948Z: committed on pkg/A7 (e11b309 on base/3). One detail added: `screen(v, relief)` widens every margin for hills
  (above). The steps for pilot-grid.js exist as a diff on top of B11's hunk; the marker, beacon and secondaries hunks
  are in /tmp/vk/build/A7/HUNKS with a README.
- 2033Z: READY. pkg/A7 is at 6480dc4 on what is on main (base/3b, d60192d); no name or meaning changed since 1948Z.
  ci.sh is green on it. The four-view check now says which after tree it found (wired, alone or none).
