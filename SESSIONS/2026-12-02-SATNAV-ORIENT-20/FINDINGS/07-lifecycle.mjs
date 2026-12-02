function lifecycleBenchmark(){
 const stats={assertions:0,passed:0,scenarios:0,cycles:0,maxCompassListeners:0,maxGpsWatches:0,lateCallbacksRejected:0};
 function eq(a,b,label){stats.assertions++;if(a!==b)throw Error(label+": "+a+" != "+b);stats.passed++;}
 function model(){
  let now=10000,visible=true, page=true;
  const create=()=>({gen:0,phase:"unavailable",active:0,last:null,seen:-Infinity,reason:"idle"});
  const c=create(),g=create();
  function stop(x,reason="stopped",phase="unavailable"){x.gen++;x.active=0;x.last=null;x.seen=-Infinity;x.phase=phase;x.reason=reason;}
  function start(x,gesture,available=true){if(!gesture||!visible||!page)return null;if(x.active||x.phase==="pending")return null;if(!available){stop(x,"unsupported");return null;}stop(x,"requesting","pending");return x.gen;}
  function resolve(x,token,result){if(token!==x.gen||x.phase!=="pending"||!visible||!page){stats.lateCallbacksRejected++;return false;}if(result!=="granted"&&result!=="implicit"){stop(x,result,result==="denied"?"denied":"unavailable");return false;}x.active=x===c?2:1;x.phase="unavailable";x.reason="awaiting sample";stats.maxCompassListeners=Math.max(stats.maxCompassListeners,c.active);stats.maxGpsWatches=Math.max(stats.maxGpsWatches,g.active);return true;}
  function sample(x,token,t,value,quality=true){if(token!==x.gen||!x.active||!visible||!page){stats.lateCallbacksRejected++;return false;}if(!Number.isFinite(t)||t>now||t<=x.seen||now-t>2000)return false;x.seen=t;if(!quality||!Number.isFinite(value)){x.last=null;x.phase="degraded";x.reason="quality";return false;}x.last={t,value};x.phase="fresh";x.reason="valid";return true;}
  function read(x){if(x.last&&now-x.last.t>2000){x.last=null;x.phase="degraded";x.reason="stale";}return {phase:x.phase,value:x.last?.value??null};}
  function hide(){visible=false;stop(c,"hidden");stop(g,"hidden");}
  function show(){visible=true;}
  function leave(){hide();page=false;}
  function restore(){page=true;show();}
  return {c,g,start,resolve,sample,read,stop,hide,show,leave,restore,advance:n=>now+=n,clock:()=>now};
 }
 function scenario(fn){stats.scenarios++;fn(model());}
 scenario(m=>{eq(m.start(m.c,false),null,"no gesture");eq(m.c.active,0,"no listeners");eq(m.g.active,0,"no watch");});
 scenario(m=>{eq(m.start(m.c,true,false),null,"unsupported");eq(m.read(m.c).phase,"unavailable","unsupported state");});
 for(const outcome of ["denied","rejected","error","timeout"]){scenario(m=>{const t=m.start(m.c,true);eq(m.c.active,0,"pending no listeners");eq(m.resolve(m.c,t,outcome),false,"failed permission");eq(m.c.active,0,"no listeners");eq(m.g.active,0,"no GPS");eq(m.read(m.c).phase,outcome==="denied"?"denied":"unavailable","failure state");});}
 for(const action of ["stop","hide","leave"]){scenario(m=>{const t=m.start(m.c,true);if(action==="stop")m.stop(m.c);else m[action]();eq(m.resolve(m.c,t,"granted"),false,"late grant");eq(m.c.active,0,"late listener");eq(m.read(m.c).value,null,"no stale display");});}
 scenario(m=>{const t=m.start(m.c,true);eq(m.start(m.c,true),null,"duplicate pending");eq(m.resolve(m.c,t,"granted"),true,"grant");eq(m.start(m.c,true),null,"duplicate active");eq(m.c.active,2,"one pair");eq(m.resolve(m.c,t,"granted"),false,"duplicate grant");eq(m.c.active,2,"one pair still");});
 scenario(m=>{const g=m.start(m.g,true),c=m.start(m.c,true);m.resolve(m.g,g,"granted");m.resolve(m.c,c,"denied");eq(m.g.active,1,"GPS survives compass denial");eq(m.sample(m.g,g,m.clock(),25),true,"GPS usable");eq(m.read(m.g).value,25,"GPS value");eq(m.c.active,0,"compass off");});
 scenario(m=>{const g=m.start(m.g,true),c=m.start(m.c,true);m.resolve(m.c,c,"implicit");m.resolve(m.g,g,"denied");eq(m.c.active,2,"compass survives GPS denial");eq(m.g.active,0,"GPS off");});
 scenario(m=>{const t=m.start(m.c,true);m.resolve(m.c,t,"granted");eq(m.read(m.c).phase,"unavailable","grant not reading");eq(m.sample(m.c,t,m.clock(),0),true,"north valid");eq(m.read(m.c).value,0,"zero preserved");m.advance(2000);eq(m.read(m.c).phase,"fresh","inclusive boundary");m.advance(1);eq(m.read(m.c).phase,"degraded","stale without timer");eq(m.read(m.c).value,null,"stale suppressed");});
 scenario(m=>{const t=m.start(m.c,true);m.resolve(m.c,t,"granted");eq(m.sample(m.c,t,m.clock()-2001,90),false,"late sample");eq(m.sample(m.c,t,m.clock()+1,90),false,"future");eq(m.sample(m.c,t,NaN,90),false,"unknown timestamp");eq(m.sample(m.c,t,m.clock(),90),true,"valid");eq(m.sample(m.c,t,m.clock(),180),false,"duplicate");eq(m.read(m.c).value,90,"unchanged");m.advance(10);eq(m.sample(m.c,t,m.clock(),180,false),false,"bad newest");eq(m.read(m.c).value,null,"bad newest clears");eq(m.sample(m.c,t,m.clock()-1,30),false,"old valid cannot revive");m.advance(1);eq(m.sample(m.c,t,m.clock(),30),true,"recovered");});
 scenario(m=>{const t=m.start(m.c,true);m.resolve(m.c,t,"granted");m.sample(m.c,t,m.clock(),20);m.stop(m.c);const u=m.start(m.c,true);m.resolve(m.c,u,"granted");eq(m.sample(m.c,t,m.clock(),200),false,"old generation");eq(m.read(m.c).value,null,"not revived");eq(m.sample(m.c,u,m.clock(),80),true,"new generation");});
 scenario(m=>{const t=m.start(m.c,true);m.resolve(m.c,t,"granted");const g=m.start(m.g,true);m.resolve(m.g,g,"implicit");m.stop(m.c);eq(m.g.active,1,"compass stop independent");m.stop(m.g);eq(m.c.active,0,"both stopped");eq(m.g.active,0,"watch cleared");});
 scenario(m=>{for(let i=0;i<1000;i++){stats.cycles++;const c=m.start(m.c,true),g=m.start(m.g,true);eq(m.resolve(m.c,c,"granted"),true,"cycle grant");eq(m.resolve(m.g,g,"implicit"),true,"cycle watch");eq(m.c.active,2,"pair");eq(m.g.active,1,"watch");m.sample(m.c,c,m.clock(),i%360);m.sample(m.g,g,m.clock(),i);if(i%2)m.leave();else m.hide();eq(m.c.active,0,"cleanup compass");eq(m.g.active,0,"cleanup GPS");eq(m.read(m.c).value,null,"clear heading");eq(m.read(m.g).value,null,"clear fix");eq(m.sample(m.c,c,m.clock(),5),false,"queued heading");eq(m.sample(m.g,g,m.clock(),5),false,"queued GPS");m.restore();eq(m.c.active,0,"no resume acquisition");eq(m.g.active,0,"no resume watch");m.advance(5);}});
 return stats;
}
console.log(JSON.stringify(lifecycleBenchmark(),null,2));
