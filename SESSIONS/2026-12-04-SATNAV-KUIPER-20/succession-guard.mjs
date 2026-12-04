// CC-001 | isolated additive guard; no external side effects.
export function validateSuccession(record, previous=null) {
  const lanes={A:[1,2,3,4],B:[5,6,8,7]};
  const fail=msg=>{throw new Error(msg)};
  if(!record||!Object.hasOwn(lanes,record.lane)||!Number.isInteger(record.slot)||record.slot<1||record.slot>5)fail("invalid lane/slot");
  const {lane,slot,turn,status}=record;
  if(record.id!==`${lane}-${slot}`||record.productionPromotion!==false)fail("invalid receipt identity or production policy");
  if(slot===1){if(previous!==null||turn!==lanes[lane][0])fail("invalid first assignment");}
  else {
    if(!previous||previous.lane!==lane||previous.slot!==slot-1||previous.id!==`${lane}-${slot-1}`||previous.productionPromotion!==false)fail("missing or wrong predecessor");
    if(!previous.next||previous.next.lane!==lane||previous.next.slot!==slot||previous.next.turn!==turn)fail("assignment differs from predecessor");
  }
  if(slot===5){
    if(turn!==null||status!=="reviewed"||record.next!==null)fail("review slot only");
    return true;
  }
  if(!lanes[lane].includes(turn)||!["accepted","incomplete","blocked"].includes(status))fail("invalid engineering assignment");
  if(status==="accepted"&&(!Array.isArray(record.evidence)||!record.evidence.some(x=>typeof x==="string"&&x.trim())))fail("acceptance evidence missing");
  const expected=slot===4?{lane,slot:5,turn:null,kind:"review"}:{lane,slot:slot+1,turn:status==="accepted"?lanes[lane][lanes[lane].indexOf(turn)+1]:turn,kind:status==="accepted"?"engineering":"recovery"};
  if(!record.next||Object.keys(expected).some(k=>record.next[k]!==expected[k]))fail("incorrect next assignment");
  return true;
}

export function activationDecision({receipt,receiverStatus,scheduleStatus,budgetRemaining}){
  if(!receipt||!receipt.next)return "terminal";
  if(!Number.isInteger(budgetRemaining)||budgetRemaining<0)throw Error("invalid budget");
  if(budgetRemaining===0)return "budget-exhausted";
  if(!["none","unknown","acknowledged","failed-before-delivery"].includes(receiverStatus))throw Error("invalid receiver status");
  if(!["scheduled","none","unknown"].includes(scheduleStatus))throw Error("invalid schedule status");
  if(receiverStatus==="acknowledged")return "already-acknowledged";
  if(scheduleStatus==="scheduled")return "await-existing-schedule";
  if(receiverStatus==="unknown"||scheduleStatus==="unknown")return "reconcile-before-retry";
  return "request-activation-with-idempotency-key";
}
