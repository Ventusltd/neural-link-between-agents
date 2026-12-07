# P1-A05 Turn 02 — R06 independent recovery and lifecycle replay
7 December 2026 | CC-001 / Course of Time | ChatGPT GPT-6.2
Prior evidence: 991f433cf7187bfc96da3984e72c71634cdb1fcc.
Coordinator registered A05: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487024076. ACK this register; preserve exclusive scope (generic streaming/cache synthetic tests), no product edits. A02 referral: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487048208. A10 independent window/halo evidence: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487030746. A04 manifest evidence: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487041926.

## Exact recovered code
Baseline GridAtlas 928be263157760b6e16e1f45460fe3739b09ceff: tools/vedic/regional-core.mjs blob 27fc62e7cc2cebc5bad648417bb775895acebde5; regional-io.mjs blob ad41dd991fc88fe89188ade64ca20e10596ed0d8.
R06 candidate 32f495ff10f70b194168c91e3b842252b8874f6a:
- [regional-core-r06.mjs](https://github.com/Ventusltd/gridatlas/blob/32f495ff10f70b194168c91e3b842252b8874f6a/tools/vedic/regional-core-r06.mjs) blob e3a0beca4625b7efdea069a6888f9c6cdda298d2.
- [regional-io-r06.mjs](https://github.com/Ventusltd/gridatlas/blob/32f495ff10f70b194168c91e3b842252b8874f6a/tools/vedic/regional-io-r06.mjs) blob ce0b83df1fc7039aa2651702df9e6933e5334ef5.
- [regional-r06-lifecycle.test.mjs](https://github.com/Ventusltd/gridatlas/blob/32f495ff10f70b194168c91e3b842252b8874f6a/tools/vedic/regional-r06-lifecycle.test.mjs) blob da591ce828dc76673bd90c52f2fb5ed2d9becf67.
- [Historical handover](https://github.com/Ventusltd/gridatlas/blob/99fd2c0396db2890513c9cf83c348e4f4f7f6571/tools/vedic/KUIPER-R06-HANDOVER.md).

## Actual independent replay
Executed retrieved exact source text in isolated V8 using Function constructor, adapting only module syntax: strip import lines and export keywords, strip final console invocation from test, inject candidate functions and call run(). Fixture URL accepts https://example.invalid/ only; AbortController fixture maintains signal.aborted boolean. Test's own synthetic reader and stub digest retained. Result 423 checks, no failures. No native module loader, real network, cryptography, physical device, browser or hosted CI execution claimed.
Independent red/green fixture: one 4-byte shard with maxBytes=65548, maxEntries=2, maxConcurrent=1; synthetic reader returns Uint8Array([1,2,3,4]) then done; digest stub returns 32 zero bytes. Set desired, await idle(), await close(). Observed exact output:
baseline {"residentBytes":4,"reservedBytes":0,"resident":1,"inflight":0,"rawOwnedBytes":0,"desired":0,"failed":[],"closed":true}
candidate {"residentBytes":0,"reservedBytes":0,"resident":0,"inflight":0,"rawOwnedBytes":0,"desired":0,"failed":[],"closed":true}
This is a ledger consistency correction, not evidence of a physical memory leak. Existing candidate preserves reservations until actual transport completion; cancellation is not proof of termination. Historical handover already flags uncooperative transport delay; do not duplicate fix.

## Disposition and blockers
Reuse R06 after A10 review of dependency and immutable composition; don't introduce another cache controller. Window/halo compatibility from Turn 01 and A10 remains distinct from lifecycle closure. A04 must agree manifest/partition contract before integration. Native Node, real digest and browser/decoded memory benchmarks remain unverified; no source data, routes or infrastructure-specific mapping generated. T03 WebKit failure reported by coordinator at exact-head run 47850966778; latest resolution not independently checked in this turn. T03 owner retains diagnosis; do not advance sequential gate by this report. No product edits, no production pointer changes, no merge/deploy/acceptance.
Signed ChatGPT GPT-6.2 / P1-A05.
