#!/usr/bin/env node
/* SEETHROUGH-STUDY measurement (read only, Node, no browser, no network).
   Runs See Through's own rule, SeeModel.substation (kuiper-belt see-through/202611020012/model.js, unmodified, loaded with
   require), for all 5,800 rows of its substation table, with the inputs the page gives it (see3d.js:187-195):
     footprint  data/substations-footprints.odbl.json            (see3d.js:35-44)
     lines      GridAtlas atlas-v9 grid_{400,275,220,132,66}kv   (see3d.js:45-58; coordinates only, properties never read)
     others     outlines within 6 km                             (see3d.js:75-78, :194)
     osm        null  (the page adds one Overpass answer per site; that moves gantries and plant, never a tower:
                       towersOn(arm, cls, others, own) at model.js:171-197 takes no osm input)
   and counts what it draws. Then it repeats each site with only the release ways whose source way is tagged
   power=cable, to count the towers and gantries that stand on cable ways. Cable flag: release feature i is the tagged v7
   feature i (same count; end points within 0.002 degrees), power == 'cable': the rule of cosmic pkg/WP15
   tools/explore/theme/pilot_lines3d_place.py:1-13.
   Usage: node measure.cjs SEE_THROUGH_DIR GRIDATLAS_V9_DATA_DIR GG2050_V7_DATA_DIR OUT_JSON */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const [stDir, gaData, v7Data, outPath] = process.argv.slice(2);
if (!stDir || !gaData || !v7Data || !outPath) { console.error('usage: measure.cjs SEE_THROUGH_DIR V9_DATA V7_DATA OUT_JSON'); process.exit(2); }
const SeeModel = require(path.join(stDir, 'model.js'));
const crypto = require('crypto');
const INPUTS = {};   // git blob id of every file read, so the run can be repeated on the same bytes
const blobId = buf => crypto.createHash('sha1').update('blob ' + buf.length + '\0').update(buf).digest('hex');
const labelOf = p => p.indexOf(stDir) === 0 ? 'kuiper-belt see-through/202611020012/' + path.relative(stDir, p)
  : p.indexOf(gaData) === 0 ? 'gridatlas atlas/releases/202608300453-atlas-v9/data/' + path.relative(gaData, p)
  : p.indexOf(v7Data) === 0 ? 'globalgrid2050 repd_grid_atlasv7/data/' + path.relative(v7Data, p) : p;
const readBuf = p => { const buf = fs.readFileSync(p); INPUTS[labelOf(p)] = blobId(buf); return buf; };
const readJSON = p => JSON.parse(readBuf(p).toString('utf8'));

// ---- the substation table, decoded as descent.js:72-81 does
const dj = readBuf(path.join(stDir, 'descent.js')).toString('utf8');
readBuf(path.join(stDir, 'model.js')); readBuf(path.join(stDir, 'pf.js'));
const mm = /\/\*DATA-BEGIN\*\/(\{[\s\S]*?\})\/\*DATA-END\*\//.exec(dj);
const SUB = JSON.parse(mm[1]);
const arr = s => s.split(',').map(x => parseInt(x, 36));
const dl = arr(SUB.lon), da = arr(SUB.lat), vi = arr(SUB.v), n = SUB.n;
const lon = new Float64Array(n), lat = new Float64Array(n);
{ let L = 0, A = 0; for (let i = 0; i < n; i++) { L += dl[i]; A += da[i]; lon[i] = L / 1e5; lat[i] = A / 1e5; } }
// names: grid-data.js is data only, "(window.KGGridData = {...})"; evaluated in an empty sandbox
const sb = { window: {} }; vm.runInNewContext(readBuf(path.join(stDir, 'grid-data.js')).toString('utf8'), sb);
const names = (sb.window.KGGridData && sb.window.KGGridData.substations && sb.window.KGGridData.substations.names) || {};

// ---- footprints (see3d.js:37-41)
const fpj = readJSON(path.join(stDir, 'data/substations-footprints.odbl.json'));
const byI = {}, all = [];
(fpj.f || []).forEach(r => { const ring = r[2]; let w = 180, s = 90, e = -180, nn = -90; ring.forEach(p => { if (p[0] < w) w = p[0]; if (p[0] > e) e = p[0]; if (p[1] < s) s = p[1]; if (p[1] > nn) nn = p[1]; });
  const o = { i: r[0], ring, bbox: [w, s, e, nn] }; byI[r[0]] = o; all.push(o); });

// ---- lines (see3d.js:47-56) and the cable flag per release feature
const KVS = ['400', '275', '220', '132', '66'];
const lines = {}, cable = {}, joinNote = {};
for (const kv of KVS) {
  const g9 = readJSON(path.join(gaData, 'grid_' + kv + 'kv.geojson')).features || [];
  const L = [];
  g9.forEach(f => { const g = f.geometry; if (!g) return;
    (g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []).forEach(c => {
      let w = 180, s = 90, e = -180, nn = -90; c.forEach(p => { if (p[0] < w) w = p[0]; if (p[0] > e) e = p[0]; if (p[1] < s) s = p[1]; if (p[1] > nn) nn = p[1]; });
      L.push({ bbox: [w, s, e, nn], coords: c }); }); });
  lines[kv] = L;
  const p7 = path.join(v7Data, 'grid_' + kv + 'kv.geojson');
  const g7 = fs.existsSync(p7) ? (readJSON(p7).features || []) : null;
  let ok = !!g7 && g7.length === g9.length && L.length === g9.length, bad = 0;
  if (ok) for (let i = 0; i < g9.length; i++) {
    const a = g9[i].geometry.coordinates, b = g7[i].geometry.coordinates;
    const near = (p, q) => Math.abs(p[0] - q[0]) < 0.002 && Math.abs(p[1] - q[1]) < 0.002;
    if (!(near(a[0], b[0]) && near(a[a.length - 1], b[b.length - 1]))) bad++;
  }
  if (bad) ok = false;
  cable[kv] = ok ? g7.map(f => (f.properties || {}).power === 'cable') : null;
  joinNote[kv] = { release: g9.length, tagged: g7 ? g7.length : null, endpointMismatch: bad, joined: ok, cables: ok ? cable[kv].filter(Boolean).length : null,
    releaseVertices: L.reduce((a, l) => a + l.coords.length, 0), cableVertices: ok ? L.reduce((a, l, i) => a + (cable[kv][i] ? l.coords.length : 0), 0) : null };
}

// ---- spatial prefilter (a superset of the model's own box test at model.js:232, :237, so results are unchanged)
const CELL = 0.25, key = (x, y) => Math.floor(x / CELL) + ':' + Math.floor(y / CELL);
function gridOf(items) { const G = new Map(); items.forEach((o, idx) => { const b = o.bbox; for (let x = Math.floor(b[0] / CELL); x <= Math.floor(b[2] / CELL); x++) for (let y = Math.floor(b[1] / CELL); y <= Math.floor(b[3] / CELL); y++) { const k = x + ':' + y; let a = G.get(k); if (!a) G.set(k, a = []); a.push(idx); } }); return G; }
const lineGrid = {}; KVS.forEach(kv => { lineGrid[kv] = gridOf(lines[kv]); });
const fpGrid = gridOf(all);
function near(G, items, lo, la, mLon, mLat) {
  const seen = new Set(), out = [];
  for (let x = Math.floor((lo - mLon) / CELL); x <= Math.floor((lo + mLon) / CELL); x++) for (let y = Math.floor((la - mLat) / CELL); y <= Math.floor((la + mLat) / CELL); y++) {
    const a = G.get(x + ':' + y); if (!a) continue; for (const idx of a) if (!seen.has(idx)) { seen.add(idx); out.push(idx); } }
  out.sort((p, q) => p - q); return out;
}
function others(la, lo, km) {   // see3d.js:75-78
  const dlat = km / 110.574, dn = km / (111.32 * Math.cos(la * Math.PI / 180));
  return near(fpGrid, all, lo, la, dn + 0.01, dlat + 0.01).map(i => all[i]).filter(o => o.bbox[2] > lo - dn && o.bbox[0] < lo + dn && o.bbox[3] > la - dlat && o.bbox[1] < la + dlat);
}
const havKm = (a1, o1, a2, o2) => { const r = Math.PI / 180, p1 = a1 * r, p2 = a2 * r, dp = p2 - p1, dq = (o2 - o1) * r; const h = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dq / 2) ** 2; return 2 * 6378.137 * Math.asin(Math.min(1, Math.sqrt(h))); };

// ---- run
const T = { n, failed: 0, fenceMapped: 0, fenceEstimated: 0, voltageAssumed: 0, withLanding: 0, withTower: 0, landings: 0, arms: 0, armKm: 0,
  towers: 0, towersVertex: 0, towersInfill: 0, noLine: 0,
  cable: { sitesWithCableLanding: 0, sitesWithTowerOnCable: 0, sitesAllLandingsCable: 0, landings: 0, arms: 0, towers: 0, towersVertex: 0, towersInfill: 0 },
  byClass: {}, endSeconds: [], check: { lineOnlyTowers: 0, lineOnlyLandings: 0, sitesNotAdditive: 0 } };
const sites = [];
const t0 = Date.now();
for (let i = 0; i < n; i++) {
  const la = lat[i], lo = lon[i], rec = { i, name: names[i] || '', lat: la, lon: lo, volt: SUB.vd[vi[i]] || '' };
  const ring = byI[i] ? byI[i].ring : null, oth = others(la, lo, 6);
  const nearIdx = {}, ln = {}, lnCable = {}, lnLine = {};
  KVS.forEach(kv => { nearIdx[kv] = near(lineGrid[kv], lines[kv], lo, la, 0.3, 0.2); ln[kv] = nearIdx[kv].map(k => lines[kv][k]);
    lnCable[kv] = cable[kv] ? nearIdx[kv].filter(k => cable[kv][k]).map(k => lines[kv][k]) : [];
    lnLine[kv] = cable[kv] ? nearIdx[kv].filter(k => !cable[kv][k]).map(k => lines[kv][k]) : ln[kv]; });
  let m, mc = null;
  try { m = SeeModel.substation(rec, { footprint: ring, lines: ln, others: oth, osm: null }); } catch (e) { T.failed++; continue; }
  const s = m.stats;
  if (s.fence === 'mapped') T.fenceMapped++; else T.fenceEstimated++;
  if (/assumed/.test(s.voltage)) T.voltageAssumed++;
  if (s.bays > 0) T.withLanding++; else T.noLine++;
  if (s.towers > 0) T.withTower++;
  T.landings += s.bays; T.arms += s.arms; T.armKm += s.armKm; T.towers += s.towers; T.towersVertex += s.towersMapped; T.towersInfill += s.towersInfill;
  T.endSeconds.push(m.end);
  m.groups.forEach(g => { if (g.kind !== 'tower') return; const c = String(g.kv), B = T.byClass[c] || (T.byClass[c] = { towers: 0, vertex: 0, infill: 0 }); B.towers++; if (g.est) B.infill++; else B.vertex++; });
  let cs = null;
  if (s.bays > 0 && KVS.some(kv => lnCable[kv].length)) {
    try { mc = SeeModel.substation(rec, { footprint: ring, lines: lnCable, others: oth, osm: null }); } catch (e) { mc = null; }
    if (mc) { cs = mc.stats;
      if (cs.bays > 0) { T.cable.sitesWithCableLanding++; if (cs.bays === s.bays) T.cable.sitesAllLandingsCable++; }
      if (cs.towers > 0) T.cable.sitesWithTowerOnCable++;
      T.cable.landings += cs.bays; T.cable.arms += cs.arms; T.cable.towers += cs.towers; T.cable.towersVertex += cs.towersMapped; T.cable.towersInfill += cs.towersInfill; }
  }
  // additivity check: the towers of the cable-only and the line-only runs must add up to the towers of the full run
  { let tl = 0, bl = 0; if (s.bays > 0) { try { const ml = SeeModel.substation(rec, { footprint: ring, lines: lnLine, others: oth, osm: null }); tl = ml.stats.towers; bl = ml.stats.bays; } catch (e) { tl = -1; } }
    T.check.lineOnlyTowers += Math.max(0, tl); T.check.lineOnlyLandings += bl;
    if (tl + (cs ? cs.towers : 0) !== s.towers || bl + (cs ? cs.bays : 0) !== s.bays) T.check.sitesNotAdditive++; }
  sites.push({ i, name: rec.name, lat: +la.toFixed(5), lon: +lo.toFixed(5), volt: rec.volt, fence: s.fence, landings: s.bays, towers: s.towers, vertex: s.towersMapped, infill: s.towersInfill,
    cableLandings: cs ? cs.bays : 0, cableTowers: cs ? cs.towers : 0, kmLondon: +havKm(la, lo, 51.5074, -0.1278).toFixed(1), end: +m.end.toFixed(2) });
}
T.armKm = +T.armKm.toFixed(1);
const es = T.endSeconds.slice().sort((a, b) => a - b); T.endSeconds = { min: +es[0].toFixed(2), median: +es[es.length >> 1].toFixed(2), max: +es[es.length - 1].toFixed(2) };
T.runMs = Date.now() - t0;
const london = sites.filter(s => s.kmLondon <= 12 && s.cableTowers > 0).sort((a, b) => b.cableTowers - a.cableTowers).slice(0, 12)
  .map(s => ({ i: s.i, name: s.name || '(no name in the public file)', volt: s.volt, kmFromCentralLondon: s.kmLondon, towers: s.towers, towersOnCableWays: s.cableTowers, landings: s.landings, cableLandings: s.cableLandings }));
const londonAll = sites.filter(s => s.kmLondon <= 12);
const out = { what: 'See Through model.js run unmodified over its 5,800 rows; counts of what it draws',
  attribution: 'Substations, lines and outlines (c) OpenStreetMap contributors, ODbL 1.0, as published in GridAtlas atlas-v9 and globalgrid2050 repd_grid_atlasv7',
  note: 'Illustrative public data, not live. A tower counted here is one the model draws, not one known to exist. Cable = the source way is tagged power=cable.',
  inputs: INPUTS, join: joinNote, totals: T,
  london12km: { sites: londonAll.length, withTower: londonAll.filter(s => s.towers > 0).length, withTowerOnCableWay: londonAll.filter(s => s.cableTowers > 0).length,
    towers: londonAll.reduce((a, s) => a + s.towers, 0), towersOnCableWays: londonAll.reduce((a, s) => a + s.cableTowers, 0), top: london } };
fs.writeFileSync(outPath, JSON.stringify(out, null, 1) + '\n');
console.log(JSON.stringify(out, null, 1));
