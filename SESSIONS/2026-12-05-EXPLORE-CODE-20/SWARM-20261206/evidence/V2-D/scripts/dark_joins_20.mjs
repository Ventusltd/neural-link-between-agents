// V2-D picture check for owner addendum 68, item 5 ("Don't connected unrelated paths"), after TF8's dark_exact_headless.mjs.
// At TF8's 20 sites, the owner's pose (233 m, tilt 12, each site's heading), A2's harness records every drawing call of
// tree A (train/dv5b-pre d027a44) and tree B (pkg/V2-D) and they are compared call for call. Only the joining lines may
// differ: every call outside the dark effects' line layer must be identical, path points included; inside it the same
// calls in the same order, and every edge B no longer draws must be a straight line from one separate segment to another.
// Settings:
//   tf8   TF8's own: the default view with imagery refused (the stylised grid), the governor held at quality 1
//   nav   VIEW's "Dark navigator" (imagery off), the same pose
//   hwy1  the Grid Highway (the dark effects on), darkfx quality locked at 1 (3,000 points projected)
//   hwy2  the same at darkfx quality 2 (6,000 points), the quality of IG4's look record
// Run: node dark_joins_20.mjs <themeA> <themeB> <out-dir> [setting ...]
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const [THEME_A, THEME_B, OUT, ...ONLY] = process.argv.slice(2);
const HARNESS = process.env.PILOT_HEADLESS || path.join(THEME_B, 'headless');
const { openPage, gaData, GA_REL } = await import(pathToFileURL(path.join(HARNESS, 'pilot-headless.mjs')).href);
const GA = gaData(), GA_ROOT = path.resolve(GA).slice(0, -GA_REL.replace(/\/$/, '').length);
const SITES = JSON.parse(fs.readFileSync('/tmp/vk/build/TF8/vr/manifest.json', 'utf8')).poses.sites;   // name: [lat, lon, heading]
const AGL = 233, TILT = 12;
const LP = process.env.LINE_POINTS || '/tmp/vk/build/I3/lp/data/line-points/202612061900';
const FP = process.env.PYLONS_FP || '/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json';
const routes = [{ url: '/data/line-points/202612061900/', dir: LP }, { url: 'substations-footprints.odbl.json', file: FP }];
const SETTINGS = { tf8: { storage: {}, q: null }, nav: { storage: { 'pilot.view': 'nav' }, q: null }, hwy1: { storage: { 'pilot.view': 'highway' }, q: 1 }, hwy2: { storage: { 'pilot.view': 'highway' }, q: 2 } };
const r2 = v => Math.round(v * 100) / 100;
const PATHKEYS = new Set(['i', 'n', 'line', 'pieces', 'on', 'len', 'box', 'pts']);

function record(theme, set) {
  const page = openPage({ theme, reducedMotion: true, mirror: GA_ROOT, routes, storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: true, subs: true }, ...set.storage } });
  page.keepPoints(true);
  page.until(() => window.PILOT && PILOT.debug().ready && !PILOT.debug().flight, { what: 'ready', timeout: 60000 });
  page.until(() => { const a = PILOT.layer('grid') && PILOT.layer('grid')._api; return a && ['400', '275', '132', '66', 'subs'].every(k => a.state[k].state === 'ready'); }, { frames: 3600, idle: 20, what: 'the five GRID files' });
  const out = {};
  for (const [name, [lat, lon, hdg]] of Object.entries(SITES)) {
    const sd = AGL / Math.tan(TILT * Math.PI / 180);
    page.eval(a => { PILOT.flyTo(a[0], a[1], { alt: a[2], dist: a[3], hdg: a[4], instant: true, source: 'test', beacon: false }); return 1; }, [lat, lon, AGL, sd, hdg]);
    page.eval(() => { const B = PILOT.budget; if (B && B.quality) { B.quality(2); B.quality(1); } return 1; });
    page.run(1500);
    page.eval(() => { const B = PILOT.budget; if (B && B.quality) { B.quality(2); B.quality(1); } return 1; });
    if (set.q != null) page.eval(q => { const s = PILOT.darkfx && PILOT.darkfx._test && PILOT.darkfx._test.state; if (s) { s.lockQ = true; s.quality = q; s.bloomKey = ''; } return 1; }, set.q);
    const shot = page.frames(2).shot();
    const focus = page.eval(() => {
      const s = PILOT.darkfx && PILOT.darkfx._test && PILOT.darkfx._test.state, f = s && s.focus, pr = s && s.proj;
      if (!f || !pr || !PILOT.darkfx.status().active) return null;
      return { lines: f.lines.map(L => ({ id: L.id, cls: L.cls, n: L.n, v0: L.v0, ll: Array.from(L.ll) })), x: Array.from(pr.x), y: Array.from(pr.y), ok: Array.from(pr.ok) };
    });
    if (set.q != null) page.eval(() => { const s = PILOT.darkfx && PILOT.darkfx._test && PILOT.darkfx._test.state; if (s) s.lockQ = false; return 1; });
    out[name] = { calls: shot.calls.filter(c => c.canvas === 'pv'), focus, darkfxActive: page.eval(() => !!(PILOT.darkfx && PILOT.darkfx.status().active)) };
  }
  if (page.close) page.close();
  return out;
}

// The data's own vertex pairs (to tell a line the data does not have from a real segment drawn twice)
const EDGES = new Set();
for (const f of ['grid_400kv.geojson', 'grid_275kv.geojson', 'grid_132kv.geojson', 'grid_66kv.geojson']) {
  for (const ft of JSON.parse(fs.readFileSync(path.join(GA, f), 'utf8')).features || []) {
    const g = ft && ft.geometry; if (!g) continue;
    const parts = g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : [];
    for (const c of parts) for (let i = 1; i < (c || []).length; i++) { const a = c[i - 1][1] + ',' + c[i - 1][0], b = c[i][1] + ',' + c[i][0]; EDGES.add(a + '|' + b); EDGES.add(b + '|' + a); }
  }
}
const CLS = { '64,128,255': 400, '255,77,77': 275, '51,230,102': 132, '255,171,46': 66, '217,217,217': 33 };
function index(F) {
  const at = new Map(), lineOf = [];
  for (const L of F.lines) {
    L.brk = new Int32Array(L.n); L.fake = new Int32Array(L.n);   // prefix counts: steps into a separate segment; steps not in the data
    for (let k = 0; k < L.n; k++) {
      const j = L.v0 + k; lineOf[j] = L;
      if (k) {
        const a = L.ll[2 * k - 2] + ',' + L.ll[2 * k - 1], b = L.ll[2 * k] + ',' + L.ll[2 * k + 1];
        L.brk[k] = L.brk[k - 1] + (!(k & 1) && a !== b ? 1 : 0);
        L.fake[k] = L.fake[k - 1] + (a === b || EDGES.has(a + '|' + b) ? 0 : 1);
      }
      if (!F.ok[j]) continue;
      const key = r2(F.x[j]) + ',' + r2(F.y[j]); if (!at.has(key)) at.set(key, []); at.get(key).push(j);
    }
  }
  return { at, lineOf };
}
// how an edge of class cls sits in the focus list: 'segment' (no step into a separate segment), 'join-fake' (crosses one,
// and a step the data does not have), 'join-dup' (crosses one, but every step is a real segment drawn elsewhere too)
function kind(F, I, cls, p, q) {
  const A = I.at.get(p), B = I.at.get(q); if (!A || !B) return 'unmatched';
  let best = null;
  for (const a of A) for (const b of B) {
    const L = I.lineOf[a]; if (L !== I.lineOf[b] || L.cls !== cls) continue;
    const lo = Math.min(a, b) - L.v0, hi = Math.max(a, b) - L.v0, br = L.brk[hi] - L.brk[lo], fk = L.fake[hi] - L.fake[lo];
    const s = br ? (fk ? 2 : 1) : 0; if (best == null || s < best) best = s;
  }
  return best == null ? 'unmatched' : ['segment', 'join-dup', 'join-fake'][best];
}
const edgeSet = c => { const s = new Map(); for (const sub of c.pts || []) for (let i = 2; i < sub.length; i += 2) { const p = sub[i - 2] + ',' + sub[i - 1], q = sub[i] + ',' + sub[i + 1]; s.set(p < q ? p + '|' + q : q + '|' + p, [p, q]); } return s; };
const strip = c => JSON.stringify(Object.fromEntries(Object.entries(c).filter(([k]) => !PATHKEYS.has(k))));

function compareSite(a, b) {
  const v = { identicalOutsideDarkfx: true, darkfxSameCalls: true, removed: { 'join-fake': 0, 'join-dup': 0, segment: 0, unmatched: 0 }, added: 0, addedNearGap: 0, bFakeJoins: 0, darkfx: a.darkfxActive || b.darkfxActive, problems: [], removedEdges: [], addedEdges: [] };
  const oa = a.calls.filter(c => c.layer !== 'darkfx'), ob = b.calls.filter(c => c.layer !== 'darkfx');
  const da = a.calls.filter(c => c.layer === 'darkfx'), db = b.calls.filter(c => c.layer === 'darkfx');
  const ja = oa.map(c => JSON.stringify({ ...c, i: 0 })), jb = ob.map(c => JSON.stringify({ ...c, i: 0 }));
  if (ja.length !== jb.length || ja.some((x, i) => x !== jb[i])) { v.identicalOutsideDarkfx = false; const i = ja.findIndex((x, k) => x !== jb[k]); v.problems.push(`outside darkfx: ${ja.length} vs ${jb.length} calls, first difference at ${i}: ${(ja[i] || '').slice(0, 160)} | ${(jb[i] || '').slice(0, 160)}`); }
  if (da.length !== db.length || da.some((c, i) => strip(c) !== strip(db[i]))) { v.darkfxSameCalls = false; v.problems.push(`darkfx calls: ${da.length} vs ${db.length}`); }
  if (!v.darkfx || !v.darkfxSameCalls) return v;
  const IA = a.focus && index(a.focus), IB = b.focus && index(b.focus);
  if (!IA || !IB) { v.problems.push('no focus record'); return v; }
  if (JSON.stringify(a.focus.lines.map(L => [L.id, L.n, L.v0, L.ll.length])) !== JSON.stringify(b.focus.lines.map(L => [L.id, L.n, L.v0, L.ll.length]))) v.problems.push('the focus lists differ');
  da.forEach((ca, i) => {
    if (ca.op !== 'stroke') return;
    const cls = CLS[(ca.rgb || []).slice(0, 3).join(',')]; if (cls == null) return;
    const ea = edgeSet(ca), eb = edgeSet(db[i]);
    for (const [k, [p, q]] of ea) if (!eb.has(k)) { const t = kind(a.focus, IA, cls, p, q); v.removed[t]++; v.removedEdges.push([p, q, ca.lw, t]); }
    for (const [k, [p, q]] of eb) {
      const t = kind(b.focus, IB, cls, p, q); if (t === 'join-fake') v.bFakeJoins++;
      if (!ea.has(k)) {
        v.added++; v.addedEdges.push([p, q, db[i].lw, t]);
        // a run restarted at a gap: one end is the first point of a separate segment (where B lifts the pen)
        const starts = pt => (IB.at.get(pt) || []).some(j => { const L = IB.lineOf[j], kk = j - L.v0; return kk > 0 && !(kk & 1) && L.brk[kk] !== L.brk[kk - 1]; });
        if (starts(p) || starts(q)) v.addedNearGap++;
      }
    }
  });
  return v;
}

fs.mkdirSync(OUT, { recursive: true });
const summary = { a: THEME_A, b: THEME_B, pose: { agl: AGL, tilt: TILT }, harness: HARNESS, settings: {} };
for (const [sname, set] of Object.entries(SETTINGS)) {
  if (ONLY.length && !ONLY.includes(sname)) continue;
  const t0 = Date.now(), A = record(THEME_A, set), B = record(THEME_B, set), res = {};
  let exact = 0, onlyJoins = 0, withDarkfx = 0;
  for (const name of Object.keys(SITES)) {
    const a = A[name], b = B[name], same = JSON.stringify(a.calls.map(c => ({ ...c, i: 0 }))) === JSON.stringify(b.calls.map(c => ({ ...c, i: 0 })));
    const v = compareSite(a, b); v.exact = same; exact += same; withDarkfx += v.darkfx ? 1 : 0;
    v.ok = v.identicalOutsideDarkfx && v.darkfxSameCalls && v.removed.segment === 0 && v.removed.unmatched === 0 && v.bFakeJoins === 0 && v.added === v.addedNearGap && !v.problems.length;
    onlyJoins += v.ok ? 1 : 0;
    res[name] = v;
    fs.writeFileSync(path.join(OUT, `${sname}-${name}.json`), JSON.stringify({ site: name, setting: sname, a: a.calls, b: b.calls, fa: a.focus, fb: b.focus, removed: v.removedEdges, added: v.addedEdges }));
    const r = v.removed;
    console.log(`${sname} ${name}: ${same ? 'EXACT' : 'differs'}; darkfx ${v.darkfx ? 'on' : 'off'}; outside darkfx ${v.identicalOutsideDarkfx ? 'identical' : 'DIFFERENT'}; removed ${r['join-fake'] + r['join-dup'] + r.segment + r.unmatched} (lines the data lacks ${r['join-fake']}, real segment drawn elsewhere ${r['join-dup']}, other ${r.segment + r.unmatched}); added ${v.added} (at a gap ${v.addedNearGap}); joins left in B ${v.bFakeJoins}; ${v.ok ? 'ONLY JOINING LINES DIFFER' : 'PROBLEM ' + v.problems.join(' / ')}`);
  }
  summary.settings[sname] = { exact, onlyJoins, withDarkfx, of: Object.keys(SITES).length, seconds: (Date.now() - t0) / 1000,
    sites: Object.fromEntries(Object.entries(res).map(([k, v]) => [k, { exact: v.exact, ok: v.ok, darkfx: v.darkfx, identicalOutsideDarkfx: v.identicalOutsideDarkfx, removed: v.removed, added: v.added, addedNearGap: v.addedNearGap, bFakeJoins: v.bFakeJoins, problems: v.problems }])) };
  console.log(`== ${sname}: ${exact} of ${Object.keys(SITES).length} sites exact; dark effects drawn at ${withDarkfx}; only joining lines differ at ${onlyJoins} of ${Object.keys(SITES).length}`);
}
fs.writeFileSync(path.join(OUT, 'summary.json'), JSON.stringify(summary, null, 1));
