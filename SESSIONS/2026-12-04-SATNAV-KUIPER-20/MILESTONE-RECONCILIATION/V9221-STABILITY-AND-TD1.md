# SATNAV-KUIPER-20: V9.221 prolonged-stability evidence, layer-failure check and TD-1 analysis

Author: Claude, stability agent. Date: 4 December 2026.
Subject: development V9.221, generation `202612041230`, Ventusltd/gridatlas PR #157, head `9fc6e0110b2e41c42fd68307ef1d5a774fabe5d0`, branch `engineering/claude-kuiper-v9221-r01`.
**This document accepts nothing.** It is not `ACCEPT <generation>` and it advances no programme state. Production V9.197 was not touched. All results come from simulated Chromium and WebKit engines on GitHub-hosted Ubuntu runners. None of this is evidence from a physical iPhone.

## 1. Prolonged soak (mandate §10)

**Run:** workflow run **47336268311** ("PR file size guard and cartridge gate"), event `pull_request`, head_sha = `9fc6e01` = the current PR #157 head. The run is completed with conclusion success.

Earlier runs 47331573825 (`f62591f`), 47332557517 (`2b3b567`), 47333651449 (`524e83f`) and 47334793088 (`347541f`) were each **cancelled** by a newer push before their soaks finished, so they give no soak evidence. Script: `tools/satnav/kuiper-r05-v9217-soak.py`, `R05_GENERATION=202612041230`, `R05_DURATION_SECONDS=1800` (`test_mode: prolonged`).

All four soak jobs reported zero crashes and zero page errors:

| Job (id) | elapsed s | cycles | GPS watch starts / stops | `isTracking` every sample | WebGL lost / restored | max page JS heap | max sources / layers / map canvases | UKPN `mapRequests` / viewport queries |
|---|---|---|---|---|---|---|---|---|
| chromium, UKPN on (145052464448) | 1800.017 | 60 | [1] / [] | yes (60/60) | 0 / 0 | 76.6 MB (first 68.0 MB) | 61 / 194 / 1 | 1 / 178 (max 731 rows) |
| chromium, UKPN off (145052464991) | 1800.021 | 60 | [1] / [] | yes (60/60) | 0 / 0 | 60.3 MB (flat) | 61 / 194 / 1 | 0 / – |
| webkit, UKPN on (145052465136) | 1800.007 | 60 | [1] / [] | yes (60/60) | 0 / 0 | not exposed (`null`) | 61 / 194 / 1 | 1 / 178 (max 731 rows) |
| webkit, UKPN off (145052464928) | 1800.007 | 60 | [1] / [] | yes (60/60) | 0 / 0 | not exposed (`null`) | 61 / 194 / 1 | 0 / – |

Every sample also kept the same map object, the same plan endpoints, the same route and no reload. Without `--enable-precise-memory-info`, Chromium's `performance.memory` values are coarsely bucketed, so the heap column only rules out gross growth. WebKit reports no heap figure.

### 1.1 What the soak monitors, against the mandate list

| Mandate item | Monitored by the soak? | Detail |
|---|---|---|
| Crashes, reloads, uncaught errors | **Yes**, asserted | Playwright `crash` and `pageerror`, plus main-frame navigations. Console `error` messages are **not** collected. |
| Active GPS watches | **Yes**, asserted | Spy `starts==[1]` and `stops==[]` every cycle and at the end, plus `isTracking()`. |
| Memory | **Partial**, observational only | Page JS heap in Chromium only, bucketed, with no ceiling and no trend assertion. No WebKit heap. No GPU, worker, WASM/DuckDB or process RSS. |
| Renderer resources | **Partial** | Map sources and layers are reported as maxima only (not asserted). Exactly one map canvas is asserted. WebGL context loss = 0 is asserted. |
| Layer requests | **Partial** | `ukpn.mapRequests==0` is asserted only when UKPN is off. With UKPN on, requests and queries are printed but have no bound. Other layer, tile and Parquet requests are not counted. |
| No full-catalogue load | **Indirect only** | UKPN loads at most 731 viewport rows of 54,558, via one 870 KB Parquet registration. No check covers the catalogue or the other layers. |
| Responsiveness | **No** | No latency is measured for `page.evaluate`, input or frames, and there is no long-task observer. The only implicit evidence is that every cycle finished. |
| Event listeners | **No** | Not counted in the soak. The separate `kuiper-v9221-arrow-browser.py` counts 4 orientation and visibility event types only, and is not prolonged. |
| Pending operations | **No** | No count of timers, in-flight fetches, DuckDB connections or animation frames. |
| A failed geographical request does not end navigation | **No** | Every soak request succeeds. This gap is covered by section 2. |
| Real sensors, background/foreground, thermal, battery | **No** | Synthetic `emit` only. The page is never hidden. |

## 2. Layer-failure navigation check (new)

- File: `tools/satnav/kuiper-v9221-layer-failure-browser.py`.
- Branch: `engineering/claude-kuiper-v9221-stability`, head `0c421c1`.
- Draft PR: **Ventusltd/gridatlas#158**, which targets `engineering/claude-kuiper-v9221-r01`.
- CI: one line runs it in the `orient17a-browser` `202612041230` block, placed before the arrow acceptance so that it reports on its own. The branch is added to the same `head.ref` conditions. No new workflow was added.

**Method.** The check runs on the composed application while a direct walk is active, with one simulated GPS fix and one compass heading about every 0.5 s.

- **A:** route-abort `grid_ukpn_secondary.parquet` (raw.githubusercontent.com).
- **B:** route-abort the 11 kV data. In practice two requests failed: `grid_11kv_ukpn.parquet` on ventusltd.github.io and the GeoJSON fallback.
- **C:** remove the UKPN abort, move the viewport, and require a new successful viewport query.

Each scenario requires all of the following:

- The layer label reaches `[FAIL]`, which proves the failure path ran.
- `isTracking()` stays true.
- Watch `starts==[1]` and `stops==[]`.
- `getFix()` equals the latest emitted coordinate.
- The arrow stays visible.
- There is no crash, page error, reload or map replacement.

**Result: run 47338170307 (head `0c421c1`) passed in both engines.**

| Engine (job) | A: UKPN abort | B: 11 kV abort | C: UKPN recovery | Arrow hidden samples | UKPN re-requests in a 30 s failed walk |
|---|---|---|---|---|---|
| chromium (145058800808) | `[FAIL]`, tracking continuous | `[FAIL]`, tracking continuous | `[OK]`, 22 rows | 0 | **57** |
| webkit (145058800404) | `[FAIL]`, tracking continuous | `[FAIL]`, tracking continuous | `[OK]`, 22 rows | 0 | **59** |

An earlier WebKit attempt (run 47336584164) failed only because the test read the hidden label with `innerText`, which WebKit returns as empty. The fix was to read `textContent`. That attempt also exposed the retry behaviour below.

**Finding (no assertion, a defect candidate for the owner):** while the UKPN Parquet keeps failing, every follow-camera `moveend` (one per GPS fix) starts a new full Parquet fetch. That is about 2 per second at the test's fix rate, with no backoff. The cause is `g203-regional-data-viewport.js`, where `registeredMap` is reset to `null` on error, together with `requestUKPNViewport` running on every `moveend` in `g203-regional-native-viewport.js:1347`. Navigation is unaffected. With real flaky mobile data, however, each retry can re-download up to 870 KB or hold a 30 s timeout. This bears on the mandate items "layer requests" and "pending operations". The 11 kV layer did not show this pattern: 2 requests in total.

## 3. TD-1: future-stamped GPS readings

### 3.1 The code path, at `9fc6e01`

`atlas/modules/202612041230-kuiper-r02-camera.js`:

- `:493` `fixOrder.admit(ts)` admits any `ts > last`. A future-stamped reading is admitted and never committed (`tools/satnav/gps/kuiper-v9221-fix-order.mjs:14`).
- `:494–495` `fieldState(next)`, then `assessFieldState`, then the vendor `fixQuality`. `compass.mjs:8` has `age<0 → 'stale'` with zero tolerance.
- `:502–504` `else { setFix(null); notice = 'GPS fix is stale' }`. This clears a previously displayed good fix.

Other zero-tolerance sites:

- `orient17a-v9212-navigation.mjs:6` (`geometry`) and `orient17a-v9212-heading.mjs:41` (`resolve`) are evaluated per call. They withhold output but erase nothing.
- `orient17a-v9212-navigation.mjs:27` (`observe`) resets the accumulated arrival `samples=[]` on a future-stamped fix. That is a second, smaller erase.

**Reproduction.** I extended the exact-callback harness of `tools/satnav/kuiper-v9221-r02-callback.test.mjs` with one case: a good fix at `now-10`, then a reading at `now+1`.

- **Current code: FAIL.** The fix is set to `null` (2 writes).
- With the change in 3.4, all 16 existing cases and the 2 new ones pass. This includes the project's deliberate `new invalid coordinates fail closed` case.

### 3.2 (a) Can real browsers deliver `timestamp > Date.now()`?

**Yes, possibly, but only through clock-domain mechanisms. I did not find a defect in the normal path.**

- **Spec:** `timestamp` is the time the position was acquired, in Unix-epoch ms (MDN, GeolocationPosition.timestamp). Nothing guarantees it is ≤ the page's `Date.now()`.
- **Chromium on Android:** the Java adapter passes `location.getTime() / 1000.0` to native, and native sets `position.timestamp = base::Time::FromDoubleT(time_stamp)`. Sources: Chromium CL 2836213002 and `location_api_adapter_android.cc`. So the timestamp is the **provider's** UTC fix time, not the browser's receipt time.
  - Android documents that GPS-provider locations take their time from the satellite constellation clock.
  - Fused and network locations usually take it from the device system clock, "which may be incorrect".
  - If the system clock lags GNSS time, a GPS-provider fix is future-stamped by the size of that lag, on every fix.
- **WebKit, iOS and macOS:** WebCore sets `timestamp(location.timestamp.timeIntervalSince1970)` from `CLLocation` (`GeolocationPositionIOS.mm`). The value is CoreLocation's determination time. Apple does not document whether it can exceed the process wall clock. I found no source showing iOS delivering future-stamped fixes.
- **Every platform:** a backward wall-clock step (NTP correction, manual change or carrier time) between acquisition and delivery makes a correctly stamped fix appear to lie in the future. V9.221 already models backward steps (`kuiper-v9221-fix-order.mjs`), so the codebase accepts that this environment exists.
- **Sub-millisecond rounding** (seconds as a double, converted to ms, compared with a floored `Date.now()`) could in theory give +1 ms. Delivery crosses processes and takes well over 1 ms, so I rate this implausible and did not verify it.

Desktop Chromium's network provider stamps fixes with the browser process's own clock, so it can only produce future stamps through a clock step. I could not open Chromium source directly: googlesource returned a proxy 403 and `chromium/chromium` is not enabled for this session. The quotes above come from the Chromium code-review pages and gitiles views that were reachable.

### 3.3 (b) Does erase-on-stale violate "a stale or invalid reading must never overwrite a newer valid reading"?

**Not by the letter. By intent, partly.**

- A future-stamped reading is not *older* than the displayed fix: its own timestamp is later. So it does not literally overwrite a newer reading.
- A newer reading with invalid coordinates clearing the fix is a deliberate fail-closed choice, pinned by the existing test.
- However, the reading is classified as `stale`, meaning unusable, and the code lets an unusable reading destroy a usable one. A timestamp ahead of the device's own clock says nothing about whether the current fix is wrong.

Effects:

- **After a backward clock step:** the arrow and position blank for about one fix interval, the "GPS fix is stale" notice appears, and arrival samples reset. Recovery follows when the next fix in the new clock domain clears the watermark.
- **When the device clock persistently lags the provider clock:** every fix is classified `stale` and navigation never starts. That comes from the zero-tolerance *classification*, not from the erase. Fixing it would need a policy decision; this report does not propose a tolerance window.

### 3.4 (c) Minimal, principled correction (proposal only; no runtime cartridge was edited)

Change `atlas/modules/202612041230-kuiper-r02-camera.js:502` in a successor cartridge:

```js
        } else if (quality === 'stale' && fix !== null) {
          // TD-1: a stale-classified reading that passed the order gate is either future-stamped
          // (age<0) or older than MAX_AGE_MS, in which case the current fix is older still and the
          // 500 ms refresh (:675) clears it. Neither is evidence against the current fix: ignore it.
        } else {
          setFix(null);
          notice = quality === 'stale' ? 'GPS fix is stale' : 'Waiting for a fresh GPS fix';
        }
```

What the change does and does not do:

- It adds no tolerance window and leaves `MAX_AGE_MS` unchanged.
- The retained fix still ages out under the existing canonical `fixQuality` at `:675`.
- It does not commit the future timestamp to the watermark.
- `invalid`, `background`, `awaiting-resume-fix` and `denied` keep their current fail-closed behaviour.

Optionally, `orient17a-v9212-navigation.mjs:27` could return `false` without clearing `samples` when `fix.timestampMs > now`. That is a separate pure-module change.

**Unit test sketch.** Add these cases to `tools/satnav/kuiper-v9221-r02-callback.test.mjs`. The harness's `setFix` must also update a local `fix` binding, which the new branch reads.

```js
['future-stamped (+1 ms) reading preserves newer valid fix',()=>{const s=state();emit(s,at-10);const before=s.fix;emit(s,at+1);return s.fix===before&&s.writes===1}],
['next good fix after a future stamp is accepted',()=>{const s=state();emit(s,at-10);emit(s,at+1);emit(s,at-2);return s.fix?.timestampMs===at-2}],
['initial future-stamped reading still rejected',()=>{const s=state();emit(s,at+1);return s.fix===null}],
```

The first case was verified to FAIL on the current body and PASS on the patched body. The full current suite still passes on the patched body (local Node run).

## 4. What could not be verified

- Physical iPhone or Android behaviour, real GNSS-clock offsets, background and thermal behaviour.
- WebKit heap.
- Chromium source viewed directly, as opposed to through code-review pages.

Sources:

- MDN, GeolocationPosition.timestamp.
- Chromium CL https://codereview.chromium.org/2836213002 and `location_api_adapter_android.cc` (gitiles 69b378ee1).
- WebKit `GeolocationPositionIOS.mm` (opensource.apple.com, WebCore-7606.4.5).
- Android location-time write-up https://hackmd.io/@dh46tw/android-location-time, quoting the Android `Location` reference. developer.android.com itself could not be fetched in this session.
