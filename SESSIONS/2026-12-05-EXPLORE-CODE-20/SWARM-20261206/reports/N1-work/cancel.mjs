// Touching the stick in the middle of a fast flight (addendum 10: "cancellable at any moment by touching the stick,
// which leaves you hovering where you are"): how far does the aircraft travel after the touch?
import { makePage } from './dom.mjs';
for (const [name, theme] of [['live 1b975ca', process.argv[2]], ['WP28 5f7a767', process.argv[3]], ['N1', process.argv[4]]]) {
  const pg = makePage(theme); pg.win.navigator.webdriver = true;
  pg.load('pilot.js'); pg.load('pilot-stick.js'); await new Promise(r => setTimeout(r, 30));
  const P = pg.win.PILOT; pg.run(0.2); P.stop(); P.flyTo(51.5074, -0.1278, { alt: 233, instant: true, beacon: false }); pg.run(0.3);
  P.flyTo(52.5, -0.1278, { alt: 233, beacon: false }).catch(() => {});   // 110 km north: the FAST arc
  pg.run(8);
  const disc = pg.el('joy').children[0], c0 = P.camLL(), v0 = P.cam.speed;
  pg.fire(disc, 'pointerdown', { pointerId: 1, clientX: 60, clientY: 60 }); pg.run(0.1); pg.fire(disc, 'pointerup', { pointerId: 1 });
  let t = null; const t0 = pg.now; pg.run(20, () => { if (t === null && P.cam.speed < 0.5) t = (pg.now - t0) / 1000; });
  const c1 = P.camLL(), d = Math.hypot((c1.lat - c0.lat) * 111320, (c1.lon - c0.lon) * 69300);
  console.log(`${name.padEnd(13)} touch at ${Math.round(v0 * 3.6)} km/h, ${Math.round(c0.agl)} m: stopped ${t === null ? 'never (20 s)' : t.toFixed(1) + ' s'} later, ${(d / 1000).toFixed(1)} km further on, at ${Math.round(c1.agl)} m, strip "${pg.el('h-spd').textContent}"`);
}
