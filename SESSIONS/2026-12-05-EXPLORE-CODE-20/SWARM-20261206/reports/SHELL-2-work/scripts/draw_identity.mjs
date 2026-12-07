// SHELL-2: the drawing of a theme at fixed poses, as A2's harness records it (no browser; a fixed 60 Hz clock, so no machine
// timing can enter). Run once per theme, then compare the two outputs with draw_identity_compare.py.
//   PILOT_THEME=<theme> LINE_POINTS=<dir> PYLONS_FP=<file> node draw_identity.mjs <out.json>
// Poses: ART-1's bench (4 places x 40..2500 m at 35 deg, and 100/294/1500 m at 15 and 60 deg) and TF8's sheet (20 sites x
// the owner's dark view 233 m at 12 deg, 100 m, 500 m, 2.5 km, 25 km at 35 deg), the sites and headings of art1_bench.py and
// vr_sheet.py. GRID layers all on, reduced motion, the data from the local GridAtlas clone and the pinned points release.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';

const THEME = path.resolve(process.env.PILOT_THEME);
const HL = path.join(THEME, 'headless');
const { openPage, gaData, GA_REL } = await import(pathToFileURL(path.join(HL, 'pilot-headless.mjs')).href);
const GA = gaData(); if (!GA) { console.log('draw_identity: no GridAtlas clone'); process.exit(2); }
const LP = process.env.LINE_POINTS, FP = process.env.PYLONS_FP;
if (!LP || !FP) { console.log('draw_identity: LINE_POINTS and PYLONS_FP must be set'); process.exit(2); }
const GA_ROOT = path.resolve(GA).slice(0, -GA_REL.replace(/\/$/, '').length);
const ART1 = { thorpe: [53.5755438, -1.0894264, 240], abham: [50.4716794, -3.7303549, 20], l132: [50.4735924, -3.6448701, 46], l275: [53.5832693, -1.2828074, 212] };
const TF8 = { ...ART1, littlebrook: [51.4636352, 0.2376491, 30], rochdale: [53.6218119, -2.215915, 30], burwell: [52.2808426, 0.3126041, 30],
  clevehill: [51.3397411, 0.9387812, 30], knocknagael: [57.4219811, -4.2457693, 30], whitelee: [55.6803917, -4.3035851, 30],
  humbergw: [53.7470308, -0.2317193, 30], oldbrompton: [51.4869228, -0.1946898, 30], nechells: [52.5066918, -1.8575714, 30],
  barnstaple: [51.0675683, -4.0543372, 30], bedlington: [55.1327848, -1.5909, 30], llynfi: [51.5710904, -3.6126859, 30],
  hawthorn: [54.8061979, -1.3979132, 30], methlick: [57.4216216, -2.245769, 30], hawton: [53.0363805, -0.8125187, 30], trident: [51.4719914, -3.1496277, 30] };
const poses = [];
for (const s of Object.keys(ART1)) for (const [h, t] of [[40, 35], [100, 35], [233, 35], [294, 35], [500, 35], [800, 35], [1500, 35], [2500, 35], [100, 15], [100, 60], [294, 15], [294, 60], [1500, 15], [1500, 60]]) poses.push(['art1', s, h, t]);
for (const s of Object.keys(TF8)) for (const [h, t] of [[233, 12], [100, 35], [500, 35], [2500, 35], [25000, 35]]) poses.push(['tf8', s, h, t]);

const page = openPage({ theme: THEME, reducedMotion: true, mirror: GA_ROOT, storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true } },
  routes: [{ url: '/data/line-points/202612061900/', dir: LP }, { url: 'substations-footprints.odbl.json', file: FP }] });
page.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'the page ready' });
page.keepPoints();   // every path's points go into the record, so the comparison covers coordinates too
const out = { theme: THEME, poses: {} };
for (const [bench, s, h, t] of poses) {
  const [la, lo, hdg] = TF8[s];
  page.eval((a) => { PILOT.flyTo(a[0], a[1], { alt: a[2], dist: a[2] / Math.tan(a[4] * Math.PI / 180), hdg: a[3], instant: true, source: 'test', beacon: false }); return 1; }, [la, lo, h, hdg, t]);
  page.run(1500);
  const shot = page.frames(1).shot();
  const raw = JSON.stringify(shot.calls);
  const st = page.eval(() => ({ stopped: (PILOT.cartridges ? PILOT.cartridges() : []).filter(c => c.stopped).map(c => c.id), towers: PILOT.pylons && PILOT.pylons.stats ? (PILOT.pylons.stats().frame || {}).towers : null, cam: PILOT.camLL() }));
  out.poses[`${bench}:${s}_${h}_${t}`] = { sha256: crypto.createHash('sha256').update(raw).digest('hex'), calls: shot.calls.length, towers: st.towers, stopped: st.stopped, cam: st.cam };
}
out.stopped_at_end = page.eval(() => (PILOT.cartridges ? PILOT.cartridges() : []).filter(c => c.stopped));
out.warnings = page.warnings ? page.warnings() : undefined;
fs.writeFileSync(process.argv[2], JSON.stringify(out, null, 1));
console.log(`draw_identity: ${Object.keys(out.poses).length} poses recorded for ${THEME}; stopped cartridges at the end: ${JSON.stringify(out.stopped_at_end)}`);
