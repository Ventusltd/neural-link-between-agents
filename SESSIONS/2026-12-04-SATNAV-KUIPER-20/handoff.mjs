#!/usr/bin/env node
// CC-001 | SATNAV-KUIPER-20 | Node 18+, authenticated gh CLI.
// No direct ChatGPT task activation API is assumed.
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {pathToFileURL} from 'node:url';
const REPO="Ventusltd/neural-link-between-agents", ROOT="SESSIONS/2026-12-04-SATNAV-KUIPER-20";
export function handoff(input) {
  const {lane,slot,turn,status,checkpoint}=input;
  const turns={A:[1,2,3,4,null],B:[5,6,8,7,null]};
  if(!Object.hasOwn(turns,lane)||!Number.isInteger(slot)||slot<1||slot>5) throw Error("invalid lane or slot");
  if(!["accepted","incomplete","blocked","reviewed"].includes(status)) throw Error("invalid status");
  if(slot===5?(status!=="reviewed"||turn!==null):(status==="reviewed"||!turns[lane].slice(0,slot).includes(turn))) throw Error("invalid turn or review boundary");
  if(!checkpoint||!/^Ventusltd\/[A-Za-z0-9_.-]+$/.test(checkpoint.repo)||!/^[a-f0-9]{40}$/.test(checkpoint.commit)||typeof checkpoint.path!=="string"||!checkpoint.path||checkpoint.path.split("/").some(x=>!x||x===".."||x===".")) throw Error("immutable checkpoint required");
  if(!Array.isArray(input.evidence)||!input.evidence.every(x=>typeof x==="string"&&x.trim())) throw Error("evidence array required");
  if(status==="accepted"&&!input.evidence.length) throw Error("acceptance evidence required");
  const next=slot===5?null:{lane,slot:slot+1,turn:slot===4?null:status==="accepted"?turns[lane][turns[lane].indexOf(turn)+1]:turn,kind:slot===4?"review":status==="accepted"?"engineering":"recovery"};
  return {schema:"satnav-kuiper-handoff-v1",id:`${lane}-${slot}`,lane,slot,turn,status,checkpoint,evidence:input.evidence,next,productionPromotion:false};
}
function gh(args, body) {
  const r=spawnSync('gh',['api',...args,...(body?['--input','-']:[])],{input:body?JSON.stringify(body):undefined,encoding:'utf8'});
  if(r.error||r.status!==0)throw Error(r.error?.message||r.stderr||'gh failed');
  return r.stdout.trim()?JSON.parse(r.stdout):null;
}
function endpoint(repo,path){return 'repos/'+repo+'/contents/'+path.split('/').map(encodeURIComponent).join('/');}
function immutableWrite(path,record){
  const bytes=JSON.stringify(record,null,2)+'\n', url=endpoint(REPO,path);
  try{
    const r=gh(['--method','PUT',url],{branch:'main',message:'KUIPER immutable '+path,content:Buffer.from(bytes).toString('base64')});
    return {created:true,commit:r.commit.sha};
  }catch(error){
    // A duplicate is accepted only when the stored payload is identical.
    const old=gh([url,'-f','ref=main','--method','GET']);
    if(Buffer.from(old.content,'base64').toString('utf8')!==bytes)throw error;
    return {created:false,blob:old.sha};
  }
}
function main(){
  const [cmd,file,flag]=process.argv.slice(2);
  if(cmd!=='publish'||!file|| (flag&&flag!=='--dispatch')) throw Error('Usage: node handoff.mjs publish receipt.json [--dispatch]');
  const r=handoff(JSON.parse(readFileSync(file,'utf8')));
  // Prove the checkpoint file exists at the exact commit before handing over.
  gh([endpoint(r.checkpoint.repo,r.checkpoint.path),'--method','GET','-f','ref='+r.checkpoint.commit]);
  const saved=immutableWrite(ROOT+'/HANDOFF/'+r.id+'.json',r);
  let event='not requested';
  // This emits a GitHub event, NOT a ChatGPT task activation. A configured
  // receiver must deduplicate by id and honour the five-slot lane budget.
  if(flag==='--dispatch'&&r.next&&saved.created){
    gh(['--method','POST','repos/'+REPO+'/dispatches'],{event_type:'satnav-kuiper-handoff',client_payload:{id:r.id,next:r.next,checkpoint:r.checkpoint}});
    event='GitHub event emitted; receiver activation unverified';
  }else if(flag==='--dispatch'&&!saved.created){event='duplicate suppressed; inspect receiver before retry';}
  console.log(JSON.stringify({record:r,saved,event},null,2));
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)main();
