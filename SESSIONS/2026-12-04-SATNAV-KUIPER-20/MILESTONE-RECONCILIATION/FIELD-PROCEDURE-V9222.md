# SATNAV-KUIPER-20 — Physical iPhone field procedure F-1 to F-4 for V9.222

Author: CLAUDE OPUS-3 (field-procedure lane), 4 December 2026. This file supersedes EVIDENCE-MATRIX.md §7 for V9.222. §7 remains the V9.220 record.
**This procedure accepts nothing.** It collects physical evidence (G4). Acceptance remains the owner's decision under the programme's own process.

## 0. Safety and privacy (read first)

- **GPS proximity never grants permission to enter an electrical installation.** "Near last pin", a pin, a UKPN marker or an arrow does not authorise entry, crossing a fence or approaching equipment. Do not place any pin on or inside a substation, compound or other electrical installation.
- Use only public rights of way, public parks or land you are authorised to be on. Choose every point (A, W, B) at a public, accessible place such as a path junction, bench or gate on a public path.
- Look at your surroundings, not the screen, while moving. Stop before reading the phone.
- Do not commit or post coordinates, screenshots of the map, location traces or exports. Report distances, counts, times and accuracies only.

## 1. Subject

| Item | Value |
|---|---|
| Candidate | V9.222, gridatlas PR #161 (draft), branch `engineering/claude-kuiper-v9222-runtime`, head `915c1145ea9d17cd4e038c9185a9421e4505a886` |
| Generation | `202612041435`, manifest `atlas/v/202612041435/current.json`, `composition_version: v9.222`, 19 cartridges, 62 pins |
| Integration record | gridatlas `tools/satnav/KUIPER-V9222-INTEGRATION.md` @ 915c114 |
| Candidate URL | `https://ventusltd.github.io/gridatlas/atlas/v/202612041435/`: **PENDING VERIFICATION.** At 2026-12-04T16:10Z the folder was not on gridatlas `main` (contents API: 404). The additive preview is gridatlas PR #162 (`preview/v9222-202612041435`, 5acaf3e), open and unmerged. The latest `github-pages` deployment was `main` f944f8d at 02:22:37Z. github.io is not reachable from this agent's shell (proxy 403), so the URL was not checked here |
| Not for this test | Production `https://ventusltd.github.io/gridatlas/atlas/` (V9.197, `202611222343`). Do not test there |

## 2. Which source governs each observable

Paths are in gridatlas @ 915c114. The Kuiper inventory (`SESSIONS/2026-12-04-SATNAV-KUIPER-20/AGENT-A-INVENTORY.json`, head `dfc8051`) predates the Kuiper successors, so it lists the cartridge slot's predecessor entry. The stage-by-stage trace is in SENSOR-TO-ARROW.md, whose line numbers refer to V9.220.

| Observable | Cartridge slot → V9.222 file:line | Inventory entry (slot predecessor) | Trace |
|---|---|---|---|
| Single GPS watch, fix admission, "Ignored GPS reading with invalid time" | `satnav-waypoint-map` → `atlas/modules/202612041435-kuiper-r02-camera.js:490` (sole `watchPosition`), `:497-512` (order / admit / hold / clear); `tools/satnav/gps/kuiper-v9222-admission.mjs:32` `holdsFix` (pin 62) | none (Kuiper R02 successor; slot not in inventory) | §1.6 |
| Fix expires 10 s after its own timestamp | `camera.js:694` `getFix` via `compass.fixQuality` (vendor `nav/compass.mjs`); 500 ms refresh `camera.js:736` | `GA:tools/satnav/vendor/9698781539e549deaa6ecaa4a2b34610c1f9fd29/nav/compass.mjs` | §1.6 |
| Background clears the fix; "GPS in background"; "Waiting for a fresh GPS fix" | `camera.js:524-530`; `pagehide` `camera.js:737` | — | §1.6 |
| "Location permission denied" | `camera.js:516` | — | §1.6 |
| Walk status text, "Waypoint n of m", "Near last pin · verify position and access" | `satnav-start-walk` → `atlas/modules/202612041435-kuiper-r03-walk.js:254-305` (`:277`, `:284`, `:293`); resume gate `:342`, `:348` | — | §1.7 |
| Waypoint progression and completed-waypoint retention after edits | `tools/satnav/walk/kuiper-v9221-direct.mjs:26-28` (`walkTargets`, return leg); `tools/satnav/guidance/kuiper-v9221-ordered.mjs:65-87` (visited prefix kept), `:113` (proximity gate) | `GA:tools/satnav/guidance/ordered.mjs` (ancestor) | §1.7, §1.9 |
| Arrival gate (≥3 fixes over ≥2 s, distance + accuracy ≤15 m) | `tools/satnav/orientation/orient17a-v9212-navigation.mjs:22` `createArrival` | `GA:tools/satnav/orientation/orient17a-v9212-navigation.mjs` | §1.9 |
| Return-to-start setting (one authority) | `camera.js:108,152,159,183` (`closed`, return target, edit rule, `satnav:loop`), `:706` `isClosedLoop`, `:726-731` `setClosedLoop`, `:321` "Return to FROM"; walk reads it at `walk.js:65`, re-plans at `:341` | — | — |
| Field survey "Close perimeter" / "Open perimeter" | `satnav-field-survey` → `atlas/modules/202612041435-satnav-field-survey.js:80-82`, `:101-109` (`applyLoop`, "Perimeter drawn. Return guidance unavailable."), `:155-164` (mirror) | `GA:atlas/modules/202611281725-satnav-field-survey.js` | — |
| UKPN failure back-off; Layers label "Secondary subs (UKPN) [FAIL]" | `substation-intelligence` → `atlas/modules/20261204-kuiper-ukpn-retry-native-viewport.js:1302`, `:1336-1380` (1, 2, 4, 8, 16, 30 s cap, one in flight), `:693` (label) | `GA:atlas/modules/g203-regional-native-viewport.js` | — |
| Compass, arrow, rotation, "Compass suspended" after background | `satnav-field-compass` → `atlas/modules/202612041230-orient17a-compass.js:27-48` (render, `:43` arrow), `:52-58` (tap + iOS permission), `:82`, `:84` (suspend) | `GA:atlas/modules/202612040126-orient17a-compass.js` | §1.2–§1.8 |

SHA-256 at 915c114: camera `0e1dcb48…`, walk `edea77a2…`, field survey `85086f51…`, compass `ca9b70e6…`, UKPN `a852e224…`, admission `00f2540f…`.

## 3. Simulated CI evidence (not field evidence)

Run **47361489106** on 915c114: completed / success. Nine jobs ran: orient17a-browser chromium (145139912389) and webkit (145139912824), four kuiper-r05-stability soaks, cartridge-gate, size-guard, twin. Quoted from the browser logs (chromium line numbers; webkit identical):

- l.534–536 `REPRODUCED on V9.221: TD1 …` (3 cases); l.564 `V9.222 R02 admission: 14 inherited + 13 TD-1/time cases pass; 3 TD-1 defects reproduced on V9.221`
- l.642 / l.644 GPS-disappearance diagnostic: `"result": "pass"` on 202612041230 in `historical_td1_mode`, then on 202612041435, `"physical_device": false`
- l.647 `KUIPER return-to-start defect reproduced chromium 202612041230`; l.652 `KUIPER return-to-start PASS chromium 202612041435 viewports 4`
- l.653–654 layer failure: `"label": "Secondary subs (UKPN) [FAIL]"`, `"arrow_hidden_samples": 0`; `"retry_window": {"mapRequests_delta": 5, "aborted_delta": 5}`, `"physical_device": false`
- l.664 `KUIPER arrow acceptance PASS chromium 202612041435 viewports 4`; l.669 `KUIPER arrival verification PASS chromium 202612041435 viewports 4`

These are Playwright Chromium and WebKit runs on Linux with stub geolocation and synthetic orientation events. **They are not iPhone evidence and do not fill any box below.** The CI stub never produces a future-stamped fix on its own, so TD-1 on a real device is observable only in F-1 and F-3.

## 4. Preparation

| # | Do | Record |
|---|---|---|
| P-1 | Note the iPhone model, iOS version and Safari version (Settings → General → About) | model / iOS |
| P-2 | Settings → Privacy & Security → Location Services: on; Safari Websites: While Using, Precise Location on. Settings → Apps → Safari (or Settings → Safari) → Motion & Orientation Access: on. Rotation lock off | — |
| P-3 | Choose a public open space at least 50 m from vehicles, steel structures and power equipment. Choose three public points: **A** (start), **W** (waypoint) and **B** (target), each 100–300 m apart, all on public paths, forming a triangle (not in a straight line, so a perimeter can close). Compute the true bearing A→B and the A–B distance from an authoritative map, not from the app. Keep the coordinates in a private note | bearing A→B, distance A–B (no coordinates) |
| P-4 | Arrival needs distance + accuracy ≤15 m (§2). Do F-4 only when the accuracy shown is about ±5 m or better | — |

## 5. Procedure

Mark each box PASS or FAIL from what you see on the phone. If you could not do a step, write "not done" and why. Do not infer a result from CI.

### F-0 Served candidate (gate)

| # | Do | Expect | Record | Result |
|---|---|---|---|---|
| 0.1 | In Safari open `https://ventusltd.github.io/gridatlas/atlas/v/202612041435/current.json` | Text shows `"generation": "202612041435"` and `"composition_version": "v9.222"`. Search the page for `kuiper-r02-camera`: its `sha256` starts `0e1dcb48` | date/time, generation, first 8 hex of camera SHA | ☐ PASS ☐ FAIL |
| 0.2 | Open `https://ventusltd.github.io/gridatlas/atlas/v/202612041435/` | The map loads; a **SATNAV** button is present | — | ☐ PASS ☐ FAIL |

If 0.1 fails (404, or another generation), **stop**. No later result counts for V9.222.

### F-1 GPS lifecycle, continuity, TD-1 and layer failure (Turns 03, 05, 16)

| # | Do | Expect | Record | Result |
|---|---|---|---|---|
| 1.1 | Tap SATNAV → **My location** → Allow | One location prompt. A fix appears | seconds to first fix; accuracy shown | ☐ PASS ☐ FAIL |
| 1.2 | Tap **TO**, tap B on the map. Mode **Manual orientation**. Tap **Start guidance** | Walk line reads "Manual orientation · straight-line guidance · … straight to destination" with a distance | — | ☐ PASS ☐ FAIL |
| 1.3 | Walk towards B for at least 5 minutes with clear sky | The distance keeps updating. "Waiting for a fresh GPS fix" or "GPS fix is stale" does not appear while the sky is clear | number of "Waiting…"/"stale" appearances; longest one in s | ☐ PASS ☐ FAIL |
| 1.4 | Throughout 1.3–1.9, watch the SatNav notice line for **"Ignored GPS reading with invalid time"** | Optional: it appears only if iOS stamps a reading ahead of the clock. When it appears, the fix, distance and arrow stay and guidance does not drop to "Waiting…" | count seen (0 is a valid result); did guidance continue? | ☐ PASS ☐ FAIL ☐ not seen |
| 1.5 | Only if a safe public covered spot exists (underpass, station concourse): walk in and wait 20 s | Within about 11 s of readings stopping or degrading, the walk shows "Waiting for a fresh GPS fix" or "Waiting for more accurate GPS" and the arrow hides. A frozen old position must never stay in guidance | seconds until guidance stopped | ☐ PASS ☐ FAIL ☐ not done |
| 1.6 | Lock the screen for 30 s, then unlock | Notice "Waiting for a fresh GPS fix" and walk "… · Waiting for a fresh GPS fix" until a new fix arrives; then guidance resumes on its own. The compass reads "Compass suspended" (by design: tap **Compass** to resume) | seconds to resumed guidance; was a tap needed for GPS? | ☐ PASS ☐ FAIL |
| 1.7 | Switch to another app for 30 s, then return to Safari | Same as 1.6. If **My location** shows tracking stopped (page was suspended), tap it once, and record that | seconds to resume; My location tap needed? | ☐ PASS ☐ FAIL |
| 1.8 | Turn on **UKPN secondary** (SatNav button or Layers → "Secondary subs (UKPN)"). With guidance running, turn off Wi-Fi and Mobile Data for 60 s, then turn them back on | While offline: the distance and walk line keep updating from GPS; no error dialog. The Layers entry may read "Secondary subs (UKPN) [FAIL]". Back online: UKPN reappears within about 30 s with no reload; GPS and guidance were never stopped | did guidance stop? seconds to UKPN recovery | ☐ PASS ☐ FAIL |
| 1.9 | Throughout | One location indicator in the status bar. No duplicate location prompts | — | ☐ PASS ☐ FAIL |
| 1.10 | Settings → Privacy & Security → Location Services → Safari Websites → Never. Reload the page and tap My location. Afterwards restore "While Using" | "Location permission denied". No arrow and no guidance | — | ☐ PASS ☐ FAIL |

### F-2 Compass, arrow and layer changes (Turns 04, 06, 07, 08)

| # | Do | Expect | Record | Result |
|---|---|---|---|---|
| 2.1 | Stand at A, TO = B, Manual orientation, Start guidance. Tap **Compass** and allow Motion | "Compass reading · true reference" and an arrow | — | ☐ PASS ☐ FAIL |
| 2.2 | Hold flat in portrait. Face B, then turn about 45° at a time through 8 headings. At each, sight along the arrow and compare with B | The arrow points at B; the label (Ahead / Right / Behind / Left) matches | arrow error in ° at each of 8 headings; settle time | ☐ PASS ☐ FAIL |
| 2.3 | Rotate to landscape at 4 headings | Brief hide, then the arrow recovers and still points at B | error at 4 headings | ☐ PASS ☐ FAIL |
| 2.4 | Bring a small magnet or steel object within 5 cm | The arrow hides or the accuracy degrades. No confident wrong arrow | behaviour | ☐ PASS ☐ FAIL |
| 2.5 | Tilt towards vertical | The arrow hides near vertical | — | ☐ PASS ☐ FAIL |
| 2.6 | Pan and rotate the map with two fingers; toggle **11 kV (OSM)** and **UKPN secondary** on and off; open and close Layers | The arrow keeps pointing at B (map bearing does not move it). GPS and guidance continue. No reload, no second location prompt | — | ☐ PASS ☐ FAIL |
| 2.7 | Lock and unlock (foreground recovery) | "Compass suspended"; no arrow until you tap Compass (by design on iOS). After the tap and a fresh GPS fix, the arrow returns | seconds from tap to arrow | ☐ PASS ☐ FAIL |

Proposed pass threshold for 2.2, for owner ratification only (the milestones define none): error ≤22.5° at ≥7 of 8 headings, and no visible arrow with error >45°.

### F-3 Clock evidence and UKPN back-off timing (Turns 05, 16; needs a Mac)

Run this in a **separate session after F-1**. The probe adds a second, temporary location watch, so ignore the one-indicator check (1.9) here. Do not change the code.

| # | Do | Expect | Record | Result |
|---|---|---|---|---|
| 3.1 | Connect the iPhone to a Mac, Safari → Develop → [iPhone] → the candidate page. In the console run `navigator.geolocation.watchPosition(p=>console.log('geo',p.timestamp-Date.now()))` and `addEventListener('deviceorientation',e=>console.log('ori',performance.now()-e.timeStamp))` | Values are logged | — | ☐ PASS ☐ FAIL |
| 3.2 | Log for at least 2 minutes outdoors | — | min / median / max of `geo` and of `ori` (ms); count of positive `geo` values | ☐ done |
| 3.3 | If any `geo` value is positive, check the app at that moment | Positive values show TD-1 is reachable on this device. V9.222 should then show "Ignored GPS reading with invalid time" while keeping the fix (1.4) | positive count; did the fix survive? | ☐ PASS ☐ FAIL ☐ none positive |
| 3.4 | Network tab, UKPN on, then Wi-Fi and Mobile Data off for 90 s (the inspector cable keeps working) | Failed UKPN requests (console `[UKPN viewport]`) spaced about 1, 2, 4, 8, 16, then 30 s. Never more than one in flight. GPS fixes keep arriving | request times; gaps in s | ☐ PASS ☐ FAIL |

### F-4 Waypoints, return-to-start and arrival (Turns 09, 15)

Plan: **FROM** = A, **+ Pin** = W, **TO** = B (three pins; return-to-start needs FROM and at least 3 pins, under 20). Start at A.

| # | Do | Expect | Record | Result |
|---|---|---|---|---|
| 4.1 | Open **Field survey** → **Close perimeter** | Button changes to "Open perimeter"; "Planned perimeter …" appears. Start guidance: "Waypoint 1 of 3" | — | ☐ PASS ☐ FAIL |
| 4.2 | Walk to W | On reaching W (within about 15 m including accuracy), "Waypoint 2 of 3"; the arrow turns to B | distance from W when it advanced | ☐ PASS ☐ FAIL |
| 4.3 | Before reaching B, select B with **Previous**/**Next** → **Move on map** → tap a different public point B′ near B | Still "Waypoint 2 of 3" (W stays completed, no return to Waypoint 1). Still "Open perimeter" (the setting is kept) | — | ☐ PASS ☐ FAIL |
| 4.4 | Walk to B′ | "Waypoint 3 of 3"; the SatNav panel line reads "Return to FROM"; the arrow points back to A (the original FROM, not B′ or W) | — | ☐ PASS ☐ FAIL |
| 4.5 | Walk back to A | "Near last pin · verify position and access" only after you are at A (three fixes over at least 2 s within 15 m including accuracy); the arrow disappears | distance from A when the message appeared; any false arrival and its distance | ☐ PASS ☐ FAIL |
| 4.6 | Tap **Open perimeter**, then Start guidance again from A | "Waypoint 1 of 2": no return leg | — | ☐ PASS ☐ FAIL |
| 4.7 | Walk A → W → B′ | Advances at W; at B′ "Near last pin · verify position and access"; no further leg back to A | distance from B′ at arrival | ☐ PASS ☐ FAIL |
| 4.8 | Throughout | The message is advice only. It does not grant access (§0) | — | — |

## 6. Report

Post one comment on neural-link issue #126 containing: device, iOS and Safari versions; the F-0 generation and camera SHA prefix; a table of every step with PASS / FAIL / not done and the recorded numbers; limitations (weather, sky view, steps skipped). Keep these field observations separate from §3. No coordinates, traces, exports or map screenshots. A FAIL is a finding for the runtime agent, not a reason to edit this procedure.

Not covered here: driving and mapped-footpath modes, saved-plan restore on the device, the refused-loop message "Perimeter drawn. Return guidance unavailable." (no FROM, or at the pin limit), and mobile soak beyond the walk itself.
