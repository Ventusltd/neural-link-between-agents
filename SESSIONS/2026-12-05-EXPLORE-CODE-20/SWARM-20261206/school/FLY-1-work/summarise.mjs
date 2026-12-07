// FLY-1: tables for FLY-1-STUDY.md from flight-tiles.mjs --json output
import fs from 'node:fs';
const [file, ...ids] = process.argv.slice(2);
const J = JSON.parse(fs.readFileSync(file, 'utf8')), R = J.results;
const S = ids.length ? ids : [...new Set(R.map(r => r.strategy))];
const flights = [...new Set(R.map(r => r.flight))];
const get = (f, s) => R.find(r => r.flight === f && r.strategy === s);
const name = s => R.find(r => r.strategy === s).name;
const pick = (k, fmt = x => x) => '| ' + ['flight', ...S].join(' | ') + ' |\n|' + ['---', ...S.map(() => '---:')].join('|') + '|\n' +
  flights.map(f => '| ' + [f + (get(f, S[0]).reach ? '' : ' *'), ...S.map(s => { const r = get(f, s); return r ? fmt(r[k], r) : '-'; })].join(' | ') + ' |').join('\n');
const avg = (k, filt = () => true) => S.map(s => { const a = R.filter(r => r.strategy === s && filt(r)); return a.length ? a.reduce((x, r) => x + (r[k] ?? 0), 0) / a.length : 0; });
console.log(`### ${file}: strategies ${S.map(s => s + ' = ' + name(s)).join('; ')}\n`);
const rows = [['black ground, mean % of the ground (all frames of the flight)', 'black', 2], ['black inside the wanted tiles (missing-tile marks), mean %', 'blackIn', 2],
  ['frames with any missing-tile black, %', 'framesBlackIn', 1], ['worst frame, missing-tile black %', 'blackInMax', 1], ['sharp share of the ground while moving, %', 'sharpMoving', 1],
  ['sharp share while hovering, %', 'sharpHover', 1], ['requests per second', 'reqPerS', 2], ['wasted requests (aborted or never drawn), %', 'wastedPct', 1], ['imagery triangles per frame', 'tris', 0]];
const groups = [['the 18 flights with movement (straight, turns, spin, climb, national), warm start', r => !/^hover/.test(r.flight)], ['the 3 cold starts (hover at 68, 320, 900 m from an empty cache)', r => /^hover/.test(r.flight)]];
for (const [gl, gf] of groups) {
  console.log('\n| mean over ' + gl + ' | ' + S.join(' | ') + ' |\n|---|' + S.map(() => '---:').join('|') + '|');
  for (const [label, k, d] of rows) console.log('| ' + label + ' | ' + avg(k, gf).map(x => x.toFixed(d)).join(' | ') + ' |');
  const tf = S.map(s => { const a = R.filter(r => r.strategy === s && r.tFull != null && gf(r)); return a.length ? a.reduce((x, r) => x + r.tFull, 0) / a.length : NaN; });
  console.log('| time to full detail in the final hover, mean s | ' + tf.map(x => x.toFixed(2)).join(' | ') + ' |');
}
for (const k of ['black', 'framesBlackIn', 'blackInMax', 'tFull', 'reqPerS', 'wastedPct']) { console.log(`\n#### ${k}\n`); console.log(pick(k, (v) => v == null ? 'n/a' : v)); }
