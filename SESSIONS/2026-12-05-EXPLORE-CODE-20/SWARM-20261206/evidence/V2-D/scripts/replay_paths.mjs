// V2-D: exact classification of every dark-effects line edge at the 20 sites. pilot-darkfx.js's own addLinePath is replayed
// on the recorded focus list and projection: OLD = d027a44 (one pen over the whole list), NEW = pkg/V2-D (the pen lifts
// where a segment does not start at the last one's end). The replay must give the recorded paths point for point (A
// against OLD, B against NEW), so each edge's list indices are known. Then: every edge A draws and B does not must cross a
// step into a separate segment (a joining line); B must draw every edge of A that crosses none; B's other edges must start
// at a lifted pen. Run: node replay_paths.mjs <dir with <setting>-<site>.json> <setting ...>
import fs from 'node:fs';
import path from 'node:path';
const [DIR, ...SETS] = process.argv.slice(2);
const GA = '/home/claude/gridatlas/atlas/releases/202608300453-atlas-v9/data';
const EDGES = new Set();
for (const f of ['grid_400kv.geojson', 'grid_275kv.geojson', 'grid_132kv.geojson', 'grid_66kv.geojson']) for (const ft of JSON.parse(fs.readFileSync(path.join(GA, f), 'utf8')).features || []) {
  const g = ft && ft.geometry; if (!g) continue;
  for (const c of g.type === 'LineString' ? [g.coordinates] : g.type === 'MultiLineString' ? g.coordinates : []) for (let i = 1; i < (c || []).length; i++) { const a = c[i - 1][1] + ',' + c[i - 1][0], b = c[i][1] + ',' + c[i][0]; EDGES.add(a + '|' + b); EDGES.add(b + '|' + a); }
}
const CLS = { '64,128,255': 400, '255,77,77': 275, '51,230,102': 132, '255,171,46': 66, '217,217,217': 33 };
const r2 = v => Math.round(v * 100) / 100;
const f32 = Math.fround;
function replay(F, cls, lift, W, H) {   // -> { subs: [[j, j, ...]], edges: [[j1, j2]] } as addLinePath(path, L, w, h, 1.5) builds them
  const subs = [], edges = []; let cur = null;
  const vis = (x1, y1, x2, y2) => !((x1 < -40 && x2 < -40) || (y1 < -40 && y2 < -40) || (x1 > W + 40 && x2 > W + 40) || (y1 > H + 40 && y2 > H + 40));
  const move = j => { cur = [j]; subs.push(cur); };
  for (const L of F.lines) {
    if (L.cls !== cls) continue;
    let pen = false, lx = 0, ly = 0, lj = -1; const m2 = 1.5 * 1.5, last = L.v0 + L.n - 1;
    for (let k = 0; k < L.n; k++) {
      const j = L.v0 + k;
      if (lift && L.gap[k]) pen = false;
      if (!F.ok[j]) { pen = false; continue; }
      const x = F.x[j], y = F.y[j];
      if (pen) {
        const dx = x - lx, dy = y - ly;
        if (dx * dx + dy * dy < m2 && j !== last) continue;
        if (vis(lx, ly, x, y)) { cur.push(j); edges.push([lj, j, L]); } else move(j);
      } else move(j);
      pen = true; lx = x; ly = y; lj = j;
    }
  }
  return { subs: subs.filter(s => s.length >= 2), edges };
}
function prep(F) {
  for (const L of F.lines) {
    L.gap = new Uint8Array(L.n); L.fake = new Uint8Array(L.n);
    for (let k = 1; k < L.n; k++) {
      const a = L.ll[2 * k - 2] + ',' + L.ll[2 * k - 1], b = L.ll[2 * k] + ',' + L.ll[2 * k + 1];
      if (!(k & 1) && a !== b) L.gap[k] = 1;                       // a step into a separate segment
      if (a !== b && !EDGES.has(a + '|' + b)) L.fake[k] = 1;       // a step the GridAtlas file does not have
    }
  }
  F.x = F.x.map(f32); F.y = F.y.map(f32);
}
const crosses = (L, j1, j2, arr) => { for (let k = j1 - L.v0 + 1; k <= j2 - L.v0; k++) if (arr[k]) return true; return false; };
const asPts = (F, sub) => sub.flatMap(j => [r2(F.x[j]), r2(F.y[j])]);
const total = {};
for (const S of SETS) {
  const t = total[S] = { sites: 0, replayExact: 0, ok: 0, joinsRemoved: 0, fake: 0, dup: 0, realKept: 0, realLost: 0, restart: 0, other: 0 };
  for (const f of fs.readdirSync(DIR).filter(f => f.startsWith(S + '-') && f.endsWith('.json')).sort()) {
    const d = JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8')); if (!d.fa || !d.fb) { console.log(`${f}: no focus (dark effects off)`); continue; }
    t.sites++; prep(d.fa); prep(d.fb);
    const W = 390, H = 844; let exact = true; const v = { joins: 0, fake: 0, dup: 0, realKept: 0, realLost: 0, restart: 0, other: 0 };
    const da = d.a.filter(c => c.layer === 'darkfx' && c.op === 'stroke'), db = d.b.filter(c => c.layer === 'darkfx' && c.op === 'stroke');
    da.forEach((ca, i) => {
      const cls = CLS[(ca.rgb || []).slice(0, 3).join(',')]; if (cls == null) return;
      const RA = replay(d.fa, cls, false, W, H), RB = replay(d.fb, cls, true, W, H);
      const sa = JSON.stringify(RA.subs.map(s => asPts(d.fa, s))), sb = JSON.stringify(RB.subs.map(s => asPts(d.fb, s)));
      if (sa !== JSON.stringify(ca.pts || []) || sb !== JSON.stringify(db[i].pts || [])) { exact = false; return; }
      const kb = new Set(RB.edges.map(([a, b]) => a + '-' + b));
      const ka = new Set(RA.edges.map(([a, b]) => a + '-' + b));
      for (const [a, b, L] of RA.edges) {
        const join = crosses(L, a, b, L.gap);
        if (join) { if (kb.has(a + '-' + b)) v.other++; else { v.joins++; if (crosses(L, a, b, L.fake)) v.fake++; else v.dup++; } }
        else if (kb.has(a + '-' + b)) v.realKept++; else v.realLost++;
      }
      for (const [a, b, L] of RB.edges) if (!ka.has(a + '-' + b)) { if (L.gap[a - L.v0]) v.restart++; else v.other++; }   // a new edge must start at a lifted pen
      for (const [a, b, L] of RB.edges) if (crosses(L, a, b, L.gap)) v.other++;
    });
    const ok = exact && v.realLost === 0 && v.other === 0;
    t.replayExact += exact; t.ok += ok; t.joinsRemoved += v.joins; t.fake += v.fake; t.dup += v.dup; t.realKept += v.realKept; t.realLost += v.realLost; t.restart += v.restart; t.other += v.other;
    console.log(`${f.replace('.json', '')}: replay ${exact ? 'matches the record' : 'DOES NOT MATCH'}; joining lines gone ${v.joins} (not in the data ${v.fake}, a real segment drawn elsewhere too ${v.dup}); real edges kept ${v.realKept}, lost ${v.realLost}; new edges at a lifted pen ${v.restart}; other ${v.other} -> ${ok ? 'ONLY JOINING LINES DIFFER' : 'PROBLEM'}`);
  }
  console.log(`== ${S}: ${t.sites} sites with the dark effects; replay matches the record at ${t.replayExact}; only joining lines differ at ${t.ok}; joining lines gone ${t.joinsRemoved} (not in the data ${t.fake}, real segment drawn elsewhere ${t.dup}); real edges kept ${t.realKept}, lost ${t.realLost}; new edges where the pen lifts ${t.restart}; other ${t.other}`);
}
fs.writeFileSync(path.join(DIR, 'replay-summary.json'), JSON.stringify(total, null, 1));
