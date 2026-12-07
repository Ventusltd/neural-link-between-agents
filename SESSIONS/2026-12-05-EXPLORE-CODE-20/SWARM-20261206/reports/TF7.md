# TF7: steering by hand to a target, then walk navigation

Lane TF7, 7 December 2026, 00:12Z to about 03:05Z by the machine clock. At 00:4xZ the theme changed from "Steering compass to a target by hand" to walk navigation (VR-1, owner addendum 59).

## Part 1: steering compass (filed as notes when the theme changed)
Measured with A2's harness and a new journey, headless/journeys/steer_by_hand.mjs (pkg/TF7 c18c79c, local only). The scripted person goes full ahead once facing the target and lets go when told it is below.
- train/5-pre 42d85f6 with N6's hunks (they applied clean): "180 checks passed". Thorpe Marsh, Cleve Hill and Abham alike, 60 and 20 fps the same:
  - every flight arrives with 1 touch, 0 m overshoot and the target readable at every look;
  - 2 km out (300 m up): 26 s;
  - 20 km out (2 km up): 80 s by stick, 60 s by pad;
  - 200 km out (10 km up): 400 s by stick, 213 s by pad.
- live 7fde555: there is no steering line (expected: it comes with train 5). With the tape bug alone, the person passes 12 to 74 m from the place and overshoots by 43 to 423 m.
- Finding: by stick at 10 km up, train 5 is about 30 % slower than live (200 km took 400 s on train 5 against 280 s on live). This needs a ruling on whether it is meant. Not a vaccine: no ruling on the intended speed yet.

## Part 2: walk navigation (Grid Explorer 202612062324, mod/walk-fps.js)
The build's own code was run unchanged in node against a stand-in map, then checked in Chromium at 390x844 with touch.
- Four faults:
  1. Drone, Walk or Map pressed while walking left the walk on.
  2. Keys 1, 2 and 3 were swallowed while walking.
  3. Leaving the walk always landed at zoom 18.5, pitch 70. From Map mode that is street level with the stick still at 300 m/s.
  4. V pressed twice quickly lost the map's zoom limit.
- The fix package is READY: /tmp/vk/build/TF7/pkg-walk-switch, with one diff on the published file and one stacked on TF4's diff.
  - Test before: "7 passed, 6 failed". After: "13 passed, 0 failed", at 60 and at 20 fps.
  - Browser: "fixed PASS, orig FAILS as expected".
- Not small, for GE1: nothing in the walk points to the nearest pylon or substation, or gives its distance.
- Not a vaccine: Grid Explorer has no CVAA hook; test_walk_nav.mjs holds the four faults.
