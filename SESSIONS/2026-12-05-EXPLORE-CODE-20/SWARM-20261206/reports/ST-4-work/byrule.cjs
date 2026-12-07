#!/usr/bin/env node
/* ST-4 (SEE-1) measurement, read only, Node, no browser, no network.
   Runs See Through's SeeModel.substation (kuiper-belt see-through/202611020012/model.js, unmodified, blob f4f93e96)
   for GridAtlas atlas-v9 rows given by index, with the inputs see3d.js gives it: the outline from the edition's
   footprints file, the atlas-v9 line files, others within 6 km, and osm = null (none of these rows has a saved
   Overpass answer, so this is what the model draws when the live Overpass call returns nothing).
   Prints, per row: stats, the by-rule transformers and gantries with their positions in metres on the anchor's
   tangent plane (x east, y north) and their heights, and the frame. Adapted from ST-1's /tmp/st1/scripts/site.cjs.
   Usage: node byrule.cjs ST_DIR V9_DATA_DIR ROW [ROW...]  */
'use strict';
const fs = require('fs'), path = require('path');
const [stDir, gaData, ...rows] = process.argv.slice(2);
const SeeModel = require(path.join(stDir, 'model.js'));
const sub = JSON.parse(fs.readFileSync(path.join(gaData, 'grid_substations.geojson'))).features;
const fpj = JSON.parse(fs.readFileSync(path.join(stDir, 'data/substations-footprints.odbl.json')));
const byI = {}, all = [];
(fpj.f || []).forEach(r => { const ring = r[2]; let w = 180, s = 90, e = -180, nn = -90;
  ring.forEach(p => { w = Math.min(w, p[0]); e = Math.max(e, p[0]); s = Math.min(s, p[1]); nn = Math.max(nn, p[1]); });
  const o = { i: r[0], ring, bbox: [w, s, e, nn] }; byI[r[0]] = o; all.push(o); });
const lines = {};
for (const kv of ['400', '275', '220', '132', '66']) {
  const L = [];
  (JSON.parse(fs.readFileSync(path.join(gaData, 'grid_' + kv + 'kv.geojson'))).features || []).forEach(f => {
    const g = f.geometry; if (!g) return;
    (g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []).forEach(c => {
      let w = 180, s = 90, e = -180, nn = -90;
      c.forEach(p => { w = Math.min(w, p[0]); e = Math.max(e, p[0]); s = Math.min(s, p[1]); nn = Math.max(nn, p[1]); });
      L.push({ bbox: [w, s, e, nn], coords: c }); }); });
  lines[kv] = L;
}
const others = (la, lo, km) => { const dla = km / 110.574, dn = km / (111.32 * Math.cos(la * Math.PI / 180));
  return all.filter(o => o.bbox[2] > lo - dn && o.bbox[0] < lo + dn && o.bbox[3] > la - dla && o.bbox[1] < la + dla); };
const out = [];
for (const r of rows.map(Number)) {
  const f = sub[r], p = f.properties || {}, c = f.geometry.coordinates;
  const rec = { i: r, name: p.name || '', lat: c[1], lon: c[0], volt: p.voltage || '' };
  const ring = byI[r] ? byI[r].ring : null;
  const m = SeeModel.substation(rec, { footprint: ring, lines, others: others(rec.lat, rec.lon, 6), osm: null });
  // heights of the tallest vertex in each group kind (metres above that vertex's ground)
  const top = {};
  m.groups.forEach(g => { let hmax = 0;
    for (let k = g.start; k < g.start + g.count; k++) { const o = k * 14; hmax = Math.max(hmax, m.v[o + 2], m.v[o + 9]); }
    top[g.kind] = Math.max(top[g.kind] || 0, hmax); });
  const counts = {}; m.groups.forEach(g => { counts[g.kind] = (counts[g.kind] || 0) + 1; });
  out.push({ row: r, name: rec.name, volt: rec.volt, footprint: ring ? 'mapped, ' + ring.length + ' points' : 'none (estimated square)',
    frame: { hw: +m.frame.hw.toFixed(1), hd: +m.frame.hd.toFixed(1), area_m2: Math.round(m.frame.area) },
    stats: { fence: m.stats.fence, busbars: m.stats.busbars, transformers: m.stats.transformers, buildings: m.stats.buildings,
      gantries: m.stats.gantries, bays: m.stats.bays, towers: m.stats.towers },
    group_counts: counts, max_height_m_by_kind: Object.fromEntries(Object.entries(top).map(([k, v]) => [k, +v.toFixed(1)])),
    end_s: +m.end.toFixed(2), check_ok: SeeModel.check(m).ok });
}
console.log(JSON.stringify(out, null, 1));
