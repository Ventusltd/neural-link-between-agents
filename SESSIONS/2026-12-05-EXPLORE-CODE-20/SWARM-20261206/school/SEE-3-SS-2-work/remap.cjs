// SS-2: every row j, linked by identity under one sky, lands on row j under the other sky (the real readLink/linkKey
// remap, fired through the page's own hashchange listener; harness.cjs). Also: the same without &space.
'use strict';
const { makeRun } = require('./harness.cjs');
const key = (j, space) => Math.floor((j + 0.5) * space / 20000);
(async () => {
  const [stDir, wafer] = process.argv.slice(2);
  const FROZEN = 63340120796, LIVE = JSON.parse(require('fs').readFileSync(wafer, 'utf8')).address_space;
  for (const [pageSky, linkSky, label] of [[wafer, FROZEN, 'live page, frozen-sky link'], ['fail', LIVE, 'frozen page, live-sky link'], [wafer, LIVE, 'live page, live-sky link'], ['fail', FROZEN, 'frozen page, frozen-sky link']]) {
    for (const withSpace of [true, false]) {
      const R = makeRun(stDir, pageSky, '', -1, 'phone', 1); await R.step(50);
      let ok = 0, wrong = 0, none = 0; const bad = [];
      for (let j = 0; j < 5800; j++) {
        R.fireHash('#key=' + key(j, linkSky) + (withSpace ? '&space=' + linkSky : '') + '&sub=x');
        const T = R.api.state().T;
        if (T === j) ok++; else if (T >= 0) { wrong++; if (bad.length < 3) bad.push(j + '->' + T); } else { none++; if (bad.length < 3) bad.push(j + '->none'); }
      }
      console.log(label + (withSpace ? ' with &space' : ' without &space') + ': page sky ' + R.api.sky().space + ' | lands on its own row ' + ok + ', another row ' + wrong + ', no flight ' + none + (bad.length ? ' e.g. ' + bad.join(' ') : ''));
    }
  }
})().catch(e => { console.error(e.stack); process.exit(1); });
