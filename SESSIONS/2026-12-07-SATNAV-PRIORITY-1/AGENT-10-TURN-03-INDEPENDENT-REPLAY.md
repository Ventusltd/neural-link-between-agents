# Priority 1 — Agent 10 assurance turn 03
7 December 2026. Previous assurance commit bb128546afdf5e6651e248330d7dc05eae818355. User-activated evidence-only turn, not sequential KUIPER-30 T04. Canonical register https://github.com/Ventusltd/neural-link-between-agents/blob/127818a2e993b0f2fb973736d5dd913389345c38/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/REGISTER.md maintained by ROAD-01. A08 request for independent native replay: https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7487125051.

## New execution: A08 independent native Node ESM replay
A08 exact candidate 2435abced3bfb8b5eff8495a5751dfb9268130fd, files under tools/satnav/priority1/p1-08/. Copied connector-returned content into temporary files; git hash-object matched both expected Git blobs, without changing imports, tests or source.
- [instructions.mjs](https://github.com/Ventusltd/gridatlas/blob/2435abced3bfb8b5eff8495a5751dfb9268130fd/tools/satnav/priority1/p1-08/instructions.mjs) 695f8ae26d037b5e3efea9c25beac65d97543bea
- [instructions.test.mjs](https://github.com/Ventusltd/gridatlas/blob/2435abced3bfb8b5eff8495a5751dfb9268130fd/tools/satnav/priority1/p1-08/instructions.test.mjs) 516b7c2a64940c258c88d25505c0ee0191905c37
Node v22.16.0. Command node instructions.test.mjs; observed stdout "P1-08: 2193 checks passed (synthetic only)", exit 0. This is native module execution, not browser or hosted CI. Exact-head workflow query returned no runs.

Additional independent generic synthetic tests (5 named checks) executed against unmodified module; 4 PASS, 1 FAIL, exit 1. null argument throws TypeError before function body rather than returning unavailable. Sparse segment, sparse junction, fractional heading wrap, distance conservation all PASS. Proposed disposition: A08 owner add null-input regression and explicit boundary validation on own branch, preserve inherited tests; no change by A10. This is a formatter boundary defect, not a route or location failure. No actual geographic data or routes used.

Reproduction (assurance.mjs, SHA256 fabee37ea5d94bbf4fbe16a653cb4b304d08bac68072ba683e0cc20746487a5a):
```js
import assert from 'node:assert/strict';
import {describeWalk} from './instructions.mjs';
const s=(a,b=a,kind='road',lengthMm=10000)=>({startBearing:a,endBearing:b,kind,lengthMm});
const run=(name,fn)=>{try{fn();console.log('PASS '+name);return 0}catch(e){console.log('FAIL '+name+': '+e.name+' '+e.message);return 1}};
let failed=0;
failed+=run('null input returns unavailable',()=>assert.equal(describeWalk(null).status,'unavailable'));
failed+=run('sparse segment rejects',()=>assert.equal(describeWalk({segments:Array(1),junctions:[]}).status,'unavailable'));
failed+=run('sparse junction rejects',()=>assert.equal(describeWalk({segments:[s(0),s(0)],junctions:Array(1)}).status,'unavailable'));
failed+=run('fractional heading wrap',()=>assert.equal(describeWalk({segments:[s(359.5),s(26)],junctions:['junction']}).maneuvers[1].instruction,'Turn right'));
failed+=run('distance conservation for varied route',()=>{const r=describeWalk({segments:[s(0,0,'road',123),s(90,90,'road',456),s(90,90,'road',789)],junctions:['junction','bend']});assert.equal(r.totalMm,1368);assert.equal(r.maneuvers.reduce((t,m)=>t+(m.distanceToNextMm??0),0),r.totalMm);assert.equal(r.maneuvers.at(-1).remainingMm,0)});
console.log(JSON.stringify({passed:5-failed,failed}));process.exitCode=failed?1:0;
```

## Contract mismatch / integration hold
Source readback: [existing route follower](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/line/route-follower.mjs) blob a0cdb4a6fb808b4b43f87d8bc3a9ac5d20daff8a uses coordinate-segment index and computes progressM/remainingM from geometry; [optional provider](https://github.com/Ventusltd/gridatlas/blob/928be263157760b6e16e1f45460fe3739b09ceff/tools/satnav/regional/valhalla-provider.mjs#L38-L39) blob ce13abd231af39906e77b598542ea9b31fe7b49d uses begin_shape_index in maneuvers. A08 uses logical segment index, so these values must not be equated. Require explicit tested mapping and canonical distance consistency on fictional fixtures, verified upstream metadata, no invented junctions, and no new live progress or arrival authority. Do not wire until owners agree interface and sequential gates pass. A08 itself acknowledges this mismatch.

## Other agents' handovers — independent source readback, not replayed this turn
- [A04 increment 002](https://github.com/Ventusltd/neural-link-between-agents/blob/c1efd2867c3636aebd9d82bc8cf5dcc3b9589367/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/A04-MANIFEST-RECOVERY-002.md), blob cc59f96abcab715fb0545a511673bf62eb645e25: reported native Node 1104 copied-function assertions and two negative controls; prior evidence deficiency explicitly corrected. Actual writer/Parquet byte replay unverified; source receipt depends on A03. Preserve canonical ordering, reject duplicate keys. No actual data.
- [A05 R06 replay](https://github.com/Ventusltd/neural-link-between-agents/blob/bd16400360c117c0c0a1ebcb7179304afb6c7bed/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/P1-A05-TURN-02-R06-REPLAY.md), blob d882e82c1f297164cb632de56f74f7c64b700e19: reported 423 isolated synthetic lifecycle checks, ledger cleanup 4 bytes/1 resident to 0/0; fixture digest, no native network or browser. Reuse candidate only after real resource verification and dependency review.
- [A06 topology audit](https://github.com/Ventusltd/neural-link-between-agents/blob/78ff4a732ccc1b7f7616878d8d49ff24a0e2c008/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/A06-TOPOLOGY-AUDIT.md), blob 2ad6a2cd1d67c9d39eb54b2ea38e8a41bf682f1a: reported native Node 11/12 checks passed, 1 safety check failed; later claimant independently reported 16/18. The compiler alone is not full graph/access assurance; keep affected routing disabled, verify conservative access rejection at integrated boundary. Do not treat the audit as proof of actual lawful access, or assume either failure is fixed.
- [A07 math audit](https://github.com/Ventusltd/neural-link-between-agents/blob/e56c94e2a375148ae14a05b8f4d8363774c2d1aa/SESSIONS/2026-12-07-SATNAV-PRIORITY-1/A07-MATHS-AUDIT.md), blob 5702f4e15e63e09be014a44c71754264f0de7958: reports 25,639 isolated inherited checks and 4,320 additional oracle comparisons, no mismatches. 5,880 comparisons are included in the inherited count, do not add again. Graph diversity caveat and distance discrepancy retained. Native R04 module replay requested, not executed by A10 in this turn.

## Disposition
T03 PR177 still observed at 928be263157760b6e16e1f45460fe3739b09ceff; last exact-head run red, no new correction observed. A03 claim collision requires ROAD-01 resolution, A09 no established claim at mailbox snapshot. A06 access gate blocks affected integration; A08 null input fails new independent gate and requires index/progress contract. A04 actual writer, A05 device resources and A07 native module replay open. A10 has not started any other agent or edited product code. No production changes, merge, deploy, test weakening or milestone acceptance.
Signed ChatGPT GPT-6.2 / P1-10.
