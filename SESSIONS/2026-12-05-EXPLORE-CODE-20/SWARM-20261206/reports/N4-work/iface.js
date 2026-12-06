// N4: the real interface, in Node. Loads a tree's pilot-lines3d.js (WP15B's index and rules) and pilot-pylons.js under a
// stub core, classifies the pinned atlas-v9 release features exactly as pilot-grid.js packLines does, hands the
// tower-OK sections to the pylon plan for a 10 km window, and prints the towers by voltage.
// usage: node iface.js <theme dir> <substation name> [...]   (release files are read from the local gridatlas clone, read only)
const fs = require('fs'), vm = require('vm'), cp = require('child_process');
const theme = process.argv[2], names = process.argv.slice(3);
const GA = '/home/claude/gridatlas', SHA = '98b5004c5eda9f2ed915fb6fca4b9bbcaa426ca5', REL = 'atlas/releases/202608300453-atlas-v9/data/';
const show = f => JSON.parse(cp.execFileSync('git', ['-C', GA, 'show', SHA + ':' + REL + f], { maxBuffer: 1 << 28 })).features;
const P = { module() { return P; }, on() {}, emit() {}, addLayer() {}, setLayerVisible() {}, layer() { return null; }, reduced: true };
const win = { PILOT: P, matchMedia: null }; win.window = win;
const ctx = vm.createContext({ window: win, document: {}, location: { search: '' }, console, atob, localStorage: { getItem: () => null, setItem() {} }, Path2D: function () {} });
vm.runInContext(fs.readFileSync(theme + '/pilot-lines3d.js', 'utf8'), ctx, { filename: 'pilot-lines3d.js' });
vm.runInContext(fs.readFileSync(theme + '/pilot-pylons.js', 'utf8'), ctx, { filename: 'pilot-pylons.js' });
const L3 = P.lines3d, Y = P.pylons;
const subs = show('grid_substations.geojson').map(f => [f.geometry.coordinates[1], f.geometry.coordinates[0], f.properties.name || '']);
const secs = [], counts = {};
for (const k of ['400', '275', '132', '66']) {
  const fsx = show('grid_' + k + 'kv.geojson'); let ok = 0, pts = 0, ends = 0;
  fsx.forEach((f, fi) => {
    const code = L3.classify(k, f.properties || {}, fi, fsx.length, true);
    if (!L3.towerOK(code)) return; ok++;
    const c = f.geometry.coordinates, a = new Float32Array(c.length * 2); c.forEach((p, i) => { a[2 * i] = p[1]; a[2 * i + 1] = p[0]; }); pts += c.length;
    const e = L3.endsOf ? L3.endsOf(k, fi, fsx.length, true) : 0; if (e) ends++;
    secs.push({ id: 'grid-' + k + '-' + fi, kind: k, ends: e, pts: a });
  });
  counts[k] = { towerOK: ok, points: pts, withLandedEnd: ends };
}
const out = { index: { hasEnds: !!L3.endsOf, sections: counts }, windows: {} };
for (const name of names) {
  const s = subs.find(x => x[2] === name); if (!s) { out.windows[name] = null; continue; }
  const dLa = 5000 / 111320, dLo = 5000 / (111320 * Math.cos(s[0] * Math.PI / 180)), box = { s: s[0] - dLa, n: s[0] + dLa, w: s[1] - dLo, e: s[1] + dLo };
  const near = secs.filter(x => { for (let i = 0; i < x.pts.length; i += 2) if (x.pts[i] >= box.s && x.pts[i] <= box.n && x.pts[i + 1] >= box.w && x.pts[i + 1] <= box.e) return true; return false; });
  const local = subs.filter(x => Math.abs(x[0] - s[0]) < 0.2 && Math.abs(x[1] - s[1]) < 0.3);
  const isSub = (la, lo) => local.some(x => Math.abs(x[0] - la) < 2e-5 && Math.abs(x[1] - lo) < 2e-5);
  const r = Y.plan(near, { box, centre: [s[0], s[1]], isSub, max: 800 }), by = {};
  r.towers.forEach(t => { by[t.kind] = (by[t.kind] || 0) + 1; });
  out.windows[name] = { sections: near.length, by, towers: r.stats.towers, spans: r.stats.spans, landed: r.stats.landed, merged: r.stats.merged, shared: r.stats.shared, dropped: r.stats.dropped };
}
console.log(JSON.stringify(out, null, 1));
