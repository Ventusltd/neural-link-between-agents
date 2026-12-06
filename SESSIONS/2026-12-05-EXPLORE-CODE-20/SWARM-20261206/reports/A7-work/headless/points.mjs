// A7: markers, beacons, labels and secondaries as really drawn (A2's headless harness). Usage: node points.mjs THEME label
import { openPage } from '/tmp/vk/build/A2/headless/pilot-headless.mjs';
import fs from 'node:fs';
import zlib from 'node:zlib';
const theme = process.argv[2], label = process.argv[3] || theme, RAD = Math.PI / 180, P28 = -28 * RAD;
const ZIP = '/home/claude/src/data-grid-gb/ukpn-secondary/ukpn-secondary-site-transformers.zip';
const page = openPage({ theme, dpr: 3, mirror: '/home/claude/gridatlas', routes: [{ url: 'ukpn-secondary-site-transformers.zip', file: ZIP, type: 'application/zip' }],
  storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true }, 'p-lines3d-on': '1' } });
page.until(() => PILOT.debug().ready, { what: 'core ready' });
page.pose({ lat: 51.5074, lon: -0.1278, agl: 300, pitch: P28 });
page.until(() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return a && ['400', '275', '132', '66', 'subs'].every(k => a.state[k].state === 'ready'); }, { frames: 3600, idle: 20, what: 'grid files loaded' });
const out = { label, views: [], ukpn: { loaded: false, views: [] } };
// The stand-in has no crypto.subtle and no DecompressionStream, so the archive is unpacked here in node and handed to
// the module's own normalize(), pack() and adopt (PILOT.ukpn.kernel, PILOT.ukpn._adopt): the same rows in the same order.
let ukpnErr = null;
try {
  const buf = fs.readFileSync(ZIP), dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength), start = 30 + dv.getUint16(26, true) + dv.getUint16(28, true);
  page.g.__a7raw = JSON.parse(zlib.inflateRawSync(buf.subarray(start, start + dv.getUint32(18, true))).toString('utf8'));
  out.ukpn.loaded = page.eval(() => { var K = PILOT.ukpn.kernel(window), r = K.normalize(window.__a7raw), p = K.pack(r, 0.02); PILOT.ukpn._adopt(p.o); window.__a7raw = null; return PILOT.ukpn.loaded() && PILOT.ukpn.count(); });
} catch (e) { ukpnErr = String(e.message).slice(0, 300); }
out.ukpn.error = ukpnErr;
function subs(name, o, q) {
  page.work(20); page.eval(q => { PILOT.budget.quality(q); return true; }, q || 1);
  page.pose({ lat: o.lat, lon: o.lon, agl: o.agl, hdg: o.hdg || 0, pitch: o.pitch == null ? P28 : o.pitch, hold: true, frames: 4 });
  const shot = page.frames(2).shot();
  const r = page.eval(() => {
    const S = PILOT.layer('grid')._api.subs(), v = window.__headless.view, gs = PILOT.layer('grid-subs'), bl = PILOT.layer('lines3d-beacons'), CL = [400, 275, 132, 66, 33];
    // every substation whose true projection is on screen (the module's own 20 px margin), inside the module's data box
    const b = v.bbox, c = v.cam, dla = 0.9, dlo = 0.9 / Math.max(0.2, Math.cos(c.lat * Math.PI / 180)), box = { s: Math.max(b.s, c.lat - dla), n: Math.min(b.n, c.lat + dla), w: Math.max(b.w, c.lon - dlo), e: Math.min(b.e, c.lon + dlo) };
    const on = [0, 0, 0, 0, 0], dr = [0, 0, 0, 0, 0]; let nOn = 0;
    for (let i = 0; i < S.n; i++) { if (S.lat[i] < box.s || S.lat[i] > box.n || S.lon[i] < box.w || S.lon[i] > box.e) continue; const p = v.project(S.lat[i], S.lon[i], null); if (!p || p.x < -20 || p.y < -20 || p.x > v.w + 20 || p.y > v.h + 20) continue; nOn++; on[CL.indexOf(S.cls[i])]++; }
    for (const o of gs._drawn) dr[CL.indexOf(S.cls[o.i])]++;
    const caps = PILOT.budget.caps(v), lab = PILOT.labels();
    return { lod: v.lod, onScreen: nOn, onByClass: on, markers: gs._drawn.length, markersByClass: dr, cap: caps.nodes, beacons: bl ? bl._n : null, labelCap: lab.cap,
      names: lab.drawn.filter(l => l.group === 'grid-subs').map(l => l.t), even: (PILOT.budget.stats().even || {})['grid-subs'] || null };
  });
  const fills = shot.fills({ layer: 'grid-subs' }).length, strokes = shot.strokes({ layer: 'grid-subs' }).length;
  out.views.push({ name, agl: o.agl, q: q || 1, ...r, paints: fills + strokes, dup: shot.duplicateLabels() });
}
const PLACES = [['London', 51.5074, -0.1278], ['Birmingham', 52.4862, -1.8904], ['Manchester', 53.4808, -2.2426], ['Glasgow', 55.8642, -4.2518], ['Norwich', 52.6309, 1.2974], ['Cardiff', 51.4816, -3.1791], ['Inverness', 57.4778, -4.2247]];
for (const [n, la, lo] of PLACES) for (const agl of [300, 1500, 4000, 12000]) subs(n, { lat: la, lon: lo, agl });
subs('Croydon', { lat: 51.3762, lon: -0.0982, agl: 1000 });
subs('52.5, -1.5', { lat: 52.5, lon: -1.5, agl: 13000 }); subs('52.5, -1.5', { lat: 52.5, lon: -1.5, agl: 24000 });
// secondaries
function sec(name, o, q, capOverride) {
  page.work(20); page.eval((q, cap) => { PILOT.budget.quality(q); if (cap) { PILOT.budget.TIERS[0].agg.secMax = cap; PILOT.budget.TIERS[1].agg.secMax = cap; } else { PILOT.budget.TIERS[0].agg.secMax = 6000; PILOT.budget.TIERS[1].agg.secMax = 8000; } return true; }, q || 1, capOverride || 0);
  page.pose({ lat: o.lat, lon: o.lon, agl: o.agl, hdg: 0, pitch: P28, hold: true, frames: 4 });
  const shot = page.frames(3).shot();
  const r = page.eval(() => {
    const U = PILOT.ukpn, v = window.__headless.view, iv = U.inView ? U.inView() : null, st = (PILOT.budget.stats().even || {}).ukpn || null, caps = PILOT.budget.caps(v);
    return { lod: v.lod, loaded: U.loaded(), inView: iv, even: st, cap: caps.aggregate.secMax, panel: (document.querySelector('[data-p-ukpn-view]') || {}).textContent || null };
  });
  const fl = shot.fills({ layer: 'ukpn' }), arcs = fl.reduce((n, c) => n + (c.arcs || c.n || 0), 0);
  out.ukpn.views.push({ name, agl: o.agl, q: q || 1, capOverride: capOverride || null, ...r, fillCalls: fl.length, strokes: shot.strokes({ layer: 'ukpn' }).length, texts: shot.labelsDrawn.filter(l => l.group === 'ukpn').length });
}
if (out.ukpn.loaded) {
  for (const [n, la, lo] of [['central London', 51.5074, -0.1278], ['Croydon', 51.3762, -0.0982], ['Norwich', 52.6309, 1.2974]]) for (const agl of [120, 300, 1000, 1500, 2400]) sec(n, { lat: la, lon: lo, agl });
  sec('central London', { lat: 51.5074, lon: -0.1278, agl: 1500 }, 3);
  sec('Croydon, cap forced to 600', { lat: 51.3762, lon: -0.0982, agl: 1500 }, 1, 600);
}
sec('Thorpe Marsh', { lat: 53.5886, lon: -1.0906, agl: 300 });
page.run(1200);   // the panel line is refreshed once a second
out.ukpn.thorpePanel = page.eval(() => ({ panel: (document.querySelector('[data-p-ukpn-view]') || {}).textContent || null, inView: PILOT.ukpn.inView ? PILOT.ukpn.inView() : null }));
out.problems = (await page.done()).map(x => x.message).slice(0, 8); out.stubs = page.stubs();
process.stdout.write(JSON.stringify(out));
