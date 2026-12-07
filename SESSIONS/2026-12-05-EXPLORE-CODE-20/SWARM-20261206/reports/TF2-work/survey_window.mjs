// Journey TF2 (orders/TESTFIX-20.md line TF2; owner: "survey land and grid with ease, and study any spot"): survey a
// 10 km window. At five sites (Thorpe Marsh, Cleve Hill, Bicker Fen, Abham, Beauly in the Highlands) the camera hangs
// straight down over the substation at the lowest height that shows the whole 10.24 km square, and what Drone View
// draws is compared with the files the page itself reads (GridAtlas atlas-v9, the REPD register or Pipeline News):
//   SUBS     every substation of the file on screen has a marker, in its voltage class's colour, or the GRID row says in
//            words how many are left out
//   LINES    every voltage the page reads with mapped sections on screen is stroked there, or its row says why not; a
//            voltage file the page does not read at all (220 kV) is reported, with the words the screen gives
//   REPD     with the REPD layer on, every project of the source on screen is drawn, less only those the layer says it
//            leaves out (known size under the height's floor, or over the pin cap); a project of unknown size is never
//            cut as small and never reads 0 MW
//   SPOT     where the tree has TF3's "This spot" card (pilot-spot.js): tapped at the centre it lists the file's three
//            nearest substations in order, each voltage switched on with its nearest line at the file's distance, and the
//            count of REPD projects within 5 km equal to the source's; unknowns in words, never 0
// Each site is flown at 60 pictures a second, at 20, and at an uneven rate (a fixed pseudo-random gap of 0 to 120 ms
// between frames); the result must not depend on the rate.
// Run: node tools/explore/theme/headless/journeys/survey_window.mjs  (PILOT_THEME=<tree>/tools/explore/theme;
//      GA_MIRROR=<gridatlas clone>; PN_CLONE=<globalgrid2050 clone>; TF2_SITES=thorpe,cleve; TF2_RATES=60,20,uneven;
//      TF2_OUT=<folder> writes survey.json)
// Lane TF2. Apache-2.0. Data: OpenStreetMap contributors (ODbL) via GridAtlas atlas-v9; REPD (DESNZ, OGL).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HL = [process.env.PILOT_HEADLESS, path.resolve(HERE, '..'), process.env.CI_A2_DIR, '/tmp/vk/build/A2/headless']
  .filter(Boolean).map(d => path.resolve(d)).find(d => fs.existsSync(path.join(d, 'pilot-headless.mjs')));
if (!HL) { console.log('headless survey window (TF2): skipped, no harness (pkg/A2 brings it; or set PILOT_HEADLESS)'); process.exit(process.env.HEADLESS_NOSKIP === '1' ? 1 : 0); }
const { openPage } = await import(pathToFileURL(path.join(HL, 'pilot-headless.mjs')).href);
const { suite, assert } = await import(pathToFileURL(path.join(HL, 'check.mjs')).href);
const THEME = process.env.PILOT_THEME ? path.resolve(process.env.PILOT_THEME) : path.resolve(HERE, '../..');
const MIRROR = process.env.GA_MIRROR || '/home/claude/gridatlas';
const GA_DATA = path.join(MIRROR, 'atlas/releases/202608300453-atlas-v9/data');
const PN = path.join(process.env.PN_CLONE || '/home/claude/src/globalgrid2050', 'uk_renewables_pipeline/202611221850/data/v9.1');
const src = f => { try { return fs.readFileSync(path.join(THEME, f), 'utf8'); } catch (e) { return ''; } };
const has = f => fs.existsSync(path.join(THEME, f));

const WINDOW_M = 10240;
const KINDS = ['400', '275', '132', '66'];
const COL = { 400: '#0054ff', 275: '#ff0000', 132: '#00cc00', 66: '#b200ff' };
const R_E = 6378137;
function dist(la1, lo1, la2, lo2) { const r = Math.PI / 180, a = Math.sin((la2 - la1) * r / 2) ** 2 + Math.cos(la1 * r) * Math.cos(la2 * r) * Math.sin((lo2 - lo1) * r / 2) ** 2; return 2 * R_E * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a)); }
const clsOf = v => v >= 350000 ? 400 : v >= 200000 ? 275 : v >= 100000 ? 132 : v >= 50000 ? 66 : 33;
const km = m => m >= 1000 ? (m / 1000).toFixed(1) + ' km' : Math.round(m) + ' m';

// The five sites: the substation itself from atlas-v9 grid_substations.geojson
const SITES = [
  { key: 'thorpe', name: 'Thorpe Marsh Substation', lat: 53.5755438, lon: -1.0894264 },
  { key: 'cleve', name: 'Cleve Hill 400kV Substation', lat: 51.3381981, lon: 0.9404896 },
  { key: 'bicker', name: 'Bicker Fen Substation', lat: 52.9314045, lon: -0.2209349 },
  { key: 'abham', name: 'Abham Substation', lat: 50.4716794, lon: -3.7303549 },
  { key: 'beauly', name: 'Beauly Substation', lat: 57.4677293, lon: -4.4920459 }];
const SITES_ON = process.env.TF2_SITES ? process.env.TF2_SITES.split(',') : SITES.map(s => s.key);
const RATES = (process.env.TF2_RATES || '60,20,uneven').split(',');

const t0 = suite('survey a 10 km window (TF2)'), REDS = [];
const t = { ...t0, ok(what, fn, opts) { try { return t0.ok(what, fn, opts); } catch (e) { REDS.push(what + ': ' + String(e.message).split('\n')[0]); return undefined; } } };
if (!fs.existsSync(path.join(GA_DATA, 'grid_400kv.geojson'))) { t.skip(`no GridAtlas clone at ${MIRROR} (set GA_MIRROR)`); await t.done(); process.exit(0); }
const BUILT = { spot: has('pilot-spot.js'), pipeline: has('pilot-pipeline.js') };
t.note(`tree ${THEME}; spot card ${BUILT.spot ? 'in' : 'not in'} the tree; REPD source ${BUILT.pipeline ? 'Pipeline News' : 'GridAtlas register'}`);

// ---------------------------------------------------------------- the files, read here
const SUBF = JSON.parse(fs.readFileSync(path.join(GA_DATA, 'grid_substations.geojson'), 'utf8')).features.filter(f => f.geometry && f.geometry.type === 'Point');
const SUBS = SUBF.map((f, i) => { const p = f.properties || {}, c = f.geometry.coordinates, vs = String(p.voltage == null ? '' : p.voltage).split(/[;,:]/).map(parseFloat).filter(v => v > 0);
  return { i, name: p.name || '', volt: p.voltage, vs, cls: vs.length ? clsOf(Math.max(...vs)) : null, lat: c[1], lon: c[0] }; });
const SEGS = {};
for (const k of [...KINDS, '220']) {
  const a = []; let fc = { features: [] }; try { fc = JSON.parse(fs.readFileSync(path.join(GA_DATA, `grid_${k}kv.geojson`), 'utf8')); } catch (e) { /* none */ }
  for (const f of fc.features) { const g = f && f.geometry; if (!g) continue; const parts = g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []; for (const p of parts) for (let i = 1; i < p.length; i++) a.push(p[i - 1][1], p[i - 1][0], p[i][1], p[i][0]); }
  SEGS[k] = a;
}
// nearest point of a voltage's sections to a point (flat local projection), metres
function nearestLine(k, lat, lon) {
  const a = SEGS[k], kx = Math.cos(lat * Math.PI / 180) * R_E * Math.PI / 180, ky = R_E * Math.PI / 180; let best = Infinity;
  for (let i = 0; i < a.length; i += 4) {
    const x0 = (a[i + 1] - lon) * kx, y0 = (a[i] - lat) * ky, x1 = (a[i + 3] - lon) * kx, y1 = (a[i + 2] - lat) * ky, dx = x1 - x0, dy = y1 - y0, L2 = dx * dx + dy * dy;
    const tt = L2 > 0 ? Math.max(0, Math.min(1, -(x0 * dx + y0 * dy) / L2)) : 0, px = x0 + tt * dx, py = y0 + tt * dy, d = Math.hypot(px, py); if (d < best) best = d;
  }
  return best;
}
// REPD: the rows the tree reads (Pipeline News with pilot-pipeline.js, else GridAtlas's register)
let REPD = [], REPD_SRC = '';
const PN_ROUTES = fs.existsSync(path.join(PN, 'projects')) ? [
  { url: /uk_renewables_pipeline\/202611221850\/data\/v9\.1\/projects\//, dir: path.join(PN, 'projects') },
  { url: /uk_renewables_pipeline\/202611221850\/data\/v9\.1\/build_manifest\.json/, file: path.join(PN, 'build_manifest.json') }] : [];
if (BUILT.pipeline && PN_ROUTES.length) {
  REPD_SRC = 'Pipeline News v9.1';
  for (const f of fs.readdirSync(path.join(PN, 'projects')).sort()) for (const r of JSON.parse(fs.readFileSync(path.join(PN, 'projects', f), 'utf8')).projects)
    if (r.geometry_status === 'valid' && isFinite(r.latitude) && isFinite(r.longitude)) REPD.push({ name: r.name, mw: r.capacity_known === false || !(+r.capacity_mw > 0) ? null : +r.capacity_mw, lat: +r.latitude, lon: +r.longitude });
} else {
  const gen = (/GEN = '(\d+)'/.exec(src('pilot-repd.js')) || [])[1];
  const f = path.join(MIRROR, 'data', `repd_browser_registry_${gen}.json`);
  REPD_SRC = 'GridAtlas register ' + gen;
  if (fs.existsSync(f)) REPD = JSON.parse(fs.readFileSync(f, 'utf8')).records.filter(r => isFinite(r.latitude) && isFinite(r.longitude) && r.latitude !== null).map(r => ({ name: r.name, mw: r.capacity_mw == null || r.capacity_mw === '' || !isFinite(+r.capacity_mw) ? null : +r.capacity_mw, lat: +r.latitude, lon: +r.longitude }));
}

// ---------------------------------------------------------------- the page
const page = openPage({ theme: THEME, reducedMotion: true, mirror: MIRROR, routes: PN_ROUTES,
  storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true } } });
page.until(() => window.PILOT && PILOT.debug().ready, { what: 'the page' });
page.until(() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return a && ['400', '275', '132', '66', 'subs'].every(k => a.state[k].state === 'ready'); }, { frames: 3600, idle: 20, what: 'the five GRID files' });
page.wait(() => { PILOT.setLayerVisible('repd', true); return PILOT.layer('repd')._api.load(); }, null, { frames: 1200 });
if (page.eval(() => !!(PILOT.zoomout && PILOT.zoomout.load))) { page.eval(() => { PILOT.zoomout.load(); return true; }); page.until(() => PILOT.zoomout.state() === 'ready' || PILOT.zoomout.state() === 'failed', { frames: 1200, idle: 20, what: 'the whole-network file' }); }
if (BUILT.spot) page.until(() => !!PILOT.spot, { frames: 1200, idle: 50, what: 'the spot module (loaded after the first picture)' });
page.g.__tf2segs = SEGS;

// three frame rates: 60 a second back to back; 20 a second (a frame, then 33 ms with none drawn); uneven (a fixed
// pseudo-random gap of 0 to 120 ms after each frame, the same sequence every run)
let seed = 7;
const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; };
function step(rate, ms) {
  if (rate === '60') return page.run(ms);
  const end = page.now + ms;
  while (page.now < end) { page.frames(1); page.sleep(rate === '20' ? 1000 / 20 - 1000 / 60 : Math.round(rnd() * 120)); }
  return page;
}
function boxOf(s, side) { const h = side / 2, dLat = h / 111320, dLon = h / (111320 * Math.cos(s.lat * Math.PI / 180)); return { s: s.lat - dLat, n: s.lat + dLat, w: s.lon - dLon, e: s.lon + dLon }; }
const gridRows = () => page.eval(() => [...document.querySelectorAll('.p-grid-row')].map(x => x.textContent.replace(/\s+/g, ' ').trim()));
const rowOf = (rows, k) => rows.find(r => new RegExp('^\\s*' + (k === 'subs' ? 'Substations|sub' : k + ' ?kV')).test(r) || r.includes(k === 'subs' ? 'Substation' : k + ' kV')) || '';

function surveyAt(s, rate) {
  const R = { site: s.key, rate };
  const b = boxOf(s, WINDOW_M);
  // the lowest height, straight down, that shows the whole square
  let fit = null;
  for (const agl of [6000, 8000, 10000, 12000, 15000, 19000, 24000]) {
    page.pose({ lat: s.lat, lon: s.lon, agl, pitch: -1.45, hold: true, frames: 3 });
    const pts = [[s.lat, b.w], [s.lat, b.e], [b.n, s.lon], [b.s, s.lon]].map(([a, o]) => page.project(a, o));
    if (pts.every(p => p && p.inside)) { fit = agl; break; }
  }
  R.agl = fit;
  step(rate, 1400);                                    // the modules re-read the view once a second
  const sh = page.shot();
  R.lod = sh.view && sh.view.lod;
  // what is on screen in the files (the page's own projection), and what the layers drew
  const got = page.eval((subs, kinds) => {
    const v = window.__headless.view, bb = v.bbox, near = p => p && p.x >= -20 && p.y >= -20 && p.x <= v.w + 20 && p.y <= v.h + 20, ins = p => p && p.x >= 0 && p.y >= 0 && p.x <= v.w && p.y <= v.h;
    const subsOn = subs.filter(o => o[1] >= bb.s && o[1] <= bb.n && o[2] >= bb.w && o[2] <= bb.e && near(v.project(o[1], o[2], null))).map(o => o[0]);
    const gs = PILOT.layer('grid-subs'), drawn = (gs && gs._drawn || []).map(o => [o.i, o.c, o.u ? 1 : 0]);
    const segs = {}; kinds.forEach(k => { const a = window.__tf2segs[k]; let n = 0; for (let i = 0; i < a.length; i += 4) { if ((a[i] < bb.s && a[i + 2] < bb.s) || (a[i] > bb.n && a[i + 2] > bb.n) || (a[i + 1] < bb.w && a[i + 3] < bb.w) || (a[i + 1] > bb.e && a[i + 3] > bb.e)) continue; if (ins(v.project(a[i], a[i + 1], null)) || ins(v.project(a[i + 2], a[i + 3], null))) n++; } segs[k] = n; });
    const rl = PILOT.layer('repd'), api = rl && rl._api;
    return { subsOn, drawn, segs, repdDrawn: rl ? rl._drawn || 0 : 0, repdHidden: rl && rl._hidden ? rl._hidden : null, repdState: api ? (typeof api.state === 'function' ? api.state() : api.state) : 'absent', bbox: bb, lod: v.lod || 0 };
  }, SUBS.map(o => [o.i, o.lat, o.lon]), [...KINDS, '220']);
  R.subs = { file: got.subsOn.length, drawn: got.drawn.length };
  const drawnSet = new Set(got.drawn.map(d => d[0]));
  R.subs.missing = got.subsOn.filter(i => !drawnSet.has(i)).map(i => `${SUBS[i].name || '(unnamed)'} ${SUBS[i].volt}`);
  R.subs.wrongClass = got.drawn.filter(d => SUBS[d[0]] && (SUBS[d[0]].cls == null ? !d[2] : d[2] || d[1] !== SUBS[d[0]].cls)).map(d => `${SUBS[d[0]].name} ${SUBS[d[0]].volt} drawn as ${d[2] ? 'unknown' : d[1] + ' kV'}`);
  R.subs.unknownInFile = got.subsOn.filter(i => SUBS[i].cls == null).length;
  R.rows = gridRows();
  R.lines = {};
  for (const k of KINDS) R.lines[k] = { file: got.segs[k], drawn: sh.onScreen({ layer: 'grid', colour: COL[k] }) + sh.onScreen({ layer: 'zoom-wide', colour: COL[k] }), row: rowOf(R.rows, k) };
  R.lines['220'] = { file: got.segs['220'], read: /grid_220kv/.test(KINDS.map(() => '').join('') + ['pilot-grid.js', 'pilot-zoomout.js', 'pilot.js'].map(src).join('')) };
  // REPD: the source's projects on screen, those the layer may leave out by its own stated rule, and what it drew
  const minMW = got.lod >= 3 ? 20 : got.lod >= 2 ? 5 : 0;   // pilot-repd.js lodMinMW, said on screen as "only sites of N MW and over"
  const inBox = REPD.filter(r => r.lat >= got.bbox.s && r.lat <= got.bbox.n && r.lon >= got.bbox.w && r.lon <= got.bbox.e);
  const onScr = inBox.filter(r => { const p = page.project(r.lat, r.lon); return p && p.x >= -20 && p.y >= -20 && p.x <= 410 && p.y <= 864; });
  R.repd = { state: got.repdState, inBox: inBox.length, onScreen: onScr.length, unknownSize: onScr.filter(r => r.mw == null).length,
    smallKnown: onScr.filter(r => r.mw != null && minMW && r.mw < minMW).length, minMW, drawn: got.repdDrawn, hidden: got.repdHidden };
  // the words beside it: no unknown size reads 0 MW anywhere on screen
  R.zeroMW = page.eval(() => (document.body.textContent.match(/(^|[^\d.,])0(\.0+)? ?MW\b/g) || []).length);
  return R;
}

function spotAt(s, rate) {
  const S = { site: s.key, rate };
  page.pose({ lat: s.lat, lon: s.lon, agl: 1500, pitch: -1.45, hold: true, frames: 3 }); step(rate, 400);
  page.eval((a, o) => PILOT.spot.open(a, o, 'test'), s.lat, s.lon);
  const filled = () => page.eval(() => { const x = document.querySelector('#c-x [data-p-spot]'); return !!x && !/Reading /.test(x.textContent); });
  const end = page.now + 4000; while (page.now < end && !filled()) step(rate, 100);
  S.card = page.eval(() => {
    const x = document.querySelector('#c-x [data-p-spot]'); if (!x) return null;
    const sec = n => { const e = x.querySelector('[data-p-spot-sec="' + n + '"]'); return e ? { text: e.textContent.replace(/\s+/g, ' ').trim(), rows: [...e.querySelectorAll('.p-spot-row')].map(r => ({ name: (r.querySelector('b') || {}).textContent || '', meta: (r.querySelector('.p-spot-meta') || {}).textContent || '' })) } : null; };
    return { text: x.textContent, subs: sec('subs'), lines: sec('lines'), repd: sec('repd') };
  });
  // the file's answer
  S.fileSubs = SUBS.map(o => ({ ...o, d: dist(s.lat, s.lon, o.lat, o.lon) })).sort((a, c) => a.d - c.d).slice(0, 3).map(o => ({ name: o.name || 'Substation (unnamed in OSM)', d: Math.round(o.d), volt: o.volt }));
  S.fileLines = {}; for (const k of KINDS) S.fileLines[k] = Math.round(nearestLine(k, s.lat, s.lon));
  S.fileRepd5 = REPD.filter(r => dist(s.lat, s.lon, r.lat, r.lon) <= 5000).length;
  page.eval(() => { if (PILOT.closeCard) PILOT.closeCard(); else { const c = document.getElementById('c-close') || document.querySelector('#card .p-card-x'); if (c) c.click(); } return 1; });
  return S;
}
const metres = t => { const m = /([\d.,]+) (k?m)\b/.exec(t || ''); return m ? parseFloat(m[1].replace(/,/g, '')) * (m[2] === 'km' ? 1000 : 1) : NaN; };
const tolFor = (want, txt) => Math.max(60, want * 0.06, /km/.test(txt) ? (want >= 10000 ? 600 : 60) : 10);

// ---------------------------------------------------------------- run
const OUT = { tree: THEME, built: BUILT, repdSource: REPD_SRC, sites: [] };
for (const s of SITES.filter(x => SITES_ON.includes(x.key))) {
  for (const rate of RATES) {
    let R, S;
    try { R = surveyAt(s, rate); } catch (e) { R = { site: s.key, rate, error: String(e.message).split('\n')[0] }; }
    if (BUILT.spot) { try { S = spotAt(s, rate); } catch (e) { S = { error: String(e.message).split('\n')[0] }; } }
    OUT.sites.push({ survey: R, spot: S });
    const L = `${s.key} at ${rate === 'uneven' ? 'an uneven rate' : rate + ' a second'}`;
    t.ok(`${L}: the window fits the screen and the survey ran`, () => { assert.ok(!R.error && R.agl, R.error || 'no height up to 24 km shows the whole 10.24 km square'); return `${km(R.agl)} up, level of detail ${R.lod}`; });
    if (R.error) continue;
    const subsRow = rowOf(R.rows, 'subs');
    t.ok(`${L}: every substation of the file on screen has a marker, or the GRID row says how many are left out`, () => {
      assert.ok(!R.subs.missing.length || /of [\d,]+ shown|left out|not drawn|thinned/i.test(subsRow), `${R.subs.missing.length} of ${R.subs.file} not drawn and the row says "${subsRow}": ${R.subs.missing.slice(0, 4).join('; ')} (owner: pilot-grid.js subLayer)`);
      return `${R.subs.drawn} drawn of ${R.subs.file} in the file`;
    });
    t.ok(`${L}: each marker is in its voltage class, and an unknown voltage is drawn as unknown`, () => { assert.deepEqual(R.subs.wrongClass, [], 'owner: pilot-grid.js packSubs / clsOf'); });
    for (const k of KINDS) {
      const Lk = R.lines[k];
      t.ok(`${L}: ${k} kV mapped on screen is stroked, or its row says why`, () => {
        assert.ok(Lk.file < 5 || Lk.drawn > 0 || /thin|not drawn|closer|lower|hidden|left out/i.test(Lk.row), `${Lk.file} mapped sections on screen, ${Lk.drawn} stroked, row "${Lk.row}" (owner: pilot-grid.js / pilot-budget.js)`);
        return `${Lk.drawn} stroked, ${Lk.file} mapped`;
      });
    }
    if (R.lines['220'].file > 0) t.note(`${L}: 220 kV: ${R.lines['220'].file} mapped sections of grid_220kv.geojson on screen; the page reads that file: ${R.lines['220'].read} (owner: D7, 220 kV row)`);
    t.ok(`${L}: REPD (${REPD_SRC}): every project on screen is drawn, less those the layer says it leaves out`, () => {
      const r = R.repd, h = r.hidden || { small: 0, capped: 0 };
      assert.equal(r.state, 'ready', 'the REPD layer did not load');
      const want = r.onScreen - r.smallKnown - (h.capped || 0);
      assert.ok(r.drawn === want, `drawn ${r.drawn}, on screen ${r.onScreen} (unknown size ${r.unknownSize}, known size under ${r.minMW} MW ${r.smallKnown}, over the cap ${h.capped || 0}): want ${want} (owner: pilot-repd.js draw)`);
      return `${r.drawn} drawn of ${r.onScreen} on screen; ${r.unknownSize} of unknown size, all drawn`;
    });
    t.ok(`${L}: no size reads 0 MW on screen`, () => assert.equal(R.zeroMW, 0, 'a "0 MW" is on screen (owner: pilot-repd / pilot-pipeline)'));
    if (BUILT.spot) {
      t.ok(`${L}: "This spot" at the centre lists the file's three nearest substations, nearest first, at the file's distances`, () => {
        assert.ok(S && S.card && S.card.subs, S && S.error || 'no card');
        const rows = S.card.subs.rows;
        S.fileSubs.forEach((f, i) => {
          const r = rows[i] || { name: '-', meta: '' }, d = /\bhere\b/.test(r.meta) ? 0 : metres(r.meta);
          assert.equal(r.name, f.name, `row ${i + 1}: card "${r.name} ${r.meta}", file ${f.name} ${km(f.d)} (owner: pilot-spot.js / grid:query)`);
          assert.ok(d === 0 ? f.d < 30 : Math.abs(d - f.d) <= tolFor(f.d, r.meta), `row ${i + 1} ${r.name}: card "${r.meta}", file ${km(f.d)} (owner: pilot-spot.js)`);
        });
        return rows.map(r => r.name + ' ' + r.meta).join(' | ');
      });
      t.ok(`${L}: "This spot" gives the nearest line of each voltage at the file's distance`, () => {
        assert.ok(S && S.card && S.card.lines, 'no card');
        for (const k of KINDS) {
          const want = S.fileLines[k]; if (!(want < 50000)) continue;
          const r = S.card.lines.rows.find(x => new RegExp('\\b' + k + ' kV\\b').test(x.meta));
          assert.ok(r, `${k} kV: no row; the file has a ${k} kV section ${km(want)} away; card "${S.card.lines.text.slice(0, 200)}" (owner: pilot-spot.js linesHtml)`);
          const d = /\bhere\b/.test(r.meta) ? 0 : metres(r.meta);
          assert.ok(Math.abs(d - want) <= tolFor(want, r.meta), `${k} kV: card "${r.name} ${r.meta}", file ${km(want)} (owner: pilot-spot.js nearestOnLines)`);
        }
        return S.card.lines.rows.map(r => r.meta).join(' | ');
      });
      t.ok(`${L}: "This spot" counts the source's REPD projects within 5 km, and no size reads 0`, () => {
        assert.ok(S && S.card && S.card.repd, 'no card');
        const txt = S.card.repd.text, shown = S.card.repd.rows.length, more = +(/(\d+) more within 5 km/.exec(txt) || [0, 0])[1];
        if (S.fileRepd5 === 0) assert.match(txt, /None within 5 km/, 'card: ' + txt.slice(0, 160));
        else assert.equal(shown + more, S.fileRepd5, `card lists ${shown} and says ${more} more ("${txt.slice(-160)}"); the source has ${S.fileRepd5} within 5 km (owner: pilot-spot.js repdHtml / repd:query n)`);
        assert.ok(!S.card.repd.rows.some(r => /(^|[^\d.])0(\.0+)? MW/.test(r.meta)), 'a row reads 0 MW');
        return `${shown} listed + ${more} more = ${S.fileRepd5}`;
      });
    }
  }
  // the rate must not change the answer
  const mine = OUT.sites.filter(x => x.survey && x.survey.site === s.key && !x.survey.error).map(x => x.survey);
  if (mine.length > 1) t.ok(`${s.key}: the same substations, lines and projects at every frame rate`, () => {
    const sig = r => JSON.stringify([r.subs.drawn, KINDS.map(k => r.lines[k].drawn > 0), r.repd.drawn]);
    const sigs = mine.map(sig); assert.ok(sigs.every(x => x === sigs[0]), mine.map((r, i) => r.rate + ' ' + sigs[i]).join(' / '));
  });
}

if (process.env.TF2_OUT) { fs.mkdirSync(process.env.TF2_OUT, { recursive: true }); fs.writeFileSync(path.join(process.env.TF2_OUT, 'survey.json'), JSON.stringify(OUT, null, 1)); }
if (process.env.HEADLESS_QUIET !== '1') for (const x of OUT.sites) {
  const R = x.survey; if (!R || R.error) continue; if (R.rate !== RATES[0]) continue;
  console.log(`\n${R.site} (${R.rate}): ${km(R.agl)} up, lod ${R.lod}; substations ${R.subs.drawn} drawn / ${R.subs.file} in file (unknown voltage in file ${R.subs.unknownInFile}); lines ${KINDS.map(k => `${k} ${R.lines[k].drawn}/${R.lines[k].file}`).join(', ')}, 220 kV mapped ${R.lines['220'].file} (read: ${R.lines['220'].read}); REPD ${R.repd.drawn} drawn / ${R.repd.onScreen} on screen (unknown size ${R.repd.unknownSize}, hidden ${JSON.stringify(R.repd.hidden)})`);
  console.log(`  rows: ${JSON.stringify(R.rows)}`);
  if (x.spot && x.spot.card) console.log(`  spot: subs ${JSON.stringify(x.spot.card.subs.rows.map(r => r.name + ' ' + r.meta))} | file ${JSON.stringify(x.spot.fileSubs.map(f => f.name + ' ' + km(f.d)))}\n  lines ${JSON.stringify(x.spot.card.lines.rows.map(r => r.meta))} | file ${JSON.stringify(x.spot.fileLines)}\n  repd "${x.spot.card.repd.text.slice(-120)}" | file ${x.spot.fileRepd5} within 5 km`);
}
const bad = page.problems();
if (bad.length) REDS.push('page problems: ' + bad.map(b => b.message).slice(0, 3).join(' | '));
if (REDS.length) { console.log(`headless survey window (TF2): ${REDS.length} FAILED\n${REDS.map(r => '  red ' + r).join('\n')}`); process.exit(1); }
await t.done(page);
