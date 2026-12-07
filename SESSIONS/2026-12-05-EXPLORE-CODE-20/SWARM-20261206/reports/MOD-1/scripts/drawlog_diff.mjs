// MOD-1: a browser-free picture check. For one Drone View theme, fly ART-1's camera (art1_bench.py DV_CAM: flyTo instant,
// stand-off agl / tan(tilt), beacon off) to TF8's sheet poses (20 sites x dark 233 m/12 deg, 100 m, 500 m, 2.5 km, 25 km at
// 35 deg) and ART-1's grid (4 places x 8 heights at 35 deg, 100/294/1500 m at 15 and 60 deg), and record the canvas calls of
// the last frame in A2's harness (fixed clock, local data, points kept). Prints JSON { pose: sha256 of the call record }.
// Two themes with equal records draw equal pictures, call for call.
//   node drawlog_diff.mjs <theme> > out.json      (LINE_POINTS, PYLONS_FP as for ci.sh; the GridAtlas clone via gaData())
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
const THEME = path.resolve(process.argv[2]);
const { openPage, gaData, GA_REL } = await import(pathToFileURL(path.join(THEME, 'headless/pilot-headless.mjs')).href);
const GA = gaData(); if (!GA) { console.error('no GridAtlas clone'); process.exit(2); }
const LP = process.env.LINE_POINTS, FP = process.env.PYLONS_FP;
if (!LP || !FP) { console.error('LINE_POINTS and PYLONS_FP must be set'); process.exit(2); }
const GA_ROOT = path.resolve(GA).slice(0, -GA_REL.replace(/\/$/, '').length);
const SITES = {   // TF8's vr_sheet.py SITES, ART-1's four first (art1_bench.py PLACES, their headings)
  thorpe: [53.5755438, -1.0894264, 240], abham: [50.4716794, -3.7303549, 20], l132: [50.4735924, -3.6448701, 46], l275: [53.5832693, -1.2828074, 212],
  littlebrook: [51.4636352, 0.2376491, 30], rochdale: [53.6218119, -2.215915, 30], burwell: [52.2808426, 0.3126041, 30], clevehill: [51.3397411, 0.9387812, 30],
  knocknagael: [57.4219811, -4.2457693, 30], whitelee: [55.6803917, -4.3035851, 30], humbergw: [53.7470308, -0.2317193, 30], oldbrompton: [51.4869228, -0.1946898, 30],
  nechells: [52.5066918, -1.8575714, 30], barnstaple: [51.0675683, -4.0543372, 30], bedlington: [55.1327848, -1.5909, 30], llynfi: [51.5710904, -3.6126859, 30],
  hawthorn: [54.8061979, -1.3979132, 30], methlick: [57.4216216, -2.245769, 30], hawton: [53.0363805, -0.8125187, 30], trident: [51.4719914, -3.1496277, 30] };
const TF8 = [[233, 12], [100, 35], [500, 35], [2500, 35], [25000, 35]];
const A1 = [40, 100, 233, 294, 500, 800, 1500, 2500].map(h => [h, 35]).concat([[100, 15], [100, 60], [294, 15], [294, 60], [1500, 15], [1500, 60]]);
const cells = [];
for (const s of Object.keys(SITES)) for (const p of TF8) cells.push([s, ...p]);
for (const s of ['thorpe', 'abham', 'l132', 'l275']) for (const p of A1) if (!cells.some(c => c[0] === s && c[1] === p[0] && c[2] === p[1])) cells.push([s, ...p]);
const page = openPage({ theme: THEME, width: 390, height: 844, dpr: 2, mobile: true, touch: true, reducedMotion: true, mirror: GA_ROOT,
  storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true } },
  routes: [{ url: '/data/line-points/202612061900/', dir: LP }, { url: 'substations-footprints.odbl.json', file: FP }] });
page.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'the page ready' });
page.wait(() => Promise.all(['400', '275', '132', '66', 'subs'].map(k => PILOT.layer('grid')._api.load(k))).then(() => 1, () => 0));
page.keepPoints();
const out = {};
for (const [s, h, t] of cells) {
  const [la, lo, hdg] = SITES[s];
  page.wait((la, lo, h, t, hdg) => PILOT.flyTo(la, lo, { alt: h, dist: h / Math.tan(t * Math.PI / 180), hdg: hdg, instant: true, source: 'test', beacon: false }).then(() => 1, () => 0), la, lo, h, t, hdg);
  try { page.until(() => !PILOT.pylons || !PILOT.pylons.stats || (PILOT.pylons.stats().frame && (PILOT.pylons.stats().frame.towers > 0 || !!PILOT.pylons.stats().frame.why)), { frames: 240, what: 'pylons' }); } catch (e) { /* as the sheet: a view with no tower and no reason waits its limit */ }
  page.frames(54);   // the sheet's 900 ms
  const shot = page.shot(), rec = JSON.stringify(shot.calls);
  out[`${s}_${h}_${t}`] = { sha256: crypto.createHash('sha256').update(rec).digest('hex'), calls: shot.calls.length };
}
const bad = await page.done();
out._problems = bad.map(b => b.kind + ': ' + b.message).slice(0, 10);
out._cells = cells.length;
process.stdout.write(JSON.stringify(out, null, 1) + '\n');
