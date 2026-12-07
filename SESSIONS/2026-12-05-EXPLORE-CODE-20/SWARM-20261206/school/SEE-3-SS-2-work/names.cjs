// SS-2: are See Through's names (grid-data.js) the same strings as GridAtlas atlas-v9 grid_substations.geojson names?
'use strict';
const fs = require('fs'), vm = require('vm');
const [gridData, geo] = process.argv.slice(2);
const sb = {}; sb.window = sb; vm.runInNewContext(fs.readFileSync(gridData, 'utf8'), sb);
const nm = sb.KGGridData.substations.names;
const g = JSON.parse(fs.readFileSync(geo, 'utf8')).features;
let same = 0, diff = []; const keys = {};
for (let i = 0; i < 5800; i++) { const a = nm[i] || '', p = g[i].properties || {}; Object.keys(p).forEach(k => keys[k] = 1); const b = p.name == null ? '' : String(p.name);
  if (a === b) same++; else if (diff.length < 6) diff.push([i, a, b]); }
console.log('features', g.length, 'names identical', same, 'of 5800; first differences', JSON.stringify(diff));
console.log('property keys', Object.keys(keys).join(','));
