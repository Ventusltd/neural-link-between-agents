# SW20-16 supplementary worker boundary replay — X7 raw receipt

Source: https://github.com/Ventusltd/gridatlas/blob/1059f8ca9ecc36242c2f55e29cc3a3cca754d004/atlas/v/satnav-offline-plan-202611281315-worker.js
Connector UTF-8 content reconstructed locally; wc -c 1544, SHA256 6a66649accf5c142be78a31fb0cd736321be680a63521810b92af1f318a0f517, git hash-object 61914d7185126cc32ed001e9af41b68ac08d5f3f.
Node v22.16.0, Linux x86_64. Harness 1861 bytes, SHA256 2d626f4594e6f43ca256a0409be7e210d544ce205c1e33dc410be54b8346e799, Git blob 59d042ac3615dca6c88550100701c0c351f1a8a0. Save code below as boundary.mjs with LF and trailing newline, original source as worker.js.

Command: node boundary.mjs worker.js >stdout.txt 2>stderr.txt
Exit 0; 6 matched observations (not 6 product acceptance passes). stderr 0 bytes, stdout 1344 bytes SHA256 37234939ad8dedc2ea121c513170d60541a20cbc4acba519a686378762b31135.

```js
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const source=readFileSync(process.argv[2]);
assert.equal(source.length,1544);
assert.equal(createHash('sha256').update(source).digest('hex'),'6a66649accf5c142be78a31fb0cd736321be680a63521810b92af1f318a0f517');
const scope='https://fixture.invalid/gridatlas/atlas/v/202612020930/';
async function run(name,cache,online,expected){
  const handlers=new Map(),calls=[];
  runInNewContext(source.toString(),{URL,Response,self:{registration:{scope},addEventListener:(n,f)=>handlers.set(n,f)},fetch:async()=>{calls.push('fetch');if(online===null)throw Error('offline');return new Response('online',{status:online});},caches:{match:async(k,o)=>{calls.push([k,o.cacheName]);if(cache==='reject')throw Error('cache read failed');if(cache==='missing')return undefined;return new Response(cache,{status:200});}}});
  let p;handlers.get('fetch')({request:{url:scope,mode:'navigate',method:'GET'},respondWith:x=>{p=x}});
  let actual;try{let r=await p;actual={status:r.status,body:await r.text()}}catch(e){actual={rejected:e.message}};
  assert.deepEqual(actual,expected);console.log(JSON.stringify({name,actual,calls,observation:'matched'}));
}
await run('healthy cached plan','<html>saved</html>',null,{status:200,body:'<html>saved</html>'});
await run('malformed cached payload','not a plan',null,{status:200,body:'not a plan'});
await run('cache read rejects offline','reject',null,{rejected:'cache read failed'});
await run('cache read rejects after HTTP 500','reject',500,{rejected:'cache read failed'});
await run('no cached copy','missing',null,{status:503,body:'This version has no saved field plan on this device.'});
await run('online 404 does not consult cache','reject',404,{status:404,body:'online'});
```

Raw stdout:
```jsonl
{"name":"healthy cached plan","actual":{"status":200,"body":"<html>saved</html>"},"calls":["fetch",["https://fixture.invalid/gridatlas/atlas/v/202612020930/__saved-field-plan__","ventus-satnav-offline-plans-v1"]],"observation":"matched"}
{"name":"malformed cached payload","actual":{"status":200,"body":"not a plan"},"calls":["fetch",["https://fixture.invalid/gridatlas/atlas/v/202612020930/__saved-field-plan__","ventus-satnav-offline-plans-v1"]],"observation":"matched"}
{"name":"cache read rejects offline","actual":{"rejected":"cache read failed"},"calls":["fetch",["https://fixture.invalid/gridatlas/atlas/v/202612020930/__saved-field-plan__","ventus-satnav-offline-plans-v1"]],"observation":"matched"}
{"name":"cache read rejects after HTTP 500","actual":{"rejected":"cache read failed"},"calls":["fetch",["https://fixture.invalid/gridatlas/atlas/v/202612020930/__saved-field-plan__","ventus-satnav-offline-plans-v1"]],"observation":"matched"}
{"name":"no cached copy","actual":{"status":503,"body":"This version has no saved field plan on this device."},"calls":["fetch",["https://fixture.invalid/gridatlas/atlas/v/202612020930/__saved-field-plan__","ventus-satnav-offline-plans-v1"]],"observation":"matched"}
{"name":"online 404 does not consult cache","actual":{"status":404,"body":"online"},"calls":["fetch"],"observation":"matched"}
```
Negative control: XOR first byte of worker.js with 1 and save corrupt.js. Command node boundary.mjs corrupt.js >corrupt.stdout 2>corrupt.stderr. Exit 1, stdout 0 bytes, stderr 849 bytes. Actual hash 02cea7c6b70511639b5b7ad1c0f402b69b8ea9201e6f422e0dd03dfe1a7c3066 differs from expected source hash; AssertionError at boundary.mjs:7:8 before scenarios. No browser or physical device. No elapsed or memory measurement. Original bytes unmodified.
