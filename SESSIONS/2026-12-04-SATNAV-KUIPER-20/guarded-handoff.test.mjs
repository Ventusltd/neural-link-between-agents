import {publishGuarded} from './guarded-handoff.mjs';
function regression(publish){
  const results=[],check=(name,condition)=>{if(!condition)throw Error(name);results.push(name)},rejects=f=>{try{f();return false}catch{return true}};
  const cp={repo:"Ventusltd/gridatlas",commit:"a".repeat(40),path:"README.md"};
  const a={schema:"satnav-kuiper-handoff-v1",id:"A-1",lane:"A",slot:1,turn:1,status:"incomplete",checkpoint:cp,evidence:[],next:{lane:"A",slot:2,turn:1,kind:"recovery"},productionPromotion:false};
  const a2={...a,id:"A-2",slot:2,next:{lane:"A",slot:3,turn:1,kind:"recovery"}};
  const memory=new Map();let writes=0,checks=0;
  const deps={readPrevious:id=>memory.has(id)?JSON.parse(memory.get(id)):null,verifyCheckpoint:()=>{checks++},save:r=>{const s=JSON.stringify(r,null,2)+"\n";if(memory.has(r.id)){if(memory.get(r.id)!==s)throw Error("conflict");return{created:false}}writes++;memory.set(r.id,s);return{created:true}},readBack:id=>memory.get(id),dispatchRequested:true,budgetRemaining:4};
  check("predecessor missing before write",rejects(()=>publish(a2,deps))&&writes===0);
  const first=publish(a,deps);
  check("first receipt persisted",first.saved.created&&writes===1);
  check("uncertain dispatch reconciled",first.activation.decision==="reconcile-before-retry"&&!first.activation.dispatchPerformed);
  const retry=publish(a,{...deps,receiverStatus:"failed-before-delivery",scheduleStatus:"none"});
  check("duplicate identical receipt preserved",!retry.saved.created&&writes===1);
  check("confirmed non-delivery yields recovery decision",retry.activation.decision==="request-activation-with-idempotency-key"&&!retry.activation.dispatchPerformed);
  check("stable successor idempotency key",first.activation.idempotencyKey===retry.activation.idempotencyKey&&retry.activation.idempotencyKey==="SATNAV-KUIPER-20:A-2");
  check("existing scheduler wins",publish(a,{...deps,scheduleStatus:"scheduled"}).activation.decision==="await-existing-schedule");
  check("receiver acknowledgement wins",publish(a,{...deps,receiverStatus:"acknowledged"}).activation.decision==="already-acknowledged");
  check("budget exhausted",publish(a,{...deps,budgetRemaining:0}).activation.decision==="budget-exhausted");
  check("conflicting duplicate rejected",rejects(()=>publish({...a,evidence:["different"]},deps))&&writes===1);
  check("readback corruption rejected",rejects(()=>publish(a,{...deps,readBack:()=>"corrupt"})));
  check("verified checkpoint required",rejects(()=>publish(a2,{...deps,verifyCheckpoint:()=>{throw Error("missing")}}))&&writes===1);
  check("predecessor-dependent successor saved",publish(a2,deps).saved.created&&writes===2);
  check("cross-turn skip rejected",rejects(()=>publish({...a2,turn:2},deps)));
  check("checkpoint verification performed",checks>0);
  return results;
}
const passed=regression(publishGuarded);
console.log(JSON.stringify({passed:passed.length,results:passed}));
