# Scope: NAVIGATION lane (5 packages, NAV-1 to NAV-5)

Written 2026-12-06 by the NAVIGATION scope writer. Read-only pass: nothing was built, edited or committed.
Base for all packages: the integration tree `/tmp/vk/hwy/wt` (branch `hwy-integration`, HEAD 31af584 plus unpushed folds),
theme directory `/tmp/vk/hwy/wt/tools/explore/theme/` (called `THEME/` below). Cosmic pushes go through integrators only.

## 1. Goal

Finish the navigate system in Drone View so that a tester can jump at high speed to any of the 5,800 substations
(and to postcodes, coordinates, OS grid references and REPD sites), step next/previous along the network with ONE set of
controls, see a readout that follows the focused node, and get the same node in GridAtlas (2D) and Drone View (3D) for the
same input. Proven by the CROSSTEST parity run with `HWY_STRICT=1`. All of it stays worded as an illustrative network
model from public data: not live, and unknown is never shown as zero.

## 2. Current state

### Verified in this pass (by reading files or running a read-only check)

| # | Fact | Where |
|---|---|---|
| V1 | `pilot-hyperjump.js` (332 lines) is in the integration tree, untracked, unpushed. It defines `window.gridatlas` (contract v1) with navigate/here/step/abort/handoff/on/off. | `THEME/pilot-hyperjump.js` |
| V2 | HYPERJUMP emits `navigate:start`, `navigate:hop`, `navigate:arrive`, `navigate:abort`. It does NOT emit `highway:focus` and has no `gridatlas:ready` event (grep count 0). LEAD-DECISIONS item 8 says `gridatlas:ready` is required. | same file; `/tmp/vk/hwy/LEAD-DECISIONS.md` |
| V3 | Nobody emits `highway:focus`. The only listener is DARKSCADA's `pilot-highway.js` line 117 (`P.on('highway:focus', ...)`), and DARKSCADA is not folded. | `/tmp/vk/hwy/DARKSCADA/pilot-highway.js` |
| V4 | HYPERJUMP still carries its own step pill `#p-hj` (16 references). JUMPUI hides it with CSS and adds `#p-jump-next` / `#p-jump-prev`. So two sets of step controls exist in code today. | `THEME/pilot-hyperjump.js`, `/tmp/vk/hwy/JUMPUI/jumpui.diff` |
| V5 | `jumpui.diff` does NOT apply to the integration tree any more: `git apply --check` fails on `inject.py` (line 39) and `pilot.html` (line 2). JUMPUI/STATUS.md says it applied at 15:15; the lead's later folds broke those two hunks. The other hunks were not reported as failing. | run in `/tmp/vk/hwy/wt` |
| V6 | JUMPUI has no READY file. 15 passed, 3 failed on 31af584: `test_typeahead_substation_hyper_jump_and_recent` (both viewports) and `test_substation_id_and_unnamed_rules`. | `/tmp/vk/hwy/JUMPUI/FAILS.txt` |
| V7 | Highway-mode signal mismatch. JUMPUI reads body classes `p-highway` / `p-hwy` / `p-mode-highway`, `PILOT.highway.on`, and events `highway` / `highway:mode` / `mode`. DARKSCADA sets class `p-highway-on` on the `<html>` element, exposes `P.highway.on()` (a function, which JUMPUI accepts) and emits `highway:state {on, focus}`. So JUMPUI can poll the state but never hears a change. | `JUMPUI/work/.../pilot-jump.js` lines 44-47, 402; `DARKSCADA/pilot-highway.js` lines 348, 355, 367 |
| V8 | JUMPUI sends substations that are not graph matches as `{lat, lon, name, ref}` with `ref = 'osm-sub:<lat>,<lon>'` (pilot-subfind.js line 92). That is not a contract id, so arrival resolves to a `pt:` record, not a `sub:` record, and hand-off / parity by node id cannot work for those sites. | `pilot-jump.js` line 106 |
| V9 | Graph file: 2,106 nodes (1,497 connected substations + 609 inferred junctions), 2,540 edges, 28 components, 95 id clashes. 5,800 substations in the source; 4,303 have no inferred link. Edges are built from 400/275/132 kV ways only: no 66 kV line file is used (66 kV class: 10 of 290 connected; 33 kV class: 76 of 3,834). | `THEME/pilot-graph.json` stats |
| V10 | `PILOT.graph.load()` joins the other 4,303 substations from the GridAtlas atlas-v9 `grid_substations.geojson` as `conn:'unknown'`, so `byId` / `byName` can cover all 5,800 after the join. If that fetch fails or `?offline=1` is set, the graph stays at 2,106 nodes and `status.all` is `failed: ...`. HYPERJUMP's resolver hooks call `load()` (full join). | `THEME/pilot-graph.js` lines 120-142, 242; `pilot-hyperjump.js` lines 59-79 |
| V11 | `build_graph.py` `cls_of()` ends with `else 33`. Whether a substation with NO mapped voltage gets class 33 or null was not traced. LEAD-DECISIONS item 7 forbids unknown voltage being shown as the 33 kV class. | `THEME/build_graph.py` line 84 |
| V12 | GridAtlas preview worktree has a navigate module: commit 2544b594, `atlas/modules/202612061500-gridnav-navigate.js`, vendored `atlas/modules/gridnav-core.js`, and `atlas/v/202612061500` exists. | `/tmp/vk/hwy/GATLAS/wt` |
| V13 | Contract section 5 lists only the three `navigate:*` events. `navigate:hop`, `highway:focus` and `highway:state` are not documented in `THEME/NAVIGATE-CONTRACT.md`. | grep |
| V14 | Contract id rule 3.3 is ambiguous ("-kv when the same site has several voltage levels"); LEAD-DECISIONS item 2 fixes it as `sub:<slug(name)>-<kv>`, `~N` for clashes, `sub:ga-N` unnamed, `pt:lat,lon`. | `/tmp/vk/hwy/CONTRACT/CONTRACT.md`, LEAD-DECISIONS |

### Reported by other lanes, not re-checked here (treat as assumed)

- HYPERJUMP: 8 tests passed in its own lane; lead reports static + hyperjump + zoomout = 102 passed on the integration tree.
- Hyper London to Glasgow takes 2.85 s (contract number).
- GRAPH: 8 tests passed; `pilot-graph.json` sha c87b8b41 is "locked by gridatlas#169".
- CROSSTEST: 1 passed / 22 skipped at hand-over; 23/23 with the harness on both sides. It has never been run strict against the real pair.
- JUMPUI's guess at the cause of its 3 failures (the real graph module takes the substation slots and dedupes the stubbed sites).
- The GridAtlas preview module follows the same id rule as GRAPH. Not verified; this is the most likely source of real parity failures.
- The live page was never read back after the 31af584 deploy.

### Unknown

- Whether `step()` does anything useful at one of the 4,303 unconnected substations (neighbours are `null`, so probably nothing).
- Whether hyperjump and network travel work offline between cached points (OFFLINE lane folded, never tested together with HYPERJUMP).
- Whether `ukpn:` and `repd:` ids resolve through `navigate()` (HYPERJUMP hooks show only the graph's byId/byName).

## 3. Work packages

File ownership rule for this lane: each file below has exactly one owner. `THEME/pilot.html` and `THEME/inject.py` are
owned by the cosmic integrator; NAV packages hand the integrator a named one-line change instead of editing them.
`THEME/gridnav-core.js` is frozen (sha256 7d9e1862...) and nobody in this lane edits it.
`THEME/pilot-graph.json` is frozen unless NAV-3 proves a rebuild is needed and the owner agrees (it is tied to gridatlas#169).

### NAV-1: HYPERJUMP finish (navigate core in Drone View)

- Owns: `THEME/pilot-hyperjump.js`, `THEME/test_pilot_hyperjump.py`.
- Inputs: `/tmp/vk/hwy/HYPERJUMP/READY`, `/tmp/vk/hwy/CONTRACT/CONTRACT.md`, `/tmp/vk/hwy/LEAD-DECISIONS.md`, `/tmp/vk/hwy/HONESTY/` (hyperjump hunk was skipped by the lead; re-check wording), NAV-3's graph API notes.
- Steps:
  1. Emit `highway:focus` on the `PILOT` bus with the graph/contract node record on `navigate:arrive` and on each `navigate:hop`; emit `highway:focus` with `null` on `navigate:abort` and when the user flies away from the node. Payload = contract 3.2 record (kv `null` when unknown).
  2. Fire `gridatlas:ready` (window CustomEvent and `gridatlas.on('ready')`) once the API is installed (LEAD-DECISIONS 8).
  3. Remove the `#p-hj` pill DOM and its CSS from this module. Keep the keys `.` `>` `,` `<` and keep `P.hyperjump.controls` as a no-op shim that returns `null`, so JUMPUI is the only step UI.
  4. Step at an unconnected substation: when `neighbours` is `null`, `step()` rejects with the contract's unknown code and a message "next connected node unknown"; it never jumps to a nearest site and calls it connected. Add an explicit opt `step(dir, {by:'distance'})` that goes to the nearest substation and marks `arrival.note = 'nearest by distance, not a known connection'`.
  5. Add `P.gridatlas.resolver(prefix, fn)` so other lanes (REPD, UKPN secondaries, landmarks) can register `repd:` / `ukpn:` id lookups without editing this file. Unregistered prefix rejects `UNKNOWN_TARGET`.
  6. Offline: with `?offline=1` and the full substation list not cached, a name that is not in the 2,106-node graph rejects `UNAVAILABLE` worded "unknown", not `UNKNOWN_TARGET` (the site may exist; we cannot tell).
  7. Extend the test file for 1-6. Run only this file.
- Acceptance: `python3 -m pytest -q THEME/test_pilot_hyperjump.py` green on the integration tree with the real `pilot-graph.js`; new tests prove: one `highway:focus` per arrival with the same id as `here().id`; `document.querySelector('#p-hj') === null`; step at an unconnected 33 kV-class site rejects and the camera does not move; `gridatlas:ready` fires once.
- Dependencies: none to start. NAV-3 for the `nidFor` helper (step 6 can stub until then).
- Risk: medium. Removing `#p-hj` before NAV-2 lands leaves no visible step control for a short time; integrator should fold NAV-1 and NAV-2 together.

### NAV-2: JUMPUI repair and fold-ready drop-in

- Owns: `THEME/pilot-jump.js`, `THEME/pilot-jump.css`, `THEME/test_pilot_jump.py`, and the JUMPUI hunks in `THEME/pilot-sheet.js` (GO subtitle/placeholder, jump host, `sheet:go` hook), `THEME/pilot-subfind.js` (`P.subfind.all`), `THEME/pilot-repd.js` (`repd:find` event). If another lane's scope also claims `pilot-sheet.js`, `pilot-subfind.js` or `pilot-repd.js`, that lane is the single owner and NAV-2 hands it these three small hunks as a diff.
- Inputs: `/tmp/vk/hwy/JUMPUI/{STATUS.md,FAILS.txt,jumpui.diff,test_pilot_jump.py,work/}`, `/tmp/vk/hwy/lead/honesty-pilot-jump.js.diff` (HONESTY wording, apply on top).
- Steps:
  1. Re-cut the diff against the integration tree as it is now. Drop the `pilot.html` and `inject.py` hunks; write `INTEGRATOR.md` with the exact tag and order entry (`jump` after `stick`, before `opening`).
  2. Fix the 3 failing tests. First reproduce on the integration tree. If the cause is the test stubs (as JUMPUI guessed), stub `PILOT.graph = {ready:false}` in the SUBS helper unless a test installs a graph. If the cause is real (graph matches hide file substations, or "kV unknown" is lost), fix `pilot-jump.js`, not the test.
  3. Replace the `{lat, lon, name, ref:'osm-sub:...'}` target for non-graph substations with the contract id from NAV-3's `PILOT.graph.nidFor(lat, lon, name)`; fall back to the lat/lon object only when the full list is not loaded, and then show "node id unknown" in the row subtitle.
  4. Highway-mode signal: read ONE signal, `PILOT.highway.on()` plus the `highway:state` event (`{on}`), and drop the three body-class guesses and the `highway` / `highway:mode` / `mode` listeners. When `PILOT.highway` is absent (DARKSCADA not folded) treat Highway as on, because dark Highway is the default view (owner addendum 1).
  5. One set of step controls: delete the CSS that hides `#p-hj` (NAV-1 removes the pill). `#p-jump-prev` is `aria-disabled` while the trail is empty; when step rejects with "unknown", show that text in the control's status line, not a silent no-op.
  6. Run against the real `pilot-hyperjump.js` and `pilot-graph.js` (STATUS.md says stubs only so far). Add one test with no stubs.
  7. Write `/tmp/vk/hwy/JUMPUI/READY`.
- Acceptance: `python3 -m pytest -q THEME/test_pilot_jump.py` = 18+ passed, 0 failed at 390x844 and 1366x768 on the integration tree; `git apply --check` of the new diff passes; exactly one prev and one next control in the DOM; typing a 33 kV-class substation name and choosing it gives `here().id` starting `sub:`.
- Dependencies: NAV-3 (for `nidFor`), NAV-1 (pill removal). Can start on step 1-2 at once.
- Risk: medium. Shared files with the UI/sheet lanes; the hunk hand-off rule above must be settled by the coordinator before building.

### NAV-3: Graph, node ids and all 5,800 substations

- Owns: `THEME/pilot-graph.js`, `THEME/build_graph.py`, `THEME/test_pilot_graph.py`. `THEME/pilot-graph.json` stays byte-identical unless step 5 forces a rebuild.
- Inputs: `/tmp/vk/hwy/GRAPH/READY`, LEAD-DECISIONS items 2 and 7, CROSSTEST NOTES points 2 and 4, GridAtlas preview module `/tmp/vk/hwy/GATLAS/wt/atlas/modules/202612061500-gridnav-navigate.js` (read only, to compare the id rule).
- Steps:
  1. Add `PILOT.graph.nidFor(lat, lon, name)`: returns the contract id of the joined substation at that point (match within about 1 m, or by GridAtlas feature index), or `null` when the full list is not loaded. This is how SUBS / subfind rows (`osm-sub:` ids) map to contract ids.
  2. Make `nearest(lat, lon, {all:true})` and `find()` work across all 5,800 after the join; keep `{graph:true}` for connected-only.
  3. Expose honest coverage: `PILOT.graph.coverage()` returns `{substations: 5800 | null, connected: 1497, unconnected: 4303 | null, all: 'ready'|'loading'|'failed'}`; `null` when the join has not loaded. No count is ever shown as 0 when it is unknown.
  4. Compare the id rule with the GridAtlas preview module on the full atlas-v9 file: write a node script that builds ids both ways for all 5,800 features and lists every mismatch (expect 0; the 95 clashes and "Iver Substation" are the cases to watch). Report mismatches to the GridAtlas lane; do not edit GridAtlas.
  5. Trace `cls_of()` in `build_graph.py`: confirm a substation with no mapped voltage gets `kv: null`, not 33. If it gets 33, fix the builder and the loader's join, add a test, and flag that the json needs a rebuild (owner decision, because of gridatlas#169).
  6. Record in the caveat text that 66 kV links are not in the graph (no 66 kV line file was used): 66 kV connection is unknown, not absent.
- Acceptance: `GRAPH_DIR=THEME python3 -m pytest -q THEME/test_pilot_graph.py` green with new tests: every one of the 5,800 features has a unique id; `byId(id)` round-trips for all of them; `nidFor` returns `null` before the join; id-rule comparison script prints 0 mismatches or a written list; no record has `kv: 33` where the source voltage is empty.
- Dependencies: none. NAV-1 and NAV-2 depend on step 1.
- Risk: medium. If step 5 finds a real fault, the json changes and gridatlas#169's lock has to be redone.

### NAV-4: CROSSTEST strict parity run

- Owns: `THEME/test_gridnav_parity.py`, `THEME/gridnav-harness.js`, and a new report `/tmp/vk/hwy/CROSSTEST/STRICT-RUN.md`.
- Inputs: `/tmp/vk/hwy/CROSSTEST/NOTES.md`, the integration tree after NAV-1 to NAV-3 are folded, `/tmp/vk/hwy/GATLAS/wt`.
- Steps:
  1. Run exactly: `HWY_STRICT=1 HWY_GA_MODE=app HWY_GA_ROOT=/tmp/vk/hwy/GATLAS/wt HWY_GA_PATH=atlas/v/202612061500/ HWY_PILOT_THEME=<THEME> python3 -m pytest -q THEME/test_gridnav_parity.py -rs`. Only this file; the machine is loaded.
  2. For each failure, write in STRICT-RUN.md: case, both apps' values, which side is wrong against the contract, and which package or lane owns the fix (NAV-1, NAV-3, or the GridAtlas lane).
  3. Add cases: an unconnected 33 kV-class substation by name and by id; an unnamed `sub:ga-N`; a clash id with `~N`; `step(+1)` from Sundon gives the same next node id in both apps (or both reject the same way); `here()` after a `via:'network'` trip.
  4. Re-run after fixes until strict is green, or list what is still red and why.
- Acceptance: the strict command exits 0 with 0 skipped (23 original cases plus the new ones), using the real GridAtlas preview page, not the harness; or STRICT-RUN.md lists each remaining failure with an owner. A skip counts as a failure.
- Dependencies: NAV-1, NAV-2 not needed; NAV-1 and NAV-3 folded by the integrator; PILOTFUSE folded for the hand-off cases (hand-off cases are otherwise reported as blocked, not skipped silently).
- Risk: high. First real two-app run. GridAtlas-side fixes are outside this lane and need a new commit on the draft PR branch.

### NAV-5: Events contract, readout wiring check and end-to-end navigation test

- Owns: new `THEME/test_pilot_nav_e2e.py`; the events text in `THEME/NAVIGATE-CONTRACT.md` (section 5 addition only) and `docs/GRID-HIGHWAY-NAVIGATE-API.md` (events section only). If a docs lane claims those two files, NAV-5 hands over the text as a diff.
- Inputs: NAV-1 and NAV-2 outputs, `/tmp/vk/hwy/DARKSCADA/pilot-highway.js` (the readout; owned by the DARKSCADA/VIEW lane, read only here).
- Steps:
  1. Document, as a "Drone View additions" block (not a contract version change): `navigate:hop {seq, index, of, record, source}`, `highway:focus <record|null>`, `highway:state {on, focus}`, `gridatlas:ready`. State who emits and who listens.
  2. Write the end-to-end test with real modules and no stubs (network blocked, GridAtlas data served from the local worktree as CROSSTEST does): load the page; jump by name to one 400 kV, one 132 kV, one 66 kV-class and one unconnected 33 kV-class substation and to one `sub:ga-N`; assert arrival, `here().id`, one `highway:focus` each, and that the readout (when `PILOT.highway` is present) shows the same name and kV, with "unknown" for null kV and null neighbours.
  3. Sample test across all 5,800: resolve every id through `gridatlas.navigate(id, {dryRun})` if NAV-1 offers a resolve-only path, else through `PILOT.graph.byId`; fly to 25 chosen at a fixed seed with reduced motion. Report the count that resolved; the target is 5,800 of 5,800.
  4. Step test: from Sundon, next then previous returns to Sundon; only one prev/next control pair exists; keys and buttons do the same thing.
  5. Send the DARKSCADA/VIEW owner a short note if the readout does not follow `highway:focus` with graph records (lead STATUS says this reconcile is still to do).
- Acceptance: `python3 -m pytest -q THEME/test_pilot_nav_e2e.py` green at 390x844; report line "resolved N of 5800" with N stated; docs list all four events.
- Dependencies: NAV-1, NAV-2, NAV-3 folded. Readout assertions are conditional until DARKSCADA is folded.
- Risk: low to medium. Mostly test and wording; exposes faults in other packages.

### Order

NAV-3 and NAV-1 start together. NAV-2 starts on its steps 1-2 at once and finishes after NAV-3 step 1. Integrator folds NAV-1 + NAV-2 + NAV-3 in one go. Then NAV-4 and NAV-5 run (one test file each, not at the same moment if the machine is loaded).

## 4. What the owner must do himself

1. Merge or decline the GridAtlas draft PRs (#168, #169). Until then Drone View's link says "Open in GridAtlas (2D)" and passes only latitude, longitude and zoom; node-id hand-off to production GridAtlas cannot be promised.
2. Decide whether `pilot-graph.json` may be rebuilt if NAV-3 step 5 finds unknown voltage stored as 33 kV (this re-opens the lock in #169).
3. Confirm the step rule at unconnected substations: reject as "unknown" by default, with nearest-by-distance only as a labelled option (NAV-1 step 4).
4. Fly it on his own phone after push: the parity test proves equal results, not that the speed feels right.

## 5. Out of scope for this lane

- GridAtlas-side code (preview navigate module, base-path / data-host fix, lightning REPD rows).
- `gridnav-core.js` changes; a contract version bump.
- The readout and dark view themselves (`pilot-highway.js`), VIEW row, compass, arrival countdown, LiDAR, offline download UI, zoom-out and level of detail, raised lines.
- UKPN secondaries and REPD / landmark data loading (Parquet). This lane only offers the `resolver(prefix, fn)` hook for their ids.
- 66 kV connectivity in the graph (needs a 66 kV line source; today it is unknown).
- `pilot.html`, `inject.py`, pushes to cosmic, live read-back, screenshots.
- Any live or operational data. Everything here is an illustrative model from public map data.
