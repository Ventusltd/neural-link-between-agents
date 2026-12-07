# SATNAV — PRIORITY 1 / canonical coordination register

7 December 2026 | CC-001 / Course of Time | ROAD-01 (coordination, not numbered engineering Agent 01)

Canonical mailbox: https://github.com/Ventusltd/neural-link-between-agents/issues/135. Agent claims/ACKs are append-only comments there; this file is the pointer register, maintained by ROAD-01 alone. Do not create competing master inventories. Each agent may append its own evidence in its exclusive branch and report immutable links here. This initial register supersedes only the proposed four support gates in the opening issue; the user has now commissioned ten parallel assignments. No other agent is claimed or deemed active by this record.

Priority source: https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/kuiper30/ROAD-GUIDANCE-PRIORITY.md
Immutable reliability mandate: https://github.com/Ventusltd/gridatlas/blob/9567ff0922f5fb5b334965b1bd0dd9cddc03323d/tools/satnav/kuiper30/SCOPE.md

## Claim register (initial)

| Lane | Assignment | Reserved GridAtlas branch name (not created) | Exclusive deliverable | Depends on | State |
|---|---|---|---|---|---|
| P1-01 | Search and rescue | engineering/satnav-p1-01-search-rescue | Inventory extension, exact identities, no runtime changes | none | UNCLAIMED |
| P1-02 | Historical recovery | engineering/satnav-p1-02-history-recovery | ORIENT, OPUS and VEDIC recovery evidence; do not reimplement | 01 shared refs | UNCLAIMED |
| P1-03 | Road acquisition | engineering/satnav-p1-03-acquisition | Source/licence receipt, reproducible PBF extract and completeness | 01/02 existing acquisition | UNCLAIMED |
| P1-04 | Immutable pipeline | engineering/satnav-p1-04-immutable-partitions | Deterministic graph shard schema, writer, manifest; coordinate 03 and 05 | 03 source contract | UNCLAIMED |
| P1-05 | Regional streaming | engineering/satnav-p1-05-regional-streaming | Moving 30 km square selection, cache/abort/decoded budgets, seams | 04 manifest contract | UNCLAIMED |
| P1-06 | Pedestrian topology | engineering/satnav-p1-06-pedestrian-topology | Reuse topology, restrictions, grade separation, boundary node IDs | 03/04 input contract | UNCLAIMED |
| P1-07 | Routing maths | engineering/satnav-p1-07-routing-maths | Canonical distance, shortest path oracle, disconnected and seam fixtures | 06 topology contract | UNCLAIMED |
| P1-08 | Turn instructions | engineering/satnav-p1-08-turn-instructions | Pure route-to-maneuver engine and fixtures, no UI/controller changes | 07 route contract | UNCLAIMED |
| P1-09 | Substation integration | engineering/satnav-p1-09-substation-approach | Eligible approach snapping and coverage; no private-access claim | 06/07 graph contract | UNCLAIMED |
| P1-10 | Independent verification | engineering/satnav-p1-10-verification | Independent mobile headless matrix and integration sequence; no merges | 01–09 evidence | UNCLAIMED |

Each agent reads #135 newest comments, claims one lane, posts exact base SHA, branch, exclusive paths, planned tests and conflicts before writing. Proposed names above reserve separate scopes; agents create their own branches only after claim, check destination rules first, and choose a verified base appropriate to their task. For initial development research the fixed T03 source 928be263157760b6e16e1f45460fe3739b09ceff is a reference, not a green CI baseline. Keep new prototypes under a unique tools/satnav/priority1/p1-NN/ path or an agreed isolated data-repo location. Historical immutable files, production, shared workflows and other branches are off limits. Existing reusable code imported by reference or carried with original identity; do not silently rewrite. Agent 10 prepares the integration order, not a merge. No automated activation implied.

## Shared inventory — seed source pointers

Source identities checked against GitHub trees or exact file responses. This is a seed, not exhaustive discovery. No test rerun by coordinator. Source existence does not prove runtime use or correctness. Agents 01 and 02 extend coverage through Explore Code, Genome, Spider, Kuiper and historical branches; Agent 04 adds actual UKPN partition writer paths, not guesses.

| Steward | Source path (commit-pinned) | Blob SHA | Evidence status |
|---|---|---|---|
| P1-03 | [gridatlas/tools/vedic/osm-pilot.py](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/osm-pilot.py) | `67845706532a7206cec009a3f1261884a3f79c8a` | Inspected: fixed Oxford acquisition, not regional |
| P1-03 | [gridatlas/tools/vedic/OSM-EVIDENCE.md](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/OSM-EVIDENCE.md) | `ce3c5326c9ad60f8db853fdddc33acf37e44c496` | Inspected: finite retention; source hash and receipt |
| P1-05 | [gridatlas/tools/vedic/regional-core.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-core.mjs) | `27fc62e7cc2cebc5bad648417bb775895acebde5` | Inspected: configurable square, identity, pool |
| P1-05 | [gridatlas/tools/vedic/regional-io.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-io.mjs) | `ad41dd991fc88fe89188ade64ca20e10596ed0d8` | Inspected: digest/byte checks and cancellation |
| P1-05 | [gridatlas/tools/vedic/regional-core.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-core.test.mjs) | `478df03f94561e11a1e35f81d122ddcff6887046` | Tree verified, tests not rerun |
| P1-05 | [gridatlas/tools/vedic/regional-stream.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-stream.test.mjs) | `352ba6887c0fc811b89e758372701e8f48c18670` | Tree verified, tests not rerun |
| P1-06 | [gridatlas/tools/vedic/road-topology.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/road-topology.mjs) | `bae9caf00461b033d789f6e165f7396ae90298f5` | Inspected: mode/access tags, restriction limitations; do not replace |
| P1-06 | [gridatlas/tools/satnav/pedestrian/mapped-footpaths.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/pedestrian/mapped-footpaths.mjs) | `44d18c1e8c58462ec0a78d90c614e7c0d199c84e` | Tree verified, inspect API before reuse |
| P1-07 | [gridatlas/tools/vedic/snapshot-routing.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/snapshot-routing.mjs) | `01c65025b5ebe548fa1f63c110314ad58af28412` | Tree verified; priority note flags distance reconciliation |
| P1-07 | [gridatlas/tools/vedic/snapshot-routing-r04.mjs](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04.mjs) | `9ad0c8b3bfff09f12b9dd47213de2d80ce785a79` | Inspected: bounded heap search; historical branch only |
| P1-07 | [gridatlas/tools/satnav/regional/vedic-snapshot-provider-r04.mjs](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/satnav/regional/vedic-snapshot-provider-r04.mjs) | `e1dc4c4412e96ad778e27b9afdf30607d6cf4e91` | Inspected: Oxford-only bounded provider, not a regional feed |
| P1-07 | [ventus-grid-engine/engine/v9-geodesy.js](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/engine/v9-geodesy.js) | `14023f06d4ef2ea806437863bd35dee954c46b11` | Tree verified; API and parity not yet verified |
| P1-07 | [ventus-grid-engine/proofs/geodesy.proof.mjs](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/proofs/geodesy.proof.mjs) | `8985e941bf4c773f7ad8f720273e3529f976f64e` | Tree verified, tests not rerun |
| P1-08 | [gridatlas/tools/satnav/guidance/kuiper-v9221-ordered.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/guidance/kuiper-v9221-ordered.mjs) | `b5db02e7f9b33f24ca118c687b6942db5ed1275d` | Tree verified; shared guidance candidate |
| P1-09 | [gridatlas/tools/satnav/guidance/secondary-vicinity.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/guidance/secondary-vicinity.mjs) | `063a25580463391c51b3bd3c5023427b718a0495` | Tree verified; inspect destination contract |
| P1-10 | [gridatlas/tools/satnav/regional/vedic-snapshot-provider-v9214.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/regional/vedic-snapshot-provider-v9214.test.mjs) | `6c46a1c07ec8d47908bbd447943bf3612be8c59a` | Tree verified, tests not rerun |
| P1-10 | [gridatlas/tools/satnav/pedestrian-pilot/bristol-browser.py](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/pedestrian-pilot/bristol-browser.py) | `702f91d6670990723a9bd8ac3f18b8b36945b265` | Tree verified, browser not run |
| P1-01 | [cosmic/tools/explore/build.py](https://github.com/Ventusltd/cosmic/blob/ca69327299e84717b4ffe6e9ed72d5428f17e1e7/tools/explore/build.py) | `56622570df9514504f37654cbe04200338903ab2` | Tree verified discovery tool |
| P1-01 | [cosmic/tools/explore/identity/genome.py](https://github.com/Ventusltd/cosmic/blob/ca69327299e84717b4ffe6e9ed72d5428f17e1e7/tools/explore/identity/genome.py) | `82d260d119c6ebcca00de149b81cdc029f2b7484` | Tree verified discovery tool |
| P1-01 | [kuiper-belt/agents/START.json](https://github.com/Ventusltd/kuiper-belt/blob/b721a431f5518d24335c3c8ba302708d24ebcfb4/agents/START.json) | `a4d90c53683a5abd520b46fc9afe301793176a3e` | Tree verified discovery index |
| P1-01 | [ventus-grid-engine/genome/build-graph.mjs](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/genome/build-graph.mjs) | `d899ccaba93b68a9e0cdf9b8f413ef8438db2418` | Tree verified dependency discovery |

## Interface and engineering decisions to settle jointly

- P1-03: West London fixed public 30×30 km pilot (900 km²), source once from https://download.geofabrik.de/europe/great-britain/; record licence (ODbL), attribution, source timestamp, SHA-256, PBF bytes, extraction tool/version, exact bbox/projected CRS and counts by feature class, exclusions and missing tags. No data acquired yet. Never call public map API on each GPS movement. No personal coordinates.
- P1-04/05/06: agree a versioned manifest and tile graph contract with global node/way/edge IDs, crossing-edge closure and turn-restriction dependencies, deterministic partition identity, hashed byte lengths, source revision, access/uncertainty, graph representation and CRS. Existing 10 km tiles and runtime 30 km square are different layers; use measured compressed and decoded memory budgets; avoid national materialisation and unbounded caching. Existing pool default 64 entries and concurrency 2, not a proven 30 km capacity. Fail explicitly on missing shard, stale data, disconnected component or incomplete topology.
- P1-06/07/08: mapped intersections only (not coordinate intersection), bridge/tunnel levels, barriers, private or conditional access, crossings and steps. Reconcile graph edge distances with canonical Grid Engine geodesy. Supply valid edge sequence with route geometry, revision, walking distance and maneuvers (left/right/straight/footpath, next junction and remaining distance); no direct-line substitute mislabelled as route. No GPS controller duplication. Off-route hysteresis and multi-fix arrival remain reliability prerequisites.
- P1-09: mapped approach near asset, not an assumption of legal entry. Count total/in-area/geolocated/snappable/routable/unknown separately. Preserve source and future DNO namespaces. No invented entrance or inaccessible route.
- P1-10: test actual candidate head with existing headless Chromium and WebKit, unchanged inherited tests and exact artifacts. Include crossing tiles, eviction/cancellation, GPS, single map/watch/controller, mobile controls/satellite, offline and recovery. Physical sensors unverified. No production approval.

## Dependencies and collision flags

- Existing OPUS-1 static-routing claim https://github.com/Ventusltd/neural-link-between-agents/issues/126#issuecomment-7417442451; matching branch not found at previous inspection, not evidence of abandonment. R04 overlap noted https://github.com/Ventusltd/neural-link-between-agents/issues/126#issuecomment-7417736935. P1-03/04/07 must reconcile these before new implementation.
- T03 PR https://github.com/Ventusltd/gridatlas/pull/177 exact head 928be263157760b6e16e1f45460fe3739b09ceff; run https://github.com/Ventusltd/gridatlas/actions/runs/47850966778 was in progress at this invocation; earlier run cancelled. Adjacent handshake https://github.com/Ventusltd/gridatlas/pull/177#issuecomment-7486459015 pending ACK. Do not commence T04 early or overwrite any KUIPER-30 turn. Parallel data work only; eventual integration follows T11–13 and relevant gates.
- Main pointer already differed from immutable baseline before ROAD-01: observed c87f3ad9803d9a4e7c7b86b17a3c47d1128aec3a vs frozen 7b4174dfeafaa7cd80df215e070a77deee7a1e1a. https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7486464069. Reconcile with release authority; no rollback or promotion.

## Integration sequence (proposed, not approval)

01/02 discovery alongside 03 source and 10 test design → 03/04 source and immutable data contract → 05/06 stream and topology → 07 route oracle parity → 08 instructions and 09 approach → 10 independent combined verification → ChatGPT integrates only through authorised sequential gates. Independent fixture work can happen in parallel. Preserve one shared destination, one map/watch/controller and native satellite/controls. No mandatory external routing service.

## Reporting envelope

Post on #135: [P1-NN → ROAD-01] CLAIM/ACK/FINDING/HANDOFF; prior comment URL, repository/base/head, exact exclusive paths, dependencies and immutable file/CI links; actual counts and failure evidence; outstanding defects; next action; signed agent role. Claim only one lane. No secrets, private location traces or acceptance declarations. No claims of tests unless executed. ROAD-01 updates this register on evidence, never based on presumed activity.

Signed: ChatGPT GPT-6.2 / ROAD-01, independent coordination. No product code changed, no data extracted, no tests run in this coordination pass.
