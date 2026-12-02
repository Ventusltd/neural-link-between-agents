function study(){
  const modes=["walking","driving","manual"], finite=Number.isFinite;
  const policies={walking:{radius:15,accuracy:10,remaining:15},driving:{radius:25,accuracy:15,remaining:25},manual:{radius:15,accuracy:10,remaining:0}};
  const norm=x=>((x%360)+360)%360, rel=(b,h)=>norm(b-h+180)-180;
  function controller(){
    let mode="walking",journey=1,targetRev=1,leg=1,request=0,epoch=0,objective="shortest",destination="D",observation="O",verifiedStop=false,route=null,status="idle",fix=null,heading=null,now=0,lastTime=-Infinity,streak=[],arrived=false,match=null;
    const layers=["base","grid"],pins=["P","D"],camera={zoom:18,owner:"shared"},gpsWatch=1;
    const invalidate=()=>{request++;route=null;match=null;status="idle";streak=[];arrived=false;};
    const identity=()=>({journey,targetRev,leg,request,mode,objective,epoch,destination,observation});
    const same=k=>k&&Object.entries(identity()).every(([key,value])=>k[key]===value);
    const quality=f=>!!f&&f.epoch===epoch&&finite(f.t)&&f.t<=now&&now-f.t<=5000&&finite(f.accuracy)&&f.accuracy>0&&f.accuracy<=30&&finite(f.d)&&f.d>=0&&finite(f.stopD)&&f.stopD>=0;
    const hGood=()=>heading&&heading.epoch===epoch&&heading.valid===true&&heading.reference==="true"&&finite(heading.deg)&&heading.deg>=0&&heading.deg<360&&heading.t<=now&&now-heading.t<=2000;
    const eligible=(f,m)=>{
      const p=policies[mode];
      return quality(f)&&verifiedStop&&f.accuracy<=p.accuracy&&f.stopD+f.accuracy<=p.radius&&(mode==="manual"||(route&&status==="ready"&&m?.routeId===route.id&&m?.t===f.t&&m?.unique===true&&m?.onRoute===true&&finite(m.remaining)&&m.remaining>=0&&m.remaining<=p.remaining&&route.endpoint===observation))&&(mode!=="driving"||(finite(f.speed)&&f.speed>=0&&f.speed<=0.5));
    };
    function view(){
      const usable=quality(fix), p=policies[mode];
      const matched=usable&&status==="ready"&&route&&match?.routeId===route.id&&match?.t===fix.t&&match.unique===true&&match.onRoute===true&&finite(match.remaining)&&match.remaining>=0&&finite(match.nextBearing)&&match.nextBearing>=0&&match.nextBearing<360;
      const source=mode==="driving"?(usable&&finite(fix.speed)&&fix.speed>=2&&finite(fix.course)&&fix.course>=0&&fix.course<360&&fix.courseValid===true?fix.course:null):(hGood()?heading.deg:null);
      const b=mode==="manual"?(usable&&fix.d>fix.accuracy&&finite(fix.bearing)&&fix.bearing>=0&&fix.bearing<360?fix.bearing:null):(matched?match.nextBearing:null);
      return {mode,destination,observation,objective,routeId:route?.id??null,status,straight:usable?fix.d:null,remaining:matched?match.remaining:null,eta:matched&&finite(match.eta)&&match.eta>=0&&route.timeSupported?match.eta:null,arrow:source!==null&&b!==null?rel(b,source):null,orientation:source,arrived:arrived&&usable&&eligible(fix,match),streak:streak.length,layers:[...layers],pins:[...pins],zoom:camera.zoom,cameraOwner:camera.owner,gpsWatch};
    }
    return {
      identity,view,
      configureStop:(id,verified)=>{observation=id;verifiedStop=verified===true;leg++;invalidate();},
      changeMode:(m,{confirmed=false,safelyStopped=false}={})=>{if(!modes.includes(m)||!confirmed||(mode==="driving"&&!safelyStopped))return false;if(m===mode)return true;mode=m;objective="shortest";leg++;invalidate();return true;},
      changeTarget:id=>{destination=id;targetRev++;leg++;observation=id;verifiedStop=false;invalidate();},
      objective:o=>{if(!["shortest","fastest"].includes(o)||(o==="fastest"&&mode!=="driving"))return false;objective=o;invalidate();return true;},
      begin:()=>{invalidate();status=mode==="manual"?"direct":"pending";return identity();},
      accept:(k,r)=>{if(!same(k)||mode==="manual"||status!=="pending")return false;if(!r||r.eligible!==true||r.snapUnique!==true||r.graphFresh!==true||r.endpoint!==observation||r.objective!==objective||!r.id||(objective==="fastest"&&r.timeSupported!==true)){status="unavailable";return false;}route={...r};status="ready";return true;},
      tick:t=>{if(!finite(t)||t<now)throw Error("clock");now=t;if(!quality(fix)){streak=[];arrived=false;}else if(streak.length&&now-streak.at(-1)>2500){streak=[];arrived=false;}},
      gps:(f,m=null)=>{if(f?.epoch!==epoch||!finite(f.t)||f.t<=lastTime||f.t>now)return false;lastTime=f.t;fix={...f};match=m?{...m}:null;if(!eligible(fix,match)){streak=[];arrived=false;return true;}if(streak.length&&f.t-streak.at(-1)>2500){streak=[];arrived=false;}streak.push(f.t);if(streak.length>3)streak.shift();arrived=streak.length===3&&streak[2]-streak[0]>=2000;return true;},
      heading:h=>{if(h?.epoch===epoch&&finite(h.t)&&h.t<=now&&(!heading||h.t>heading.t))heading={...h};},
      loss:()=>{epoch++;fix=heading=match=null;lastTime=-Infinity;invalidate();},
      epoch:()=>epoch
    };
  }
  let assertions=0,boundaryCases=0,raceCases=0,lifecycleCycles=0,naiveFalse=0,conservativeFalse=0,blocked=0;
  const check=(x,m)=>{assertions++;if(!x)throw Error(m+" #"+assertions);};
  function setup(mode="walking",verified=true){
    const c=controller();c.changeMode(mode,{confirmed:true,safelyStopped:true});c.configureStop("O",verified);return c;
  }
  function route(c,extra={}){let k=c.begin();return c.accept(k,{id:"R"+k.request,eligible:true,snapUnique:true,graphFresh:true,endpoint:"O",objective:k.objective,timeSupported:true,...extra});}
  function sample(c,t,extra={},mextra={}){
    c.tick(t);const f={epoch:c.epoch(),t,accuracy:3,d:120,stopD:3,bearing:90,speed:0,course:180,courseValid:true,...extra};
    const m={routeId:c.view().routeId,t,unique:true,onRoute:true,remaining:4,nextBearing:0,eta:10,...mextra};
    return c.gps(f,m);
  }
  function compass(c,t,extra={}){c.heading({epoch:c.epoch(),t,deg:90,valid:true,reference:"true",...extra});}
  for(const mode of modes)for(let d=0;d<=40;d++)for(let a=0;a<=35;a++)for(const verified of [false,true]){
    const c=setup(mode,verified);if(mode!=="manual")check(route(c),"valid route");
    for(const t of [0,1000,2000])sample(c,t,{stopD:d,accuracy:a});
    const p=policies[mode],expected=verified&&a>0&&a<=p.accuracy&&d+a<=p.radius;
    check(c.view().arrived===expected,"arrival boundary "+mode+" "+d+" "+a);
    check(c.view().straight===(a>0&&a<=30?120:null),"distance independence");
    if(!expected&&d<=p.radius){naiveFalse++;if(c.view().arrived)conservativeFalse++;}
    boundaryCases++;
  }
  for(let i=0;i<1000;i++){
    const c=setup("driving");check(route(c),"drive route");sample(c,0,{speed:10});compass(c,0);check(c.view().arrow===-180,"course not compass");
    sample(c,1000,{speed:0});compass(c,1000,{deg:270});check(c.view().arrow===null,"stationary vehicle");
    sample(c,2000);sample(c,3000);check(c.view().arrived,"drive arrival");
    const old=c.identity();check(!c.changeMode("walking",{confirmed:true}),"unsafe switch");check(c.view().arrived,"failed switch leaves state");
    check(c.changeMode("walking",{confirmed:true,safelyStopped:true}),"confirmed switch");check(c.view().destination==="D"&&c.view().routeId===null&&!c.view().arrived&&c.view().straight===120,"reset preserve");
    let current=c.begin();check(!c.accept(old,{id:"OLD"}),"obsolete request");check(c.accept(current,{id:"W",eligible:true,snapUnique:true,graphFresh:true,endpoint:"O",objective:"shortest"}),"walking route");
    sample(c,4000);compass(c,4000,{deg:90});check(c.view().arrow===-90&&c.view().remaining===4,"next manoeuvre not direct");
    check(!c.gps({epoch:c.epoch(),t:4000,accuracy:3,d:0,stopD:0}),"duplicate");check(c.view().streak===1,"duplicate not arrival");
    sample(c,5000,{}, {unique:false});check(c.view().arrow===null&&!c.view().arrived&&c.view().streak===0,"ambiguous snap");
    check(c.changeMode("manual",{confirmed:true}),"manual transition");sample(c,6000);compass(c,6000);check(c.view().arrow===0&&c.view().remaining===null&&c.view().straight===120,"manual direct");
    c.tick(8001);check(c.view().arrow===null&&c.view().straight===120,"heading expiry");c.tick(11001);check(c.view().straight===null&&!c.view().arrived,"gps expiry");
    const v=c.view();check(v.layers.join()==="base,grid"&&v.pins.join()==="P,D"&&v.zoom===18&&v.cameraOwner==="shared"&&v.gpsWatch===1,"shared invariants");
    const e=c.epoch();c.loss();check(!c.gps({epoch:e,t:11001}),"old epoch");check(c.view().routeId===null&&c.view().arrow===null,"loss cleared");
    lifecycleCycles++;
  }
  for(const before of modes)for(const after of modes)for(const change of ["mode","target","leg","objective","loss","retry"]){
    const c=setup(before);let old=c.begin();
    if(change==="mode"){if(before===after)continue;c.changeMode(after,{confirmed:true,safelyStopped:true});}
    if(change==="target")c.changeTarget("D2");
    if(change==="leg")c.configureStop("O2",true);
    if(change==="objective"){if(before!=="driving")continue;c.objective("fastest");}
    if(change==="loss")c.loss();
    if(change==="retry")c.begin();
    check(!c.accept(old,{id:"OLD",eligible:true,snapUnique:true,graphFresh:true,endpoint:"O",objective:"shortest"}),"stale route token");
    check(c.view().routeId===null&&c.view().arrow===null&&c.view().eta===null&&!c.view().arrived,"stale no output");
    raceCases++;
  }
  for(const mode of ["walking","driving"])for(const extra of [{eligible:false},{snapUnique:false},{graphFresh:false},{endpoint:"wrong"},{objective:"fastest"},{id:""}]){
    const c=setup(mode);check(!route(c,extra),"unavailable route");sample(c,0);compass(c,0);check(c.view().status==="unavailable"&&c.view().arrow===null&&c.view().remaining===null,"no direct fallback");blocked++;
  }
  {const c=setup("driving");check(c.objective("fastest"),"fastest select");check(!route(c,{timeSupported:false}),"fastest missing data");blocked++;}
  {const c=setup("walking");check(!c.objective("fastest"),"walking fastest not supported");check(route(c),"route");sample(c,0);sample(c,1000);sample(c,4000);check(!c.view().arrived&&c.view().streak===1,"gap resets");sample(c,5000);sample(c,6000);check(c.view().arrived,"recovered dwell");c.tick(8501);check(!c.view().arrived,"arrival expires");}
  {const c=setup("manual",false);sample(c,0,{d:0,stopD:0});sample(c,1000,{d:0,stopD:0});sample(c,2000,{d:0,stopD:0});check(!c.view().arrived,"mapped point not access");}
  {const c=setup("manual");sample(c,0);compass(c,0,{valid:false});check(c.view().arrow===null&&c.view().straight===120,"flagged disturbance");}
  return {assertions,passed:assertions,boundaryCases,raceCases,lifecycleCycles,blockedRouteCases:blocked,naiveUnsafeAcceptances:naiveFalse,conservativeUnsafeAcceptances:conservativeFalse,engine:"deterministic JavaScript model; no live GPS, graph or browser"};
}
console.log(JSON.stringify(study(),null,2));
