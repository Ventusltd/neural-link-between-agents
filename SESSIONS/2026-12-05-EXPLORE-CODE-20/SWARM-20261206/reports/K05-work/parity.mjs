// K05 parity and cost check (read only, no input files). Usage: node parity.mjs
// The law as the browser computes it: kuiper-belt@2bc002f1 index.html:251 (Math.imul(k, 2654435769) >>> 0).
import { createHash } from 'node:crypto';
const rank = (i) => Math.imul(i, 2654435769) >>> 0;
// the cut read from the candidates: the largest T, a multiple of 2^22, with at most cap ranks under it
const H = new Uint32Array(1024);
function cut(ranks, n, cap) {
  if (n <= cap) return 4294967296;
  H.fill(0);
  for (let j = 0; j < n; j++) H[ranks[j] >>> 22]++;
  let b = 0, c = 0;
  for (; b < 1024; b++) { if (c + H[b] > cap) break; c += H[b]; }
  return b * 4194304;
}
const sha = (n) => { const a = new Uint32Array(n); for (let i = 0; i < n; i++) a[i] = rank(i); return createHash('sha256').update(Buffer.from(a.buffer)).digest('hex').slice(0, 16); };
console.log('rank 0..7', Array.from({ length: 8 }, (_, i) => rank(i)).join(' '));
console.log('rank(5799)', rank(5799), 'rank(54557)', rank(54557));
console.log('sha256 of ranks as little-endian uint32: 0..5799', sha(5800), '; 0..54557', sha(54558));
for (const [n, caps] of [[5800, [80, 150, 250, 300, 600]], [54558, [1500, 4096, 10000, 20000]]]) {
  const r = new Uint32Array(n); for (let i = 0; i < n; i++) r[i] = rank(i);
  console.log('n', n, caps.map((cap) => { const T = cut(r, n, cap); let d = 0; for (let i = 0; i < n; i++) if (r[i] < T) d++; return cap + ':' + (d - cap); }).join(' '));
}
// cost of one cut plus one filter pass over every UKPN site, on this machine (not a phone; says only that it is small)
const n = 54558, r = new Uint32Array(n); for (let i = 0; i < n; i++) r[i] = rank(i);
let keep = 0; const t0 = process.hrtime.bigint(); const REP = 400;
for (let k = 0; k < REP; k++) { const T = cut(r, n, 10000 + k); for (let i = 0; i < n; i++) if (r[i] < T) keep++; }
const ms = Number(process.hrtime.bigint() - t0) / 1e6 / REP;
console.log('cut + filter over 54,558 ranks: ' + ms.toFixed(3) + ' ms a frame on this host (node ' + process.version + ', 2 shared cores); kept', keep / REP | 0);
