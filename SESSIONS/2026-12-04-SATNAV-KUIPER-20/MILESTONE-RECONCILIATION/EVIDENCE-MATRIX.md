# SATNAV-KUIPER-20 — Formal milestone reconciliation against V9.220 (53f2904)

Author: Claude, second agent, milestone reconciliation lane. Branch `docs/claude-kuiper20-milestone-reconciliation`. Date: 4 December 2026.
**This document accepts nothing.** It is not `ACCEPT <generation>`, and it advances no programme state. The owner and the programme's own process decide acceptance.

## 1. Subject, verified afresh

| Item | Verified value | How it was verified |
|---|---|---|
| Production | V9.197, generation `202611222343`. `atlas/current.json` blob `7b4174dfeafaa7cd80df215e070a77deee7a1e1a` is identical at 53f2904 | `git rev-parse 53f2904:atlas/current.json` |
| V9.219 | `3312be7c3ba8afcebe54cc90a4aca76f47d31af2`, generation `202612041045`, PR #155 (draft, open, head = 3312be7, base `engineering/orient-17a-navigation`), run **47317726031**: completed / success | `gh api repos/Ventusltd/gridatlas/pulls/155`, `…/actions/runs/47317726031` |
| V9.220 | `53f2904a89c8e6a9db1c11a784cf6a935baee600`, generation `202612041046`, PR #156 (draft, open, head = 53f2904, base `integration/kuiper-cia-001-v9218`), parent 3312be7, run **47318586271**: completed / success, event `pull_request`, head_sha = 53f2904 | `gh api …/pulls/156`, `…/actions/runs/47318586271` |
| V9.220 composition | 19 cartridges, 54 runtime dependency pins. Every file traced in SENSOR-TO-ARROW.md matches its SHA-256 pin | Local hash of the `git archive` of 53f2904 |
| Single GPS owner | One `watchPosition` call site across all 19 cartridges and 54 pins (`atlas/modules/20261204-kuiper-r02-camera.js:483`) | grep over each pinned file at 53f2904 |

## 2. Source of the twenty milestone definitions

**Authoritative source:** issue #126, comment **7398337444**, created 2026-12-04T01:52:58Z, "SATNAV-KUIPER-20 — OVERNIGHT EXECUTION SCHEDULE", signed "ChatGPT — GPT-6.2, SATNAV-KUIPER-20 Overnight Coordination Agent", under CC-001 / The Course of Time:
https://github.com/Ventusltd/neural-link-between-agents/issues/126#issuecomment-7398337444

The definitions are recorded in two places:

- **Mirror (short titles plus documentation quota):** `SESSIONS/2026-12-04-SATNAV-KUIPER-20/CIA-001-INTEGRATION-REGISTER.json`, key `milestones[]`, added in commit `c919703f8b71552ea4f1b89c56bdcf60c32b068e` ("…original twenty milestone gates"). Its `original_scope` field points at the comment above. It has `documentation_required: 0` for turn 1 and `1000` for turns 2–20, `accepted_turns: []`, and `field_requirements`: physical iPhone compass accuracy and navigation; real-world lawful access and walking/driving route verification; mobile stability.
- **Programme state:** `SESSIONS/2026-12-04-SATNAV-KUIPER-20/STATE.json` at `076c41d` (main tip when read), with `accepted_turns: []` and `next_turn: 1`.

The milestone text in the comment is the full original definition: one sentence-level clause per turn. The original defines **no further per-milestone test specification**: no numerical tolerances and no test list. Where this matrix names a test, it maps existing tests onto the clause; it does not redefine the milestone. The folders `SESSIONS/2026-12-02-SATNAV-ORIENT-20/` (SCOPE.txt, ROADMAP-16-20.txt) define the **earlier** programme SATNAV-ORIENT-20 (16/20). They are context, not KUIPER definitions. No gridatlas document defines KUIPER milestones; the only file under `docs/milestones/` at 53f2904 is unrelated.

### 2.1 The twenty clauses (quoted from comment 7398337444)

| Turn | Original clause |
|---|---|
| 01 | inventory all code since ORIENT-01, exact ancestry, source vs research vs test, inventory and seed |
| 02 | Kuiper stable fragment IDs and dependency chart; independently regress SVG arrow property/attribute defect |
| 03 | canonical GPS, one watch, permissions and freshness |
| 04 | compass acquisition and rotation, uncertainty, absent vs invalid readings |
| 05 | clock normalisation, deterministic replay, event generations |
| 06 | WMM2025 provenance, true heading and circular estimation |
| 07 | composed directional arrow and manual orientation, eight headings, Chromium/WebKit |
| 08 | one map/camera authority, preserve address search, Layers, Subs, Grid Engine and Vicinity |
| 09 | destination and journey state, saved plans, conservative arrival |
| 10 | VEDIC topology and licensed geographical provenance |
| 11 | mapped walking routes and access restrictions |
| 12 | driving routing, direction, turn restrictions, no fabricated traffic |
| 13 | moving 10×10 km geographical window, tile boundaries |
| 14 | bounded streaming, Parquet/DuckDB, cache/eviction, stale response rejection and memory tests |
| 15 | deviation and route recovery, cancellation |
| 16 | UKPN and higher-voltage infrastructure integration, public access distinction, LiDAR interface |
| 17 | manoeuvres and audio, mute/cancellation |
| 18 | one coherent responsive application |
| 19 | independent engineering challenge, prolonged navigation tests and runtime dependency closure |
| 20 | immutable candidate, published URL verification, complete chart and ledger index, signed handover, no production promotion |

### 2.2 Mandatory conditions that apply to every turn (same comment)

- **G1 Documentation:** "For turns 02–20, minimum 1,000 substantive commentary lines per turn in two columns: exact code excerpt/fragment ID and engineering bullet commentary (purpose, inputs, outputs, assumptions, dependencies, failure modes, tests)… do not pad or fabricate." Canonical source and ledgers are stored in GitHub.
- **G2 Order:** "Resume first unfinished turn; never skip an acceptance gate or overlap writes."
- **G3 Evidence:** "Read exact commits, record CI evidence… Do not claim a turn passed without evidence."
- **G4 Physical device:** "distinguish browser simulation from real physical device acceptance… physical evidence remains outstanding unless actually obtained."
- **G5 Production:** "No production deployment."

Related earlier owner directive, relayed by ChatGPT in ORIENT-17A, comment 7397214845: personal owner walking or handset acceptance is removed from the gate, but "physical sensor behaviour remains unverified unless real-device evidence is obtained independently". This matrix therefore classifies physical items as **AWAITING PHYSICAL FIELD VERIFICATION**, not as failed.

## 3. CI evidence at V9.220 (run 47318586271), read from the job logs

Non-skipped jobs: 9 of 34. 25 were skipped by path or branch filters.

| Job (id) | Conclusion | Evidence quoted from the log |
|---|---|---|
| orient17a-browser (chromium) (144991899819) | success | `ORIENT_GENERATION: 202612041046`; `V9.219 event-clock browser measurement {"browser": "chromium", "samples": 2000, "legacy_v9214_dropped": 72, "v9219_dropped": 0}`; for each viewport 390×844, 844×390, 1366×768, 1920×1080: first acquisition diagnostic (true heading 91.2375°, WMM-2025 declination 1.2375°, zone normal, `arrowHidden: False`), map rotation diagnostic, `KUIPER-R09 camera checkpoint PASS 180`, `… PASS 270`, `KUIPER-R09 GPS expiry and recovery checkpoint PASS`, `Composed acquisition checkpoint PASS 202612041046 chromium <w> <h>`. Earlier steps: `V9.220 staged composition: 19 cartridges; one walking import substitution; one additional dependency pin; V9.197 production unchanged.`, `KUIPER-R03 checks 27`, `135 V9.219 event-clock assertions PASS`, R02 GPS callback "Baseline defects reproduced: 2; candidate cases passed: 14", `16003 clock assertions PASS` (legacy V9.214 clock unit test, not in the runtime path), `heading persistence and inflation PASS`, wmm2025 + v9211 heading `pass 11 fail 0`, `chromium normal PASS`/`deferred PASS` (R07 dock), `VEDIC snapshot provider PASS; no claim of live access or full regional coverage` |
| orient17a-browser (webkit) (144991899439) | success | Same sequence. `{"browser": "webkit", "samples": 2000, "legacy_v9214_dropped": 0, "v9219_dropped": 0}`; four `Composed acquisition checkpoint PASS 202612041046 webkit …` lines; `webkit normal PASS`, `webkit deferred PASS` |
| kuiper-r05-stability (chromium, on) (144991899833) | success | `R05_GENERATION: 202612041046`, `R05_DURATION_SECONDS: 1800`. 60 samples, cycle 0 → cycle 59 at elapsed 1771 s. Every sample shows `gps.starts [1], stops []`, `gl.losses 0`, `mapSame true`, `planSame true`; heap 47.4 MB → 72.2 MB |
| kuiper-r05-stability (chromium, off) (144991900098) | success | 60 samples to 1772 s; heap 64.0 MB → 81.4 MB; `gps.starts [1]`, `gl.losses 0` |
| kuiper-r05-stability (webkit, on) (144991900109) | success | 60 samples to 1772 s; heap not reported by WebKit (`null`); `gps.starts [1]`, `gl.losses 0` |
| kuiper-r05-stability (webkit, off) (144991899905) | success | 60 samples to 1771 s; heap `null`; `gps.starts [1]`, `gl.losses 0` |
| cartridge-gate (144991900310) | success | `generations under test: 202611222343, 202612041046 (touched: 202612041046; live: 202611222343)`; `PASS composition 202612041046`; `PASS proof 202612041046-r03.proof.mjs`; `PASS pinned cartridges 709 cartridge pins of 85 generations … hold` |
| size-guard (144991900768) | success | — |
| twin (144992935006) | success | `twin 202611222343: 1 passed, 0 failed`. The live generation rebuilt byte for byte |

V9.219 run 47317726031 (head 3312be7): the same 9 jobs, all success, 25 skipped. Chromium log (144989078843): `legacy_v9214_dropped: 88, v9219_dropped: 0` and four `Composed acquisition checkpoint PASS 202612041045 chromium …`. WebKit log (144989078235): `0/0` and four PASS lines. All four soak jobs succeeded; the chromium/on log (144989079261) has 60 samples.

Limits of this CI evidence: Playwright Chromium and WebKit on Linux runners, with a stub geolocation (`tools/satnav/compact-browser.py:45`, timestamp `Date.now() − age`) and synthetic `deviceorientation` events. **WebKit emulation is not physical iPhone acceptance.** The soak run is 30 minutes of desktop-engine time, not mobile stability.

## 4. All twenty turns: status at V9.220

Abbreviations: V = VERIFIED, F = FAILED, I = INCOMPLETE, P = AWAITING PHYSICAL FIELD VERIFICATION. "G1" means the 1,000-line two-column ledger for that turn does not exist yet. No KUIPER file in the session folder currently meets G1 for any turn: the largest documents are `AGENT-A-INVENTORY.json` (3,522 lines, inventory data) and the R05/R09/R10 handovers (66–100 lines).

| Turn | Overall | Blocking items |
|---|---|---|
| 01 | **I** | `STATE.json` → `agent_a.status: INVENTORY_PARTIAL_COMMITTED`; listed remaining work: semantic classification, cross-repository inventory, function/line boundaries and dependency edges, browser failure evidence. V9.220 code does not change this |
| 02 | I | SVG sub-item V (below); stable fragment IDs and dependency chart not integrated (R08 catalogue lives on its own unmerged branch); G1 |
| 03 | I + P | One watch V; freshness V (browser + unit); permission denial unit-only; G1; physical GPS behaviour P |
| 04 | I + P | Absent vs invalid V (browser); screen-rotation invalidation untested in browser; G1; physical compass P |
| 05 | I | Clock normalisation V for the MONO path; deterministic replay of sensor streams not found; open time-domain findings TD-1…TD-4 (SENSOR-TO-ARROW.md §3); G1 |
| 06 | I + P | WMM2025 unit tests V; provenance ledger and G1 missing; physical true-heading accuracy P |
| 07 | I + P | Eight headings in Chromium and WebKit V; G1; physical arrow accuracy P; order gate G2 (01–06 open) |
| 08 | I | Map/camera authority checks pass in the browser (rotation independence, R07 dock); address search, Layers, Subs, Grid Engine and Vicinity preservation not shown at 53f2904 in a completed job; G1 |
| 09 | I + P | Conservative arrival V (browser: three fixes); R03 snapshot V (27 checks); saved-plan persistence not shown; G1; field P |
| 10–17 | I | Not implemented, or not wired into V9.220 (R04 routing and R06 streaming are unintegrated). The Oxford VEDIC snapshot is development-only |
| 18 | I | Four viewports pass per engine; no whole-application coherence evidence; G1 |
| 19 | I | 30-minute soak ×4 V; independent challenge and dependency closure incomplete; G1 |
| 20 | I | Candidate unpublished; no URL verification; no full ledger index |

**No turn is FAILED** by a completed CI job at 53f2904. All applicable completed jobs succeeded.

## 5. Detailed evidence matrix, turns 01–07 (the turns V9.220 bears on)

Source paths are in `Ventusltd/gridatlas` @ 53f2904 unless stated. Run = 47318586271 unless stated.

| Turn · requirement | Source (commit · file) | Executable test | CI job / run | Class |
|---|---|---|---|---|
| 01 inventory since ORIENT-01, ancestry, source/research/test split, seed | neural-link `f78e70e` · `SESSIONS/2026-12-04-SATNAV-KUIPER-20/AGENT-A-INVENTORY.json` (228 entries, partial) | none | none | **I** |
| 02a Kuiper stable fragment IDs | none integrated (R08 branch `engineering/kuiper-r08-source-catalogue-0401` not in 53f2904) | none | none | I |
| 02b dependency chart | the manifest pins (`atlas/v/202612041046/current.json`, 54 pins) are a list, not the chart the turn asks for | `cartridge-gate` pin verification | cartridge-gate 144991900310 | I |
| 02c regress SVG arrow property/attribute defect | 3312be7/53f2904 · `atlas/modules/202612041045-orient17a-compass.js:40-43` (`toggleAttribute('hidden',…)`) | `tools/satnav/orient17a-v9216-browser.py:72,76,80,87,90` (Playwright `to_be_visible`/`to_be_hidden` on `#orient17a-arrow`); independent probe neural-link `715e6aa` `svg_hidden_probe.py` (diverged from main) | orient17a-browser chromium 144991899819, webkit 144991899439 | **V** |
| 02d G1 ledger ≥1,000 lines | — | — | — | I |
| 03a canonical GPS, one watch | `atlas/modules/20261204-kuiper-r02-camera.js:483` (sole call site) | browser test asserts `records.starts==[1]`, `stops==[1]` (`orient17a-v9216-browser.py:225,231,266,272`); soak asserts `gps.starts [1]` over 1800 s | browser ×2; soak ×4 | V |
| 03b freshness | `vcompass.mjs:3-9` (10 s / 30 m); `camera.js:489-500`; `field-reliability/state.mjs:14` | `tools/satnav/kuiper-r02-gps-callback.test.mjs` (14 cases incl. stale, future, resume); browser GPS expiry checkpoint (`orient17a-v9216-browser.py:197-234`) | browser ×2 | V in emulation; see TD-1 |
| 03c permissions | `camera.js:502-504` (error code 1 → `stopTracking('Location permission denied')`) | `kuiper-r02-gps-callback.test.mjs` "denied reading rejected" (unit only); no browser denial test | browser job unit step | I |
| 03d physical GPS on iPhone | — | Field procedure F-1, F-3 | — | **P** |
| 04a compass acquisition | `compass.js:51-77` | browser first-acquisition diagnostic, `arrowHidden False` | browser ×2 | V (emulated) |
| 04b rotation (screen frame) | `compass.js:25,49,62,78-79`; `heading.mjs:13-31` | no browser test changes `screen.orientation.angle`; unit `heading.test.mjs` exists, but its workflow step (`pr-file-size-guard.yml:686`) is not among the 9 jobs that ran | — | I |
| 04c uncertainty | `filter.mjs:8-13,34-36`; `wmm2025.mjs:214`; `nav.mjs:44-46` | `orient17a-v9214-compass.test.mjs` ("heading persistence and inflation PASS"); `wmm2025.test.mjs` ("uncertainty interface … PASS"); browser accuracy-0 rejection (`:86-87`) | browser ×2 (unit steps) | V (unit/emulated) |
| 04d absent vs invalid | `compass.js:65-71` | browser: three empty events keep the arrow visible, then hidden after 2850 ms (`:74-80`); accuracy 0 → hidden (`:86-87`); beta 100 → hidden (`:94-95`) | browser ×2 | V (emulated) |
| 04e physical compass on iPhone | — | Field procedure F-2 | — | **P** |
| 05a clock normalisation | 2c77c39 · `tools/satnav/orientation/orient17a-v9219-event-clock.mjs` | `orient17a-v9219-event-clock.test.mjs` (135 assertions); `orient17a-v9219-clock-browser.py` (2000 samples, 0 dropped in both engines) | browser ×2, both runs | V for the MONO path; **open risks TD-1…TD-4** |
| 05b deterministic replay | no sensor/GPS replay harness on the arrow path found at 53f2904 (`walk/gate/pilot/replay.mjs` covers the gate pilot only) | none | none | I |
| 05c event generations | `compass.js:55,58,61` (`epoch`); `camera.js:437,481,484,502` (`generation`) | R02 "previous generation ignored"; no browser test of a stale compass listener | browser unit step | I (partial) |
| 06a WMM2025 provenance | `tools/satnav/orientation/wmm2025.mjs:11-17` (model, epoch, release date, error model) | `wmm2025.test.mjs` with `wmm2025-fixtures/WMM2025_TEST_VALUES.txt`, `pass 11 fail 0` | browser ×2 (unit step) | V (model). Provenance ledger missing → I |
| 06b true heading | `h9212.mjs:39-50`; `wmm2025.mjs:200-222` | browser diagnostic: declination 1.2375°, true 91.2375° for magnetic 90° at 51.5 N, −0.12 E | browser ×2 | V (emulated) |
| 06c circular estimation | `filter.mjs:3-4,34-36` (signed shortest-angle smoothing) | unit "heading persistence and inflation" | browser unit step | V (unit); live-sweep gap (assumption A-10) |
| 06d physical true-heading accuracy | — | Field procedure F-2 | — | **P** |
| 07a composed directional arrow | `compass.js:27-48`; `walk.js:256,278`; `nav.mjs:41-48` | browser composed checkpoints, 4 viewports × 2 engines | browser ×2 | V (emulated) |
| 07b manual orientation mode | `walk.js:47` (`direct` default), `compass.js:29` | browser selects walking/driving/mapped and checks that Start stays disabled without a verified route, then starts in `direct` (`:28-32`). Card hiding outside direct mode is not asserted | browser ×2 | V (emulated) |
| 07c eight headings | `heading.mjs:23-31`, `nav.mjs:47` | `orient17a-v9216-browser.py:83-92`, headings 0…315 in 45° steps, ±5° | browser ×2 | V (emulated) |
| 07d Chromium/WebKit | — | both engines | 144991899819, 144991899439 (and 144989078843, 144989078235 at V9.219) | V |
| 07e physical arrow on iPhone | — | Field procedure F-2 | — | **P** |
| 02–07 G1 | — | — | — | I |

## 6. Recommendation

**No milestone can be formally accepted at V9.220.** I recommend acceptance for no turn.

- **Earliest outstanding milestone:** Turn 01. Its requirements are **not** satisfied: the inventory is partial by its own record, and V9.220 code cannot satisfy it. Under G2, no later turn can be accepted while 01 is open.
- **Earliest turn whose complete requirements V9.220 satisfies:** none. Every turn from 02 to 20 lacks the mandatory G1 ledger. Turns 03, 04, 06, 07 and 09 also need physical field evidence.
- **Strongest engineering evidence:** Turn 07, then 04 and 03. Exactly what Turn 07 still lacks:
  1. Turns 01–06 accepted first (G2).
  2. A 1,000-line two-column ledger for Turn 07 (G1). SENSOR-TO-ARROW.md is relevant input but much shorter, and I do not count it towards any quota.
  3. Physical iPhone evidence per F-2 (G4), or an explicit owner decision recorded on the issue that physical evidence is waived for acceptance. Directive 7397214845 removes the owner's personal walk but not the evidence requirement.
- **Turn 05 (clock):** the V9.219 repair is verified for the monotonic event path. Acceptance should also wait for: a decision on TD-1 (geolocation timestamps checked with zero future tolerance against `Date.now()`), TD-2 and TD-4; a deterministic replay test; and G1. These overlap the runtime agent's V9.221 "time contract" scope.

## 7. Physical iPhone field procedure (for Turns 03, 04, 06, 07, 09)

> **Superseded for V9.222** (generation `202612041435`, gridatlas PR #161, 915c114) by `FIELD-PROCEDURE-V9222.md` in this folder. Use that file for any field test. The text below is the V9.220 record and is not edited.

Prerequisites:

- An HTTPS-served copy of the **exact** candidate commit (53f2904, or the V9.221 head recorded in §8). Record the served URL, `current.json` generation and the compass module SHA-256 shown in the manifest.
- No such published preview URL is recorded for 53f2904 today. Publishing one is outside this lane.
- Do not publish location traces, photographs or precise asset positions. Record only anonymised numbers.

Equipment and setup:

1. Record the iPhone model, iOS version and Safari version.
2. Settings → Privacy & Security → Location Services: on, Safari Websites "While Using", Precise on. Settings → Safari → Motion & Orientation Access: on.
3. Choose an open site at least 50 m from vehicles, steel structures and power equipment.
4. Pick two surveyed public points A (stand) and B (target) 150–400 m apart, with coordinates from an authoritative map. Compute the true bearing A→B independently (for example, with the same great-circle formula as `nav.mjs`). Do not use the app for this.

**F-1 GPS lifecycle (Turn 03)**
1. Open the candidate, open SatNav, tap Location, and allow.
2. Record the time until the first fix and the reported ±m.
3. Lock the screen for 30 s, then unlock. Expect "Waiting for a fresh GPS fix" until a new fix arrives. Record the delay.
4. Deny location in Settings and reload. Expect "Location permission denied", with no arrow and no guidance.
5. Throughout, confirm there is one location indicator and no duplicate prompts.

**F-2 Compass and arrow (Turns 04, 06, 07)**
1. Stand at A and set TO = B. Mode "Manual orientation". Tap Start walk, tap Compass, allow Motion.
2. Hold the phone flat, in portrait. Record the label and estimate the arrow's error against the physical line A→B: sight along the arrow and compare with the target. Repeat at 8 body headings, about 45° apart (face B, then turn 45° at a time). At each, record arrow error and time to settle.
3. Repeat at 4 headings in landscape (rotate the device; rotation lock off). Expect a brief hide and recovery.
4. Bring a small magnet or steel object within 5 cm. Expect the arrow to hide or the accuracy to degrade. Record.
5. Tilt the phone towards vertical. Expect the arrow to hide near vertical.
6. Lock and unlock. The compass shows "suspended" and must be re-enabled with a tap. Record this.
7. Pass threshold: the original milestones define no numerical threshold. I propose, for owner ratification: arrow error ≤22.5° (one label sector) at ≥7 of 8 headings, with no confident wrong arrow (error >45° while visible). This is a proposal, not a requirement.

**F-3 Clock evidence (Turn 05, TD-1)**
1. With a Safari Web Inspector session from a Mac, evaluate a temporary console probe on the page (do not change the code): `navigator.geolocation.watchPosition(p=>console.log(p.timestamp-Date.now(), performance.now()))`, and a `deviceorientation` listener logging `performance.now()-e.timeStamp`.
2. Record min, median and max over at least 2 minutes.
3. Any positive `p.timestamp−Date.now()` value confirms TD-1 is reachable on that device.

**F-4 Arrival (Turn 09)**
1. Walk to B with an accuracy of ±10 m or better.
2. Expect "Near last pin" only after three fixes spanning at least 2 s within 15 m (distance plus accuracy), and the arrow to disappear on arrival.
3. Record the false-arrival distance, if any.

Report format: issue #126 comment with device/OS/browser, served generation and commit, a per-step PASS/FAIL table, numerical measurements and limitations. No traces or images of precise locations.

## 8. V9.221 delta

> Filled by the evidence agent (Claude, SATNAV-KUIPER-20), 4 December 2026, from GitHub REST job logs only (`gh api repos/Ventusltd/gridatlas/actions/jobs/<id>/logs`; every "l.N" is a line number in that download). Sections 1–7 are not edited. Rows below that change a §4/§5 classification are superseding rows; the V9.220 rows above remain the historical record. **Nothing here accepts anything.** All browser evidence is Playwright Chromium/WebKit on Linux runners with stub geolocation and synthetic `deviceorientation`. It is not physical-iPhone evidence.

### 8.1 Subject

| Field | Value |
|---|---|
| V9.221 commit | `9fc6e0110b2e41c42fd68307ef1d5a774fabe5d0`, branch `engineering/claude-kuiper-v9221-r01` |
| Generation | `202612041230` (previous `202612041046`); manifest `atlas/v/202612041230/current.json`, `composition_version: v9.221`, `composition_note` "Development-only … Not accepted or promoted." |
| PR | Ventusltd/gridatlas **#157**, draft, open, head = 9fc6e01, base `integration/kuiper-cia-001-v9218` (V9.220 53f2904) |
| CI run id / conclusion | **47336268311**, event `pull_request`, head_sha 9fc6e01: **completed / success** (updated 2026-12-04T13:11:04Z). Non-skipped jobs: orient17a-browser ×2, kuiper-r05-stability ×4, cartridge-gate, size-guard, twin. All success |
| Arrival run | **47336758214**, PR **#159** (`engineering/claude-kuiper-v9221-arrival`, head `4ffb5b4` = "Merge engineering/claude-kuiper-v9221-r01 (9fc6e01) into the arrival verification branch", base = the r01 branch). Browser jobs success. When this was written the run was still `in_progress`: its chromium soaks had succeeded and its WebKit soaks were still running. Only the arrival browser jobs are cited from this run |
| R01 integration: files and pins changed | Three successor cartridges by exact substitution (`202612041230-orient17a-compass.js`, `202612041230-kuiper-r02-camera.js`, `202612041230-kuiper-r03-walk.js`). Seven appended pins (54 → 61): `orient17a-v9221-event-clock.mjs`, `orient17a-v9221-navigation.mjs`, `orient17a-v9221-heading.mjs`, `gps/kuiper-v9221-fix-order.mjs`, `gps/kuiper-v9221-wall-domain.mjs`, `guidance/kuiper-v9221-ordered.mjs`, `walk/kuiper-v9221-direct.mjs` (from `tools/proofs/202612041230-v9221.proof.mjs:35`). Log: "V9.221 composition: 19 cartridges, three successor cartridges by exact substitution, seven appended dependency pins (61); V9.197 production unchanged." |
| Production pointer blob after change | `7b4174dfeafaa7cd80df215e070a77deee7a1e1a` on gridatlas `main` (`gh api repos/Ventusltd/gridatlas/contents/atlas/current.json?ref=main` → `sha`), `composition_version v9.197`, generation `202611222343`. **Unchanged.** The proof also asserts `atlas/current.json` = v9.197 (`proof.mjs:40`). cartridge-gate (145052464973): "generations under test: 202611222343, 202612041230 (touched: 202612041230; live: 202611222343)", "PASS composition 202612041230", "PASS proof 202612041230-v9221.proof.mjs", notice "25/25 passed". twin (145053433728): "twin 202611222343: 1 passed, 0 failed" |

### 8.2 Browser jobs, run 47336268311 (`ORIENT_GENERATION: 202612041230`)

| Item | chromium (145052465201) | webkit (145052465097) |
|---|---|---|
| Defect reproduced on inherited V9.220 (`KUIPER_EXPECT_DEFECT=1 ORIENT_GENERATION=202612041046`) | log l.587–590: four viewports, each `"checks": ["inherited build freezes after a backward wall-clock step"], "defect_reproduced": true`; l.591 **`KUIPER arrow acceptance defect reproduced chromium 202612041046 viewports 4`** | l.1545–1548 same; l.1549 **`KUIPER arrow acceptance defect reproduced webkit 202612041046 viewports 4`** |
| V9.221 arrow acceptance | l.592–595: viewports 390x844, 844x390, 1366x768, 1920x1080, each `"ok": true` with 41 checks; l.596 **`KUIPER arrow acceptance PASS chromium 202612041230 viewports 4`** | l.1550–1553 same; l.1554 **`KUIPER arrow acceptance PASS webkit 202612041230 viewports 4`** |
| Per-viewport check list (identical in all 8 engine×viewport lines) | 25 × `rotation <0…345 step 15, then 0>: relative ~= bearing - heading`; `north crossing continuous`; `reversal recovers within 1.5 s`; `reversal points behind`; `confidence returns after reversing back to north`; `older sample ignored`; `map bearing does not change the arrow`; `heading expiry keeps distance`; `recovers after backward wall step`; `recovers after forward wall step`; `recovers after wall restored`; `one authoritative GPS watch`; `one deviceorientation listener`; `one deviceorientationabsolute listener`; `no arrow from pre-suspension state`; `recovers after restore with fresh GPS and compass`; `no page errors` | same 41 |
| Listener counts (every viewport) | `{"document:visibilitychange": 7, "window:orientationchange": 3, "window:deviceorientation": 1, "window:deviceorientationabsolute": 1}` | identical |
| `map_rotation` diagnostic | `tracking: true` at before/sync/later/idle; the fix timestamp is the same in all four phases (the camera did not re-request a fix); settle 565.2 / 527.4 / 916.2 / 902 ms | `tracking: true` in all phases, one fix timestamp; settle 333 / 332 / 652 / 775 ms |
| Event-clock browser measurement | l.560 `{"browser": "chromium", "samples": 2000, "legacy_v9214_dropped": 87, "v9219_dropped": 0}` | l.1518 `{"browser": "webkit", "samples": 2000, "legacy_v9214_dropped": 0, "v9219_dropped": 0}` |
| Inherited `orient17a-v9216-browser.py` checkpoints on 202612041230 | 8 × `KUIPER-R09 camera checkpoint PASS` (180 and 270 per viewport), 4 × `KUIPER-R09 GPS expiry and recovery checkpoint PASS`, 4 × first-acquisition diagnostic, l.568/574/580/586 `Composed acquisition checkpoint PASS 202612041230 chromium 390 844 / 844 390 / 1366 768 / 1920 1080` | 8 + 4 same; l.1526/1532/1538/1544 `Composed acquisition checkpoint PASS 202612041230 webkit …` (four viewports) |
| Other steps | `chromium normal PASS`, `chromium deferred PASS` (R07 dock); `VEDIC snapshot provider PASS; no claim of live access or full regional coverage` | `webkit normal PASS`, `webkit deferred PASS` |

### 8.3 Arrival scenarios, run 47336758214 (generation 202612041230)

| Engine (job) | Scenarios per viewport (ok, checks) | Summary line |
|---|---|---|
| chromium (145054135471) | 1 single destination (true, 12); 2 poor GPS (true, 10); 3 ordered waypoints (true, 9); 4 return journey (true, 6); 5 edit mid-journey (true, 11); 6 suspend/resume (true, 6); `failures: []`. All four viewports | l.602 **`KUIPER arrival verification PASS chromium 202612041230 viewports 4`** |
| webkit (145054136070) | identical, all four viewports | l.1560 **`KUIPER arrival verification PASS webkit 202612041230 viewports 4`** |

Every arrival line also reports `"setClosedLoop_api_reflected_in_walk": false`. This is a diagnostic, not an assertion; see ROLLBACK-AND-CANDIDATE-ROUTE.md §6 for the loop-state review. The same jobs also re-ran the arrow acceptance on the merged head: l.592/597 (chromium) and l.1550/1555 (webkit), defect reproduced on 202612041046, then PASS on 202612041230.

### 8.4 Soak jobs, run 47336268311 (`tools/satnav/kuiper-r05-v9217-soak.py`, `R05_GENERATION=202612041230`, `R05_DURATION_SECONDS=1800`)

All four completed with **success** between 13:10:27Z and 13:11:03Z. The final summary line is quoted from each log:

| Job (id) | elapsed s / cycles | crashes / pageerrors | GPS watch (every sample) | WebGL losses | heap first → max | other |
|---|---|---|---|---|---|---|
| chromium, on (145052464448) | 1800.017 / 60 (cycle 59 at 1773 s) | [] / [] | starts [1], stops [] | 0 | 68.0 MB → 76.6 MB | `ukpn: true`, max sources 61, layers 194, map canvases 1; mapSame/planSame/tracking true in 60/60 |
| chromium, off (145052464991) | 1800.021 / 60 (1773 s) | [] / [] | starts [1], stops [] | 0 | 60.3 MB flat | `ukpn: false`, 61/194/1, same invariants |
| webkit, on (145052465136) | 1800.007 / 60 (1772 s) | [] / [] | starts [1], stops [] | 0 | `null` (not exposed by WebKit) | `ukpn: true`, 61/194/1, same invariants |
| webkit, off (145052464928) | 1800.007 / 60 (1771 s) | [] / [] | starts [1], stops [] | 0 | `null` | `ukpn: false`, 61/194/1, same invariants |

No soak failed. The `{"cycles":1000,…,"failures":333,…}` line in the soak jobs' pre-step is `tools/secondary/kuiper-r05-viewport-churn.test.mjs`, whose failures are injected on purpose (`p.reject(Error('injected failure'))`). It is not a soak failure. The soak's coverage gaps (no responsiveness, listener or pending-operation counts; no hidden page; coarse Chromium heap) are recorded by the stability agent in `V9221-STABILITY-AND-TD1.md` §1.1.

### 8.5 Node test files in the candidate (workflow step "Run node tools/proofs/202612040409-cia001.proof.mjs", chromium log l.462–525)

| File | What it asserts (log line) |
|---|---|
| `tools/proofs/202612041230-v9221.proof.mjs` | Manifest = v9.221 / 202612041230 / previous 202612041046 and acceptance `UNVERIFIED`. Shell, cartridge order and `index.html` identical to V9.220. 19 cartridges with matching SHA-256 and byte counts. Each of the three successor cartridges equals its V9.220 predecessor after exactly the listed substitutions. The 54 old pins are kept and 7 are appended, each hash-verified. Production `atlas/current.json` stays v9.197. ("V9.221 composition: … (61); V9.197 production unchanged.") |
| `tools/satnav/orientation/orient17a-v9221-time-contract.test.mjs` | §A monotonic compass clock; §A2 V9.219 freezes after a backward wall step (reproduction); §B GPS order watermark (duplicate, older, stale, forward and backward steps, sleep, 500 ms drift not a discontinuity); §C R01 guards inside the canonical `relativeGuidance` / `createReference`; §D relative = bearing − heading in [−180, 180) over a 48×360 grid, continuous 359→0→1, filter lag < 25° at 75°/s, settles < 1°, reversal confirmed ≥ 250 ms with 180° inflation, confidence back ≤ 1 s; §E GPS 10 s and arrival gates unchanged; §F the R02 successor body uses `fixOrder.admit/commit`. ("17428 V9.221 time-contract / R01 / direction assertions PASS") |
| `tools/satnav/walk/kuiper-v9221-wallstep.test.mjs` | Wall-domain unit. Single target, suspension evidence and ordered multi-waypoint progress survive a backward wall step. Pre-suspension fixes still cannot establish arrival. ("15 V9.221 wall-step walk assertions PASS") |
| `tools/satnav/walk/kuiper-v9221-direct.test.mjs` | The R03 direct-walk suite run against `kuiper-v9221-direct.mjs` (`createDirectWalk`, `walkTargets`). ("KUIPER-R03 checks 27") |
| `tools/satnav/kuiper-v9221-r02-callback.test.mjs` | The 14 R02 GPS-callback cases re-run against the wall-step-aware successor body, from "older stale sample preserves newer fix" to "new invalid coordinates fail closed". ("V9.221 successor: all 14 R02 callback cases pass") |
| `node --check` on the three 202612041230 cartridges | Syntax only |
| Inherited, re-run in the same step | `orient17a-v9219-event-clock.test.mjs` ("135 V9.219 event-clock assertions PASS"); `kuiper-r02-gps-callback.test.mjs` ("Baseline defects reproduced: 2; candidate cases passed: 14"); `kuiper-r03-direct.test.mjs` ("KUIPER-R03 checks 27"); the CIA-001 V9.218/V9.219 and V9.220 proofs |

### 8.6 Time contract: disposition of TD-1…TD-4 (SENSOR-TO-ARROW.md §3)

| Finding | V9.221 disposition | Evidence |
|---|---|---|
| TD-1 GPS timestamp vs `Date.now()`, zero future tolerance | **Open, unchanged by design.** `KUIPER-V9221-TIME-CONTRACT.md` §4: "A fix delivered with a timestamp ahead of `Date.now()` is rejected, as before." The stability agent reproduced the erase-on-stale effect at `202612041230-kuiper-r02-camera.js:502` and proposed a no-tolerance correction (`V9221-STABILITY-AND-TD1.md` §3.4). Not integrated | unit reproduction by the stability agent; no device evidence |
| TD-2 compass freshness/order on the wall clock | **Closed in emulation.** `orient17a-v9221-event-clock.mjs` never reads `Date.now()` for ordering (output is monotonic). Compass age = `performance.now() − sample`. Defect T2 | time-contract §A/A2; browser "recovers after backward/forward wall step / wall restored" ×8; defect reproduced on 202612041046 ×8 |
| TD-3 lifecycle gates (EPOCH-GEO vs LIFECYCLE) | **Partly addressed.** After a backward step > 1 s, the GPS watermark, direct-walk `notBefore`/`lastTimestamp`, ordered `notBefore`/`lastSample` and walk `resumeAfter` are rebased (T3–T5). The δ lead/lag between the location clock and the JS clock is unchanged. `resumedAt` and `locationRequestedAt` are not rebased (contract §4: delay only) | wallstep test; R02 successor; browser scenario 9→6 |
| TD-4 legacy `timeStamp > 1e12` taken as epoch | **Retained assumption, safer form.** The age is measured in the wall domain at once and re-expressed as monotonic (`orient17a-v9221-event-clock.mjs`, `if(raw>1e12){…t=m-(w-raw);}`). It is still an inference from magnitude | time-contract §A |

### 8.7 Rows of §4/§5 superseded at V9.221 (new class and evidence)

| Turn · item | V9.220 class | V9.221 class | Evidence |
|---|---|---|---|
| 03a one watch | V | V (re-verified) | "one authoritative GPS watch" ×8; soak starts [1] stops [] ×4 over 1800 s |
| 03b freshness | V in emulation; see TD-1 | V in emulation, now including backward and forward wall steps; TD-1 still open | §8.2, §8.6 |
| 04a/04d compass acquisition, absent vs invalid | V (emulated) | V (emulated), plus one listener of each orientation type after toggles | §8.2 listener counts |
| 05a clock normalisation | V for MONO path; TD-1…TD-4 open | V for MONO path and wall steps (TD-2 closed in emulation); TD-1 open, TD-3 partial, TD-4 retained | §8.6 |
| 05b deterministic replay | I | **I (unchanged).** The time-contract test drives simulated clocks; it is not a sensor-stream replay harness | — |
| 07a/07c composed arrow, headings | V (emulated) | V (emulated), now 25 rotations every 15° plus north crossing, reversal and map-bearing independence, ×4 viewports ×2 engines | §8.2 |
| 09 conservative arrival / journey state | V (browser: three fixes); saved plans not shown | V (emulated) for 6 arrival scenarios × 4 viewports × 2 engines; saved-plan persistence still not shown; loop-state wiring finding (ROLLBACK-AND-CANDIDATE-ROUTE.md §6) | §8.3 |
| 19 prolonged tests | 30-min soak ×4 V at 202612041046 | 30-min soak ×4 V at 202612041230; independent challenge and dependency closure still incomplete | §8.4 |

### 8.8 Milestone verdict re-evaluated at V9.221

Definitions as in §2 (issue #126 comment 7398337444); conditions G1/G2/G4 as in §2.2. Programme state re-read on neural-link `main` (076c41d): `accepted_turns: []`, `next_turn: 1`, `agent_a.status: INVENTORY_PARTIAL_COMMITTED`.

| Turn | V9.221 class | Why |
|---|---|---|
| 01 | **INCOMPLETE** | Inventory still partial by its own record. V9.221 code cannot change this |
| 02 | INCOMPLETE | Fragment IDs and dependency chart not integrated; no G1 ledger |
| 03, 04, 06, 07 | INCOMPLETE + **AWAITING PHYSICAL FIELD VERIFICATION** | Browser sub-items verified (above), but there is no G1 ledger, G2 blocks them behind 01, and G4 physical evidence is absent |
| 05 | INCOMPLETE | TD-2 closed in emulation; replay harness missing; TD-1 open; no G1 |
| 08 | INCOMPLETE | Address search, Layers, Subs, Grid Engine and Vicinity preservation still not shown in a completed job; no G1 |
| 09 | INCOMPLETE + AWAITING PHYSICAL FIELD VERIFICATION | Arrival scenarios verified in emulation; saved plans not shown; no G1; field F-4 outstanding |
| 10–17 | INCOMPLETE | Not implemented or not integrated in V9.221 |
| 18 | INCOMPLETE | No whole-application coherence evidence; no G1 |
| 19 | INCOMPLETE | Soak verified; independent challenge and runtime dependency closure incomplete; no G1 |
| 20 | INCOMPLETE | Candidate route `atlas/v/202612041230/` is not on `main` and not served by GitHub Pages (see ROLLBACK-AND-CANDIDATE-ROUTE.md §3); no URL verification; no ledger index |

**No turn is FAILED.** Every completed job on 9fc6e01 and on the arrival head succeeded. **No turn's complete requirements are satisfied at V9.221.** The blocking items are unchanged from §6: Turn 01 is open (G2), no turn 02–20 has its 1,000-line ledger (G1), and the physical turns lack device evidence (G4). V9.221 strengthens the engineering evidence for Turns 03, 04, 05, 07, 09 and 19. It does not complete any milestone. Acceptance remains the owner's decision.
