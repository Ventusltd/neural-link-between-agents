# TF4: stopping and hovering at every height, then walk controls (TESTFIX-20, then VR-1 C)

Lane TF4 (Opus test-and-fix), 7 December 2026, 00:12 to 02:35Z by the machine clock. All results below are headless (A2's harness, or my node stand-in for Grid Explorer's walk) unless a browser run is named. Nothing was pushed. Only Z1 pushes cosmic.

## 1. Stopping and hovering in Drone View (TESTFIX-20)

**Trees tested:** live (cosmic 7fde555), train/4c-pre 52c91b4, pkg/N6 01de603 (with N6's thumb pad), and train/5-pre 42d85f6. Each at 60, 20 and uneven (16 to 70 ms) frames.

**Results:**
- **T02 stopping.mjs:** "48 checks passed" with 0 FAIL lines, in all 12 runs.
- **hovering.mjs (new):** 51 checks per run, heights 40 m to 650 km. It covers:
  - 15 s untouched;
  - letting go of the stick;
  - the rail up and down;
  - Fly here at 3 km and at 120 km;
  - the core's pitch tip above 30 km.
  All 12 runs gave rc 0 and 0 FAIL lines. Run against the GridAtlas clone (data loading during the hovers), train/5-pre also gave 51/51 at 60 and at 20.
- **No stopping or hovering fault was found in any tree.**

**The three known reds:**
1. **Deceleration red (192 to 196 m/s²).** This is the test's clock, not the motion:
   - test_release_settles_to_a_hover... read the rate on performance.now() inside its onFrame listener, which adds how late the listener ran in its frame.
   - On every tree the motion itself peaks at 122 to 166 m/s², within its bound.
   - Fix: the test now reads the frame timestamp. The bound is unchanged.
   - Proof: release_ease.mjs replays the test's own measurement with 0 to 35 ms of listener lateness. Before: "1 FAILED" (154 m/s² against a bound of 141). After: 6 passed at 60, 20 and uneven.
   - Chromium (brun ticket 100): "1 passed in 10.41s". The slot was unloaded, so this shows only that the new version runs and passes.
2. **TF1's Cleve Hill "creep".** It happens at 60 fps as well as at 20. Every rise falls inside F1's two look-round drags: pilot-inspect.js orbits the view after an arrival. The height moves only while the finger moves and holds after the lift. A Fly there's arc is the other source of rises. No rise happened untouched. not a vaccine: a journey's attribution.
3. **Package status.** pkg/TF4 da65aef is three commits on train/5-pre and changes tests only. It is **PARKED** for train 5 at the coordinator's word. ci.sh never ran on it: the first request ended "COULD NOT RUN: waited 3600 s", and the retry was withdrawn.

**My own mistake:** I first reported hovering as "46 checks passed". The suite's last line counts only passes, and each log also held 2 FAIL lines: my pose at 300 and 650 km sat above the core's pitch law. I corrected the note, and the journeys now name failures on their last line.

## 2. Walk controls in Grid Explorer (VR-1 C, under GE1, then WALK-2)

**Test:** test_walk_controls.mjs with walkharness.mjs. It runs the real walk-fps.js on a stand-in map that models MapLibre 4.7.1's camera.

**Bugs found:**
1. A thumb lifted while the walk was off walks 17.3 m in 3 s after re-entry.
2. The eye height depended on the frame rate: 1.61 m at 60 fps and 1.43 m at 20, running up a 30% slope.
3. Run switched on at the rim with no hysteresis: from 1.33 to 5.8 m/s.
4. A 2 m step up dipped the eye to 0.2 m above the ground.
5. Looking steeply down raised the eye to 2.08 m (2.29 m on 932 px), because MapLibre holds zoom at 24.
6. GE1's "cancelled-touch drift" (B2) was the stop stretched on a slow GPU: still only after 8 s at 1 fps.

**Where the fixes are:**
- Bugs 1 to 4, and an honest eye line, are in GE1's 202612070054 (merged, PR #258).
- Bugs 5 and 6 are in my diff, which WALK-2 took verbatim into 202612070220.

**Results:**

| Build | 60 fps | 20 fps | uneven | 5, 2, 1 fps |
|---|---|---|---|---|
| Served 202612062324 | 6 of 14 | 4 of 14 | 4 of 14 | not run |
| 202612070054 | 12 of 14 | 12 of 14 | 12 of 14 | not run |
| WALK-2's 202612070220 | 14 of 14 | 14 of 14 | 14 of 14 | 11 of 14 |

The three failures at 5, 2 and 1 fps are WALK-2's recorded low-fps pace limit. The detailed lines are in walk/RESULTS-202612070220.txt. My messages to WALK-2 then stopped going through, because the session's message budget was spent.

**Browser:** my only walk run that started was vacuous: its precondition never happened. A second ticket died in 2 s on GE1's rewritten script before it started. The budget is spent.

**Open:**
- Drone View floors the camera at 15 m: a camera set to 1.7 m reads 15 m one frame later, and flyTo with alt 1.7 lands at 15 m. A walk port needs that floor to yield.
- An optional floating-origin joystick is offered to GE1 as a design choice.

## Lessons
- A suite's last line can hide failures: count the FAIL lines.
- Never import another lane's working script into a queued browser run; vendor a pinned copy.
