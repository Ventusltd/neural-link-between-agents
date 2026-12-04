# SATNAV-KUIPER-20 — Sensor-to-arrow execution path at V9.220 (53f2904)

Author: Claude, second agent (milestone reconciliation lane). Date: 4 December 2026.
This file describes the code as it stands. It does not describe intended behaviour, and it accepts nothing.

## 0. Exact subject

| Item | Value |
|---|---|
| Repository / commit | `Ventusltd/gridatlas` @ `53f2904a89c8e6a9db1c11a784cf6a935baee600` (PR #156, branch `integration/kuiper-r03-staged-v9219`, parent `3312be7`) |
| Generation | `202612041046` (V9.220, development only). Manifest `atlas/v/202612041046/current.json`: 19 cartridges, 54 `runtime_dependency_pins` |
| Production pointer | `atlas/current.json` blob `7b4174dfeafaa7cd80df215e070a77deee7a1e1a`, generation `202611222343` (V9.197). Not touched |
| Pin check (done here) | The SHA-256 of every file below matches its pin in the generation manifest: compass `72686973…`, walk `0a69da46…`, camera `8720af67…`, event clock `a3f4e5cf…`, heading filter `f0240cfc…`, v9212-heading `04c910e9…`, v9212-navigation `7b1fc52e…`, r03-direct `9490b365…`, wmm2025 `1b769c11…`, heading `266c0140…`, vendor compass `a3ca2b0f…`, field-reliability state `0d70ac32…` |
| Geolocation owner | Across all 19 cartridges and 54 pins, `watchPosition`/`getCurrentPosition` appears in one place only: `atlas/modules/20261204-kuiper-r02-camera.js:483` |

Short file names used below:

- `compass.js` = `atlas/modules/202612041045-orient17a-compass.js` (cartridge `satnav-field-compass`)
- `walk.js` = `atlas/modules/202612041046-kuiper-r03-walk.js` (cartridge `satnav-start-walk`)
- `camera.js` = `atlas/modules/20261204-kuiper-r02-camera.js` (cartridge `satnav-waypoint-map`; owns GPS and `panel.satnavSurvey`)
- `clock.mjs` = `tools/satnav/orientation/orient17a-v9219-event-clock.mjs`
- `h9212.mjs` = `tools/satnav/orientation/orient17a-v9212-heading.mjs`
- `filter.mjs` = `tools/satnav/orientation/orient17a-heading-filter.mjs`
- `nav.mjs` = `tools/satnav/orientation/orient17a-v9212-navigation.mjs`
- `heading.mjs` = `tools/satnav/orientation/heading.mjs`
- `wmm.mjs` = `tools/satnav/orientation/wmm2025.mjs`
- `direct.mjs` = `tools/satnav/walk/kuiper-r03-direct.mjs`
- `ordered.mjs` = `tools/satnav/guidance/orient17a-v9212-ordered.mjs`
- `vcompass.mjs` = `tools/satnav/vendor/9698781539e549deaa6ecaa4a2b34610c1f9fd29/nav/compass.mjs`
- `field.mjs` = `tools/satnav/field-reliability/state.mjs`

Clock domain labels used throughout:

- **MONO**: page monotonic clock, ms since `performance.timeOrigin` (`performance.now()`, `Event.timeStamp`).
- **EPOCH-JS**: Unix epoch ms read from the JS engine (`Date.now()`), integer and not monotonic.
- **EPOCH-GEO**: Unix epoch ms stamped by the platform location stack (`GeolocationPosition.timestamp`). It is nominally the same epoch as EPOCH-JS, but it comes from a different clock and rounding path.
- **EPOCH-DERIVED**: a value in EPOCH-JS made by subtracting a MONO duration from `Date.now()` (output of `clock.mjs`).
- **LIFECYCLE**: EPOCH-JS instants recorded at lifecycle events (`resumeAfter`, `notBefore`, `resumedAt`, `locationRequestedAt`).

## 1. Stage-by-stage trace

### 1.1 Composition and mounting

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `current.json` cartridge order: `satnav-waypoint-map` (camera.js) → `satnav-field-compass` (compass.js) → … → `satnav-start-walk` (walk.js) | The camera cartridge creates `panel.satnavSurvey` and fires `satnav:ready`. Compass and walk both mount on that event. Compass listeners are registered before walk listeners, so on `satnav:fix` the compass renders first and reads the target the walk cartridge published on its previous render (see A-7). |
| `compass.js:5-9` `Promise.all([import(v9212-navigation), import(v9212-heading), import(heading-filter), import(v9219-event-clock)])` | Runtime imports. `createHeadingFilter` comes from `filter.mjs` (line 8). The older filter of the same name in `h9212.mjs:13` is **not** used. The legacy `orient17a-v9214-event-clock.mjs` is **not** imported. |
| `compass.js:12-13` `api=panel?.satnavSurvey; if(mounted\|\|!api)return` | Mounts once, only after the GPS owner exists. Starts no GPS watch of its own. |
| `compass.js:18` `<svg id="orient17a-arrow" … hidden><path d="M24 3 43 43 24 33 5 43Z"/>` | The arrow is an SVG whose tip points to the top of the screen at 0° rotation. It starts with the `hidden` attribute. |

### 1.2 Sensor acquisition (deviceorientation)

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `compass.js:51-55` `toggle.onclick … if(!window.isSecureContext\|\|!sensor){stop('unsupported')}` | Acquisition starts only from a user tap on **Compass**. It needs a secure context and `DeviceOrientationEvent`. |
| `compass.js:57` `if(typeof sensor.requestPermission==='function'&&await sensor.requestPermission(true)!=='granted'){…stop('denied')}` | iOS permission gate. A denial ends in state `denied`. `own!==epoch` (line 58) discards a stale permission promise if the user toggled again. |
| `compass.js:59` `state='active'; … invalidate()` | `invalidate()` (line 49) resets the filter and reference, captures `frame=screenAngle()` and calls `eventClock.reset()`. That sets `started=Date.now()` [EPOCH-JS]. |
| `compass.js:74-75` `addEventListener('deviceorientation',handler); addEventListener('deviceorientationabsolute',handler)` | One handler serves both event types. |
| `compass.js:61` `if(own!==epoch\|\|state!=='active'\|\|document.hidden)return` | Event-generation gate: a listener from an earlier activation does nothing. |
| `compass.js:62` `if(screenAngle()!==frame){invalidate();return;}` | A screen-rotation change drops the sample and restarts heading state. |
| `compass.js:65-66` `empty=[alpha,beta,gamma,webkitCompassHeading,webkitCompassAccuracy].every(k=>event[k]==null); if(empty){render();return;}` | **Absent** sample: it is not used and does not refresh freshness, so the arrow expires 3 s after the last real sample. |
| `compass.js:67-68` `const t=eventClock.stamp(event); if(t===null)return;` | Timestamp normalisation (§1.3). A rejected stamp leaves the prior state untouched; it does not reset. |
| `compass.js:69-71` `obs=eligibleObservation(event,frame,t); if(!obs)resetHeading(); else raw=filter.push(obs);` | **Invalid** sample (bad beta/gamma, missing or bad `webkitCompassHeading`/accuracy) resets heading state. A valid one feeds the filter. `raw` may become `null` while a jump is still unconfirmed (§1.4). |

### 1.3 Event clock (timestamp normalisation)

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `clock.mjs:7` `createEventClock({now=Date.now,monotonic=()=>performance.now(),maxAgeMs=3000,futureToleranceMs=1})` | Two injected clocks: `now` [EPOCH-JS] and `monotonic` [MONO]. |
| `clock.mjs:9` `reset(){started=now();last=-Infinity;}` | `started` is in [EPOCH-JS]. |
| `clock.mjs:11-12` `n=now(), raw=event?.timeStamp; if(!finite(n)\|\|!finite(raw)\|\|raw<0) return null` | Rejects missing or negative stamps. |
| `clock.mjs:14` `if(raw>1e12) age=n-raw;` | Legacy branch: a stamp above 1e12 is taken to be epoch ms. **[EPOCH-JS − assumed EPOCH event stamp]** (finding TD-4). |
| `clock.mjs:15` `else {const m=monotonic(); age=m-raw;}` | Normal branch: `performance.now() − event.timeStamp`, **[MONO − MONO]**. Same domain. This is the V9.219 correction. |
| `clock.mjs:17` `if(!finite(age)\|\|age<-futureToleranceMs) return null` | Rejects samples more than 1 ms in the future of their own domain. |
| `clock.mjs:18` `const t=Math.floor(n-Math.max(0,age));` | Converts the sample to **EPOCH-DERIVED**: wall-clock now minus a MONO duration. All later compass gates compare this value with `Date.now()`. |
| `clock.mjs:19` `if(t<started\|\|t<=last\|\|n-t>maxAgeMs) return null;` | **[EPOCH-DERIVED vs EPOCH-JS]**: older than activation, not strictly increasing, or older than 3 s → rejected. Strict `t<=last` at 1 ms resolution also drops a second sample in the same millisecond. Order depends on the wall clock (finding TD-2). |

### 1.4 Observation, device heading and filter

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `h9212.mjs:8` `beta,gamma finite; \|beta\|<90; \|gamma\|<=90` | Attitude gate. A handset tilted past vertical is rejected. |
| `h9212.mjs:9` `typeof webkitCompassHeading==='number' && 0<webkitCompassAccuracy<=25` | Only the WebKit magnetic heading is accepted. Chromium/Android `alpha` (relative or absolute) produces `null` here, so on those platforms the arrow stays hidden by design (W3C absolute frame is not proven magnetic). |
| `heading.mjs:13-21` W3C Z-X'-Y'' projection of the screen-top edge; `hypot(east,north)<0.15 → null` | Gives the screen-top offset for the current `screenAngle`. A near-vertical top edge has no defined heading. |
| `heading.mjs:23-31` `degrees=normalise(webkitCompassHeading+screenOffset-portraitOffset)` with `portraitOffset=180` when `cos(beta)<0` | Magnetic heading of the **screen top** (landscape-aware, upside-down-aware). Reference `'magnetic'`. |
| `h9212.mjs:11` `{…o, accuracyDeg:webkitCompassAccuracy, timestampMs:t, frame, provenance:'webkit-magnetic'}` | The observation carries the EPOCH-DERIVED `t` and the screen frame. |
| `filter.mjs:15-17` `t<=last → return t===last?output:null` | Ordering in EPOCH-DERIVED. |
| `filter.mjs:18` `if(value&&(t-last>3000\|\|frame changed\|\|provenance changed)) reset()` | A gap over 3 s (EPOCH-DERIVED difference) restarts the filter. |
| `filter.mjs:22-31` jump ≥60° → `pending`; confirmed after ≥250 ms within 25° → snap, `accuracyDeg += jump` | Persistence confirmation. While pending, `output=null`, so `compass.js:71` sets `raw=null` and the arrow hides until the jump is confirmed. |
| `filter.mjs:34-36` `degrees=norm(value+(1-exp(-dt/300))*d)`; `accuracyDeg=o.accuracyDeg+\|delta(o,degrees)\|+inflate(o,t)` | Circular exponential smoothing (τ = 300 ms) on the shortest signed angle. Uncertainty grows by the residual and by a decaying post-jump term (`filter.mjs:8-13`). |

### 1.5 Reference: magnetic → true (WMM2025)

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `compass.js:35` `if(state==='active'&&raw&&raw.frame===screenAngle()&&now-raw.timestampMs<=3000&&!document.hidden)` | **[EPOCH-JS − EPOCH-DERIVED]**: heading freshness ≤3 s. `now=Date.now()` comes from `compass.js:32`. |
| `compass.js:36` `trueHeading=reference.resolve(raw,fix,now)` | Needs a GPS fix for declination. |
| `h9212.mjs:39` `o.timestampMs>now \|\| now-o.timestampMs>3000` | **[EPOCH-DERIVED vs EPOCH-JS]**: heading not in the future and not older than 3 s. |
| `h9212.mjs:40-41` lat/lon range; `f.timestampMs>now \|\| now-f.timestampMs>10000`; `0<f.accuracyM<=30` | **[EPOCH-GEO vs EPOCH-JS]** with zero future tolerance (finding TD-1). GPS ≤10 s old, accuracy ≤30 m. |
| `h9212.mjs:42` `0<o.accuracyDeg<=25`, `disturbed!==true` | Heading accuracy gate. |
| `h9212.mjs:43-46` altitude sanity; `assumed` when altitude or altitude accuracy is missing or >500 m → `altitudeKm=0` | Altitude input to WMM. `altitudeAssumed` is surfaced in the UI reason text (`compass.js:46`). |
| `h9212.mjs:47-48` memo key `[o.timestampMs,o.degrees,o.accuracyDeg,lat,lon,altKm,assumed]` | Avoids recomputing WMM for an unchanged input. |
| `h9212.mjs:49` `magneticToTrue(o,{lat,lon,altitudeKm},{when:o.timestampMs})` | Model date = sample time [EPOCH-DERIVED] → decimal year (`wmm.mjs:65-70`). |
| `wmm.mjs:208` `declination({… when})`; `wmm.mjs:175-178` zone from H (blackout <2000 nT, caution <6000 nT) | Declination with σ from the published error model (`wmm.mjs:11`, `:160`). |
| `wmm.mjs:213-214` `degrees=normalise(heading+declinationDeg)`; `accuracyDeg=heading.accuracyDeg+2·σ` | True heading. Accuracy grows linearly by 2σ. |
| `h9212.mjs:50` `result = heading && declination.zone==='normal' ? … : null` | Caution and blackout zones yield no true heading, so the arrow hides. |

### 1.6 GPS fix acquisition and validation

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `camera.js:479` `locationRequestedAt=Date.now()` | LIFECYCLE [EPOCH-JS] at the user's Location tap. |
| `camera.js:483,506` `watchPosition(cb, err, {enableHighAccuracy:true,maximumAge:0,timeout:10000})` | The only GPS watch. `maximumAge:0` asks for no cached position. |
| `camera.js:486` `timestampMs: position.timestamp` | Fix time is **EPOCH-GEO**. It is never re-stamped with `Date.now()`. |
| `camera.js:489` `if(finite(next.timestampMs) && next.timestampMs<=lastFixMs) return;` | **[EPOCH-GEO vs EPOCH-GEO]**: drops superseded or out-of-order callbacks (R02 fix). Two fixes with the same millisecond keep only the first. |
| `camera.js:490-500` `field=fieldState(next); if(field.showMeasuredFix){lastFixMs=…; setFix(next)} else {setFix(null) …}` | A fix the field state rejects (stale, future, awaiting resume) **clears** the current fix. |
| `field.mjs:9` `quality=fixQuality(fix,now)` with `now=Date.now()` | — |
| `field.mjs:14` `fix.timestampMs<resumedAt → 'awaiting-resume-fix'` | **[EPOCH-GEO vs LIFECYCLE/EPOCH-JS]** (finding TD-3). `resumedAt` is set at `camera.js:513` and never cleared. |
| `vcompass.mjs:3-9` `age=now-timestampMs; if(age<0\|\|age>10000) return 'stale'; accuracyM>30 ? 'poor' : 'usable'` | **[EPOCH-JS − EPOCH-GEO]**, 10 s freshness, **zero future tolerance** (finding TD-1). Accuracy gate 30 m. |
| `camera.js:123` `fix.timestampMs>=requestedAt` | **[EPOCH-GEO vs LIFECYCLE]**. Applies only to camera centring and to the first-fix FROM pin. |
| `camera.js:512-519` on `visibilitychange`: `resumedAt=Date.now()` when visible; `setFix(null)` if watching | Clears the fix on both hide and show. |
| `camera.js:682` `getFix: () => ['usable','poor'].includes(fixQuality(fix)) ? fix : null` | Re-evaluated against `Date.now()` on every call, so a fix expires 10 s after `position.timestamp` even when no event fires. |
| `camera.js:724` `pagehide → stopTracking(persisted?'Location suspended':'Location stopped')` | Lifecycle. The walk cartridge treats `'Location suspended'` as a suspension (`walk.js:333`) and anything else as stop. |

### 1.7 Target selection (walk cartridge → `satnavOrientationTarget`)

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `walk.js:196-198` `pins=api.getPins(); [from]=api.getEndpoints(); targets=walkTargets(pins,from,choose()); direct.setTargets(targets)` | Plan → targets on every `satnav:pins` or plan change. |
| `direct.mjs:24-28` `walkTargets`: drop FROM if it is set; append `return-<id>` to FROM for a closed loop of ≥3 pins | Direct guidance starts from the live position, not from FROM. |
| `direct.mjs:5-18,34-43` `snapshotPins` (unique IDs, WGS84 range, ≤20000; deep copy) → `ordered.setRoute(next,now)` → `targets=next`; one-target change sets `notBefore=now` | R03 snapshot protection: caller arrays cannot later move the target. `now=Date.now()` [LIFECYCLE]. |
| `walk.js:256` `panel.satnavOrientationTarget=null` | Cleared at the start of **every** walk render. |
| `walk.js:268` `else if(active&&document.hidden){direct.suspend(); …}` | Suspension while hidden. `notBefore=max(notBefore,Date.now())` (`direct.mjs:55`). |
| `walk.js:272` `sample?.timestampMs<=resumeAfter \|\| (resumeAfter>-Infinity&&!sample)` → "Waiting for a fresh GPS fix" | **[EPOCH-GEO vs LIFECYCLE]** (finding TD-3). The target stays `null`. |
| `walk.js:274` quality not usable → `direct.locate(sample)` (evidence reset) and wait | — |
| `walk.js:277` `guidance=direct.locate(sample)` (default `now=Date.now()`) | — |
| `direct.mjs:60-61` `quality=compass.fixQuality(fix,now)`; reject if not usable, `accuracyM<=0` or `fix.timestampMs<notBefore` | **[EPOCH-GEO vs LIFECYCLE]**. Proximity evidence is reset. |
| `direct.mjs:62-63` more than one target → `ordered.locate(fix,now)` (`ordered.mjs:92-118`, same `notBefore` and ordering gates at `:95,:97`) | Ordered waypoints. |
| `direct.mjs:65-71` single target: out-of-order guard; `geometry(fix,target,now)`; `createArrival.observe` → `complete` or `guiding` | Conservative arrival (§1.9). |
| `walk.js:278` `satnavOrientationTarget = guidance.status==='guiding' ? targets[guidance.targetIndex]?.coordinate : null` | The arrow target is published **only** in `direct` (Manual orientation) mode, with an active walk and status `guiding`. Arrival (`complete`) clears it. |
| `walk.js:308` `recoveryTimer=setInterval(render,1000)` | Walk re-renders at 1 Hz and on `satnav:fix`. Nothing fires when a fix expires, so the target can lag expiry by up to 1 s (handled in test commit `3312be7`). |

### 1.8 Bearing, relative direction and arrow rendering

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `compass.js:29-30` `active = mode.value==='direct' && api.isTracking() && #satnav-walk-stop visible; card.hidden=!active` | The card is shown only during an active Manual-orientation walk. |
| `compass.js:31-33` `target=panel.satnavOrientationTarget; fix=api.getFix(); now=Date.now(); metrics=geometry(fix,target,now)` | — |
| `nav.mjs:6` `fix.timestampMs>now \|\| now-fix.timestampMs>10000 \|\| !(0<accuracyM<=30) → {distanceM:null, reason:'GPS uncertain'}` | **[EPOCH-GEO vs EPOCH-JS]**, zero future tolerance (TD-1). |
| `nav.mjs:7-12` unit-sphere vectors, `central=atan2(\|a×b\|, a·b)`, `distanceM=6378137·central` | Great-circle distance on the GridAtlas radius. |
| `nav.mjs:13` `distanceM<=accuracyM → 'Within GPS uncertainty'` (no bearing) | — |
| `nav.mjs:14,18` antipodal or polar singularities → `'Bearing singular'` | — |
| `nav.mjs:15-19` local east/north projection; `bearingDeg=(atan2(east,north)°+360)%360` | Initial true bearing from the fix to the target. |
| `compass.js:38` `if(raw&&(now-raw.timestampMs>3000\|\|!fix\|\|!finite(metrics.distanceM))) resetHeading()` | **[EPOCH-JS − EPOCH-DERIVED]**. Stale heading, no fix, or no target resets heading state. |
| `compass.js:39` `guide=relativeGuidance(metrics,trueHeading,now)` | — |
| `nav.mjs:43` needs a finite bearing and `distanceM>accuracyM` | — |
| `nav.mjs:44` `heading.reference==='true'`, `0<=degrees<360`, `0<=accuracyDeg<=25`, `heading.timestampMs>now \|\| now-heading.timestampMs>3000` → reject | **[EPOCH-DERIVED vs EPOCH-JS]**. Note the second accuracy gate: the true-heading accuracy **after** filter inflation and 2σ declination must be ≤25°. |
| `nav.mjs:45-46` `uncertainty=asin(min(1,acc/dist))°+heading.accuracyDeg; >45° → reject` | Combined angular uncertainty gate. |
| `nav.mjs:47` `r=((bearingDeg-heading.degrees+540)%360)-180` | **Relative direction = target true bearing − screen-top true heading**, normalised to [−180, 180). |
| `nav.mjs:48` `\|r\|<=22.5 Ahead; >=157.5 Behind; r>0 Right; else Left` | Label. `h9212.mjs:55-62` `stableLabel` adds hysteresis (Ahead to 27.5°, Behind from 152.5°, Left/Right held in 17.5°–162.5°). |
| `compass.js:41-43` `arrowHidden=!finite(guide.relativeDeg)\|\|card.hidden; arrow.toggleAttribute('hidden',arrowHidden); arrow.style.transform=arrowHidden?'none':'rotate('+r+'deg)'` | One boolean drives both the SVG attribute and the transform (the SVG `.hidden`-property defect is fixed). CSS `rotate(+r)` turns clockwise, so a positive r points right of the screen top. |
| `compass.js:45-47` distance text; reason text; reading status | — |
| `compass.js:83` `setInterval(render,250)`; `compass.js:80` render on `satnav:fix`/`satnav:pins` | The arrow is re-evaluated at 4 Hz and on every GPS/pin event, so expiry is noticed within ≈250 ms. |
| `compass.js:81` `visibilitychange: hidden → stop('suspended')` | The compass is **not** restarted automatically on return. The user must tap Compass again. |

### 1.9 Arrival (single target; affects target publication)

| Code fragment (file:line) | Engineering purpose |
|---|---|
| `nav.mjs:22-37` `createArrival({radiusM:15,maxGapMs:2500,minSpanMs:2000})` | Arrival needs ≥3 fixes [EPOCH-GEO] spanning ≥2000 ms, no gap >2500 ms, each with `distance+accuracy<=15 m`. |
| `nav.mjs:27` the same EPOCH-GEO vs EPOCH-JS freshness and future gate as `nav.mjs:6` | TD-1 site. |
| `nav.mjs:29-32` ordering and gaps in EPOCH-GEO only | — |

## 2. Inventory of time comparisons (path only)

| # | file:line | Left side (domain) | Right side (domain) | Compatible? |
|---|---|---|---|---|
| 1 | clock.mjs:15 | `performance.now()` (MONO) | `event.timeStamp` (MONO) | Yes |
| 2 | clock.mjs:14 | `Date.now()` (EPOCH-JS) | `event.timeStamp>1e12` (assumed epoch) | Only by assumption (TD-4) |
| 3 | clock.mjs:18-19 | `t` (EPOCH-DERIVED) | `started`, `last`, `n` (EPOCH-JS / EPOCH-DERIVED) | Yes, but not monotonic (TD-2) |
| 4 | filter.mjs:17-19,25-26 | `o.timestampMs` (EPOCH-DERIVED) | `last`, `pending.t0` (EPOCH-DERIVED) | Yes, not monotonic (TD-2) |
| 5 | compass.js:35,38,47 | `Date.now()` (EPOCH-JS) | `raw.timestampMs` (EPOCH-DERIVED) | Yes (TD-2) |
| 6 | h9212.mjs:39; nav.mjs:44 | `o/heading.timestampMs` (EPOCH-DERIVED) | `now` (EPOCH-JS) | Yes (TD-2) |
| 7 | h9212.mjs:41; nav.mjs:6; nav.mjs:27; vcompass.mjs:7-8 | `fix.timestampMs` (EPOCH-GEO) | `now`=`Date.now()` (EPOCH-JS) | Nominally the same epoch, different source, **zero future tolerance** (TD-1) |
| 8 | camera.js:489; nav.mjs:29-32; direct.mjs:65; ordered.mjs:97,102 | `fix.timestampMs` (EPOCH-GEO) | `lastFixMs`/`last`/`lastTimestamp`/`lastSample` (EPOCH-GEO) | Yes |
| 9 | camera.js:123 | `fix.timestampMs` (EPOCH-GEO) | `locationRequestedAt` (LIFECYCLE) | Nominal, different source (TD-3) |
| 10 | field.mjs:14 | `fix.timestampMs` (EPOCH-GEO) | `resumedAt` (LIFECYCLE) | Nominal, different source (TD-3) |
| 11 | direct.mjs:61; ordered.mjs:95 | `fix.timestampMs` (EPOCH-GEO) | `notBefore` (LIFECYCLE) | Nominal, different source (TD-3) |
| 12 | walk.js:244,272 | `sample.timestampMs` (EPOCH-GEO) | `resumeAfter` (LIFECYCLE) | Nominal, different source (TD-3) |
| 13 | h9212.mjs:49 → wmm.mjs:65-70 | `o.timestampMs` (EPOCH-DERIVED) | WMM2025 validity 2025.0–2030.0 | Yes. Fails closed if the device clock is wrong |

No comparison of MONO against EPOCH remains in the V9.220 runtime path. The V9.214 defect (`performance.timeOrigin+event.timeStamp` compared with `Date.now()`) is gone from the composed path (`compass.js:9` imports only the V9.219 clock).

## 3. Time-domain findings (for the runtime agent)

**TD-1 — Medium — open.** Geolocation timestamps are checked against `Date.now()` with zero future tolerance.
`vcompass.mjs:8` (`age<0 → 'stale'`), `nav.mjs:6` (`fix.timestampMs>now`), `nav.mjs:27` (arrival), `h9212.mjs:41` (reference).
EPOCH-GEO comes from the platform location stack; EPOCH-JS comes from the JS engine. Both are Unix epoch, but they are separate clocks with separate rounding. This is the same structure as the V9.214 defect, one layer further down. If `position.timestamp` is even 1 ms ahead of `Date.now()` when the callback runs, the effects chain:
1. `camera.js:490-500` classifies the fix as stale and calls `setFix(null)`, which **erases the previous valid fix**.
2. `camera.js:682` `getFix()` returns `null`.
3. The arrow hides and the walk shows "Waiting for a fresh GPS fix".

CI cannot detect this. The GPS stub `tools/satnav/compact-browser.py:45` stamps `timestamp: Date.now() - age`, which is never ahead. Status: an unproven risk on a real device, not an observed failure. Required evidence: on a physical iPhone, log `position.timestamp − Date.now()` at callback entry (field procedure F-3 in EVIDENCE-MATRIX.md). Repair options are the runtime agent's decision.

**TD-2 — Low/Medium — open.** Compass freshness and order are held in a non-monotonic wall clock.
`clock.mjs:18` converts the MONO age into EPOCH-DERIVED. Every later gate then uses `Date.now()`: `clock.mjs:19` (`t<=last`, `t<started`), `filter.mjs:17`, `compass.js:35,38,47`, `h9212.mjs:39`, `nav.mjs:44`. Effects of a wall-clock step:
- Backward step of Δ (NTP or manual): every sample is rejected for about Δ, and the reference rejects `o.timestampMs>now`.
- Forward step: samples become older than 3 s at once.

Both outcomes fail closed (arrow hidden), so this is an availability risk, not a safety risk. Keeping sensor age in MONO from end to end removes it.

**TD-3 — Low — open.** Lifecycle gates compare EPOCH-GEO with EPOCH-JS instants.
- Gates: `camera.js:123` (vs `locationRequestedAt`, set at `:479`), `field.mjs:14` (vs `resumedAt`, set at `camera.js:513`), `direct.mjs:61` and `ordered.mjs:95` (vs `notBefore`, set at `direct.mjs:42,47,55` / `ordered.mjs:54,75`), `walk.js:244,272` (vs `resumeAfter`, set at `walk.js:333,337,343,344`).
- If the location clock lags by δ, fixes acquired just after resume are rejected (delay only).
- If it leads by δ, a fix acquired up to δ before resume can pass the resume gate.

`maximumAge:0` (`camera.js:506`) limits cached positions.

**TD-4 — Low — open.** The legacy epoch-stamp branch survives.
`clock.mjs:14` treats `event.timeStamp>1e12` as epoch ms and computes `Date.now()−timeStamp` with a 1 ms future tolerance (`clock.mjs:17`). That is the V9.214 cross-source pattern, kept for engines that stamp events in epoch ms. The 1e12 threshold assumes MONO stamps never exceed about 31.7 years.

**TD-5 — Info.** Monotonic suspension.
On some platforms `performance.now()` may not advance while the device sleeps. `clock.mjs:15` is safe only because the compass stops on `visibilitychange` (hidden) and `pagehide` (`compass.js:81,83`) and needs a new tap. Behaviour note: after a return to the foreground the compass stays `suspended`, while GPS and walk resume on their own.

**TD-6 — Info.** Test-domain coverage.
The browser test (`tools/satnav/orient17a-v9216-browser.py`) emits synthetic in-page events and stub GPS fixes that share the page clocks. CI therefore proves only same-source behaviour. The 2000-sample measurement (`tools/satnav/orientation/orient17a-v9219-clock-browser.py`) covers the MONO/EPOCH offset in Playwright Chromium and WebKit only. Measured legacy-clock drops: Chromium 72/2000 (run 47318586271), 88/2000 (run 47317726031); WebKit 0/2000 in both.

## 4. Remaining assumptions (explicit)

- A-1. On iOS Safari, `Event.timeStamp` of `deviceorientation` is a DOMHighResTimeStamp relative to the same `timeOrigin` as `performance.now()`. Not verified on a physical device here.
- A-2. `GeolocationPosition.timestamp` is Unix epoch ms and close to `Date.now()` at callback time (TD-1, TD-3). Not measured on a device.
- A-3. `webkitCompassHeading` is the magnetic heading of the device's portrait top, and `webkitCompassAccuracy` is a one-sided error in degrees (accepted up to 25°). This is Apple-specific behaviour, not a W3C guarantee.
- A-4. `screen.orientation.angle` (or `window.orientation`) matches the frame `webkitCompassHeading` is referenced to after rotation. Browser tests never change the angle; the 844×390 viewport keeps angle 0.
- A-5. WMM2025 with altitude 0 when GPS altitude is missing is adequate in the "normal" zone (the UI says "Altitude assumed").
- A-6. A straight-line (great-circle) initial bearing on radius 6378137 m is the intended guidance. There is no route following in direct mode.
- A-7. The target the compass reads may be up to one walk render old (walk renders at 1 Hz and on `satnav:fix`; compass listeners run first). Target changes and expiry can lag by up to about 1 s.
- A-8. A phone held near vertical (`|beta|≥90` or top-edge horizontal component <0.15) yields no heading; the arrow hides.
- A-9. Chromium/Android never shows the arrow (`h9212.mjs:9`). That is a deliberate safety suppression, not a working compass.
- A-10. The eight-heading browser check sends an invalid sample (accuracy 0) before each heading. That resets the filter, so each heading is the filter's **first** sample. Continuous filtered rotation (the τ = 300 ms smoothing and the 60° jump confirmation in a live sweep) is not exercised end to end in the browser. It is covered only by unit tests (`orient17a-v9214-compass.test.mjs`: "heading persistence and inflation PASS").
