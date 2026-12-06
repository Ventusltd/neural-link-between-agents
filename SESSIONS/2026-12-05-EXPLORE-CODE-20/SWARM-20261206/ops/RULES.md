# Build rules (gate keeper WP08 / INT-3) - binding for every cosmic builder

Machine: 2 cores, 7 GB. One browser suite at a time, machine-wide. The gate is the bottleneck, not you.

## Your worktree
- `/tmp/vk/build/wt/<WP>` on branch `pkg/<WP>`, created from `base/1` (1c84d43, stage 2 commit on dd15421).
- Missing or broken? `/tmp/vk/build/bin/mkwt.sh <WP>` (idempotent; uses newest `base/<n>`, else origin/main).
- Commit locally on `pkg/<WP>` only. **Never push.** Never touch `main`, `hwy-integration`, `train/*`, or `/home/claude/cosmic` itself.
- Hot files (only WP01 edits): `pilot.html`, `inject.py`, `pilot.js`, `test_pilot_static.py`, `LICENSE-MANIFEST.md`,
  `NAVIGATE-CONTRACT.md`, `docs/GRID-HIGHWAY-NAVIGATE-API.md`. Need a line? Write `/tmp/vk/build/<WP>/HUNKS/<file>.diff`, name it in READY.
  `pilot-sheet.js` belongs to WP09: hunks only.

## Running tests
- Browser (Playwright) tests: **only** through `brun.sh`, your own test file, with `-x`, 390x844 where the test allows:
  `cd /tmp/vk/build/wt/<WP> && /tmp/vk/build/bin/brun.sh <WP> python3 -m pytest -q -x tools/explore/theme/test_<yours>.py`
  brun.sh waits while an integrator gate runs (`locks/GATE`), takes `locks/browser.lock` (flock), runs under `nice` + `timeout 600`,
  logs to `/tmp/vk/build/<WP>/runs/`. Exit 124 = timeout = **failure, not a retry**. Who holds the lock: `cat /tmp/vk/build/locks/browser.holder`.
- Budget: **3 browser runs per package**. A 4th needs a word with WP08. Lean on static and node-level checks.
- No-browser checks need no lock but run under nice. Tier A in one command:
  `/tmp/vk/build/bin/gate.sh A /tmp/vk/build/wt/<WP> [tools/explore/theme/test_<yours>.py]`
  (node --check on changed .js, py_compile on changed .py, test_pilot_static.py, test_gridnav_core.mjs, then via brun.sh:
  `test_pilot_gridoff.py` and `test_pilot_events.py` once they exist in your tree (every package, coordinator 16:09), then your test).
  Preview without running anything: `GATE_DRY=1 /tmp/vk/build/bin/gate.sh A <tree> [your test]`.
- Never run a full suite, `pytest` on the folder, or `-n`. Never start Chromium outside brun.sh.
- Suites take the theme from their own folder; from elsewhere set `PILOT_THEME=<tree>/tools/explore/theme`
  (perf: `HWY_THEME`, parity: `HWY_PILOT_THEME`, arrival lane copy: `THEME=... ARRIVAL_TREE=`).

## Finishing
1. Rebase onto the newest `base/<n>` (`git -C /tmp/vk/build/wt/<WP> tag -l 'base/*'`), re-run tier A.
2. Write `/tmp/vk/build/<WP>/READY`: branch sha, files changed, test command, result, hunks wanted.
3. `/tmp/vk/build/bin/enqueue.sh <WP> "one-line note"` - appends to `/tmp/vk/build/QUEUE.tsv` (append only; never edit it by hand).
   Refuses without READY, with uncommitted tracked changes, or when not on the newest base.
4. WP09 squashes to one commit per package on `train/<n>` and runs `gate.sh B|C`. A red package is dropped and sent back.

## Push guard
`/home/claude/cosmic/.git/hooks/pre-push` (local, shared by every worktree) refuses any push unless
`COSMIC_PUSH_HOLDER` equals the first word of `/tmp/vk/build/PUSH.lock` (now `WP01`). It also refuses force (non-fast-forward)
pushes and branch deletions. The holder pushes with `COSMIC_PUSH_HOLDER=WP01 git push ...` and logs `PUSH-LOG.md`.
Source of the hook: `/tmp/vk/build/bin/pre-push.hook`.

## Integrators
- `gate.sh B|C <tree>` takes `locks/GATE` (exclusive; builders' brun.sh waits behind it), logs to `/tmp/vk/build/gate/<label>/`
  (`GATE_LABEL=train-3` etc.). B = all-tree static + gridoff + events + sheet + declutter + drawcalls + owner-rules test (`test_highway_rules.py`, R1-R21,
  run without -x so every rule reports) + tests of changed modules (pilot-X.js -> test_pilot_X.py). C = B + Highway set
  (flyhere horizon lines3d graph zoomout hyperjump compass offline arrival perf[HWY_PERF_STRICT=0] parity). Files not yet in the tree are skipped.
  `GATE_DRY=1` lists the steps without taking GATE. Tier lists live at the top of the suite section in gate.sh (A_COMMON, B_COMMON).
- Known red on base/1 (1c84d43), measured 16:00Z: `test_pilot_declutter.py::test_contrast_at_rest_and_in_sheet[sat]` -
  `span.p-darkfx-cap` ("Moving dashes are decora...") 1.2:1 over bright imagery (needs 4.5). WP01's gate on 5167a01 (addendum 4
  default) had declutter green (21 passed), so expect it to clear once base/2 includes 5167a01. Builders on base/1 who see only this
  failure in declutter: not your fault; say so in READY.
- Also red on 5167a01 in WP01's gate 2 (see /tmp/vk/build/gate/2/): parity 6 failed (non-strict), perf 1 failed (HWY_PERF_STRICT=0), test_ide 1 failed then green on re-run.
- Stale `locks/GATE` after a killed gate (kill -9): check the pid inside, then remove it.

## Suite timings (one run each; seconds inside pytest, add ~3 s start-up; wall time in the queue is extra)
Sources: WP08 runs on base/1 via brun.sh (W), WP01 gate 2 on 5167a01 (G), builder runs in locks/browser-runs.tsv (L).

| Suite | Tests | Seconds | Source | Tier |
|---|---|---|---|---|
| test_pilot_static.py (no browser) | 87 | 1 | W | A |
| test_gridnav_core.mjs (no browser) | 26 checks | <1 | W | A |
| test_pilot_sheet.py | 14 | 38-40 | W, G | B |
| test_pilot_declutter.py | 21 | 161-163 | W, G | B |
| test_highway_rules.py | R1-R21 | ~250 | L (WP10) | B |
| test_pilot_flyhere.py | 6 | 36 | W, G | C |
| test_pilot_horizon.py | 9 | 12 | G | C |
| test_pilot_lines3d.py | 8 | 11-21 | G, L | C |
| test_pilot_graph.py | 8 | 1 | G | C |
| test_pilot_zoomout.py + test_pilot_hyperjump.py | 15 | 102 (hyperjump alone 44-54) | G, L | C |
| test_pilot_compass.py | 4 | 11 | G | C |
| test_pilot_offline.py | 6 | 16 | G | C |
| test_pilot_arrival.py (lane copy) | 9 | 28 | G | C |
| test_pilot_hwy_perf.py (HWY_PERF_STRICT=0) | 6-7 | 34-63 | G, L | C |
| test_gridnav_parity.py | 23 | 25 | G | C |
| test_pilot_gridoff / events / drawcalls | - | not yet in any tree | - | A / A / B |

Totals: tier A about 5 s plus your own test. Tier B about 8 min of browser time plus changed-module tests.
Tier C about 12 min of browser time. The other suites (bng, dark, darkfx, hud, stick, ...) were not timed, to keep the slot free:
every brun.sh run is logged with its seconds in `/tmp/vk/build/locks/browser-runs.tsv`, so read times there.
Observed queue: at 16:00-16:20Z, with ~12 builders, a brun.sh call waited 5-10 minutes for the slot. Plan for it.
