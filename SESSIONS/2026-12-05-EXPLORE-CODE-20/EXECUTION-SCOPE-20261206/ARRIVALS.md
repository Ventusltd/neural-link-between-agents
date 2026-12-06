# Scope: lane ARRIVALS (4 packages)

Written 2026-12-06 for the 40-builder round. Covers: landmark projects (REPD), satellite framing on landmark arrival, the arrival countdown under addendum 4, the LiDAR TR06 workflow the owner still has to run, and the new `pilot-relief.js`.

Theme path used below: `T = tools/explore/theme` in the integration tree `/tmp/vk/hwy/wt` (branch `hwy-integration`). Builders write drop-ins and diffs under `/tmp/vk/build/<package id>/`; only integrators commit or push cosmic.

## 1. Goal

1. Every arrival obeys addendum 4: satellite is allowed in flight; LiDAR never renders in flight and loads only after the 5 s cancellable countdown at the arrival point.
2. The 30 landmark REPD records (29 sites) are marked at every height, listed in GO, jumpable with previous/next, and arriving at one frames the project in satellite imagery with an honest REPD card.
3. Where LiDAR exists (today: OS square TR06 only, and only once the owner has run the workflow), the arrival ends in a civil-planning relief: hillshade, 2 m contours, water inferred from flat areas, optional slope hatch, all labelled indicative.

## 2. Current state

### Verified in this session
- Landmark rule re-run against `/home/claude/gridatlas/data/repd_browser_registry_202611132345.json` (11,329 records): 30 records qualify, technologies `solar` and `bess` only. Matches LANDMARK/STATUS.md. Field names: `repd_ref`, `name`, `technology`, `capacity_mw`, `status`, `latitude`, `longitude`, `repd_operator_or_applicant`, `applicant_publication_state`, `source_record_updated`, `source_row_sha256`.
- No landmark code exists. `/tmp/vk/hwy/LANDMARK/` holds STATUS.md only (design plus three coordinator approvals). There is no `pilot-landmarks.js`, no `pilot-landmarks.json`, no `pilot-relief.js` anywhere in `/tmp/vk/hwy/wt`.
- `T/pilot-arrival.js` (250 lines, folded, unpushed) implements addendum 1, not addendum 4:
  - `initial()` returns `'highway'`, and `applyView('highway')` sets mode `grid` plus `dark:set {on:true, ground:'wire'}`, so the default turns satellite off. The VIEW help text says "no imagery downloads". Both contradict addendum 4.
  - `P.arrival.view(v)` always persists (`applyView(v, true)`), so a landmark's satellite switch would overwrite the user's saved choice. No claim or veto hook exists in `begin()`.
  - The countdown is a pill under the HUD with Now and Skip, not STAR's ring at the crosshair. Fade is 1.5 s (STAR says about 1.2 s).
  - It already cancels on move (40 m or 25 m climb), on `depart`, `hyperjump:start`, `navigate:start`, and skips mid-route hops (`body.p-hj-busy`).
- `T/pilot-lidar.js` is gated (`P.lidarGated = true`), exposes `covers`, `resume`, `suspend`, `gain`, `height(lat, lon)`, `blend`, `status`, `_cache` (decoded 256x256 Float32 blocks, NaN where no data). Two ways it can still render in flight: `?lidar=1` (`forced`) streams always, and after an arrival at state `on` nothing suspends it until a core `depart` fires, so stick flight away from the arrival point keeps streaming.
- LiDAR workflow `.github/workflows/lidar-tr06.yml` and `tools/lidar/` are on cosmic `origin/main`. GitHub REST reports 0 runs of the workflow and no releases, so no LiDAR tiles exist anywhere yet.
- `.github/workflows/explore-code.yml` contains no LiDAR step. The optional "download the lidar-tr06 release into `_site`" snippet is only in `tools/lidar/README.md`. Running the workflow alone will therefore not put tiles on the site.
- `T/pilot-modes.js` already has a `hillshade(dzdx, dzdy)` helper (line 131) used by the map modes. Relief must reuse the idea, not fork a second inconsistent shade.
- Core hooks available: `PILOT.addLayer({id, order, wide, draw(cx, view, now), pick})`, `PILOT.groundSource`, `PILOT.credit(id, text)`, `PILOT.onFrame`, `PILOT.key`, `PILOT.hash`, `PILOT.budget`, event `ground:changed`, `repd:ready` and `repd:select` from `pilot-repd.js`.
- `T/inject.py`: `PILOT_FILES` is the list of byte-copied files; modules `pilot-<name>.js/.css` are discovered automatically and unranked ones load after the ranked list.

### Assumed, not verified
- The live page state. The proxy refused `code.globalgrid2050.com` from this session, so nothing here was read back live.
- That the EA 1 m DTM for TR06 downloads and builds inside the 300 MB cap and the 150 KB z16 median stop rule. Never run.
- That the workflow resolves the OSTN15 grid; otherwise heights are placed with a roughly 2 m Helmert shift (the job warns).
- That the satellite mode's ground drape can accept a per-tile overlay canvas. The relief builder must confirm this in `pilot-modes.js` and `pilot.js` as step 1 (fallback given in ARR-4).
- That STARVIEW delivers the addendum 4 default view and ground composition (SV-1 `pilot-view.js`, SV-2 composition). Confirmed in `/tmp/vk/scope/STARVIEW.md`, which also leaves landmarks, the countdown ring and relief to this lane.
- REPD loading on the custom domain. The data-host fix in 3d7d81d is unverified live, which is why the landmark seed file must work with REPD down.

## 3. Findings the coordinator should decide before build

1. **Cleve Hill is inside TR06, the only LiDAR square.** The approved landmark hook skips the LiDAR countdown at landmarks. Taken literally, the flagship landmark never shows the relief the square was built for. Recommendation (built into ARR-2 and ARR-3 below): the landmark claim vetoes only the automatic countdown; the landmark card carries a "Load LiDAR relief" button that starts the load on a tap, where `covers()` is true. Needs a yes or no.
2. **Water from flatness will over-claim at Cleve Hill.** Tiles are quantised to 0.0625 m and z16 pixels are about 1.5 m, so "slope under 0.3 degrees" means "neighbours identical after rounding". Graveney Marshes and the solar farm itself are reclaimed marsh at near-constant height, so large dry areas can pass the test. ARR-4 therefore words the tint "possible water (flat in the height model)", adds a stricter test, and is accepted only after a check against known water and known dry land. Sea may also arrive as no-data (alpha 0), which must read "unknown", not water.
3. **`?lidar=1` breaks addendum 4.** Recommendation: keep the flag for QA but make it obey the flight gate too (ARR-3). A separate `?lidar=force` is not proposed.
4. **Two metre contours on a marsh draw almost nothing.** STAR fixes 2 m. ARR-4 keeps 2 m as default and adds a 0.5 m interval automatically when the height range in view is under 6 m, stated in the legend. Drop this if the coordinator wants STAR to the letter.
5. **STAR says no countdown where there is no LiDAR; current code shows a 3 s "LiDAR unknown here" pill.** ARR-3 follows STAR: no pill, one line in the expanded HUD.

## 4. Work packages

Files not listed under a package are not to be edited by it. Shared files have one owner: the cosmic integrator owns `T/inject.py`, `T/pilot.html`, `T/pilot.js`, `T/LICENSE-MANIFEST.md`, `T/test_pilot_static.py`, `T/sw.js`, `T/pilot-offline.js` and `.github/workflows/explore-code.yml`. Packages hand the integrator exact lines in `/tmp/vk/build/<id>/INTEGRATE.md`.

### ARR-1: Landmark data, selector, beacon, GO list
- **Files owned (new):** `T/pilot-landmarks.js`, `T/pilot-landmarks.json`, `T/pilot-landmarks.css`, `T/build_landmarks.py`, `T/test_pilot_landmarks.py`.
- **Inputs:** `/tmp/vk/hwy/LANDMARK/STATUS.md` (approved design), the registry file above (record its sha256 and the GridAtlas commit `98b5004c`), `T/pilot-repd.js` (events, technology colours), `T/pilot-budget.js`, `T/pilot-hyperjump.js`, `T/pilot-graph.js`, `/tmp/vk/hwy/LEAD-DECISIONS.md`.
- **Steps:**
  1. `build_landmarks.py`: read the registry, apply the rule, write `pilot-landmarks.json` with `{schema, thresholds:{solar_mw_gt:48, bess_mw_gt:100, status:'operational'}, source, extract_label, source_sha256, built, records:[30]}`. Strictly greater than; blank or non-numeric capacity is excluded. The script fails if the count is not 30 unless `--allow-change` is passed.
  2. `pilot-landmarks.js`, pure part (UMD so node and the Python build share one rule): `select(records)`, `sites(records)` (merge records within 50 m; Cleve Hill becomes one site with two records), `tourOrder(sites)` (fixed, documented order, for example south to north), `footprint(record)` returning radius in metres from 2.0 ha/MW solar and 0.025 ha/MW BESS, flagged `estimate: true`.
  3. Runtime: load `landmarks.json` (seed). On `repd:ready`, re-run `select` on the live registry and replace the seed; expose which source is in use. If REPD fails, the seed stays and the list says "from the November 2026 extract".
  4. Beacon layer: `PILOT.addLayer({id:'landmarks', wide:true, order:95})`, screen-space diamond on a stalk, gold outline, technology fill, visible at every level of detail. Obey `PILOT.budget.caps(v)`: during a jump draw the plain glyph only (no glow, no label); pulse only when not jumping and not reduced motion. `pick` returns the site.
  5. GO sheet: a section after `[aria-labelledby=p-sheet-h-go]` with Previous and Next landmark buttons (44 px targets) and a `<details>` list of 29 sites in tour order (name, technology, MW). Keys `{` and `}`.
  6. Jump: `window.gridatlas.navigate('repd:<ref>', {speed:'hyper', source:'landmark'})`; make `repd:` ids resolve by wrapping `P.graph.byId`, with the fallback of passing the record object. Emit `landmark:select {site}` before the jump and `landmark:arrive {site}` when the navigate promise resolves. Framing is ARR-2's job, not this package's.
  7. API: `P.landmarks = {list(), sites(), byRef(ref), next(), prev(), go(ref), source(), thresholds}`.
- **Acceptance:** `python3 -m pytest -q T/test_pilot_landmarks.py` green at 390x844 with all non-local requests aborted: seed gives 30 records and 29 sites; Cleve Hill (6502 and 7856) and Shotwick (2347) present; Southwick Estate 48.0, Owls Hatch Road 48.0, Minchens Lane 100.0 and Capenhurst Lane 100.0 absent; a fixture record with blank capacity is absent; live fixture registry replaces the seed on `repd:ready`; beacon drawn at lod 5; `}` moves to the next site; node test of the pure selector agrees with the Python build.
- **Dependencies:** none to start. Integrator adds one `PILOT_FILES` line (`('pilot-landmarks.json', 'pilot/landmarks.json')`) and a LICENSE-MANIFEST row (REPD, DESNZ, OGL v3, extract label, sha256).
- **Risk:** `repd:` id resolution inside the navigate core (decision 2 fixes the id rule for substations only). Key clash check for `{` `}` on non-US keyboards: the buttons are the primary control.

### ARR-2: Landmark arrival, satellite framing and card
- **Files owned (new):** `T/pilot-landmarkview.js`, `T/pilot-landmarkview.css`, `T/test_pilot_landmarkview.py`.
- **Inputs:** ARR-1's `P.landmarks` API and events (code against the API text above; stub it in the test), ARR-3's hooks, `T/pilot-modes.js` (satellite mode), `/tmp/vk/hwy/PILOTFUSE/pilot-fuse.js` (`PILOT.fuse.gridatlasURL`, lat/lon/zoom only, decision 6).
- **Steps:**
  1. On `landmark:select`, call `P.arrivalClaims.add('landmark')` so the automatic LiDAR countdown is vetoed for that arrival. Fallback if the hook is absent: `P.arrival.skip()` after arrival.
  2. On `landmark:arrive`: frame the site. Pitch -0.95 rad; slant distance `1.2 * r / tan(min half field of view)` using the site's largest record radius, clamped to 600 m to 9 km (Cleve Hill solar gives about 1.5 km radius and roughly 7 km slant on a portrait phone; a 150 MW battery alone gives about 110 m radius, hence the lower clamp). Heading: keep the arrival heading. One eased move, none under reduced motion.
  3. Switch to satellite without saving it: `PILOT.view.set('sat', {persist:false})` (STARVIEW SV-1's `pilot-view.js`; `P.arrival.view` passes through to it). Fallback: set the mode, then restore `localStorage['pilot.view']`. Switch only if the current view is not already satellite. Restore the previous view on `depart`, on leaving 1.5 times the frame radius, or never if the user changes the view themselves while at the landmark (listen for a user-sourced `highway:set` or `mode`).
  4. Card (bottom sheet, at most 35 percent of the height, never over the crosshair, `data-p-fuse="card"`): name, technology, capacity in MW, status, "REPD operator or applicant (as published)" with the publication state, REPD ref, record updated date, both records for Cleve Hill, "Footprint shown is an estimate from capacity, not a site boundary", REPD credit with extract date, the standing honesty line (illustrative network model from public data; not live; not a connection study), and "Open in GridAtlas (2D)".
  5. If finding 1 is approved: a "Load LiDAR relief" button on the card, shown only when `P.lidar.covers()` resolves true, calling `P.arrival.load()`.
  6. Imagery failure: if satellite tiles do not load within 6 s or the device is offline without cached tiles, keep the Highway view and say "satellite imagery unknown here".
- **Acceptance:** `test_pilot_landmarkview.py` green: arriving at a stubbed landmark sets mode `sat` while `localStorage['pilot.view']` is unchanged; no countdown starts (`P.arrival.status().phase` stays `idle`); camera distance matches the formula within 5 percent for a 373 MW solar and a 150 MW battery fixture; departing restores the earlier view; a user view change at the landmark is kept; an ordinary (non-landmark) arrival does not switch view and does start the countdown; card text contains "as published" and "estimate"; no control sits in the central 60 percent of the viewport.
- **Dependencies:** ARR-1 (API), ARR-3 (hooks; fallbacks coded so the package can be tested alone). PILOTFUSE folded for the 2D link; otherwise build the URL from `GRIDNAV.encodeParams` filtered to three keys.
- **Risk:** satellite detail at 5 to 7 km slant depends on the imagery mode's zoom choice; check a screenshot of Cleve Hill and Shotwick. The restore logic must not fight ARR-3's view state.

### ARR-3: Arrival countdown and default view under addendum 4
- **Files owned:** `T/pilot-arrival.js`, `T/pilot-arrival.css`, `T/pilot-lidar.js`, `T/test_pilot_arrival.py` (copy from `/tmp/vk/hwy/ARRIVAL/test_pilot_arrival.py`; run with `THEME=<theme> ARRIVAL_TREE=`). This package is the single owner of `pilot-arrival.js` and `pilot-lidar.js`; ARR-2 and ARR-4 only call their APIs.
- **Inputs:** `/tmp/vk/hwy/BRIEF.md` addenda 1 and 4, `/tmp/vk/hwy/STAR/STAR-VIEW.md` (items 7 and 8), `/tmp/vk/hwy/lead/STATUS.md` (DARKSCADA reconcile note: keep one three-way VIEW row).
- **Steps:**
  1. View state is NOT this package's. STARVIEW SV-1 creates `T/pilot-view.js` (`PILOT.view.get()/set()`, one key `pilot.view`, the single VIEW row, the addendum 4 default) and writes a hunk removing the view block from `pilot-arrival.js` (lines 26, 180-226). ARR-3 applies that hunk, and POLISH-2's label-string hunk, as the single owner of the file; nobody else edits it. After the hunk, `pilot-arrival.js` holds the countdown only, and `P.arrival.view` becomes a thin pass-through to `PILOT.view`. ARR-3 asks SV-1 for one addition: `PILOT.view.set(v, {persist:false})` (a temporary view that is not saved and that `PILOT.view.restore()` undoes). If SV-1 cannot add it, ARR-2 uses its storage-restore fallback.
  2. Flight gate, the addendum 4 rule in one place: LiDAR may be enabled only in phases `loading`, `fading`, `on`, and only within a radius of the arrival point (default 1,500 m horizontal, 1,000 m climb). Leaving it, or camera speed above 60 m/s, calls `suspend('left')`. In `pilot-lidar.js`, make `forced` obey `suspend()` and never start on load; `?lidar=1` then means "skip the countdown on arrival", documented in the header.
  3. Hooks: `P.arrivalClaims = {add(name), remove(name), has()}`, consumed once in `begin()` (a claim vetoes the automatic countdown for that arrival and is cleared on `depart`); `P.arrival.view(v, {persist:false})` as a pass-through to `PILOT.view`; `P.arrival.load()` (manual start, same coverage check, used by ARR-2); `arrival:state` gains `phase:'vetoed'`.
  4. Countdown presentation per STAR: see-through ring round the crosshair counting 5 to 1 with a skip X of 44 px; any stick or drag input, tap on the map or new jump cancels it. No motion in CSS under reduced motion; the count still shows as a number. Where `covers()` is false or unknown: no ring, and one line "LiDAR unknown here" in the expanded HUD (and "(offline)" when offline).
  5. Relief hand-off: at zero, `lid.resume()`, then fade over 1.2 s by driving `P.lidar.gain(k)` and emitting `relief:gain {k}`; emit `relief:off` on every suspend. ARR-4 listens; ARR-3 never draws relief.
  6. Extend the test file: drop the old default-view assertions (they move to SV-1's `test_pilot_view.py`); no LiDAR request is made during a hyperjump, during stick flight after leaving the radius, or with `?lidar=1` before arrival (count requests to `/lidar/` other than `index.json`); a claim vetoes the countdown; skip and move cancel; no ring where the index lists no tiles.
- **Acceptance:** the extended `test_pilot_arrival.py` green on the integration theme, plus `test_pilot_static.py` still green (run by the integrator). Manual check at 390x844: nothing in the central 60 percent except the ring during the count.
- **Dependencies:** STARVIEW SV-1 (view hunk and `PILOT.view`), POLISH-2 (label strings), FLIGHT-3 (may deliver an `arrival.diff` for its arrival event names). Steps 2 to 5 can start at once; ARR-3 publishes its event contract first in `/tmp/vk/build/ARR-3/CONTRACT.md`.
- **Risk:** highest of the four, because three other packages send hunks for `pilot-arrival.js`; apply them in the order SV-1, FLIGHT-3, POLISH-2 and re-run the test after each. The radius gate must not suspend during the arrival ease itself.

### ARR-4: LiDAR relief for civil planning, and the tile hand-off
- **Files owned (new):** `T/pilot-relief.js`, `T/pilot-relief.css`, `T/test_pilot_relief.py`, plus two diffs for the integrator: `/tmp/vk/build/ARR-4/explore-code-lidar-step.diff` and `/tmp/vk/build/ARR-4/lidar-readme.diff` (for `tools/lidar/README.md`, which still says `/cosmic/lidar/`).
- **Inputs:** `P.lidar` (`height`, `_cache`, `tileXY`, `tileMetres`, `status`, `CREDIT`), ARR-3 events `relief:gain` and `relief:off`, `T/pilot-modes.js` hillshade helper and drape code, STAR-VIEW.md paragraph "LiDAR relief for civil planning".
- **Steps:**
  1. First hour: read how the satellite and wire grounds are drawn (`pilot-modes.js` drape, `pilot.js` ground mesh) and choose the draw path. Preferred: a `PILOT.addLayer` drawn just above the ground (order below lines and beacons) that paints one pre-rendered canvas per LiDAR block through the same projected quads the imagery uses. Fallback: project an 8x8 subdivided mesh per block yourself with the core projection and `drawImage` with clipping. Record the choice in the file header.
  2. Per decoded block (256x256 heights), build an offscreen canvas once and cache it (same LRU size as the LiDAR cache, dropped when the block is evicted). Work in a time-sliced queue, at most 4 ms per frame, nothing during a jump.
  3. Hillshade: light from the north-west at 45 degrees, pixel size from `tileMetres(lat, z)`, multiplied into the ground (dark and light as alpha, no colour).
  4. Contours: 2 m interval, faint wire tone, index line every 10 m slightly stronger. If finding 4 is approved, add 0.5 m lines when the visible height range is under 6 m and say so in the legend.
  5. Possible water: pixels whose 3x3 neighbourhood is exactly level after quantisation, grown into regions, kept only if at least 0.5 ha, and at least 90 percent of the region shares one height value. Tint deep teal with a thin shoreline. No-data pixels are never water; they stay untouched and count as unknown. Label: "possible water (flat in the height model)".
  6. Slope hatch, off by default, VIEW > Relief > Slopes: three amber bands at 5 to 10, 10 to 20 and over 20 percent. Slope from central differences in metres.
  7. VIEW > Relief group: Relief on/off (default on after an arrival load), Contours, Possible water, Slopes. Legend and one credit line through `PILOT.credit('relief', ...)`: "Relief derived from the Environment Agency 1 m height model (OGL v3). Indicative only; not a survey; possible water is inferred from flat areas." The existing EA credit from `pilot-lidar.js` stays.
  8. Opacity follows `relief:gain`; `relief:off` hides at once and stops the queue. The module never calls `P.lidar.resume()` and never fetches.
  9. Deploy diff: add the optional release-download step from `tools/lidar/README.md` to `explore-code.yml` after "Assemble the site" (fail-safe warning when no release exists), and correct the README paths for the custom domain (`/lidar/index.json`).
- **Acceptance:** `test_pilot_relief.py` green using a synthetic fixture served at `/lidar/` (marked FIXTURE): a tilted plane produces a uniform shade and evenly spaced contours at the expected count; a 1 ha level pond inside sloping ground is tinted and a 0.2 ha level patch is not; a no-data hole is neither tinted nor shaded; a 15 percent ramp falls in the middle slope band only when Slopes is on; zero relief pixels are drawn before `relief:gain` and after `relief:off`; no request leaves the module; frame time on the fixture stays under the PERF budget with `HWY_PERF_STRICT=0`. After the owner's real tiles exist: one screenshot each of Cleve Hill, Faversham Creek and Oare Marshes in `/tmp/vk/build/ARR-4/shots/`, with a written note of where the water tint is right and wrong.
- **Dependencies:** ARR-3 for the events (stub them in the test). Real tiles from the owner for the screenshot check only.
- **Risk:** false water on flat marsh (finding 2); canvas cost on phones; the drape path may need a small core hook, which must go to the integrator as a diff, not be edited here.

## 5. What the owner must do himself

1. **Run the LiDAR job.** GitHub, repository Ventusltd/cosmic, Actions, "lidar-tr06", Run workflow, defaults (square TR06, source auto, format png, vstep 0.0625, release true). Up to 90 minutes. It has never been run.
2. **Read the job summary.** Check: total size under 300 MB; z16 median under 150 KB (above that the agreed stop rule applies: stay on the existing terrain plus hillshade); the line "OSTN15 in use" (if it warns, positions are about 2 m off and the job should be re-run).
3. **Confirm the release exists** (Releases, tag `lidar-tr06`, file `lidar-tr06-tiles.tar.gz`).
4. **Approve the deploy step.** The integrator will propose a small addition to `explore-code.yml` that unpacks that release into the site. A workflow-file change may need the owner's own push or approval. Until it is merged and a deploy runs, Drone View will keep saying "LiDAR unknown here" everywhere.
5. **Decide findings 1 to 5 in section 3** (most important: whether a landmark may offer a manual "Load LiDAR relief" button, and the "possible water" wording).
6. **After deploy,** open Drone View at Cleve Hill on a phone and say whether the relief and the water tint match what he knows of the site.

## 6. Out of scope for this lane

- The satellite-to-wire ground composition itself (`pilot-horizon.js`, `pilot-dark.js`, `pilot-highway.js`), the star camera pose, HUD collapse and removal of the centre control cluster.
- Hyperjump and navigate internals, `gridnav-core.js`, the network graph, raised lines, substations and UKPN secondaries.
- REPD site polygons (GridAtlas has none; footprints stay estimates), any change to the 48 MW and 100 MW thresholds, and any landmark not in REPD.
- Any LiDAR square other than TR06, national LiDAR, offline caching of LiDAR or relief (OFFLINE lane), and PMTiles reading in the browser.
- GridAtlas changes of any kind, including the custom-domain base-path fix and PRs #168 and #169.
- Pushing cosmic, editing `inject.py`, `pilot.html`, `pilot.js`, the licence manifest or workflow files directly.
