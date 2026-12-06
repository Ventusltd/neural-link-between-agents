// A7: the page's own JavaScript work a frame (core and every module, drawing into A2's recording context), before and
// after, in node. It is not a phone and not a browser's raster; it shows whether the scripts do more work.
// Usage: node jscost.mjs THEME label
import fs from 'node:fs';
import zlib from 'node:zlib';
import { openPage } from '/tmp/vk/build/A2/headless/pilot-headless.mjs';
const theme = process.argv[2], label = process.argv[3], P28 = -28 * Math.PI / 180, ZIP = '/home/claude/src/data-grid-gb/ukpn-secondary/ukpn-secondary-site-transformers.zip';
const page = openPage({ theme, dpr: 3, mirror: '/home/claude/gridatlas', storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true }, 'p-lines3d-on': '1' } });
page.until(() => PILOT.debug().ready);
page.pose({ lat: 51.5074, lon: -0.1278, agl: 300, pitch: P28 });
page.until(() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return a && ['400', '275', '132', '66', 'subs'].every(k => a.state[k].state === 'ready'); }, { frames: 3600, idle: 20 });
const buf = fs.readFileSync(ZIP), dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength), start = 30 + dv.getUint16(26, true) + dv.getUint16(28, true);
page.g.__a7raw = JSON.parse(zlib.inflateRawSync(buf.subarray(start, start + dv.getUint32(18, true))).toString('utf8'));
page.eval(() => { var K = PILOT.ukpn.kernel(window), r = K.normalize(window.__a7raw), p = K.pack(r, 0.02); PILOT.ukpn._adopt(p.o); window.__a7raw = null; return true; });
const out = { label, rows: [] };
for (const [name, o] of [['13 km over London, pitched 28', { lat: 51.5074, lon: -0.1278, agl: 13000 }], ['13 km over 52.5, -1.5, pitched 28', { lat: 52.5, lon: -1.5, agl: 13000 }],
  ['2,400 m over central London', { lat: 51.5074, lon: -0.1278, agl: 2400 }], ['300 m over central London (secondaries)', { lat: 51.5074, lon: -0.1278, agl: 300 }],
  ['1,500 m over Croydon (secondaries)', { lat: 51.3762, lon: -0.0982, agl: 1500 }], ['300 km over 52.5, -1.5', { lat: 52.5, lon: -1.5, agl: 300000, pitch: -1.25 }]]) {
  page.work(20); page.eval(() => { PILOT.budget.quality(1); return true; });
  page.pose({ lat: o.lat, lon: o.lon, agl: o.agl, hdg: 0, pitch: o.pitch == null ? P28 : o.pitch, hold: true, frames: 40 });
  let best = Infinity;
  for (let b = 0; b < 6; b++) { const t0 = performance.now(); page.frames(40); best = Math.min(best, (performance.now() - t0) / 40); }
  const lay = page.eval(() => { const m = {}; (PILOT.debug().layers || []).forEach(l => { if (['grid', 'grid-subs', 'lines3d-beacons', 'ukpn', 'zoom-wide', 'budget'].includes(l.id)) m[l.id] = +(+l.ms).toFixed(3); }); return m; });
  out.rows.push({ name, msFrame: +best.toFixed(3), layers: lay });
}
process.stdout.write(JSON.stringify(out));
