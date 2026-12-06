# Lane DATA: execution scope (5 packages)

Written 2026-12-06 from a read-only pass. No repo edits, no commits, no tests run.
Paths are relative to `tools/explore/theme/` in cosmic unless they start with `/`.

## 1. Goal

The grid loads for every tester, every time, on the live page, and says so honestly when it cannot.

1. The GridAtlas data-host fix (cosmic 3d7d81d) is proven on the live page and hardened so one failing host cannot blank 400/275 kV and substations again.
2. Parquet through DuckDB-WASM serves queries (search, nearest, arrival detail, counts). Drawing comes from typed arrays, with time and memory measured before anything is switched on by default.
3. UKPN secondaries show as a dense regional cloud at regional height (owner addendum 3), not only at close range.
4. One DNO source registry and one schema, so other DNOs' secondaries can be added by adding a row.
5. "Make available offline" also covers the parquet files and the agent API files.
6. LINES3D v2's cable index ships with its ODbL row in the licence manifest.

## 2. Current state

### Verified in this pass (read from files or measured)

- 3d7d81d changes only `pilot.js` (the `PILOT.data` block, lines 579-592), `test_ide.py` and `test_pilot_static.py`. It rewrites any URL starting `https://ventusltd.github.io/gridatlas/` to `https://gridatlas.globalgrid2050.com/` inside `PILOT.data.fetchJSON/fetchText`, and retries the old host once.
- The integration tree `/tmp/vk/hwy/wt` is still at 31af584 plus uncommitted work. It does NOT contain 3d7d81d (`grep GA_NEW` finds nothing in its `pilot.js`). A push from it as it stands would undo the host fix.
- Modules that go through `PILOT.data.fetchJSON`, and so already get the fix: `pilot-grid.js:151`, `pilot-dark.js:148`, `pilot-repd.js:68`, `pilot-vicinity.js:181`, `pilot-subfind.js:101`, `pilot-graph.js:62`, `pilot-lightning.js:285`.
- Modules with a raw `fetch` fallback that bypasses the fix when `PILOT.data` is absent: `pilot-graph.js:63`, `pilot-lightning.js:286`, `pilot-goto.js:160`. In the real page `PILOT.data` always exists, so these are test-harness risks, not live faults.
- Old host still written literally in: `pilot-graph.js:59`, `pilot-grid.js:48`, `pilot-repd.js:18`, `pilot-vicinity.js:166`, `pilot-subfind.js:31` and `:83`, `pilot-lightning.js:59`, `:262`, `:681`, `pilot-estate.js:793`, `pilot-offline.js:69` (in wt), `test_pilot_graph.py:95`, `test_pilot_subfind.py:22`.
  - `pilot-subfind.js:31` (`RECEIVER`), `pilot-lightning.js:59` and `:681`, `pilot-estate.js:793` are LINK targets (open GridAtlas), not data fetches. They still work only if the old address redirects with path and query kept.
  - `pilot-lightning.js:59` and `pilot-estate.js:793` sit inside blocks vendored verbatim from other repos (pipelinenews@ce0a1a16f0e1, ventus-grid-engine). They must not be hand-edited.
- The fallback in 3d7d81d is weak: if the new host fails, the old host redirects back to the new host, so the retry fails the same way. The first attempt can also take the full 30 s timeout before the retry starts.
- A third source exists and works from here: `https://raw.githubusercontent.com/Ventusltd/gridatlas/main/atlas/releases/202608300453-atlas-v9/data/grid_400kv.geojson` answered 200, 1,469,778 bytes (equal to the local clone's file), with `access-control-allow-origin: *`. `raw.githubusercontent.com` is already in `ALLOWED_HOSTS`.
- gridatlas `origin/main` = 98b5004c "Create CNAME"; `CNAME` holds `gridatlas.globalgrid2050.com`. The custom domain is very new.
- `sw.js` (wt) matches GridAtlas release data by PATH (`/atlas/releases/<id>/data/*.json|geojson`), not by host, so it is host-agnostic. It does not match `.parquet`, `raw.githubusercontent.com` data-repo paths, or `pilot/api/*`.
- `pilot-offline.js` (wt) builds GridAtlas URLs from `P.data.GA` and downloads with its own raw `fetch(..., {mode:'cors'})` (line 206). It has no host fallback.
- PARQUET lane: `gridatlas-duckdb.js` (5.2 KB), `build_gridatlas_duckdb.py`, `pilot-parquet.js` (50 KB) exist in `/tmp/vk/hwy/PARQUET/`. No test, no inject diff, no manifest rows, no READY. Its own status says nothing has run in a browser and the SQL is not verified on duckdb-wasm 1.29.0.
- Local fixtures for a parquet test exist: `/tmp/vk/cname91/vendordir/` (duckdb-eh.wasm, duckdb-mvp.wasm, both workers, duckdb-esm.mjs); `/home/claude/src/data-grid-gb/ukpn-secondary/202612010912/grid_ukpn_secondary.parquet` (870,439 bytes); `/home/claude/src/data-gridatlas/202608291237-data-gridatlas/data/partitions/`.
- `pilot-ukpn.js` hides secondaries above regional height (line 350-351: returns when lod >= 3 and radius > 60 km). There is no regional cloud today.
- LINES3D v2: `/tmp/vk/hwy/LINES3D/lines3d.diff` touches `pilot-lines3d.js`, `pilot-grid.js` (+3 lines), new `pilot_lines3d_place.py`, `test_pilot_lines3d.py`. Its READY reports 11 passed in a copy of wt, and that `git apply --check` passed against wt at 15:20Z. The licence row is only suggested, not written.
- EXPLORE lane's agent API outputs: `pilot/api/index.json` (~3 KB), `pilot/api/lookup.json` (~140 KB), `pilot/llms-pilot.txt` (~2.6 KB). Not folded.
- GridAtlas `AGENTS.md` invariant: search and drawing are separate data planes; Parquet/DuckDB may serve search; large drawing layers need a browser-native path with measured time and memory budgets.

### Assumed or unknown (could not be checked from this sandbox)

- The sandbox proxy blocks `gridatlas.globalgrid2050.com`, `ventusltd.github.io`, `code.globalgrid2050.com` and `cdn.jsdelivr.net` (403 from the proxy). So: whether the live page now loads the grid is UNKNOWN. Whether 3d7d81d is deployed is UNKNOWN.
- The stated cause ("old address redirects cross-origin and browsers refuse it") is an assumption. A second possible cause is not ruled out: the HTTPS certificate for the new custom domain not yet issued, or "Enforce HTTPS" off, in which case the redirect goes to `http://` and the browser blocks it as mixed content. If so, 3d7d81d does not fix the owner's report, and only the raw.githubusercontent fallback would.
- Whether the new host sends `access-control-allow-origin: *` is assumed (GitHub Pages normally does), not measured.
- Whether jsDelivr is reachable for testers, and the site's CSP headers, are unknown.
- The "coordinator's ruling" on PARQUET was given to me only as the one-line summary in my task ("query via DuckDB, draw from typed arrays, measure first"). I found no written ruling under `/tmp/vk`. I treated the summary plus the `AGENTS.md` invariant as the ruling.
- LINES3D's diff was checked against wt before later lead edits; it may need a re-check.

## 3. Work packages (one builder each)

File rule for this lane: `inject.py`, `pilot.html`, `LICENSE-MANIFEST.md` and `test_pilot_static.py` belong to the integrator. Builders hand over fragments (`/tmp/vk/build/DATA-n/inject.diff`, `manifest-rows.md`, `allowed-hosts.md`), never edit those files. No builder pushes to cosmic.

### DATA-1: Data host: verify live, harden, three-step fallback

- Files owned: `pilot.js` lines 562-592 ONLY (the `fetchAny` / `PILOT.data` block; the rest of `pilot.js` belongs to the integrator); the host literal and raw-fetch lines in `pilot-graph.js:59-63`, `pilot-grid.js:48`, `pilot-repd.js:18`, `pilot-vicinity.js:166`, `pilot-subfind.js:31,83`, `pilot-lightning.js:262,286,681`, `pilot-goto.js:160`; new `test_pilot_datahost.py`; host stubs in `test_pilot_graph.py:95`, `test_pilot_subfind.py:22`.
- Not to be edited: the verbatim blocks at `pilot-lightning.js:59` and `pilot-estate.js:793`.
- Inputs: commit 3d7d81d; the list of literals in section 2; pinned gridatlas commit for the raw fallback (use the commit that holds `atlas/releases/202608300453-atlas-v9`, e.g. 98b5004c; releases are immutable).
- Steps:
  1. Rebase or cherry-pick 3d7d81d into the working base first, so the fix is never lost by a push from wt.
  2. Add `PILOT.data.gaURL(rel)` and `PILOT.data.GA_HOSTS` = [new host, raw.githubusercontent pinned commit, old host]. `fetchGA` tries them in order, moves on after a short per-host timeout (about 6 s for the first byte, not 30 s), remembers the first host that worked for the session, and reports which host served the data through a `data:host` event and `PILOT.data.status()`.
  3. Replace every literal fallback `'https://ventusltd.github.io/gridatlas/'` in the owned lines with `PILOT.data.GA`, and make the raw `fetch` fallbacks in graph, lightning and goto call `PILOT.data` when it exists (they already do) and otherwise fail with a clear message instead of fetching the old host.
  4. Link targets: add `PILOT.data.gaLink(url)` that rewrites the old host to the new one at click time, and use it for `pilot-subfind.js` `RECEIVER` and `pilot-lightning.js:681`. For the two verbatim blocks, rewrite at the call site, outside the vendored block.
  5. Wording when all hosts fail: "Grid data could not be loaded (host unreachable). Lines and substations are unknown, not absent." with a Retry control. Never an empty map with no message.
  6. `test_pilot_datahost.py` (Playwright routes, own file only): new host OK; new host fails so raw serves; new and raw fail so old serves; all fail so the message and Retry show; old-host URL passed by a module is rewritten; an offline-mode request never leaves the origin; link targets point at the new host.
- Acceptance: the new test passes; `test_pilot_graph.py`, `test_pilot_subfind.py` still pass; `grep -n "ventusltd.github.io/gridatlas" pilot*.js` shows only the two verbatim blocks, the `GA_HOSTS` list and comments; a fragment `allowed-hosts.md` is handed over if any host line changes.
- Dependencies: none. This is the first package to land; it blocks the owner sharing links.
- Risk: medium. The true cause of the owner's report is unconfirmed (see section 4). The raw host serves `text/plain` and is rate-limited per IP, so it is a fallback, not the primary. Session memory of the working host must not survive a later recovery of the primary across reloads.

### DATA-2: Parquet query plane through DuckDB-WASM, measured first

- Files owned: `gridatlas-duckdb.js`, `build_gridatlas_duckdb.py`, `pilot-parquet.js`, new `test_pilot_parquet.py`, new `PARQUET-MEASURE.md` (numbers only).
- Inputs: `/tmp/vk/hwy/PARQUET/*` and its STATUS.md; local fixtures listed in section 2; `/home/claude/gridatlas/tools/custom-domain/base-path-browser.py` as the pattern for routing jsDelivr to the local vendor directory.
- Steps:
  1. Cut `pilot-parquet.js` down to the QUERY plane: `PILOT.parquet.query/nearest/search/substations/status/ensure`. Remove the `'parquet-cloud'` draw layer from it (DATA-3 owns drawing). Queries return typed arrays (Float32Array lon/lat, Uint8Array class, Uint32Array row id) plus row objects only for `near` requests.
  2. Write the test with a stub-PILOT harness. Assert: no engine request before `ready` plus the first frame, and none during a jump; national counts equal the fixture's row counts (read the expected numbers from the fixture at test time, do not hard-code 5,800 or 54,558); regional London query returns a dense set; `near` rows carry names; with jsDelivr blocked the backend reports `fallback`; with both paths failing, parts are `null` and listed in `result.unknown`; a count outside every registered DNO area is `unknown`, never 0; the broker slices are byte-identical after re-running the build script.
  3. Fix whatever SQL the test breaks (`regexp_extract`, `list_transform` lambda are unverified on 1.29.0).
  4. Measure, on a 390x844 mobile profile with 4x CPU throttle: engine start time, WASM heap after start, time for the first national query, time for a regional query, bytes transferred. Write them to `PARQUET-MEASURE.md`.
  5. Gate: the engine stays OFF by default (`?parquet=1` or `PILOT.budget.allow('parquet')`) unless the measured numbers meet the budgets the integrator sets from that file. The existing GeoJSON and ZIP paths remain the default data paths.
  6. Hand over `inject.diff` (`('gridatlas-duckdb.js','pilot/gridatlas-duckdb.js')` in `PILOT_FILES`, `'parquet'` after `'grid'` in `PILOT_MODULE_ORDER`) and `manifest-rows.md` (the bridge blob 62a6ade1 at gridatlas@f944f8dc, and each data blob with repo, commit, bytes, sha256, licence).
- Acceptance: `test_pilot_parquet.py` passes; `node --check` passes on both scripts; `PARQUET-MEASURE.md` holds real numbers with the device profile and date; with the flag off, a page load makes zero requests to jsDelivr and zero for `.parquet`.
- Dependencies: DATA-1 (uses `PILOT.data` for host status wording). Otherwise independent.
- Risk: high. Untested code; a 35.7 MB uncompressed WASM engine on a phone; jsDelivr and CSP reachability unknown. If the measurements are poor, the correct outcome is "query plane stays opt-in", and that is an acceptable result.

### DATA-3: Regional UKPN secondaries cloud and the DNO source registry

- Files owned: new `pilot-cloud.js` (draw layer), new `pilot-dno.js` plus `dno-sources.json` (registry), `pilot-ukpn.js`, new `test_pilot_cloud.py`.
- Inputs: owner addenda 2 and 3; lead note "regional UKPN cloud as faint 1-2 px points"; `pilot-ukpn.js` (its worker already parses every UKPN secondary from the pinned ZIP); the adapters and pinned source list inside `/tmp/vk/hwy/PARQUET/pilot-parquet.js` (copy the registry design out of it; DATA-2 deletes it there).
- Steps:
  1. Registry: `dno-sources.json` with one row per source: `id, dno, kind, area (bbox or polygon ref), urls, bytes, sha256, rows, licence, attribution, repo, commit, blob, adapter`. One normalised schema (`secondary.v1`: id, lon, lat, kv_primary, kv_secondary, rating_kva or null, name or null, dno, source id). `PILOT.dno = { sources(), register(row), covers(lat,lon), adapter(name) }`. Only UKPN is filled in. A place outside every registered area reports secondaries as "unknown (no source registered for this area)", never 0.
  2. Cloud: `pilot-cloud.js` takes typed arrays from whichever provider is present (`P.ukpn` worker output today, `PILOT.parquet` when enabled) and draws: national height, a density glow from 0.05 degree cells; regional height, 1-2 px faint points, capped by `PILOT.budget`; close range, hand back to the existing `pilot-ukpn.js` drawing. No per-point objects, no per-frame allocation, culled to the viewport.
  3. Change `pilot-ukpn.js:350-351` so it yields to the cloud at regional height instead of drawing nothing, and exports its parsed points once as typed arrays.
  4. Honesty label on the layer: "UKPN secondary substations, illustrative, public data, not live. Other network operators: unknown (not yet added)."
  5. Test: cloud visible at regional height over London with a point count above a floor; nothing drawn during a jump beyond the budget cap; national view shows cells; outside the UKPN area the readout says unknown; adding a second fake DNO row through `register()` draws it with no code change; frame time measured and written into the test output.
- Acceptance: `test_pilot_cloud.py` passes; `test_pilot_hwy_perf.py` (the PERF lane's file) still passes when the integrator runs it; a 390x844 screenshot at regional height over London/Essex/Kent shows the cloud.
- Dependencies: none hard. Works on the ZIP path alone; picks up DATA-2 when that is enabled. Coordinate with the PERF owner on the cap value (`PILOT.budget`).
- Risk: medium. About 50,000 or more points on a phone canvas; the STAR review already flagged UKPN clutter at close range, so the regional style must stay faint.

### DATA-4: Offline pack: parquet, agent API files, and the host fix

- Files owned: `sw.js`, `pilot-offline.js`, `pilot-offline.css`, `test_pilot_offline.py`.
- Inputs: `/tmp/vk/hwy/OFFLINE/INTEGRATE.md`; DATA-1's `PILOT.data.GA_HOSTS`; DATA-3's `dno-sources.json`; EXPLORE's outputs `pilot/api/index.json`, `pilot/api/lookup.json`, `pilot/llms-pilot.txt`.
- Steps:
  1. `pilot-offline.js:62-69` and `:206`: download GridAtlas files through the same host order as DATA-1 (try each host, store the response under the PRIMARY URL so the app finds it offline whichever host supplied it). Today a failing primary host would make the whole grid group "could not be fetched".
  2. `sw.js` `packCrossOrigin`: add the pinned `.parquet` URLs and the raw.githubusercontent GridAtlas release path. Keep the rule "only the pack's own sources are intercepted". Add a cache lookup that ignores the host for `/atlas/releases/<id>/data/<file>` so a cached file answers for any of the three hosts.
  3. New pack groups: `parquet` (each registry source, real byte sizes from the registry, verified against sha256 after download; a mismatch is discarded and reported) and `api` (same-origin `api/index.json`, `api/lookup.json`, `llms-pilot.txt`, sized by HEAD). Both optional; both absent means "unknown (not downloaded)".
  4. State plainly in the panel: "The query engine (DuckDB) is not stored offline. Offline, search and nearest use the saved grid files." Do not cache the engine unless DATA-2's measurements and the integrator say so.
  5. Extend the test: grid group succeeds with the primary host blocked; cached reload with the server stopped still loads the grid; parquet and api groups appear with sizes before download; a corrupted parquet is rejected; Remove deletes the new groups; uncached groups read unknown, never zero.
- Acceptance: `test_pilot_offline.py` passes (the original 6 plus the new cases); with the network off after a download, `gridatlas.navigate` between two cached points still arrives (existing behaviour kept).
- Dependencies: DATA-1 (host list). DATA-3 for the registry file and EXPLORE for the api files are soft: if either is missing, the group is skipped and the test marks it skipped, not failed.
- Risk: medium. Service worker changes can strand testers on a stale shell; keep the cache names and the registration rules (only after the visitor asks) unchanged.

### DATA-5: LINES3D v2 cable index and its ODbL licence row

- Files owned: `pilot-lines3d.js`, `pilot_lines3d_place.py`, `test_pilot_lines3d.py`; the +3 lines in `pilot-grid.js` that pass the feature number and release flag to the classifier (single owner of those lines: DATA-5; DATA-1 owns line 48 only).
- Inputs: `/tmp/vk/hwy/LINES3D/lines3d.diff`, `READY`; clones of Ventusltd/globalgrid2050@bec6cdd and gridatlas atlas-v9; lead decision 7 (unknown voltage gets a neutral style).
- Steps:
  1. Re-run `git apply --check` against the current base (wt has moved since 15:20Z) and re-base the diff if needed.
  2. Run `pilot_lines3d_place.py --check` against both clones; confirm the counts (cables: 66 kV 414, 132 kV 1,445, 275 kV 365, 400 kV 415; features 1171/6227/2935/4106).
  3. Host fix interaction: the index applies only to "atlas-v9 release URLs (no ?ga=)". Confirm the URL test is by PATH, so it still applies when the data comes from the new host or the raw fallback (DATA-1). Fix it if it tests the old host name.
  4. Index mismatch behaviour: if the feature count differs, the index is not applied and lines read "overhead or cable: not recorded". Never guess.
  5. Write `manifest-rows.md`: one row for the derived index. Content: OpenStreetMap data, ODbL 1.0, © OpenStreetMap contributors; via GridAtlas v7 `repd_grid_atlasv7/data/grid_{66,132,275,400}kv.geojson`, Ventusltd/globalgrid2050@bec6cdd, blobs 29907a71 / fe7acd7b / e1c6ee48 / 41f1e351; what is carried: cable feature numbers only, as hex ranges, about 5 KB, no geometry; rule source `fetch_grid_datav6.py` blob 4daf5322 lines 13-14; generator `pilot_lines3d_place.py`. Note for the integrator: a derived index of an ODbL database carries the ODbL attribution and share-alike notice; the card text must keep "© OpenStreetMap contributors".
  6. Card wording check: no claim that a cable route is surveyed; "from OpenStreetMap tags".
- Acceptance: `test_pilot_lines3d.py` 11 passed on the current base; `--check` passes; the manifest row fragment exists; a screenshot at 390x844 shows a dashed ground-level cable and a raised overhead line from release data.
- Dependencies: DATA-1 for step 3 only. Can start at once.
- Risk: low to medium. The known edge cases follow the tag verbatim (16 lines tagged underground count as overhead; 63 cables tagged overground/bridge count as cable); the card must say so rather than hide it.

## 4. What the owner must do himself

1. Open `https://gridatlas.globalgrid2050.com/atlas/releases/202608300453-atlas-v9/data/grid_400kv.geojson` in a browser. If it shows a certificate warning or fails, go to the gridatlas repository Settings > Pages and confirm the custom domain check is green and "Enforce HTTPS" is ticked. Nobody in the sandbox can see this; it may be the real cause of "could not load".
2. Reload `https://code.globalgrid2050.com/explore-code/pilot/` on the phone after the 3d7d81d deploy and say whether 400/275 kV and substations now load. That is the only live verification available today.
3. Decide on draft PRs #168 and #169 in gridatlas, and on finishing the custom-domain base-path fix there (the lightning REPD "Load failed" rows on GridAtlas itself). That fix is in the gridatlas repo and is not in this lane.
4. Say whether the sandbox may be allowed to reach `gridatlas.globalgrid2050.com`, `code.globalgrid2050.com` and `cdn.jsdelivr.net`. Without it, every "live" check stays with him.
5. After DATA-2 reports numbers: decide whether the DuckDB engine is on by default or opt-in.

## 5. Out of scope for this lane

- Any change in the gridatlas repository (base-path fix, PR merges, `atlas/current.json`, `STATE.md`).
- Vendoring DuckDB-WASM into cosmic or caching the engine offline.
- Other DNOs' data: the registry allows them; no data is added.
- Landmark (REPD) logic, hyperjump, arrival, compass, UI rows, dark styling.
- Editing `inject.py`, `pilot.html`, `LICENSE-MANIFEST.md`, `test_pilot_static.py` (fragments only), and any cosmic push.
- Full test suites and live-page readback (integrators and QA).
- Any claim of live or operational data. Everything here is an illustrative model from public data.

## 6. Order

DATA-1 first (it unblocks sharing links). DATA-5 and DATA-3 can run alongside it. DATA-2 runs alongside but lands behind a flag. DATA-4 lands last.
