function cameraStudy(){
  const norm=a=>((a%360)+360)%360;
  const delta=(a,b)=>norm(a-b+180)-180;
  const finite=n=>typeof n==="number"&&Number.isFinite(n);
  function createController(map){
    let mode="north",follow=false,suspended=false,heading=null,fix=null,epoch=0,now=0,zoomPending=false;
    const fresh=(s,age)=>s&&s.epoch===epoch&&finite(s.t)&&s.t<=now&&now-s.t<=age;
    const goodHeading=s=>fresh(s,2000)&&s.reference==="true"&&s.valid===true&&finite(s.deg)&&s.deg>=0&&s.deg<360;
    const goodFix=s=>fresh(s,5000)&&s.valid===true&&Array.isArray(s.at)&&s.at.length===2&&s.at.every(finite)&&Math.abs(s.at[0])<=180&&Math.abs(s.at[1])<=90;
    function tick(t){if(!finite(t)||t<now)throw Error("nonmonotonic clock");now=t;
      if(!follow||suspended)return;
      const target={};const b=mode==="heading"&&goodHeading(heading)?heading.deg:0;
      if(Math.abs(delta(b,map.bearing))>0.000001)target.bearing=b;
      if(goodFix(fix)){
        if(fix.at.some((v,i)=>v!==map.center[i]))target.center=fix.at.slice();
        if(zoomPending){const z=Math.min(map.maxZoom,Math.max(17,map.zoom));if(z!==map.zoom)target.zoom=z;zoomPending=false;}
      }
      if(Object.keys(target).length)map.write(target,"camera-controller");
    }
    return {
      tick,epoch:()=>epoch,mode:()=>mode,following:()=>follow,
      setMode:m=>{if(m!=="north"&&m!=="heading")throw Error("invalid mode");mode=m;},
      start:()=>{if(!suspended){follow=true;zoomPending=true;}},
      resume:()=>{if(!suspended){follow=true;zoomPending=false;}},
      manual:()=>{follow=false;zoomPending=false;},
      external:target=>{if(suspended)return;follow=false;zoomPending=false;map.write(target,"camera-controller");},
      suspend:()=>{suspended=true;follow=false;zoomPending=false;epoch++;fix=heading=null;},
      restore:()=>{suspended=false;},
      stop:()=>{follow=false;zoomPending=false;epoch++;fix=heading=null;},
      heading:s=>{if(s?.epoch===epoch&&!suspended&&finite(s.t)&&s.t<=now&&(!heading||s.t>heading.t))heading={...s};},
      fix:s=>{if(s?.epoch===epoch&&!suspended&&finite(s.t)&&s.t<=now&&(!fix||s.t>fix.t))fix={...s,at:Array.isArray(s.at)?s.at.slice():null};},
    };
  }
  let checks=0, cases=0, maxWrites=0, anglePairs=0, cycles=0;
  const check=(v,m)=>{checks++;if(!v)throw Error(m+" at "+checks)};
  function fixture(){
    const map={center:[0,0],bearing:0,zoom:12,maxZoom:20,pitch:30,destination:"synthetic-destination",layers:["base","grid","route"],pins:["A","B"],writes:[],
      write(p,owner){this.writes.push({owner,p});Object.assign(this,p);}};
    const c=createController(map);
    const h=(deg,t=0,extra={})=>c.heading({deg,t,epoch:c.epoch(),reference:"true",valid:true,...extra});
    const f=(at,t=0,extra={})=>c.fix({at,t,epoch:c.epoch(),valid:true,...extra});
    const tick=t=>{let n=map.writes.length;c.tick(t);let w=map.writes.length-n;maxWrites=Math.max(maxWrites,w);check(w<=1,"more than one write per tick");};
    const invariant=()=>{check(map.destination==="synthetic-destination","destination");check(map.layers.join()==="base,grid,route","layers");check(map.pins.join()==="A,B","pins");check(map.pitch===30,"pitch");check(map.writes.every(w=>w.owner==="camera-controller"),"writer");};
    return {map,c,h,f,tick,invariant};
  }
  for(let initial=0;initial<360;initial++)for(let heading=0;heading<360;heading++){
    const {map,c,h,f,tick}=fixture();map.bearing=initial;map.zoom=18;c.resume();c.setMode("heading");h(heading);f([1,2]);tick(0);
    check(map.bearing===heading,"heading");check(map.center[0]===1&&map.center[1]===2,"center");check(map.zoom===18,"zoom");anglePairs++;
  }
  for(let i=0;i<1000;i++){
    const {map,c,h,f,tick,invariant}=fixture();c.start();c.setMode("heading");h(359);f([1,2]);tick(0);
    check(map.zoom===17&&map.bearing===359,"first");tick(1);h(1,1);f([2,3],1);tick(1);check(map.bearing===1&&map.center[0]===2,"wrap");
    c.manual();map.zoom=19;map.center=[4,5];map.bearing=42;tick(2);h(90,2);f([3,4],2);tick(2);check(map.bearing===42&&map.center[0]===4&&map.zoom===19,"manual");
    c.resume();tick(2);check(map.bearing===90&&map.center[0]===3&&map.zoom===19,"resume");
    tick(2003);check(map.bearing===0&&map.center[0]===3,"expiry fallback");c.suspend();const old=c.epoch()-1;c.restore();tick(2004);h(120,2004,{epoch:old});f([6,7],2004,{epoch:old});c.resume();tick(2004);check(map.bearing===0&&map.center[0]===3,"old epoch");
    h(180,2004);f([7,8],2004);tick(2004);check(map.bearing===180&&map.center[0]===7,"new epoch");
    c.external({center:[9,10],zoom:14,bearing:30});tick(2005);h(270,2005);f([8,9],2005);tick(2005);check(!c.following()&&map.center[0]===9&&map.bearing===30,"external");
    c.setMode("north");tick(2005);check(map.bearing===30,"paused mode");c.resume();tick(2005);check(map.bearing===0&&map.zoom===14&&map.center[0]===8,"explicit north resume");
    c.stop();tick(2006);check(!c.following(),"stop");invariant();cycles++;
  }
  for(const extra of [{reference:"magnetic"},{valid:false},{deg:NaN},{deg:360},{deg:-1},{t:1},{epoch:-1}]){
    const {map,c,h,f,tick,invariant}=fixture();map.bearing=27;c.resume();c.setMode("heading");h(90,0,extra);f([1,2]);tick(0);
    check(map.bearing===0&&map.center[0]===1,"invalid heading");invariant();cases++;
  }
  for(const extra of [{valid:false},{at:[181,1]},{at:[0,91]},{at:[NaN,0]},{at:null},{t:1},{epoch:-1}]){
    const {map,c,h,f,tick,invariant}=fixture();c.start();c.setMode("heading");h(90);f([1,2],0,extra);tick(0);
    check(map.bearing===90&&map.center[0]===0&&map.zoom===12,"invalid gps");invariant();cases++;
  }
  {const {map,c,h,f,tick,invariant}=fixture();map.maxZoom=16;c.start();f([1,2]);tick(0);check(map.zoom===16,"zoom cap");invariant();cases++;}
  {const {map,c,h,f,tick,invariant}=fixture();c.resume();c.setMode("heading");h(90);f([1,2]);tick(0);tick(10);h(180,10);f([3,4],10);h(270,9);f([8,9],9);tick(10);check(map.bearing===180&&map.center[0]===3,"ordering");const n=map.writes.length;tick(11);check(map.writes.length===n,"no-op");tick(5011);check(map.bearing===0&&map.center[0]===3,"expiry");invariant();cases++;}
  return {assertions:checks,passed:checks,anglePairs,cycles,additionalCases:cases,maxWritesPerTick:maxWrites,engine:"JavaScript deterministic fake camera, no browser or real MapLibre"};
}
console.log(JSON.stringify(cameraStudy(),null,2));
