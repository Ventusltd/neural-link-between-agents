// K02: contract node ids for all 5,800 substations, computed by the estate's own loader (pilot-graph.js), unmodified,
// run in a node vm with a stub window.PILOT and local files only. Read-only; prints JSON to stdout.
//   node nids.js <pilot-graph.js> <pilot-graph.json> <grid_substations.geojson>
// The harness shape is the one in cosmic tools/explore/theme/test_pilot_graph.py (HARNESS), nothing invented.
const fs = require('fs'), vm = require('vm');
const [js, data, subs] = process.argv.slice(2);
const PILOT = { mods: [], module(n) { this.mods.push(n); return this; }, emit() {},
  data: { GA: 'https://gridatlas.globalgrid2050.com/', fetchJSON(url) {
    if (url === 'graph.json') return Promise.resolve(JSON.parse(fs.readFileSync(data, 'utf8')));
    if (/grid_substations\.geojson$/.test(url)) return Promise.resolve(JSON.parse(fs.readFileSync(subs, 'utf8')));
    return Promise.reject(new Error('offline: not fetching ' + url)); } } };
const ctx = { window: { PILOT }, location: { search: '', href: 'http://localhost/pilot/' }, URL, Math, Promise,
  Float64Array, Int32Array, Uint8Array, console };
vm.createContext(ctx); vm.runInContext(fs.readFileSync(js, 'utf8'), ctx);
const G = PILOT.graph;
G.load().then(() => {
  const out = { n: G.nodes.length, status: G.status, subs: {} };
  for (const n of G.nodes) {
    if (n.kind !== 'substation') continue;
    out.subs[n.id] = { nid: n.nid, kv: n.kv, name: n.name, lat: n.lat, lon: n.lon, conn: n.conn,
      links: (G.neighbours(n.id) || []).length || null };
  }
  const nids = Object.values(out.subs).map(x => x.nid);
  out.count = nids.length; out.unique = new Set(nids).size;
  out.bad = nids.filter(x => !/^(sub|ukpn|line|repd|pt):[A-Za-z0-9._\-~,+]{1,160}$/.test(x)).length;
  process.stdout.write(JSON.stringify(out));
}, e => { process.stdout.write(JSON.stringify({ error: String(e) })); process.exit(1); });
