// TF4 (VR-1, walk controls): Grid Explorer's first-person walk (mod/walk-fps.js) in node, at 60, 20 and uneven frames.
//   node test_walk_controls.mjs <walk-fps.js> [60|20|uneven] [--findings]   one line per check, then "N passed, M failed"
//   (--findings adds the open finding that waits for a ruling: the eye rises when he looks steeply down on a tall phone)
// Checks: eye height on a 30 % slope uphill and downhill the same at every frame rate and within 0.15 m of 1.7 m; at
// rest exactly 1.7 m; let go = still within 1 s and no drift; a thumb lifted while the walk was off does not walk on
// re-entry; leave and blur drop everything held; a thumb resting at the joystick's rim does not surge; leave and enter
// in one task keep the pace; a 2 m step crossed at a run never takes the eye under 1 m above the ground.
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
{ // leave and enter in the same task (GE1's P4): one walk loop, so the walking pace is unchanged
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  const pace = () => { p.ptr(J, 'pointerdown', c[0], c[1] - 25, 11); p.run(1500); const a = p.W().state(), t0 = p.now; p.run(2000); const b = p.W().state(); const v = M(a, b) / ((p.now - t0) / 1000); p.ptr(J, 'pointerup', c[0], c[1] - 25, 11); p.run(1500); return v; };
  p.W().enter(); p.run(300); const v1 = pace(); p.W().leave(); p.W().enter(); p.run(300); const v2 = pace();
  ok(`walking pace at half the joystick, before and after leave+enter in one task: ${v1.toFixed(2)} and ${v2.toFixed(2)} m/s`, Math.abs(v2 - v1) < 0.05 * v1, 'unchanged');
}
{ // a 2 m step in the ground (a kerb, a bank) crossed at a run: the eye eases over it, never under 1 m nor over 3.7 m above the ground
  const step = (lo, la) => 50 + ((lo + 1.2) * 68250 > 30 ? 2 : 0);
  const p = openWalk({ file, fps, ground: step }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); p.W().set({ yaw: 90 }); p.ptr(J, 'pointerdown', c[0], c[1] - 55, 12);
  let lo = 99, hi = -99; const end = p.now + 12000; while (p.now < end) { p.frame(); const e = p.eye().eyeAbove; lo = Math.min(lo, e); hi = Math.max(hi, e); }
  p.ptr(J, 'pointerup', c[0], c[1] - 55, 12); p.run(1500); const rest = p.eye().eyeAbove;
  ok(`a 2 m step crossed at a run at ${fps}: eye ${lo.toFixed(2)} to ${hi.toFixed(2)} m above the ground under it, ${rest.toFixed(2)} m at rest`, lo >= 1.0 && hi <= 3.7 && Math.abs(rest - 1.7) < 0.01, 'eases over it, 1.7 m at rest');
}
if (process.argv.includes('--findings')) { // OPEN FINDING (a judgement for GE1, not part of the fix): the eye at every look pitch the walk allows, on tall phones (MapLibre's camera: altitude = cos(pitch) x camera-to-centre distance
  // in metres + the centre's ground, Transform.getCameraPosition in 4.7.1; walk-fps.js asks jumpTo for a zoom, which MapLibre holds at 24)
  for (const h of [844, 932]) {
    const bad = [];
    for (const pitch of [55, 60, 62, 65, 70, 82, 85]) {
      const p = openWalk({ file, fps, h, ground: () => 50 }); p.W().enter(); p.W().set({ pitch }); p.run(400);
      const j = p.jumps[p.jumps.length - 1], z = Math.min(24, j.zoom), mpp = 40075016.686 * Math.cos(j.center[1] * Math.PI / 180) / (512 * Math.pow(2, z));
      const eye = Math.cos(j.pitch * Math.PI / 180) * 1.5 * h * mpp; if (Math.abs(eye - 1.7) > 0.05) bad.push(`${j.pitch} deg: ${eye.toFixed(2)} m`);
    }
    ok(`eye at every look pitch on a 390 x ${h} screen: ${bad.length ? bad.join(', ') : 'all 1.70 m'}`, !bad.length, 'the eye is 1.7 m however far down he looks');
  }
}
console.log(`walk controls at ${fps}: ${pass} passed, ${fail} failed (${file})`);
process.exitCode = fail ? 1 : 0;
