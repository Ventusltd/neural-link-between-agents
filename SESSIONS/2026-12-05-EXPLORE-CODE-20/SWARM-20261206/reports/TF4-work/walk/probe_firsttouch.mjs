// TF4: a thumb put down on the walk joystick off its centre (as a thumb lands), held still for 2 s: does the walker move?
import { openWalk } from './walkharness.mjs';
const file = process.argv[2];
for (const off of [6, 12, 20, 30]) {
  const p = openWalk({ file, fps: '60', ground: () => 50 }), J = p.joy, c = [J._rect[0] + 60, J._rect[1] + 60];
  p.W().enter(); p.run(300); const a = p.W().state();
  p.ptr(J, 'pointerdown', c[0] + off, c[1], 13); p.run(2000); const b = p.W().state(); p.ptr(J, 'pointerup', c[0] + off, c[1], 13);
  console.log(`thumb down ${off} px right of the centre, held still 2 s: moved ${Math.hypot((b.lon - a.lon) * 68250, (b.lat - a.lat) * 111200).toFixed(2)} m`);
}
