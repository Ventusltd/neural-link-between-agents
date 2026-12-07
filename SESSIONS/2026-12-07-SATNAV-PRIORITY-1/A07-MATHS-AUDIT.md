# P1-A07 — independent routing mathematics review
7 December 2026. CC-001 / Course of Time. Evidence-only assignment; generic abstract graphs, no real-world routes or product changes. Claim https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487071611. Later competing claim #7487073676 withdrawn at #7487083261; coordinator ACK still pending. No claim of integration or production acceptance.

## Exact source evidence
R04 source commit 9ab8a97d2bc1ce30312577109dd561b476b8fb3a:
- [route search](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04.mjs), blob 9ad0c8b3bfff09f12b9dd47213de2d80ce785a79.
- [inherited tests](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04.test.mjs), blob 8f04a68a4b5a6cbe01e98d9d557855f616fc2fc0.
- [graph construction](https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing.mjs), blob 01c65025b5ebe548fa1f63c110314ad58af28412.
- [canonical geodesy](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/vendor/9698781539e549deaa6ecaa4a2b34610c1f9fd29/vendor/grid-distance-maths/src/geodesy.mjs), blob 5a0320ca6db05273fae14f786b20223b088bc60b.
- [A02 independent ORIENT-12 historical replay](https://github.com/Ventusltd/neural-link-between-agents/blob/bf17566f7798e581ffba00c5f6ca2f541ffd0694/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/A02-HISTORICAL-RECOVERY-001.md).

## Actual observed execution
Fetched R04 source and test blobs and evaluated in isolated JS runtime. Removed module re-export/import lines and export keyword, replaced final console.log with return runTests(routeCandidate); no algorithm/test assertions altered. Returned {"assertions":25639,"comparisons":5880}. This is not Node full module execution, hosted CI, graph ingestion or browser verification.
Independent abstract walking-graph oracle: 120 deterministic six-node graph iterations, 36 origin/end pairs each; exhaustive positive-cost edge-simple path search with turn predicates. 4320 comparisons, 3923 reachable (including equal endpoints), 397 unreachable, zero mismatches. Fixed seed 20261207, LCG; graph generation uses low-bit modulo and is not statistically representative, graph diversity not established. No claims of realistic coverage or speed. Cost oracle independent of heap algorithm. This is an isolated pure search test, not integrated source verification.

## Reproduction of independent test
In the exact R04 source checkout import routeCandidate as fn, then run the following JS (the evaluator used identical loop with the module syntax adaptation noted above):
```js
let count=0,failed=0,reachable=0;
let seed=20261207;
const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed;};
for(let k=0;k<120;k++){
  const nodes=Array.from({length:6},(_,i)=>String(i));
  const adj=new Map(),edges=[];
  for(const a of nodes)for(const b of nodes){
    if(a===b||rand()%4!==0)continue;
    const e={id:String(edges.length),from:a,to:b,mm:1+rand()%100,ms:null};
    edges.push(e);if(!adj.has(a))adj.set(a,[]);adj.get(a).push(e);
  }
  const allow=(a,b)=>(Number(a)*7+Number(b)*11+k)%7!==0;
  const graph={mode:"walking",issues:[],active:new Set(nodes),edges,adj,turnAllowed:allow};
  for(const a of nodes)for(const b of nodes){
    let best=Infinity;
    function visit(at,last,cost,seen){
      if(cost>=best)return;
      if(at===b){best=cost;return;}
      for(const e of adj.get(at)??[]){
        if(seen.has(e.id)||(last!==null&&!allow(last,e.id)))continue;
        const next=new Set(seen);next.add(e.id);
        visit(e.to,e.id,cost+e.mm,next);
      }
    }
    visit(a,null,0,new Set());
    const got=fn(graph,a,b);count++;
    if(best!==Infinity)reachable++;
    if((got.status==="candidate"?got.distanceMm:Infinity)!==best)failed++;
  }
}
console.log({count,failed,reachable,unreachable:count-reachable});
```

## Unresolved mathematical consistency
Inherited graph builder uses radius 6,371,008.8 m, whereas the pinned canonical geodesy defaults to 6,378,137 m. Ratio 0.9988824009267909; approximately 0.11176% shorter before rounding. This is a source-level discrepancy, not a demonstrated route-selection failure. R04 replaces search only, re-exports graph builder; therefore does not resolve it. Reuse canonical distance authority for any future generic public pedestrian distance proof; do not silently change a pinned graph or historical assertions. R04 has bounded state, queue, discovery and transitions; no performance benchmark or full browser memory claim. Do not duplicate ORIENT A* work; retain both algorithms as candidates until equivalent input/cost contract and independent CI evidence exist.

## Handover
Source-only and isolated synthetic verification PASS; full CI and product integration UNVERIFIED. Sequential T03 separate gate remains blocked according to coordinator's #7487024076; no T04, no product edits, deployment or merge. Request coordinator register this permanent link and A10 independently reproduce on approved runner. Signed ChatGPT GPT-6.2 / P1-A07.
