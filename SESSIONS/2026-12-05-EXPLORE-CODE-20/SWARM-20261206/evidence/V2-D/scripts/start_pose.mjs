// V2-D: the owner's screenshot pose (owner-dark-view-0051.png): the page's own start in the Grid Highway, as IG4's look test
// takes it (storage pilot.view = highway, settled until two records match), for tree A and tree B; same file format as
// dark_joins_20.mjs so render_records.py and pixel_check_darkfx.py read it. Run: node start_pose.mjs <themeA> <themeB> <out-dir>
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const [THEME_A, THEME_B, OUT] = process.argv.slice(2);
const { openPage, gaData, GA_REL } = await import(pathToFileURL(path.join(THEME_B, 'headless', 'pilot-headless.mjs')).href);
const GA = gaData(), GA_ROOT = path.resolve(GA).slice(0, -GA_REL.replace(/\/$/, '').length);
function rec(theme) {
  const page = openPage({ theme, reducedMotion: true, mirror: GA_ROOT, storage: { 'pilot.view': 'highway' } });
  page.keepPoints(true);
  page.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'ready', timeout: 60000 });
  let last = null, shot = null;
  for (let i = 0; i < 8; i++) { page.run(2500); shot = page.frames(2).shot(); const s = JSON.stringify(shot.calls.map(c => [c.layer, c.op, c.n])); if (s === last) break; last = s; }
  const focus = page.eval(() => { const s = PILOT.darkfx._test.state, f = s.focus, pr = s.proj; return f ? { lines: f.lines.map(L => ({ id: L.id, cls: L.cls, n: L.n, v0: L.v0, ll: Array.from(L.ll) })), x: Array.from(pr.x), y: Array.from(pr.y), ok: Array.from(pr.ok) } : null; });
  return { calls: shot.calls.filter(c => c.canvas === 'pv'), focus, cam: shot.cam, q: page.eval(() => PILOT.darkfx._test.state.quality) };
}
const A = rec(THEME_A), B = rec(THEME_B);
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, 'start-london.json'), JSON.stringify({ site: 'london', setting: 'start', a: A.calls, b: B.calls, fa: A.focus, fb: B.focus }));
const nonfx = c => c.filter(x => x.layer !== 'darkfx').map(x => JSON.stringify({ ...x, i: 0 }));
console.log('cam', JSON.stringify(A.cam && { lat: A.cam.lat, lon: A.cam.lon, agl: A.cam.agl, hdg: A.cam.hdg }), 'darkfx quality', A.q, B.q, '; outside darkfx identical:', JSON.stringify(nonfx(A.calls)) === JSON.stringify(nonfx(B.calls)));
