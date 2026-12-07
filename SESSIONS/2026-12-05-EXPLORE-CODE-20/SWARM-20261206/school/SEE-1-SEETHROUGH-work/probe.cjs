#!/usr/bin/env node
// ST-1 probe: same inputs as site.cjs, for row indices; reports towers and gantries by line class, and the same run
// with others = [] (to see the "line lands at another substation: stop" rule, model.js:186-187). model.js unmodified.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const [stDir, gaData, ...idx] = process.argv.slice(2);
const SeeModel = require(path.join(stDir, 'model.js'));
const dj = fs.readFileSync(path.join(stDir, 'descent.js'), 'utf8');
const SUB = JSON.parse(/\/\*DATA-BEGIN\*\/(\{[\s\S]*?\})\/\*DATA-END\*\//.exec(dj)[1]);
const arr = s => s.split(',').map(x => parseInt(x, 36));
const dl = arr(SUB.lon), da = arr(SUB.lat), vi = arr(SUB.v), n = SUB.n;
const lon = [], lat = []; { let L = 0, A = 0; for (let i = 0; i < n; i++) { L += dl[i]; A += da[i]; lon[i] = L / 1e5; lat[i] = A / 1e5; } }
const sb = { window: {} }; vm.runInNewContext(fs.readFileSync(path.join(stDir, 'grid-data.js'), 'utf8'), sb);
const names = sb.window.KGGridData.substations.names;
const fpj = JSON.parse(fs.readFileSync(path.join(stDir, 'data/substations-footprints.odbl.json')));
const byI = {}, all = [];
(fpj.f || []).forEach(r => { const ring = r[2]; let w = 180, s = 90, e = -180, nn = -90; ring.forEach(p => { w = Math.min(w, p[0]); e = Math.max(e, p[0]); s = Math.min(s, p[1]); nn = Math.max(nn, p[1]); });
  const o = { i: r[0], ring, bbox: [w, s, e, nn] }; byI[r[0]] = o; all.push(o); });
const lines = {};
for (const kv of ['400', '275', '220', '132', '66']) { const L = []; (JSON.parse(fs.readFileSync(path.join(gaData, 'grid_' + kv + 'kv.geojson'))).features || []).forEach(f => { const g = f.geometry; if (!g) return;
  (g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []).forEach(c => { let w = 180, s = 90, e = -180, nn = -90; c.forEach(p => { w = Math.min(w, p[0]); e = Math.max(e, p[0]); s = Math.min(s, p[1]); nn = Math.max(nn, p[1]); }); L.push({ bbox: [w, s, e, nn], coords: c }); }); }); lines[kv] = L; }
const others = (la, lo, km) => { const dla = km / 110.574, dn = km / (111.32 * Math.cos(la * Math.PI / 180)); return all.filter(o => o.bbox[2] > lo - dn && o.bbox[0] < lo + dn && o.bbox[3] > la - dla && o.bbox[1] < la + dla); };
for (const s of idx) {
  const i = +s, rec = { i, name: names[i], lat: lat[i], lon: lon[i], volt: SUB.vd[vi[i]] || '' }, ring = byI[i] ? byI[i].ring : null;
  for (const mode of ['page', 'no-others']) {
    const m = SeeModel.substation(rec, { footprint: ring, lines, others: mode === 'page' ? others(rec.lat, rec.lon, 6) : [], osm: null });
    const by = {}; m.groups.forEach(g => { if (g.kind === 'tower' || g.kind === 'gantry') { const k = g.kind + ' ' + g.kv; by[k] = (by[k] || 0) + 1; } });
    console.log(i, rec.name, rec.volt, mode, 'towers', m.stats.towers, 'bays', m.stats.bays, JSON.stringify(by), 'others', mode === 'page' ? others(rec.lat, rec.lon, 6).length : 0, 'end', m.end.toFixed(2));
  }
}
