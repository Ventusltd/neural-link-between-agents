# I1 gate plan for train 4 (candidate train/4-pre)

Rewritten at each new head. "Green on sha" means the suite ran green on that exact sha in I1's worktree (/tmp/vk/build/wt/I1); a suite green on an earlier sha stays valid until a later merge touches a file it exercises (SUITES.tsv).

## Current head: 56ce7f9 (19:44Z): train/3b d60192d + B02, WP09-firstscreen, B04, B09, WP06

| merge | sha | package |
|---|---|---|
| 1 | b0f1b78 | B02 |
| 2 | 0a1e95d | WP09-firstscreen |
| 3 | bfb9f8c | B04 |
| 4 | 5883d22 | B09 |
| 5 | 56ce7f9 | WP06 |

## No browser, on 56ce7f9: all green
- pilot_gate.sh: 146 passed, 4 skipped, 2 xfailed. node --check 38 js; 53 py compiled.
- Static sweep (every theme test, Playwright stubbed): 3 failed, 6 errors, exactly the base/3 baseline (keymap help line, two legibility, six lightning errors), none new.
- A8's no-browser rules (pkg/A8 against this tree): 4 pass, 13 expected (each names its package), 0 broken.
- A2 headless: stray line 13, H17 grid off 14, self-check 23, duplicate label 3 (+4 xfail), H13 voltages 20 (+8 xfail), wide kinds 18 (+9 xfail): all green.

## Browser, chosen from the files the merges touch (I1 runs, ordinary tickets, -x)
| group | suites | why | status |
|---|---|---|---|
| B04 | test_pilot_zoomout.py, test_pilot_pose.py, test_pilot_flyhere.py | pilot.js, pilot-nav.js, pilot-goto.js, pilot-zoomout.*; B04's zoomout fix 7c4c027 never ran in a browser | queued behind train 3b's gate |
| B09 | test_pilot_stamp.py, test_pilot_datahost.py | pilot.js start without places.json, inject.py, pilot.html, pilot-lightning.js; resume fix 117c2e2 never ran in a browser | queued |
| B02 + WP09 | test_pilot_subfind.py, test_pilot_sheet.py, test_pilot_firstscreen.py | pilot-subfind.*, pilot-sheet.js, pilot-graph.js; firstscreen test changed | queued |
| WP06 | none | new files under tools/explore/live only; no theme file | n/a |

## Still to run at the final gate (the confirmation), as far as known now
- Every suite of WP01's train 3 gate list (gate/3/SUMMARY.tsv) on the final sha, unless green here on a sha no later merge touches.
- Train 3b's suites (stick, keymap, zoomout, arrival, flyhere, rules, declutter, v2_guard) are A1's 3b gate on d60192d; they must be re-confirmed on train 4's head only where a train 4 merge touches their files (pilot.js is touched by B04 and B09, so stick and keymap are in scope for the final gate).
- Packages not yet merged (WP28-opt, WP16, WP30, WP12B, B01, SUN-1, WP15B, A8-dark, A8-rules, A1-tour): their suites are listed in /tmp/vk/build/A1/T4.md and are run here as each merge lands.

## Update 20:05Z: head b52d945 (+ WP28-opt 3177b77, + WP16 b52d945)
- No browser on b52d945: pilot_gate 149 passed; syntax 39 js, 55 py; sweep identical to base/3 baseline (0 new); A8 rules 0 broken.
  A2 run.mjs: 5 files green, test_h17_grid_off.mjs RED from WP16 (REDS.md R1; harness-only, not a browser-gate red).
- The three groups queued for 56ce7f9 remain valid for B02, WP09, B09 files. Fly here and zoomout must be run again on b52d945,
  because WP28-opt changes where Fly here ends and the rail climb in pilot.js.
- Next browser group, once the 56ce7f9 chain has run (not queued yet, so I hold only one place in the queue):
  WP28-opt + WP16: test_pilot_landmarks.py, test_pilot_flyhere.py, test_pilot_stick.py (+ test_pilot_zoomout.py if the B04 group passed on 56ce7f9).
- Forecasts for merges still to come (trial merges in /tmp/vk/build/wt/I1-pre): REDS.md F1 (WP15B vs A2's stray-line port) and F2 (B01 conflicts with B02).

## Update 20:10Z: head 0051190 (WP16 undone by A1; + WP30 b15a337, + WP12B 0051190)
- No browser on 0051190: L01 ci.sh 1 broken (H38, REDS.md R2, clears with t4/A1-tour: trial 287b8d6 green), 21 expected; my sweep identical to base/3 (9 known); harness 6/6 green.
- Browser, 56ce7f9 group B04 (old script, 20:04Z): zoomout 5 passed, then test_frame_time_at_the_top FAILED median frame 66.6 ms (limit 60) with the zoom-wide layer at 0.39 ms, load average 13.7. Fixed-threshold frame timing under load: probably the machine, NOT called red. One rerun of that test is due (on the current head). pose and flyhere did not run (-x).
- Groups B09 (ticket 5) and B02+WP09 still to run on 56ce7f9.
- Next group on the current head when the chain is done: zoomout::test_frame_time_at_the_top (rerun), test_pilot_pose.py, test_pilot_flyhere.py (WP28-opt changes Fly here), test_pilot_hyperjump.py (WP12B; B01 later), test_pilot_stick.py (pilot.js changed by B04, B09, WP28-opt).

## Update 20:58Z: head 12013ea (+ A1-tour, N1, A8-rules, B01-recut, WP16, WP15B, SUN-1, A8-dark, A3-conftest, N3)
Green in the browser (I1):
- 56ce7f9: test_pilot_stamp.py + test_pilot_datahost.py 26 passed (B09). Still valid: no later merge touches pilot-stamp.js; pilot.js changed later (N1, WP12B, N3), so datahost is re-confirmed at the gate.
- 56ce7f9: zoomout 5 passed + 1 frame-time miss (machine); subfind 16 passed + R3 (the test, stale against B04).
No browser on every head so far: A1 runs ci.sh after each merge (green); my trials forecast clean merges.
Queued now on 12013ea, one --all run each (my runs 3 to 6 of 9):
1. flight: zoomout, pose, flyhere (B04, WP28-opt, WP12B, N1)
2. stick: test_pilot_stick.py, test_pilot_law.py (N1)
3. jump: hyperjump, graph, landmarks (WP12B, B01, B02, WP16)
4. sheets: sheet, firstscreen, lines3d, dark (B02, WP09, WP15B, A8-dark)
Left for the final gate (or my last 3 runs): test_pilot_subfind.py after R3's test fix; test_pilot_arrival.py + test_pilot_inspect.py (N3); SUN-1's Kuiper suites (tools/explore/repokuiper/test_repokuiper_galaxy.py, test_repokuiper_speed.py, verify_playwright.py, tools/explore/swarm/test_swarm_browser.py); test_highway_rules.py browser rules; the rest of WP01's train 3 list (back, perf, horizon, compass, offline, view+highway, darkfx, declutter, v2_guard, ide, parity), which no train 4 merge has met in a browser.

## Update 21:20Z: head 5d8926e (+ A8-rules2 2f6d21a tests only; + 683e2e3 I1's subfind hunk; + 5d8926e landmarks tap fix)
Browser results, I1, on 12013ea unless said:
- flight (zoomout incl. frame time, pose, flyhere): GREEN 20 passed (20:58Z, load about 14). Valid on 5d8926e (no later change to their files).
- subfind (with the R3 hunk, now 683e2e3) + arrival + inspect: GREEN 40 passed, 1 skipped (21:01Z). Valid on 5d8926e.
- stick + law: 40 passed, 3 failed (21:08Z, load 15 to 17): stick :756 settle 1.512 s vs 1.36 s bound; :793 both let go 1.646 s vs 1.45 s; :885 flight-feel effects all 0.0. node rules H22/H23/H31 pass on 12013ea (stop within 1.3 s in the law itself). Provisional reading: the machine (slow frames stretch a page-time settle, and the frame budget turns feel effects off). Rerun of the three alone queued (ticket 20, run 8 of 9) before anything is called red.
- jump (hyperjump, graph, landmarks): queued (ticket 18). landmarks must be run again on 5d8926e (pilot-landmarks.js changed after 12013ea).
- sheets (sheet, firstscreen, lines3d, dark): queued after jump. That is my run 9 of 9; anything more needs a grant or the final gate.

## Update 22:45Z: head d87de44 (Z1's freeze fixes: e3b7528 R4+R5, 62cdb35 no play layer, 8e1e13e landmark tap, 03ab704 R4 hunk, d87de44 R6 hunk)
- No browser on d87de44 (I1): A2 harness 6/6 green; my repros all hold: tour_hud (no arrival row over the card), tour_hud_control (row still shows with no card), dark_fold (no fold on an instant placement). ci.sh GREEN on 5d8926e plus my three hunks (0 broken, 18 expected).
- Browser, still to confirm in Z1's gate on the final sha: test_pilot_sheet.py (R4), test_pilot_declutter.py (R5; reachability was 1/1 with the hunk), test_pilot_dark.py (R6), test_highway_rules.py (R7 waits for A8b's probe), and a quiet rerun of stick :763 and zoomout :326 (R8, R9: the machine).
- My browser budget is spent (9 of 9).
