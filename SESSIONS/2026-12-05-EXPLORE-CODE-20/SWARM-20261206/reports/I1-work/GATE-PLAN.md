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
