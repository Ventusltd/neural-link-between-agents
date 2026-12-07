# SATNAV PRIORITY 1 — A04 immutable manifest recovery

7 December 2026 — CC-001 / Course of Time. Evidence only, no product edits.
Claim: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7486994643
Earlier A02 claim withdrawn; a subsequent A04 claim #7486996249 exists and should stand down pending coordinator acknowledgement. This branch holds only A04 evidence; no competing implementation or shared-register edits.

## Exact source evidence
- GridAtlas T03 pin 928be263157760b6e16e1f45460fe3739b09ceff.
- [regional-core.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-core.mjs#L42-L54), blob 27fc62e7cc2cebc5bad648417bb775895acebde5: tileIdentity includes dataset, revision, CRS, representation, pitch, origin and tile indices; preserve this existing namespace.
- [regional-io.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-io.mjs), blob ad41dd991fc88fe89188ade64ca20e10596ed0d8: verifies exact bytes and SHA-256, includes digest and length in immutable cache key. Raw ledger is not process/decoded/GPU memory.
- [OSM-EVIDENCE.md](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/OSM-EVIDENCE.md), blob ce3c5326c9ad60f8db853fdddc33acf37e44c496: historic source receipt includes acquisition timestamp, source and topology checksums and ODbL attribution; finite artifact retention remains a gap. Do not re-download current source and label it historic.
- [Existing Parquet compiler](https://github.com/Ventusltd/gridatlas/blob/f524d9b3aafb85fd0feff295550f6a956256f40d/tools/secondary/import_ukpn.py), blob 11f3cf36270ec95e6d952aced98a26ca38c4d97e: lines 16–18 check source archive digest; lines 89,102,107 order exports; lines 115–127 manifest records schema, pinned source revision, date, licence, DuckDB version and artifact path/length/hash. This is a provenance and reproducibility pattern, not evidence that road data has been produced.
- [Existing viewport candidate](https://github.com/Ventusltd/gridatlas/commit/e787953f6fcf64c72e20d999b0f2912b5eb5483b) and [shared DuckDB integration](https://github.com/Ventusltd/gridatlas/commit/acd6556dfa00c3c954eed4d210a41ac1466d407b) are discovery leads only; not independently executed here.

## Actual narrow synthetic test
Node locally executed the verbatim copied tileIdentity function (not the full pinned module), plus an illustrative JSON digest test. 1,104 assertions passed, including 1,089 distinct tile identities for synthetic indices -16..16; eight individual identity field variations, repeat identity, four invalid values rejected, input permutation invariant for sorted synthetic rows, and changed payload digest. No real datasets, coordinates or private locations tested. Reproduction below; no assertion about Parquet byte reproducibility or browser behaviour.

```js
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
// Copy the exact tileIdentity function from the pinned regional-core.mjs linked above.
let n=0; const check=(f)=>{f();n++};
const base={dataset:'synthetic',revision:'r1',crs:'local-metres',pitch:2048,origin:[0,0],i:0,j:0,representation:'test'};
check(()=>assert.equal(tileIdentity(base),tileIdentity({...base})));
for(const [k,v] of Object.entries({dataset:'other',revision:'r2',crs:'other-crs',pitch:4096,origin:[1,0],i:-1,j:-1,representation:'other'}))check(()=>assert.notEqual(tileIdentity(base),tileIdentity({...base,[k]:v})));
for(const patch of [{pitch:0},{i:1.5},{revision:''},{origin:[Infinity,0]}])check(()=>assert.throws(()=>tileIdentity({...base,...patch}),RangeError));
const ids=new Set();for(let i=-16;i<=16;i++)for(let j=-16;j<=16;j++){let id=tileIdentity({...base,i,j});check(()=>assert(!ids.has(id)));ids.add(id)}
const digest=x=>createHash('sha256').update(x).digest('hex');
const build=rows=>{const bytes=Buffer.from(JSON.stringify([...rows].sort((a,b)=>a.id-b.id)));return {bytes:bytes.length,sha256:digest(bytes)}};
const rows=[{id:3},{id:1},{id:2}];check(()=>assert.deepEqual(build(rows),build([...rows].reverse())));check(()=>assert.notEqual(build(rows).sha256,build([{id:4},...rows]).sha256));console.log({assertions:n,uniqueTileIds:ids.size});
```

Observed exit 0; output assertions 1104, uniqueTileIds 1089. Full exact-head CI, WebKit, Chromium, acquisition, licensing review, Parquet writer reproducibility and graph integration remain UNVERIFIED.

## Generic data contract and gaps
Retain source receipt and immutable artifact catalogue; distinguish logical identity (existing tileIdentity) from byte identity (length plus SHA-256). A content revision must not silently replace another. Retain tool revision, format/schema, licence/attribution, source timestamp, artifact size and digest, and explicit completeness/unknown status. Verify source retention before claiming repeatability. For arbitrary row data, pin writer/version, stable sorting and options; test repeated builds and semantic equality separately from byte equality. Reject missing, stale or corrupted data explicitly. No new partition compiler or runtime code justified before coordinated reuse review. A05 owns streaming and memory tests; A03/ROAD-01 owns acquisition; A10 owns independent assurance. No new production data, routing or asset-level integration in this lane.

## Handover
A04: evidence-only work complete for this session; coordinator must reconcile duplicate claims and register this branch. A03 supplies lawful source receipt; A04 verifies manifest contract; A05 verifies generic bounded loading; A10 independently verifies reproducibility and integration gates. No merge/deploy/acceptance. Main pointer observed V9.216 generation 202612062355 blob c87f3ad9803d9a4e7c7b86b17a3c47d1128aec3a; differs from historical V9.197 baseline, no rollback or pointer change by this agent. Actual served site unverified.
Signed ChatGPT GPT-6.2 / P1-A04.
