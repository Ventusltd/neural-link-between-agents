// A7: what Drone View really draws at design K05's views, counted on A2's headless harness (pilot.js and every module
// in node, a recording 2D context). Usage: node views.mjs THEME_DIR [label]   -> one JSON object on stdout.
// Counts are line segments stroked by the line layers in each voltage's colour, in one frame, on a 390 x 844 phone.
import { openPage } from '/tmp/vk/build/A2/headless/pilot-headless.mjs';
const theme = process.argv[2], label = process.argv[3] || theme;
const RAD = Math.PI / 180, P28 = -28 * RAD, KINDS = ['400', '275', '132', '66'];
const page = openPage({ theme, dpr: 3, mirror: '/home/claude/gridatlas', storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true }, 'p-lines3d-on': '1' } });
page.until(() => PILOT.debug().ready, { what: 'core ready' });
page.pose({ lat: 52.5, lon: -1.5, agl: 3000, pitch: P28 });
page.until(() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return a && ['400', '275', '132', '66', 'subs'].every(k => a.state[k].state === 'ready'); }, { frames: 3600, idle: 20, what: 'all five grid files loaded' });
const col = {}; for (const k of KINDS) col[k] = page.eval(k => { const a = PILOT.layer('grid')._api; return (a.col && a.col(k)) || ({ 400: '#0054ff', 275: '#ff0000', 132: '#00cc00', 66: '#b200ff' })[k]; }, k);
page.keepPoints(true);
const out = { label, theme, col, views: [] };
function look(name, o, q) {
  page.work(20);                                             // between the governor's two thresholds: the quality step holds
  page.eval(q => { PILOT.budget.quality(q); return true; }, q);
  page.pose({ lat: o.lat, lon: o.lon, agl: o.agl, hdg: o.hdg || 0, pitch: o.pitch == null ? P28 : o.pitch, hold: true, frames: 4 });
  const shot = page.frames(2).shot(), layers = ['grid', 'zoom-wide'], by = {}, on = {};
  let top = Infinity, bottom = -Infinity;
  for (const k of KINDS) {
    const st = shot.strokes({ layer: layers, colour: col[k] });
    // one stroke of casing and one of colour share a path: count the colour strokes only; LINES3D strokes each band once in colour
    by[k] = st.reduce((n, c) => n + (c.n || 0), 0); on[k] = st.reduce((n, c) => n + (c.on || 0), 0);
    for (const c of st) for (const p of (c.pts || [])) { const y = Array.isArray(p) ? p[1] : p.y; if (y >= 0 && y <= 844) { if (y < top) top = y; if (y > bottom) bottom = y; } }
  }
  const info = page.eval(() => {
    const b = PILOT.budget, c = b.caps(), gl = PILOT.layer('grid'), zw = PILOT.layer('zoom-wide'), gs = PILOT.layer('grid-subs'), bl = PILOT.layer('lines3d-beacons'), cam = PILOT.camLL();
    return { lod: c.lod, q: c.q, seg: c.seg, thinSeg: c.thinSeg, given: b.frameGiven(), thin: b.frameThin(), even: gl && gl._even ? { wants: gl._even.wants, grants: gl._even.grants } : null,
      drawnSegs: gl ? gl._drawnSegs : null, subs: gs && gs._drawn ? gs._drawn.length : null, subsEven: gs && gs._even ? gs._even : null, beacons: bl ? bl._n : null,
      subsByClass: gs && gs._drawn ? [400, 275, 132, 66, 33].map(k => gs._drawn.filter(o => o.c === k).length) : null,
      cam: { agl: Math.round(cam.agl), hdg: Math.round(cam.hdg), pitch: +cam.pitch.toFixed(4) }, f: +window.__headless.view.f.toFixed(2), evenStats: b.stats().even || null };
  });
  const r = { name, q, agl: o.agl, hdg: o.hdg || 0, segs: KINDS.map(k => by[k]), onScreen: KINDS.map(k => on[k]), top: top === Infinity ? null : Math.round(top), bottom: bottom === -Infinity ? null : Math.round(bottom), ...info };
  out.views.push(r); return r;
}
const P525 = { lat: 52.5, lon: -1.5 }, LONDON = { lat: 51.5074, lon: -0.1278 }, THORPE = { lat: 53.5886, lon: -1.0906 };
for (const [nm, p] of [['52.5, -1.5', P525], ['London', LONDON]]) for (const hdg of [0, 90, 180, 270]) for (const q of [1, 3]) look('13 km ' + nm, { ...p, agl: 13000, hdg }, q);
for (const q of [1, 3]) look('2,400 m central London', { ...LONDON, agl: 2400 }, q);
for (const q of [1, 3]) look('2,400 m Thorpe Marsh', { ...THORPE, agl: 2400 }, q);
for (const q of [1, 2, 3]) look('300 km 52.5, -1.5', { ...P525, agl: 300000, pitch: -1.25 }, q);
// the coordinator's question (RELAY-1930): pitched 28 degrees at 6, 13 and 24 km, where do the lines stop under the horizon?
for (const [nm, p] of [['52.5, -1.5', P525], ['London', LONDON]]) for (const agl of [6000, 13000, 24000]) look('pitched ' + nm, { ...p, agl }, 1);
// and straight down at 13 km (B11's own probe)
look('13 km straight down 52.5, -1.5', { ...P525, agl: 13000, pitch: -1.45 }, 1);
out.problems = (await page.done()).map(x => x.message).slice(0, 8); out.stubs = page.stubs();
process.stdout.write(JSON.stringify(out));
