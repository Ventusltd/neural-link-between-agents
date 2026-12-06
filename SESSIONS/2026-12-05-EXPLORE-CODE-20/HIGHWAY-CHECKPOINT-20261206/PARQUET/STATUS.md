# PARQUET lane (LEDGER-12): STATUS at stop (coordinator asked to stop for the usage limit)

## Done (untested drop-ins)
- `gridatlas-duckdb.js`: GridAtlas's shared DuckDB-WASM broker. It is built by `build_gridatlas_duckdb.py` from byte slices of
  Ventusltd/gridatlas@f944f8dcbc09cd09c0895f0126682ec241cd576f atlas/cartridges/202609241251-streaming-parquet-bridge-v9-5.js
  (blob 62a6ade186de4ed6848d017b3b3b410b028efa87), lines 8, 68-70, 96-101, 119-171 and 229-231 (DUCKDB_MODULE, invariant,
  sha256Hex, sharedDuckDBRuntime, rowObject). It is ES2020 and lazily loaded. It uses the same window key
  __GRIDATLAS_DUCKDB_RUNTIME__, so a page gets one WASM heap.
- `pilot-parquet.js` (ES5, passes node --check): PILOT.parquet = query(bbox, lod, {near, radiusM, kinds}), substations(), nearest(), search(),
  register(src), sources(), status(), ensure(); plus the procedural draw layer 'parquet-cloud'.
  - Registry: one normalised schema (pts / lns tables) with adapters 'v8-parity', 'ukpn-map' and 'secondary.v1' (for future DNOs).
    Each source has id, kind, dno, urls, bytes, sha256, rows, licence, attribution, repo, commit and blob.
    Pinned sources:
    data-gridatlas@8bf88da9 partitions grid_substations (748993 B, 1e2d2b61…, blob 78841a03), grid_132kv (1411851 B, 28b39f37…,
    blob dee9454a), grid_66kv (319120 B, 05573fba…, blob 9e506ded). The GridAtlas manifest sha 3246dbda… matches the bridge pin.
    data-grid-gb@1fd3185a grid_ukpn_secondary.parquet (870439 B, 32cb0718…, blob c9b9e6cf).
  - LOD tiers:
    - 5 national: all subs as points, UKPN cells of 0.05 deg (density glow), 132/66 kV chords.
    - 4 regional: subs points, UKPN dense point cloud (owner addendum 3), chords.
    - 3/2: points and simplified geometry at 450 m / 150 m.
    - 1/0, or opts.near at any height: full rows within radiusM (default 2.5 km).
  - Lazy start: the engine starts only after 'ready' and the first frame, never during a jump, and only when PILOT.budget.allow('parquet') is true (idle callback).
    It has a 25 s timeout.
  - Fallback per part to the existing paths: pilot-grid _api (GeoJSON) and P.ukpn (ZIP). If both fail, the part is null and listed in result.unknown.
    A secondary count outside every registered DNO area is reported as unknown, never 0.
  - Offline: each source is passed to PILOT.offlinePack.add({group:'parquet'}). Files are read from Cache Storage first. The engine is NOT offline.
- Reachability, checked from this sandbox: raw.githubusercontent.com is reachable and sends ACAO *. jsDelivr and ventusltd.github.io are blocked by this
  sandbox's proxy, so I could not test them; GridAtlas production loads DuckDB from jsDelivr. I chose NOT to vendor DuckDB
  into cosmic: duckdb-eh.wasm is 35.7 MB uncompressed. I did not check the site's CSP headers (pilot.html has no meta CSP).

## Not done
- test_pilot_parquet.py has not been written and nothing has run in a browser. The SQL (regexp_extract / list_transform lambda) is not verified on duckdb-wasm 1.29.0.
- inject.diff not written. It needs ('gridatlas-duckdb.js','pilot/gridatlas-duckdb.js') in PILOT_FILES and 'parquet' after 'grid' in
  PILOT_MODULE_ORDER.
- LICENSE-MANIFEST.md rows not written: the gridatlas bridge blob and the data blobs listed above.
- Optional sw.js diff not written: packCrossOrigin for the pinned .parquet URLs.
- Not checked against the GridAtlas AGENTS.md rule that large drawing layers need a browser-native path with measured budgets.
  The cloud layer draws from typed arrays with CLOUD_CAP, but nothing has been measured.
- No READY file and no ROSTER entry yet.

## Next step
1. Write test_pilot_parquet.py. Use a stub-PILOT harness page in Playwright. Route cdn.jsdelivr.net @duckdb/duckdb-wasm@1.29.0 to
   /tmp/vk/cname91/vendordir (+esm -> duckdb-esm.mjs), as gridatlas tools/custom-domain/base-path-browser.py does.
   Route the parquet URLs to the local files in /home/claude/src/data-gridatlas/202608291237-data-gridatlas/data/partitions
   and /home/claude/src/data-grid-gb/ukpn-secondary/202612010912. Assert:
   - no engine request before ready+frame or during a jump
   - lod5: subs.n == 5800, secondaries.total == 54558
   - lod4 London: dense points
   - lod0 near: rows that have names
   - with jsDelivr blocked: backend 'fallback' (stub grid/ukpn), and when both paths fail: status 'unknown' with null parts
   - offlinePack.add receives 4 URLs
   - the broker slices are byte-identical (re-run build_gridatlas_duckdb.py and diff)
2. Fix SQL issues the test finds. Then write inject.diff, the LICENSE-MANIFEST rows and READY for HWY-LEAD.

## Coordinator decision (15:18)
Follow the GridAtlas AGENTS.md rule: DuckDB/Parquet answers queries and search, but drawing must use a browser-native path. Query results go into cached typed arrays per tile and LOD, and the cloud layer draws only from those arrays. Measure frame time and memory at national and regional height on a phone profile before shipping; if over budget, ship search plus the arrival detail only and keep the existing JSON draw path.
