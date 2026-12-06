> Carried verbatim by VELLUM-53 at 2026-12-06T01:55Z from session-local `/tmp/vk/pilotnav/PLAN.md` (sha256 `01bc751dc3e831b5637ca5590f76b40b8c3cb7e158404337f219653d9dcae5f6`, 18845 bytes). Author: M1 SEXTANT-71, owned by M5 GANTRY-91 from v1.2. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

# PILOTNAV PLAN: Pilot + Navigation in one view, as GridAtlas development V9.224

M1 SEXTANT-71, 2026-12-05 21:32Z. Living file: M1 updates the status column as reports arrive (see the Log at the end).
Contract: /tmp/vk/pilotnav/CONTRACT.md. Base: V9.223 `202612041613` @ `08f11b2` (PR #164). The worktree is `/tmp/vk/pilotnav/wt-v9223`.
Development only:
- not accepted;
- production V9.197 (`atlas/current.json` blob `7b4174df`) is untouched;
- `STATE.md` and the homepage are untouched;
- only M5 (GANTRY-91) commits or pushes.

## A. Acceptance tests from the current GridAtlas issues (each must pass on V9.224)

| id | source | test (existing file unless marked NEW) | V9.224 requirement |
|---|---|---|---|
| A1 | #164 fix 1 / #163 D1 | `tools/satnav/gps/opus2-v9222-post-resume-admission.test.mjs`, `tools/satnav/gps/kuiper-v9222-admission.test.mjs` | a timestamp-less reading after a resume keeps the valid fix |
| A2 | #164 fix 2 / #163 D2-D4 | `tools/satnav/kuiper-v9222-loop-browser.py`, `tools/satnav/opus2-v9222-loop-authority-browser.py` | one return-to-start authority. The survey mirrors `isClosedLoop()`. Undo does not re-enable it |
| A3 | #165 | `tools/satnav/opus2-v9223-survey-message-browser.py` (from branch `engineering/claude-opus2-v9223-audit`) | **FAILS on V9.223 and PASSES on V9.224.** The stale "Return to start on" message is cleared |
| A4 | #164 fix 3 | `tools/satnav/kuiper-v9222-mobile-matrix-browser.py` at 390×844 | phone search results stack above the panel and can be tapped, now with the Pilot view open as well |
| A5 | #164 CI set | proofs `202612041613-v9223.proof.mjs` and `-preview.proof.mjs`, the V9.222 browser set, G203 offline + saved plan, `kuiper-v9221-{arrow,arrival,layer-failure}-browser.py` | all still green on V9.224. Defects are reproduced on the predecessor first, then pass on V9.224 (the #164 pattern) |
| A6 | #164 / KUIPER-R05 | four soaks of 30 minutes each (`kuiper-r05-stability` job: chromium/webkit × on/off) | no growth beyond budget; one map; at most one watch |
| A7 | #166 | `tools/satnav/kuiper-opus3-mobile-extended-soak.py` (branch `engineering/claude-opus3-v9223-stability`) at 390×844 DPR3, chromium + webkit | run the 300 s harness check on V9.224 with the Pilot flight, FAST and basemap toggles in each lap. 6000 s if CI time allows |
| A8 | #167 | the exact-head CI evidence gate | cite the actual run logs for the exact head. The inherited WebKit *emulated* offline reload error (`Page.reload: WebKit encountered an internal error`) is CLASSIFIED as inherited, with the run link. It is never suppressed, and the real-origin outage must pass |
| A9 | #162 pattern | NEW `tools/proofs/<G>-preview.proof.mjs` (copy the shape of `202612041613-preview.proof.mjs`) | a self-contained integrity proof on main + preview files; the production pointer blob asserted |
| A10 | ORIENT-10 / a80b760 | NEW `tools/pilotnav/camera-authority-browser.py` | one camera writer: a gesture cancels a flight; a flight pauses follow; follow never moves the camera during a flight; no move inside another |
| A11 | Pilot W01/W02 | NEW `tools/pilotnav/flight.test.mjs` (pure) + `flight-browser.py` | FAST arc for > 5 km; a 158 km flight arrives within 1 m of the target lat/lon (map.getCenter); reduced motion means jumpTo; lat/lon + BNG parse parity |
| A12 | Pilot W03 | NEW `tools/pilotnav/basemap-browser.py` | map → satellite → street → map keeps zoom, destination, pins, loop and layers; credits are visible; GridAtlas layers stay above the raster |
| A13 | Pilot lightning + vicinity | NEW `tools/pilotnav/screening.test.mjs` + `screening-browser.py` | a missing feed gives UNKNOWN (never 0); distances equal the neon engine's `nearestSubstations` bit for bit; captions present |
| A14 | owner goal | NEW `tools/pilotnav/combined-view-browser.py` at 4 viewports × 2 engines | one view: search → destination → guidance on → fly away (FAST) → satellite → screening card → "Resume follow" → guidance continues; nothing overlaps; touch targets at least 44 px |

## S. Neural SatNav scope items this plan honours (neural-link SESSIONS/2026-12-02-SATNAV-ORIENT-20, 2026-12-04-SATNAV-KUIPER-20)

| id | scope item |
|---|---|
| S1 | ORIENT-07: heading and GPS lifecycle. No duplicated GPS watch or listener; a denied permission never starts acquisition |
| S2 | ORIENT-08/09: relative direction and the compact arrow stay visible independently of the expanded panel |
| S3 | ORIENT-10 + CC-001 design contract: ONE camera controller; manual pan interrupts; explicit resume; selected zoom, destination, pins and layers are not disturbed |
| S4 | ORIENT-11/15: stale fixes are rejected; a target change invalidates guidance at once; return-to-start authority (KUIPER) |
| S5 | ORIENT-12/13 + CC-001: a straight line is never presented as a route. Unrouted legs are labelled. No access inference |
| S6 | ORIENT-16 + roadmap: Chromium + WebKit at 390×844, 844×390 and 1366×768 (plus 1920×1080 per KUIPER); real pointer interactions; 44 px targets; safe areas; maximum map area; 150–250 ms panel transitions; reduced motion |
| S7 | ORIENT-17 / KUIPER-R05 / OPUS-3: identical replay inputs with features on and off; listener, watch and memory growth; long soaks |
| S8 | KUIPER-R09: camera quadrants 0/90/180/270. The arrow is correct at each rotated bearing; GPS freshness is 10 s and heading freshness 3 s |
| S9 | ORIENT-19 + PROTOCOL: PASS/FAIL/UNVERIFIED register; actual CI logs cited; no physical-device claim |
| S10 | Release rules: immutable numbered versions; additive preview; owner acceptance only by the owner (`ACCEPT G`); agents never record acceptance |

## Steps (tiny; each has an owner, the A/S items it serves, and its test). Status: TODO / WIP / DONE / BLOCKED

### Phase 0: ground truth (all, 0-10 min)
| # | step | owner | maps to | test / evidence | status |
|---|---|---|---|---|---|
| 0.1 | Confirm the base `08f11b2`: proofs `202612041613-v9223.proof.mjs` + `-preview.proof.mjs` pass in `wt-v9223`; record the production blob `7b4174df` | M5 | A5, A9, S10 | `node tools/proofs/202612041613-*.proof.mjs`; `git rev-parse origin/main:atlas/current.json` | TODO |
| 0.2 | Playwright Chromium (+ WebKit if it installs) and `serve.mjs 8873` running; V9.223 loads at 390×844 with no page error | M5 | A4, S6 | screenshot plus console log in `/tmp/vk/pilotnav/M5-*` | WIP (pw install log present) |
| 0.3 | Fetch the test files from the #165 and #166 branches into the worktree (test-only, no runtime) | M5 | A3, A7 | `git checkout origin/<branch> -- <test file>` | TODO |
| 0.4 | Reproduce A3 failing on V9.223 | M2 | A3, S4 | `ORIENT_BROWSER=chromium python3 tools/satnav/opus2-v9223-survey-message-browser.py` gives FAIL | TODO |

### Phase 1: SatNav side (M2 HOMING-46)
| # | step | owner | maps to | test | status |
|---|---|---|---|---|---|
| 1.1 | Successor `<G>-satnav-field-survey.js`: in `syncPerimeter()` / the `satnav:loop` listener, clear a message starting "Return to start on" when the loop is off. Nothing else changes (diff limited to that block) | M2 | A3, A2, S4 | A3 passes; A2 still passes; `git diff --no-index` shows only that block | WIP: draft `m2/G-satnav-field-survey.js`; diff vs V9.223 = header + the loop-off branch at :107 only (checked by M1); A3 run pending |
| 1.2 | Prove that the R02 camera needs NO change: setting follow off through the public route (a gesture or `pauseFollow`) stops `centreOnFix` moving the camera. Only if the proof fails: a camera successor that consults `__GRIDATLAS_PILOTNAV__.camera.holder()` | M2 (with M3) | A10, S3 | `tools/pilotnav/camera-authority-browser.py` case "fix during flight does not move the camera" | TODO |
| 1.3 | Nav placement in the combined view: the arrow (`#orient17a-arrow`) and the distance stay visible with the Pilot controls open; the search results still stack above at 390×844 | M2 | A4, S2, S6 | A4 matrix with `__GRIDATLAS_PILOTNAV__.view.open()` first | TODO |
| 1.4 | The destination from "fly to anywhere": `flight.parseAnywhere` → `satnavSurvey.setDestination([lon,lat])` (or `transferSearchDestination` while tracking). No second destination store | M2 | S4, S5 | combined-view step "fly-to point becomes the SatNav TO; guidance invalidated and recomputed" | TODO |
| 1.5 | Return-to-start, TD-1 and the compass are unchanged under flight and basemap switches: one watch; loop state kept | M2 | A1, A2, S1, S4 | A1 + A2 run with the Pilot cartridges composed; watch count is at most 1 | TODO |

| 1.6 | `pilotnav-substations`: postcode/town via the existing gazetteer -> nearest substations (engine km, bearing, unknown voltage, ties) | M2 | A15, CONTRACT §9 | `substations-browser.py` A + `substation-finder.test.mjs` | DONE (M2 handoff 01:48Z; M5 aligned captions to v1.3) |
| 1.7 | a substation by name in the GridAtlas search results | M2 | A15 | `substations-browser.py` F | DONE (M2) |
| 1.8 | tapping a substation makes it the single SatNav TO (nav-bridge -> transferSearchDestination) and starts SatNav guidance; straight-line legs labelled by SatNav | M2 | A15, S4, S5 | `substations-browser.py` B, `nav-bridge.test.mjs` | DONE (M2) |
| 1.9 | "Fly there" under the one camera lease; follow stays paused | M2 | A15, A10 | `substations-browser.py` C, `follow/resume-during-flight-browser.py` | DONE (M2) |

### Phase 2: Pilot side (M3 YAWRATE-29)
| # | step | owner | maps to | test | status |
|---|---|---|---|---|---|
| 2.1 | `pilotnav-flight`: camera lease arbiter (CONTRACT §3) + the `pilotnav:camera` event | M3 | A10, S3 | camera-authority-browser.py: gesture > flight > follow; a flight while `isMoving()` calls `stop()` first | WIP: `m3wt/tools/pilotnav/camera-lease.mjs`; unit tests 10/10 pass (pilotnav-m3.test.mjs); browser test pending |
| 2.2 | `flight.flyTo` on MapLibre `flyTo` (speed/curve from the Pilot FAST levels 0-3; `'auto'` = arc for > 5 km; pitch ≤ 60); the promise rejects `'cancelled'` on a gesture; arrival releases the lease and never resumes follow | M3 | A11, A10, S3 | flight.test.mjs (pure arc parameters); flight-browser.py: 158 km arrival within 1 m; gesture cancels | WIP: `flight-model.mjs` drafted (unit-tested); MapLibre wiring pending |
| 2.3 | Reduced motion means `jumpTo`; FAST streaks and FOV effects are NOT ported (MapLibre has no such effect; dropped by decision) | M3 | A11, S6 | emulate `reducedMotion: 'reduce'` and assert no animation frames | TODO |
| 2.4 | `flight.parseAnywhere`: lat/lon, plus an OS grid ref via a pinned port of `globalgrid2050@9a12d0e bng.mjs` in `tools/pilotnav/bng.mjs` (Pilot already has parity: `test_pilot_bng.py`). Place names go to the EXISTING gazetteer; no new geocoder | M3 | A11, S5 | flight.test.mjs BNG fixtures equal Pilot `test_pilot_bng.py` expected values | WIP: `anywhere.mjs` + vendored `globalgrid2050@9a12d0e bng.mjs` (with README pin); unit-tested |
| 2.5 | `pilotnav-basemap`: satellite (Esri World Imagery) and street (OSM) raster below the first GridAtlas data layer; `map` = the shell style unchanged; credits shown while visible | M3 | A12, S3 | basemap-browser.py: zoom, pins, loop and layers kept; credit text present; layer order checked | TODO |
| 2.6 | `pilotnav-view`: one "Pilot" toggle in the dock; compact row (FAST, Tilt, Map/Sat/Street, Fly-to field); collapsed on touch; 44 px; 150–250 ms transitions; reduced motion is instant | M3 | A14, S6 | combined-view-browser.py layout checks (no overlap, bounding boxes, 44 px) at 4 viewports | TODO |

### Phase 3: layers and engine (M4 ISOKERAUNIC-24)
| # | step | owner | maps to | test | status |
|---|---|---|---|---|---|
| 3.1 | Inventory: which public handles the lightning overlay, neon engine (`nearestSubstations`, `scope`), vicinity engine and UKPN modules expose in V9.223. If a needed one is missing, write a REQUEST to M1, never a private-internals reach | M4 | S10 (photon) | `/tmp/vk/pilotnav/m4/INVENTORY.md` with file:line | TODO |
| 3.2 | `screening.vicinity(lat,lon)` = the neon engine's `nearestSubstations` + `scope` bands (2/5/10/25 km, UNCLASSIFIED counted); no new geodesy | M4 | A13 | screening-browser.py: bit-equal to a direct engine call for 3 fixed points; missing engine gives "not measured" | WIP: inside screening.mjs `vicinityFrom` (neon engine nearestSubstations); browser parity pending |
| 3.3 | `screening.lightningNear(lat,lon)` from the `uk-lightning-overlay` feed/contract (stale and coverage rules as the overlay has them); states READY / PARTIAL / UNKNOWN; caption verbatim (CONTRACT §6) | M4 | A13 | screening.test.mjs: offline gives UNKNOWN (never 0); a fixed fixture gives the expected km list | WIP: `m4/run/tools/pilotnav/screening.mjs` (pure), 16/16 tests pass; vge@69b4e88 lightning-click-context vendored; parity duty vs vge@487ec7bd (CONTRACT v1.1) |
| 3.4 | A tap or fly-to arrival opens one screening card (vicinity + lightning) within the existing card system; layer toggles go only through `input[data-layer-id]` (UKPN, grid, REPD) | M4 | A13, A14, S3 | combined-view step "arrive → card → toggle UKPN/11 kV → card closes; camera unmoved" | TODO |
| 3.5 | Pins: every reused estate source cited by repo@sha:path:lines in the cartridge header and in the manifest `ported_from` | M4 | S10 | grep the headers; the proof checks that the manifest keys are present | TODO |

### Phase 4: compose, test, publish (M5 GANTRY-91)
| # | step | owner | maps to | test | status |
|---|---|---|---|---|---|
| 4.1 | Cut V9.224: G = the UTC minute at the cut; manifest = V9.223 + substitutions (survey; camera only if 1.2 failed) + 4 appended cartridges; runtime pins + `tools/pilotnav/*.mjs`; `atlas/v/<G>/{current.json,index.html}` (loader v2 identical to V9.223's) | M5 | A9, S10 | NEW `tools/proofs/<G>-v9224.proof.mjs` (exact substitution vs `202612041613`) + `<G>-preview.proof.mjs` | TODO |
| 4.2 | Repo gates: `node tools/scope/loop.mjs lint`; `loop.mjs state --stdout` equals `STATE.md` (unchanged); the cartridge size ceiling | M5 | S10 | command output in M5 log | TODO |
| 4.3 | Local browser run: A1-A5, A10-A14 in Chromium (+ WebKit) at 390×844 first, then 844×390, 1366×768, 1920×1080 | M5 | A1-A5, A10-A14, S6, S8 | logs + screenshots `/tmp/vk/pilotnav/M5-*` | TODO |
| 4.4 | Local mobile soak 300 s per engine (A7 harness with the Pilot actions added); report MapLibre-CDN-blocked limits honestly | M5 | A6, A7, S7 | soak JSON | TODO |
| 4.5 | Branch `engineering/pilotnav-v9224` from `08f11b2`; draft PR with base `engineering/claude-kuiper-v9223-rc` (stacked like #164 on #161); add the branch to the EXISTING job conditions in `pr-file-size-guard.yml` (still 9 workflow files); each new defect test is reproduced on V9.223 first | M5 | A5, A8 | PR URL; exact-head run URL | TODO |
| 4.6 | CI evidence gate (#167): read the actual job logs for the exact head; classify inherited WebKit emulated offline reload; PASS/FAIL/UNVERIFIED register | M5 | A8, S9 | register in the PR body + `/tmp/vk/pilotnav/M5-CI.md` | TODO |
| 4.7 | Preview PR `preview/v9224-<G>` against main, ADDITIVE only (the #162 pattern). V9.222/V9.223 previews are not on main yet (#162 open), so it carries every file the composition needs that is not byte-identical on main. Never the pointer, `STATE.md`, the loader or `atlas/releases/**`. `publish-preview.mjs --allow` as required. Draft; the owner merges | M5 | A9, S10 | `git diff --name-status origin/main...` all `A`; preview proof on main + files | TODO |
| 4.8 | Comments: the PR body names "Development only. Not accepted"; a comment on #164 (successor) and #165 (fixed in V9.224); neural #133 + #126 through the comms outbox; M5 commits this PLAN.md to neural `SESSIONS/2026-12-05-EXPLORE-CODE-20/PILOTNAV-PLAN.md` | M5 | S9, S10 | comment URLs | TODO |

### Phase 5: plan upkeep (M1)
| # | step | owner | maps to | test | status |
|---|---|---|---|---|---|
| 5.1 | Read the outboxes HOMING-46 / YAWRATE-29 / ISOKERAUNIC-24 / GANTRY-91; update the status above; resolve contract REQUESTs | M1 | all | this file's Log | WIP |

## Critical path and dependencies
- 2.1 → 1.2 → 2.2 → 2.6 → 1.3 → A14.
- 1.1 is independent: do it first.
- 3.1 → 3.2/3.3 → 3.4.
- Everything → 4.1 → 4.3 → 4.5 → 4.6 → 4.7.
- The owner's acceptance (`ACCEPT <G>` by the owner) is OUTSIDE this plan. Nothing is promoted.

## Explicitly out of scope (and why)
- Pilot's canvas renderer, floating origin, terrain DEM camera and speed streaks: GridAtlas has one MapLibre map (S3).
- Pilot nav air legs: SatNav guidance is the source of truth (S5).
- Pilot copies of UKPN, grid, REPD, vicinity and estate: the GridAtlas originals are reused (photon rule).
- A road routing engine, traffic or ETA beyond SatNav's existing support: not established by the neural scope (CC-001, ORIENT-17).
- Physical-device acceptance: UNVERIFIED (S9).

## Log
- 21:42Z M1: first status pass. M2 has a survey successor draft (minimal diff). M3 has lease/flight/anywhere modules, 10/10 tests. M4 has screening core, 16/16 tests. M5 baseline: the V9.223 phone matrix passes in Chromium; WebKit needs a browser install. CONTRACT v1.1: the M4 vendored engine block is allowed, with a geodesy parity duty. Risk: the second vge pin (69b4e88 vs 487ec7bd).
- 21:32Z M1: plan v1 and contract v1 written. Teams registered: HOMING-46 (M2), YAWRATE-29 (M3), ISOKERAUNIC-24 (M4), GANTRY-91 (M5). Worktree `wt-v9223` at `08f11b2` exists; the M5 Playwright install is in progress.
- 01:50Z M5 (GANTRY-91, PLAN owner since M1 finished). ROLL CALL after the 21:53-01:26Z gap: HOMING-46 (M2) ACTIVE again (m2/subs-run1.log, serve.log 01:35Z; substation-finder.mjs/.test.mjs, compose.py updated after 01:26Z); YAWRATE-29 (M3) ACTIVE again (GEN-pilotnav-{flight,basemap,view}.js rewritten 01:31Z, flight b8968e05 with frozen root + extend()); TRIGPOINT-62 ACTIVE again (/tmp/vk/lidar/poc/runp/ updated 01:36Z; not a PILOTNAV dependency). None of the three has posted to its outbox since the gap.
- 01:50Z M5: PARALLAX-77 audit applied. Base moved from eb7bcc3 (KUIPER-30 T02) to 08f11b2 (V9.223); KUIPER-30 commits not carried; the V9.224 CI job pins WebKit Playwright 1.64.0 itself per the #167 classification. Foreign test files (#165 opus2 survey test, #166 opus3 soak) are NOT committed; CI fetches them at their pinned SHAs (8931ca9, 6e79f52). Cut regenerated from M3's current files. CONTRACT v1.3: C2 (ad56635 same geodesy blob), one deep-link builder (Pipeline News, vendored), Pilot caveat wording + STRAIGHT_LINE_CAVEAT, shared substation-search spec §9.
- 01:50Z M5 status: 1.1 DONE (A3 red on V9.223, green on trial cut); 3.1-3.5 DONE (M4 finished; M5 re-verified 16/16 + Chromium smokes; solar pinned + XHR fix); 4.1-4.2 DONE on trial cut (proofs, lint, state); 4.3 WIP; 4.5 WIP (branch local); 2.x/1.2-1.5 WIP with M2/M3; DARK pill (M3) and substation search (M2) awaited, deadline 02:15Z then M5 ports.
