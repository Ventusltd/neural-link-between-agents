import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
// Evidence-only generic fictional tabular fixture; not a product writer or Parquet implementation.
const hash=b=>createHash('sha256').update(b).digest('hex');
function encode(rows){
  const seen=new Set();
  const tuples=rows.map(r=>{
    if(!r||Object.keys(r).length!==3||!['id','label','amount'].every(k=>Object.hasOwn(r,k))||!Number.isSafeInteger(r.id)||typeof r.label!=='string'||!(r.amount===null||Number.isSafeInteger(r.amount)))throw new TypeError('invalid fixture row');
    if(seen.has(r.id))throw new TypeError('duplicate id');
    seen.add(r.id);return [r.id,r.label,r.amount];
  }).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
  return Buffer.from(JSON.stringify([['id','label','amount'],tuples]),'utf8');
}
let state=71402;function rand(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state;}
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){const j=rand()%(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const sample=Array.from({length:128},(_,id)=>({id,label:`fiction-${id}`,amount:id%5===0?null:id*13}));
const canonical=encode(sample);let permutationChecks=0,negativeChecks=0,mutationChecks=0;
for(let i=0;i<1000;i++){
  const perm=shuffle(sample).map(r=>Object.fromEntries(shuffle(Object.entries(r))));
  assert.deepEqual(encode(perm),canonical);permutationChecks++;
}
for(const bad of [[...sample,sample[0]], [{id:1,label:'x'}], [{id:1,label:'x',amount:0,extra:true}], [{id:1,label:'x',amount:undefined}], [{id:1,label:'x',amount:NaN}], [{id:1.5,label:'x',amount:0}], [{id:1,label:1,amount:0}], [{id:1,label:'x',amount:Infinity}]]){assert.throws(()=>encode(bad),TypeError);negativeChecks++;}
for(let i=0;i<sample.length;i++){
  const changed=sample.map((r,j)=>j===i?{...r,label:r.label+'!'}:r);
  assert.notEqual(hash(encode(changed)),hash(canonical));mutationChecks++;
}
assert.notDeepEqual(encode([{id:1,label:'a',amount:null}]),encode([{id:1,label:'a',amount:0}]));mutationChecks++;
console.log(JSON.stringify({permutationChecks,negativeChecks,mutationChecks,total:permutationChecks+negativeChecks+mutationChecks,rows:sample.length,bytes:canonical.length,sha256:hash(canonical)}));
