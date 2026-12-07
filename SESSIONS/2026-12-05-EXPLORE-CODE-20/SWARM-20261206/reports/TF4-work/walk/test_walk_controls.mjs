// TF4 (VR-1, walk controls): Grid Explorer's first-person walk (mod/walk-fps.js) in node, at 60, 20 and uneven frames.
//   node test_walk_controls.mjs <walk-fps.js> [60|20|uneven|5|2|1] [--joy]   one line per check, then "N passed, M failed"
//   (--joy adds an optional check, a design choice for GE1: a thumb put down off the joystick's centre does not walk)
// Checks: eye height on a 30 % slope uphill and downhill the same at every frame rate and within 0.15 m of 1.7 m; at
// rest exactly 1.7 m; let go = still within 1 s and no drift; a thumb lifted while the walk was off does not walk on
// re-entry; leave and blur drop everything held; a thumb resting at the joystick's rim does not surge; leave and enter
// in one task keep the pace; a 2 m step crossed at a run never takes the eye under 1 m above the ground; a cancelled
// touch stops by the clock at 60 to 1 frames a second; the eye stays at 1.7 m however far down he looks.
import { openWalk } from './walkharness.mjs';
const file = process.argv[2], fps = process.argv[3] || '60';
let pass = 0, fail = 0; const ok = (what, cond, got) => { if (cond) pass++; else fail++; console.log(`${cond ? '  ok  ' : '  FAIL'} ${what}: ${got}`); };
// a person's push: the thumb lands on the joystick's centre and slides (the same deflection on a fixed or a floating stick)
const push = (p, J, c, dx, dy, id) => { p.ptr(J, 'pointerdown', c[0], c[1], id); p.ptr(J, 'pointermove', c[0] + dx, c[1] + dy, id); };
// a walker sampled once a frame cannot be seen still before the frame after it stops: every 'still' bound gets one frame gap
const GAP = (r => r === 'uneven' ? 0.07 : 1 / (+r || 60));
const M = (a, b) => Math.hypot((b.lon - a.lon) * 68000, (b.lat - a.lat) * 111000);   // metres near 52.2 N
const slope = (lo, la) => 50 + (lo + 1.2) * 68250 * 0.30;
// at 60 frames: the reference eye height on the slope (the frame rate the old per-frame smoothing was tuned at)
function eyeOnSlope(rate, yaw) { const p = openWalk({ file, fps: rate, ground: slope }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(500); p.W().set({ yaw }); push(p, J, c, 0, -55, 7); p.run(3000);
  let lo = 99, hi = -99; for (let i = 0; i < 40; i++) { p.frame(); const e = p.eye().eyeAbove; lo = Math.min(lo, e); hi = Math.max(hi, e); } return { p, J, c, lo, hi }; }
for (const [name, yaw] of [['uphill', 90], ['downhill', 270]]) {
  const ref = eyeOnSlope('60', yaw), cur = eyeOnSlope(fps, yaw), mid = (cur.lo + cur.hi) / 2, refMid = (ref.lo + ref.hi) / 2;
  ok(`running ${name} on a 30 % slope at ${fps}: eye ${cur.lo.toFixed(2)} to ${cur.hi.toFixed(2)} m (60 frames: ${refMid.toFixed(2)} m)`,
    Math.abs(mid - 1.7) <= 0.15 && Math.abs(mid - refMid) <= 0.03, 'within 0.15 m of 1.7 m and within 3 cm of the 60-frame height');
  const p = cur.p; p.ptr(cur.J, 'pointerup', cur.c[0], cur.c[1] - 55, 7); const t0 = p.now; let still = null, a = p.W().state();
  while (p.now - t0 < 3000) { const b0 = p.W().state(); p.frame(); const b = p.W().state(); if (still == null && M(b0, b) < 0.001) still = (p.now - t0) / 1000; }
  const s0 = p.W().state(); p.run(2000); const s1 = p.W().state();
  ok(`let go ${name}: still in ${still == null ? 'more than 3' : still.toFixed(2)} s, then ${M(s0, s1).toFixed(3)} m in 2 s, eye ${p.eye().eyeAbove.toFixed(3)} m`, still != null && still <= 1.0 + GAP(fps) && M(s0, s1) < 0.01 && Math.abs(p.eye().eyeAbove - 1.7) < 0.01, 'still within 1 s (and a frame), holds, eye 1.7 m');
}
{ // a thumb on the joystick, the walk left (V), the thumb lifted while it is off, the walk entered again
  const p = openWalk({ file, fps, ground: slope }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); push(p, J, c, 0, -55, 8); p.run(500);
  p.key('keydown', 'v'); p.key('keyup', 'v'); p.ptr(J, 'pointerup', c[0], c[1] - 55, 8); p.run(300);
  p.key('keydown', 'v'); p.key('keyup', 'v'); const a = p.W().state(); p.run(3000); const b = p.W().state();
  ok(`thumb lifted while the walk was off, walk entered again, untouched 3 s: moved ${M(a, b).toFixed(2)} m`, M(a, b) < 0.01, 'stays');
  // the window loses focus with a thumb down (a call, the app switcher): nothing keeps walking
  push(p, J, c, 0, -55, 9); p.run(500); p.blur(); p.run(1200); const d = p.W().state(); p.run(2000); const e = p.W().state();
  ok(`window lost with a thumb down: then ${M(d, e).toFixed(2)} m in 2 s`, M(d, e) < 0.01, 'stays');
}
{ // a thumb resting at the rim, trembling between 0.93 and 0.97 of the travel every 100 ms
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); push(p, J, c, 0, -50 * 0.97, 10); p.run(1500);
  const v = []; let k = 0, prev = p.W().state(), tN = p.now + 100;
  while (k < 30) { p.frame(); const s = p.W().state(); v.push(M(prev, s) / ((p.now - (prev.t || p.now - 16.7)) / 1000 || 0.0167)); prev = { ...s, t: p.now };
    if (p.now >= tN) { tN += 100; k++; p.ptr(J, 'pointermove', c[0], c[1] - 50 * (k % 2 ? 0.93 : 0.97), 10); } }
  const sp = v.slice(5), lo = Math.min(...sp), hi = Math.max(...sp);
  ok(`thumb trembling at the rim (0.93 to 0.97) for 3 s: speed ${lo.toFixed(1)} to ${hi.toFixed(1)} m/s`, hi - lo < 1.0, 'no surge between walk and run');
}
{ // leave and enter in the same task (GE1's P4): one walk loop, so the walking pace is unchanged
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  const pace = () => { push(p, J, c, 0, -25, 11); p.run(1500); const a = p.W().state(), t0 = p.now; p.run(2000); const b = p.W().state(); const v = M(a, b) / ((p.now - t0) / 1000); p.ptr(J, 'pointerup', c[0], c[1] - 25, 11); p.run(1500); return v; };
  p.W().enter(); p.run(300); const v1 = pace(); p.W().leave(); p.W().enter(); p.run(300); const v2 = pace();
  ok(`walking pace at half the joystick, before and after leave+enter in one task: ${v1.toFixed(2)} and ${v2.toFixed(2)} m/s`, Math.abs(v2 - v1) < 0.05 * v1, 'unchanged');
}
{ // a 2 m step in the ground (a kerb, a bank) crossed at a run: the eye eases over it, never under 1 m nor over 3.7 m above the ground
  const step = (lo, la) => 50 + ((lo + 1.2) * 68250 > 30 ? 2 : 0);
  const p = openWalk({ file, fps, ground: step }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); p.W().set({ yaw: 90 }); push(p, J, c, 0, -55, 12);
  let lo = 99, hi = -99; const end = p.now + 12000; while (p.now < end) { p.frame(); const e = p.eye().eyeAbove; lo = Math.min(lo, e); hi = Math.max(hi, e); }
  p.ptr(J, 'pointerup', c[0], c[1] - 55, 12); p.run(1500); const rest = p.eye().eyeAbove;
  ok(`a 2 m step crossed at a run at ${fps}: eye ${lo.toFixed(2)} to ${hi.toFixed(2)} m above the ground under it, ${rest.toFixed(2)} m at rest`, lo >= 1.0 && hi <= 3.7 && Math.abs(rest - 1.7) < 0.01, 'eases over it, 1.7 m at rest');
}
{ // the eye at every look pitch the walk allows, on tall phones. MapLibre holds the zoom at 24, so looking steeply down the
  // camera sits higher than 1.7 m (Transform.getCameraPosition in 4.7.1). The rule: the eye is 1.7 m, or the words say the
  // real eye height (an honest label, owner's rule 12); never "Eye 1.7 m" over a camera at 2.1 m.
  for (const h of [844, 932]) {
    const bad = [], said = [];
    for (const pitch of [55, 60, 62, 65, 70, 82, 85]) {
      const p = openWalk({ file, fps, h, ground: () => 50 }); p.W().enter(); p.W().set({ pitch }); p.run(400);
      const cp = p.map.transform.getCameraPosition(), eye = cp.altitude - 50, words = p.statusText() + ' ' + p.info();   // the status line first: it carries the live numbers
      const m = words.match(/eye (\d+(?:\.\d+)?) m/i), told = m ? +m[1] : null;
      if (Math.abs(eye - 1.7) > 0.05) { if (told == null || Math.abs(told - eye) > 0.1) bad.push(`${pitch} deg: eye ${eye.toFixed(2)} m, words say ${told == null ? 'nothing' : told + ' m'}`); else said.push(`${pitch} deg: ${told} m said`); }
    }
    ok(`eye at every look pitch on a 390 x ${h} screen: ${bad.length ? bad.join('; ') : said.length ? 'where it is not 1.7 m the words say so (' + said.join(', ') + ')' : 'all 1.70 m'}`, !bad.length, 'the eye is 1.7 m, or the words say the real height');
  }
}
{ // GE1's B2 at frame rates down to 1 a second (a software GPU under load draws about one): a touch at the top of the
  // joystick for 600 ms, then the touch is cancelled by the browser; the walker is still within 1.5 s of the page's clock
  // and moves nothing from 2 to 3.5 s after the cancel
  const bad = [], seen = [];
  for (const rate of ['60', '20', '5', '2', '1']) {
    const p = openWalk({ file, fps: rate, ground: () => 50 }), J = p.joy, top = [J._rect[0] + 60, J._rect[1] + 120 * 0.08];
    p.W().enter(); p.run(1000); p.ptr(J, 'pointerdown', top[0], top[1], 23); p.run(600); p.ptr(J, 'pointercancel', top[0], top[1], 23);
    const t0 = p.now, c0 = p.W().state(); let prev = c0, still = null;
    while (p.now - t0 < 2000) { p.frame(); const s = p.W().state(); if (still == null && s.lon === prev.lon && s.lat === prev.lat) still = (p.now - t0) / 1000; prev = s; }
    const s0 = p.W().state(), coast = M(c0, s0); p.run(1500); const s1 = p.W().state(), w = M(s0, s1);
    seen.push(`${rate} fps ${still == null ? 'over 2' : still.toFixed(1)} s, ${coast.toFixed(2)} m`);
    if (still == null || still > 1.5 + GAP(rate) || coast > 1.0 || w >= 0.05) bad.push(`${rate} fps: still ${still == null ? 'after more than 2' : still.toFixed(1)} s, coast ${coast.toFixed(2)} m, then ${w.toFixed(2)} m`);
  }
  ok(`a cancelled touch at a run, at 60 to 1 frames a second: ${bad.length ? bad.join('; ') : 'still in ' + seen.join(', ')}`, !bad.length, 'still within 1.5 s by the clock (and a frame) at every frame rate, a coast of 1 m at most, then nothing');
}
{ // the eye stays at 1.7 m however far down he looks: where the map's zoom limit would lift the camera, the look stops instead
  const bad = [], held = [];
  for (const h of [844, 932, 390]) for (const pitch of [55, 60, 62, 65, 82]) {
    const p = openWalk({ file, fps, h, w: h === 390 ? 844 : 390, ground: () => 50 }); p.W().enter(); p.W().set({ pitch }); p.run(400);
    const cp = p.map.transform.getCameraPosition(), j = p.jumps[p.jumps.length - 1], eye = cp.altitude - 50;
    if (Math.abs(eye - 1.7) > 0.05) bad.push(`${h} px ${pitch} deg: eye ${eye.toFixed(2)} m`);
    else if (Math.abs(j.pitch - pitch) > 0.01) held.push(`${h} px ${pitch} deg held at ${j.pitch.toFixed(1)}`);
    if (j.pitch > Math.max(pitch, 66)) bad.push(`${h} px ${pitch} deg: the look held at ${j.pitch.toFixed(1)} deg, more than needed`);
  }
  ok(`eye at 1.7 m at every look pitch on 390x844, 430x932 and landscape: ${bad.length ? bad.join('; ') : held.length ? 'yes; the look stops where the map keeps the eye (' + held.join(', ') + ')' : 'yes'}`, !bad.length, 'the eye never rises; the look stops instead');
}
{ // two thumbs: one on the joystick walking, the other dragging on the view to look round. The look turns the heading and the
  // walk goes on along it; lifting the look thumb keeps the walk; lifting the joystick thumb stops it within 1 s
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60], C = p.canvas;
  p.W().enter(); p.run(300); p.W().set({ yaw: 0 }); push(p, J, c, 0, -25, 31); p.run(1000);
  const y0 = p.W().state().yaw; p.ptr(C, 'pointerdown', 100, 400, 32);
  for (let i = 1; i <= 10; i++) { p.ptr(C, 'pointermove', 100 - 18 * i, 400, 32); p.frame(); }
  const y1 = p.W().state().yaw; p.ptr(C, 'pointerup', 100 - 180, 400, 32); p.run(500);
  const a = p.W().state(); p.run(1000); const b = p.W().state(), walked = M(a, b);
  const dirOk = Math.abs(((Math.atan2((b.lon - a.lon) * 68250, (b.lat - a.lat) * 111200) * 180 / Math.PI - b.yaw) % 360 + 540) % 360 - 180) < 5;
  p.ptr(J, 'pointerup', c[0], c[1] - 25, 31); const t0 = p.now; let prev = p.W().state(), still = null;
  while (p.now - t0 < 3000) { p.frame(); const s = p.W().state(); if (still == null && s.lon === prev.lon && s.lat === prev.lat) still = (p.now - t0) / 1000; prev = s; }
  ok(`two thumbs at ${fps}: the look turned the heading ${(y1 - y0).toFixed(0)} deg while walking; after the look thumb lifted, ${walked.toFixed(2)} m in 1 s along the new heading; joystick lifted: still in ${still == null ? 'more than 3' : still.toFixed(1)} s`,
    Math.abs(y1 - y0) > 20 && walked > 0.4 && dirOk && still != null && still <= 1.0 + GAP(fps), 'look and walk together; each thumb does its own');
}
if (process.argv.includes('--joy')) { // OPTIONAL (a design choice for GE1): a thumb put down off the joystick's centre and held still does not walk
  for (const off of [6, 20]) {
    const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
    p.W().enter(); p.run(300); const a = p.W().state(); p.ptr(J, 'pointerdown', c[0] + off, c[1], 13); p.run(2000); const b = p.W().state();
    p.ptr(J, 'pointermove', c[0] + off, c[1] - 55, 13); p.run(2000); const d = p.W().state(); p.ptr(J, 'pointerup', c[0] + off, c[1] - 55, 13);
    ok(`thumb put down ${off} px off the joystick's centre, held still 2 s: moved ${M(a, b).toFixed(2)} m; then slid 55 px up: ${M(b, d).toFixed(1)} m in 2 s`, M(a, b) < 0.01 && M(b, d) > 3, 'a first touch never walks; a slide does');
  }
}
console.log(`walk controls at ${fps}: ${pass} passed, ${fail} failed (${file})`);
process.exitCode = fail ? 1 : 0;
