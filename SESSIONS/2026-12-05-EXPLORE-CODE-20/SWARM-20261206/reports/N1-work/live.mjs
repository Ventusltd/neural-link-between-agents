// The owner's gestures on the LIVE build's own files (cosmic base/2 = 1b975ca: pilot.js and pilot-stick.js), on the
// stand-in page. Prints what the HUD strip reads, to set beside the frames of his recordings.
import { makePage } from './dom.mjs';
const theme = process.argv[2];
const kmh = v => Math.round(v * 3.6);
async function page(alt) {
  const pg = makePage(theme); pg.win.navigator.webdriver = true;
  pg.load('pilot.js'); pg.load('pilot-stick.js');
  await new Promise(r => setTimeout(r, 30));
  const P = pg.win.PILOT; pg.run(0.2);
  P.stop(); P.flyTo(51.5074, -0.1278, { alt, instant: true, beacon: false }); pg.run(0.3);
  const disc = pg.el('joy').children[0], fast = pg.el('p-fast');
  return { pg, P, fast,
    hud: () => `${Math.round(P.camLL().agl)} m ${pg.el('h-spd').textContent}` + (P.fast() ? ' F' + P.fast() : ''),
    push(fy) { pg.fire(disc, 'pointerdown', { pointerId: 1, clientX: 60, clientY: 60 }); pg.fire(disc, 'pointermove', { pointerId: 1, clientX: 60, clientY: 60 + fy * 60 }); },
    lift() { pg.fire(disc, 'pointerup', { pointerId: 1 }); },
    tapFast() { pg.fire(fast, 'pointerdown', { pointerId: 3 }); pg.fire(fast, 'pointerup', { pointerId: 3 }); pg.fire(fast, 'click', {}); } };
}
const F = 2.44;   // seconds between the frames of the coordinator's contact sheets
{
  const h = await page(233); const out = [h.hud()];
  h.push(-0.98); for (let i = 0; i < 3; i++) { h.pg.run(F); out.push(h.hud()); }
  console.log('A  push at 233 m, a frame every 2.44 s:   ' + out.join(' | '));
  console.log('   recording A:                           233 m 0 km/h | 233 m 65 | 231 m 369 | 234 m 504 km/h');
  h.lift(); h.pg.run(8.5); console.log('   8.5 s after letting go:                ' + h.hud() + '   (recording C: 504 km/h held from 48.5 s to 57 s)');
}
{
  const h = await page(233); h.push(-0.98); h.pg.run(4.1); h.tapFast(); const out = [];
  // he keeps the stick forward; the knob sits a little short of the rim in the frames (about 0.8 after the stick's curve)
  h.pg.fire(h.pg.el('joy').children[0], 'pointermove', { pointerId: 1, clientX: 60, clientY: 60 - 0.86 * 49 });
  for (let i = 0; i < 12; i++) { h.pg.run(F); out.push(h.hud()); }
  console.log('A  FAST tapped, stick held, every 2.44 s:  ' + out.join(' | '));
  console.log('   recording A:                           647 m 1188 F1 | 905 m 1440 F1 | 1063 m 1943 F2 | 2086 m 3746 F3 | 4098 m 7883 | 6985 m 12531 | 11333 m 20338 | 18447 m 33105 | 29185 m 51192 | 42677 m 68669 | 51107 m 74587');
  h.lift(); h.pg.run(F); console.log('   stick released, FAST still on:         ' + h.hud() + '   (recording A: 31,601 km/h held)');
}
{
  const h = await page(27815); h.P.setFast(3); h.P.setSpeed(2500); h.P.cam.speed = 26636 / 3.6; h.pg.run(0.05);
  h.P.setFast(0); let t = null, t0 = h.pg.now; const out = [];
  for (let i = 0; i < 6; i++) { out.push(h.hud()); h.pg.run(F, () => { if (t === null && h.P.cam.speed < 61) t = (h.pg.now - t0) / 1000; }); }
  console.log('A  FAST off at 26,636 km/h, every 2.44 s:  ' + out.join(' | ') + `   (down to its 216 km/h after ${t && t.toFixed(1)} s)`);
  console.log('   recording A:                           27815 m 26636 | 18863 | 11395 | 3613 | 459 | 0');
}
{
  const h = await page(27815); h.push(-0.98); h.pg.run(1); const a = h.hud(); h.lift();
  const g = await page(27815); g.push(-0.6); g.pg.run(1.5); const b = g.hud(); g.lift();
  console.log('A  at 27,815 m: one second of full stick:  ' + a + ';  1.5 s of a part push: ' + b + '   (recording A: a small push, 13,378 km/h)');
}
{
  const h = await page(294); const out = []; h.push(-0.98); h.pg.run(1.9); out.push(h.hud()); h.pg.run(2.0); out.push(h.hud()); h.lift(); h.pg.run(5); out.push(h.hud());
  console.log('B  a touch at 294 m, at 1.9 s, 3.9 s and 5 s after letting go: ' + out.join(' | ') + '   (recording B: 228, then 470, held)');
}
