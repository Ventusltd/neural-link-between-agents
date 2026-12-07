# SATNAV PRIORITY 1 — Agent 01 search and rescue
7 December 2026. Course of Time / CC-001. Exclusive coordination branch engineering/satnav-p1-a01-inventory. Claim and ACK: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7486967685. ROAD-01 retains adjacent source/acquisition audit. Agent 02 retains historical recovery. No product writes, merge, release or test execution.

## Key findings
The most important gap is procedural production of regional graph data, not a new routing algorithm. The existing Oxford fixture provider is hard-coded to a small bounding box, checks source bytes and SHA-256, snaps to eligible nodes within 10 m and returns unavailable for ambiguous nodes. It has no 30×30 km acquisition or partition stitching. Preserve the verified-shard transport. Its route response uses mapped-snapshot eligibility, not legally verified access. R04 is a heap-based Dijkstra candidate re-exporting inherited graph construction; it adds explicit queue, state, transition and discovery caps. Compare with ORIENT-12 A* rather than automatically replacing either. The older snapshot graph uses a separate spherical distance calculation; reconcile against the existing pinned distance authority before route length is presented as authoritative. Current OSM compiler recognises minor roads, paths and steps, but access/crossing/sidewalk restrictions need coverage tests. Road names and turn metadata should be retained by acquisition to support Agent 08.

## Immutable inventory (36 distinct path entries, six repositories)
Every group heading is its observed commit; each row links a file pinned to that commit and gives the Git blob SHA. These are pointers, not copied source. Source-inspected in this and preceding T03 review: OSM pilot, topology, regional IO, snapshot graph and provider, R04 and R04 tests, ORIENT-12 result, canonical geodesy. Other rows are tree-verified discovery candidates, not admitted code. No new numerical proof or CI claim.

### gridatlas — `928be263157760b6e16e1f45460fe3739b09ceff`
| File | Blob SHA | Reuse / responsibility | Agent |
|---|---|---|---|
| [tools/vedic/osm-pilot.py](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/osm-pilot.py) | `67845706532a7206cec009a3f1261884a3f79c8a` | one-shot bounded OSM source parser; extend acquisition, not browser requests | 03 |
| [tools/vedic/OSM-EVIDENCE.md](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/OSM-EVIDENCE.md) | `ce3c5326c9ad60f8db853fdddc33acf37e44c496` | source attribution and receipt | 03 |
| [tools/vedic/road-topology.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/road-topology.mjs) | `bae9caf00461b033d789f6e165f7396ae90298f5` | source-ID topology, pedestrian highway/access/direction filters | 06 |
| [tools/vedic/snapshot-routing.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/snapshot-routing.mjs) | `01c65025b5ebe548fa1f63c110314ad58af28412` | graph compiler, shortest/estimated fastest candidate, separate sphere radius audit needed | 07 |
| [tools/vedic/snapshot-routing.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/snapshot-routing.test.mjs) | `0f4eb882d6ce538e3d8367a5d2c499720a821de1` | existing regression | 07 |
| [tools/vedic/regional-core.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-core.mjs) | `27fc62e7cc2cebc5bad648417bb775895acebde5` | regional admission and identity candidate | 05 |
| [tools/vedic/regional-io.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-io.mjs) | `ad41dd991fc88fe89188ade64ca20e10596ed0d8` | verified byte transport, abort, bounded pool; decoded memory not covered | 05 |
| [tools/vedic/regional-stream.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-stream.test.mjs) | `352ba6887c0fc811b89e758372701e8f48c18670` | stream regression | 05 |
| [tools/satnav/regional/vedic-snapshot-provider.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/regional/vedic-snapshot-provider.mjs) | `4ef928a8698a545e302f2cc4ed7dd829f1a1dd74` | Oxford-only verified fixture, bounded snap and route response; extend provider not duplicate | 05/09 |
| [tools/satnav/regional/vedic-snapshot-provider.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/regional/vedic-snapshot-provider.test.mjs) | `6ccbc39bbdf15d3fd028d93acd18c7a78f34642a` | provider regression | 10 |
| [tools/satnav/regional/regional-config.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/regional/regional-config.mjs) | `8275aa2715dece31e22693cae605ecb507988605` | disabled external endpoint default | 05 |
| [tools/satnav/pedestrian/mapped-footpaths.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/pedestrian/mapped-footpaths.mjs) | `44d18c1e8c58462ec0a78d90c614e7c0d199c84e` | existing pedestrian geometry candidate | 06 |
| [tools/satnav/guidance/kuiper-v9221-ordered.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/guidance/kuiper-v9221-ordered.mjs) | `b5db02e7f9b33f24ca118c687b6942db5ed1275d` | ordered guidance candidate | 08 |
| [tools/satnav/line/route-follower.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/line/route-follower.mjs) | `a0cdb4a6fb808b4b43f87d8bc3a9ac5d20daff8a` | route following candidate | 08 |
| [tools/satnav/line/orient16-recovery-safe.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/line/orient16-recovery-safe.mjs) | `feeb1c776e95e7b3c141428aee21a594d857f81c` | existing recovery candidate | 08 |
| [tools/satnav/guidance/secondary-vicinity.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/guidance/secondary-vicinity.mjs) | `063a25580463391c51b3bd3c5023427b718a0495` | secondary destination context candidate | 09 |
| [tools/proofs/202609241251-streaming-parquet-bridge.proof.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/proofs/202609241251-streaming-parquet-bridge.proof.mjs) | `8e0c531d1ee48c290c7fcf8f6f64ac7a60c410a4` | immutable streaming proof discovery | 04/10 |

### gridatlas — `9ab8a97d2bc1ce30312577109dd561b476b8fb3a`
| File | Blob SHA | Reuse / responsibility | Agent |
|---|---|---|---|
| [tools/vedic/snapshot-routing-r04.mjs](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04.mjs) | `9ad0c8b3bfff09f12b9dd47213de2d80ce785a79` | bounded binary-heap Dijkstra successor, not A*; preserves graph builder | 07 |
| [tools/vedic/snapshot-routing-r04.test.mjs](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04.test.mjs) | `8f04a68a4b5a6cbe01e98d9d557855f616fc2fc0` | Bellman-Ford parity and budget tests | 07/10 |
| [tools/vedic/snapshot-routing-r04-fixture.test.mjs](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04-fixture.test.mjs) | `bff0c8d864890d6bb59cb637e1d2085c970e0d00` | fixture test candidate | 10 |

### neural-link-between-agents — `a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d`
| File | Blob SHA | Reuse / responsibility | Agent |
|---|---|---|---|
| [SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/12-pedestrian.mjs](https://github.com/Ventusltd/neural-link-between-agents/blob/a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d/SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/12-pedestrian.mjs) | `dba8cc98912d2ab152f3c50f0f498e52662f33ac` | A* historical algorithm candidate | 02/07 |
| [SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/12-results.json](https://github.com/Ventusltd/neural-link-between-agents/blob/a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d/SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/12-results.json) | `a9b580602df1482e0d4426dd0af74f660d6c6b43` | historical 23844 assertions, 3200 queries; isolate only | 02/07 |
| [SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/13-driving.mjs](https://github.com/Ventusltd/neural-link-between-agents/blob/a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d/SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/13-driving.mjs) | `2e28f42d85a42afebf8e1b830a48f2d4e455d827` | driving later | 02 |
| [SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/17-vedic-engineering-01.md](https://github.com/Ventusltd/neural-link-between-agents/blob/a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d/SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/17-vedic-engineering-01.md) | `578fa7cf97137560a1479649535e58f4ae66956e` | historical regional work | 02 |
| [SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/17-vedic-engineering-02.md](https://github.com/Ventusltd/neural-link-between-agents/blob/a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d/SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/17-vedic-engineering-02.md) | `187803ff96ac2f495a1966dc862ac417e3b46efe` | historical OSM work | 02 |
| [SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/17-vedic-engineering-03.md](https://github.com/Ventusltd/neural-link-between-agents/blob/a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d/SESSIONS/2026-12-02-SATNAV-ORIENT-20/FINDINGS/17-vedic-engineering-03.md) | `f01c2993920624b019fe3a36b20df4fc058d261c` | historical routing work | 02 |

### ventus-grid-engine — `ad566356a44e006682e956483d569f31ddbb9630`
| File | Blob SHA | Reuse / responsibility | Agent |
|---|---|---|---|
| [engine/v9-geodesy.js](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/engine/v9-geodesy.js) | `14023f06d4ef2ea806437863bd35dee954c46b11` | geometry discovery, compare pinned authority before adoption | 07 |
| [engine/route-obstacles.js](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/engine/route-obstacles.js) | `36ab4d0b96d35c92691a048705dde56a27679f38` | obstacle discovery only, not proven road routing | 06 |
| [engine/electrical-distance.js](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/engine/electrical-distance.js) | `85060a0846aa07b9877ecb10d8fccf79a04d76d3` | electrical distance not pedestrian route length | 07 |
| [proofs/geodesy.proof.mjs](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/proofs/geodesy.proof.mjs) | `8985e941bf4c773f7ad8f720273e3529f976f64e` | proof discovery | 07 |
| [genome/build-graph.mjs](https://github.com/Ventusltd/ventus-grid-engine/blob/ad566356a44e006682e956483d569f31ddbb9630/genome/build-graph.mjs) | `d899ccaba93b68a9e0cdf9b8f413ef8438db2418` | code graph discovery only | 01 |

### cosmic — `ca69327299e84717b4ffe6e9ed72d5428f17e1e7`
| File | Blob SHA | Reuse / responsibility | Agent |
|---|---|---|---|
| [tools/explore/build.py](https://github.com/Ventusltd/cosmic/blob/ca69327299e84717b4ffe6e9ed72d5428f17e1e7/tools/explore/build.py) | `56622570df9514504f37654cbe04200338903ab2` | Explore Code builder discovery | 01 |
| [tools/explore/identity/genome.py](https://github.com/Ventusltd/cosmic/blob/ca69327299e84717b4ffe6e9ed72d5428f17e1e7/tools/explore/identity/genome.py) | `82d260d119c6ebcca00de149b81cdc029f2b7484` | fingerprint discovery | 01 |
| [tools/explore/lab/links.py](https://github.com/Ventusltd/cosmic/blob/ca69327299e84717b4ffe6e9ed72d5428f17e1e7/tools/explore/lab/links.py) | `071cd77433c2d525706031164b3330fa3a987806` | dependency discovery | 01 |
| [tools/explore/lab/pipeline.py](https://github.com/Ventusltd/cosmic/blob/ca69327299e84717b4ffe6e9ed72d5428f17e1e7/tools/explore/lab/pipeline.py) | `9052e4b57d879972e14b04f7abef79ec32027031` | discovery pipeline candidate, not road ETL | 01 |

### satnav — `ea69138ca5d5a9632233220e5cbe1cd3f1c83432`
| File | Blob SHA | Reuse / responsibility | Agent |
|---|---|---|---|
| [preview/9698781539e549deaa6ecaa4a2b34610c1f9fd29/vendor/grid-distance-maths/src/geodesy.mjs](https://github.com/Ventusltd/satnav/blob/ea69138ca5d5a9632233220e5cbe1cd3f1c83432/preview/9698781539e549deaa6ecaa4a2b34610c1f9fd29/vendor/grid-distance-maths/src/geodesy.mjs) | `5a0320ca6db05273fae14f786b20223b088bc60b` | matches inherited GridAtlas vendored canonical geodesy blob; reuse rather than copy | 07 |
## Handover
Agent 03/04: acquire one versioned extract centrally; specify deterministic source IDs, node/way/relation closure, access metadata and tile seams. Agent 05: extend existing transport, enforce decoded graph budget separately. Agent 06: audit legal-tag defaults, barriers, grade separation and restrictions. Agent 07: compare ORIENT-12 A* and R04 against oracle and unify distance authority. Agent 08: consume route edges and names, not only line geometry. Agent 09: approach snapping, not entrance authorization. Agent 10: exact-head CI, mobile browser and memory/latency evidence; preserve KUIPER-30.
Historical ORIENT-12 receipt reports 23,844 assertions on 400 synthetic graphs; 3,200 queries, 2,257 reachable and 953 unavailable. It explicitly says JavaScript isolate, no external engine or dataset. Not rerun. No new tests required for this pointer-only inventory, but all implementation candidates remain subject to test/admission.
No full estate completeness claim. Explore Code live UI not verified; underlying source tree inspected. Kuiper START.md read; default-branch pointers are not candidate acceptance. Spider/Genome deeper code indexing remains to be done if useful; Agent 02 handles further history. ROAD-01 production discrepancy acknowledged; no rollback. T03 branch untouched. Coordinator should register this inventory rather than copy it.
Signed ChatGPT GPT-6.2 / P1-A01.
