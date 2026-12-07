// SS-2: rows of interest and their star keys, from the real page (window.__descent) under both skies.
'use strict';
const { makeRun } = require('./harness.cjs');
(async () => {
  const [stDir, wafer] = process.argv.slice(2);
  const live = makeRun(stDir, wafer, '', -1, 'phone', 1); await live.step(100);
  const froz = makeRun(stDir, 'fail', '', -1, 'phone', 1); await froz.step(100);
  const A = live.api, F = froz.api;
  console.log('sky live', JSON.stringify(A.sky()), ' sky frozen', JSON.stringify(F.sky()));
  const rows = [3446, 3458, 3459, 530, 3138, 1182, 1368];
  const all = []; for (let i = 0; i < 5800; i++) all.push(A.sub(i));
  const thorpe = all.map((s, i) => [i, s]).filter(([i, s]) => /thorpe marsh/i.test(s.name || ''));
  const drax = all.map((s, i) => [i, s]).filter(([i, s]) => /^drax/i.test(s.name || ''));
  const near = all.map((s, i) => [i, s]).filter(([i, s]) => Math.abs(s.lat - 53.578) < 0.03 && Math.abs(s.lon + 1.084) < 0.05);
  const show = ([i, s]) => console.log(' row', i, JSON.stringify(s.name), s.volt, s.lat.toFixed(5), s.lon.toFixed(5), 'key(frozen)', F.subKey(i), 'key(live)', A.subKey(i));
  console.log('named Thorpe Marsh:'); thorpe.forEach(show);
  console.log('within ~3 km of the owner pose 53.57809,-1.08390:'); near.forEach(show);
  console.log('Drax*:'); drax.forEach(show);
  console.log('asked rows:'); rows.forEach(i => show([i, all[i]]));
  console.log('find("thorpe marsh") =', A.find('thorpe marsh'), ' find("drax") =', A.find('drax'));
  // repeated names and unnamed rows
  const cnt = {}; all.forEach(s => { const k = (s.name || '').toLowerCase(); cnt[k] = (cnt[k] || 0) + 1; });
  const unnamed = cnt[''] || 0; delete cnt[''];
  const rep = Object.keys(cnt).filter(k => cnt[k] > 1);
  console.log('unnamed rows', unnamed, ' names (lower-case) used more than once', rep.length, ' rows carrying such names', rep.reduce((a, k) => a + cnt[k], 0));
  const longest = all.reduce((m, s) => Math.max(m, (s.name || '').length), 0);
  console.log('longest name', longest, 'chars; names over 80 chars', all.filter(s => (s.name || '').length > 80).length);
  const odd = all.filter(s => /[&#=+%]/.test(s.name || '')).map(s => s.name);
  console.log('names with & # = + %:', odd.length, JSON.stringify(odd.slice(0, 8)));
  const firstUnnamed = all.findIndex(s => !s.name); console.log('first unnamed row', firstUnnamed);
  // formula check: keyOfSub(j) == Math.floor((j + 0.5) * SPACE / 20000) for every row, both skies
  let ok = 0; for (let j = 0; j < 5800; j++) if (A.subKey(j) === Math.floor((j + 0.5) * A.sky().space / 20000) && F.subKey(j) === Math.floor((j + 0.5) * F.sky().space / 20000)) ok++;
  console.log('rows where keyOfSub(j) === Math.floor((j + 0.5) * SPACE / 20000) under both skies:', ok, 'of 5800');
  // desktop gives the same keys (particle j < 5800 carries key index j on every device)
  const desk = makeRun(stDir, wafer, '', -1, 'desktop', 1); await desk.step(100);
  let same = 0; for (let j = 0; j < 5800; j++) if (desk.api.subKey(j) === A.subKey(j)) same++;
  console.log('desktop vs phone keys equal for', same, 'of 5800 rows; NP phone', A.state().NP, 'desktop', desk.api.state().NP);
})().catch(e => { console.error(e.stack); process.exit(1); });
