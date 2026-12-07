// MOD-1 differential: observe the phone tap-fold behaviour on one theme and print JSON (run on base and on the step).
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const THEME = path.resolve(process.argv[2]);
const { openPage } = await import(pathToFileURL(path.join(THEME, 'headless/pilot-headless.mjs')).href);
const AT = '#at=51.50720,-0.12760,300,0';
function open(width, height) {
  const p = openPage({ theme: THEME, width, height, mobile: width < 600, touch: width < 600, reducedMotion: true, url: AT });
  p.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'ready' });
  p.eval(() => { window.__hf = { tap: 0, pick: 0, hud: [] }; PILOT.on('tap', function () { __hf.tap++; }); PILOT.on('pick', function () { __hf.pick++; }); return true; });
  return p.frames(2);
}
const st = p => p.eval(() => ({ hudx: document.body.classList.contains('p-hudx'), expanded: document.getElementById('b-hudx').getAttribute('aria-expanded'), xhidden: document.getElementById('hud-x').hidden, tap: __hf.tap, pick: __hf.pick, cam: [PILOT.cam.x, PILOT.cam.y, PILOT.cam.z, PILOT.cam.yaw, PILOT.cam.pitch, PILOT.cam.speed] }));
const out = {};
const P = open(390, 844);
const seq = [
  ['open details', p => p.eval(() => { PILOT.hudDetails(true); return 1; })],
  ['short tap', p => p.tap(195, 420)],
  ['quick second tap (swallowed)', p => p.tap(195, 600)],
  ['sleep 600 then tap', p => { p.sleep(600); p.tap(195, 600); }],
  ['open, long press 500 ms', p => { p.eval(() => { PILOT.hudDetails(true); return 1; }); p.sleep(1000); p.pointer('pointerdown', 195, 420); p.sleep(500); p.pointer('pointerup', 195, 420); }],
  ['drag 20 px', p => { p.sleep(1000); p.pointer('pointerdown', 195, 420); p.sleep(60); p.pointer('pointermove', 215, 420); p.pointer('pointerup', 215, 420); }],
  ['tap after drag', p => { p.sleep(1000); p.tap(195, 420); }],
  ['key i (open)', p => p.key('i')],
  ['tap 349 ms', p => { p.sleep(1000); p.pointer('pointerdown', 100, 500); p.sleep(340); p.pointer('pointerup', 100, 500); }],
];
for (const [k, f] of seq) { f(P); P.frames(2); out['phone: ' + k] = st(P); }
const Wd = open(1200, 800);
Wd.eval(() => { PILOT.hudDetails(true); return 1; }); Wd.frames(1); Wd.tap(600, 500); Wd.frames(2); out['wide: open then short tap'] = st(Wd);
out.problems = [...(await P.done()), ...(await Wd.done())].map(b => b.kind + ': ' + b.message);
console.log(JSON.stringify(out, null, 1));
