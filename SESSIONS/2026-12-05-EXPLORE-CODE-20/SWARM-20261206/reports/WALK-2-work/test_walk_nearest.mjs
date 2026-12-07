// WALK-2: the nearest pylon and substation line under the cross in first person (after TF7's finding), in node on TF4's
// harness (real walk-fps.js, stand-in map). node test_walk_nearest.mjs <walk-fps.js> [60|20|uneven]
import { openWalk } from './walkharness.mjs';
const file = process.argv[2], fps = process.argv[3] || '60';
let pass = 0, fail = 0; const ok = (what, cond, got) => { if (cond) pass++; else fail++; console.log(`${cond ? '  ok  ' : '  FAIL'} ${what}: ${got}`); };
const LAT = 52.2, LON = -1.2, MY = 111272, MX = 68372;
const at = (x, y) => ({ lon: LON + x / MX, lat: LAT + y / MY });
function open(pylons, subs) {
  const p = openWalk({ file, fps, ground: () => 50 });
  // a stand-in for pylons-real.js's own API: lines by voltage with their bounding boxes, and towersOf(kv, line)
  if (pylons) { const lines = {}, runs = {};
    for (const t of pylons) { (runs[t.kv] = runs[t.kv] || []).push(t); }
    for (const kv in runs) { const T = runs[kv]; lines[kv] = [{ bbox: [Math.min(...T.map(t => t.lon)), Math.min(...T.map(t => t.lat)), Math.max(...T.map(t => t.lon)), Math.max(...T.map(t => t.lat))], coords: [] }]; }
    p.win.__pylonsReal = { lines, towersOf: (kv, li) => runs[kv], live: new Map(), fps: () => 1 }; }
  p.win.SIM.blocks.push(...(subs || []));
  const s = at(0, 0); p.map.getCenter = () => ({ lng: s.lon, lat: s.lat });
  p.W().enter(); p.W().set({ yaw: 0 }); p.run(1500); return p;
}
const words = p => (p.statusText().match(/nearest[^+]*?straight-line distances/) || [''])[0];
{ // a mapped tower 60 m north and 60 m west (85 m ahead-left), an infill tower farther; a 132 kV compound 1.2 km east
  const pylons = [{ ...at(-60, 60), kv: '400', est: false, pylonsReal: true }, { ...at(300, 300), kv: '275', est: true, pylonsReal: true }];
  const subs = [{ substation: 3, ...at(1200, 0), kv: [132, 33], f: { cx: 0, cy: 0, ux: 1, uy: 0, hw: 30, hd: 20 }, lines: [] }];
  const p = open(pylons, subs), w = words(p);
  ok('the nearest pylon: voltage, straight-line distance, which way, and how its position is known', /nearest pylon 400 kV, 85 m ahead-left \(assumed at a mapped vertex\)/.test(w), w);
  ok('the nearest substation (Substations on): its voltages, distance in km, which way', /nearest substation 132\/33 kV, 1\.2 km right/.test(w), w);
  ok('labelled as straight-line distances, and no name anywhere', /straight-line distances$/.test(w) && !/[A-Z][a-z]+ [A-Z][a-z]+/.test(w.replace(/^nearest/, '')), w);
  p.W().set({ yaw: 270 }); p.run(1500);
  ok('turning to face west, the same tower is ahead-right and the substation behind', /85 m ahead-right/.test(words(p)) && /1\.2 km behind/.test(words(p)), words(p));
}
{ // an infill tower nearest
  const p = open([{ ...at(0, -40), kv: '132', est: true, pylonsReal: true }], []), w = words(p);
  ok('an infill tower is said to be an estimated position', /nearest pylon 132 kV, 40 m behind \(estimated position\)/.test(w), w);
}
{ // standing under a tower: 'here', not a distance
  const p = open([{ ...at(1, 1), kv: '275', est: false, pylonsReal: true }], []), w = words(p);
  ok('standing under a tower: "here", not 0 m', /nearest pylon 275 kV, here \(assumed at a mapped vertex\)/.test(w) && !/ 0 m/.test(w), w);
}
{ // a tower more than 3 km away is not said
  const p = open([{ ...at(0, 3500), kv: '400', est: false, pylonsReal: true }], []), all = p.statusText();
  ok('a tower more than 3 km away: nothing said', !/nearest pylon/.test(all), all.slice(0, 120));
}
{ // nothing drawn: nothing said, never 0 m
  const p = open(null, []), all = p.statusText();
  ok('nothing drawn near: no nearest line and no 0 m', !/nearest/.test(all) && !/ 0 m /.test(all), all.slice(0, 160));
}
console.log(`walk nearest at ${fps}: ${pass} passed, ${fail} failed (${file})`);
process.exitCode = fail ? 1 : 0;
