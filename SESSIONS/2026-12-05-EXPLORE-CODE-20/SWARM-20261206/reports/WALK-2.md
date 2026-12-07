# WALK-2: Grid Explorer walk mode, second round (VR-1 part C, after GE1)

Lane WALK-2 (Opus), 7 December 2026, about 02:11Z to 05:00Z by the machine clock. Continues GE1's walk work.

## What there is now
- **globalgrid2050 PR #259**, branch `walk2/ets-walk-followup`, head d00b4c52. **The coordinator merged it at 03:15:05Z as ed931ebb.**
  - It adds a new dated candidate, `energy-transition-simulator/202612070220`, a child of `202612070054`.
  - Only `mod/walk-fps.js` and `mod/substations.js` differ.
  - Every dated tree already in main is untouched. `latest/` and the homepage still open `202612062324`.
  - Guard: "Protected release trees verified: 15", on origin/main too. GitHub checks on d00b4c52 were green: size-guard, gate and preserve-grid-explorer.
  - The Pages build and deploy for ed931ebb succeeded. The run's one red job (Agent8 V9.22 MAP acceptance) was red on 1c917b24 too and is not Grid Explorer.
  - Served bytes are not checked here: the proxy refuses globalgrid2050.com (403). For a check from outside: walk-fps.js sha256 3a7d7679c758ff8e...c424f0.
- MERGE-ME says merged, with the follow-ups.

## The four items
1. **The drift after a cancelled touch** (GE1: 0.06 m served, 0.16 m candidate).
   - Why: the stick was not stuck; the cancel resets it at every frame rate. `tick()` capped the frame time at 0.1 s and eased the speed by that capped time. Below 10 frames a second the walk's clock ran slow, so the designed 0.8 s stop stretched to 8 s at one frame a second. Software GL here draws 1.5 to 2.
   - Node replay of GE1's B2: 0.043 m in the 2 to 3.5 s window at 1 fps, the same order as the browser.
   - Fix: TF4's. The speed eases by the real elapsed time (at most 1 s); the step stays capped.
   - Evidence: node 0.000 m at 60 down to 1 fps, still within 0.8 s. Browser run 1: 0.063 m on 202612070054, 0 m on 202612070220.
   - Declared limit: below 10 fps the pace is still slow (0.14 m/s at 1 fps) and the coast shorter. The plan for a later build (TF4's three points): sub-steps with per-step easing of speed and eye, plus input timed by its events.
2. **Hold the eye at 1.7 m: yes, decided on evidence.**
   - MapLibre 4.7.1 stops at zoom 24, so on 390x844 it cannot place the camera nearer than 3.70 m to the centre (4.09 m on 430x932).
   - Below pitch 62.6 degrees (65.4 on 430x932) it lifts the camera instead of tilting it. Browser run 1, 202612070054: 2.084 m at pitch 55 and 1.760 at 60 on 390x844; 2.305, 1.954 and 1.820 at 55, 60 and 62 on 430x932.
   - Cost of holding: the nearest ground in view moves from 1.58 m ahead (raised eye, pitch 55) to 1.65 m (1.7 m eye, 62.6 degrees). Almost nothing is lost, and the eye no longer floats up 0.4 m when you tilt down.
   - TF4's floor (`acos(eye / d24)`, following slopes) is taken verbatim. Browser: 1.698 to 1.712 m at every pitch on both sizes; the look is held at 62.1 and 64.9 degrees when 55 is asked.
   - It is the one narrower behaviour, and it is declared in PRESERVATION.md and the PR.
3. **The bar's Walk** stays the 10 m/s glide, unrenamed. Below, for the morning note.
4. **GE-WALK-STUDY bugs**:
   - Bugs 1 to 10 were fixed in 202612070054.
   - Bug 11 (only some things solid) is fixed here: designs, tables.js tables, substation fences (from outside only, because Walk here at a substation starts inside and there is no gate) and pylon legs (four footings about 1 m square; you can walk between them). The word under the cross says "table", "fence" or "pylon leg".
   - Bug 12 (standing on the open terrain tiles, not lidar-stream's 1 m DTM) is not changed. Standing on LiDAR while MapLibre draws the open tiles would put the eye out of step with the drawn ground, and below it in places. The route is LiDAR as the drawn terrain where measured (LIDAR-1 and TF1). MapLibre 4's 85 degree pitch cap remains.

Also taken, with credit:
- TF7's way back: leaving first person returns to the view you walked in from, not a fixed zoom 18.5 and pitch 70. TF7's other three faults were already fixed in 202612070054.
- A nearest line, after TF7's finding: under the cross, the nearest pylon and substation with voltage, straight-line distance and direction. It says how a tower's position is known, and gives no names. Pylons come from every tower the pylon layer places within 3 km, not only those drawn in view.

## Tests (each by its own summary line)
- Node, the real walk-fps.js on stand-in maps:
  - TF4's walk controls: "14 passed, 0 failed" at 60, 20 and uneven (202612070054: "12 passed, 2 failed").
  - TF7's navigation, its harness with once('moveend') added: "13 passed, 0 failed" at 60 and 20 (202612070054: "12 passed, 1 failed").
  - WALK-2 solids: "9 passed, 0 failed" (202612070054: "3 passed, 6 failed").
  - WALK-2 nearest: "8 passed, 0 failed".
  - TF20's unknown ground: "10 checks passed".
- Browser run 1 (headless Chromium, 390x844, touch, routed network): "12 passed, 1 failed".
  - The FAIL is my harness: the way-back check read the recorded centre distance 0.0 as missing (`0.0 or 99`). The recorded values pass: pitch 60, zoom 16.5, centre 0.0 m, zoom limit 20.
- Browser run 2 (the merged bytes, real GridAtlas data): "10 passed, 0 failed".
  - Pylon leg (132 kV): stops 1.30 m short of the leg's centre and says "pylon leg" (202612070054 runs 3.46 m past it). Between the legs it passes.
  - Substation fence (mapped footprint, 827 m away): stops 1.38 m in and says "fence" (202612070054 runs 5.3 m in).
  - Nearest line: "nearest pylon 132 kV, 25 m ahead (assumed at a mapped vertex) · straight-line distances"; the page's own measure gives 25.0 m.
  - B2, sampled every frame: 0 m.
- Browser run 3 (the merged bytes, run 1's probes with the check fixed): "13 passed, 0 failed".
- TF4's test at slow rates on the final file: 11/14 at 5, 2 and 1 fps. The 3 are the declared pace limit and fail on 202612070054 too (7/14 and 6/14).
- WebKit: IG5's workflow (cosmic run 47737099757) ran the walk journey on the served 202612062324. Every walk check passed in WebKit. Its one failure is a page error from lidar-stream's EA WCS request (an access-control failure in WebKit only).
  - This candidate can run there only after merging, with walk_build=202612070220, because the walk job checks out main.
- Not seen on a physical phone.

## For the morning note (the bar's Walk)
- **What it is.** The bar's Walk, Drone and Map buttons move the map camera at 10, 60 and 300 metres a second. "Walk" is a fast glide near the ground, not a walk.
- **Where the real walk is.** View > First person (or the V key): eye at 1.7 m, 1.4 m/s, a run at 6 m/s from the thumbstick's rim, and solid tables, fences and pylon legs. Drone View's "Walk here" opens it directly.
- **If you say yes.** The bar's Walk could be renamed (for example "Glide") or made to open first person. Nothing else changes.
- **What you need to do.** Nothing, tonight: the candidate keeps the name.
- **Recommended.** Rename it "Glide" in the next dated build and keep its speed, so nothing is lost.

## Findings
1. The drift was a slowed clock, not a stuck input (above). vaccine filed: none; not a vaccine: Grid Explorer has no CVAA hook; TF4's test_walk_controls.mjs holds it (the cancelled touch at 60 to 1 fps).
2. In WebKit, lidar-stream's EA WCS request fails access control and surfaces as a page error (IG5 run 47737099757, served build). Not investigated; it is for LIDAR-1 and TF1. not a vaccine: a browser-engine network behaviour that only a WebKit run can see.
3. My harness read 0.0 as missing in one check (run 1). I fixed the harness, and the withdrawn run 2 ticket was re-asked with the fix (no run spent). Run 3 passed with the fixed check. not a vaccine: a one-off in a test script; the lesson is below.
4. neural.py refuses binary files, so the browser pictures stay in /tmp/vk/build/WALK-2/walk/. Reported, not worked round. not a vaccine: a tool rule, not a product fault.

## Follow-ups (not mine to do)
- I3 / GE1's Drone View package: `HUNKS/pilot-walkhere.js.to-202612070220.diff` (in /tmp/vk/build/WALK-2) switches "Walk here" to this build. GE1's node test: 6 passed with it.
- IG5 / Z1: dispatch drone-view-browser with what=walk and walk_build=202612070220, to see this candidate in WebKit.
- Owner: promoting 202612070220 to latest/ is his call, after a look on a phone.

## Way back
`git revert -m 1 ed931ebb`. That removes the folder, its versions-list line and its identity. Nothing else points at it.

## Files
- Tests in Neural, reports/WALK-2-work/: test_walk_solid.mjs, test_walk_nearest.mjs and probe_cancel_drift.mjs (they use TF4's walkharness.mjs, in reports/TF4-work/walk/); test_walk_nav.mjs with tf7harness.mjs (TF7's harness plus once('moveend')); browser harnesses test_walk2.py and test_walk2b.py; the run logs.
- Worktree /tmp/vk/build/wt/WALK-2; lane folder /tmp/vk/build/WALK-2.

## Lesson
In a Python check, `value or default` turns a measured 0.0 into the default. Use an explicit None test. A distance of 0.0 m is a result, not a missing one: unknown is never zero, and zero is never unknown.
