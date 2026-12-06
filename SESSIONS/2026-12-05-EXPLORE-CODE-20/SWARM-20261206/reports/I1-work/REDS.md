# I1: reds on train/4-pre (and forecasts from trial merges)

Updated 20:05Z. Head of train/4-pre: b52d945 (train/3b + B02, WP09-firstscreen, B04, B09, WP06, WP28-opt, WP16).
Browser runs: none of mine has run yet. Three groups for 56ce7f9 are still waiting in the slot queue (chain.sh pid 27093, queued 19:47Z, carried over the 19:48Z restart). No group has been queued twice.

## R1 (CLOSED: ruled in RELAY-1959; A1 undid b52d945, WP16 waits) was ON b52d945: WP16 landmarks draw in the 66 kV hue with GRID off. Harness only, not a browser-gate red
- Brought by: merge b52d945 (t4/WP16). Bisected: 3177b77 green, b52d945 red; t4/WP16 alone also red.
- Test and line: /tmp/vk/build/A2/headless/test_h17_grid_off.mjs:47-48, "central London street: nothing in a voltage's hue from any layer, on any canvas" -> `66 kV hue drawn by landmarks fill #b06cff`.
- Cause: pilot-landmarks.js:52 `bess: ['Battery storage', '#b06cff']` (hue about 268 degrees) lies inside the harness's 18-degree window round 66 kV #b200ff (about 282 degrees).
- Repro: PILOT_THEME=<tree>/tools/explore/theme node /tmp/vk/build/A2/headless/test_h17_grid_off.mjs (2 s).
- The browser gate will NOT see it: the twin checks in the same file (the browser rules test's PROBE, grid-type layers only) pass; only the harness's extra hue check fails. A1's tier runs only test_stray_line.mjs and shows GREEN on b52d945; run.mjs shows 1 failed.
- Judgement: the package's colour, the test right in intent: with every GRID row off a purple dot reads as a 66 kV site. Smallest fix: a battery colour outside every voltage hue (WP16's file, one value). Blocking or not is the coordinator's ruling, with A8 for rule H17.

## F1 (RESOLVED by A2 by 20:13Z: stray_line green with WP15B in trial 16b62f7) was FORECAST: WP15B turns A2's stray-line harness test red; the test is stale, not the package
- Brought by: t4/WP15B (c752b2e). Trial merge in my scratch tree: after SUN-1 green, after WP15B red; t4/WP15B alone red.
- Test and line: test_stray_line.mjs:54-55, "control, 400 kV on: the places layer strokes its 400 kV route" -> {"places":0}.
- Cause: WP15B's drawPlaces() stands down where the grid module holds GridAtlas's complete file for that voltage (gridHas(), addendum 17), so the places extract no longer draws twice. WP15B updated its browser twin (test_pilot_lines3d.py control now runs with fixture=False); A2's port still uses the lines3d fixture.
- Repro: /tmp/vk/build/I1/bin/ctl15b-real.mjs (real atlas-v9, London, only 400 kV on): base/3 places 26 + grid 141 segments on screen; t4/WP15B places 0 + grid 141. The line is still drawn, once. With the partial fixture (/tmp/vk/build/I1/bin/ctl15b.mjs) nothing blue is drawn at London at all, since gridHas() asks "is a file loaded", not "does it cover this view": harmless with complete files, worth a line from WP15B.
- Judgement: the test. Owner A2: port WP15B's new control. Urgent because A1's tier runs this file after every merge: the WP15B merge will show headless rc=1.
- Side effect, no gate red: with WP15B the H13 twin probe "66 kV draws at street height" fails (the false pass from the places amber boxes, RELAY-1948 finding 1, goes away). H13 is expected-fail naming WP19, so the rules step stays green.

## F2 (RESOLVED: I2's t4/B01-recut a632106 merges cleanly) was FORECAST: t4/B01 conflicts with B02 on the candidate
- t4/B01 is cut from t4/WP12B on base/3, without B02. After B02 it conflicts in pilot-graph.js (B02's ranked()/typedKey name search against B01's G.hops, both after path()) and test_pilot_graph.py. Both sides add code; a resolution keeps both. Needs a re-cut on train/4-pre (I2) or a resolution in A1's merge commit, then test_pilot_graph.py.
- Every other remaining t4 branch (WP30, WP12B, SUN-1, WP15B, A8-dark, A8-rules, A1-tour) merges cleanly in A1's order; pilot_gate and the static sweep are green on that trial tip (0722b37, without B01).

## R2 (CLOSED: A1 merged t4/A1-tour as 938f39c; rules green on 852a1ab) was ON 0051190, 20:09Z): rule H38 BROKEN after WP12B; clears with A1-tour
- Brought by: merge 0051190 (t4/WP12B). Before it the rule was EXPECTED (waiting for WP12B); with WP12B in the tree it is BROKEN.
- Test: test_highway_rules.py::test_h38 (pkg/A8@269042c :2421), no browser: tour Next London -> 91 km takes 17.33 s (max 8 s).
- Seen by L01's ci.sh (rules job). Not seen by A1's tier: the rules test in the tree is still the train 3 version until t4/A8-rules merges, so T4.md says GREEN for 0051190.
- Trial: 0051190 + t4/A1-tour (287b8d6, clean merge): ci.sh rules job GREEN, 8 passed, 10 expected.
- Judgement: the package pair, not the test. WP12B must not ship without A1-tour (RELAY-1939 ruling 2). A1 should merge t4/A1-tour next or soon; no other action.

## Note on A1's tier baseline
/tmp/vk/build/A1/nb/BASELINE-failed.txt was rewritten at 20:03Z without the FAILED/ERROR prefix. nb.sh compares it with the prefixed list, so a copy of nb.sh now shows "new 9, fixed 9" for the same nine baseline failures. My copy uses its own baseline. A1's own nb.sh may give the same false "new 9".

## Forecast at 20:18Z, head 852a1ab (+ A1-tour 938f39c, + N1 852a1ab)
- On 852a1ab: ci.sh GREEN (0 broken, 20 expected); N1's node test test_pilot_law.mjs 25 passed; my stubbed sweep = base/3 baseline.
- Trial 16b62f7 = 852a1ab + t4/B01-recut, SUN-1, WP15B, A8-dark, A8-rules, A3-conftest (all clean merges): pilot_gate 160 passed; sweep = baseline; harness 6/6 green; rules no broken.
  ci.sh says RED there, but the only "broken" line is its sweep job "exited 1 without a failure ci.sh could name". Every failure in that log is one of the nine known base/3 reds, which ci.sh itself lists as EXPECTED (known). That is a ci.sh bug (L01), not a red in the train.
- F3: B06's hunk /tmp/vk/build/B06/HUNKS/pilot.js.diff no longer applies after N1 (git apply --3way: conflicts in pilot.js). pkg/B06 itself (13 commits) merges cleanly. For I2 (PILOTJS.md) before B06 joins.

## R3 (FIX READY: I1 HUNKS/test_pilot_subfind.py.diff, browser-green 21:01Z) was BROWSER, on 56ce7f9 and every later head: test_pilot_subfind.py::test_subs_opens_on_nearest_and_a_row_flies_two_taps
- Run: I1 ticket, 20:50Z, 56ce7f9, group B02+WP09 (subfind, sheet, firstscreen): 1 failed, 16 passed (stopped at the first failure; sheet and firstscreen not reached).
- Test and line: tools/explore/theme/test_pilot_subfind.py:493 `assert [r['hash'], r['recent']] == before` -> '#place=0&at=51.50013,-0.12968,230,10' != '#place=0'.
- Brought by: merge bfb9f8c (B04: the pose in the address). B04's pilot.js writes #at=lat,lon,height,heading with replaceState once the camera has been still for 1 s. The test reads "before" at 300 ms, then taps SUBS and checks after about 2 s: the pose was written in between, without any tap. The written pose is London's own (the camera did not move).
- Smallest repro, no browser (A2 harness): /tmp/vk/build/I1/bin/hash_b04.mjs, page '?offline=1#place=0', no input at all: on b0f1b78 (B02 only) the hash stays '#place=0' after 2.8 s; on bfb9f8c (B04 merged) it becomes '#place=0&at=51.50013,-0.12968,230,10'.
- Not the machine: the wait is not the cause; the hash write is deterministic.
- Judgement: the test, not the package. B04's address write is the reviewed behaviour (R3 item 3, R7 item 1); B02's check means "opening SUBS does not change the address". Smallest fix in the test: compare the hash without its at= key, or read "before" after the first pose write (more than 1 s of stillness). Owner of the test: B02 (via WP09, who folded it). Nothing in product files.
- Consequence for the gate: subfind goes red on train 4 until the test is brought into line. Sheet and firstscreen still have to run.

- 21:01Z browser check: 12013ea + the hunk, one --all run: test_pilot_subfind.py + test_pilot_arrival.py + test_pilot_inspect.py: 40 passed, 1 skipped (the skip is inspect's harness case, which runs under the harness's own runner; the two-taps test ran, since pilot-sheet.js carries subfind:near). Load average 14 at 21:01Z.

# Z1's train 4 gate C on 5d8926e (/tmp/vk/build/gate/train-4/C-20261206T210934Z): every red traced (22:00Z)

| # | suite and line | brought by | the package or the test | smallest repro |
|---|---|---|---|---|
| R4 | test_pilot_sheet.py:350 `pg.click('#c-close')` timeout: `.p-hud-sub[data-key="hyperjump"]` in #p-hud-top intercepts pointer events | merge 938f39c (t4/A1-tour), on top of WP12B: the tour's Next now goes through PILOT.flyTo, so WP12's arrival HUD row ("<place> · 800 m away") shows over the card | PACKAGE (a real bug: on a phone, after Next place, the card's close x cannot be tapped while that row stands; the row was still there at 10 s) | harness /tmp/vk/build/I1/bin/tour_hud.mjs: after PILOT.tour.next(), HUD row shown with the card: 0051190 no, 938f39c yes (at 0.3, 1.5, 4 and 10 s). The overlap itself is layout (browser log). Smallest fix for WP12B/A1: the arrival row takes no pointer events (or sits clear of the card / hides while the card is up). |
| R5 | test_pilot_declutter.py:638 `features in the DOM but not reachable ...: ['places in the code']` | merge 8483a35 (t4/WP16): pilot-landmarks.js:243 inserts the Landmarks section right after "Go to" in the GO sheet, so "Place tour" (Fly between places) falls below the fold at 390x844; the test's vis() needs it on screen | PACKAGE placement (existing features move below the fold; the test's rule is "reachable without scrolling" from the sheet) | diagnostic run queued (my last run): head with the anchor changed to p-sheet-h-places, scratch only. Smallest fix for WP16: put Landmarks after the Place tour section. |
| R6 | test_pilot_dark.py:246 `.p-dark-chip[data-p-dark-km="5"]` not visible | merge 12013ea (t4/N3): pilot-inspect.js folds the sheet on 'depart' when the last touch was inside it; the test taps DARK in the sheet, then calls PILOT.flyTo(..., {instant: true}) by script for its overhead shot, and the sheet folds | BOTH, small: the test's step is a script placement, not a flight the visitor starts; but N3 also folds for an instant placement, where there is no flight to watch. Smallest fix: N3 skips the fold for instant:true (product, N3), or the test re-opens the View group after its flyTo (test, A8/WP09). Coordinator's call. | harness /tmp/vk/build/I1/bin/dark_fold.mjs (sheet box declared 390x464): tap DARK, script instant flyTo: 8cfcb06 sheet stays; 12013ea sheet folds (panel null). D2's tree (no N3) ran this test green at 19:53Z. |
| R7 | test_highway_rules.py H13 BROKEN "66 kV draws at street height (WP15)" | merge eacac89 (t4/WP15B): the places layer's amber substation boxes, which the probe took for 66 kV (old orange), are no longer drawn where GridAtlas's file is loaded (forecast in F1, side effect) | TEST: the 66 kV line IS drawn. A2's harness on 5d8926e: "all four on: the 66 kV line is stroked on screen at street height (260 m): 17 segments, 8 on screen, layer grid". H13's probe still uses the old palette (RELAY-1948 finding 1). Owner A8: take test_h13_voltages.mjs's by-layer check into H13. | PILOT_THEME=<tree> node /tmp/vk/build/A2/headless/test_h13_voltages.mjs |
| R8 | test_pilot_stick.py:763 peak deceleration 192 m/s2 > 187.5 | none | MACHINE (very probably). My stick group on 12013ea at load 15 to 17 failed three other timing checks in the same test file; the three alone, rerun at 21:50Z (load 10 to 13), 3 passed. Node rules H22/H23/H31 pass. Rerun this one test when the load is lower before tracing it to a package. | brun.sh --failed |
| R9 | test_pilot_zoomout.py:326 median frame 66.6 ms < 60 | none | MACHINE: the zoom-wide layer itself takes 0.39 ms; the same test passed in my flight group on 12013ea (20:58Z, load about 14). | rerun the one test |

## Status 22:45Z
R4, R5, R6: fixed on train/4-pre by Z1 (e3b7528, 03ab704, d87de44) from my hunks; harness repros green on d87de44; browser confirmation is Z1's gate.
R7: test, sent to A8b by the coordinator. R8, R9: the machine; Z1 names them in trains/4.md as rerun green.

## R10 (Z1's rerun4, file written 22:43Z, tree A1-4pre at about ac0be44; train 4 pushed 22:42:32Z as ac0be44)
- test_pilot_hyperjump.py:621 test_fly_here_from_the_country_view: `max(readout speed) > 0.4 * max(measured)` -> (529,110, 4,015,907) m/s.
- Brought by: no package. The same suite passed in gate C on 5d8926e (173 s). After that sha only R4 (HUD arrival row), R6 (depart.instant, no fold), the play-layer removal and the landmark revert went in; none touches the flight or its speed readout.
- Cause: the test's "measured" speed is camera displacement / performance.now() difference between two onFrame samples (FLY, test_pilot_hyperjump.py:491-492). One pair of samples gives 4,015,907 m/s (4,000 km/s) against neighbours of 16,000 to 390,000 m/s: two callbacks a millisecond or so apart, with a full frame of camera travel between them, which a loaded machine produces (load about 20 at 22:40Z). Without that one outlier, 0.4 x the next-highest measured value is far below the readout's 529,110.
- Judgement: the machine, with a test that is fragile against it (taking the maximum of instantaneous speeds over unevenly spaced samples). Not a red against the train. For the test's owner (WP12B): compare with a robust peak (e.g. the 90th percentile, or speeds over windows of at least 100 ms). A rerun on a quiet slot should pass.
