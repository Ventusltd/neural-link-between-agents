import assert from 'node:assert/strict';
import {execFile} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import {createServer} from 'node:http';
import {createRequire} from 'node:module';
import path from 'node:path';
import {promisify} from 'node:util';
import {pathToFileURL} from 'node:url';

const git = promisify(execFile);
// First run node tools/satnav/regional/cc001-native-preview.mjs from the pinned GridAtlas worktree.
// Then run node native-compose-proof.mjs <worktree> <commit> <receipt.json> [playwright-module].
// Install matching Chromium and WebKit through Playwright. PLAYWRIGHT_BROWSERS_PATH is optional.
// An optional absolute playwright-module points to an existing Playwright installation.
const [worktree, pin, out, playwrightModule] = process.argv.slice(2);
assert.ok(worktree && /^[0-9a-f]{40}$/.test(pin??'') && out,
  'Usage: node native-compose-proof.mjs <worktree> <commit> <receipt.json> [playwright-module]');
const root = path.resolve(worktree);
const preview = 'atlas/v/cc001-national-satnav-preview/';
const manifestSha = 'f8f374d3c04bfa97b3b3f1c63522b36ea4579b08080da4ea920709d79c18b48e';
const require = createRequire(pathToFileURL(path.join(root,'package.json')));

const playwright = require(playwrightModule || 'playwright');
const types = {'.html':'text/html','.json':'application/json','.js':'text/javascript','.mjs':'text/javascript','.css':'text/css','.svg':'image/svg+xml','.geojson':'application/json','.png':'image/png','.webp':'image/webp','.wasm':'application/wasm','.pbf':'application/x-protobuf','.woff2':'font/woff2'};

const deployedSources = new Map();
const gitContent = async file => (await git('git', ['-C', root, 'show', pin + ':' + file], {encoding:'buffer',maxBuffer:64*1024*1024})).stdout;
const previewPaths = ['index.html','current.json','cc001-walk.js'].map(file=>preview+file);

const previewFiles = new Map(await Promise.all(previewPaths.map(async file => [file, await readFile(path.join(root, file))])));
const checkedOut = (await git('git',['-C',root,'rev-parse','HEAD'])).stdout.trim();
assert.equal(checkedOut,pin,'Generate the preview from the checked-out commit under test');
const gpsFile = (await gitContent('tools/satnav/compact-browser.py')).toString('utf8');
const gpsSpy = gpsFile.match(/GPS_SPY = """([\s\S]*?)"""/)?.[1];
assert.ok(gpsSpy,'Existing native test GPS spy');
const fixture = [
  {crs:'EPSG:27700', cases:[
    {sourceWayId:'60297369',origin:[-0.1259363,53.5402844],target:[-0.1268648,53.5405183],repoSeam:true},
  ]},
  {crs:'EPSG:2157', cases:[{sourceWayId:'864748096',origin:[-5.9019816,54.6006147],target:[-5.901028,54.6004783]}]},
];
const server = createServer(async (req, res) => {
  let file;
  try { file = decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname).replace(/^\//,''); }
  catch {res.writeHead(400).end(); return;}
  if (!/^[-a-zA-Z0-9._/]+$/.test(file) || file.split('/').some(s => s === '..')) {
    res.writeHead(404).end(); return;
  }
  if (file.endsWith('/')) file += 'index.html';
  try {
    let bytes = previewFiles.get(file) ?? deployedSources.get(file);
    if (!bytes) {
      bytes = await gitContent(file);
      if (bytes.length < 2*1024*1024) deployedSources.set(file,bytes);
    }
    res.writeHead(200, {'content-type':types[path.extname(file)] || 'application/octet-stream','cache-control':'no-store'}).end(bytes);
  } catch { res.writeHead(404).end(); }
});
await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',resolve);});
const origin = 'http://127.0.0.1:' + server.address().port;
const baseUrl = origin + '/' + preview;
const startUrl = baseUrl + '?routing-pilot=cc001';
const wait = (page, fn, arg, timeout=15000) => page.waitForFunction(fn,arg,{timeout});
const mapReadiness = () => document.querySelector('#satnav-compact')?.satnavSurvey?.getMap()?.getLayer('l-sat') && !!document.querySelector('#satnav-walk-mode');
const currentState = () => {
  const map = document.querySelector('#satnav-compact').satnavSurvey.getMap();
  const id = 'satnav-active-walking-route';
  const layer = map.getLayer(id);
  return {
    canvases: document.querySelectorAll('canvas.maplibregl-canvas').length,
    layerCount: map.getStyle().layers.filter(layer => layer.id === id).length,
    layerSource: layer?.source,
    features: map.getSource(id)?.serialize()?.data?.features,
    guide: document.querySelector('#satnav-walk-guidance').textContent,
    gps: window.__lineGpsTest.records
  };
};
const cases = await Promise.all(['chromium','webkit'].map(runBrowser));
await new Promise(resolve=>server.close(resolve));
const result = {
  gridatlasCommit: pin, origin, previewPath: preview, manifestSha,
  generatedPreviewSha256:Object.fromEntries([...previewFiles].map(([file,bytes])=>[file,createHash('sha256').update(bytes).digest('hex')])),
  facts: 'Existing composed GridAtlas Preview. Native controls, recovery, browser requests, rendered map source. Simulated GPS. No physical navigation acceptance.',
  passed: cases.every(item=>item.status==='passed'), cases
};
await writeFile(out,JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result,null,2));
if (!result.passed) process.exitCode=1;

async function runBrowser(name) {
  const browser = await playwright[name].launch();
  const checks = [];
  try {
    const viewports = [{width:390,height:844},{width:844,height:390}];
    for (const [index,viewport] of viewports.entries()) {
      const selected = fixture[index];
      const page = await browser.newPage({viewport,hasTouch:true,serviceWorkers:'block'});
      const pageErrors = [];
      const raw = [];
      const expectedObjects = new Map();
      let pinnedRepos;
      const verify = (item, expected) => {
        assert.ok(expected, 'Object URL is in the pinned index: ' + item.url);
        assert.equal(item.bytes,expected.bytes,item.url);
        assert.equal(item.sha256,expected.sha256,item.url);
      };
      page.on('pageerror',e=>pageErrors.push(e.message));
      page.on('response',response=>{
        if (response.url().startsWith('https://raw.githubusercontent.com/Ventusltd/') &&
           /generation(?:=|%3[dD])a9e6816c7a20|cc001-road-federation\/a9e6816c7a20/.test(response.url())) raw.push(response);
      });
      const contextResult = {viewport, routes: [], pageErrors};
      checks.push(contextResult);
      try {
        await page.addInitScript(gpsSpy);
        if (index === 0) {
          await page.goto(baseUrl,{waitUntil:'domcontentloaded',timeout:90000});
          await wait(page,mapReadiness,undefined,120000);
          if (!await page.locator('#satnav-compact').isVisible()) await page.locator('#satnav-toggle').tap();
          await page.locator('#satnav-walk-mode').selectOption('walking');
          assert.ok(await page.locator('#satnav-walk-start').isDisabled());
          assert.match(await page.locator('#satnav-walk-guidance').textContent(),/no verified regional service or graph/);
          assert.equal(raw.length,0);
          contextResult.withoutOptIn={walkDisabled:true,cc001Responses:0};
        }
        await page.goto(startUrl + '&cc001-crs=' + encodeURIComponent(selected.crs),{waitUntil:'domcontentloaded',timeout:90000});
        await wait(page,mapReadiness,undefined,120000);
        const panel = page.locator('#satnav-compact');
        if (!await panel.isVisible()) await page.locator('#satnav-toggle').tap();
        const mode = page.locator('#satnav-walk-mode');
        const button = page.locator('#satnav-walk-start');
        const stop = page.locator('#satnav-walk-stop');
        await mode.selectOption('driving');
        assert.ok(await button.isDisabled(),'National walking trial must not enable driving');
        await mode.selectOption('walking');
        assert.ok(await button.isEnabled(),'Walking mode is available in national preview');
        await wait(page,()=>document.querySelector('#satnav-walk-guidance').textContent.includes('CC-001'));
        for (const expected of selected.cases) {
          const before = raw.length;
          const t0 = performance.now();
          await page.evaluate(points=>document.querySelector('#satnav-compact').satnavSurvey.replacePlan(points),[expected.origin,expected.target]);
          const endpoints = await page.evaluate(()=>document.querySelector('#satnav-compact').satnavSurvey.getEndpoints());
          assert.deepEqual(endpoints, [expected.origin,expected.target]);
          await button.tap();
          await page.evaluate(point=>{
            const send = () => window.__lineGpsTest.emit(point,4);
            send();
            window.__proofGpsTimer=setInterval(send,600);
          },expected.origin);
          try {
            await wait(page,()=>document.querySelector('#satnav-walk-guidance').textContent.includes('remaining'),undefined,16000);
          } finally {
            await page.evaluate(()=>clearInterval(window.__proofGpsTimer));
          }
          const state = await page.evaluate(currentState);
          assert.equal(state.canvases,1);
          assert.equal(state.layerCount,1);
          assert.equal(state.layerSource,'satnav-active-walking-route');
          assert.equal(state.features?.length,1);
          assert.equal(state.features[0].geometry.type,'LineString');
          assert.deepEqual(state.features[0].geometry.coordinates[0],expected.origin);
          assert.deepEqual(state.features[0].geometry.coordinates.at(-1),expected.target);
          assert.match(state.guide, /CC-001/);
          assert.match(state.guide, /access/i);
          assert.deepEqual(await page.evaluate(()=>document.querySelector('#satnav-compact').satnavSurvey.getEndpoints()),endpoints);
          assert.equal(state.gps.starts.length,state.gps.stops.length+1);
          const transfers = await Promise.all(raw.slice(before).map(async response=>{
            const [headers,body] = await Promise.all([response.request().allHeaders(),response.body()]);
            return {url:response.url(),status:response.status(),origin:headers.origin,credentials:Boolean(headers.authorization||headers.cookie),allowOrigin:(await response.allHeaders())['access-control-allow-origin'],body};
          }));
          const responseEvidence = [];
          const withDigests = transfers.map(({body,...response})=>({...response,bytes:body.length,sha256:createHash('sha256').update(body).digest('hex'),body}));
          for (const {body,...item} of withDigests.filter(item=>item.url.endsWith('/manifest.json'))) {
            verify(item,{bytes:65138,sha256:manifestSha});
            const manifest=JSON.parse(body.toString('utf8'));
            pinnedRepos=new Map(manifest.repositories.map(repo=>[repo.repository,'https://raw.githubusercontent.com/'+repo.repository+'/'+repo.commit+'/'+repo.prefix+'/']));
            for (const column of manifest.columns) expectedObjects.set(new URL(column.path,item.url).href,column);
            responseEvidence.push(item);
          }
          for (const {body,...item} of withDigests.filter(item=>item.url.endsWith('.jsonl'))) {
            verify(item,expectedObjects.get(item.url));
            for (const line of body.toString('utf8').trimEnd().split('\n')) {
              const row=JSON.parse(line);
              const repo=pinnedRepos.get(row.repository);
              assert.ok(repo);
              for (const part of row.parts) expectedObjects.set(repo+part.path,part);
            }
            responseEvidence.push(item);
          }
          for (const {body,...item} of withDigests.filter(item=>item.url.endsWith('.parquet'))) {
            verify(item,expectedObjects.get(item.url));
            responseEvidence.push(item);
          }
          assert.equal(responseEvidence.length,transfers.length);
          assert.ok(responseEvidence.some(response=>response.url.endsWith('.parquet')),'Actual published payload');
          assert.ok(responseEvidence.every(response=>response.origin===origin&&response.status===200&&!response.credentials&&['*',origin].includes(response.allowOrigin)),'Anonymous CORS from native composed origin');
          await stop.tap();
          await wait(page,()=>document.querySelector('#satnav-compact').satnavSurvey.getMap().getSource('satnav-active-walking-route').serialize().data.features.length===0);
          assert.deepEqual(await page.evaluate(()=>window.__lineGpsTest.records.starts),await page.evaluate(()=>window.__lineGpsTest.records.stops));
          const payloadRepositories = [...new Set(responseEvidence.filter(item=>item.url.endsWith('.parquet')).map(item=>new URL(item.url).pathname.split('/')[2]))].sort();
          if (expected.repoSeam) assert.deepEqual(payloadRepositories,['cc001-road-data-05','satnav-training2']);
          contextResult.routes.push({crs:selected.crs,payloadRepositories,sourceWayId:expected.sourceWayId,endpoints,routeGeometry:state.features[0].geometry,guide:state.guide,durationMs:Math.round(performance.now()-t0),responseEvidence});
        }
        await page.evaluate(points=>document.querySelector('#satnav-compact').satnavSurvey.replacePlan(points),[[0,0],[0.001,0.001]]);
        await button.tap();
        await page.evaluate(()=>{
            const send = () => window.__lineGpsTest.emit([0,0],4);
            send();
            window.__proofGpsTimer=setInterval(send,600);
        });
        try {
          await wait(page,()=>document.querySelector('#satnav-walk-guidance').textContent.includes('Route unavailable'),undefined,16000);
        } finally {
          await page.evaluate(()=>clearInterval(window.__proofGpsTimer));
        }
        const unavailable = await page.evaluate(currentState);
        assert.equal(unavailable.features?.length,0);
        assert.equal(unavailable.canvases,1);
        await stop.tap();
        contextResult.outsideCoverage = unavailable.guide;
      } catch(error) {
        contextResult.error = String(error);
        contextResult.diagnostic = await page.evaluate(currentState).catch(()=>null);
      } finally { await page.close(); }
    }
    return {name,version:browser.version(),status:checks.every(check=>!check.error)?'passed':'failed',checks};
  } finally { await browser.close(); }
}
