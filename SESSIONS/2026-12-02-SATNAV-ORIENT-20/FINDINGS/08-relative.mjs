function benchmark(){
const norm=x=>((x%360)+360)%360, delta=(b,h)=>norm(b-h+180)-180;
const labels=["ahead","right","behind","left"], centers={ahead:0,right:90,behind:180,left:270};
const nominal=d=>labels[Math.floor(norm(d+45)/90)];
const stable=(d,prev)=>prev&&Math.abs(delta(d,centers[prev]))<=50?prev:nominal(d);
const validAngle=x=>Number.isFinite(x)&&x>=0&&x<360;
function model(){let key=null,prev=null;return (h,t,now)=>{
const next=t?JSON.stringify([t.id,t.revision,t.generation,h?.generation]):null;
if(next!==key){prev=null;key=next;}
const fail=reason=>{prev=null;return {angle:null,label:null,reason};};
if(!t||!t.valid||!Number.isFinite(t.distance)||t.distance<0||!t.id||!Number.isInteger(t.revision)||!Number.isInteger(t.generation))return fail("target");
if(t.distance===0)return fail("coincident");
if(!h||h.state!=="fresh"||h.reference!=="true"||t.reference!=="true"||!validAngle(h.angle)||!validAngle(t.bearing)||!Number.isInteger(h.generation)||h.generation!==t.generation)return fail("reference-or-state");
if(!Number.isFinite(now)||!Number.isFinite(h.time)||!Number.isFinite(t.time)||now-h.time<0||now-h.time>2000||now-t.time<0||now-t.time>2000)return fail("age");
if(h.disturbed!==false||!Number.isFinite(h.uncertainty)||!Number.isFinite(t.uncertainty)||h.uncertainty<0||t.uncertainty<0||h.uncertainty+t.uncertainty>20)return fail("quality");
const angle=delta(t.bearing,h.angle),label=stable(angle,prev);prev=label;
const ambiguity=Math.min(...[45,135,-45,-135].map(b=>Math.abs(delta(angle,b))))<=h.uncertainty+t.uncertainty;
return {angle,label,ambiguity,reason:null};
};}
let n=0;const groups={};let g="geometry";function check(ok,msg){n++;groups[g]=(groups[g]||0)+1;if(!ok)throw Error(msg);}
let maxError=0;
for(let h=0;h<360;h++)for(let b=0;b<360;b++){const d=delta(b,h),r=Math.PI/180;const east=Math.sin(b*r)*Math.cos(h*r)-Math.cos(b*r)*Math.sin(h*r),north=Math.cos(b*r)*Math.cos(h*r)+Math.sin(b*r)*Math.sin(h*r);const oracle=Math.atan2(east,north)/r;const err=Math.abs(delta(d,oracle));maxError=Math.max(maxError,err);check(err<1e-9,"vector");check(d>=-180&&d<180,"range");check(delta(norm(b+137),norm(h+137))===d,"rotation");check(nominal(d)===labels[Math.floor(((b-h+405)%360)/90)],"quadrant");}
g="fractional";for(let i=0;i<3600;i++){const h=i/10,b=norm(359.95-i/20);const d=delta(b,h);check(Math.abs(delta(norm(h+d),b))<1e-9,"reconstruct");check(d>=-180&&d<180,"range");}
g="boundary";let rawChanges=0,stableChanges=0;for(const edge of [45,135,225,315]){let p=nominal(edge-2),raw=p;for(let i=0;i<100;i++){const d=delta(edge+(i%2?2:-2),0),a=nominal(d),s=stable(d,p);rawChanges+=a!==raw;stableChanges+=s!==p;check(s===p,"jitter");raw=a;p=s;}check(stable(delta(edge+6,0),p)===nominal(edge+6),"forward");check(stable(delta(edge-6,0),nominal(edge+6))===nominal(edge-6),"reverse");}
g="validity";const h={angle:0,state:"fresh",reference:"true",time:1000,generation:1,uncertainty:3,disturbed:false},t={id:"neutral",revision:1,generation:1,valid:true,distance:100,bearing:45,reference:"true",time:1000,uncertainty:2};let m=model();check(m(h,t,1000).ambiguity,"ambiguity");check(m(h,{...t,bearing:90},3000).angle===90,"inclusive");check(m(h,t,3001).angle===null,"expiry");const badH=[null,{state:"denied"},{state:"degraded"},{state:"unavailable"},{reference:"magnetic"},{angle:null},{angle:NaN},{angle:360},{angle:-1},{time:1001},{time:NaN},{generation:2},{uncertainty:undefined},{uncertainty:19},{uncertainty:-1},{disturbed:true},{disturbed:undefined}];for(const v of badH){const a=m(v===null?null:{...h,...v},t,1000);check(a.angle===null&&a.label===null,"bad heading");}
const badT=[null,{valid:false},{distance:0},{distance:-1},{distance:NaN},{bearing:null},{bearing:NaN},{reference:"magnetic"},{time:1001},{time:-1001},{revision:null},{id:""},{generation:2},{uncertainty:NaN}];for(const v of badT){const a=m(h,v===null?null:{...t,...v},1000);check(a.angle===null&&a.label===null,"bad target");}
g="reset";for(let i=0;i<1000;i++){m=model();check(m(h,{...t,bearing:44},1000).label==="ahead","seed");check(m(h,{...t,bearing:47},1000).label==="ahead","hold");check(m(h,{...t,bearing:47,revision:2},1000).label==="right","revision");check(m(h,{...t,bearing:44,revision:2},1000).label==="right","hold reverse");check(m({...h,state:"degraded"},t,1000).label===null,"clear");check(m(h,{...t,bearing:44,revision:2},1000).label==="ahead","reacquire");check(m({...h,angle:180},{...t,bearing:0,revision:3},1000).label==="behind","reversal");check(m({...h,course:90},{...t,bearing:0,revision:4},1000).angle===0,"course ignored");}
return {assertions:n,passed:n,groups,integerPairs:129600,fractionalPairs:3600,boundarySamples:400,rawChanges,stableChanges,resetCycles:1000,maxVectorErrorDeg:maxError,thresholds:{hysteresisDeg:5,maxCombinedUncertaintyDeg:20,maxAgeMs:2000},limitations:"synthetic model; no browser, field test or composition"};
}
console.log(JSON.stringify(benchmark(),null,2));
