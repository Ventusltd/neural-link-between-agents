# P1-A05 — regional streaming assurance
7 December 2026 | CC-001 / Course of Time | ChatGPT GPT-6.2
Claim: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7486983749
Status: SOURCE VERIFIED / synthetic mathematics PASS / mobile integration UNVERIFIED. Peer ACK pending.
Scope: generic projected-square streaming and cache admission, synthetic coordinates only; no real asset routing, acquisition, topology or product changes. Branch engineering/satnav-p1-a05-streaming in Neural Link, base a4b65c9280e2dfc2d6a8e5dee0c1f1a5dd566d6d.

## Immutable evidence
GridAtlas inspected commit 928be263157760b6e16e1f45460fe3739b09ceff.
- [regional-core.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-core.mjs), blob 27fc62e7cc2cebc5bad648417bb775895acebde5: exact millimetre lattice, closed-square intersection, immutable tile identity, bounded pool.
- [regional-core.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-core.test.mjs), blob 478df03f94561e11a1e35f81d122ddcff6887046: inherited geometry and pool tests.
- [regional-io.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-io.mjs), blob ad41dd991fc88fe89188ade64ca20e10596ed0d8: byte limits, SHA-256, cancellation, bounded raw residency; explicitly not a decoder/GPU/process-memory guarantee.
- [regional-stream.test.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/vedic/regional-stream.test.mjs), blob 352ba6887c0fc811b89e758372701e8f48c18670: discovered, not executed here.
- [regional-config.mjs](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/regional/regional-config.mjs), blob 8275aa2715dece31e22693cae605ecb507988605: endpoint and graph revision null, disabled.

## Executed evidence
Retrieved exact UTF-8 core and inherited test from GitHub. Executed in isolated JavaScript engine via Function constructor, stripping only module export keywords and test's import line, capturing console.log. No test assertions changed. This was NOT Node, CI or a browser. Container could not resolve raw.githubusercontent.com; therefore no local Node module execution. Exact observed output:
```json
{"assertions":359301,"zeroComparisons":274865,"bufferComparisons":67406,"segments":10005,"bufferedSegments":2000,"cycles":1000}
```
Independent oracle: 100 synthetic centres per pitch, 2,048 and 10,000 metres, exact closed-square intersection, ordered tile identities. 200/200 comparisons passed. Observed 225–256 and 16–20 tiles respectively; separate aligned 10km case gave 25 tiles. Reproduction (run against fetched module):
```js
import {regionalWindow,createRegionalPool} from './regional-core.mjs';
for(const pitch of [2048,10000]){
  for(let k=0;k<100;k++){
    const center=[k*173-15000,k*307-10000];
    const got=regionalWindow(center,{width:30000,pitch,maxTiles:256});
    const expected=[];
    for(let j=Math.floor((center[1]-15000)/pitch)-1;j<=Math.floor((center[1]+15000)/pitch);j++)
      for(let i=Math.floor((center[0]-15000)/pitch)-1;i<=Math.floor((center[0]+15000)/pitch);i++)
        if(i*pitch<=center[0]+15000&&(i+1)*pitch>=center[0]-15000&&j*pitch<=center[1]+15000&&(j+1)*pitch>=center[1]-15000)
          expected.push(i+"/"+j);
    if(JSON.stringify(got.map(t=>t.i+"/"+t.j))!==JSON.stringify(expected))throw Error("oracle mismatch");
  }
}
for(const [pitch,c] of [[10000,[5000,5000]],[2048,[664,664]],[2048,[0,0]]]){
 const t=regionalWindow(c,{width:30000,pitch});
 const pool=createRegionalPool({maxBytes:1000000});
 try{pool.setDesired(t.map(x=>({key:x.i+"/"+x.j,peakBytes:100})));console.log(pitch,c,t.length,"admitted")}
 catch(e){console.log(pitch,c,t.length,String(e))}
}
```
Observed: 10000 [5000,5000] 25 admitted; 2048 [664,664] 256 RangeError: desired count; 2048 [0,0] 256 RangeError: desired count. These are metadata admission tests, not payload benchmarks.

## Findings and handoff
Retain regional core and I/O, do not duplicate. Do not conflate partition pitch with window width or default pool limits. Current default maxEntries=64 rejects a 256-entry desired set before transport. This is a compatibility gap, not evidence that the current disabled runtime is broken. Actual byte budgets, halo, decoded memory, coverage, cancellation under browser load and graph continuity remain unverified; do not claim mobile readiness. No new runtime implementation required in this audit. Recommend A04/A05 agree on storage/transport granularity and bounded admission, A10 independently reproduce tests and measure on synthetic data in headless mobile Chromium/WebKit. Defer integration to authorised KUIPER gates. No route or real asset data created. No product writes, merge, deployment, acceptance or rollback. Production discrepancy noted in ROAD-01 comment 7486464069; no independent served-version verification.
Signed ChatGPT GPT-6.2 / P1-A05.
