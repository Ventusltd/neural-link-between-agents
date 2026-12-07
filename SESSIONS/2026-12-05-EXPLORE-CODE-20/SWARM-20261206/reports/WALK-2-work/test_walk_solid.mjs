// WALK-2: what stops the first-person walker (GE-WALK-STUDY bug 11), in node on TF4's harness (real walk-fps.js,
// stand-in map). node test_walk_solid.mjs <walk-fps.js> [60|20|uneven]
// Blocks are built the way the modules build them: pylons-real.js (pylonsReal, kv, t.u, anchor, lon/lat), substations.js
// (substation, f frame, fence top wire at 2.4 m, rails 1.2 m, a busbar at 5 m), plant.js (designPlant), tables.js (tables),
// and a satellite row (sat), which 202612070054 already stopped at.
import { openWalk } from './walkharness.mjs';
const file = process.argv[2], fps = process.argv[3] || '60';
let pass = 0, fail = 0; const ok = (what, cond, got) => { if (cond) pass++; else fail++; console.log(`${cond ? '  ok  ' : '  FAIL'} ${what}: ${got}`); };
const LAT = 52.2, LON = -1.2, MY = 111257, MX = 68370;          // metres a degree near 52.2 N (close enough for a test)
const at = (x, y) => ({ lon: LON + x / MX, lat: LAT + y / MY });
const M = (a, b) => Math.hypot((b.lon - a.lon) * MX, (b.lat - a.lat) * MY);
// walk north (yaw 0) from local (x0, y0) for ms with W held; returns how far north it got (m) and the word under the cross
function walkNorth(blocks, x0, y0, ms = 30000, yaw = 0) {
  const p = openWalk({ file, fps, ground: () => 50 }); p.win.SIM.blocks.push(...blocks);
  const s = at(x0, y0); p.map.getCenter = () => ({ lng: s.lon, lat: s.lat });
  p.W().enter(); p.W().set({ lon: s.lon, lat: s.lat, yaw }); p.run(200);
  let word = ''; p.key('keydown', 'w');
  const end = p.now + ms; while (p.now < end) { p.frame(); const m = p.statusText().match(/\+\s*(table|fence|pylon leg)\b/); if (m) word = m[1]; }
  p.key('keyup', 'w'); p.run(1500);
  const e = p.W().state(); return { north: (e.lat - LAT) * MY, east: (e.lon - LON) * MX, word, p };
}
const anchorAt = (x, y) => ({ ...at(x, y) });
// a pylon of 400 kV, 30 m north, its line running north (u = [0, 1]): base half-width 6 m, legs at (+-6, 30 +- 6)
const pylon = () => { const t = { ...at(0, 30), u: [0, 1], kv: '400' }; return { pylonsReal: true, id: '400:0:0', kv: '400', ...at(0, 30), anchor: anchorAt(0, 0), lines: [[0, 30, 0, 0, 30, 50]], t }; };
// a substation compound: a 40 m square fence centred 60 m north (so its south side is at y = 40), busbar at 5 m inside
const fenceLines = (cx, cy, h) => { const R = [[cx - h, cy - h], [cx + h, cy - h], [cx + h, cy + h], [cx - h, cy + h], [cx - h, cy - h]], L = [];
  for (let i = 0; i < 4; i++) { const a = R[i], b = R[i + 1]; L.push([a[0], a[1], 2.4, b[0], b[1], 2.4], [a[0], a[1], 1.2, b[0], b[1], 1.2], [a[0], a[1], 0.1, b[0], b[1], 0.1], [a[0], a[1], 0, a[0], a[1], 2.4]); }
  L.push([cx - h + 2, cy, 5, cx + h - 2, cy, 5]); return L; };   // the busbar, overhead
const compound = () => ({ substation: 7, ...at(0, 60), anchor: anchorAt(0, 0), lines: fenceLines(0, 60, 20), f: { cx: 0, cy: 0, ux: 1, uy: 0, hw: 20, hd: 20 } });
const across = (flag, y, z) => ({ [flag]: flag === 'designPlant' ? 'plant 50mw' : flag === 'tables' ? 'farm' : true, ...at(0, 0), anchor: anchorAt(0, 0), lines: [[-50, y, z, 50, y, z]] });

{ const r = walkNorth([pylon()], 0, 0, 40000);
  ok('pylon: walking along its line between the legs passes under the tower', r.north > 45, `reached ${r.north.toFixed(1)} m north (tower at 30 m, legs at +-6 m)`); }
{ const r = walkNorth([pylon()], 6, 0);
  ok('pylon: walking into a leg stops at the leg, and says "pylon leg"', r.north > 22 && r.north < 24.2 && r.word === 'pylon leg', `stopped at ${r.north.toFixed(2)} m (leg footing from 23.5 to 24.5 m, body 0.35 m), word "${r.word}"`); }
{ const r = walkNorth([compound()], 0, 0);
  ok('substation: walking up to its fence from outside stops at the fence, and says "fence"', r.north > 39 && r.north < 39.7 && r.word === 'fence', `stopped at ${r.north.toFixed(2)} m (fence at 40 m), word "${r.word}"`); }
{ const r = walkNorth([compound()], 0, 60, 25000);
  ok('substation: from inside (Walk here at a substation) you can walk out through the fence', r.north > 85, `reached ${r.north.toFixed(1)} m north (fence at 80 m), busbar overhead not a wall`);
  // and back in: blocked, from outside
  const p = r.p; p.W().set({ yaw: 180 }); const a = p.W().state(); p.key('keydown', 'w'); p.run(15000); p.key('keyup', 'w'); p.run(1500); const b = p.W().state();
  ok('substation: once out, the fence stops you coming back in', (b.lat - LAT) * MY > 80 && (b.lat - LAT) * MY < 81, `walked back south to ${((b.lat - LAT) * MY).toFixed(2)} m (fence at 80 m)`); }
for (const [flag, name] of [['designPlant', 'a design (plant.js)'], ['tables', 'a tables.js table'], ['sat', 'a satellite row (as before)']]) {
  const r = walkNorth([across(flag, 20, 1.5)], 0, 0);
  ok(`${name}: a table top across the way stops the walk, and says "table"`, r.north > 19 && r.north < 19.7 && r.word === 'table', `stopped at ${r.north.toFixed(2)} m (top at 20 m), word "${r.word}"`);
}
{ const r = walkNorth([across('designPlant', 20, 8)], 0, 0, 20000);
  ok('nothing overhead stops the walk (a design line at 8 m)', r.north > 25, `reached ${r.north.toFixed(1)} m`); }
console.log(`walk solids at ${fps}: ${pass} passed, ${fail} failed (${file})`);
process.exitCode = fail ? 1 : 0;
