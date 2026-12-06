# STARVIEW: execution scope (5 packages)

Scope writer for lane STARVIEW, 2026-12-06. Read only; nothing built, nothing run. Paths under "theme/" mean
`/tmp/vk/hwy/wt/tools/explore/theme/` (integration tree, branch hwy-integration, HEAD 31af584 plus uncommitted work).

## 1. Goal

The default Drone View is the star view, per owner addendum 4 (which outranks STAR-VIEW.md where they differ):

- Highway lines and beacons over SATELLITE ground near the camera, dimmed, fading into the dark wireframe out to the horizon. The frame always ends in a dark horizon, never a lit square.
- One control in VIEW: Highway | Satellite | Street. Pure-dark Highway (no imagery) stays one tap away.
- Star pose on load, after every arrival and on "back to star view": 900 m above ground, pitch -28 degrees, cruise FAST 1.
- Whole-network height: 400/275 kV, plus 132/66 kV simplified, plus ALL substations as aggregated points, plus a faint GB coastline.
- Phone frame budget met, with the four open cross-lane PERF fixes (2, 3, 4, 7) applied.
- HUD minimum: compass tape plus one HDG/ALT/SPD line; nothing in the middle of the screen.
- LiDAR never renders in flight (ARRIVAL owns the countdown; not this lane).
- Honesty line stays: illustrative network model from public data; not live; not a connection study. Unknown is never zero.

## 2. Current state

### Verified by reading the files (not by running anything)

| # | Fact | Where |
|---|---|---|
| V1 | The folded default turns satellite OFF: Highway sets core mode 'grid' and `dark:set {on, ground:'wire'}`. This contradicts addendum 4. | theme/pilot-arrival.js:186-187, help text :225 |
| V2 | Two competing view controls and two storage keys exist once DARKSCADA is folded: ARRIVAL's radio row Highway/Satellite/Street (`localStorage pilot.view`) and DARKSCADA's "Grid Highway" switch, key Y (`localStorage p-highway`). | theme/pilot-arrival.js:26,222; /tmp/vk/hwy/DARKSCADA/pilot-highway.js:52-57,225,366 |
| V3 | DARKSCADA is NOT folded. Its drop-in still carries a second national layer `hwy-national` (NAT_CAP 9000) and its own `hwy-horizon` layer (stands down when pilot-horizon.js is present). | /tmp/vk/hwy/DARKSCADA/pilot-highway.js:235,266-276 |
| V4 | No star preset exists in pilot-highway.js. Core start pose defaults to 230 m, 800 m stand-off. | pilot-highway.js (no match); theme/pilot.js:290-295 |
| V5 | The imagery hook the blend needs is in: `PILOT.litExtent()` returns this frame's drawn tile rects; pilot-horizon.js already reads it. No dimming or saturation cut of imagery exists. | theme/pilot.js:692-720; theme/pilot-horizon.js:126-129 |
| V6 | PERF fix 4 is open: `pts.sort` and `createLinearGradient` run every frame. | theme/pilot-horizon.js:207-208 |
| V7 | PERF fix 2 is open: `zoom-wide` never calls `P.budget.take`; its labels stop at 60, nodes are uncapped. | theme/pilot-zoomout.js:130-171 |
| V8 | PERF fix 3 is open: `setLineDash` per band per frame; own PT_BUDGET/BEACON_CAP outside the shared pool. | theme/pilot-lines3d.js:39,139-152 |
| V9 | PERF fix 7 is open: no `budget`/`jumping` reference in the tile prefetch (MAX_TILES 400, CONC 4). | theme/pilot-offline.js:36,223 |
| V10 | National view draws 400/275 kV only, and nodes of 200 kV class and above only. | theme/pilot-zoomout.js:9,30,69 |
| V11 | Lower down, 132 kV disappears above 6 km and 66 kV above 2.5 km; substations below 275 kV class disappear from lod 3. | theme/pilot-grid.js:168-171 |
| V12 | The PERF budget table itself says 132/66 off and lowest node 400 kV at lod 4-5. That is addendum 1 thinking; addenda 2 and 3 (132/66 first-class, all ~5,800 substations nationally, aggregated not hidden) overrule it. | /tmp/vk/hwy/PERF/BUDGET.md table; theme/pilot-budget.js caps() :89 |
| V13 | PERF results on a loaded 2-core host: hyperjump PASS; cruise lod 3 p95 58.4 ms vs target 50 (FAIL); whole-network and street-with-UKPN scenarios never run. Layers are only about 5 ms of about 50 ms raw; the rest is ground/sky, label avoidance and HUD DOM writes. | /tmp/vk/hwy/PERF/BUDGET.md, perf-results.jsonl |
| V14 | HUD markup already has the collapsed strip (44 px) with HDG/ALT/SPD, the tape, and a tap-to-expand region. UI v2 and round 3 are on origin/main. | theme/pilot.html:7-25; theme/pilot.css:53 |
| V15 | No coastline file found by name in the theme or in tracked GridAtlas files. | grep on "coast" (name search only) |
| V16 | Core projection: `F = max(W,H) * 0.62`. On 390x844 that is a vertical field of view of about 78 degrees, not 60. | theme/pilot.js:659 (angle is my arithmetic) |

### Assumed (builders must check first)

- A1. The wt tree still passes its tests. The lead's STATUS lists sheet, arrival, offline, compass, perf, flyhere, horizon, lines3d as NOT re-run after the last fold.
- A2. The recording's centre control cluster is already gone since UI v2 (a88d21e). STAR-VIEW.md was written from a recording that predates it. Not checked on a rendered page.
- A3. HYPERJUMP's prev/next pill `#p-hj` (bottom centre, 112 px above the safe area) and ARRIVAL's pill under the HUD stay out of the central 60 percent. Not measured.
- A4. Lead decision 7 (unknown voltage gets a neutral style) is met by pilot-highway.js `clsOf` returning 0 for unknown; the "33" branch is for known voltages under 66 kV. Read once, not tested.
- A5. Live site state is unknown: no readback was done after push 1.

### One inconsistency in STAR-VIEW.md to settle (see section 5)

Pitch -28 degrees with a 60 degree vertical field of view puts the horizon about 4 percent from the top of a 390x844 screen, not the 22 percent the document asks for. With the core's present field of view (about 78 degrees) the same pitch gives about 17 percent. The numbers cannot all hold. Recommendation below: keep the core field of view, keep 900 m and -28 degrees, and accept "horizon between 12 and 25 percent from the top".

## 3. File ownership

Hot shared files have ONE committer, the integrator: `pilot.js`, `pilot.html`, `inject.py`, `pilot-sheet.js`, `test_pilot_static.py`, `LICENSE-MANIFEST.md`. STARVIEW packages deliver hunks for those as `/tmp/vk/build/STARVIEW/<id>/<file>.hunk.diff`; they never edit them in place. Within this lane, all `pilot.js` hunks are written by SV-2 and all `pilot.html`/`pilot.css` hunks by SV-4.

| File | Single owner |
|---|---|
| pilot-highway.js, pilot-highway.css, test_pilot_highway.py, NEW pilot-view.js, NEW test_pilot_view.py | SV-1 |
| pilot-arrival.js: the view block only (VIEWS/KEY at :26, apply at :180-190, radio row at :218-226) | SV-1 writes the removal hunk; the countdown stays with whichever lane owns ARRIVAL |
| pilot-horizon.js, test_pilot_horizon.py; pilot.js hunks (imagery dim, pose hook, HUD write-on-change) | SV-2 |
| pilot-zoomout.js, pilot-zoomout.css, test_pilot_zoomout.py, NEW pilot-coast.js, pilot-coast.json, build_coast.py; pilot-grid.js hunk limited to `lodKinds`/`subMinCls` (:168-171) | SV-3 (the rest of pilot-grid.js belongs to the LINES3D v2 fold; apply SV-3's hunk after it) |
| pilot.css (HUD block :45-72), pilot.html (HUD/card hunks), NEW test_pilot_star.py | SV-4 |
| pilot-budget.js, test_pilot_hwy_perf.py, /tmp/vk/hwy/PERF/BUDGET.md | SV-5 |
| pilot-lines3d.js, pilot-offline.js | NOT this lane. SV-5 writes fix 3 and fix 7 as hunks for their owners. If no other lane claims those files, SV-5 applies them after LINES3D v2 is folded. |

## 4. Work packages

### SV-1: Fold DARKSCADA; one Highway | Satellite | Street control; star pose

- Files owned: see table. Inputs: /tmp/vk/hwy/DARKSCADA/{apply_darkscada.py, pilot-highway.js, pilot-highway.css, test_pilot_highway.py}, /tmp/vk/hwy/lead/honesty-pilot-highway.js.diff, lead STATUS "Not folded" reconcile note, LEAD-DECISIONS 5 and 7.
- Steps:
  1. Copy the DARKSCADA drop-ins in; delete the `hwy-national` layer (ZOOMOUT's `zoom-wide` is the one national layer) and the `hwy-horizon` layer (pilot-horizon.js owns the wire ground).
  2. New pilot-view.js is the single view state: `PILOT.view.get()/set('highway'|'sat'|'street')`, one key `pilot.view`, migrating `p-highway`. It renders the one radio row in VIEW. Under Highway, one switch "Dark ground (no imagery)" gives pure wire. Key Y cycles the three. Remove the duplicate switch from pilot-highway.js and the view block from pilot-arrival.js (hunk).
  3. Default `highway` now means: core mode 'sat' for tiles, plus `dark:set {on:true, mask:false, quiet:true}` and a new event `view:compose {imagery:'dim'|'off'|'full'}` that SV-2 listens to. Satellite and Street are full-bright. URL rules kept: `#mode=sat|street|map`, `?hwy=0`, `#view=highway`.
  4. Star preset in pilot-highway.js: `STAR = {agl: 900, pitchDeg: -28, cruise: 'FAST 1'}`; `PILOT.highway.star()`; applied on load when no deep link sets a pose, and offered as "Back to star view" in VIEW. Emit `star:pose` so HYPERJUMP and ZOOMOUT can land in it (they call `PILOT.highway.star(target)`; SV-1 does not edit their files).
  5. Apply the honesty diff; keep `highway:focus` with graph records; unknown voltage reads "unknown" and draws neutral grey.
  6. Update the help line (no more "no imagery downloads" for the default); state that Highway downloads satellite tiles near the camera and that Dark ground downloads none.
- Acceptance: `python3 -m pytest -q test_pilot_highway.py test_pilot_view.py`. Must assert: on a fresh profile the view is `highway`, core mode is `sat`, exactly one view control exists in VIEW, no element matches `[data-p-highway-toggle]`, layer ids `hwy-national` and `hwy-horizon` are absent, `PILOT.highway.star()` leaves `camLL()` at 900 m (plus or minus 20) and pitch -28 degrees (plus or minus 1), choosing Satellite then reloading keeps Satellite, and zero LiDAR requests occur in 10 s of flight.
- Dependencies: push 2 of the integration tree landed or at least frozen. Blocks SV-2 (event name) and SV-4.
- Risk: medium. Three modules (dark, arrival, highway) each think they own "on by default". Budget extra time for the fold; test_pilot_arrival.py asserts the old default and its owner must update it.

### SV-2: Ground composition: dimmed satellite near, wire to the horizon (and PERF fix 4)

- Files owned: pilot-horizon.js, test_pilot_horizon.py; pilot.js hunks. Inputs: STAR-VIEW.md "The star view, exactly" and build item 3; V5, V6, V16.
- Steps:
  1. pilot.js hunk A: `PILOT.imagery = {dim: 1, sat: 1}`; when dim is below 1, drawSat finishes with one multiply fill over the lit rects (no per-tile canvas filter; `ctx.filter` is slow or absent on phone Safari). Target brightness about 55 percent, saturation about 20 percent down. If saturation cannot be done in one cheap pass, ship brightness only and say so.
  2. pilot-horizon.js: on `view:compose {imagery:'dim'}` draw the wire over the lit disc at about 0.15 alpha and feather over the outer 25 percent of the lit extent into the full-strength wire beyond. With 'off' draw full wire everywhere. With 'full' (Satellite/Street) keep today's behaviour.
  3. PERF fix 4: cache the gradient by (hy, h) and the sorted ring by origin version; cap total wire lines at 128 on phones.
  4. pilot.js hunk B (for SV-1/SV-4): pose hook only if `flyTo`/`placeCam` cannot set the star pose from outside. Do NOT change `F`/field of view without the lead's decision (section 5).
  5. pilot.js hunk C (for SV-5): HUD text nodes written only when the string changes; `labelAvoid` rects refreshed on resize and sheet events, not every 250 ms.
- Acceptance: `python3 -m pytest -q test_pilot_horizon.py` with new cases: at the star pose on 390x844 the mean luminance of the top band below the horizon is dark (wire), the band near the camera is lit but under 60 percent of the same pixels in Satellite view, there is no hard edge (max row-to-row luminance step under a set threshold across the feather), `createLinearGradient` is called at most once in 60 steady frames (spy), and with tiles blocked the ground is full wire, not black.
- Dependencies: SV-1's `view:compose` name (agree it up front; SV-2 can start against a stub). Risk: medium-high. The multiply pass costs fill rate on phones; measure with SV-5's gate. Pixel tests are flaky on a loaded host: freeze the HUD as round 3 did.

### SV-3: Whole network: 132/66 kV and all substations simplified, coastline, cap (PERF fix 2)

- Files owned: pilot-zoomout.js/.css, test_pilot_zoomout.py, new pilot-coast.js, pilot-coast.json, build_coast.py; pilot-grid.js hunk at :168-171 only. Inputs: addenda 2 and 3, PERF REVIEW item 2, BUDGET.md snap counts, V7, V10, V11.
- Steps:
  1. PERF fix 2: `P.budget.take('zoom-wide', 2500)`, fill the cap 400 kV first (draw order unchanged), node markers by `P.budget.caps(v).nodes`, and use `P.budget.snap` instead of the minLen drop so short connecting spans survive.
  2. 132 and 66 kV at lod 4-5: pre-snapped once per level (suggest 2.5 km at lod 4, 5 km at lod 5), one thin stroke, no glow, GridAtlas colours at low alpha, drawn under 275/400, taken from the pool after 400/275. They load lazily (the budget's fetch gate holds grid_132kv/grid_66kv until lod is 3 or lower today: SV-5 changes that gate). Until loaded, the legend says "132/66 kV loading", never implies none.
  3. All substations at national/regional height: one aggregated pass (grid-binned 1 px points or density glow from the substations file already loaded), not the 150-marker cap. Named labels stay with 400 kV class. Unknown voltage class is drawn neutral grey.
  4. pilot-grid.js hunk: at lod 3 keep 132 kV on the coarse geometry (and 66 kV if the pool allows) and substations as points, so nothing vanishes between 6 km and 25 km.
  5. Coastline: new wide layer `coast` (order just above the wire ground, `wide: true`), a faint wire polyline for GB from a small pre-built file (target under 40 KB, tolerance about 1 km). Source: Natural Earth 1:50m coastline (public domain) clipped to GB, built by build_coast.py with the source URL, version and sha256 recorded; one LICENSE-MANIFEST row as a hunk. If the download is blocked in the sandbox, stop and report; do not hand-draw a coast. Credit line: "Coastline: Natural Earth, simplified, indicative".
  6. Tap a node in the overview calls `gridatlas.navigate` (hyperjump); `overview.back()` with no stored pose returns to the star pose via `PILOT.highway.star()` when present.
- Acceptance: `python3 -m pytest -q test_pilot_zoomout.py`. At 600 km on 390x844: `zoom-wide` stats show segments at or under the granted pool, 400 kV count unchanged when the pool is halved, 132 and 66 kV segment counts above zero once loaded, substations drawn above 5,000 (aggregated points count), coast layer drawn with over 200 points, and a tap on a node resolves a navigate promise.
- Dependencies: SV-5 (budget caps and fetch gate) in step 2-3; LINES3D v2 fold before the pilot-grid.js hunk. Risk: high for size. If time runs short, cut in this order: step 4, then step 6. Steps 1-3 and 5 are the owner's explicit asks.

### SV-4: HUD minimum and the star acceptance test

- Files owned: pilot.css HUD block, pilot.html hunks, new test_pilot_star.py. Inputs: STAR-VIEW.md HUD paragraph and build items 2, 8, 10; ui2 BRIEF; ui3 SUMMARY (WORDING: AMSL/AGL jargon; DESKTOP not applied); COMPASS READY (tape canvas in `.tape`).
- Steps:
  1. Write test_pilot_star.py first and run it to find what actually fails (A2, A3): on 390x844, after load in the default view, no visible interactive DOM element intersects the central 60 percent box; collapsed HUD height at most 56 px; exactly one line of readouts (HDG, ALT, SPD) plus the tape; the expanded HUD holds position, OS grid ref, nearest node, legend and the honesty line; any open card or sheet is at most 35 percent of the height and does not cover the crosshair; the honesty line is reachable in one tap.
  2. Fix what fails, by CSS first. Likely items: the Highway readout block and tag (`.p-highway-scada`, `.p-highway-tag`) move into the expanded HUD; the ARRIVAL pill and `#p-hj` pill positions (hunks to their owners if the fix is in their CSS); the place card stays hidden by default; sheet max-height 35vh on phones.
  3. ALT reads above ground in the collapsed line; plain wording ("above ground"), unknown ground reads "unknown", never 0.
  4. Thin crosshair only in the middle.
- Acceptance: `python3 -m pytest -q test_pilot_star.py test_pilot_hud.py` both green at 390x844 and 1366x768.
- Dependencies: SV-1 (Highway readout exists only after the fold); COMPASS folded (it is, in wt). Risk: low-medium; existing tests assert 'AMSL' strings (ui3 note), so wording changes need those tests updated by their owner.

### SV-5: PERF budget v2 and the open cross-lane fixes

- Files owned: pilot-budget.js, test_pilot_hwy_perf.py, BUDGET.md. Inputs: /tmp/vk/hwy/PERF/{BUDGET.md, REVIEW.md, perf-results.jsonl}, V8, V9, V12, V13.
- Steps:
  1. Budget table v2 for addenda 2-3: at lod 4-5 lines are "400 275 full strokes; 132 66 single thin stroke from the remaining pool"; nodes are "aggregated points, uncapped count, one draw pass" with the marker cap applying only to beacons and labels; lod 3 keeps 132 kV. Update `caps()` and add `caps(v).aggregate`.
  2. Fetch gate: allow grid_132kv/grid_66kv at any lod once the first paint and any jump are over (idle callback), instead of "wait until lod 3 or lower".
  3. Fix 3 as a hunk for pilot-lines3d.js: `take('lines3d', 2400)`, `caps(v).nodes` for beacons, no catenary or towers when `caps(v).towers` is false or during a jump, dashes only at lod 0 (or the darkfx dot sprite).
  4. Fix 7 as a hunk for pilot-offline.js: pause the prefetch workers while `P.budget.jumping()` and until first paint.
  5. Confirm fixes 2 (SV-3) and 4 (SV-2) by spy assertions in test_pilot_hwy_perf.py; add the scenarios never run: whole network at 600 km, street with UKPN at 300 m, and star-pose cruise with dimmed imagery.
  6. Cruise p95: use SV-2's hunk C; re-measure. Record results in BUDGET.md with host load stated. The phone reference (160 ms bench) is an assumption until a real phone is measured; keep that sentence.
- Acceptance: `HWY_THEME=<theme> HWY_PERF_STRICT=0 python3 -m pytest -q test_pilot_hwy_perf.py` green on the loaded host; on a quiet host with STRICT=1 the four scenarios meet p95 50 ms phone-equivalent, or the misses are listed with numbers. Static asserts: no `setLineDash` call inside a per-band loop above lod 0; offline prefetch references `budget.jumping`.
- Dependencies: runs last for measurement (needs SV-1 to SV-3 folded); steps 1-4 can start at once. Risk: medium; numbers from a 2-core host at load 9-12 are noise. Do not claim a pass from them.

### Order

SV-1 and SV-5 (steps 1-4) start together; SV-2 starts against the agreed `view:compose` stub; SV-3 starts with steps 1 and 5; SV-4 writes its test at once and fixes after SV-1 is folded; SV-5 measures last.

## 5. What the owner (or the lead on his behalf) must decide or do

1. Field of view: accept "900 m, -28 degrees, core field of view kept, horizon 12-25 percent from the top" (recommended, no core change), or insist on 60 degrees and a horizon near the top edge. Section 2 explains why STAR-VIEW.md's three numbers cannot all hold.
2. Confirm the one control reads Highway | Satellite | Street with "Dark ground (no imagery)" as a switch under Highway.
3. Confirm that the default now downloads satellite tiles on load (mobile data), which addendum 4 implies.
4. Coastline source: Natural Earth (public domain) is proposed. Say so if an OS or other source is preferred.
5. Fly it on a real phone once folded: the perf reference is an assumed phone, and the dimming level (55 percent) is a taste call only he can make.
6. Nothing in this lane touches GridAtlas; PRs #168 and #169 and the data-host fix are his, in other lanes.

## 6. Out of scope for STARVIEW

- LiDAR relief (pilot-relief.js, hillshade, contours, water tint, slopes) and the arrival countdown ring: ARRIVAL/relief lanes.
- LINES3D v2 fold, catenary styling, tower ticks, UKPN regional cloud and the 300 m dot gate, REPD gates, landmarks and satellite-on-landmark-arrival.
- Hyperjump landing code, JUMPUI, PILOTFUSE, PARQUET/DuckDB loading, OFFLINE beyond the one pause hunk, COMPASS/GPS.
- Pushing to cosmic, the live readback, and re-running the not-yet-run tests on wt: integrators.
- Any GridAtlas change.
