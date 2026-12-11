import {createRequire} from 'node:module';
import {readFile,writeFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const base=pathToFileURL('D:/githubfiles/.worktrees/gridatlas-cc001-national-satnav/tools/satnav/regional/');
const proj4=createRequire(new URL('package.json',base))('proj4');
const {openCc001Satnav}=await import(new URL('cc001-satnav.mjs',base));
const load=async name=>JSON.parse(await readFile(new URL(name,import.meta.url)));
const candidates=await load('nav-turn-junction-canaries.json');
const bodies=new Map();
const fetcher=async (url,options)=>{
  if (!bodies.has(url)) {
    const response=await fetch(url,options);
    if (!response.ok) return response;
    bodies.set(url,await response.arrayBuffer());
  }
  return new Response(bodies.get(url));
};
const {route}=await openCc001Satnav({manifest:await load('published-manifest.json'),proj4,fetcher});
let id=0;
const activate=(origin,target)=>{
 const requestId=++id;
 return route({origin,target,requestId,revision:requestId,crs:'EPSG:27700',mode:'walking',objective:'shortest'});
};
for (const c of candidates) {
 const initial=await activate(c.points[0],c.points.at(-1));
 if(!initial.eligible||JSON.stringify(initial.geometry.coordinates)!==JSON.stringify(c.points)) continue;
 for (const detour of c.detours) {
   const adapted=await activate(detour,c.points.at(-1));
   if(!adapted.eligible || JSON.stringify(adapted.geometry.coordinates[0])!==JSON.stringify(detour)) continue;
   let out={sourceWayId:c.sourceWayId,nodeIds:c.nodeIds,points:c.points,first:c.first,second:c.second,angle:c.angle,detour,initial,adapted};
   await writeFile(new URL('nav-turn-junction-live-case.json',import.meta.url),JSON.stringify(out,null,2)+'\n');
   console.log(JSON.stringify(out,null,2));
   process.exit(0);
 }
}
process.exitCode=1;
