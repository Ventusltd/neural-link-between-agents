// TF4: GE1's B2 (a touch at the top of the joystick for 600 ms, then a cancelled touch; moved between 2 s and 3.5 s after)
// in the node stand-in, at frame rates down to 1 a second (a software GPU under load), for one walk-fps.js
import { openWalk } from './walkharness.mjs';
const file = process.argv[2];
const out = [];
for (const fps of ['60', '20', '5', '2', '1']) {
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, top = [J._rect[0] + 60, J._rect[1] + 120 * 0.08];
  p.W().enter(); p.run(1000);
  p.ptr(J, 'pointerdown', top[0], top[1], 21); p.run(600); p.ptr(J, 'pointercancel', top[0], top[1], 21);
  const tc = p.now; p.run(2000); const s0 = p.W().state(); p.run(1500); const s1 = p.W().state();
  // and how long after the cancel until the walker is still (by the page's clock)
  const q = openWalk({ file, fps, ground: () => 50 }), K = q.joy; q.W().enter(); q.run(1000);
  q.ptr(K, 'pointerdown', top[0], top[1], 22); q.run(600); q.ptr(K, 'pointercancel', top[0], top[1], 22);
  const t0 = q.now; let prev = q.W().state(), still = null; while (q.now - t0 < 15000) { q.frame(); const s = q.W().state(); if (s.lon === prev.lon && s.lat === prev.lat) { still = (q.now - t0) / 1000; break; } prev = s; }
  const m = Math.hypot((s1.lon - s0.lon) * 68250, (s1.lat - s0.lat) * 111200);
  out.push(`${fps} fps: moved ${m.toFixed(2)} m from 2 to 3.5 s after the cancel; still ${still == null ? 'after more than 15' : still.toFixed(1)} s after it`);
}
console.log(file + '\n  ' + out.join('\n  '));
