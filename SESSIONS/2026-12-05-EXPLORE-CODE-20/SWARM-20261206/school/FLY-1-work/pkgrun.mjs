// the package's pilot.js (PILOT_JS) through every flight, both profiles: strategy (a) = the code as written
import fs from 'node:fs';
import { STRATS, flights, run } from './flight-tiles.mjs';
const F = flights(false), out = [];
for (const prof of ['runner', 'slow']) for (const fl of F) { const r = run(STRATS[0], fl, prof, 1234 + F.indexOf(fl)); r.strategy = 'pkg'; r.name = 'pkg/FLY-1 (the package)'; out.push(r); }
fs.writeFileSync(process.argv[2], JSON.stringify({ source: process.env.PILOT_JS, results: out }, null, 1));
console.log('done', out.length);
