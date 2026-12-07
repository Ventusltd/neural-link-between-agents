# IG5: Drone View's browser tests on GitHub (report, 03:15Z, 7 December 2026)

Lane IG5, Opus. Order: INTEGRATE-18 (IG5), then the coordinator's follow-ups: PR 2's gate, the GridAtlas way, VR-1's
engine and walk previews, the live imagery question, the satellite picture sheet, and the Drone View 5 verdict.

## What is on cosmic main

One workflow file, `.github/workflows/drone-view-browser.yml`:
- 7fde555, pushed by Z1 at 00:04Z
- my five follow-up commits, pushed by the coordinator in 3573627 at 02:21Z, with the timer trigger removed for CVAA's
  self-terminating-loops rule
- the coordinator's cache-key fix, 9f1d886

On every push and pull request that touches Drone View, it runs:
- **Suites.** Every Playwright suite in the commit (45 on Drone View 5), in 6 parallel shards, on the same commit:
  Chromium as a phone (390x844, touch) and WebKit (Safari's engine), phone-sized cases only. A failed test runs once
  more on its own. If it then passes, it is reported FLAKY, by name, never as passed. Each failure is printed into
  the job log. Pillow and numpy are installed, because the suites measure pictures with them.
- **Walk (VR-1).** Grid Explorer's walk mode (globalgrid2050, energy-transition-simulator/latest) on a phone in both
  engines: load, ground drawn, Walk, thumbstick, arrow key, stop, eye 1.7 m up, back to Map, no page errors.
- **Live.** The public Drone View in both engines: Esri tiles counted, the credit must name Esri and never say
  "Imagery offline".
- **Sheet.** The satellite column of the picture sheet at ART-1's and TF8's fixed poses (Thorpe Marsh, Abham, Cleve
  Hill, the 275 kV line; 233 m tilt 12, 500 m and 2.5 km tilt 35), with real imagery. The build machine refuses
  imagery, so this is the only place these pictures can be made. Targets can be a page, a published generation or a
  git ref. Run workflow with what = sheet picks any targets.
- **Summary.** passed, FLAKY or FAILED by suite and engine, with tile counts.

It never blocks or slows the deploy and needs no secrets. Actions are pinned by commit.
**The way back:** revert the commits, or delete the file.

## Results

**Satellite: yes, in both engines.**
- The live page loaded 67 Esri tiles in Chromium and 55 in WebKit. Every one was HTTP 200, the credit names Esri,
  and nothing says "Imagery offline".
- Sheet run 47739367293, 72 of 72 cells ok:

  | generation | Chromium | WebKit |
  |---|---|---|
  | Drone View 5, 202612070246-a6ce9a7 | 207 Esri tiles | 188 Esri tiles |
  | 4c, 202612070149-a3a7650 | 207 | 198 |
  | live (4b), 202612070045-05bac4e | 163 | 163 |

  No tile failed. No cell was black (the darkest scored 0.226; black is over 0.97). No page errors.

**Drone View 5 against 4c, test by test** (details in /tmp/vk/build/IG5/DV5-DIFF.md):
- **Chromium** (run 47737099757 against fixed-rig run 47735034063, the same 4c tree): 21 inherited reds, 3 new.
  All 3 new reds have one cause. test_pilot_browser expects every pilot-*.js module to be registered when the page
  loads. Drone View 5's two new modules load later by design: pilot-ground.js above 9000 m, pilot-walkhere.js after
  3 s. Nothing shows on the page.
- **WebKit:** nothing new of Drone View 5's own beyond the new fuse_page suite's tap timing out. lines3d shows
  "towers 0" in WebKit, but it cannot be called new or old, because there is no fixed-rig 4c WebKit run to compare.
- **B06's two tile tests** pass in both engines.

**What made earlier runs red, and was not Drone View's fault (fixed):**
- Pillow and numpy were not installed on the runner.
- h37 needs a folder that exists only on the build machine.
- A WebKit browser cache saved on ubuntu-26.04 was restored on ubuntu-24.04, so WebKit could not start.
- The summary list was cut at 200 entries, which hid Chromium reds behind the dead WebKit's errors.
- 13 tests use Chromium-only DevTools, so they cannot run in WebKit.

**Inherited reds in Drone View itself** (also red on the build machine, or fail on any machine):
- gridnav_parity x6: Drone View and GridAtlas use different node ids, e.g. 'sub:sundon-substation-400' against
  'sub:sundon-substation'.
- h13: 275 kV draws at street height.
- dark: the toggle at 390x844.
- hud: contrast cases ("no glyph pixels").
- legibility x4, including --ga-glass redefined in pilot-highway.css.
- v2_guard g8.
- view: LiDAR shows in flight.
- vicinity: UKPN answers "timeout" instead of "error", because the code waits only 1.5 s.
- back: the fly-there button above the dock.
- hwy_perf: star-pose, and frame-time budgets measured on a runner with no GPU.

**WebKit timing:** across four runs, 7 suites flipped between passing and failing in WebKit. Chromium gave the same
results every time. The fixed waits in those suites were tuned on Chromium.

**Walk:**
- Chromium: 11 of 11 checks pass.
- WebKit: 10 of 11. The one failure is an uncaught error when Grid Explorer's EA LiDAR request fails "due to access
  control checks" (for GE1).
- The Walk button is 37 by 30 px, under a 44 px touch target.

## Waiting for a push

- **pkg/IG5 7d4e978** (`/tmp/vk/build/IG5/PUSH-ME`, workflow file only): a push never cancels another push's run, and
  the summary lists reds engine by engine.
- **pkg/IG5-gate**: makes PR 2's gate blocking, wired into IG6's jobs, plus verify-live. I do not recommend pushing
  it now:
  - it must be rebuilt on today's explore-code.yml;
  - test_pilot_pylons.py is FLAKY in both engines, so a blocking gate would stop deploys at random.

## Facts for other lanes

- Pylons (test_every_browser_check_passed) is flaky on GitHub in both engines (ART-1, N4).
- The module contract test needs a rule for lazy modules (TF1, GE1, the owner of test_pilot_browser).
- test_pilot_tiles' third test would run on GitHub with PILOT_OLD_REF set to a commit before B06.
- Browser runs used on the build machine: 3 of 3.
