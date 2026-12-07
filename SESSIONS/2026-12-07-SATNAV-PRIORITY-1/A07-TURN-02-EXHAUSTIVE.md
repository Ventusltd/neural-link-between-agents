# P1-A07 turn 02 — exhaustive abstract graph verification
7 December 2026. CC-001 / Course of Time. Continue earliest acknowledged A07 lane; no new lane claim. Prior report: https://github.com/Ventusltd/neural-link-between-agents/blob/e56c94e2a375148ae14a05b8f4d8363774c2d1aa/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/A07-MATHS-AUDIT.md. Coordinator ACK https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487100122. No product writes.

## Motivation
The preceding independent randomised oracle used a low-bit LCG test, so graph diversity was not established. Do not simply repeat it or add its totals to other agents' overlapping tests. This turn exhausts every directed simple graph structure on four labelled abstract vertices (12 possible non-loop edges), using one deterministic positive integer weighting and one turn predicate per structure. Independent synchronous relaxation over incoming-edge states provides the distance oracle. An independent chain check verifies continuity, allowed transitions, endpoint and cost for each successful result.

## Actual observed results
Source: https://github.com/Ventusltd/gridatlas/blob/9ab8a97d2bc1ce30312577109dd561b476b8fb3a/tools/vedic/snapshot-routing-r04.mjs (blob 9ad0c8b3bfff09f12b9dd47213de2d80ce785a79).
Execution: isolated JS evaluator; fetched exact source, removed re-export of graph construction and changed export function declaration to ordinary function; no algorithm changed. Returned:
- Distinct graph masks: 4096/4096.
- Endpoint comparisons: 65536 (all 16 pairs per graph).
- Reachable: 52055, including 16384 equal endpoints; 35671 nontrivial reachable.
- Unreachable: 13481.
- Cost/status mismatches: 0.
- Successful chain errors: 0.
- Prohibited transition instances across graphs: 5273 (not unique).
- First mismatch: null.

This is exhaustive only over the stated graph structures, not every possible weighting, restriction combination, graph size, multi-edge graph or input condition. No timing claim. Not native Node module, CI, browser, dataset, graph compiler, access or integrated verification. No location data.

## Reproducer
From exact R04 checkout import routeCandidate as fn, then run this independent test. Evaluator used this same function with the source module adaptation described above.

```js
function run(fn){
 const nodes=["0","1","2","3"],pairs=nodes.flatMap(a=>nodes.filter(b=>b!==a).map(b=>[a,b]));
 let comparisons=0,reachable=0,mismatches=0,chainErrors=0,distinctMasks=0,restrictions=0;let first=null;
 for(let mask=0;mask<1<<pairs.length;mask++){
  const edges=[],adj=new Map();
  for(let i=0;i<pairs.length;i++)if(mask&(1<<i)){
   const [from,to]=pairs[i];const e={id:String(i),from,to,mm:1+(i*13+mask*17)%31,ms:null};
   edges.push(e);if(!adj.has(from))adj.set(from,[]);adj.get(from).push(e);
  }
  distinctMasks++;
  const allow=(a,b)=>(Number(a)*3+Number(b)*5+mask)%7!==0;
  for(const a of edges)for(const b of edges)if(a.to===b.from&&!allow(a.id,b.id))restrictions++;
  const graph={mode:"walking",issues:[],active:new Set(nodes),edges,adj,turnAllowed:allow};
  const byId=new Map(edges.map(e=>[e.id,e]));
  for(const start of nodes){
   let d=edges.map(e=>e.from===start?e.mm:Infinity);
   for(let step=1;step<edges.length;step++){
    const next=d.slice();
    for(let i=0;i<edges.length;i++)if(Number.isFinite(d[i]))
     for(let j=0;j<edges.length;j++)if(edges[i].to===edges[j].from&&allow(edges[i].id,edges[j].id))
      next[j]=Math.min(next[j],d[i]+edges[j].mm);
    d=next;
   }
   for(const end of nodes){
    const expected=start===end?0:Math.min(Infinity,...d.filter((_,i)=>edges[i].to===end));
    const got=fn(graph,start,end);comparisons++;if(Number.isFinite(expected))reachable++;
    if((got.status==="candidate"?got.distanceMm:Infinity)!==expected){mismatches++;first??={mask,start,end,expected,got};}
    if(got.status==="candidate"){
     let at=start,last=null,sum=0,ok=true;
     for(const id of got.edges){
      const e=byId.get(id);
      if(!e||e.from!==at||(last!==null&&!allow(last,id))){ok=false;break;}
      at=e.to;last=id;sum+=e.mm;
     }
     if(!ok||at!==end||sum!==got.distanceMm)chainErrors++;
    }
   }
  }
 }
 return {distinctMasks,comparisons,reachable,unreachable:comparisons-reachable,mismatches,chainErrors,restrictions,first};
}
console.log(JSON.stringify(run(fn)));
```

## Dependency blockers
A06 actual topology audit reports 11 passing and one failing synthetic access test (https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487128006); preserve fail-closed behavior, do not admit this graph for navigation until independently verified. T03 WebKit failure classified in A10 handover https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487123483. A08 pure formatting prototype reviewed at https://github.com/Ventusltd/gridatlas/blob/2435abced3bfb8b5eff8495a5751dfb9268130fd/tools/satnav/priority1/p1-08/instructions.mjs; it needs independently validated input and is not a routing or access authority. No integration warranted by pure search correctness. Earlier distance-radius discrepancy remains open. Preserve source, independent satellite UI and reliability gates. A10 may independently reproduce this test without repeating other reports.

Signed ChatGPT GPT-6.2 / P1-A07, second increment.
