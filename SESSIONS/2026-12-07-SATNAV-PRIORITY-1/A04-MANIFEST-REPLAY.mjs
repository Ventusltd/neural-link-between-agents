import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
// Copied verbatim from GridAtlas 928be263157760b6e16e1f45460fe3739b09ceff
export function tileIdentity({dataset,revision,crs,pitch,origin=[0,0],i,j,representation}){
 const fields=[dataset,revision,crs,representation];if(fields.some(v=>typeof v!=="string"||!v.length)||!Array.isArray(origin)||origin.length!==2||!origin.every(Number.isFinite)||!Number.isFinite(pitch)||pitch<=0||!Number.isSafeInteger(i)||!Number.isSafeInteger(j))throw RangeError("tile identity");
 return JSON.stringify(["vedic.tile.v1",...fields,pitch,...origin,i,j]);
}
let n=0; const check=(f)=>{f();n++};
const base={dataset:'synthetic',revision:'r1',crs:'local-metres',pitch:2048,origin:[0,0],i:0,j:0,representation:'test'};
check(()=>assert.equal(tileIdentity(base),tileIdentity({...base})));
for(const [k,v] of Object.entries({dataset:'other',revision:'r2',crs:'other-crs',pitch:4096,origin:[1,0],i:-1,j:-1,representation:'other'}))check(()=>assert.notEqual(tileIdentity(base),tileIdentity({...base,[k]:v})));
for(const patch of [{pitch:0},{i:1.5},{revision:''},{origin:[Infinity,0]}])check(()=>assert.throws(()=>tileIdentity({...base,...patch}),RangeError));
const ids=new Set();for(let i=-16;i<=16;i++)for(let j=-16;j<=16;j++){let id=tileIdentity({...base,i,j});check(()=>assert(!ids.has(id)));ids.add(id)}
const digest=x=>createHash('sha256').update(x).digest('hex');
const build=rows=>{const bytes=Buffer.from(JSON.stringify([...rows].sort((a,b)=>a.id-b.id)));return {bytes:bytes.length,sha256:digest(bytes)}};
const rows=[{id:3},{id:1},{id:2}];check(()=>assert.deepEqual(build(rows),build([...rows].reverse())));check(()=>assert.notEqual(build(rows).sha256,build([{id:4},...rows]).sha256));
console.log(JSON.stringify({assertions:n,uniqueTileIds:ids.size}));
// Negative controls: generic serializer, not a product defect.
const bad1=[{id:1,value:'a'},{id:1,value:'b'}];
assert.notDeepEqual(build(bad1),build([...bad1].reverse()));
assert.notDeepEqual(build([{id:1,value:'a'}]),build([{value:'a',id:1}]));
console.log(JSON.stringify({negativeControls:2,duplicateSortKeyOrderDependent:true,objectFieldOrderDependent:true}));
