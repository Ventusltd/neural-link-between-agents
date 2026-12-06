// The opening (pilot-opening.js circles the first substation at 30 m/s until the first touch): what does the HUD strip
// read while it circles, and after the first touch? test_pilot_firstscreen.py expects 80 to 130 km/h while circling.
import { makePage } from './dom.mjs';
for (const [name, theme] of [['live 1b975ca', process.argv[2]], ['N1', process.argv[3]]]) for (const fps of [60, 20]) {
  const pg = makePage(theme, { search: '?offline=1&opening=1' }); pg.win.navigator.webdriver = true;
  try { pg.load('pilot.js'); pg.load('pilot-stick.js'); pg.load('pilot-opening.js'); } catch (e) { console.log(name, 'load failed:', e.message); continue; }
  await new Promise(r => setTimeout(r, 30));
  const P = pg.win.PILOT; const seen = new Set();
  pg.run(6, () => { if (P.opening && P.opening.state().on && !P.debug().flight) seen.add(pg.el('h-spd').textContent); }, fps);
  const st = P.opening ? P.opening.state() : null;
  // first touch on the view: the opening ends and the aircraft settles into a hover
  pg.fire(pg.win, 'pointerdown', { target: pg.el('pv'), clientX: 195, clientY: 420 });
  let t = null; const t0 = pg.now; pg.run(3, () => { if (t === null && P.cam.speed < 1) t = (pg.now - t0) / 1000; }, fps);
  console.log(`${name.padEnd(13)} ${fps} fps: opening on=${st && st.on}; strip while circling: ${[...seen].sort().join(', ') || '(none)'}; after the first touch: under 1 m/s in ${t === null ? 'never' : t.toFixed(2) + ' s'}, strip "${pg.el('h-spd').textContent}"`);
}
