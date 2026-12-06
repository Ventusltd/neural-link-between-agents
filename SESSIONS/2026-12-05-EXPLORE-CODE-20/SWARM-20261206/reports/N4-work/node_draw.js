// N4 smoke: run the whole draw path of pilot-pylons.js in Node with a stub core (pinhole camera in local metres).
const fs = require('fs'), vm = require('vm');
const theme = process.argv[2];
const KX = 111320 * Math.cos(52 * Math.PI / 180);
const lat0 = 52, lon0 = 0.1;
const cam = { x: 0, y: -900, z: 294, pitch: -Math.atan2(294, 900) };
const W_ = 390, H_ = 844, F_ = 844 * 0.62;
function projectXYZ(x, y, z) {   // camera looks north (+y), pitched down
  const dx = x - cam.x, dy = y - cam.y, dz = z - cam.z, cp = Math.cos(cam.pitch), sp = Math.sin(cam.pitch);
  const fwd = dy * cp + dz * sp, up = -dy * sp + dz * cp;
  if (fwd < 2) return null;
  return { x: W_ / 2 + dx * F_ / fwd, y: H_ / 2 - up * F_ / fwd, d: fwd };
}
let segsDrawn = 0, strokes = 0;
class Path2D { constructor() { this.n = 0; } moveTo() {} lineTo() { this.n++; segsDrawn++; } }
const g = { save() {}, restore() {}, stroke(p) { strokes++; }, set strokeStyle(v) {}, set lineWidth(v) {}, set globalAlpha(v) {}, set lineCap(v) {}, set lineJoin(v) {} };
const M = 1 / 111320;
const lines = [   // a 400 kV line going north from 356 m beyond the substation (at local 0,0), a 132 kV line NE, a 66 kV line NW
  { id: 'a', kind: '400', kv: 400, pts: new Float32Array([].concat(...[0, 78, 356, 378, 712, 1068, 1424, 1780, 2136, 2492, 2848, 3204].map(d => [lat0 + d * M, lon0]))) },
  { id: 'b', kind: '132', kv: 132, pts: new Float32Array([].concat(...[0, 1, 2, 3, 4, 5].map(i => [lat0 + (111 + 178 * i) * M, lon0 + (205 + 205 * i) / KX]))) },
  { id: 'c', kind: '66', kv: 66, pts: new Float32Array([].concat(...[0, 1, 2, 3, 4].map(i => [lat0 + (134 + 134 * i) * M, lon0 - (205 + 191 * i) / KX]))) }
];
let jumping = false, pool = 4000, on = { '400': true, '132': true, '66': true }, notes = [], credits = {}, lod = 0, markers = true;
const handlers = {};
const subs = [{ i: 0, la: lat0, lo: lon0, d: 900, seen: 1 }, { i: 1, la: lat0 + 0.003, lo: lon0 + 0.01, d: 1500, seen: 2 }];
const P = {
  module() { return P; }, on(n, f) { (handlers[n] = handlers[n] || []).push(f); }, emit(n, d) { (handlers[n] || []).forEach(f => f(d)); },
  addLayer(l) { P._layer = l; }, reduced: process.argv[3] === 'reduced', offline: false,
  layer(id) { return id === 'grid' ? { _api: { on, state: { '400': { state: 'ready' }, '275': { state: 'off' }, '132': { state: 'ready' }, '66': { state: 'ready' }, subs: { state: 'ready' } },
      endSub: (la, lo) => { let b = null; subs.forEach(s => { const d = Math.hypot((la - s.la) * 111320, (lo - s.lo) * KX); if (!b || d < b.d) b = { i: s.i, d }; }); return b; } }, src: () => '/fx/grid_substations.geojson' }
    : id === 'grid-subs' ? { visible: true, _drawn: subs } : null; },
  lines3d: { geo: () => ({ H: 12, top: 16, span: 180, sag: 180 * 180 / (8 * 800), w: 1.5 }), active: () => true, colour: k => '#fff',
    markers: x => { if (x != null) markers = !!x; return markers; },
    seenPoints: (k, box) => on[k] ? lines.filter(l => l.kind === k) : [] },
  seen: a => (a && a.type === 'substation' ? (a.index === 0 ? 'seen' : 'hidden') : 'seen'),
  fromLatLon: (la, lo) => [(lo - lon0) * KX, (la - lat0) * 111320], ground: () => 0,
  budget: { caps: v => ({ towers: !jumping && v.lod < 2, q: 0 }), jumping: () => jumping, take: (id, n) => { const k = Math.min(n, pool); pool -= k; return k; }, allow: () => true },
  note: (t) => notes.push(t), credit: (id, t) => { credits[id] = t; },
  data: { fetchJSON: () => Promise.reject(new Error('no network in this smoke')) }
};
const win = { PILOT: P, matchMedia: null }; win.window = win;
const store = {}; const ctx = vm.createContext({ window: win, location: { search: '' }, console, Path2D, sessionStorage: { getItem: k => store[k] || null, setItem: (k, v) => { store[k] = v; } } });
vm.runInContext(fs.readFileSync(theme + '/pilot-pylons.js', 'utf8'), ctx, { filename: 'pilot-pylons.js' });
const L = P._layer, Y = P.pylons;
const view = () => ({ w: W_, h: H_, f: F_, lod, cam: { lat: lat0 + cam.y / 111320, lon: lon0 + cam.x / KX, agl: cam.z }, projectXYZ });
function frame(now) { pool = 4000; segsDrawn = 0; strokes = 0; L.draw(g, view(), now); const s = Y.stats().frame; return Object.assign({ now, drawn: segsDrawn, strokes }, s); }
const out = [];
// 1. a jump: hidden
jumping = true; out.push(frame(1000)); out.push(frame(1500));
// 2. arrival
jumping = false; P.emit('arrive', { lat: lat0, lon: lon0 });
for (const dt of [0, 300, 700, 1000, 1300, 1700, 2100, 2600, 3200, 3800, 4500, 6000]) out.push(frame(2000 + dt));
console.log(JSON.stringify(Y.stats().window));
out.forEach(o => console.log(JSON.stringify(o)));
console.log('towers t0', Y.towers().map(t => [t.kind, Math.round(t.t0 - 2000), t.lod]).join(' | '));
// 3. footprints arrive: a 100 m square round the substation
Y._setFootprints({ atlas: 'fixture', f: [[0, 'c', [[lon0 - 100 / KX, lat0 - 100 * M], [lon0 + 100 / KX, lat0 - 100 * M], [lon0 + 100 / KX, lat0 + 100 * M], [lon0 - 100 / KX, lat0 + 100 * M], [lon0 - 100 / KX, lat0 - 100 * M]]]] }, true);
for (const dt of [0, 400, 900, 2000, 4000]) console.log(JSON.stringify(frame(9000 + dt)));
console.log(JSON.stringify(Y.stats().window), JSON.stringify(Y.stats().footprints));
// 4. pool short
(function () { pool = 4000; const t = P.budget.take; P.budget.take = (id, n) => Math.min(n, 14); segsDrawn = 0; L.draw(g, view(), 20000); P.budget.take = t; console.log('short', JSON.stringify(Y.stats().frame), 'drawn', segsDrawn); })();
// 5. close to a tower: lattice / exact
cam.y = 712 - 110; cam.z = 45; cam.pitch = -Math.atan2(45, 110); console.log('near', JSON.stringify(frame(21000)));
// 6. level of detail
lod = 2; console.log('lod2', JSON.stringify(frame(22000))); lod = 0;
// 7. a voltage switched off
on['400'] = false; console.log('400 off', JSON.stringify(frame(23000)), JSON.stringify(Y.stats().window.plan)); on['400'] = true;
console.log('notes', notes.length, JSON.stringify(credits), 'markers', markers);
