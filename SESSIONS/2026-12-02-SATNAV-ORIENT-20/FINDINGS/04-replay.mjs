function replay(events) {
  let now=0, generation=0, active=false, permission="idle", screen=0, heading=null, fix=null, lastH=-1,lastF=-1,target=90;
  const finite=Number.isFinite;
  const norm=x=>((x%360)+360)%360;
  const angle=x=>norm(x+180)-180;
  return events.map(e=>{
    if(!finite(e.at)||e.at<now)throw Error("nonmonotonic replay clock");
    now=e.at;
    if(e.type==="start"){generation++;active=false;permission="pending";heading=fix=null;lastH=lastF=-1;}
    if(e.type==="grant"&&e.gen===generation&&permission==="pending"){active=true;permission="granted";}
    if(e.type==="deny"&&e.gen===generation&&permission==="pending"){active=false;permission="denied";}
    if(e.type==="stop"){generation++;active=false;permission="idle";heading=fix=null;lastH=lastF=-1;}
    if(e.type==="screen"&&[0,90,180,270].includes(e.angle)&&screen!==e.angle){screen=e.angle;heading=null;}
    if(e.type==="target"){target=e.bearing;}
    if(active&&e.gen===generation&&e.type==="heading"&&finite(e.ts)&&e.ts>lastH&&e.ts<=now&&now-e.ts<=2000&&finite(e.deg)&&e.deg>=0&&e.deg<360&&finite(e.accuracy)&&e.accuracy>=0&&e.accuracy<=30&&e.screen===screen&&["true","magnetic","sensor"].includes(e.ref)&&e.tiltValid===true){
      // A fresh true observation takes precedence over incompatible frames.
      if(!(heading&&heading.ref==="true"&&now-heading.ts<=2000&&e.ref!=="true")){heading={deg:e.deg,ts:e.ts,ref:e.ref};lastH=e.ts;}
    }
    if(active&&e.gen===generation&&e.type==="fix"&&finite(e.ts)&&e.ts>lastF&&e.ts<=now&&now-e.ts<=5000&&finite(e.accuracy)&&e.accuracy>=0&&e.accuracy<=30&&finite(e.speed)&&e.speed>=0){
      fix={ts:e.ts,course:e.speed>0&&finite(e.course)&&e.course>=0&&e.course<360?e.course:null};lastF=e.ts;
    }
    const h=active&&heading&&now-heading.ts<=2000?heading:null;
    const f=active&&fix&&now-fix.ts<=5000?fix:null;
    const state=!active?permission:!f?"no-fix":!h?"no-heading":h.ref!=="true"?"incompatible":!finite(target)||target<0||target>=360?"no-target":"ready";
    return [state,state==="ready"?angle(target-h.deg):null,f?f.course:null];
  });
}

function run(){
  const start={type:"start",at:0},grant={type:"grant",at:0,gen:1};
  const fix=(at=0,extras={})=>({type:"fix",at,ts:at,gen:1,accuracy:3,speed:0,course:90,...extras});
  const h=(deg,at=0,extras={})=>({type:"heading",at,ts:at,gen:1,deg,accuracy:5,ref:"true",screen:0,tiltValid:true,...extras});
  const tick=at=>({type:"tick",at});
  const prefix=[start,grant,fix()];
  const cases=[
    ["stationary north",[...prefix,h(0)],["ready",90,null]],
    ["stationary east",[...prefix,h(90)],["ready",0,null]],
    ["stationary south",[...prefix,h(180)],["ready",-90,null]],
    ["stationary west",[...prefix,h(270)],["ready",-180,null]],
    ["wrap 359",[...prefix,h(359)],["ready",91,null]],
    ["wrap 1",[...prefix,h(359),h(1,1)],["ready",89,null]],
    ["walking sideways",[...prefix,fix(1,{speed:1.5,course:90}),h(0,1)],["ready",90,90]],
    ["reverse course not heading",[...prefix,h(0),fix(1,{speed:1.5,course:270})],["ready",90,270]],
    ["reverse handset",[...prefix,h(90),h(270,1)],["ready",-180,null]],
    ["screen invalidates",[...prefix,h(90),{type:"screen",at:1,angle:90}],["no-heading",null,null]],
    ["screen new observation",[...prefix,h(90),{type:"screen",at:1,angle:90},h(180,2,{screen:90})],["ready",-90,null]],
    ["wrong screen",[...prefix,h(90),{type:"screen",at:1,angle:90},h(180,2)],["no-heading",null,null]],
    ["missing events",[...prefix,tick(1000)],["no-heading",null,null]],
    ["heading age boundary",[...prefix,h(90),tick(2000)],["ready",0,null]],
    ["heading expired",[...prefix,h(90),tick(2001)],["no-heading",null,null]],
    ["delayed heading",[...prefix,h(90,2500,{ts:0})],["no-heading",null,null]],
    ["out of order",[...prefix,h(90,10),h(180,11,{ts:9})],["ready",0,null]],
    ["duplicate",[...prefix,h(90,10),h(180,11,{ts:10})],["ready",0,null]],
    ["future timestamp",[...prefix,h(90,10,{ts:11})],["no-heading",null,null]],
    ["stale fix",[...prefix,h(90,5001)],["no-fix",null,null]],
    ["fix age boundary",[...prefix,h(90,5000)],["ready",0,null]],
    ["delayed fix",[start,grant,fix(5001,{ts:0}),h(90,5001)],["no-fix",null,null]],
    ["poor fix",[start,grant,fix(0,{accuracy:31}),h(90)],["no-fix",null,null]],
    ["magnetic only",[...prefix,h(90,0,{ref:"magnetic"})],["incompatible",null,null]],
    ["unknown sensor frame",[...prefix,h(90,0,{ref:"sensor"})],["incompatible",null,null]],
    ["dual stream",[...prefix,h(90),h(180,1,{ref:"magnetic"})],["ready",0,null]],
    ["fallback incompatible after expiry",[...prefix,h(90),h(180,2001,{ref:"magnetic"})],["incompatible",null,null]],
    ["missing tilt",[...prefix,h(90,0,{tiltValid:false})],["no-heading",null,null]],
    ["poor accuracy",[...prefix,h(90,0,{accuracy:180})],["no-heading",null,null]],
    ["missing accuracy",[...prefix,h(90,0,{accuracy:null})],["no-heading",null,null]],
    ["invalid angle",[...prefix,h(999)],["no-heading",null,null]],
    ["denied",[start,{type:"deny",at:1,gen:1},fix(2),h(90,2)],["denied",null,null]],
    ["stop pending",[start,{type:"stop",at:1},{type:"grant",at:2,gen:1},fix(2),h(90,2)],["idle",null,null]],
    ["stop live",[...prefix,h(90),{type:"stop",at:1},h(180,2)],["idle",null,null]],
    ["target removed",[...prefix,h(90),{type:"target",at:1,bearing:null}],["no-target",null,null]],
    ["target replaced",[...prefix,h(90),{type:"target",at:1,bearing:180}],["ready",90,null]]
  ];
  let assertions=0;const eq=(a,b,label)=>{assertions++;if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label+" "+JSON.stringify(a)+" expected "+JSON.stringify(b));};
  for(const [name,events,expected] of cases){const first=replay(events);eq(first.at(-1),expected,name);eq(replay(events),first,name+" deterministic");}
  for(let d=0;d<360;d++){const expected=d<=90?90-d:d<=270?90-d:450-d;eq(replay([...prefix,h(d)]).at(-1),["ready",expected===180?-180:expected,null],"circle "+d);}
  return {scenarios:cases.length,assertions,circle:360,results:cases.map(([name,events,expected])=>({name,expected,actual:replay(events).at(-1)}))};
}

console.log(JSON.stringify(run(), null, 2));
