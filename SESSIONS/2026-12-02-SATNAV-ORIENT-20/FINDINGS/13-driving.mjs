function study(){
const stats={assertions:0,graphs:0,randomQueries:0,named:0,mapped:0,unavailable:0,objectiveDifferences:0,transitionCases:0};const examples=[];
function check(x,m){if(!x)throw Error(m);stats.assertions++}
const vehicle={heightCm:200,weightKg:1800};
const e=(id,a,b,m,sec,extra={})=>({id,a,b,m,sec,access:"public",motor:true,closed:false,maxHeightCm:500,maxWeightKg:10000,...extra});
const legal=(x,v)=>x.access==="public"&&x.motor===true&&x.closed===false&&x.maxHeightCm>=v.heightCm&&x.maxWeightKg>=v.weightKg;
const key=(v,last)=>JSON.stringify([v,last]);
function solve(g,s,t,objective,v=vehicle){
 const fail=reason=>({status:"unavailable",reason});
 if(!["shortest","estimated-fastest"].includes(objective))return fail("objective");
 if(g.fresh!==true||!g.nodes.includes(s)||!g.nodes.includes(t))return fail("graph-or-endpoint");
 if(!Number.isFinite(v.heightCm)||v.heightCm<=0||!Number.isFinite(v.weightKg)||v.weightKg<=0)return fail("vehicle-profile");
 const ids=new Map();for(const x of g.edges){if(ids.has(x.id)||!g.nodes.includes(x.a)||!g.nodes.includes(x.b)||!Number.isSafeInteger(x.m)||x.m<=0||!Number.isFinite(x.maxHeightCm)||!Number.isFinite(x.maxWeightKg))return fail("invalid-graph");ids.set(x.id,x)}
 for(const [a,b] of g.forbid){if(!ids.has(a)||!ids.has(b)||ids.get(a).b!==ids.get(b).a)return fail("invalid-turn")}
 const eligible=g.edges.filter(x=>legal(x,v));if(objective==="estimated-fastest"&&eligible.some(x=>!Number.isSafeInteger(x.sec)||x.sec<=0))return fail("time-cost-unavailable");
 const adj=new Map();for(const x of eligible){if(!adj.has(x.a))adj.set(x.a,[]);adj.get(x.a).push(x)}
 const blocked=new Set(g.forbid.map(x=>JSON.stringify(x)));
 const q=[{node:s,last:null,cost:0,m:0,sec:0,path:[]}],best=new Map([[key(s,null),0]]);
 while(q.length){q.sort((a,b)=>a.cost-b.cost);const z=q.shift();if(z.cost!==best.get(key(z.node,z.last)))continue;if(z.node===t)return {status:"mapped",objective,distanceM:z.m,estimatedSeconds:objective==="estimated-fastest"?z.sec:null,edges:z.path};
 for(const x of adj.get(z.node)||[]){if(blocked.has(JSON.stringify([z.last,x.id])))continue;const cost=z.cost+(objective==="shortest"?x.m:x.sec),k=key(x.b,x.id);if(cost>=(best.get(k)??Infinity))continue;best.set(k,cost);q.push({node:x.b,last:x.id,cost,m:z.m+x.m,sec:z.sec+(x.sec??0),path:[...z.path,x.id]})}}
 return fail("no-mapped-connection");
}
 // Independent Bellman-Ford on edge states, no candidate queue or adjacency.
function oracle(g,s,t,obj,v){const n=g.edges.length,d=Array(n).fill(Infinity);if(s===t)return 0;
 const ok=x=>x.motor===true&&x.closed===false&&x.access==="public"&&v.heightCm<=x.maxHeightCm&&v.weightKg<=x.maxWeightKg;
 const w=x=>obj==="shortest"?x.m:x.sec;
 for(let i=0;i<n;i++)if(g.edges[i].a===s&&ok(g.edges[i]))d[i]=w(g.edges[i]);
 for(let k=0;k<n;k++){let change=false;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const a=g.edges[i],b=g.edges[j];if(!Number.isFinite(d[i])||a.b!==b.a||!ok(b)||g.forbid.some(p=>p[0]===a.id&&p[1]===b.id))continue;const c=d[i]+w(b);if(c<d[j]){d[j]=c;change=true}}if(!change)break}
 return Math.min(Infinity,...d.filter((_,i)=>g.edges[i].b===t));
}
function compare(g,s,t,obj,v=vehicle,expected){const a=solve(g,s,t,obj,v),o=oracle(g,s,t,obj,v),cost=obj==="shortest"?a.distanceM:a.estimatedSeconds;check((cost??Infinity)===o,"oracle mismatch");if(expected!==undefined)check(o===expected,"known cost");
 if(a.status==="mapped"){stats.mapped++;let node=s,last=null,m=0,sec=0;for(const id of a.edges){const x=g.edges.find(y=>y.id===id);check(x&&x.a===node,"directed continuity");check(x.motor===true&&x.closed===false&&x.access==="public","access");check(x.maxHeightCm>=v.heightCm&&x.maxWeightKg>=v.weightKg,"vehicle");check(!g.forbid.some(p=>p[0]===last&&p[1]===id),"turn");node=x.b;last=id;m+=x.m;sec+=x.sec}check(node===t&&m===a.distanceM,"distance");check(obj==="shortest"?a.estimatedSeconds===null:a.estimatedSeconds===sec,"time label");}
 else{stats.unavailable++;check(!("edges"in a)&&o===Infinity,"no fallback")}return a}
const g={fresh:true,nodes:["S","A","B","T"],edges:[e("sa","S","A",40,30),e("at","A","T",60,30),e("sb","S","B",70,8),e("bt","B","T",80,9),e("st","S","T",30,3,{motor:false})],forbid:[]};
function named(name,h,s,t,obj,expected,v=vehicle){const a=compare(h,s,t,obj,v,expected);stats.named++;examples.push({name,...a});return a}
named("shortest",g,"S","T","shortest",100);named("estimated fastest",g,"S","T","estimated-fastest",17);
named("one-way reverse",g,"T","S","shortest",Infinity);
named("prohibited turn",{...g,forbid:[["sa","at"]]},"S","T","shortest",150);
named("closure",{...g,edges:g.edges.map(x=>x.id==="at"?{...x,closed:true}:x)},"S","T","shortest",150);
named("low bridge",{...g,edges:g.edges.map(x=>x.id==="at"?{...x,maxHeightCm:190}:x)},"S","T","shortest",150);
named("weight limit",{...g,edges:g.edges.map(x=>x.id==="at"?{...x,maxWeightKg:1700}:x)},"S","T","shortest",150);
named("unknown access",{...g,edges:g.edges.map(x=>x.id==="at"?{...x,access:"unknown"}:x)},"S","T","shortest",150);
named("no lawful route",{...g,forbid:[["sa","at"],["sb","bt"]]},"S","T","shortest",Infinity);
named("same node not arrival",g,"S","S","shortest",0);
const h={fresh:true,nodes:["S","A","B","T"],edges:[e("sa","S","A",1,1),e("sb","S","B",2,2),e("ba","B","A",2,2),e("at","A","T",1,1)],forbid:[["sa","at"]]};
named("incoming edge state essential",h,"S","T","shortest",5);
const missing={...g,edges:g.edges.map(x=>x.id==="at"?{...x,sec:null}:x)};
check(solve(missing,"S","T","estimated-fastest").reason==="time-cost-unavailable","unknown time");check(solve(missing,"S","T","shortest").distanceM===100,"distance independent of time");
check(solve({...g,fresh:false},"S","T","shortest").reason==="graph-or-endpoint","stale");
check(solve({...g,edges:[...g.edges,g.edges[0]]},"S","T","shortest").reason==="invalid-graph","duplicate");
check(solve({...g,forbid:[["at","sa"]]},"S","T","shortest").reason==="invalid-turn","turn topology");
check(solve(g,"S","T","shortest",{heightCm:NaN,weightKg:1}).reason==="vehicle-profile","profile");
function next(route,index,matched){if(route.status!=="mapped"||!matched||!Number.isInteger(index)||index<0||index>=route.edges.length)return null;return {edgeId:route.edges[index],remainingEdges:route.edges.length-index}}
let route=solve(g,"S","T","shortest");check(next(route,0,true).edgeId==="sa","first edge");check(next(route,1,true).edgeId==="at","next edge");check(next(route,2,true)===null,"end not arrival");check(next(route,0,false)===null,"ambiguous match");
function transition(state,ev){if(state.mode!=="driving"||!["walking","manual"].includes(ev.mode)||!ev.confirmed||!ev.stationary||!ev.verifiedStop||!ev.arrivalConfirmed||ev.stopId!==state.stopId||ev.journey!==state.journey||ev.revision!==state.revision)return state;return {...state,mode:ev.mode,revision:state.revision+1,route:null,manoeuvre:null,arrived:false,request:null}}
const state={mode:"driving",journey:"J",revision:9,destination:"FINAL",stopId:"PUBLIC-STOP",route,manoeuvre:"sa",arrived:true,request:"old",zoom:17,layers:"unchanged",gpsWatch:1};
for(let mask=0;mask<16;mask++)for(const mode of ["walking","manual"]){const ev={mode,confirmed:!!(mask&1),stationary:!!(mask&2),verifiedStop:!!(mask&4),arrivalConfirmed:!!(mask&8),stopId:state.stopId,journey:"J",revision:9};const out=transition(state,ev);check((out!==state)===(mask===15),"transition gate");check(out.destination===state.destination&&out.zoom===17&&out.layers==="unchanged"&&out.gpsWatch===1,"preserve");if(mask===15){check(out.route===null&&out.manoeuvre===null&&out.request===null&&!out.arrived&&out.revision===10,"invalidate")}stats.transitionCases++}
for(const patch of [{stopId:"OTHER"},{journey:"OTHER"},{revision:8},{mode:"driving"}]){check(transition(state,{mode:"walking",confirmed:true,stationary:true,verifiedStop:true,arrivalConfirmed:true,stopId:state.stopId,journey:"J",revision:9,...patch})===state,"wrong identity");stats.transitionCases++}
let seed=20261203;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
for(let k=0;k<250;k++){const nodes=Array.from({length:12},(_,i)=>String(i)),edges=[],forbid=[];for(const a of nodes)for(const b of nodes){if(a===b||rand()>.20)continue;edges.push(e(a+"-"+b,a,b,10+Math.floor(rand()*200),1+Math.floor(rand()*100),{motor:rand()>.12,closed:rand()<.10,access:rand()<.10?"unknown":"public",maxHeightCm:rand()<.1?190:500,maxWeightKg:rand()<.1?1700:10000}))}for(const a of edges)for(const b of edges)if(a.b===b.a&&rand()<.07)forbid.push([a.id,b.id]);const graph={fresh:true,nodes,edges,forbid};stats.graphs++;
for(let j=0;j<6;j++){const s=nodes[Math.floor(rand()*nodes.length)],t=nodes[Math.floor(rand()*nodes.length)];const a=compare(graph,s,t,"shortest"),b=compare(graph,s,t,"estimated-fastest");check(a.status===b.status,"same eligibility");if(a.status==="mapped"){check(a.distanceM<=b.distanceM,"distance optimum");if(a.edges.join()!==b.edges.join())stats.objectiveDifferences++}stats.randomQueries+=2}}
return {...stats,examples,seed:20261203,execution:"JavaScript isolate; synthetic graph; no real engine or browser"};
}
console.log(JSON.stringify(study(),null,2));
