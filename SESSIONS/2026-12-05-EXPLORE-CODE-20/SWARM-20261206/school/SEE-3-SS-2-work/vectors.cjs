// SS-2: test vectors and bad-link behaviour, each run in a fresh page (real descent.js, fake DOM and clock; harness.cjs).
'use strict';
const { makeRun } = require('./harness.cjs');
const FROZEN = 63340120796;                       // kuiper-law.js:40 constants.SPACE
const key = (j, space) => Math.floor((j + 0.5) * space / 20000);   // descent.js cutStars, particle j < 5800
const BASE = 'https://ventusltd.github.io/kuiper-belt/see-through/202611020012/';
function link(j, name, space) {                   // what Drone View would write: identity, a non-empty sub, then view
  const sub = name ? name : 'Substation ' + j;     // unnamed rows need a non-empty sub or See Through does not fly
  return '#key=' + key(j, space) + '&space=' + space + '&sub=' + encodeURIComponent(sub) + '&view=3d';
}
async function run(stDir, wafer, hash, opts) {
  opts = opts || {};
  const R = makeRun(stDir, wafer, hash, opts.map == null ? 3000 : opts.map, opts.kind || 'phone', opts.secs || 12);
  await R.step((opts.secs || 12) * 1000);
  const s = R.api.state();
  const ev = R.log.filter(l => /replaceState|SeeThrough3D.enter|^note$|flight|caption|in3d|view/.test(l[1]) && !/^map\./.test(l[1]));
  return { s, ev, R };
}
(async () => {
  const [stDir, wafer] = process.argv.slice(2);
  const pose = { lat: 53.57809, lon: -1.08390, head: 300 };   // the owner's Drone View pose (#at=53.57809,-1.08390,68,300)
  const probe = makeRun(stDir, wafer, '', -1, 'phone', 1); await probe.step(50);
  const P = probe.api;
  console.log('== distance and bearing from the owner pose (equirectangular, 111320 m/deg, as pilot.js toLocal)');
  for (const j of [3458, 3446, 3459, 530, 3138]) { const s = P.sub(j), kx = 111320 * Math.cos(pose.lat * Math.PI / 180);
    const dx = (s.lon - pose.lon) * kx, dy = (s.lat - pose.lat) * 111320, d = Math.hypot(dx, dy), b = (Math.atan2(dx, dy) * 180 / Math.PI + 360) % 360;
    console.log(' row', j, JSON.stringify(s.name), s.volt, d.toFixed(0) + ' m', 'bearing ' + b.toFixed(1)); }
  console.log('\n== five vectors: Drone View row -> link (frozen sky, kuiper-law.js SPACE); landing checked in the real page under the live sky and under the frozen sky');
  const vec = [[3446, 'Thorpe Marsh'], [3458, ''], [3459, ''], [530, 'Thorpe Marsh Substation'], [1368, 'Drax'], [1182, 'Drax']];
  for (const [j, nm] of vec) {
    const h = link(j, nm, FROZEN);
    const a = await run(stDir, wafer, h), b = await run(stDir, 'fail', h);
    const enterA = a.ev.find(e => e[1] === 'SeeThrough3D.enter'), repA = a.ev.find(e => e[1] === 'history.replaceState');
    console.log(' row ' + j + '  ' + BASE + h);
    console.log('   live sky: lands T=' + a.s.T + ' in3d=' + a.s.in3d + ' 3D entered at ' + (enterA ? enterA[0] : 'never') + '; replaceState at ' + (repA ? repA[0] : 'never') + ' -> ' + (repA ? repA[2].replace(/^.*#/, '#') : ''));
    console.log('   frozen sky (wafer-meta unreadable): lands T=' + b.s.T + ' in3d=' + b.s.in3d + ' link ' + b.s.link);
  }
  console.log('\n== the same rows linked under the live sky, as See Through writes them itself');
  for (const [j, nm] of vec) { const a = await run(stDir, wafer, link(j, nm, 123012491777)); console.log(' row', j, 'T=' + a.s.T, 'in3d=' + a.s.in3d, link(j, nm, 123012491777)); }
  console.log('\n== behaviours (each a fresh page)');
  const cases = [
    ['name only, exact', '#sub=Thorpe%20Marsh&view=3d'],
    ['name only, repeated name', '#sub=Drax&view=3d'],
    ['name only, contains', '#sub=thorpe&view=3d'],
    ['identity with empty sub (unnamed row 3458, as See Through writes it)', '#key=' + key(3458, FROZEN) + '&space=' + FROZEN + '&sub=&view=3d'],
    ['key only, named row 1368', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&view=3d'],
    ['key, no space, frozen-sky key, live sky (wrong sky), sub=Drax', '#key=' + key(1368, FROZEN) + '&sub=Drax&view=3d'],
    ['key not digits', '#key=abc&sub=Drax&view=3d'],
    ['key negative', '#key=-5&space=' + FROZEN + '&view=3d'],
    ['key beyond the sky', '#key=999999999999&space=' + FROZEN + '&view=3d'],
    ['key a line of code, not a substation', '#key=12345&space=' + FROZEN + '&view=3d'],
    ['space not digits', '#key=' + key(1368, FROZEN) + '&space=x&sub=Drax&view=3d'],
    ['unknown name', '#sub=Nowhere%20At%20All&view=3d'],
    ['empty hash', ''],
    ['bad view', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax&view=vr'],
    ['extra field from Drone View', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax&view=3d&from=drone'],
    ['field name in capitals', '#Key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax'],
    ['view=sat (stop in 2D)', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax&view=sat'],
    ['no view (auto 3D)', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax'],
    ['map not ready until 12 s, view=3d', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax&view=3d', { map: 12000, secs: 16 }],
    ['map never ready (offline), view=3d', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax&view=3d', { map: -1, secs: 14 }],
    ['wafer-meta.json hangs (4 s timeout), view=3d', '#key=' + key(1368, FROZEN) + '&space=' + FROZEN + '&sub=Drax&view=3d', { secs: 16, wafer: 'hang' }],
    ['ampersand name, row of Broadoak', null],
  ];
  for (const [label, h0, o] of cases) {
    let h = h0;
    if (h === null) { let j = -1; for (let i = 0; i < 5800; i++) if (P.sub(i).name === 'Broadoak Primary & Switching Station') j = i; h = link(j, P.sub(j).name, FROZEN); }
    const a = await run(stDir, (o && o.wafer) || wafer, h, o);
    const notes = a.ev.filter(e => e[1] === 'note').map(e => e[0] + ' ' + JSON.stringify(e[2])).join(' | ');
    const caps = a.ev.filter(e => e[1] === 'caption').map(e => e[0] + ' ' + e[2]).join(' | ');
    const fl = a.ev.filter(e => e[1] === 'flight').map(e => e[0] + ' ' + e[2]).join(' | ');
    const rep = a.ev.filter(e => e[1] === 'history.replaceState').map(e => e[0] + ' ' + e[2].replace(/^.*?(#|$)/, '$1')).join(' | ');
    console.log(' * ' + label + '  [' + h + ']');
    console.log('     final T=' + a.s.T + ' view=' + a.s.view + ' in3d=' + a.s.in3d + ' input=' + JSON.stringify(a.R.ctx.__descent && a.s.name) + ' hash=' + a.R.location.hash);
    console.log('     notes: ' + (notes || '(none)'));
    console.log('     flight: ' + (fl || '(none)') + '; replaceState: ' + (rep || '(none)'));
    console.log('     captions: ' + caps.slice(0, 400));
  }
})().catch(e => { console.error(e.stack); process.exit(1); });
