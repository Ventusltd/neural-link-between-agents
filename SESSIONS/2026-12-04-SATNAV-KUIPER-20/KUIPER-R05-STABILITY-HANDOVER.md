# KUIPER-R05 — stability engineering handover

4 December 2026 | CC-001 | The Course of Time | Signed GPT-6.2

Status: implemented test package; independent source readback and executed lifecycle checks; actual 30-minute browser soak pending. No production promotion or milestone advancement.

- Claim: https://github.com/Ventusltd/neural-link-between-agents/issues/126#issuecomment-7400751455
- Inherited exact head: https://github.com/Ventusltd/gridatlas/commit/65e795c606e60a9811b6a079354c15e8199f05fc
- Inherited green run: https://github.com/Ventusltd/gridatlas/actions/runs/47260690993 (soak skipped).
- Exclusive branch: engineering/kuiper-r05-stability-0401.
- Draft PR: https://github.com/Ventusltd/gridatlas/pull/154
- Head: https://github.com/Ventusltd/gridatlas/commit/f9f6b3fbfc2724ebb092aab2ae41d9ff74d55e4f
- Exact-head CI: https://github.com/Ventusltd/gridatlas/actions/runs/47264016323
- Comparison: 4 commits, 155 added lines, zero deletions, three paths, no runtime changes. Original nine workflow files preserved; existing PR guard amended on this branch only.
- Production atlas/current.json blob 7b4174dfeafaa7cd80df215e070a77deee7a1e1a matches main, inherited base and R05 head; generation 202611222343. No automation changes.

## Kuiper fragment catalogue and two-column commentary

Source files (immutable):
- [Viewport stress test](https://github.com/Ventusltd/gridatlas/blob/f9f6b3fbfc2724ebb092aab2ae41d9ff74d55e4f/tools/secondary/kuiper-r05-viewport-churn.test.mjs) — blob 6fdb47545ec2b560d503b73aa10258b54a213219.
- [Soak test](https://github.com/Ventusltd/gridatlas/blob/f9f6b3fbfc2724ebb092aab2ae41d9ff74d55e4f/tools/satnav/kuiper-r05-v9217-soak.py) — blob 36dfdb69f66d4e46047c6242fb4d177279ea0f3a.
- [CI job](https://github.com/Ventusltd/gridatlas/blob/f9f6b3fbfc2724ebb092aab2ae41d9ff74d55e4f/.github/workflows/pr-file-size-guard.yml) — blob 7c96c916e6a0336724fa25fa7531e653fb617548.

| Exact source fragment | Purpose, dependencies, behaviour, failure boundary |
|---|---|
| `const start=source.indexOf('    let ukpnViewportEpoch =');` | Identify the actual inherited lexical viewport lifecycle, not an independently invented implementation. |
| `assert.ok(start>=0&&end>start,'native lifecycle must be present');` | Fail rather than silently run a stale test if the original extraction contract changes. |
| `source.slice(start,end)` | Exercise the exact native lifecycle with a narrow dependency boundary: map, RUNTIME_STATE, regionalEligible, updateUIState, window and console. No WebGL instantiated. |
| `getBounds:()=>({getWest:()=>west,getSouth:()=>51,getEast:()=>west+.1,getNorth:()=>52})` | Synthetic varying bounds are identifiers only; no physical geography or projection assertion. |
| `setData:fc=>{data=fc.features}` | Observe data publication and eviction at the native source boundary. Actual GPU and renderer residency are deliberately not modelled. |
| `live.push({resolve,reject,west});queries++;maxLive=Math.max(maxLive,live.length);` | Count outstanding fake adapter calls and retain completion controls for adversarial ordering. |
| `const flush=async()=>{for(let i=0;i<12;i++)await Promise.resolve()};` | Drain bounded microtask chains so query continuation runs before checking state; not a wall-clock timeout. |
| `assert.equal(live.length,1)` | Verify at most one unsettled adapter invocation in tested churn sequences. |
| `for(let i=0;i<1000;i++){` | Repeat a mixed enable, move, fail, retry sequence without reinitialising the native closure. |
| `for(let j=2;j<=8;j++){west=base+j;request();assert.equal(live.length,1)}` | Exercise coalescing across seven subsequent viewport changes; queue must not fan out. |
| `const before=data.slice();` | Snapshot data before resolving the obsolete request, rather than compare a mutable alias. |
| `await finish();assert.deepEqual(data,before);assert.equal(live[0].west,base+8);` | Require obsolete completion not to publish and require next acquisition to represent the newest desired bounds. |
| `eligible=false;request();assert.deepEqual(data,[]);assert.equal(state.loaded,false);` | Disable must evict immediately and mark not loaded; no old UKPN data drawn in disabled state. |
| `await finish();assert.deepEqual(data,[]);assert.equal(live.length,0);` | Late completion after disable cannot repopulate data. |
| `eligible=true;request();await finish();assert.deepEqual(data,[base+8]);` | Re-enable recovers without a page reload. |
| `await finish(true);assert.deepEqual(data,[]);assert.equal(state.loaded,false);` | Current adapter failure must clear prior visual data and invalidate the loaded state. |
| `request();await finish();assert.deepEqual(data,[base+8]);` | A retry of the same failed region can succeed, rather than being permanently suppressed by a stale key. |
| `assert.equal(api.read().wanted,null);assert.equal(api.read().busy,false);` | Test terminal logical quiescence after every completed sequence; not process-memory evidence. |
| `request();assert.equal(live.length,0,'same loaded window should not query again');` | A settled identical viewport must not reacquire unnecessarily. |
| `eligible=false;request();assert.deepEqual(data,[]);assert.equal(api.read().loaded,null);` | Final teardown clears visible ownership and cached viewport identity. |
| `assert.equal(maxLive,1);assert.equal(failures,333);` | Bound outstanding work and confirm the injected failure path really executed. |
| `duration=int(os.environ.get('R05_DURATION_SECONDS','1800'))` | Default to 30 minutes; duration parameter is seconds, explicit rather than an implicit timer. |
| `assert 30<=duration<=7200, '30–7200 seconds required'` | Refuse invalid duration; upper bound prevents an accidentally unbounded test. |
| `mode='prolonged' if duration>=1800 else 'smoke'` | Distinguish smoke evidence from prolonged acceptance, even when both pass. |
| `site='http://127.0.0.1:8873/atlas/v/202612040240/'` | Exercise V9.217 specifically, not earlier 202612020930 candidate. |
| `ready=run_path(str(root/'convergence-browser.py'))['READY']` | Reuse genuine native map/UKPN readiness test; missing controls remain failure. |
| `gps=run_path(str(root/'compact-browser.py'))['GPS_SPY']` | Inject simulated location only at browser GPS boundary; do not mock renderer or app navigation. |
| `ctx=browser.new_context(viewport={'width':393,'height':852},has_touch=True,is_mobile=True)` | Mobile browser viewport and touch emulation; not a real phone OS or hardware memory measurement. |
| `page.on('crash',lambda:crashes.append('crash'))` | Observe renderer crash through Playwright; no recovery reload permitted. |
| `page.on('pageerror',lambda e:errors.append(str(e)))` | Fail on uncaught page exceptions rather than letting repeated errors accumulate unnoticed. |
| `page.on('framenavigated',lambda f:nav.append(f.url) if f==page.main_frame else None)` | Detect main-frame replacement during the observation period without counting subframe navigations. |
| `page.locator('#satnav-walk-mode').select_option('direct')` | Explicitly choose supported manual guidance rather than imply that mapped driving is accepted. |
| `window.__r05Map=window.__GRIDATLAS_V9_MAP__;` | Keep the original map reference to detect replacement; the test keeps this reference intentionally. |
| `window.__r05Plan=JSON.stringify(document.querySelector('#satnav-compact').satnavSurvey.getEndpoints());` | Immutable endpoint snapshot prevents in-place mutations passing comparison through aliasing. |
| `start=time.monotonic();cycle=0;max_heap=0;baseline_nav=len(nav)` | Use monotonic test duration; boot and initial data load occur before soak timing. |
| `assert baseline_nav>=1 and page.url.endswith('/atlas/v/202612040240/'),nav` | Refuse unexpected generation redirects or missing initial main navigation. |
| `while time.monotonic()-start<duration:` | Continuous bounded mixed-use loop; no short-run success substitution. |
| `if cycle%4==0:` | Toggle the historic 11 kV layer periodically while holding the matched UKPN mode constant. |
| `performance.memory?.usedJSHeapSize??null` | Record browser page JS heap where exposed; null on unsupported browsers is not zero memory. |
| `window.__GRIDATLAS_V9_MAP__===window.__r05Map` | Test identity of the actual shared MapLibre map across UI operations. |
| `document.querySelectorAll('#map canvas.maplibregl-canvas').length` | Detect multiple retained visible map canvases; detached canvases require a separate heap/DOM analysis. |
| `max_sources=max(max_sources,sample['sources'])` | Record source high-water count; do not assert a guessed fixed ceiling because lazy hydration is legal. |
| `max_layers=max(max_layers,sample['layers'])` | Record style layer count to help identify growth; not a byte measurement. |
| `assert not crashes and len(nav)==baseline_nav,(crashes,nav)` | Prohibit unexpected navigation or crash during test. |
| `assert sample['mapSame'] and sample['planSame'] and sample['canvases']==1,sample` | Require same map, same endpoints and exactly one attached map canvas. |
| `assert sample['tracking'] and len(sample['gps']['starts'])==1 and not sample['gps']['stops'],sample` | Detect GPS ownership loss or duplicate watch in active guidance; no route reset allowed. |
| `assert not sample['gl']['losses'],sample` | Fail even if context is later restored, because context loss itself is a material stability event. |
| `if not enabled:assert sample['ukpn']['mapRequests']==0,sample` | Disabled matched run should not perform native UKPN map acquisition. |
| `until=min(start+duration,time.monotonic()+interval)` | Bound the waiting segment by the overall monotonic deadline. |
| `while time.monotonic()<until:` | Supply periodic fresh synthetic location between map movement cycles; avoid artificial 30-second sensor gaps. |
| `assert time.monotonic()-start>=duration` | Final duration gate. Test errors before this line are failures, not completed exposure. |
| `ctx.close();browser.close()` | Close test browser resources after the completed test; this does not prove app disposal in a shared browser session. |
| `if: github.event.pull_request.head.ref == 'engineering/kuiper-r05-stability-0401'` | Exact branch-specific CI condition; no production or scheduler side effect. |
| `timeout-minutes: 55` | CI job bound accounts for browser installation, boot and 30-minute run. |
| `browser: [chromium, webkit]` | Two independent browser engines. |
| `ukpn: ['off', 'on']` | Matched layer-disabled/enabled cases; four browser-mode combinations. |
| `persist-credentials: false` | Avoid leaving checkout write credentials in the runner worktree. |
| `node tools/proofs/202612040240-orient17a.proof.mjs` | Verify exact numbered generation and dependency pins before browser exercise. |
| `node tools/secondary/kuiper-r05-viewport-churn.test.mjs` | Execute real Node assertion harness, complementing adapted V8 proof. |
| `python3 -m py_compile tools/satnav/kuiper-r05-v9217-soak.py` | Fail on Python syntax errors before installation or browser launch. |
| `R05_DURATION_SECONDS: '1800'` | CI always requests prolonged, not smoke, mode. |

## Execution receipts and limits

- Exact inherited native closure, adapted V8 test executed twice (once before commit and again from immutable readback). 1,000 cycles, 2,667 queries, 333 injected failures, maximum outstanding query count 1, final feature and pending counts 0; 21,674 adapted assertions on readback. The test is a synthetic lifecycle stress, not an actual memory measurement.
- Actual CI Node lifecycle/proof/Python syntax step passed in Chromium on/off and WebKit on at observed snapshot; WebKit off still in progress. Size guard passed. Four browser soak jobs in progress at observation, browser installation not yet complete. No 30-minute pass claimed.
- Potential unresolved issue: the native viewport drain awaits a query indefinitely; if the adapter never settles, subsequent desired viewports cannot start. Current tests settle every request; do not claim bounded recovery from a hung network. Coordinate timeout/cancellation with R06 without pretending a timeout can free still-running decoder reservations.
- Existing application baseline is not memory-leak-free merely because simulated query coalescing passed. GPU, Web Workers, browser process and physical iOS memory remain unmeasured. Heap sample trends and UKPN on/off comparison need actual soak logs.
- R09 and other lanes are independently editing the existing PR workflow. Integrate added job carefully; preserve all branch-specific matrices and nine workflow files. R05 does not claim their results or take their branches.
- Documentation quota incomplete: this is an initial two-column fragment catalogue, not the required 1,000 substantive commentary lines. No padding or false quota completion.

Next action: retrieve all four exact-head soak logs; classify runtime exceptions, context losses, navigation resets, duplicate watchers and heap/source/layer trend. If any fails, reproduce on same numbered candidate and coordinate a separately versioned targeted repair. Require 4/4 actual completed soak runs before stability acceptance. No personal physical test prerequisite; physical memory remains unverified.

Signed ChatGPT — GPT-6.2, KUIPER-R05.
Authority: The Course of Time.
