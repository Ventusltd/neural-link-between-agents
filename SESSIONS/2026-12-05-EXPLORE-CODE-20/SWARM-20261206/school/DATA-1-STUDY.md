# DATA-1 study: Parquet and DuckDB, as GridAtlas and Explore Code use them, for Drone View

DATA-1, 7 December 2026, about 02:20Z by the machine clock. Asked by the owner through the coordinator, after Ventusltd/drone-view was created: "parquet and duck db techniques you can learn from explore code and Gridatlas", below 1 GB in total. This study reads the code itself, at the commits named, and treats earlier write-ups as evidence. The search plane built from it is on branch `data-1/search-plane-20261207`, commit d6248fa, in drone-view. That branch is not pushed: the push was refused (see "State" at the end).

## For the owner, in five lines
- Search and drawing stay separate. DuckDB and Parquet answer questions (find, nearest, what is in this square). They never draw the map, and they load only when someone searches.
- Drone View's search plane is now 4.8 MB of Parquet, 1.6 % of its 300 MB line. It covers 5,800 substations, 14,565 line runs, 11,329 REPD projects and 10,702 named places, and every file carries its source, licence, date and SHA-256.
- The same inputs give the same bytes. A generation is never edited: going live or going back changes one pointer file.
- An unknown voltage or capacity stays unknown, never 0, and two projects at one place are never merged into one.
- Towns and postcodes need an Ordnance Survey download that this machine cannot reach. A GitHub workflow builds them.

## 1. GridAtlas (Ventusltd/gridatlas at 7425d712)
- **The data-plane rule.** AGENTS.md:15 reads: "Search and drawing are separate data planes. Parquet/DuckDB may serve search; large drawing layers require a browser-native delivery path with measured time and memory budgets." drone-view's AGENTS.md repeats it.
- **REPD as typed Parquet.** README.md:5: V9 compiles the official DESNZ REPD extract into typed ZSTD Parquet with DuckDB 1.3.2 (pinned), verifies it against the pinned V8 oracle, and publishes a browser registry. `data/repd_v9_manifest_202611132345.json` records:
  - the source file, URL, its SHA-256 and the official SHA-256;
  - `published: UNVERIFIED`, said rather than assumed;
  - the runtime (DuckDB 1.3.2, ZSTD, 1 thread);
  - the Parquet path, bytes, SHA-256 and full schema;
  - closure counts (rows 11,329, unique refs, valid postcodes) and a golden case;
  - privacy: 1,768 possible individual applicants withheld.
  We take all of it. The search plane's REPD dataset is built from this Parquet only after its SHA-256 matches the manifest.
- **The streaming-parquet bridge** (`ui/cartridges/202609241251-streaming-parquet-bridge-v9-5.mjs`; runtime `atlas/cartridges/202609241251-streaming-parquet-bridge-v9-5.js`).
  - Its contract says the response is established before the body is rebuilt, the payload cache is released after serialisation, and DuckDB is prewarmed only after the critical 400 kV source has loaded. The immutable shell is never modified, and it makes no full application copies.
  - Lines 120 to 170 hold the shared DuckDB broker, `window.__GRIDATLAS_DUCKDB_RUNTIME__`. Two cartridges had each started their own DuckDB-WASM. On an iPhone 13 profile, `duckdb-eh.wasm` was fetched twice: 11.84 MB of a 12.81 MB arrival, with two WebAssembly heaps and two workers alive at once.
  - The broker claims the key synchronously, so two callers in one task share one runtime. A rejected runtime is dropped, not cached, and nobody terminates the shared database.
  - Drone View's `openDuckDBWasm` uses the same pattern under its own key.
- **Lightning's REPD step** (`tools/lightning/src/11b-repd-records.js`). The full REPD record of a project is read from the pinned Parquet, through the shared runtime:
  - only on a tap, and only after the manifest's SHA-256 and its Parquet SHA-256 check out;
  - with a 15 s timeout whose timer is owned by each wait, because a shared timer once hid a hung connect;
  - with SQL that holds only numbers from the register, and rows cached per point.
  - A record is joined only when exactly one row matches the point (within 1e-6 degrees), the name (whitespace, NFC and cp1252 repair only), the MW and the technology. Otherwise the card says "address not in register". A reference or an address is never inferred.
- **The gazetteer.** `ui/cartridges/202608301136-uk-gazetteer-flyto.mjs` asks postcodes.io only on an explicit query. Its results are LOCATION_ONLY, and proximity never establishes identity.
- **The size guard.** `.github/workflows/pr-file-size-guard.yml` checks out the merge commit blobless and sparse, with a per-file limit (MAX_MB 5) and an allowlist. It stays fast in repositories with hundreds of megabytes of data.

## 2. Explore Code (Ventusltd/cosmic, tools/explore)
- **Parquet as the compact master copy.** `build.py` lines 22 to 23 and 3736 build the code, files, sections and words tables with `COPY (SELECT * FROM t ORDER BY …) TO … (FORMAT PARQUET, COMPRESSION ZSTD, ROW_GROUP_SIZE 100000)`. Sorted rows let a reader skip row groups.
- **Search in the browser.** `build.py` lines 264 to 271 and 3357 to 3383 implement `search.html`:
  - DuckDB-WASM 1.29.0, pinned;
  - self-hosted first: the build probes `VERSION`, bundles `duckdb-browser.mjs` with esbuild, copies the eh and mvp wasm and workers, and self-hosts the parquet extension through `custom_extension_repository`;
  - jsDelivr as the fallback, and plain Topics and Words pages if the engine cannot load;
  - the engine loaded on the first search, with a progress bar in MB;
  - one prepared statement, `text ILIKE ?`.
- **In the workflow.** `.github/workflows/explore-code.yml`:174-207 installs duckdb and pyarrow, builds the self-hosted bundle, and warns instead of failing when the CDN download fails.

## 3. data-grid-gb (repd_columnar)
The pattern is DuckDB, ZSTD and a full-row readback: every row and typed field is compared after writing.
- Unknown capacity stays null, never zero, and dates stay calendar days.
- Inputs are pinned by Git blob, and filter values are parameterised.
- Outputs go only to new directories outside every worktree; overwriting is refused.
- Sizes and timings are reported without claiming more than was measured: OS cache uncontrolled, no browser transfer measured.

## 4. What Drone View takes (built in drone-view, d6248fa)
| Technique | From | In drone-view |
|---|---|---|
| Search plane separate from drawing; engine loads on a search, not with the first picture | GridAtlas AGENTS.md:15, bridge prewarm | `src/search/search-plane.mjs` header; the page is to load it on a search (not yet wired) |
| Pinned engine; build engine = reader's core | GridAtlas DuckDB 1.3.2; Explore Code WASM 1.29.0 | build with DuckDB 1.1.3 = core of DuckDB-WASM 1.29.0 (1.1.1); tests on both |
| ZSTD, rows sorted, read back after writing | Explore Code build.py; repd_columnar | builder: ZSTD, total order, row count read back per file |
| Manifest per product: source, licence, date, SHA-256, schema, counts | GridAtlas REPD manifest | one manifest per dataset, plus an index that pins each manifest's SHA-256 |
| Check the manifest before any query | Lightning 11b | `loadManifests` refuses a dataset manifest whose SHA-256 differs |
| One DuckDB per tab; a failed start not kept | bridge broker | `openDuckDBWasm` key `__DRONE_VIEW_DUCKDB__` |
| Typed values only as parameters | Explore Code `ILIKE ?`; Lightning numbers only | bound parameters; only manifest file addresses and validated integers are spliced |
| Partitions a phone reads few of | (new) | substations and lines by voltage class (a site in every class it has); REPD by 1-degree tile plus a lookup; places by kind |
| Immutable generations, one pointer | GridAtlas releases; drone-view AGENTS.md | `data/search/<generation>/`, `data/search/current.json` |
| Repeatable bytes | GRIDATLAS-WAY rule 4 | two builds of 202612070200: identical Parquet and manifests |
| Size guard | GridAtlas size guard; drone-view BUDGET.md | `tools/size-guard.mjs` reads BUDGET.md itself; CI runs it with the tests |
| Unknown never zero; no merge by name; withheld operators | D5, T10's REPD finding, GridAtlas privacy | capacity 0 or blank becomes NULL (1,126 rows); 6502 and 7856 stay two rows; operator only if REPD_AS_PUBLISHED |

## 5. Measured (generation 202612070200)
- substations: 8,782 rows (5,800 substations) in 7 files, 315,609 bytes.
- lines: 14,565 runs in 5 files, 2,487,699 bytes.
- repd: 11,329 projects in 75 tiles plus the lookup, 1,606,279 bytes.
- places: 10,702 in 5 files, 368,364 bytes.
- Total 4.8 MB in 93 files. The build takes 1 min 48 s of wall time on this loaded 2-core machine.
- Tests: 16 pass. They cover:
  - SHA-256, bytes and rows of every file, and that each row matches its partition;
  - licences and sources;
  - Cleve Hill's two projects, Beauly's four voltages, the Beauly-Denny line, ME13 9EE and ME13, Bicker Fen found by 132 kV at 0 m, and Thorpe Marsh's nearest 275 kV site, unnamed at 431 m with Thorpe Marsh 275 next at 471 m;
  - the 5 km box at Cleve Hill matching an independent count, and no 0 MW anywhere;
  - a tampered manifest refused;
  - real DuckDB-WASM 1.29.0 (version v1.1.1) binding parameters and running the module's SQL;
  - the size guard passing this tree, and refusing a 51 MB file and a search area at 304 MB.

## 6. Not done, and why
- **DuckDB-WASM reading these Parquet files.** The parquet extension comes from extensions.duckdb.org, which returns 403 through this machine's proxy. The files and queries are proven on the same core line (native 1.1.3). A browser run of the page's search, or a CI job that downloads the extension, is the remaining proof.
- **Towns and postcode units.** OS Open Names (api.os.uk) cannot be reached here. `search-plane-places.yml` builds them in Actions as a new generation, uploaded as an artifact; it has not run yet.
- **Range requests.** DuckDB-WASM reads remote Parquet by HTTP range; GitHub Pages serves ranges. Bytes per query on a phone are not measured yet.
- **Page wiring.** No Drone View page calls the module yet. Wiring it in Drone View's search panel (cosmic or drone-view) is the next package, behind a measured first-load budget.

## State
The branch `data-1/search-plane-20261207` is at d6248fa, in /home/claude/drone-view (worktree /tmp/vk/build/DATA1/drone-view). It is committed locally and not pushed: this session's permission check refused the push at 02:16Z ("Unsanctioned Communication"), so no pull request is open. Someone allowed to push, the coordinator or the owner, can push the branch and open the pull request. Nothing is deployed.
