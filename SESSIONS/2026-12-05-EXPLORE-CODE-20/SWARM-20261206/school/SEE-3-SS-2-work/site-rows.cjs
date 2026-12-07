#!/usr/bin/env node
/* ST-1 (SEE-1) measurement, read only, Node, no browser, no network.
   Runs See Through's SeeModel.substation (kuiper-belt see-through/202611020012/model.js, unmodified) for named sites,
   with the inputs see3d.js gives it (see3d.js:187-195): footprint, GridAtlas atlas-v9 lines, others within 6 km, and
   the saved Overpass answer where data/osm/index.json lists the site (else osm = null; the page would ask Overpass live).
   Prints what the model builds: stats, groups by kind (count, segments, t0 range, dur), end, extent, build time.
   Usage: node site.cjs ST_DIR V9_DATA_DIR NAME [NAME...]  */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), crypto = require('crypto');
const [stDir, gaData, ...want] = process.argv.slice(2);
const blob = b => crypto.createHash('sha1').update('blob ' + b.length + '\0').update(b).digest('hex');
const INPUTS = {};
const rd = p => { const b = fs.readFileSync(p); INPUTS[p] = blob(b); return b; };
rd(path.join(stDir, 'model.js')); rd(path.join(stDir, 'pf.js'));
const SeeModel = require(path.join(stDir, 'model.js'));
const dj = rd(path.join(stDir, 'descent.js')).toString('utf8');
const SUB = JSON.parse(/\/\*DATA-BEGIN\*\/(\{[\s\S]*?\})\/\*DATA-END\*\//.exec(dj)[1]);
const arr = s => s.split(',').map(x => parseInt(x, 36));
const dl = arr(SUB.lon), da = arr(SUB.lat), vi = arr(SUB.v), n = SUB.n;
const lon = [], lat = []; { let L = 0, A = 0; for (let i = 0; i < n; i++) { L += dl[i]; A += da[i]; lon[i] = L / 1e5; lat[i] = A / 1e5; } }
const sb = { window: {} }; vm.runInNewContext(rd(path.join(stDir, 'grid-data.js')).toString('utf8'), sb);
const names = (sb.window.KGGridData && sb.window.KGGridData.substations && sb.window.KGGridData.substations.names) || {};
const fpj = JSON.parse(rd(path.join(stDir, 'data/substations-footprints.odbl.json')));
const byI = {}, all = [];
(fpj.f || []).forEach(r => { const ring = r[2]; let w = 180, s = 90, e = -180, nn = -90; ring.forEach(p => { w = Math.min(w, p[0]); e = Math.max(e, p[0]); s = Math.min(s, p[1]); nn = Math.max(nn, p[1]); });
  const o = { i: r[0], ring, bbox: [w, s, e, nn] }; byI[r[0]] = o; all.push(o); });
const lines = {};
for (const kv of ['400', '275', '220', '132', '66']) {
  const L = []; (JSON.parse(rd(path.join(gaData, 'grid_' + kv + 'kv.geojson'))).features || []).forEach(f => { const g = f.geometry; if (!g) return;
    (g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []).forEach(c => {
      let w = 180, s = 90, e = -180, nn = -90; c.forEach(p => { w = Math.min(w, p[0]); e = Math.max(e, p[0]); s = Math.min(s, p[1]); nn = Math.max(nn, p[1]); });
      L.push({ bbox: [w, s, e, nn], coords: c }); }); });
  lines[kv] = L;
}
const others = (la, lo, km) => { const dla = km / 110.574, dn = km / (111.32 * Math.cos(la * Math.PI / 180));
  return all.filter(o => o.bbox[2] > lo - dn && o.bbox[0] < lo + dn && o.bbox[3] > la - dla && o.bbox[1] < la + dla); };
const osmIx = JSON.parse(rd(path.join(stDir, 'data/osm/index.json')));
const out = { inputs: INPUTS, sites: [] };
for (const w of want) {
  const hits = []; if (/^#\d+$/.test(w)) hits.push(+w.slice(1)); else for (let i = 0; i < n; i++) if ((names[i] || '').toLowerCase().indexOf(w.toLowerCase()) >= 0) hits.push(i);
  for (const i of hits) {
    const rec = { i, name: names[i] || '', lat: lat[i], lon: lon[i], volt: SUB.vd[vi[i]] || '' };
    const ring = byI[i] ? byI[i].ring : null;
    let osm = null, osmHow = 'none in the app: the page asks Overpass live (see3d.js:65-71); not asked here';
    if (osmIx.indexOf(i) >= 0) { osm = SeeModel.osmParse(JSON.parse(rd(path.join(stDir, 'data/osm/' + i + '.json'))), ring); osmHow = 'saved'; }
    const t0 = process.hrtime.bigint();
    const m = SeeModel.substation(rec, { footprint: ring, lines, others: others(rec.lat, rec.lon, 6), osm });
    const ms = Number(process.hrtime.bigint() - t0) / 1e6;
    const kinds = {};
    m.groups.forEach(g => { const k = kinds[g.kind] || (kinds[g.kind] = { groups: 0, segs: 0, t0min: 1e9, t0max: -1e9, dur: new Set(), mode: g.mode, est: 0 });
      k.groups++; k.segs += g.count; k.t0min = Math.min(k.t0min, g.t0); k.t0max = Math.max(k.t0max, g.t0); k.dur.add(g.dur); if (g.est) k.est++; });
    Object.values(kinds).forEach(k => { k.dur = [...k.dur]; k.t0min = +k.t0min.toFixed(3); k.t0max = +k.t0max.toFixed(3); });
    const segs = m.v.length / 14;
    out.sites.push({ i, name: rec.name, lat: rec.lat, lon: rec.lon, volt: rec.volt, footprint: ring ? ring.length + ' points' : null, osm: osmHow,
      stats: m.stats, frame: { hw: +m.frame.hw.toFixed(1), hd: +m.frame.hd.toFixed(1), area: Math.round(m.frame.area) }, extent: +m.extent.toFixed(1),
      end: +m.end.toFixed(3), segs, vertices: segs * 2, posBytes: segs * 2 * 16, groundBytes: segs * 2 * 4, groups: m.groups.length, grounds: m.grounds.length,
      buildMs: +ms.toFixed(1), check: SeeModel.check(m), kinds });
  }
}
console.log(JSON.stringify(out, null, 1));
