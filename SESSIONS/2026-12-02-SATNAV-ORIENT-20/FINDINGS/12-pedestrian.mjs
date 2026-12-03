function study(){
 const stats={assertions:0,named:0,randomQueries:0,reachable:0,unreachable:0,astarExpanded:0,dijkstraExpanded:0};const examples=[];
 function check(x,msg){if(!x)throw Error(msg);stats.assertions++}
 const permitted=(e,stepFree)=>e.access==="public"&&!e.closed&&e.foot===true&&(!stepFree||e.kind!=="stairs");
 const key=(v,last)=>JSON.stringify([v,last]);
 const bound=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
 function solve(g,s,t,stepFree=false){
  if(!g.nodes[s]||!g.nodes[t]||g.fresh!==true)return {status:"unavailable",reason:"missing-or-stale-graph",expanded:0};
  const ids=new Set();for(const e of g.edges){if(ids.has(e.id)||!g.nodes[e.a]||!g.nodes[e.b]||!Number.isSafeInteger(e.m)||e.m<=0||e.m<bound(g.nodes[e.a],g.nodes[e.b]))return {status:"unavailable",reason:"invalid-graph",expanded:0};ids.add(e.id)}
  const adj=new Map();for(const e of g.edges){if(!permitted(e,stepFree))continue;if(!adj.has(e.a))adj.set(e.a,[]);adj.get(e.a).push(e)}
  const dist=new Map([[key(s,null),0]]),queue=[{v:s,last:null,cost:0,f:bound(g.nodes[s],g.nodes[t]),path:[]}];let expanded=0;
  while(queue.length){queue.sort((a,b)=>a.f-b.f||a.cost-b.cost);const q=queue.shift();if(q.cost!==dist.get(key(q.v,q.last)))continue;expanded++;if(q.v===t)return {status:"mapped",distanceM:q.cost,edges:q.path,expanded};
   for(const e of adj.get(q.v)||[]){if(g.turns.some(x=>x[0]===q.last&&x[1]===e.id))continue;const k=key(e.b,e.id),cost=q.cost+e.m;if(cost>=(dist.get(k)??Infinity))continue;dist.set(k,cost);queue.push({v:e.b,last:e.id,cost,f:cost+bound(g.nodes[e.b],g.nodes[t]),path:[...q.path,e.id]})}
  }return {status:"unavailable",reason:"no-mapped-connection",expanded};
 }
 // Independent Dijkstra: enumerate incoming-edge states; select minimum unsettled
 // cost by full scan; no adjacency index, heuristic or candidate path storage.
 function oracle(g,s,t,stepFree){const states=[{node:s,incoming:null,d:0,done:false},...g.edges.map(e=>({node:e.b,incoming:e.id,d:Infinity,done:false}))];let expanded=0;
  while(true){let q=null;for(const x of states)if(!x.done&&Number.isFinite(x.d)&&(!q||x.d<q.d))q=x;if(!q)return {distance:Infinity,expanded};q.done=true;expanded++;if(q.node===t)return {distance:q.d,expanded};
   for(let i=0;i<g.edges.length;i++){const e=g.edges[i];if(e.a!==q.node||e.access!=="public"||e.closed===true||e.foot!==true||(stepFree&&e.kind==="stairs"))continue;let blocked=false;for(const pair of g.turns)if(pair[0]===q.incoming&&pair[1]===e.id)blocked=true;if(!blocked&&q.d+e.m<states[i+1].d)states[i+1].d=q.d+e.m}
  }
 }
 function compare(g,s,t,stepFree=false,expected=undefined){const a=solve(g,s,t,stepFree),b=oracle(g,s,t,stepFree);check((a.distanceM??Infinity)===b.distance,"oracle mismatch");if(expected!==undefined)check(b.distance===expected,"known distance");if(a.status==="mapped"){stats.reachable++;let v=s,last=null,sum=0;for(const id of a.edges){const e=g.edges.find(x=>x.id===id);check(!!e&&e.a===v,"continuity");check(e.access==="public"&&e.foot===true&&e.closed!==true&&(!stepFree||e.kind!=="stairs"),"access");check(!g.turns.some(x=>x[0]===last&&x[1]===id),"turn");v=e.b;last=id;sum+=e.m}check(v===t&&sum===a.distanceM,"end and sum")}else{stats.unreachable++;check(!("edges" in a)&&!Number.isFinite(b.distance),"no fallback")}stats.astarExpanded+=a.expanded;stats.dijkstraExpanded+=b.expanded;return a}
 const edge=(id,a,b,m,o={})=>({id,a,b,m,access:"public",foot:true,closed:false,kind:"pavement",...o});
 const g={fresh:true,nodes:{S:[0,0],A:[30,0],B:[30,40],T:[60,0],U:[30,0]},edges:[edge("sa","S","A",30),edge("at","A","T",90),edge("sb","S","B",50),edge("bt","B","T",50),edge("st","S","T",60,{access:"private"}),edge("su","S","U",30),edge("ut","U","T",30,{foot:false})],turns:[]};
 function named(name,h,s,t,expected,stepFree=false){const a=compare(h,s,t,stepFree,expected);stats.named++;examples.push({name,distanceM:a.distanceM??null,status:a.status,edges:a.edges??[]})}
 named("connected competing paths",g,"S","T",100);
 named("closure detour",{...g,edges:g.edges.map(e=>e.id==="bt"?{...e,closed:true}:e)},"S","T",120);
 named("prohibited pedestrian turn",{...g,turns:[["sb","bt"]]},"S","T",120);
 named("stairs shortest",{...g,edges:g.edges.map(e=>e.id==="bt"?{...e,kind:"stairs"}:e)},"S","T",100);
 named("step-free detour",{...g,edges:g.edges.map(e=>e.id==="bt"?{...e,kind:"stairs"}:e)},"S","T",120,true);
 named("unknown access excluded",{...g,edges:g.edges.map(e=>e.id==="bt"?{...e,access:"unknown"}:e)},"S","T",120);
 named("grade-separated coincident nodes",{...g,edges:g.edges.filter(e=>["sa","ut"].includes(e.id)).map(e=>({...e,foot:true}))},"S","T",Infinity);
 named("directed reverse unavailable",g,"T","S",Infinity);
 named("disconnected",{...g,edges:[]},"S","T",Infinity);
 named("same node",g,"S","S",0);
 check(solve({...g,fresh:false},"S","T").reason==="missing-or-stale-graph","freshness");
 check(solve({...g,edges:[...g.edges,edge("short","S","T",1)]},"S","T").reason==="invalid-graph","invalid metric");
 check(solve({...g,edges:[...g.edges,g.edges[0]]},"S","T").reason==="invalid-graph","duplicate id");
 // Conservative endpoint evidence gate, not a geographic snap implementation.
 function endpoint(candidates,accuracy){if(!Number.isFinite(accuracy)||accuracy<=0||accuracy>10)return "uncertain";const c=candidates.filter(x=>x.verified&&x.offset<=12).sort((a,b)=>a.offset-b.offset);if(!c.length)return "unavailable";if(c.length>1&&c[1].offset-c[0].offset<=Math.max(1,accuracy))return "ambiguous";return c[0].id}
 check(endpoint([{id:"A",offset:2,verified:true},{id:"U",offset:3,verified:true}],3)==="ambiguous","snap ambiguous");
 check(endpoint([{id:"A",offset:13,verified:true}],3)==="unavailable","snap far");
 check(endpoint([{id:"A",offset:2,verified:false}],3)==="unavailable","snap access");
 check(endpoint([{id:"A",offset:2,verified:true}],0)==="uncertain","snap accuracy");
 check(endpoint([{id:"A",offset:2,verified:true}],3)==="A","snap unique");
 let seed=20261203;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 for(let k=0;k<400;k++){const h={fresh:true,nodes:{},edges:[],turns:[]};for(let i=0;i<16;i++)h.nodes[i]=[(i%4)*10,Math.floor(i/4)*10];for(let i=0;i<16;i++)for(let j=0;j<16;j++){if(i===j||bound(h.nodes[i],h.nodes[j])>15||rand()>.65)continue;h.edges.push(edge("e"+i+"-"+j,String(i),String(j),Math.ceil(bound(h.nodes[i],h.nodes[j]))+Math.floor(rand()*20),{access:rand()<.12?"unknown":"public",closed:rand()<.12,foot:rand()>.1,kind:rand()<.2?"stairs":"pavement"}))}
 for(const e of h.edges)for(const f of h.edges)if(e.b===f.a&&rand()<.04)h.turns.push([e.id,f.id]);
 for(let q=0;q<8;q++){let s=String(Math.floor(rand()*16)),t=String(Math.floor(rand()*16));compare(h,s,t,q%2===0);stats.randomQueries++}}
 return {...stats,examples,graphs:400,seed:20261203,execution:"JavaScript isolate; no external engine or geospatial dataset executed"};
}
console.log(JSON.stringify(study(),null,2));
