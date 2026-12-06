// The other suites' checks that touch speed, FAST, the strip or the F key, ported to A2's headless harness (RELAY-1916) so
// they need no browser slot. Run against the live build's theme and against N1's: both must pass.
//   test_pilot_zoomout.py::test_pinch_and_ctrl_wheel      test_pilot_hud.py::test_unknown_ground_is_never_zero (its FAST lines)
//   test_pilot_dark.py::test_fast_mode_widens_focus_and_events    test_pilot_keymap.py (registry, help line, aria)
//   test_pilot_firstscreen.py::test_opening_circles_the_substation_with_one_caption_line (the strip shows the real speed)
import assert from 'node:assert/strict';
import { openPage } from '/tmp/vk/build/A2/headless/pilot-headless.mjs';
let n = 0;
async function ok(name, fn) { try { const page = await fn(); await page.done(); n++; console.log('ok   ' + name); } catch (e) { console.log('FAIL ' + name + '\n     ' + String(e.message).split('\n').slice(0, 3).join('\n     ')); process.exitCode = 1; } }
const ready = p => p.until(() => PILOT.debug().ready);

await ok('zoomout: Ctrl+wheel climbs and leaves the speed alone; the plain wheel sets a speed', () => {
  const p = openPage({ url: '?offline=1', reducedMotion: false }); ready(p); p.eval(() => { PILOT.stop(); return true; }); p.run(400);
  const a0 = p.eval(() => PILOT.camLL().agl);
  for (let i = 0; i < 6; i++) p.wheel(195, 400, 100, { ctrl: true });
  p.run(4000); const a1 = p.eval(() => PILOT.camLL().agl);
  assert.ok(a1 > a0 * 50, `Ctrl+wheel climbs on a log scale: ${a0} -> ${a1}`);
  assert.ok(p.eval(() => PILOT.camLL().speed) < 1, 'plain flight speed untouched by the pinch');
  p.wheel(195, 400, -200); assert.ok(p.eval(() => PILOT.camLL().speed) > 0, 'plain wheel still sets speed, not height');
  p.eval(() => { PILOT.stop(); return true; }); return p;
});
await ok('hud: a FAST level shows as colour on the speed readout, never as the word', () => {
  const p = openPage({ url: '?offline=1', reducedMotion: false }); ready(p); p.run(300);
  p.eval(() => { PILOT.groundSource(function () { return 12; }); return true; }); p.run(300);
  p.eval(() => { PILOT.setFast(2); return true; }); p.run(100);
  const r = p.eval(() => [document.getElementById('h-spd').getAttribute('data-fast'), document.getElementById('h-spd').textContent]);
  assert.ok(r[0] === '2' && !/FAST/.test(r[1]), JSON.stringify(r)); return p;
});
await ok('dark: PILOT.setFast(3) and PILOT.setSpeed(2500) still fly fast enough to widen the focus', () => {
  const p = openPage({ url: '?offline=1#dark=1', reducedMotion: false, storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true } } }); ready(p); p.run(500);
  p.eval(() => { PILOT.setFast(3); PILOT.setSpeed(2500); return true; }); p.run(2500);
  const d = p.eval(() => { var out = null; PILOT.emit('dark:debug', { reply: function (x) { out = { R: x.R, on: x.on }; } }); return out; });
  const v = p.eval(() => PILOT.cam.speed);
  assert.ok(v > 1000, 'cruise ' + v); assert.ok(d && d.R > 5000, 'dark focus radius ' + JSON.stringify(d));
  p.eval(() => { PILOT.setFast(0); return true; }); return p;
});
await ok('keymap: F is the core\'s, on #p-fast, and the help line comes from the registry', () => {
  const p = openPage({ url: '?offline=1', reducedMotion: false, mobile: false, width: 1366, height: 768 }); ready(p); p.run(300);
  const r = p.eval(() => { var reg = PILOT.keys(), f = reg.filter(function (b) { return b.keys.indexOf('f') >= 0; })[0];
    var txt = document.getElementById('keys').textContent, want = reg.filter(function (b) { return b.help && b.label; }).map(function (b) { return b.caps + ' ' + b.label; });
    return { owner: f && f.owner, el: f && f.el, conflicts: PILOT.keys.conflicts(), missing: want.filter(function (w) { return txt.indexOf(w) < 0; }),
             aria: document.getElementById('p-fast').getAttribute('aria-keyshortcuts') }; });
  assert.ok(r.owner === 'core' && r.el === '#p-fast' && r.conflicts.length === 0 && r.missing.length === 0 && /\bF\b/.test(r.aria || ''), JSON.stringify(r)); return p;
});
await ok('firstscreen: while the opening circles, the strip shows the real slow speed (80 to 130 km/h)', () => {
  const p = openPage({ url: '?offline=1&opening=1', reducedMotion: false }); ready(p);
  const s0 = p.eval(() => { var s = PILOT.opening.state(), c = PILOT.cam; return { on: s.on, x: c.x, y: c.y }; });
  assert.ok(s0.on, 'opening on'); p.run(1000);
  const s1 = p.eval(() => { var c = PILOT.cam; return { x: c.x, y: c.y, spd: document.getElementById('h-spd').textContent }; });
  assert.ok(Math.hypot(s1.x - s0.x, s1.y - s0.y) > 10, 'the circle advances');
  const k = parseInt(s1.spd, 10); assert.ok(k >= 80 && k <= 130, 'strip: ' + s1.spd); return p;
});
console.log(`${n} of 5 ported checks passed (${process.env.PILOT_THEME})`);
