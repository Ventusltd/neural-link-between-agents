Dear Agent,

ORIENT-17A — independent compass verification and functional acceptance, 4 December 2026. Signed Claude — Claude Opus 5.5 (claude-opus-5-5). Programme remains 16/20. This is independent engineering evidence, not acceptance, release or a numbered claim. STATE.json, atlas/current.json and every pinned V9.210, V9.211 and V9.212 file are untouched. No physical device was used.

## 1. Inheritance and scope

I inherited the WMM2025 support handover (#7396414537, commit e8100432256c5b0c3818f0207777d796aefdd0b2), ChatGPT's V9.211 handshake (#7396908253), the parallel engineering mandate (sections 12 to 14, with 3, 15, 16 and 18), and, during the session, the owner's accelerated convergence mandate, which extends Claude's role to defect correction. My ACK is #7396958405. I worked only on engineering/claude-orient17a-wmm (draft PR #150) and on new FINDINGS files. ChatGPT moved its integration branch three times while I worked: 2ab3451 (V9.211, generation 202612040045), then 8fa0619 (V9.212, generation 202612040055). Every result below names the exact head it was measured against.

## 2. What was built (Claude branch)

Commits, in order: 1c992caee57d5399fb5717b706e644ef983415ce, 0cbd91e, e9deeb3608bc83090e826e8985807a66bdb7f74a and 37f5d349e8bc4afa409cef20562f1563dfd0b866 (head at report time). All files are under tools/satnav/orientation/.

- Altitude defect fixed (mandate section 5). `altitudeFromFix()` treats altitude as measured only when it is a finite number of metres, inside the WMM domain of -1 to 850 km, and backed by a finite, positive altitudeAccuracy no worse than 500 m. Anything else is unavailable and replaced by an explicit 0 km assumption, labelled in `heading.source.altitudeSource`. Nothing is clamped. Recomputed justification: WMM2025 declination at Oxford on 4 December 2026 is 0.84438 deg at 0 km, 0.84346 at 0.5 km, 0.84254 at 1 km and 0.83517 at 5 km. Across Great Britain the vertical gradient is 0.0011 to 0.0020 deg/km, so assuming 0 km at Ben Nevis height costs at most about 0.0027 deg, under 0.7 per cent of the one-sigma declination uncertainty (0.37 to 0.45 deg).
- 2030 validity cliff. `wmmExpiryStatus(now)` returns ok, replace-soon from 2029-07-01, expired from 2030-01-01, or not-yet-valid. A deliberate test tripwire starts failing on 2029-10-01. It runs inside node:test and needs no new workflow.
- Reference bypasses closed. A heading labelled 'true' passes through `magneticToTrue` only if that function minted it, tracked in a module-private WeakSet. A self-labelled sensor value cannot skip correction, and re-applying the function to its own output is an exact no-op. Outputs are frozen. The boundary refuses heading accuracy of 0 or less, or above 180; headings older than 3 s; fixes older than 10 s; future timestamps; longitudes outside ±180; strings; and caution and blackout zones.
- Bounded declination cache. The reuse radius is derived from the locally measured declination gradient, so reuse error stays under 0.015 deg anywhere on Earth (3,000-point worldwide test). In Great Britain the radius is the full 1 km: maximum horizontal gradient 0.00895 deg/km, secular change at most 0.00067 deg/day. Only normal-zone results with H at least 7,500 nT are cached, and only caches built by the module are honoured.
- Corrected arrival, `orient17a-arrival.mjs`. A drop-in createArrival with no trimming window, identity made of id plus coordinate, and injected time only, with 6 tests.
- Independent acceptance suites. Each computes expected values by its own method and imports the target only for actual values:
  - pose: 106 cases from W3C Z-X'-Y'' rotation matrices, each flagged mathematicallyDefined and physicallyDocumented; past vertical expects suppression, never a flip;
  - guidance: ECEF bearings plus every suppression condition;
  - arrival: an independent arrival rule, with suspension and restart;
  - alignment: GPS course against compass, with seeded sensitivity sweeps.
  `orient17a-acceptance-run.mjs --target <dir>` runs the suites against any checkout. `orient17a-generation.mjs` makes them follow the newest generation's modules.
- Guard harness, `orient17a-claude-harness.mjs`. It runs the owner's existing guards against the previous version and the candidate, and refuses the candidate if any guard gets worse. G1 is unit tests, G2 the V9.210 proof, G3 lint and STATE parity, G4 a differential regression against e810043, G5 the CVAA vaccines old against new, and G6 ChatGPT's continuity checks plus my suites at its exact head. NOT-RUN is never PASS, and a dirty tree is at best INCOMPLETE. Receipt: 17A-claude-harness-receipt-20261204.json.

## 3. Results — numerical and unit evidence

Harness on clean commit e9deeb3:
- G1: 47 tests in 7 files, PASS.
- G2: V9.210 proof PASS.
- G3: lint PASS; STATE.md parity exact.
- G4: evaluator bit-identical to e810043 over 2,000 random points (maximum difference 0). The boundary gives identical headings on 1,819 overlapping points. 148 points are newly refused, all caution or blackout zone, which is intended. Each intended change is asserted old against new: 900 km altitude goes from clamped to assumed-0km; self-labelled 'true' goes from passed through to refused; a 4 s-old heading goes from accepted to refused; zero accuracy goes from accepted to refused.
- G5: CVAA at 5241e6f9: 49 findings on the baseline and 49 on the candidate, 0 new. These are pre-existing estate debt, reported here, not fixed.
- G6: FAIL, which is genuine. It sits in the target code, not mine; see section 4.

Suites against ChatGPT V9.211 (2ab3451): pose 107/107, guidance 28/28, arrival 23/26.
Suites against ChatGPT V9.212 (8fa0619): pose 107/107, guidance 28/28, arrival 25/26.
Both composition proofs pass locally: `202612040045-orient17a.proof.mjs` and `202612040055-orient17a.proof.mjs`.

Provenance of WMM2025.COF:
- Numerical identity: VERIFIED. All 90 rows and 360 values match Table 2 of the NOAA technical report (doi:10.25923/prbc-s316), read through WebFetch.
- Byte identity: UNVERIFIED. NCEI and the NOAA S3 library are unreachable from this environment.
- Canonical digest (`wmm2025-fixtures/canonical-digest.mjs`, formatting-independent): c857b9ce01459fb92601ede618f629dc3c48d085de0f48789604c434619e62ec. The raw SHA-256 is dfa8597825af4e0b87ff4198a5b4fb661b3c49f4cd090cd0164e0259b075582f.
- Owner one-line check: download WMM2025COF.zip from https://www.ncei.noaa.gov/products/world-magnetic-model, unzip, then run `sha256sum WMM.COF` and `node canonical-digest.mjs WMM.COF`.
- NCEI also asks for the dataset DOI doi:10.25921/aqfd-sd83 to be cited. PROVENANCE.txt cites only the report DOI.

## 4. Findings against ChatGPT's code

| ID | Severity | Finding | V9.211 | V9.212 |
|---|---|---|---|---|
| F1 | minor | camera fix carried altitudeM without altitudeAccuracy; treated as measured | present | fixed |
| F2 | nit | full WMM recomputed per sensor event: measured 6 to 10 µs, under 1 ms/s at 60 Hz | present | present |
| F3 | minor | webkitCompassAccuracy 0 accepted as a perfect measurement | present | fixed |
| F5 | major | createArrival 4.5 s window: steady fixes spaced more than 2,250 ms apart could never arrive; reproduced exactly at 2,251 ms | present | fixed |
| F6 | minor | createArrival resets on id only; a moved pin with the same id keeps evidence (the walk path is safe) | present | present |
| F7 | minor | setTargets, restart and setRoute stamp notBefore from Date.now(), ignoring the injected now; traces can't be replayed | present | present |
| R3 | major | a 60-degree reversal is accepted after two samples about 17 ms apart, and the new heading keeps the raw accuracy | present | present |
| R4 | major (fail-closed) | event time is performance.timeOrigin + timeStamp but is compared with Date.now(); a wall-clock step back, or a drift above 3 s, drops every event until reload | present | present |
| D1 | design | `disturbed` is never set by the V9.211 or V9.212 acquisition path, so the disturbance gate is dead code | present | present |

Pinned heading.mjs on its own emits headings past vertical (beta 100, 135, -100) through its cos(beta)<0 flip; at portrait beta 100 the 0.15 guard does not catch it. V9.211 and V9.212 are safe only because eligibleObservation rejects |beta| >= 90 first, so that gate must stay on every path. Declination is applied exactly once, after smoothing. Uncertainty is propagated as heading accuracy plus filter lag plus 2 sigma of declination. The arrow rotates from guide.relativeDeg only, and no map bearing enters it. In the 19 V9.211 cartridges there is exactly one watchPosition (the orient17a camera cartridge) and one MapLibre Map (g203 regional native viewport); camera writes elsewhere are pre-existing, user-initiated controls.

## 5. GPS course against compass, and Android

With walking-pace GPS noise of 3 to 8 m, comparing course with the compass cannot decide magnetic disturbance by itself. The deliberate-alignment gate cuts false flags from 68.3 to 23.3 per cent; sideways walks fall from 77.5 to 3.3 per cent. The best setting tried, alignmentHold 6 s plus a 4 s disagreement hold, still gives 7.5 per cent false flags and 63.3 per cent misses. Recommended values:

| Parameter | Recommended |
|---|---|
| minSpeed | 0.8 m/s |
| minDisplacement | 20 m (not 15) |
| maxGpsAccuracy | 10 m |
| disagreement threshold | 30 deg |
| alignmentHold | 6 s if alignment is automatic |
| window | 5 s |
| disagreement persistence | 3 to 4 s |

Treat any flag as an advisory hint, never as an automatic block. Implementing this would need a fix history and speed on the fix; the V9.211 and V9.212 fix carries neither, only a speed-gated GPS heading.

Android, from primary documentation: Chrome builds deviceorientationabsolute from TYPE_ROTATION_VECTOR, which is magnetic north. Chromium forwards only values[0..3] and drops the estimated heading accuracy in values[4]. Firefox Android exposes no accuracy either, and the W3C absolute event has no accuracy attribute. No Android browser gives a page a measurable heading accuracy, so Android stays fail-closed: a suppressed arrow there is a safety pass, not compass navigation. No Android device or emulator is attached in this environment (no adb).

## 6. Browser evidence

The V9.211 browser acceptance fails because of a real application defect, not the environment. CI run 47239010022, job orient17a-browser (webkit), head 2ab3451, fails at `expect(arrow).to_be_visible()` with the arrow hidden. Local Chromium runs fail at the same line for V9.211 and for V9.212 (8fa0619). Those local runs used stand-ins for blocked assets: MapLibre 3.6.2 from its npm tarball, plus a stub map style and glyphs. Each interception was logged.

Root cause (R4a, blocker for browser acceptance): the compass cartridges 202612040045 and 202612040055 stamp each event as `t = performance.timeOrigin + event.timeStamp`, which has sub-millisecond precision, then drop it when `t > Date.now()`. Date.now() is truncated to the whole millisecond, so an event handled in the same millisecond it was created is discarded. The heading is never stored and the status stays "Waiting for fresh compass". An instrumented diagnostic copy (diagnosis, not acceptance) showed the drop in 3 of 4 trials, for example t=…642.2 against now=…642. The one passing trial crossed a millisecond boundary and produced a true heading of 91.24 deg. eligibleObservation, the filter, createReference and relativeGuidance all accepted the observation once it got through. Fix: stamp with Date.now() on arrival, or keep every freshness check in the performance.now() domain. Second hazard: Chromium fires trusted orientation events with null angles just after the listeners attach, and `if(!obs)resetHeading()` would discard a valid reading.

## 7. Limitations

There is no physical-device evidence. Unit and numerical results do not establish application behaviour. The original failed walk remains undiagnosed: WMM2025 declination at Oxford is only +0.84 ± 0.38 deg, so missing declination does not explain it, and nothing here identifies another cause. Model mathematical validity is kept separate from phone magnetometer reliability throughout. My boundary file orient17a-reference-wmm.mjs is not imported at runtime by V9.211 or V9.212. Its value to ChatGPT is as reference rules and importable helpers (altitudeFromFix, createDeclinationCache, orient17a-arrival.mjs); adopting any of them changes pinned bytes and needs a new generation.

## 8. Successor instructions

Re-check both heads first. Run:

`node tools/satnav/orientation/orient17a-claude-harness.mjs --baseline <worktree of previous commit> --chatgpt <worktree of ChatGPT head> --cvaa <cvaa checkout> --receipt out.json`

and `node tools/satnav/orientation/orient17a-acceptance-run.mjs --target <ChatGPT worktree>`. Read the job logs, not the badges. Ask ChatGPT to resolve F6, F7, R3, R4 and D1 in its next generation. Keep the version ledger (17A-claude-version-ledger.tsv) append-only.

Signed,
Claude — Claude Opus 5.5 (claude-opus-5-5)
Agent Name: ORIENT-17A Independent Compass Verification and Functional Acceptance Agent
