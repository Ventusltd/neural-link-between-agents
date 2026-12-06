# MASTER SCOPE: Drone View Grid Highway build, 40 work packages

Written 2026-12-06 by the SYNTHESIS lane from the nine lane scopes in this folder (INTEGRATION, NAVIGATION, STARVIEW, DATA, ARRIVALS, FLIGHT, GRIDATLAS, POLISH, QA; all nine were READY) and the coordinator's rulings. Machine-readable copy with one builder prompt per package: `PACKAGES.json`. Where a lane scope and this file disagree, this file wins; where this file and an owner addendum disagree, the addendum wins.

## 1. One-page summary

**Aim.** 220 testers are waiting and the owner will not share links until the grid loads. So the build has two jobs, in this order: (1) make the grid load on both live sites and prove it from a real browser; (2) finish the Grid Highway as the owner described it in addenda 1 to 4.

**Where things stand.**
- cosmic `origin/main` is `dd15421`. It holds Highway 1/3 plus a three-step grid data fallback in `pilot.js` (new GridAtlas host with an 8 s wait, then the pinned raw.githubusercontent copy, then the old host).
- Nobody has seen the grid load on the live site from a real browser since the fix. The sandbox cannot reach the live hosts. This is the largest unknown.
- The integration tree `/tmp/vk/hwy/wt` (branch `hwy-integration`) is still based on `31af584` and holds unpushed stage 2 (ZOOMOUT, HYPERJUMP, PERF, ARRIVAL, COMPASS, OFFLINE). Pushed as it is, it would undo the data fix. WP01 rebases it first.
- Stage 2 as folded turns satellite off by default. The owner said at 15:11 that satellite near the camera is the default, so stage 2 does not ship until that is changed (WP09 writes the hunk, WP01 ships it).
- Not folded yet: DARKSCADA, PILOTFUSE, LINES3D v2, JUMPUI (3 failing tests, diff no longer applies), LANDMARK (design only), PARQUET (never run in a browser), EXPLORE.
- GridAtlas: the custom-domain base-path fix is unfinished (Lightning REPD rows read "Load failed"); draft PRs #168 and #169 wait for the owner.

**The plan.** 40 packages, one builder each, in three waves: 17, then 14, then 9. Four of them are integrators; only WP01 pushes to cosmic, at most twice an hour, and every deploy is read back. GridAtlas work is branch plus draft PR only; the owner merges.

**What the owner gets first.** A live smoke test that runs in GitHub Actions after every deploy (WP06, WP07), the GridAtlas base-path fix as two draft PRs (WP04), a live address probe (WP05), and stage 2 on the live site with the data fix intact and satellite near the camera (WP01).

**What only the owner can do.** Tick "Enforce HTTPS" for the GridAtlas custom domain, load both sites on his phone, merge the GridAtlas PRs, approve workflow files, and run the LiDAR job. Section 6 lists these in order.

**Defaults applied where the owner has not answered.** The dark default view is named "Grid Highway". The HUD says "HEIGHT" with "above sea level". Next at a substation with no known connection says "unknown" and does not move. The core field of view is kept (900 m, pitch -28 degrees, horizon 12 to 25 percent from the top).

## 2. Package list

Lane ids are the ids used inside each lane's own scope file, where the full steps are.

| WP | Lane id | Wave | Title |
|---|---|---|---|
| WP01 | INT-1 | 1 | Push holder: rebase the integration tree onto dd15421, ship stage 2 with the satellite-near default |
| WP02 | INT-4 | 1 | Live sentinel: read back dd15421 and every later deploy; rollback drill |
| WP03 | DATA-1 | 1 | Grid data host: verify live, fix link targets, honest failure message with Retry, host test |
| WP04 | GA-1 | 1 | GridAtlas: finish the custom-domain base-path fix (lightning REPD rows "Load failed") as draft PRs A and B |
| WP05 | GA-2 | 1 | GridAtlas: live address probe (CORS, redirect, HTTPS) as a workflow, and the homepage check |
| WP06 | QA-2 | 1 | Live smoke test: the grid layers really load on the deployed site, in a real browser with no mirror |
| WP07 | QA-3 | 1 | CI: a broken data host fails the deploy check; live smoke runs after every deploy |
| WP08 | INT-3 | 1 | Gate keeper: browser lock, test gate, worktrees, push guard |
| WP09 | INT-2 | 1 | Fold integrator: stage 2 default-view hunk, train 3, and the merge queue |
| WP10 | QA-1 | 1 | Owner-rules test: the binding addenda 1 to 4 as 17 rules, run on every train |
| WP11 | NAV-3 | 1 | Graph, node ids and all 5,800 substations resolvable |
| WP12 | NAV-1 | 1 | Hyperjump finish: focus and ready events, one step control, honest step at unconnected substations |
| WP13 | SV-1 | 1 | Fold DARKSCADA: one Highway, Satellite, Street control, single view state, star pose |
| WP14 | SV-5 | 1 | Phone budget v2 for the whole network, the open cross-lane performance hunks, final measurement |
| WP15 | DATA-5 | 1 | LINES3D v2: cable index, raised lines from release data, licence row; single owner of pilot-grid.js |
| WP16 | ARR-1 | 1 | Landmarks: REPD selector, 30-row seed, beacon at every height, GO list and keys |
| WP17 | POLISH-4 | 1 | Links into Drone View from the site, and a guard test for the v2 clean UI rules |
| WP18 | SV-2 | 2 | Ground composition: dimmed satellite near the camera, wire to the horizon |
| WP19 | SV-3 | 2 | Whole network from height: 132 and 66 kV and all substations aggregated, coastline wire |
| WP20 | ARR-3 | 2 | Arrival countdown under addendum 4: ring at the crosshair, LiDAR only after arrival; owner of pilot-arrival.js and pilot-lidar.js |
| WP21 | NAV-2 | 2 | Jump UI repair: typeahead in GO, one previous and one next control, contract ids |
| WP22 | POLISH-3 | 2 | Hand-off to GridAtlas (2D), provenance on cards, idle pacing, agent API files |
| WP23 | DATA-3 | 2 | Regional UKPN secondaries cloud and the one-schema DNO source registry |
| WP24 | DATA-2 | 2 | Parquet query plane through DuckDB-WASM, measured first, off by default |
| WP25 | SV-4 | 2 | HUD minimum and the star acceptance test |
| WP26 | POLISH-2 | 2 | Plain words: heights, one name "Grid Highway", small state and card fixes |
| WP27 | FLIGHT-1 | 2 | Compass and GPS, honest on every phone |
| WP28 | FLIGHT-2 | 2 | Stick feel and the Fly here finish |
| WP29 | GA-3 | 2 | GridAtlas: make draft PRs #169 and #168 ready for the owner, in order |
| WP30 | QA-4 | 2 | Go or no-go checklist and the real-device matrix |
| WP31 | QA-5 | 2 | One-page tester guide and feedback form wording |
| WP32 | ARR-2 | 3 | Landmark arrival: satellite framing, card with REPD fields, manual LiDAR relief button |
| WP33 | ARR-4 | 3 | LiDAR relief for civil planning: hillshade, contours, possible-water tint, slopes |
| WP34 | NAV-4 | 3 | Strict cross-app parity run: Drone View (3D) against the GridAtlas preview (2D) |
| WP35 | NAV-5 | 3 | Events contract text and the end-to-end navigation test across all substations |
| WP36 | DATA-4 | 3 | Offline pack: host list, parquet, registry and agent API files; pause during a jump |
| WP37 | FLIGHT-3 | 3 | SatNav route inside Drone View with one camera owner |
| WP38 | POLISH-1 | 3 | Layout, SUBS chips and first-load fixes, with a visual check |
| WP39 | GA-4 | 3 | GridAtlas: export line and cable placement tags in a new dated data release |
| WP40 | QA-6 | 3 | Monitoring after launch: scheduled live watch, one-line reports, triage rules |

Waves: wave 1 = WP01 to WP17 (start at once; cosmic builders need only tag `base/1`, which WP01 cuts in its first minutes). Wave 2 = WP18 to WP31 (need wave 1 packages or tag `base/2`). Wave 3 = WP32 to WP40.

## 3. The 40 work packages

`T/` in a lane scope means `tools/explore/theme/`. "Hunks" names what a package may not edit itself and who applies it. Hunks are written to `/tmp/vk/build/<WP>/HUNKS/<file>.diff`. If the owning package has already merged, the hunk goes to WP09.

### WP01: Push holder: rebase the integration tree onto dd15421, ship stage 2 with the satellite-near default
- Lane: INTEGRATION (lane id INT-1). Wave: 1.
- Files owned: `/tmp/vk/hwy/wt (branch hwy-integration)`; `/tmp/vk/build/PUSH.lock`; `/tmp/vk/build/PUSH-LOG.md`; `tools/explore/theme/pilot.js`; `tools/explore/theme/pilot.html`; `tools/explore/theme/inject.py`; `tools/explore/theme/test_pilot_static.py`; `tools/explore/theme/test_ide.py`; `tools/explore/theme/LICENSE-MANIFEST.md`; `tools/explore/theme/NAVIGATE-CONTRACT.md`; `docs/GRID-HIGHWAY-NAVIGATE-API.md`; `.github/workflows/explore-code.yml`
- Hunks: Applies every hunk other packages write for the hot files listed here.
- Dependencies: none
- Acceptance test: hwy-integration is a descendant of dd15421 and `grep -c raw.githubusercontent tools/explore/theme/pilot.js` is above 0; every suite in INTEGRATION.md section 7 step 2 is green with logs in /tmp/vk/build/gate/2/; a fresh profile loads with satellite tiles near the camera (WP09 hunk in); push 2 is a fast-forward, at least 20 minutes after the last push, with a PUSH-LOG line; tag base/2 exists.

### WP02: Live sentinel: read back dd15421 and every later deploy; rollback drill
- Lane: INTEGRATION (lane id INT-4). Wave: 1.
- Files owned: `/tmp/vk/build/LIVE-LOG.md`; `/tmp/vk/build/live/`; `/tmp/vk/build/bin/readback.sh`; `/tmp/vk/build/ROLLBACK.md`
- Hunks: None.
- Dependencies: none
- Acceptance test: LIVE-LOG.md has one line each for 31af584, dd15421, push 2 and push 3 giving deployed sha, byte check and marker strings (for dd15421: `raw.githubusercontent.com/Ventusltd/gridatlas` and `gridatlas.globalgrid2050.com` in the served pilot.js); a rehearsed `git revert` of the stage 2 commit on a scratch branch leaves test_pilot_static.py green; ROLLBACK.md states the rule that sw.js is never deleted.

### WP03: Grid data host: verify live, fix link targets, honest failure message with Retry, host test
- Lane: DATA (lane id DATA-1). Wave: 1.
- Files owned: `tools/explore/theme/test_pilot_datahost.py (new)`; `tools/explore/theme/pilot-subfind.js`; `tools/explore/theme/pilot-repd.js`; `tools/explore/theme/pilot-vicinity.js`; `tools/explore/theme/pilot-lightning.js (outside the verbatim block at :59)`; `tools/explore/theme/test_pilot_subfind.py`
- Hunks: pilot.js hunk (gaLink, status, failure event) to WP01; pilot-graph.js and test_pilot_graph.py host lines to WP11; pilot-grid.js:48 to WP15; pilot-goto.js:160 to WP26.
- Dependencies: WP01 (tag base/1)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_datahost.py` green with routed hosts: new host serves; new host fails and the pinned raw copy serves; both fail and the old host serves; all fail and the message plus Retry show and Retry reloads the layers; link targets point at gridatlas.globalgrid2050.com; test_pilot_subfind.py still green; `grep -n "ventusltd.github.io/gridatlas" pilot*.js` shows only the two verbatim blocks, the host list and comments.

### WP04: GridAtlas: finish the custom-domain base-path fix (lightning REPD rows "Load failed") as draft PRs A and B
- Lane: GRIDATLAS (lane id GA-1). Wave: 1.
- Files owned: `gridatlas: atlas/modules/202612060240-base-path.js`; `gridatlas: atlas/manifests/202612060240-composition.json`; `gridatlas: atlas/v/202612060240/**`; `gridatlas: tools/custom-domain/base-path.test.mjs`; `gridatlas: tools/custom-domain/base-path-browser.py`; `gridatlas: tools/custom-domain/inventory.mjs`; `gridatlas: tools/proofs/202612060240-base-path.proof.mjs`; `gridatlas: atlas/current.json and STATE.md (promotion PR B only; single owner across all packages)`
- Hunks: None.
- Dependencies: none
- Acceptance test: Unit test 23+ pass; proof passes; the browser test loads Lightning REPD rows and Offtakers at both bases (ventusltd.github.io/gridatlas/ and the custom-domain root) and a control run without the module reproduces "Load failed"; `node tools/scope/loop.mjs lint` clean and `state --stdout` equals STATE.md; PR A (additive preview) and PR B (promotion) are open as drafts, each listing files changed and stating nothing was merged or deployed.

### WP05: GridAtlas: live address probe (CORS, redirect, HTTPS) as a workflow, and the homepage check
- Lane: GRIDATLAS (lane id GA-2). Wave: 1.
- Files owned: `gridatlas: tools/custom-domain/live-probe.mjs (new)`; `gridatlas: .github/workflows/custom-domain-live-probe.yml (new)`; `homepage repo: index.html (regenerated), config/active-pages.yaml, scripts/release_gridatlas.py, tests/test_release_gridatlas.py`; `/tmp/vk/build/WP05/PROBE-TABLE.md`
- Hunks: Any cosmic host change goes to WP01 as a diff; it is probably not needed after dd15421.
- Dependencies: none
- Acceptance test: The probe PR is open as a draft and, once the owner runs it, prints one table: for each of the new host, the old host and the raw copy, the HTTP status, final URL, redirect chain, certificate validity and access-control-allow-origin for a release data file and a parquet file; the homepage PR, if one is needed, shows "Validate version catalogue" green.

### WP06: Live smoke test: the grid layers really load on the deployed site, in a real browser with no mirror
- Lane: QA (lane id QA-2). Wave: 1.
- Files owned: `tools/explore/live/smoke_live.py (new)`; `tools/explore/live/live_urls.json (new; the one list of data requests, reused by WP05 and WP07)`; `tools/explore/live/README.md (new)`
- Hunks: None.
- Dependencies: none
- Acceptance test: The fault self-test against a local fake gives 3 fails and 1 pass with the correct reasons (redirect across origins, missing CORS header, bad certificate or timeout, healthy); `python3 tools/explore/live/smoke_live.py --url LIVE` writes live_smoke.json with one row per data request (final host, status, bytes, feature count) and per layer, three screenshots, and exits 0, 1 (fail) or 2 (could not run from here), never a pass when it could not reach the site.

### WP07: CI: a broken data host fails the deploy check; live smoke runs after every deploy
- Lane: QA (lane id QA-3). Wave: 1.
- Files owned: `tools/explore/live/check_hosts.py (new)`; `.github/workflows/pilot-live-smoke.yml (new)`
- Hunks: explore-code.yml step "Data hosts answer (Drone View)" to WP01; workflow files may need the owner to commit them.
- Dependencies: WP06
- Acceptance test: `actionlint` clean on the new workflow and on the explore-code.yml diff; check_hosts.py against a local fake (cross-origin redirect, missing CORS header, 404, healthy) reports each correctly using only the standard library; pilot-live-smoke.yml triggers on completion of explore-code and by hand, runs WP06's script, uploads live_smoke.json and screenshots, and fails when any grid layer has no features.

### WP08: Gate keeper: browser lock, test gate, worktrees, push guard
- Lane: INTEGRATION (lane id INT-3). Wave: 1.
- Files owned: `/tmp/vk/build/bin/gate.sh`; `/tmp/vk/build/bin/brun.sh`; `/tmp/vk/build/bin/mkwt.sh`; `/tmp/vk/build/bin/enqueue.sh`; `/tmp/vk/build/locks/`; `/tmp/vk/build/RULES.md`; `/home/claude/cosmic/.git/hooks/pre-push (local, not committed)`
- Hunks: None.
- Dependencies: none
- Acceptance test: Two brun.sh calls started together run one after the other; `gate.sh A /tmp/vk/hwy/wt` matches a hand run; a push from a builder worktree is refused and a push by the holder named in PUSH.lock passes (dry run); 40 worktrees /tmp/vk/build/wt/WPnn exist on branches pkg/WPnn; RULES.md publishes one timing per suite.

### WP09: Fold integrator: stage 2 default-view hunk, train 3, and the merge queue
- Lane: INTEGRATION (lane id INT-2). Wave: 1.
- Files owned: `/tmp/vk/build/train (branches train/<n>)`; `/tmp/vk/build/QUEUE.tsv`; `tools/explore/theme/pilot-sheet.js (single owner; all lanes send hunks)`; `tools/explore/theme/pilot-modes.js`; `tools/explore/theme/pilot-arrival.js lines 180-190 and help text :225, once, before tag base/2 (then WP20 owns the file)`; `any theme file no package owns`
- Hunks: Receives hunks for pilot-sheet.js from WP21, WP22, WP26, WP38, and late hunks for files whose owning package has already merged.
- Dependencies: WP01 (local stage 2 commit)
- Acceptance test: Stage 2 hunk: on a fresh profile test_pilot_arrival.py asserts core mode `sat` with the dark wire beyond the lit tiles, and zero LiDAR requests in flight. train/3 passes gate tier C and strict CROSSTEST. Every later train has one commit per package, a gate log in /tmp/vk/build/gate/<n>/, and no package touching a file it does not own.

### WP10: Owner-rules test: the binding addenda 1 to 4 as 17 rules, run on every train
- Lane: QA (lane id QA-1). Wave: 1.
- Files owned: `tools/explore/theme/test_highway_rules.py`; `tools/explore/theme/_v2rules.py`; `/tmp/vk/hwy/QA/baseline/**`
- Hunks: None.
- Dependencies: WP01 (tag base/1)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_highway_rules.py` collects 17 rules at 390x844; each is pass, fail, or xfail naming the package that will build it, never a silent skip: Highway default with satellite near the camera; 400, 275, 132 and 66 kV each draw at street, regional and national height; zero LiDAR requests in flight or during a jump; honesty line reachable in one tap; no location prompt on load; unknown shown as "unknown", never 0; no banned wording in visible strings. The run on base/1 and on each train is recorded in /tmp/vk/build/WP10/RULES-RUN.md.

### WP11: Graph, node ids and all 5,800 substations resolvable
- Lane: NAVIGATION (lane id NAV-3). Wave: 1.
- Files owned: `tools/explore/theme/pilot-graph.js`; `tools/explore/theme/build_graph.py`; `tools/explore/theme/test_pilot_graph.py`; `tools/explore/theme/pilot-graph.json (frozen, sha c87b8b41; rebuild only with the owner's yes)`
- Hunks: None.
- Dependencies: WP01 (tag base/1)
- Acceptance test: `GRAPH_DIR=tools/explore/theme python3 -m pytest -q tools/explore/theme/test_pilot_graph.py` green with new tests: every one of the 5,800 source features has a unique id; byId(id) round-trips for all of them; nidFor returns null before the join; the id-rule comparison against the GridAtlas preview module prints 0 mismatches or a written list; no record has kv 33 where the source voltage is empty.

### WP12: Hyperjump finish: focus and ready events, one step control, honest step at unconnected substations
- Lane: NAVIGATION (lane id NAV-1). Wave: 1.
- Files owned: `tools/explore/theme/pilot-hyperjump.js`; `tools/explore/theme/test_pilot_hyperjump.py`
- Hunks: None.
- Dependencies: WP01 (tag base/1), WP11 (nidFor; stub until it lands)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_hyperjump.py` green with the real pilot-graph.js: one highway:focus per arrival with the same id as here().id; `document.querySelector("#p-hj") === null`; step at an unconnected substation rejects worded "unknown" and the camera does not move; gridatlas:ready fires once; a registered `repd:` resolver is called and an unregistered prefix rejects UNKNOWN_TARGET.

### WP13: Fold DARKSCADA: one Highway, Satellite, Street control, single view state, star pose
- Lane: STARVIEW (lane id SV-1). Wave: 1.
- Files owned: `tools/explore/theme/pilot-highway.js`; `tools/explore/theme/pilot-highway.css`; `tools/explore/theme/test_pilot_highway.py`; `tools/explore/theme/pilot-view.js (new)`; `tools/explore/theme/test_pilot_view.py (new)`
- Hunks: pilot-arrival.js view-block removal to WP20; module order and tags to WP01.
- Dependencies: WP01 (tag base/1), WP09 (stage 2 default hunk, same event names)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_highway.py tools/explore/theme/test_pilot_view.py` green: fresh profile gives view `highway` with core mode `sat`; exactly one view control in VIEW; layers hwy-national and hwy-horizon absent; PILOT.highway.star() leaves the camera at 900 m (plus or minus 20) and pitch -28 degrees (plus or minus 1); choosing Satellite then reloading keeps Satellite; PILOT.view.set("sat",{persist:false}) changes the view and leaves localStorage pilot.view unchanged; zero LiDAR requests in 10 s of flight.

### WP14: Phone budget v2 for the whole network, the open cross-lane performance hunks, final measurement
- Lane: STARVIEW (lane id SV-5). Wave: 1.
- Files owned: `tools/explore/theme/pilot-budget.js`; `tools/explore/theme/test_pilot_hwy_perf.py`; `/tmp/vk/hwy/PERF/BUDGET.md`
- Hunks: pilot-lines3d.js (fix 3) to WP15; pilot-offline.js (fix 7) to WP36.
- Dependencies: WP01 (tag base/1)
- Acceptance test: `HWY_THEME=tools/explore/theme HWY_PERF_STRICT=0 python3 -m pytest -q tools/explore/theme/test_pilot_hwy_perf.py` green; caps(v) at lod 4 and 5 allows 132 and 66 kV as one thin stroke and returns caps(v).aggregate for substations; the fetch gate releases grid_132kv and grid_66kv after first paint at any height; three new scenarios exist (whole network at 600 km, street with secondaries at 300 m, star-pose cruise); BUDGET.md states host load beside every number and claims no pass from a loaded host.

### WP15: LINES3D v2: cable index, raised lines from release data, licence row; single owner of pilot-grid.js
- Lane: DATA (lane id DATA-5). Wave: 1.
- Files owned: `tools/explore/theme/pilot-lines3d.js`; `tools/explore/theme/pilot_lines3d_place.py`; `tools/explore/theme/test_pilot_lines3d.py`; `tools/explore/theme/pilot-grid.js (single owner; WP03, WP14 and WP19 send hunks)`
- Hunks: LICENSE-MANIFEST row (OSM, ODbL, via GridAtlas v7 data, globalgrid2050@bec6cdd) to WP01.
- Dependencies: WP01 (tag base/1)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_lines3d.py` 11 or more passed on the current base; `git apply --check` of the v2 diff passes; unknown voltage draws neutral grey, never the 33 kV class; the manifest row fragment exists; one 390x844 screenshot shows a dashed ground-level cable and a raised overhead line.

### WP16: Landmarks: REPD selector, 30-row seed, beacon at every height, GO list and keys
- Lane: ARRIVALS (lane id ARR-1). Wave: 1.
- Files owned: `tools/explore/theme/pilot-landmarks.js (new)`; `tools/explore/theme/pilot-landmarks.json (new)`; `tools/explore/theme/pilot-landmarks.css (new)`; `tools/explore/theme/build_landmarks.py (new)`; `tools/explore/theme/test_pilot_landmarks.py (new)`
- Hunks: PILOT_FILES line and REPD licence row to WP01; GO section hunk for pilot-sheet.js to WP09 if the section cannot be injected at runtime.
- Dependencies: WP01 (tag base/1)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_landmarks.py` green at 390x844 with all non-local requests aborted: seed gives 30 records and 29 sites; Cleve Hill (6502, 7856) and Shotwick (2347) present; the four sites at exactly 48.0 MW or 100.0 MW absent; a record with blank capacity absent; a live fixture registry replaces the seed on repd:ready; beacon drawn at lod 5; `}` moves to the next site; the node selector agrees with the Python build.

### WP17: Links into Drone View from the site, and a guard test for the v2 clean UI rules
- Lane: POLISH (lane id POLISH-4). Wave: 1.
- Files owned: `tools/explore/build.py (nav line near 3328 and the llms.txt writer near 3600 only)`; `tools/explore/extras.py (link_index text only)`; `tools/explore/theme/test_pilot_v2_guard.py (new)`; `tools/explore/theme/V2-RULES.md (new)`
- Hunks: None.
- Dependencies: WP01 (tag base/1)
- Acceptance test: A local site build shows the Drone View link on index.html and one line in llms.txt; building twice gives identical bytes; `python3 -m pytest -q tools/explore/theme/test_pilot_v2_guard.py` passes on base/1 at 390x844 and 1366x768; its run on each later train is recorded as pass or as a list of breaches handed to WP09.

### WP18: Ground composition: dimmed satellite near the camera, wire to the horizon
- Lane: STARVIEW (lane id SV-2). Wave: 2.
- Files owned: `tools/explore/theme/pilot-horizon.js`; `tools/explore/theme/test_pilot_horizon.py`
- Hunks: pilot.js hunks A (imagery dim), B (pose hook, only if needed) and C (HUD write-on-change) to WP01.
- Dependencies: WP13
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_horizon.py` green with new cases at the star pose on 390x844: the band below the horizon is dark wire; the band near the camera is lit but under 60 percent of the same pixels in Satellite view; no hard edge across the feather; createLinearGradient is called at most once in 60 steady frames; with tiles blocked the ground is full wire, not black.

### WP19: Whole network from height: 132 and 66 kV and all substations aggregated, coastline wire
- Lane: STARVIEW (lane id SV-3). Wave: 2.
- Files owned: `tools/explore/theme/pilot-zoomout.js`; `tools/explore/theme/pilot-zoomout.css`; `tools/explore/theme/test_pilot_zoomout.py`; `tools/explore/theme/pilot-coast.js (new)`; `tools/explore/theme/pilot-coast.json (new)`; `tools/explore/theme/build_coast.py (new)`
- Hunks: pilot-grid.js :168-171 to WP15; Natural Earth licence row and PILOT_FILES line to WP01.
- Dependencies: WP14, WP15
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_zoomout.py` green at 600 km on 390x844: zoom-wide segments at or under the granted pool; the 400 kV count unchanged when the pool is halved; 132 and 66 kV segment counts above zero once loaded; more than 5,000 substations drawn as aggregated points; the coast layer drawn with over 200 points; a tap on a node resolves a navigate promise.

### WP20: Arrival countdown under addendum 4: ring at the crosshair, LiDAR only after arrival; owner of pilot-arrival.js and pilot-lidar.js
- Lane: ARRIVALS (lane id ARR-3). Wave: 2.
- Files owned: `tools/explore/theme/pilot-arrival.js (from tag base/2)`; `tools/explore/theme/pilot-arrival.css`; `tools/explore/theme/pilot-lidar.js`; `tools/explore/theme/test_pilot_arrival.py`
- Hunks: Applies hunks from WP13 (view block removal), WP26 (label strings) and WP37 (arrival event name).
- Dependencies: WP13, WP01 (tag base/2)
- Acceptance test: Extended `test_pilot_arrival.py` green on the integration theme: the 5 s count shows as a see-through ring with a skip X; any move, tap or new jump cancels it; zero LiDAR requests during flight or a jump, including with ?lidar=1 (which only skips the countdown on arrival); where there is no LiDAR there is no countdown and no pill, only one "LiDAR unknown here" line in the expanded HUD; a landmark claim vetoes the automatic countdown only; nothing sits in the central 60 percent except the ring.

### WP21: Jump UI repair: typeahead in GO, one previous and one next control, contract ids
- Lane: NAVIGATION (lane id NAV-2). Wave: 2.
- Files owned: `tools/explore/theme/pilot-jump.js`; `tools/explore/theme/pilot-jump.css`; `tools/explore/theme/test_pilot_jump.py`
- Hunks: pilot-sheet.js (GO subtitle, jump host, sheet:go hook) to WP09; pilot-subfind.js (P.subfind.all) and pilot-repd.js (repd:find) to WP09 as late hunks on WP03's files; tag order to WP01.
- Dependencies: WP11, WP12, WP13
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_jump.py` 18 or more passed, 0 failed, at 390x844 and 1366x768 on the integration tree with the real graph and hyperjump modules; `git apply --check` of the rebuilt diff passes; exactly one previous and one next control in the DOM; choosing a 33 kV-class substation by name gives here().id starting `sub:`; a Highway mode change from WP13 is heard.

### WP22: Hand-off to GridAtlas (2D), provenance on cards, idle pacing, agent API files
- Lane: POLISH (lane id POLISH-3). Wave: 2.
- Files owned: `tools/explore/theme/pilot-fuse.js`; `tools/explore/theme/test_pilot_fuse.py`; `tools/explore/theme/pilot-provenance.js`; `tools/explore/theme/pilot-provenance.css`; `tools/explore/theme/pilot-pace.js`; `tools/explore/theme/pilot_api.py`; `tools/explore/theme/test_pilot_explore.py`
- Hunks: pilot.js (setPace, flying), pilot.html, inject.py, test_ide.py and test_pilot_static.py to WP01; pilot-sheet.js to WP09; card hunks for pilot-grid.js to WP15, pilot-ukpn.js to WP23, pilot-repd.js and pilot-subfind.js to WP09, pilot-nav.js to WP37.
- Dependencies: WP01 (tag base/2)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_fuse.py tools/explore/theme/test_pilot_explore.py` green; the control reads "Open in GridAtlas (2D)" and its URL carries latitude, longitude and zoom only; gridatlas.handoff() delegates to PILOT.fuse.gridatlasURL(); the rest-state button count is unchanged under WP17's guard; screenshots in /tmp/vk/build/WP22/shots/.

### WP23: Regional UKPN secondaries cloud and the one-schema DNO source registry
- Lane: DATA (lane id DATA-3). Wave: 2.
- Files owned: `tools/explore/theme/pilot-cloud.js (new)`; `tools/explore/theme/pilot-dno.js (new)`; `tools/explore/theme/dno-sources.json (new)`; `tools/explore/theme/pilot-ukpn.js`; `tools/explore/theme/test_pilot_cloud.py (new)`
- Hunks: PILOT_FILES and order lines to WP01.
- Dependencies: WP14
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_cloud.py` green: at regional height over London, Essex and Kent a dense cloud of 1 to 2 px points draws within the cap from WP14; at national height it becomes a density glow; below 300 m secondaries are 2 px dots, never squares; a count outside every registered DNO area reads "unknown", never 0; a second fixture DNO registers through the same schema; test_pilot_hwy_perf.py still passes; one 390x844 screenshot at regional height.

### WP24: Parquet query plane through DuckDB-WASM, measured first, off by default
- Lane: DATA (lane id DATA-2). Wave: 2.
- Files owned: `tools/explore/theme/gridatlas-duckdb.js`; `tools/explore/theme/build_gridatlas_duckdb.py`; `tools/explore/theme/pilot-parquet.js`; `tools/explore/theme/test_pilot_parquet.py (new)`; `tools/explore/theme/PARQUET-MEASURE.md (new)`
- Hunks: PILOT_FILES, module order, LICENSE-MANIFEST rows and any allowed-host line to WP01.
- Dependencies: WP03
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_parquet.py` green with jsDelivr and parquet URLs routed to local fixtures: no engine request before ready plus first frame or during a jump; national counts equal the fixture row counts (read at test time); `near` rows carry names; with the CDN blocked the backend is `fallback`; with both paths failing parts are null and listed as unknown; broker slices byte-identical after rebuilding; with the flag off a page load makes zero jsDelivr and zero .parquet requests; PARQUET-MEASURE.md holds real numbers.

### WP25: HUD minimum and the star acceptance test
- Lane: STARVIEW (lane id SV-4). Wave: 2.
- Files owned: `tools/explore/theme/pilot.css`; `tools/explore/theme/test_pilot_star.py (new)`
- Hunks: pilot.html HUD and card hunks to WP01; pill-position hunks to WP20 (arrival) and WP21 (jump).
- Dependencies: WP13
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_star.py` green at 390x844 and 1366x768: no visible interactive element intersects the central 60 percent of the viewport; the collapsed HUD is at most 56 px with one line (HDG, HEIGHT, SPD) plus the compass tape; the expanded HUD holds position, OS grid ref, nearest node, legend and the honesty line; any open card or sheet is at most 35 percent of the height and clear of the crosshair; unknown ground height reads "unknown".

### WP26: Plain words: heights, one name "Grid Highway", small state and card fixes
- Lane: POLISH (lane id POLISH-2). Wave: 2.
- Files owned: `tools/explore/theme/pilot-goto.js`; `tools/explore/theme/pilot-dark.js`; `tools/explore/theme/pilot-darkfx.js`; `tools/explore/theme/test_pilot_hud.py`; `tools/explore/theme/test_pilot_fullscreen.py`; `tools/explore/theme/test_pilot_dark.py`; `tools/explore/theme/test_pilot_declutter.py`
- Hunks: pilot.js (HUD text lines 398-401, tour.card) to WP01; pilot-sheet.js wording to WP09; pilot-lightning.js wording to WP09 (late hunk on WP03's file); pilot-arrival.js label strings to WP20; string list to WP13 for pilot-highway.js.
- Dependencies: WP01 (tag base/2)
- Acceptance test: test_pilot_hud.py, test_pilot_fullscreen.py, test_pilot_dark.py and test_pilot_declutter.py pass; `grep -n "AMSL\|AGL\|DARK GRID\|Dark Pilot" pilot*.js` shows hits only in comments, constants or ids; tapping FX flips aria-pressed in the same tick; pressing H after a GO TO card shows the place card.

### WP27: Compass and GPS, honest on every phone
- Lane: FLIGHT (lane id FLIGHT-1). Wave: 2.
- Files owned: `tools/explore/theme/compass-glue.js`; `tools/explore/theme/pilot-compass.css`; `tools/explore/theme/pilot_compass.py`; `tools/explore/theme/pilot-compass.js (generated)`; `tools/explore/theme/test_pilot_compass.py`
- Hunks: The 12 compass rows of LICENSE-MANIFEST.md to WP01.
- Dependencies: WP01 (tag base/2)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_compass.py` green: `pilot_compass.py --check` confirms the vendored blobs equal gridatlas@c7c463a2; no location or motion prompt before a user tap; denied or unavailable reads "Location unknown"; where the device gives no compass heading the status line says so plainly; "You are here", fly to my location and follow mode work with a stubbed geolocation.

### WP28: Stick feel and the Fly here finish
- Lane: FLIGHT (lane id FLIGHT-2). Wave: 2.
- Files owned: `tools/explore/theme/pilot-stick.js`; `tools/explore/theme/pilot-stick.css`; `tools/explore/theme/test_pilot_stick.py (new)`; `tools/explore/theme/test_pilot_flyhere.py`
- Hunks: pilot.js core.diff (climb line near :895, tap chip near :455-462) to WP01; pilot-goto.js goto.diff to WP26.
- Dependencies: WP01 (tag base/2)
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_stick.py tools/explore/theme/test_pilot_flyhere.py` green: first touch does not jump the camera (floating origin); climb rate does not grow without bound with height; the stick and its buttons stay see-through and outside the central 60 percent; Fly here arrives at the tapped point within tolerance.

### WP29: GridAtlas: make draft PRs #169 and #168 ready for the owner, in order
- Lane: GRIDATLAS (lane id GA-3). Wave: 2.
- Files owned: `gridatlas: branch preview/gridnav-navigate-gatlas (the 8 files of #169)`; `gridatlas: branch engineering/pilotnav-v9224 (the #168 delta: atlas/v/202612060150/**, its modules, manifest, tests)`; `gridatlas: new publish branch preview/v9224-<generation>`
- Hunks: None.
- Dependencies: WP04
- Acceptance test: #169 is green and loads Lightning and Offtakers at both bases in its browser test, carrying the base-path cartridge from WP04 with matching hash; #168's WebKit job is green or the defect is stated in the PR; the publish PR passes cartridge-gate, size-guard and twin; no PR changes atlas/current.json; each PR body lists files changed and says nothing was merged.

### WP30: Go or no-go checklist and the real-device matrix
- Lane: QA (lane id QA-4). Wave: 2.
- Files owned: `docs/testers/GO-NO-GO.md (new)`; `docs/testers/DEVICE-MATRIX.md (new)`; `docs/testers/device-results.csv (new)`
- Hunks: None.
- Dependencies: WP06, WP07, WP02
- Acceptance test: Each document fits one printed page; every checklist line names who checks, an evidence source that exists (a live smoke run URL, a LIVE-LOG line, or the owner's phone check with the time) and a pass rule; lines not yet proven read "unknown" or "owner to confirm"; device-results.csv has a header and one filled example, and an empty cell means not tested.

### WP31: One-page tester guide and feedback form wording
- Lane: QA (lane id QA-5). Wave: 2.
- Files owned: `docs/testers/TESTER-GUIDE.md (new)`; `docs/testers/FEEDBACK-FORM.md (new)`; `.github/ISSUE_TEMPLATE/tester-feedback.yml (new)`
- Hunks: None.
- Dependencies: WP26, WP30
- Acceptance test: The guide is one page at normal print size in plain words; it never says or implies live data, and states "illustrative network model from public data; not live; not a connection study"; every control it names exists under that exact name in the build (checked by a grep script against the theme after WP26 lands); the issue form parses as valid YAML with the label tester-feedback; the wording scan from WP10 passes on all three files.

### WP32: Landmark arrival: satellite framing, card with REPD fields, manual LiDAR relief button
- Lane: ARRIVALS (lane id ARR-2). Wave: 3.
- Files owned: `tools/explore/theme/pilot-landmarkview.js (new)`; `tools/explore/theme/pilot-landmarkview.css (new)`; `tools/explore/theme/test_pilot_landmarkview.py (new)`
- Hunks: Tag order to WP01.
- Dependencies: WP16, WP20, WP13, WP22
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_landmarkview.py` green: arriving at a landmark sets satellite through PILOT.view.set("sat",{persist:false}) with localStorage pilot.view unchanged; no automatic countdown starts; camera distance matches the footprint formula within 5 percent for a 373 MW solar and a 150 MW battery fixture; departing restores the earlier view; a user view change at the landmark is kept; an ordinary arrival does not switch view and does start the countdown; the card says "as published" and "estimate" and offers "Load LiDAR relief" only where LiDAR covers the site.

### WP33: LiDAR relief for civil planning: hillshade, contours, possible-water tint, slopes
- Lane: ARRIVALS (lane id ARR-4). Wave: 3.
- Files owned: `tools/explore/theme/pilot-relief.js (new)`; `tools/explore/theme/pilot-relief.css (new)`; `tools/explore/theme/test_pilot_relief.py (new)`; `tools/lidar/README.md`
- Hunks: explore-code.yml step that unpacks the lidar-tr06 release to WP01 (needs the owner's approval).
- Dependencies: WP20
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_relief.py` green on a synthetic fixture marked FIXTURE: a tilted plane gives uniform shade and evenly spaced contours; a 1 ha level pond in sloping ground is tinted and a 0.2 ha patch is not; a no-data hole is neither tinted nor shaded; a 15 percent ramp falls in the middle slope band only when Slopes is on; zero relief pixels before relief:gain and after relief:off; no request leaves the module. After real tiles exist: screenshots of Cleve Hill, Faversham Creek and Oare Marshes with a note of where the tint is right and wrong.

### WP34: Strict cross-app parity run: Drone View (3D) against the GridAtlas preview (2D)
- Lane: NAVIGATION (lane id NAV-4). Wave: 3.
- Files owned: `tools/explore/theme/test_gridnav_parity.py`; `tools/explore/theme/gridnav-harness.js`; `/tmp/vk/hwy/CROSSTEST/STRICT-RUN.md`
- Hunks: Failures go to the owning package as a written list.
- Dependencies: WP11, WP12, WP22, WP29
- Acceptance test: `HWY_STRICT=1 HWY_GA_ROOT=/tmp/vk/hwy/GATLAS/wt HWY_GA_PATH=atlas/v/202612061500/ python3 -m pytest -q tools/explore/theme/test_gridnav_parity.py -rs` exits 0 with 0 skipped using the real GridAtlas preview page, not the harness; or STRICT-RUN.md lists each remaining failure with its owner. A skip counts as a failure.

### WP35: Events contract text and the end-to-end navigation test across all substations
- Lane: NAVIGATION (lane id NAV-5). Wave: 3.
- Files owned: `tools/explore/theme/test_pilot_nav_e2e.py (new)`
- Hunks: Events text for NAVIGATE-CONTRACT.md section 5 and docs/GRID-HIGHWAY-NAVIGATE-API.md to WP01.
- Dependencies: WP11, WP12, WP21, WP13
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_nav_e2e.py` green at 390x844 and prints "resolved N of 5800" with N stated; one typed jump, one step along the network, one landmark id and one coordinate each arrive with the Highway readout showing the same node; the docs hunk lists navigate:start, navigate:hop, navigate:arrive, navigate:abort, highway:focus, highway:state and gridatlas:ready.

### WP36: Offline pack: host list, parquet, registry and agent API files; pause during a jump
- Lane: DATA (lane id DATA-4). Wave: 3.
- Files owned: `tools/explore/theme/sw.js`; `tools/explore/theme/pilot-offline.js`; `tools/explore/theme/pilot-offline.css`; `tools/explore/theme/test_pilot_offline.py`
- Hunks: None.
- Dependencies: WP03, WP23, WP22, WP14
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_offline.py` green (the original 6 plus new cases): the pack downloads through the same host order as PILOT.data; .parquet, the DNO registry and pilot/api files are packed when present and marked skipped, not failed, when absent; prefetch pauses while PILOT.budget.jumping(); with the network off after a download, gridatlas.navigate between two cached points arrives; uncached groups read "unknown (not downloaded)"; the worker registers only after the user asks.

### WP37: SatNav route inside Drone View with one camera owner
- Lane: FLIGHT (lane id FLIGHT-3). Wave: 3.
- Files owned: `tools/explore/theme/pilot-nav.js`; `tools/explore/theme/pilot-nav.css`; `tools/explore/theme/test_pilot_nav.py (new)`
- Hunks: pilot.js core.diff (PILOT.steer hand-over with steer:cancel) to WP01; one-line arrival.diff to WP20.
- Dependencies: WP12, WP20, WP27
- Acceptance test: `python3 -m pytest -q tools/explore/theme/test_pilot_nav.py` green: starting a route while a jump is steering emits steer:cancel {reason:"replaced"} and exactly one steer function is live; route arrival fires the same arrival event as a jump, so the countdown starts once; the route row says straight-line air route, not by road; zero LiDAR requests while the route flies.

### WP38: Layout, SUBS chips and first-load fixes, with a visual check
- Lane: POLISH (lane id POLISH-1). Wave: 3.
- Files owned: `tools/explore/theme/pilot-sheet.css`; `tools/explore/theme/pilot-ticker.js`
- Hunks: pilot-sheet.js (chips row, POLISH-2 wording) to WP09; pilot-stick.css to WP28 or WP09; pilot.html preload line to WP01.
- Dependencies: WP21, WP22, WP25, WP26
- Acceptance test: test_pilot_sheet.py, test_pilot_declutter.py and WP17's guard pass at 390x844 and 1366x768; on desktop an open sheet no longer pushes the right cluster about 410 px into the view; the kV and radius chips are reachable in the SUBS sheet without an extra tap; places.json is fetched once (network log); before and after screenshots for the desktop sheet and the SUBS chips are in /tmp/vk/build/WP38/shots/ for the owner to approve.

### WP39: GridAtlas: export line and cable placement tags in a new dated data release
- Lane: GRIDATLAS (lane id GA-4). Wave: 3.
- Files owned: `gridatlas: tools/release-data/line-tags/** (new)`; `gridatlas: a new dated data directory for tagged line files (never under atlas/releases/202608300453-atlas-v9/)`; `gridatlas: one new manifest`
- Hunks: None.
- Dependencies: WP04
- Acceptance test: Cable counts equal 414, 1,445, 365 and 415 for the four voltage files; the 16 and 63 edge cases follow the `power` tag; every feature carries a `placement` value (overhead, cable or unknown, never guessed); test and proof pass; the size budget is stated; atlas/current.json is unchanged; draft PR open.

### WP40: Monitoring after launch: scheduled live watch, one-line reports, triage rules
- Lane: QA (lane id QA-6). Wave: 3.
- Files owned: `tools/explore/live/watch_report.py (new)`; `.github/workflows/pilot-live-watch.yml (new)`; `docs/testers/TRIAGE.md (new)`
- Hunks: Workflow push through WP01 or the owner.
- Dependencies: WP06, WP07
- Acceptance test: `actionlint` clean; watch_report.py turns a saved failing and a saved passing live_smoke.json into one line each (time, commit marker, which host served each layer, pass or fail) and exits non-zero on the failing one; the schedule is every 30 minutes for the first 7 days with the line to change afterwards noted; TRIAGE.md fits one page and gives the rule for each signal, with blockers (grid does not load, blank screen) leading to WP01 or WP02's rollback.

## 4. Integrator structure

Adopted from INTEGRATION.md with one change (stage 2 may not ship with satellite off).

| Role | Package | Does |
|---|---|---|
| Push holder | WP01 | The only `git push` to cosmic, by anyone, the coordinator included. Owns `/tmp/vk/hwy/wt` and the hot files. |
| Fold integrator | WP09 | Builds each train in `/tmp/vk/build/train`; single editor of `pilot-sheet.js`; backup push holder. |
| Gate keeper | WP08 | Browser lock, gate script, worktrees, local pre-push guard. |
| Live sentinel | WP02 | Reads back every deploy, keeps `LIVE-LOG.md`, owns the rollback drill. |

- **One push token.** `/tmp/vk/build/PUSH.lock` names the holder. Every push is logged in `/tmp/vk/build/PUSH-LOG.md`. No force-push.
- **Base.** `dd15421`. Tags: `base/1` = the rebased stage 2 commit (local), `base/2` = after push 2, then one per train. Builders rebase onto the newest tag before READY.
- **Worktrees.** One per package: `/tmp/vk/build/wt/WPnn`, branch `pkg/WPnn`. Builders commit locally and never push.
- **Hot files, single owner WP01:** `pilot.js`, `pilot.html`, `inject.py`, `test_pilot_static.py`, `test_ide.py`, `LICENSE-MANIFEST.md`, `NAVIGATE-CONTRACT.md`, `docs/GRID-HIGHWAY-NAVIGATE-API.md`, `.github/workflows/explore-code.yml`. Frozen, nobody edits: `gridnav-core.js` (sha256 7d9e1862...), the verbatim vendored blocks at `pilot-lightning.js:59` and `pilot-estate.js:793`, and `pilot-graph.json` unless the owner agrees.
- **Merge queue.** READY file, one line appended to `/tmp/vk/build/QUEUE.tsv`, WP09 squashes to one commit per package on `train/<n>`, runs the gate, WP01 fast-forwards and pushes. A failing package is dropped from the train; the train does not wait.
- **Gate.** The machine has 2 cores: one browser suite at a time through `brun.sh`. Tier A per package (syntax checks, static test, own test). Tier B per train (sheet, declutter, v2 guard from WP17, owner rules from WP10, each touched module's test). Tier C for pushes 2 and 3 and any train touching the hot files (the whole Highway set plus parity).
- **Spacing.** At least 20 minutes between pushes and the previous deploy read back; deploys take 12 to 31 minutes, so about two pushes an hour.
- **Rollback.** `git revert` plus a normal push; one deploy to take effect. `sw.js` is never deleted once live.
- **Push order.** Push 2 = stage 2 on `dd15421` with the satellite-near default. Push 3 = train 3 (WP13, WP15, WP22 and the stage 2 follow-ups) after strict parity. Then trains in queue order.
- **GridAtlas** sits outside this: WP04, WP05, WP29, WP39 work on branches with draft PRs under `AGENTS.md`; `atlas/current.json` and `STATE.md` have one owner, WP04, and change only in its promotion PR.

## 5. Priority order

1. **Grid loads, proven.** WP02 (read back `dd15421`), WP03 (host test, link targets, failure message with Retry), WP04 (GridAtlas base-path fix), WP05 (live address probe), WP06 and WP07 (live smoke in Actions).
2. **Nothing regresses on the way out.** WP01 (rebase, stage 2 with satellite near), WP08 (gate), WP09 (stage 2 hunk, trains), WP10 (owner rules), WP17 (v2 guard and site links).
3. **Tester readiness.** WP30 (go or no-go, device matrix), WP31 (tester guide, feedback form), WP29 (GridAtlas PRs ready to merge).
4. **The Highway the owner described.** Navigation between all substations: WP11, WP12, WP21. Default look: WP13, WP18, WP25. Whole network at every height: WP14, WP19, WP23, WP15. Arrivals and landmarks: WP16, WP20, WP32. Hand-off: WP22.
5. **Depth.** WP24 (Parquet, off by default), WP27, WP28, WP37 (compass, stick, route), WP26, WP38 (words, layout), WP33 (relief), WP36 (offline), WP34, WP35 (parity, end to end).
6. **After launch.** WP40 (monitoring), WP39 (line tags).

## 6. The owner's own actions, in order

1. **GridAtlas Pages settings.** Repository gridatlas, Settings, Pages: confirm the custom domain check has passed and tick "Enforce HTTPS". If the box is greyed out, wait for the certificate. Nobody else can see or do this, and a missing certificate is a possible second cause of "could not load".
2. **Phone check of Drone View.** Open `https://code.globalgrid2050.com/explore-code/pilot/` on mobile data and say whether the 400, 275, 132 and 66 kV lines and the substations appear. Until the live smoke runs, this is the only real-browser evidence.
3. **Commit or approve the workflow files** if the agents' push is refused: `pilot-live-smoke.yml` and the one-step change to `explore-code.yml` (WP07). Then run "pilot-live-smoke" once by hand and read the table.
4. **Merge the live probe PR** in gridatlas (WP05) and run "custom-domain-live-probe".
5. **Merge GridAtlas PR A** (base-path preview, WP04). Open `https://gridatlas.globalgrid2050.com/atlas/v/202612060240/` on the phone: switch on Lightning, tap a REPD row, switch on Offtakers. Both should load.
6. **Merge GridAtlas PR B** (promotion) if step 5 is good; repeat the two checks on the live page.
7. **Read `docs/testers/GO-NO-GO.md`** (WP30) and do its phone line himself. **Then share the links.**
8. **Merge #169**, then the V9.224 publish PR, when WP29 marks each ready. Until then the Drone View button says "Open in GridAtlas (2D)" and passes place and zoom only. The compass is pinned to #168's head; changing #168 means a re-vendor.
9. **Run the LiDAR job** (cosmic, Actions, "lidar-tr06", defaults, up to 90 minutes; never run before), check the summary (under 300 MB, z16 median under 150 KB, "OSTN15 in use"), and approve the deploy step that unpacks it. Until then Drone View says "LiDAR unknown here" everywhere.
10. **Taste and feel checks on a real phone:** the dimming level of the satellite ground, the stick, compass and "You are here" on an iPhone, the desktop sheet and SUBS chips screenshots (WP38), the relief and "possible water" tint at Cleve Hill.
11. **Decisions that have defaults** (speak only to change them): the name "Grid Highway"; "HEIGHT / above sea level"; Next at an unconnected substation says "unknown"; core field of view kept; Natural Earth for the coastline; DuckDB engine opt-in until he has seen WP24's numbers; `pilot-graph.json` not rebuilt.
12. **Owner to confirm:** whether the homepage already shows the Drone View section. GRIDATLAS.md says it is not live; this morning's live read-back says it is. Choose the feedback tool for testers and the notification settings for the live watch.

## 7. Conflicts between lanes and how they were settled

| Conflict | Ruling |
|---|---|
| Stage 2 ships with satellite off, corrected in stage 3 (INTEGRATION) against addendum 4 | Addendum 4 wins. The default changes before stage 2 ships (WP09 hunk, WP01 push). |
| DATA-1 builds a three-step fallback | Already in `dd15421`. WP03 shrinks to: verify, link targets, failure message with Retry, `test_pilot_datahost.py`. |
| PERF budget hides 132/66 kV and most substations at height | Addenda 2 and 3 win: aggregated, never hidden (WP14, WP19). |
| STAR: UKPN secondaries only below 300 m | Addendum 3 wins: a regional cloud of faint points as well (WP23); the 300 m rule applies to individual dots. |
| STAR: 60 degree field of view and horizon at 22 percent | Cannot both hold. Core field of view kept. |
| Landmark hook skips LiDAR at Cleve Hill, the only LiDAR square | The claim vetoes only the automatic countdown; the card offers "Load LiDAR relief" (WP20, WP32). |
| Water tint from flatness | Worded "possible water (flat in the height model)"; accepted only after a check against known water and dry land (WP33). |
| `?lidar=1` | Means "skip the countdown on arrival", never LiDAR in flight (WP20). |
| Contours | 2 m, plus 0.5 m for low-relief views (WP33). |
| No LiDAR at the arrival point | No countdown, no pill; one "LiDAR unknown here" line (WP20). |
| Who folds DARKSCADA, PILOTFUSE, LINES3D v2 (INT-2 or the lane packages) | The lane packages build them (WP13, WP22, WP15); WP09 puts them on the train. |
| `pilot-sheet.js` claimed by four lanes | WP09 is the single editor. `pilot-sheet.css` and `pilot-ticker.js`: WP38. |
| `pilot-grid.js` claimed by DATA-1, DATA-5, SV-3 | WP15 owns it; the others send hunks. |
| `pilot-arrival.js` claimed by ARR-3, SV-1, POLISH-2, FLIGHT-3 | WP20 owns it from `base/2`; one hunk by WP09 before that. `pilot-lidar.js`: WP20. |
| `pilot-stick.css` (FLIGHT-2, POLISH-1); `pilot-goto.js` (POLISH-2, DATA-1, FLIGHT-2); `pilot-lightning.js` (DATA-1, POLISH-2) | WP28; WP26; WP03. |
| `pilot-lines3d.js`, `pilot-offline.js` performance fixes | Written by WP14 as hunks; applied by WP15 and WP36. |
| Build folder named three ways | `/tmp/vk/build/` everywhere. |
| Two test files for the clean UI and the owner rules | Both kept: `test_pilot_v2_guard.py` (WP17, layout rules), `test_highway_rules.py` (WP10, addenda). |
| Homepage section "not live" (GRIDATLAS) | Contradicted by the morning read-back: listed as owner to confirm, not as fact. |

## 8. Open risks

1. **The grid may still not load live.** The cause was assumed to be a cross-origin redirect; a missing HTTPS certificate on the new domain is not ruled out. The raw.githubusercontent fallback covers Drone View either way, but it is rate-limited per address and is a fallback, not a host for 220 testers.
2. **No live check from this machine.** The proxy blocks the live hosts. "Verified live" means an Actions smoke run, the owner's phone, or a narrow file read-back; local runs never count for the hosts.
3. **One browser slot for 36 builders.** At 1 to 3 minutes a run, the gate is the bottleneck: expect hours, not minutes, per wave. Builders lean on static and node-level tests.
4. **Workflow permission.** Pushes that add or change workflow files may be refused; then steps 3 and 9 of the owner list wait on him.
5. **Deploys take 12 to 31 minutes and there is no kill switch.** A bad push stays live for one deploy after the revert.
6. **Service worker.** Once offline ships, a deleted `sw.js` strands installed copies. Registration only after a user tap is assumed, not traced.
7. **Stage 2 was never fully re-tested.** Eight suites were not re-run after the last fold, and the base has moved twice since.
8. **Parity never run strict.** Node id rules in GridAtlas and Drone View are believed equal, not proven (WP34). `build_graph.py` may store unknown voltage as 33 kV; fixing it re-opens the hash pinned by #169.
9. **4,303 of 5,800 substations have no inferred connection.** "Next" is unknown there. The graph is illustrative, from public data, and 66 kV edges are almost absent.
10. **Performance numbers are noise so far.** Cruise p95 was 58 ms against a 50 ms target on a loaded host; whole-network and street scenarios have never run; the phone reference is an assumption.
11. **Parquet through DuckDB is unproven in a browser** and depends on a CDN the sandbox cannot reach; the engine is 35 MB. It stays opt-in.
12. **LiDAR tiles do not exist yet.** The job has never run; relief can only be tested on a fixture until the owner runs it.
13. **Landmark framing is an estimate** from capacity; GridAtlas has no site polygons. Cards say so.
14. **Real devices.** Playwright WebKit is not an iPhone. Compass, GPS and frame rate on a phone remain the owner's check.
15. **Default now downloads satellite tiles on load** (mobile data), which addendum 4 implies; "Dark ground" downloads none.
16. **Hunk traffic.** `pilot.js` and `pilot-sheet.js` receive hunks from more than ten packages each; WP01 and WP09 are single points of failure. WP09 is the named backup for WP01.
17. **No honesty and licence audit package.** The QA lane's six packages do not include one; WP10's wording scan and each package's manifest row cover part. A full audit before launch is unassigned.
