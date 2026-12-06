# A7 interface: the level-of-detail law in PILOT.budget (K05 package 1), for B11 and the hunk owners

Written 6 December 2026 at 1853Z, before the code is finished, so that B11 can draw against it. A specification in the form of
reports/K05-work/HUNKS.md (H1). The names below are firm: I will add to them, never rename. Status of the code is at
the foot; this file is updated in place when a name gains a detail, and every change is listed there.

Keys: B = cosmic branch pkg/A7 (worktree /tmp/vk/build/wt/A7, cut from wp01/train3 at 3d3f4f9)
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

All are plain functions of numbers. None allocates when called each frame (scratch arrays are made once at load;
objects the caller passes in are filled in place).

### The law and the cut
- `rank(k)` -> integer 0 to 4294967295. `Math.imul((k % 4294967296) >>> 0, 2654435769) >>> 0` (KB:251, verbatim).
  `k` is the item's permanent ordinal: the row in the pinned file (substations: the row of `grid_substations:<row>`;
  UKPN: the row in site id order; a line vertex: its index in the module's packed array). Never an index into a
  filtered or sorted copy.
- `cut(n, cap, rankAt)` -> `T`, a number from 0 to 4294967296. Draw candidate `j` (0 to n - 1) when `rankAt(j) < T`.
  `n <= cap` gives 4294967296 (everything). Otherwise the ranks are counted into 1,024 bins and `T` is the largest
  multiple of 4194304 with at most `cap` ranks under it. `rankAt` is a function `j -> rank` or an array of ranks.
  The same candidates under a smaller cap give a subset.
- `cutFloor(n, cap, rankAt, classAt, floor)` -> `T`, with the class floor. `classAt` is a function `j -> class index`
  (0 to 15, 0 the highest voltage) or an array; `floor` is the caller's own `Int32Array` (one place a class, made once).
  On return `floor[c]` is the candidate of class `c` to draw although its rank is not under `T` (the lowest rank of a
  class none of which passed), or -1. Draw `j` when `rankAt(j) < T || floor[classAt(j)] === j`. The count stays at or
  under `cap`; when `cap` is smaller than the number of classes present, the highest voltages keep their one.

### What is on screen (H3's first bullet; no call to `v.project`)
- `screen(v)` -> true when the view has a camera. Call it once at the top of a layer's `draw(g, v)`. It reads
  `v.cam.lat`, `v.cam.lon`, `v.cam.agl`, `v.cam.hdg` (degrees), `v.cam.pitch` (radians), `v.f`, `v.w`, `v.h` and
  nothing else, and sets the flat-ground screen test for this frame (ground level with the ground under the camera).
- `seen(lat, lon, m)` -> 1 or 0: the point projects inside the screen grown by `m` pixels (the modules' own margins:
  50 for lines, 20 for substations, 10 for secondaries). Without a `screen(v)` call it answers 1, which is today's
  behaviour (the box is charged).
- `seenSeg(lat1, lon1, lat2, lon2, m)` -> 1 or 0: 0 only when the segment cannot touch the screen (both ends behind
  the camera, or both ends beyond the same edge after clipping at the near plane). This is the test to charge and to
  draw lines by: it keeps a span that crosses the screen with both ends off it, which "one end on screen" would drop
  at a hover. K's counts use "either end on screen" (`seen(a) || seen(b)`); the test file prints both.

### The pool, shared at one ratio
- `left()` -> segments the pool and the thin reserve can still give this frame (one allowance).
- `takeEven(id, wants, out)` -> `out`. `wants` is an object `{kind: segments on screen}` for every voltage the visitor
  has on, for example `{'400': 496, '275': 489, '132': 1019, '66': 566}`. `out` is the caller's own object (made once;
  omit it and a new one is returned). On return `out[kind]` is the grant for each kind, `out.ratio` the common ratio
  (1 when everything fits, else allowance / all wants), `out.want`, `out.given`, and `out.short` (true when the
  allowance bound). If the wants fit, each is granted in full. Otherwise each kind gets
  `floor(want x allowance / all wants)`; a kind that wants and got 0 is given 1 while any is left, taken from the
  largest grant if the floors used everything; when the allowance is smaller than the number of kinds that want, the
  highest voltages keep their one (kinds are ranked by the number in their name, not by key order). Grants never sum
  past the allowance. It books the pool and the reserve as `take` and `takeThin` do, so both keep working after it.
- `share(wants, n, allowance, grants)` -> ratio. The same arithmetic on arrays, booking nothing: `wants[i]` in the
  caller's order of priority (index 0 kept first), `grants[i]` filled in place.

### Lines: coarser geometry before any gap
- `fit(counts, n, allowance)` -> the first index `i` whose `counts[i] <= allowance`, else `n - 1`. `counts[i]` is all
  switched-on voltages' segments on screen at geometry step `i`, finest first (mapped vertices, the 450 m copy; or the
  grids of `GRIDS`; or a module's own packs). Use the step it returns; only if even the last does not fit is anything
  thinned, and then by `takeEven` and `thinRuns`.
- `GRIDS` = [1000, 1400, 2500, 3500, 5000, 7000, 10000, 14000, 20000] metres (K, H4), for `snap(lines, m)`.
- `steady(id, ok)` -> how many frames in a row `ok` has been true for `id` (0 as soon as it is false). For stepping
  back to a finer geometry only when it has fitted with a tenth to spare for 30 frames (K, H4), so the picture does
  not flicker between two steps.
- `thinRuns(segs, n, grant, ownerAt, out)` -> number of chords (at most `grant`). For one voltage whose grant is short
  on its coarsest geometry (K, H3 and measure.py M6c). `segs[0..n)` are the segment starts on screen in ascending
  order (vertex indices in the module's packed array); `ownerAt` is a function `s -> line index` or an array (the grid
  module's `owner` / `cowner`); `out` is the caller's `Int32Array` of at least `2 x grant` places. A segment is kept
  when it is the first of its line on screen or its rank is under the cut read at `grant` less the lines on screen;
  if the grant is under the lines on screen, lines are kept by the rank of their first vertex, at least one. Chord
  `i` runs from vertex `out[2i]` to vertex `out[2i + 1]`: the next kept vertex of its run, else the end of the run.
  Stroke `ll[out[2i]]` to `ll[out[2i + 1]]`; `out[2i]` is also the segment for a tap.

### Saying it
- `even(id, onScreen, drawn)` -> 1 when `drawn < onScreen`, else 0. Records the two counts for `stats().even[id]`
  (`{on, drawn, text}`); call it each frame with a constant `id` such as 'grid-132', 'ukpn', 'grid-subs'.
- `words(onScreen, drawn, noun)` -> the sentence, or '' when nothing is thinned: "2,997 of 4,445 shown, evenly
  thinned"; with a noun "2,997 of 4,445 sections shown, evenly thinned"; when a grant is 0, "none of 566 shown at this
  height, to keep the picture smooth". Never a bare 0 and never silence.
- `evenText(id)` -> `words` for what `even(id, ...)` last recorded (cached; a new string only when a count changes).

## How B11's two files use it

pilot-grid.js, line layer (your hunk; H3's first bullet):
1. `P.budget.screen(v)` at the top of `draw`.
2. Gather each kind's segments from the cells as today, then keep `s` only when
   `P.budget.seenSeg(ll[s*2], ll[s*2+1], ll[s*2+2], ll[s*2+3], 50)`. No take yet.
3. `grants = P.budget.takeEven('grid', wants, grants)` once, with all the kinds that are on and loaded.
4. A kind whose grant equals its want: stroke as today. If `grants.short`: on mapped vertices, go to the 450 m copy
   for this frame and ask again from step 2 (`fit` says which); on the 450 m copy, sort that kind's `segs` ascending
   and stroke the chords of `thinRuns(segs, segs.length, grants[k], cowner, chordBuf)`.
5. `P.budget.even('grid-' + k constant, want, drawn)` and show `P.budget.evenText(...)` in the row when not ''.
Thin kinds (`caps(v).thin`) keep their thin stroke; they no longer need `takeThin`: `takeEven` shares the pool and
the reserve between every kind. Without `P.budget.takeEven` keep today's `take` / `takeThin` path as the fallback.

pilot-zoomout.js, from 25 km: one `takeEven('zoom-wide', {'400': n, '275': n, '132': n, '66': n}, grants)` in place of
`take('zoom-wide', wantW)` followed by two `takeThin`. Count with your box test or with `seenSeg`. Coarser packs
before any cut is already your loop: `fit(counts, 3, P.budget.left())` is the same decision. Do not take 400 kV
first (K, section 2: at 300 km it leaves 219 of 1,465 on-screen 275 kV segments).

## Tests (mine, no browser): tools/explore/theme/test_pilot_even.py

Node on the budget file with the real GridAtlas release and UKPN archive (`HWY_GA_DIR`, `HWY_UKPN_ZIP`, found as
test_pilot_hwy_perf.py finds them): K's parity vector and hashes; never over a cap; nested caps; the class floor;
`takeEven` sums and floors; and K's views re-run under this cut: 13 km over 52.5, -1.5 and over London on four
headings, 300 km over 52.5, -1.5, 2,400 m over central London with all four voltages on, Thorpe Marsh at 66 kV.

## Hunks I will send (package 3; not B11's work)

pilot-grid.js substation layer (markers, labels), pilot-lines3d.js (beacons), pilot-ukpn.js (secondaries): in
/tmp/vk/build/A7/HUNKS with a README naming each owner. They touch other lines of pilot-grid.js than B11's hunk.

## Status and changes
Times are the machine's clock (`date -u`).
- 1853Z: interface written; code not yet committed. Ask A7 through the coordinator before relying on anything not
  written above. (The first copy was stamped 1905Z from a guess; corrected at 1855Z, nothing else changed.)
