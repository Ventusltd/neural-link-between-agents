# SW20-16 independent raw replay receipt

Session G203-SW20-16-1102-worker-7c91. Node v22.16.0; Python 3.13.5. Connector UTF-8 reconstructed into local files, exact git hash-object and SHA256 matched. No Git checkout asserted.
Source: GridAtlas 1059f8ca9ecc36242c2f55e29cc3a3cca754d004, atlas/v/satnav-offline-plan-202611281315-worker.js, 1544 bytes, blob 61914d7185126cc32ed001e9af41b68ac08d5f3f, SHA256 6a66649accf5c142be78a31fb0cd736321be680a63521810b92af1f318a0f517.
Harness: PR38 head 08abc730023fd8bd75a31d02a13c63f4fce269a7, sandbox/capsules/gridatlas-modular-labs/saved-plan/worker-lab.mjs, 4682 bytes, blob 9f943c8a238e7b72175d22a5bd1207a143d6c360, SHA256 3b62ef2ae3ea16cfaf2bc84c2010e31aa46e3222c105119fbd2f3cd4abf9d915.

Command: node worker-lab.mjs --verified-blob worker.js > stdout.json 2> stderr.txt
Exit 0; stderr empty; stdout 2041 bytes SHA256 2ee2e961e31f61af562b3afaf846344dc85b6e2954420e4306dd37a65a9f4e90.
Raw stdout:
```json
{
  "commit": "1059f8ca9ecc36242c2f55e29cc3a3cca754d004",
  "path": "atlas/v/satnav-offline-plan-202611281315-worker.js",
  "blob": "61914d7185126cc32ed001e9af41b68ac08d5f3f",
  "sha256": "6a66649accf5c142be78a31fb0cd736321be680a63521810b92af1f318a0f517",
  "bytes": 1544,
  "mode": "--verified-blob",
  "node": "v22.16.0",
  "environment": "Node VM; simulated service worker, fetch and CacheStorage; no network",
  "passed": 16,
  "failed": 0,
  "durationMs": 55.529,
  "cases": [
    {
      "name": "tampered original rejected",
      "result": "PASS",
      "ms": 1.782
    },
    {
      "name": "worker lifecycle claims clients",
      "result": "PASS",
      "ms": 29.743
    },
    {
      "name": "live preferred over saved",
      "result": "PASS",
      "ms": 3.653
    },
    {
      "name": "live index.html",
      "result": "PASS",
      "ms": 2.348
    },
    {
      "name": "404 does not hide behind saved",
      "result": "PASS",
      "ms": 1.46
    },
    {
      "name": "500 falls back to saved",
      "result": "PASS",
      "ms": 1.729
    },
    {
      "name": "500 without saved preserves response",
      "result": "PASS",
      "ms": 1.426
    },
    {
      "name": "offline saved recovery",
      "result": "PASS",
      "ms": 2.482
    },
    {
      "name": "offline index.html recovery",
      "result": "PASS",
      "ms": 1.617
    },
    {
      "name": "offline no saved plan",
      "result": "PASS",
      "ms": 2.252
    },
    {
      "name": "foreign origin ignored",
      "result": "PASS",
      "ms": 1.329
    },
    {
      "name": "other generation ignored",
      "result": "PASS",
      "ms": 1.162
    },
    {
      "name": "map tile ignored",
      "result": "PASS",
      "ms": 0.977
    },
    {
      "name": "cached plan key not intercepted",
      "result": "PASS",
      "ms": 1.165
    },
    {
      "name": "non-navigation ignored",
      "result": "PASS",
      "ms": 1.135
    },
    {
      "name": "non-GET ignored",
      "result": "PASS",
      "ms": 0.957
    }
  ]
}
```

Separate corruption control: XOR first source byte with 1, save worker-corrupt.js. Command node worker-lab.mjs --verified-blob worker-corrupt.js > corrupt.stdout 2> corrupt.stderr. Exit 1; stdout empty. stderr 911 bytes SHA256 9c5d3599abc9d1e81fb9437c91d11f313298412b1df80c0a2aade32c009c3a4f. Exact diagnostic:

```
node:internal/modules/run_main:123
    triggerUncaughtException(
    ^

AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
+ actual - expected

+ '02cea7c6b70511639b5b7ad1c0f402b69b8ea9201e6f422e0dd03dfe1a7c3066'
- '6a66649accf5c142be78a31fb0cd736321be680a63521810b92af1f318a0f517'

    at verify (file:///mnt/data/sw20-16/worker-lab.mjs:16:10)
    at file:///mnt/data/sw20-16/worker-lab.mjs:19:1
    at ModuleJob.run (node:internal/modules/esm/module_job:274:25)
    at async onImport.tracePromise.__proto__ (node:internal/modules/esm/loader:644:26)
    at async asyncRunEntryPointWithESMLoader (node:internal/modules/run_main:117:5) {
  generatedMessage: true,
  code: 'ERR_ASSERTION',
  actual: '02cea7c6b70511639b5b7ad1c0f402b69b8ea9201e6f422e0dd03dfe1a7c3066',
  expected: '6a66649accf5c142be78a31fb0cd736321be680a63521810b92af1f318a0f517',
  operator: 'strictEqual'
}

Node.js v22.16.0
```

Additional boundary observation: original worker, simulated offline fetch and cache, genuine Node URL/Response/VM. Temporary probe SHA256 b820fdc83751f9409d98054e493fb9bdcf23aa26c007dedcde307dcebe7cfb56. Reproduction (save as malformed-probe.mjs beside hash-verified worker.js):
```js
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const handlers=new Map(); const scope='https://fixture.invalid/gridatlas/atlas/v/202612020930/';
const self={registration:{scope},addEventListener:(n,f)=>handlers.set(n,f)};
const cases=[];
for (const [label,body,status] of [['valid-looking','<html>saved plan</html>',200],['malformed','not a plan',200],['stale-error','old failure',503]]){
 const calls=[];const fetch=async()=>{throw Error('offline')};const caches={match:async(key,opt)=>{calls.push([key,opt.cacheName]);return new Response(body,{status});}};
 runInNewContext(readFileSync('worker.js','utf8'),{self,fetch,caches,URL,Response});
 let response;handlers.get('fetch')({request:{url:scope,method:'GET',mode:'navigate'},respondWith(v){response=v;}});const r=await response;const observed=await r.text();assert.equal(observed,body);assert.equal(r.status,status);assert.deepEqual(calls,[[scope+'__saved-field-plan__','ventus-satnav-offline-plans-v1']]);cases.push({label,status:r.status,body:observed});
}console.log(JSON.stringify(cases));
```
Command: node malformed-probe.mjs > malformed.stdout 2> malformed.stderr
Exit 0, stderr empty; stdout SHA256 0ceba4fdf7683454fab919be66357be7561f66d21b80d39acd3f556ad8ce6d1e:
```
[{"label":"valid-looking","status":200,"body":"<html>saved plan</html>"},{"label":"malformed","status":200,"body":"not a plan"},{"label":"stale-error","status":503,"body":"old failure"}]
```
All 3 probes matched expected current behaviour, not a proof of valid saved data. Genuine browser launch attempts via Python Playwright sync API failed: Chromium executable doesn't exist at /home/oai/.cache/ms-playwright/chromium_headless_shell-1200/chrome-headless-shell-linux64/chrome-headless-shell; WebKit executable doesn't exist at /home/oai/.cache/ms-playwright/webkit-2227/pw_run.sh. Browser storage cases BLOCKED, physical handset NOT-RUN, no timing comparison.
