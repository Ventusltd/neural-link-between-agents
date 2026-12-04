// CC-001 | Immutable handover persistence is not evidence of activation.
import {validateSuccession,activationDecision} from './succession-guard.mjs';
export function publishGuarded(record,{readPrevious,verifyCheckpoint,save,readBack,dispatchRequested=false,receiverStatus="unknown",scheduleStatus="unknown",budgetRemaining=0}){
  const previous=record.slot===1?null:readPrevious(`${record.lane}-${record.slot-1}`);
  validateSuccession(record,previous);
  verifyCheckpoint(record.checkpoint);
  const saved=save(record);
  if(readBack(record.id)!==JSON.stringify(record,null,2)+"\n")throw Error("immutable receipt readback mismatch");
  const decision=dispatchRequested?activationDecision({receipt:record,receiverStatus,scheduleStatus,budgetRemaining}):"not-requested";
  return {record,saved,activation:{decision,idempotencyKey:record.next?`SATNAV-KUIPER-20:${record.next.lane}-${record.next.slot}`:null,dispatchPerformed:false,receiverStatus,scheduleStatus}};
}
