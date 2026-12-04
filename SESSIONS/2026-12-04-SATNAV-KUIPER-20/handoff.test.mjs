import assert from 'node:assert/strict';
import {handoff} from './handoff.mjs';
const fixtures={"lane":"A","slot":1,"turn":1,"status":"incomplete","checkpoint":{"repo":"Ventusltd/neural-link-between-agents","commit":"f78e70ed3e0c600626b8659c609e39d957f546e6","path":"SESSIONS/2026-12-04-SATNAV-KUIPER-20/AGENT-A-INVENTORY.json"},"evidence":[]};
const cases=[
()=>handoff({...fixtures,slot:2,status:'accepted',evidence:['recovered turn 1']}).next.turn===2,
()=>handoff({...fixtures,lane:'B',slot:3,turn:5,status:'accepted',evidence:['recovered turn 5']}).next.turn===6,()=>handoff(fixtures).next.turn===1,
()=>handoff({...fixtures,status:"accepted",evidence:["test receipt"]}).next.turn===2,
()=>handoff({...fixtures,lane:"B",turn:5,status:"accepted",evidence:["test receipt"]}).next.turn===6,
()=>handoff({...fixtures,slot:4,turn:1}).next.kind==="review",
()=>handoff({...fixtures,slot:5,turn:null,status:"reviewed"}).next===null,
()=>{try{handoff({...fixtures,slot:6});return false}catch{return true}},
()=>{try{handoff({...fixtures,status:"accepted"});return false}catch{return true}},
()=>{try{handoff({...fixtures,checkpoint:{...fixtures.checkpoint,commit:"main"}});return false}catch{return true}},
()=>{try{handoff({...fixtures,slot:5,turn:4,status:"accepted"});return false}catch{return true}},
()=>{try{handoff({...fixtures,checkpoint:{...fixtures.checkpoint,path:"../x"}});return false}catch{return true}}];
for(const [i,t] of cases.entries())assert.equal(t(),true,'case '+(i+1));
console.log(cases.length+' passed');
