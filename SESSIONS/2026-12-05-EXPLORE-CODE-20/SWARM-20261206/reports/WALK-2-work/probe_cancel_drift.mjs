// WALK-2: GE1's browser probe B2 replayed in node (TF4's harness), at the frame rates software GL gives.
//   node probe_cancel_drift.mjs <walk-fps.js>
// B2: a touch put down at the top of the joystick (the rim: running), held 600 ms, cancelled by the browser;
// then 2 s untouched, then the distance moved in the next 1.5 s. Also: how long until the walker is still,
// and how far it coasted after the cancel in all.
import { openWalk } from './walkharness.mjs';
const file = process.argv[2];
const M = (a, b) => Math.hypot((b.lon - a.lon) * 68000, (b.lat - a.lat) * 111000);
for (const fps of ['60', '20', '10', '5', '2', '1.5', '1']) {
  const p = openWalk({ file, fps, ground: () => 50 }), J = p.joy, top = [J._rect[0] + 60, J._rect[1] + 120 * 0.08];
  p.W().enter(); p.run(1500);
  p.ptr(J, 'pointerdown', top[0], top[1], 5); p.run(600); p.ptr(J, 'pointercancel', top[0], top[1], 5); p.ptr(J, 'lostpointercapture', top[0], top[1], 5);
  const c0 = p.W().state(), t0 = p.now; let lastMove = 0, s0 = null, s1 = null;
  while (p.now - t0 < 20000) { const a = p.W().state(); p.frame(); const b = p.W().state(); if (M(a, b) > 1e-9) lastMove = (p.now - t0) / 1000;
    if (s0 == null && p.now - t0 >= 2000) s0 = b; if (s1 == null && p.now - t0 >= 3500) s1 = b; }
  const all = M(c0, p.W().state()), still = lastMove;
  console.log(`${fps.padStart(4)} fps: B2 window (2.0 to 3.5 s after the cancel) ${M(s0, s1).toFixed(3)} m; coasted ${all.toFixed(3)} m in all; last moved ${still.toFixed(2)} s after the cancel`);
}
