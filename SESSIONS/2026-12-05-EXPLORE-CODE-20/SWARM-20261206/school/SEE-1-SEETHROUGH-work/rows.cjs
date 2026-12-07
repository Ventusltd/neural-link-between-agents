// ST-1: does See Through's row i equal GridAtlas atlas-v9 grid_substations.geojson feature i? And the footprint file's shape.
'use strict';
const fs = require('fs'), path = require('path');
const [stDir, gaData] = process.argv.slice(2);
const dj = fs.readFileSync(path.join(stDir, 'descent.js'), 'utf8');
const SUB = JSON.parse(/\/\*DATA-BEGIN\*\/(\{[\s\S]*?\})\/\*DATA-END\*\//.exec(dj)[1]);
const arr = s => s.split(',').map(x => parseInt(x, 36));
const dl = arr(SUB.lon), da = arr(SUB.lat), vi = arr(SUB.v), n = SUB.n;
const lon = [], lat = []; { let L = 0, A = 0; for (let i = 0; i < n; i++) { L += dl[i]; A += da[i]; lon[i] = L / 1e5; lat[i] = A / 1e5; } }
const g = JSON.parse(fs.readFileSync(path.join(gaData, 'grid_substations.geojson'))).features;
let same = 0, worst = 0, voltSame = 0;
for (let i = 0; i < n; i++) { const c = g[i].geometry.coordinates, d = Math.max(Math.abs(c[0] - lon[i]), Math.abs(c[1] - lat[i])); worst = Math.max(worst, d); if (d < 2e-5) same++;
  if (String(g[i].properties.voltage || '') === String(SUB.vd[vi[i]] || '')) voltSame++; }
console.log('rows', n, 'features', g.length, 'positions within 2e-5 deg', same, 'worst', worst.toFixed(6), 'voltage strings equal', voltSame);
console.log('properties of feature 530:', JSON.stringify(g[530].properties));
const fp = JSON.parse(fs.readFileSync(path.join(stDir, 'data/substations-footprints.odbl.json')));
console.log('footprint keys', Object.keys(fp), 'f rows', fp.f.length, 'row 0', JSON.stringify(fp.f[0]).slice(0, 160));
Object.keys(fp).filter(k => k !== 'f').forEach(k => console.log(' ', k, JSON.stringify(fp[k]).slice(0, 200)));
