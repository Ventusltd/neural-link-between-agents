// V2-G: the bar's Walk labelled "Glide" changes words only. Node, no browser: TF7's harness (tf7harness.mjs, WALK-2's copy
// with once('moveend')) runs each build's own overlay.html movement block and mod/walk-fps.js against a stand-in map.
//   node test_glide_twin.mjs <parent build folder> <child build folder> [fps]
// One scripted session is played on both builds, frame for frame: the bar's button, keys W and Shift, keys 1 2 3, the
// joystick with a cancelled touch, first person (its button), walking, then the bar's button pressed while walking.
// After every step it records the mode, the lit buttons, the camera (centre, zoom, pitch, bearing), first person's state
// and the words in #spd and #info. Every number must be identical in the two builds; every word must be identical except
// the expected renames. Then the absolute values: the glide is pitch 80, zoom 18.5, 10 m/s (30 with Shift).
// Last line: "glide twin: N passed, M failed". Exit 1 on any failure.
import { openBuild } from './tf7harness.mjs';
import fsMod from 'node:fs';
import vmMod from 'node:vm';
const [OLD, NEW] = [process.argv[2], process.argv[3]], FPS = Number(process.argv[4] || 60);
let pass = 0, fail = 0; const ok = (what, cond, got) => { if (cond) pass++; else fail++; console.log(`${cond ? '  ok  ' : '  FAIL'} ${what}${got === undefined ? '' : ': ' + got}`); };

function session(dir) {
  const p = openBuild(dir, { center: [-1.78, 51.215], zoom: 15, pitch: 55, bearing: -20, maxZoom: 20 });
  const snaps = [];
  const snap = name => {
    const s = p.st, w = p.walk();
    snaps.push({ name, mode: p.pageMode(), lit: p.lit().join(','), lng: s.center.lng, lat: s.center.lat, zoom: s.zoom, pitch: s.pitch, bearing: s.bearing,
      fps: { on: w.on, lon: w.lon, lat: w.lat, yaw: w.yaw, pitch: w.pitch, eyeZ: w.eyeZ, loop: w.loop },
      spd: p.byId.spd.textContent, info: p.byId.info.textContent, camLog: p.log.length });
  };
  const run = ms => p.run(ms, FPS);
  run(500); snap('start');
  p.click('walk'); run(1000); snap('bar button pressed');
  const a = [p.st.center.lng, p.st.center.lat];
  p.key('w', 'down'); run(2000); p.key('w', 'up'); run(300); snap('2 s of W');
  const d1 = p.dist(a, [p.st.center.lng, p.st.center.lat]);
  const b = [p.st.center.lng, p.st.center.lat];
  p.key('Shift', 'down'); p.key('w', 'down'); run(1000); snap('W with Shift'); p.key('w', 'up'); p.key('Shift', 'up'); run(300); snap('Shift released');
  const d2 = p.dist(b, [p.st.center.lng, p.st.center.lat]);
  const j = p.byId.joy.rect, jx = j.left + j.width / 2, jy = j.top + j.height * 0.08;
  p.pointer('joy', 'pointerdown', jx, jy); p.pointer('joy', 'pointermove', jx, jy); run(1000); snap('joystick pushed');
  p.pointer('joy', 'pointercancel', jx, jy); const c = [p.st.center.lng, p.st.center.lat]; run(1500); snap('touch cancelled');
  const d3 = p.dist(c, [p.st.center.lng, p.st.center.lat]);
  p.key('2'); run(1000); snap('key 2'); p.key('1'); run(1000); snap('key 1'); p.key('3'); run(1000); snap('key 3'); p.key('1'); run(1000); snap('key 1 again');
  p.click('walk-fps'); run(1500); snap('first person on');
  p.key('w', 'down'); run(2000); p.key('w', 'up'); run(1500); snap('first person: 2 s of W');
  p.click('walk'); run(1500); snap('bar button pressed while walking');
  p.click('walk-fps'); run(1500); p.key('v'); run(1500); snap('first person, then V');
  return { snaps, d1, d2, d3 };
}

const o = session(OLD), n = session(NEW);
const NUM = ['mode', 'lit', 'lng', 'lat', 'zoom', 'pitch', 'bearing', 'camLog'];
const RENAMES = [['walk · ', 'glide · '], ['V, or Walk, Drone or Map, to leave', 'V, or Glide, Drone or Map, to leave']];
const renamed = t => RENAMES.reduce((s, [a, b]) => s.split(a).join(b), t);
ok('the same steps were played on both', o.snaps.length === n.snaps.length && o.snaps.length > 10, `${o.snaps.length} and ${n.snaps.length}`);
let numDiff = [], wordDiff = [];
o.snaps.forEach((s, i) => {
  const t = n.snaps[i];
  for (const k of NUM) if (s[k] !== t[k]) numDiff.push(`${s.name}: ${k} ${s[k]} vs ${t[k]}`);
  if (JSON.stringify(s.fps) !== JSON.stringify(t.fps)) numDiff.push(`${s.name}: first person ${JSON.stringify(s.fps)} vs ${JSON.stringify(t.fps)}`);
  for (const k of ['spd', 'info']) if (renamed(s[k]) !== t[k]) wordDiff.push(`${s.name}: ${k} ${JSON.stringify(s[k].slice(0, 80))} vs ${JSON.stringify(t[k].slice(0, 80))}`);
});
ok('every mode, lit button, camera number and first-person state identical at every step', numDiff.length === 0, numDiff.slice(0, 3).join(' | ') || `${o.snaps.length} steps`);
ok('every word identical except the renames', wordDiff.length === 0, wordDiff.slice(0, 3).join(' | ') || 'walk · -> glide ·; V, or Walk -> V, or Glide');
const N = name => n.snaps.find(s => s.name === name), O = name => o.snaps.find(s => s.name === name);
ok('child: the bar button glides at pitch 80, zoom 18.5, button lit', N('bar button pressed').pitch === 80 && N('bar button pressed').zoom === 18.5 && N('bar button pressed').lit === 'walk', `${N('bar button pressed').pitch}, ${N('bar button pressed').zoom}, lit ${N('bar button pressed').lit}`);
ok('child: #spd reads "glide · 10 m/s · 36 km/h"', N('bar button pressed').spd === 'glide · 10 m/s · 36 km/h', N('bar button pressed').spd);
ok('parent (control): #spd read "walk · 10 m/s · 36 km/h"', O('bar button pressed').spd === 'walk · 10 m/s · 36 km/h', O('bar button pressed').spd);
const exp1 = FPS >= 10 ? 20 : 2 * FPS * 1.0, exp2 = FPS >= 10 ? 30 : 1 * FPS * 3.0;
ok(`glide speed: 2 s of W moves ${exp1} m in both`, Math.abs(n.d1 - exp1) < 0.6 && n.d1 === o.d1, `${n.d1.toFixed(2)} m and ${o.d1.toFixed(2)} m`);
ok(`with Shift: 1 s moves ${exp2} m in both; #spd says 30 m/s`, Math.abs(n.d2 - exp2) < 0.9 && n.d2 === o.d2 && N('W with Shift').spd === 'glide · 30 m/s · 108 km/h', `${n.d2.toFixed(2)} m and ${o.d2.toFixed(2)} m; ${N('W with Shift').spd}`);
ok('joystick lets go after a cancelled touch, both', n.d3 === 0 && o.d3 === 0, `${n.d3} m and ${o.d3} m`);
ok('key 1 is the glide again (pitch 80, zoom 18.5, "glide ·")', N('key 1').pitch === 80 && N('key 1').zoom === 18.5 && N('key 1').spd.startsWith('glide · 10 m/s'), `${N('key 1').pitch}, ${N('key 1').zoom}, ${N('key 1').spd}`);
ok('keys 2 and 3 unchanged (drone 60 / 16.5, map 0 / 14)', N('key 2').pitch === 60 && N('key 2').zoom === 16.5 && N('key 3').pitch === 0 && N('key 3').zoom === 14 && N('key 2').spd.startsWith('drone ·') && N('key 3').spd.startsWith('map ·'), `${N('key 2').spd}; ${N('key 3').spd}`);
const f = N('first person: 2 s of W');
ok('first person (its own button) still walks, entered here from the glide (whose button stays lit, as in the parent)', f.fps.on === true && f.lit.split(',').includes('walk-fps') && f.lit === O('first person: 2 s of W').lit, `on ${f.fps.on}, lit ${f.lit}`);
ok("first person's words: still \"First-person walk\", and now \"V, or Glide, Drone or Map, to leave\"", f.info.startsWith('First-person walk.') && f.info.includes('V, or Glide, Drone or Map, to leave'), f.info.slice(0, 60) + ' ...');
const g = N('bar button pressed while walking');
ok('the bar button pressed while walking leaves first person and glides (as before)', g.fps.on === false && g.lit === 'walk' && g.mode === 'walk' && g.pitch === 80, `on ${g.fps.on}, lit ${g.lit}, pitch ${g.pitch}`);

// Drone View's "Walk here": overlay.html?lon&lat&bearing&walk=1 runs mod/walk-here.js, which calls walkFps.enter() once the map
// has loaded. The page opens in its map view (mode 'map'), so the walk must be first person, never the bar's glide.
function walkHereRun(dir) {
  const p = openBuild(dir, { center: [-1.7611949, 51.1871717], zoom: 15, pitch: 55, bearing: 90, maxZoom: 20 });
  Object.assign(p.ctx, { URL, URLSearchParams, location: { search: '?lon=-1.7611949&lat=51.1871717&bearing=90&walk=1' } });
  p.map.areTilesLoaded = () => true;
  vmMod.runInContext(fsMod.readFileSync(dir + '/mod/walk-here.js', 'utf8'), p.ctx);
  p.run(3000, FPS);
  const w = p.walk();
  return { on: w.on, yaw: w.yaw, mode: p.pageMode(), lit: p.lit().join(','), pitch: p.st.pitch, zoom: p.st.zoom, started: vmMod.runInContext('SIM.walkHere && SIM.walkHere.started', p.ctx), spd: p.byId.spd.textContent };
}
const ho = walkHereRun(OLD), hn = walkHereRun(NEW);
ok('walk=1 (walk-here.js): first person on, facing the bearing 90, in both', hn.on === true && hn.started === true && Math.abs(hn.yaw - 90) < 1e-9 && ho.on === true && ho.yaw === hn.yaw, `child on ${hn.on} yaw ${hn.yaw}; parent on ${ho.on} yaw ${ho.yaw}`);
ok('walk=1 lands in first person, not the glide: the page stays in its map view, the Glide button not lit', hn.mode === 'map' && !hn.lit.split(',').includes('walk') && hn.lit.split(',').includes('walk-fps') && hn.spd.startsWith('map ·'), `mode ${hn.mode}, lit ${hn.lit}, #spd ${hn.spd}`);
ok('walk=1: the same in parent and child (mode, lit, camera)', JSON.stringify({ ...ho, spd: 0 }) === JSON.stringify({ ...hn, spd: 0 }), JSON.stringify(ho));
console.log(`glide twin (${FPS} fps): ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
