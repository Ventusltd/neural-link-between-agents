// Cross-check on A2's headless harness (RELAY-1916): the whole page (pilot.js and every module, in the page's order) with
// a fixed clock, driven through the owner's recordings. Run: PILOT_THEME=<theme> node a2_law.mjs
import assert from 'node:assert/strict';
import { openPage } from '/tmp/vk/build/A2/headless/pilot-headless.mjs';
const DISC = '#joy .p-stick-disc', RAIL = '#joy-rail', FAST = '#p-fast';
const kmh = v => v * 3.6, is = (v, w) => Math.abs(v - w) <= 1e-6 * Math.max(1, Math.abs(w));
let n = 0;
function open(agl, o = {}) {
  const page = openPage({ url: '?offline=1', reducedMotion: false, storage: { 'p-stick-hint': '1' }, ...o });
  page.until(() => PILOT.debug().ready && !!PILOT.stick && !!PILOT.law);
  page.rect(DISC, [10, 600, 120, 120]).rect('#knob', [48, 638, 44, 44]).rect(RAIL, [330, 600, 44, 120]).rect('#rail-knob', [340, 654, 24, 12]).rect(FAST, [280, 638, 44, 44]);
  page.pose({ lat: 51.5074, lon: -0.1278, agl, pitch: -0.3, frames: 20 });
  const h = {
    page,
    v: () => page.eval(() => PILOT.cam.speed), z: () => page.eval(() => PILOT.cam.z), strip: () => page.eval(() => document.getElementById('h-spd').textContent),
    ll: () => page.eval(() => { var c = PILOT.camLL(); return [c.lat, c.lon, c.hdg]; }),
    push(fy, fx = 0) { page.pointer('pointerdown', 70, 660, { on: DISC, id: 1 }); page.pointer('pointermove', 70 + fx * 60, 660 + fy * 60, { on: DISC, id: 1 }); },
    slide(fy, fx = 0) { page.pointer('pointermove', 70 + fx * 60, 660 + fy * 60, { on: DISC, id: 1 }); },
    lift() { page.pointer('pointerup', 70, 660, { on: DISC, id: 1 }); },
    stopS(max = 3) { let t = 0; while (t < max && h.v() !== 0) { page.frames(1); t += 1 / 60; } return h.v() === 0 ? t : null; },
  };
  assert.ok(Math.abs(page.eval(() => PILOT.camLL().agl) - agl) < 0.5 && h.v() === 0, 'hover at ' + agl);
  return h;
}
const moved = (a, b) => Math.hypot((a[0] - b[0]) * 111320, (a[1] - b[1]) * 69300);
async function ok(name, fn) { try { const h = await fn(); if (h) { await h.page.done(); const e = h.page.errors(); assert.ok(!e || (Array.isArray(e) ? e.length === 0 : JSON.stringify(e) === '{"e":[],"c":[]}' || (e.e && !e.e.length && e.c && !e.c.length)), 'page errors: ' + JSON.stringify(e).slice(0, 300)); } n++; console.log('ok   ' + name); } catch (e) { console.log('FAIL ' + name + '\n     ' + String(e.message).split('\n').slice(0, 4).join('\n     ')); process.exitCode = 1; } }

await ok('A: 233 m, full stick 210 km/h, let go is HOVER, position and height held', () => {
  const h = open(233); assert.equal(h.strip(), 'HOVER');
  h.push(-0.98); h.page.run(4200); assert.ok(is(h.v(), 58.25) && h.strip() === '210 km/h', `${h.v()} ${h.strip()}`);
  h.lift(); const ts = h.stopS(); assert.ok(ts !== null && ts <= 1.45, 'stop ' + ts);
  h.page.run(200); const a = h.ll(), z = h.z(); h.page.run(2000); assert.ok(h.strip() === 'HOVER' && moved(a, h.ll()) < 0.01 && h.z() === z && Math.abs(z - 233) < 0.5, h.strip());
  console.log(`     stop ${ts.toFixed(2)} s`); return h;
});
await ok('A: FAST tap latches nothing; held with the stick 419 km/h; no level; no climb', () => {
  const h = open(233), p = h.page;
  p.pointer('pointerdown', 302, 660, { on: FAST, id: 3 }); p.pointer('pointerup', 302, 660, { on: FAST, id: 3 }); p.click(FAST); p.run(1500);
  assert.deepEqual(p.eval(() => [PILOT.fast(), PILOT.boost(), PILOT.cam.speed]), [0, false, 0]); assert.equal(h.strip(), 'HOVER');
  h.push(-0.98); p.keyDown('f'); p.run(6000);
  assert.ok(is(h.v(), 116.5) && h.strip() === '419 km/h' && p.eval(() => PILOT.fast()) === 0 && Math.abs(h.z() - 233) < 0.5, `${h.v()} ${h.strip()} z ${h.z()}`);
  p.keyUp('f'); p.run(1200); assert.ok(is(h.v(), 58.25), 'after FAST ' + h.v());
  h.lift(); p.run(1700); assert.ok(h.v() === 0 && h.strip() === 'HOVER' && Math.abs(h.z() - 233) < 0.5); return h;
});
await ok('A: 27,815 m, a small push is small; a stop takes about a second', () => {
  const h = open(27815);
  h.push(-0.3); h.page.run(2500); const small = h.v(); assert.ok(kmh(small) > 20 && kmh(small) < 400, 'small ' + kmh(small));
  h.lift(); h.page.run(1700); assert.equal(h.v(), 0);
  h.push(-0.98); h.page.run(2500); assert.ok(is(h.v(), 1390.75), 'full ' + h.v());
  h.lift(); const ts = h.stopS(); assert.ok(ts !== null && ts <= 1.45, 'stop ' + ts); console.log(`     small push ${kmh(small).toFixed(0)} km/h; stop ${ts.toFixed(2)} s`); return h;
});
await ok('C: 321 m, 289 km/h, he can stop; a wobbling turn stays a hover', () => {
  const h = open(321);
  h.push(-0.98); h.page.run(5000); assert.equal(h.strip(), '289 km/h');
  const a = h.ll(); h.lift(); const ts = h.stopS(); assert.ok(ts !== null && ts <= 1.45, 'stop ' + ts);
  h.page.run(300); const here = h.ll(); assert.ok(h.strip() === 'HOVER' && moved(a, here) < 120);
  h.push(-0.25, -0.95); let allHover = true; for (let i = 0; i < 270; i++) { h.page.frames(1); if (i > 3 && (h.v() !== 0 || h.strip() !== 'HOVER')) allHover = false; } h.lift(); h.page.run(200);
  const end = h.ll(); assert.ok(allHover && moved(here, end) < 0.01 && (here[2] - end[2] + 360) % 360 > 150, `hover ${allHover} turned ${(here[2] - end[2] + 360) % 360}`);
  console.log(`     stop ${ts.toFixed(2)} s, ${moved(a, here).toFixed(0)} m`); return h;
});
await ok('E: rail alone at speed 0; a flight ends in a hover; W is the law; a touch cuts a fast flight short', () => {
  const h = open(233), p = h.page;
  p.pointer('pointerdown', 352, 660, { on: RAIL, id: 2 }); p.pointer('pointermove', 352, 606, { on: RAIL, id: 2 });
  let zero = true; for (let i = 0; i < 150; i++) { p.frames(1); if (h.v() !== 0) zero = false; }
  assert.ok(zero && h.z() > 500 && h.strip() === '0 km/h', `rail z ${h.z()} strip ${h.strip()}`); p.pointer('pointerup', 352, 606, { on: RAIL, id: 2 }); p.run(400); assert.equal(h.strip(), 'HOVER');
  p.eval(() => { window.__arr = 0; PILOT.on('arrive', function () { window.__arr++; }); PILOT.flyTo(51.8074, -0.1278, { alt: 178, beacon: false }).catch(function () {}); return true; });
  let top = 0; for (let i = 0; i < 60 * 20 && !p.eval(() => window.__arr); i++) { p.frames(1); top = Math.max(top, h.v()); }
  p.run(500); assert.ok(p.eval(() => window.__arr) >= 1 && h.v() === 0 && h.strip() === 'HOVER' && top > 1000, `arrive ${h.v()} ${h.strip()} top ${top}`);
  p.keyDown('w'); p.run(1500); const cap = p.eval(() => PILOT.law.cap(PILOT.camLL().agl, false)); assert.ok(is(h.v(), cap), `W ${h.v()} cap ${cap}`);
  p.keyUp('w'); const ts = h.stopS(); assert.ok(ts !== null && ts <= 1.45, 'W stop ' + ts);
  p.eval(() => { PILOT.flyTo(52.5, -0.1278, { alt: 233, beacon: false }).catch(function () {}); return true; }); p.run(8000);
  const v0 = h.v(), a = h.ll(), z0 = p.eval(() => PILOT.camLL().agl); h.push(0); p.run(100); h.lift(); const tc = h.stopS(20);
  const d = moved(a, h.ll()); assert.ok(v0 > 3000 && tc !== null && tc <= 1.5 && d < 1000 && Math.abs(p.eval(() => PILOT.camLL().agl) - z0) < 5, `cut: v0 ${v0} t ${tc} d ${d} dz ${p.eval(() => PILOT.camLL().agl) - z0}`);
  console.log(`     a touch at ${kmh(v0).toFixed(0)} km/h: hover ${tc.toFixed(2)} s and ${d.toFixed(0)} m later`); return h;
});
console.log(`${n} scenarios passed on A2's headless harness (${process.env.PILOT_THEME || 'default theme'})`);
