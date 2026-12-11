import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';

const [worktree, expectedHead, manifestPath, fixturePath, quarantinePath, receiptPath] = process.argv.slice(2);
const git = (...args) => execFileSync('git', ['-C', worktree, ...args], {encoding: 'utf8'}).trim();
function assertSource() {
  if (git('rev-parse', 'HEAD') !== expectedHead
      || git('status', '--short', '--untracked-files=no', '--', 'tools/satnav', 'tools/vedic')) {
    throw Error('GridAtlas route modules do not match the requested commit');
  }
}
assertSource();
const regional = pathToFileURL(worktree + '/tools/satnav/regional/');
const {openCc001Satnav} = await import(new URL('cc001-satnav.mjs', regional));
const proj4 = createRequire(new URL('package.json', regional))('proj4');
const readJson = async path => JSON.parse(await readFile(path, 'utf8'));
const manifest = await readJson(manifestPath);
const fixture = await readJson(fixturePath);
const quarantine = (await readJson(quarantinePath)).results.find(r => r.fixture.name === 'known-quarantine').fixture;
const sourceRequests = [];
let fetches = sourceRequests;
const fetcher = async (url, options) => {
  const response = await fetch(url, options);
  fetches.push({url, status: response.status});
  return response;
};
const {route} = await openCc001Satnav({manifest, proj4, fetcher, signal: AbortSignal.timeout(45000)});
const matching = (coordinate, expected) => coordinate?.length === 2 && coordinate.every((number, i) => number === expected[i]);
async function run(group, expected) {
  const attempts = [];
  for (const candidate of group.cases) {
    const requests = [];
    fetches = requests;
    const input = {crs: group.crs, origin: candidate.origin, target: candidate.target,
      mode: 'walking', objective: 'shortest', requestId: group.name + ':' + candidate.sourceWayId, revision: 1,
      signal: AbortSignal.timeout(45000)};
    let result;
    try {
      result = await route(input);
    } catch (error) {
      attempts.push({fixture: candidate, error: String(error), requests});
      continue;
    }
    const coordinates = result.geometry?.coordinates;
    const passed = expected === 'eligible'
      ? result.eligible === true && result.graphRevision === manifest.sha256
        && result.accessVerified === false && result.coverageVerified === false && result.liveTraffic === false
        && matching(coordinates?.[0], candidate.origin) && matching(coordinates?.at(-1), candidate.target)
      : result.terminal === true && result.reason === expected;
    attempts.push({fixture: candidate, result, requests, pass: passed});
    if (passed) return {name: group.name, crs: group.crs, expected, pass: true, attempts};
  }
  return {name: group.name, crs: group.crs, expected, pass: false, attempts};
}

const positive = [];
for (const group of fixture.positive) {
  const witness = await run(group, 'eligible');
  positive.push(witness);
  console.log(group.name, witness.pass, witness.attempts.map(a => a.result?.reason ?? a.error ?? a.result?.distanceMm));
}
const restricted = await run({
  name: 'mapped-private-or-foot-denied',
  crs: 'EPSG:27700',
  cases: fixture.restricted.filter(g => g.crs === 'EPSG:27700').flatMap(g => g.cases)
    .sort((a,b) => Number(b.source_access.foot === 'no') - Number(a.source_access.foot === 'no')),
}, 'ambiguous-or-identical-snap');
const quarantineResult = await run({name: 'known-quarantine', crs: quarantine.crs, cases: [quarantine]}, 'known-quarantine');
assertSource();
const pass = positive.every(g => g.pass) && restricted.pass && quarantineResult.pass;
const receipt = {schema: 'cc001-live-geography-matrix-v1', checkedAt: new Date().toISOString(),
  gridatlasCommit: expectedHead, node: process.version, manifest, manifestRequests: sourceRequests,
  fixtureSha256: createHash('sha256').update(await readFile(fixturePath)).digest('hex'),
  positive, restricted, quarantine: quarantineResult, pass};
await writeFile(receiptPath, JSON.stringify(receipt, null, 2) + '\n');
console.log('restricted', restricted.pass, restricted.attempts.at(-1)?.result);
console.log('quarantine', quarantineResult.pass, quarantineResult.attempts.at(-1)?.result);
if (!pass) process.exitCode = 1;
