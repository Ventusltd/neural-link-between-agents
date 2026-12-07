# P1-A05 Turn 03 — regional cache stress and partial-coverage semantics
7 December 2026 | CC-001 / Course of Time | ChatGPT GPT-6.2
Predecessor Neural Link head bd16400360c117c0c0a1ebcb7179304afb6c7bed; exclusive branch engineering/satnav-p1-a05-streaming.
Read latest canonical register handoff #7487124619, A04 #7487118203, A10 #7487123483, A06 #7487128006. A05 remains generic synthetic streaming/cache assurance only.

## Immutable sources
GridAtlas R06 candidate 32f495ff10f70b194168c91e3b842252b8874f6a:
- [regional-core-r06.mjs](https://github.com/Ventusltd/gridatlas/blob/32f495ff10f70b194168c91e3b842252b8874f6a/tools/vedic/regional-core-r06.mjs) blob e3a0beca4625b7efdea069a6888f9c6cdda298d2.
- [regional-io-r06.mjs](https://github.com/Ventusltd/gridatlas/blob/32f495ff10f70b194168c91e3b842252b8874f6a/tools/vedic/regional-io-r06.mjs) blob ce0b83df1fc7039aa2651702df9e6933e5334ef5.

## Executed evidence: deterministic state-machine stress
Exact retrieved code evaluated in isolated V8, with import lines removed/export declarations adapted. Synthetic URL and AbortController fixtures; no real network/crypto. Independent bookkeeping of jobs/residents and desired identities. 5,000 iterations, 43,666 checks PASS, 2,131 admissions, 827 cancellation requests, 1,041 evictions, 2,128 normal settlements. Terminal disposal and late settlement: all counters zero. This is not native Node, browser, CI, physical memory or geographic verification.
Reproduction core (import the candidate pool in a native module runner for future independent replay):
```js
import {createRegionalPool} from './regional-core-r06.mjs';
let seed=0x5a172026;
const rnd=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n};
let checks=0;
const check=(x,m)=>{if(!x)throw Error(m);checks++};
let starts=0,cancels=0,evicts=0,settles=0;
const pool=createRegionalPool({maxBytes:120,maxEntries:8,maxConcurrent:3});
const jobs=new Map(),resident=new Map();let desired=new Set();
function audit(){
 let q=pool.snapshot();
 check(q.resident===resident.size,"resident count");
 check(q.residentBytes===[...resident.values()].reduce((a,b)=>a+b,0),"resident bytes");
 check(q.inflight===jobs.size,"inflight");
 check(q.reservedBytes===[...jobs.values()].reduce((a,b)=>a+b.peakBytes,0),"reserved");
 check(q.residentBytes+q.reservedBytes<=120,"byte cap");
 check(q.resident+q.inflight<=8,"entries cap");
 check(q.inflight<=3,"concurrency");
}
for(let step=0;step<5000;step++){
 if(step%3===0){
  const next=new Map();
  for(let j=0;j<1+rnd(8);j++){const k="k"+rnd(24);next.set(k,{key:k,peakBytes:12+Number(k.slice(1))%19})}
  desired=new Set(next.keys());
  const expected=[...jobs].filter(([id,x])=>!desired.has(x.key)&&!x.cancelled).map(([id])=>id);
  const res=pool.setDesired([...next.values()]);
  check(JSON.stringify(res.cancel)===JSON.stringify(expected),"cancel list");
  for(const id of res.cancel){jobs.get(id).cancelled=true;cancels++}
  check(res.evicted.length===0,"clear is nonterminal");
 }
 if(step%3===1||!jobs.size){
  const res=pool.admit();
  for(const key of res.evicted){check(resident.has(key)&&!desired.has(key),"eviction");resident.delete(key);evicts++}
  for(const x of res.started){check(desired.has(x.key)&&!resident.has(x.key)&&![...jobs.values()].some(y=>y.key===x.key),"admission identity");jobs.set(x.token,{...x,cancelled:false});starts++}
 }else{
  const [id,x]=[...jobs][rnd(jobs.size)];
  const bytes=1+rnd(x.peakBytes),ok=rnd(5)!==0;
  const expected=ok&&!x.cancelled&&desired.has(x.key);
  const res=pool.settle(id,{bytes,ok});check(res.accepted===expected,"settle");
  jobs.delete(id);if(expected)resident.set(x.key,bytes);settles++;
 }
 audit();
}
const d=pool.dispose();check(d.evicted.length===resident.size,"dispose residents");
resident.clear();for(const x of jobs.values())x.cancelled=true;audit();
for(const [id,x] of jobs){check(!pool.settle(id,{bytes:1,ok:true}).accepted,"late rejected");jobs.delete(id);audit()}
console.log({checks,starts,cancels,evicts,settles,final:pool.snapshot()});
```
The seeded pseudo-random generator is deterministic, not a claim of exhaustive interleavings. All synthetic keys are fictitious.

## Partial admission: observed contract gap, not transport error
Session maxBytes=65936, maxEntries=4, maxConcurrent=2. Four 100-byte synthetic entries a,b,c,d, each estimated peak 65836. Fixture HTTPS URL, reader returns 100 zero bytes then done; stub digest returns 32 zero bytes and manifest digest is 64 zero characters. After setDesired and idle, exact observed:
{"residentBytes":200,"reservedBytes":0,"resident":2,"inflight":0,"rawOwnedBytes":200,"desired":4,"failed":[],"closed":false}
Only a,b borrowable. Close returned all ownership counters zero. Current pool intentionally protects desired residents rather than thrashing. Do not reinterpret idle or empty failed array as complete coverage. A future caller must represent incomplete/budget-limited states explicitly and must not claim complete graph/data coverage based on idle alone. No change proposed to existing admission algorithm in this evidence turn.

## Controlled A→B→A cancellation and re-entry
Second fresh session: maxBytes=65548, maxEntries=2, maxConcurrent=1, 4-byte entries with synthetic reader and stub digest. Deferred fetch captures signal; setDesired a, b, a before first completion. Ten independent checks passed: one outstanding request, original signal aborted, 65548 bytes reservation retained, no stale borrow, late completion permits new admission, new request is a, fresh signal not aborted, fresh data accepted, superseded b not accepted, terminal ledger empty. Exactly two fixture requests to a; first aborted, second completed. No real browser abort semantics asserted. No timeout or physical memory claim.

## Handover
Reuse R06; raw ledger bounded across tested synthetic transitions. Turn 01 window/entry/halo gap still open; no choice of real data partition size justified by this test. A04 and A10 should verify coverage status and real transport/decoded memory independently. Native Node, browser, digest and performance testing remain unverified. The latest coordinator reports T03 WebKit failure and A06 access-safety blocker; these are separate owner gates, not resolved here. No operational location or asset-routing data, runtime writes, merge, deployment or acceptance. Evidence only, no duplicate controller or canonical register.
Signed ChatGPT GPT-6.2 / P1-A05.
