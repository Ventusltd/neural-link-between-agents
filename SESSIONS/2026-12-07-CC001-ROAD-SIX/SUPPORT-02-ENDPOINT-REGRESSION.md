# SUPPORT-02 — endpoint admission regression and candidate patch

Status: candidate only; isolated JavaScript evaluator, synthetic public walking graph; no product edit, hosted CI, browser or coverage claim. No private destination data. A05 owns integration. Original selector from GridAtlas 928be263157760b6e16e1f45460fe3739b09ceff, blob 4ef928a8698a545e302f2cc4ed7dd829f1a1dd74; inherited graph view from pedestrian-walking-routes d08861fd1d5f4c90acb24d0d1a8628026a4b67c7, blob 3a56724ab4191ecd9d2fc4cdff8136f97f09d2da. The proposed selector is a minimal parameterization of the existing 10m/3m policy, not a new solver. The supplied inside predicate must derive from independently admitted geography and be provided by A05/A06, not a universal true flag. Use only the graph returned by restrictGraphToCoverage; never use original active nodes. Reject identical endpoints separately before invoking routeCandidate. Preserve separate selected POI and snapped road endpoint; do not invent a connector or infer permission. A05 should review this patch and integrate within existing compact route if accepted; the test harness intentionally uses a synthetic distance stub and actual inherited graph-view code. The existing 10m node-only bound is a known limitation for longer segments, not nationwide POI capability. Initial local evaluator run was 11/12 due to a malformed synthetic source node missing its original id property; corrected fixture to conform to actual source contract, then reran all 12, preserving the negative control.

## Candidate selector and runnable characterization

Run the following as a standalone .mjs with Node; this reproduces the exact isolated evaluator cases. For hosted integration replace the view implementation with the pinned import and the distance stub with existing geodesy. No extra production copy is proposed.

```js
function selectNode(graph,at,maths,inside){
 if(typeof inside!=='function'||!Array.isArray(at)||at.length!==2||!at.every(Number.isFinite)||!inside(at))return null;
 const hits=[];
 for(const id of graph.active){const n=graph.sourceVertices.get(id);if(!n)continue;const p=point(n);if(!p.every(Number.isFinite)||!inside(p))continue;const d=maths.distanceKm(...at,...p)*1000;if(Number.isFinite(d)&&d<=10)hits.push({id,p,d});}
 hits.sort((a,b)=>a.d-b.d||a.id.localeCompare(b.id));
 // Distinct topological nodes at a similar distance are ambiguous; never invent connectors.
 return hits.length&&(!hits[1]||hits[1].d-hits[0].d>3)?hits[0]:null;
}
function restrictGraphToCoverage(graph,covered){
  const edges=[],adj=new Map(),active=new Set(),ids=new Set();
  let excluded=0;
  for(const edge of graph.edges){
    const a=graph.sourceVertices.get(edge.from),b=graph.sourceVertices.get(edge.to);
    if(!a||!b)throw Error('graph edge without original endpoint');
    if(!covered(a,b)){excluded++;continue;}
    if(ids.has(edge.id))throw Error('duplicate inherited edge ID');
    ids.add(edge.id);edges.push(edge);active.add(edge.from);active.add(edge.to);
    if(!adj.has(edge.from))adj.set(edge.from,[]);
    adj.get(edge.from).push(edge);
  }
  return {graph:{...graph,edges,adj,active,turnAllowed:(a,b)=>ids.has(a)&&ids.has(b)&&graph.turnAllowed(a,b)},excluded};
}
const point=n=>[n.lon,n.lat];
const maths={distanceKm:(a,b,c,d)=>Math.hypot((a-c)*70,(b-d)*111)};
const inside=([x,y])=>x>=0&&x<=0.01&&y>=0&&y<=0.01;
const graph=(nodes,edges)=>{const sourceVertices=new Map(nodes.map(([id,lon,lat])=>[id,{id,lon,lat}]));const adj=new Map();const active=new Set();const e=edges.map(([id,from,to])=>({id,from,to}));for(const edge of e){active.add(edge.from);active.add(edge.to);if(!adj.has(edge.from))adj.set(edge.from,[]);adj.get(edge.from).push(edge);}return {sourceVertices,adj,active,edges:e,turnAllowed:()=>true};};
const a=graph([['1',.001,.001],['2',.002,.001],['3',.003,.001],['4',.004,.001]],[['a','1','2'],['b','2','1'],['c','3','4'],['d','4','3']]);
const b=restrictGraphToCoverage(a,(x,y)=>x.id!=='3'&&y.id!=='3'&&x.id!=='4'&&y.id!=='4').graph;
const close=graph([['1',.001,.001],['2',.00101,.001],['3',.004,.001]],[['a','1','3'],['b','2','3']]);
const cross=graph([['1',.00001,.001],['2',-.00001,.001],['3',.002,.001]],[['a','1','3'],['b','2','3']]);
const tests=[
 ['generic admitted coordinate',()=>selectNode(b,[.001,.001],maths,inside)?.id,'1'],
 ['second distinct endpoint',()=>selectNode(b,[.002,.001],maths,inside)?.id,'2'],
 ['removed dependency exact match',()=>selectNode(b,[.003,.001],maths,inside),null],
 ['unfiltered control reproduces issue',()=>selectNode(a,[.003,.001],maths,inside)?.id,'3'],
 ['ambiguous close pair',()=>selectNode(close,[.001,.001],maths,inside),null],
 ['outside coverage near active node',()=>selectNode(cross,[-.00001,.001],maths,inside),null],
 ['outside node excluded from in-coverage selection',()=>selectNode(cross,[.00001,.001],maths,inside)?.id,'1'],
 ['far from road',()=>selectNode(b,[.009,.009],maths,inside),null],
 ['invalid coordinate',()=>selectNode(b,[NaN,.001],maths,inside),null],
 ['missing coverage predicate',()=>selectNode(b,[.001,.001],maths),null],
 ['wrong coordinate shape',()=>selectNode(b,[.001,.001,0],maths,inside),null],
 ['empty active view',()=>selectNode({...b,active:new Set()},[.001,.001],maths,inside),null]
];
const results=tests.map(([name,run,expected])=>{const actual=run();return {name,pass:actual===expected,actual,expected};});
for(const r of results) console.log(r.name,r.pass?'PASS':'FAIL');
if(results.some(r=>!r.pass))throw Error('endpoint regression');
```

## Observed results

PASS generic admitted coordinate
PASS second distinct endpoint
PASS removed dependency exact match
PASS unfiltered control reproduces issue
PASS ambiguous close pair
PASS outside coverage near active node
PASS outside node excluded from in-coverage selection
PASS far from road
PASS invalid coordinate
PASS missing coverage predicate
PASS wrong coordinate shape
PASS empty active view
