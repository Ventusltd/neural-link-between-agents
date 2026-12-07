import path from 'node:path';
import { pathToFileURL } from 'node:url';
const THEME = path.resolve(process.argv[2]);
const { openPage, gaData, GA_REL } = await import(pathToFileURL(path.join(THEME, 'headless/pilot-headless.mjs')).href);
const GA = gaData(), GA_ROOT = path.resolve(GA).slice(0, -GA_REL.replace(/\/$/, '').length);
const page = openPage({ theme: THEME, width: 390, height: 844, dpr: 2, mobile: true, touch: true, reducedMotion: true, mirror: GA_ROOT,
  storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true } },
  routes: [{ url: '/data/line-points/202612061900/', dir: process.env.LINE_POINTS }, { url: 'substations-footprints.odbl.json', file: process.env.PYLONS_FP }] });
page.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'ready' });
page.wait(() => Promise.all(['400', '275', '132', '66', 'subs'].map(k => PILOT.layer('grid')._api.load(k))).then(() => 1, () => 0));
page.wait(() => PILOT.flyTo(53.5755438, -1.0894264, { alt: 233, dist: 233 / Math.tan(12 * Math.PI / 180), hdg: 240, instant: true, source: 'test', beacon: false }).then(() => 1));
page.frames(60);
const shot = page.shot(), by = {};
for (const c of shot.calls) { const k = (c.layer || '?') + ' | ' + c.op + ' | ' + (c.color || '') ; by[k] = (by[k] || 0) + 1; }
console.log('mode', page.eval(() => PILOT.mode()), 'gridCovered layers', page.eval(() => PILOT.layers().filter(l => l.coversGrid && l.visible !== false).map(l => l.id)));
console.log(Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 25).map(([k, n]) => n + '  ' + k).join('\n'));
console.log('sample call keys:', Object.keys(shot.calls[0]).join(','));
