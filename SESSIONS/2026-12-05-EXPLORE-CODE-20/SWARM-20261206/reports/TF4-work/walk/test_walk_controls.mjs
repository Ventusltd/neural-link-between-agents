// TF4 (VR-1, walk controls): Grid Explorer's first-person walk (mod/walk-fps.js) in node, at 60, 20 and uneven frames.
//   node test_walk_controls.mjs <walk-fps.js> [60|20|uneven]      prints one line per check and "N passed, M failed"
// Checks: eye height on a 30 % slope uphill and downhill the same at every frame rate and within 0.15 m of 1.7 m; at
// rest exactly 1.7 m; let go = still within 1 s and no drift; a thumb lifted while the walk was off does not walk on
// re-entry; leave and blur drop everything held; a thumb resting at the joystick's rim does not surge.
import { openWalk } from './walkharness.mjs';
const file = process.argv[2], fps = process.argv[3] || '60';
let pass = 0, fail = 0; const ok = (what, cond, got) => { if (cond) pass++; else fail++; console.log(`${cond ? '  ok  ' : '  FAIL'} ${what}: ${got}`); };
const M = (a, b) => Math.hypot((b.lon - a.lon) * 68000, (b.lat - a.lat) * 111000);   // metres near 52.2 N
const slope = (lo, la) => 50 + (lo + 1.2) * 68250 * 0.30;
// at 60 frames: the reference eye height on the slope (the frame rate the old per-frame smoothing was tuned at)
function eyeOnSlope(rate, yaw) { const p = openWalk({ file, fps: rate, ground: slope }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(500); p.W().set({ yaw }); p.ptr(J, 'pointerdown', c[0], c[1] - 55, 7); p.run(3000);
  let lo = 99, hi = -99; for (let i = 0; i < 40; i++) { p.frame(); const e = p.eye().eyeAbove; lo = Math.min(lo, e); hi = Math.max(hi, e); } return { p, J, c, lo, hi }; }
for (const [name, yaw] of [['uphill', 90], ['downhill', 270]]) {
  const ref = eyeOnSlope('60', yaw), cur = eyeOnSlope(fps, yaw), mid = (cur.lo + cur.hi) / 2, refMid = (ref.lo + ref.hi) / 2;
  ok(`running ${name} on a 30 % slope at ${fps}: eye ${cur.lo.toFixed(2)} to ${cur.hi.toFixed(2)} m (60 frames: ${refMid.toFixed(2)} m)`,
    Math.abs(mid - 1.7) <= 0.15 && Math.abs(mid - refMid) <= 0.03, 'within 0.15 m of 1.7 m and within 3 cm of the 60-frame height');
  const p = cur.p; p.ptr(cur.J, 'pointerup', cur.c[0], cur.c[1] - 55, 7); const t0 = p.now; let still = null, a = p.W().state();
  while (p.now - t0 < 3000) { const b0 = p.W().state(); p.frame(); const b = p.W().state(); if (still == null && M(b0, b) < 0.001) still = (p.now - t0) / 1000; }
  const s0 = p.W().state(); p.run(2000); const s1 = p.W().state();
  ok(`let go ${name}: still in ${still == null ? 'more than 3' : still.toFixed(2)} s, then ${M(s0, s1).toFixed(3)} m in 2 s, eye ${p.eye().eyeAbove.toFixed(3)} m`, still != null && still <= 1.0 && M(s0, s1) < 0.01 && Math.abs(p.eye().eyeAbove - 1.7) < 0.01, 'still within 1 s, holds, eye 1.7 m');
}
{ // a thumb on the joystick, the walk left (V), the thumb lifted while it is off, the walk entered again
  const p = openWalk({ file, fps, ground: slope }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); p.ptr(J, 'pointerdown', c[0], c[1] - 55, 8); p.run(500);
  p.key('keydown', 'v'); p.key('keyup', 'v'); p.ptr(J, 'pointerup', c[0], c[1] - 55, 8); p.run(300);
  p.key('keydown', 'v'); p.key('keyup', 'v'); const a = p.W().state(); p.run(3000); const b = p.W().state();
  ok(`thumb lifted while the walk was off, walk entered again, untouched 3 s: moved ${M(a, b).toFixed(2)} m`, M(a, b) < 0.01, 'stays');
  // the window loses focus with a thumb down (a call, the app switcher): nothing keeps walking
  p.ptr(J, 'pointerdown', c[0], c[1] - 55, 9); p.run(500); p.blur(); p.run(1200); const d = p.W().state(); p.run(2000); const e = p.W().state();
  ok(`window lost with a thumb down: then ${M(d, e).toFixed(2)} m in 2 s`, M(d, e) < 0.01, 'stays');
}
{ // a thumb resting at the rim, trembling between 0.93 and 0.97 of the travel every 100 ms
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); p.ptr(J, 'pointerdown', c[0], c[1] - 50 * 0.97, 10); p.run(1500);
  const v = []; let k = 0, prev = p.W().state(), tN = p.now + 100;
  while (k < 30) { p.frame(); const s = p.W().state(); v.push(M(prev, s) / ((p.now - (prev.t || p.now - 16.7)) / 1000 || 0.0167)); prev = { ...s, t: p.now };
    if (p.now >= tN) { tN += 100; k++; p.ptr(J, 'pointermove', c[0], c[1] - 50 * (k % 2 ? 0.93 : 0.97), 10); } }
  const sp = v.slice(5), lo = Math.min(...sp), hi = Math.max(...sp);
  ok(`thumb trembling at the rim (0.93 to 0.97) for 3 s: speed ${lo.toFixed(1)} to ${hi.toFixed(1)} m/s`, hi - lo < 1.0, 'no surge between walk and run');
}
console.log(`walk controls at ${fps}: ${pass} passed, ${fail} failed (${file})`);
process.exitCode = fail ? 1 : 0;
