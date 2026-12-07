# TF3 report: study any spot (TESTFIX-20), train/4c-pre check (addendum 52), lesson S11 (addendum 53)

## 1. Study any spot: pkg/TF3-1 f9be466, READY for I3 (/tmp/vk/build/TF3/READY)
The owner asked to "study any spot on the map". Before this, a tap on bare ground showed only coordinates and Fly here.
Now a tap on bare ground, or a long press, opens one card, "This spot". It gives:
- the OS grid reference, how far it is from you, and the ground height ("Ground height unknown here" where the terrain is not known);
- the nearest three substations, each with its voltage (or "voltage not stated"), straight-line distance and direction, plus the nearest at
  275 kV or above when none of the three is;
- the nearest line or cable of each voltage that is switched on; a voltage that is off says "Not checked", never none;
- REPD projects within 5 km, with status and size ("Status not stated", "MW not stated"). If the register is not loaded, the card says so
  and adds "not the same as none nearby";
- Fly here and Steer here on every row, and "Straight-line estimate, not a route. Illustrative public data, not live."
- No new button on screen. It fetches nothing of its own and loads 2 s after the first picture (pilot.html hunk for WP01).
- The goto chip is folded into the card, keeping everything the chip showed. A double-tap still flies, and a tap on an asset still opens that asset's own card.

Tests:
- headless journey `headless/journeys/spot_study.mjs`: "30 checks passed", at 60 and 20 frames a second;
- `test_pilot_static.py`: "124 passed";
- on real GridAtlas data at Thorpe Marsh and Abham (headless): the rows are right, e.g. Abham Substation 400 / 132 kV, 2.0 km south;
- ci.sh on the check tree: RED, 7 broken. None of the 7 is in a TF3 file. The 4 pytest reds also fail on train/5-pre d4702e0 without TF3. Details are in READY.

## 2. train/4c-pre 39fcfe3 check (addendum 52)
One browser run (390x844, touch) at Thorpe Marsh 400, 1.5 km east of it, Thorpe Marsh 275, Abham, and 2 km north of Abham. Log line: "5 spots on 4c, 2 on tf3; errors: 0".
- Pylons: green. The layer was active at all five spots, with 45 to 77 towers standing in the 10 km window and 0 to 32 drawn in view. No page errors.
- Card: a tap on bare ground gives the chip; a tap near a line opens the line card.
  Small red 1: after an instant flight to another place, the old asset card stays open. The Thorpe Marsh 400 kV line card was still showing at Abham.
  Small red 2: the "‹ Map" button overlaps the card's caption at 390x844.
  Both were sent to the coordinator and I3. not a vaccine: needs a browser (layout) / one-off.
- Ground: not verifiable here. The sandbox proxy refuses the satellite and terrain hosts (17 tiles asked, 0 came back), so it says "Imagery offline". This needs a check on a real network.
Screenshots: /tmp/vk/build/TF3/shots/; data: /tmp/vk/build/TF3/verify4c.json.

## 3. Lesson S11 committed: school/GA-S11.md (ee50313)
GridAtlas retired 21 one-off workflows. Each hard-coded a release id, ran on its own cron or carried an expired mission window, because every AI session built a new driver it could not see the last one had. It now keeps a frozen list of workflows checked by a lint. Drone View today: one workflow rebuilds from main every night, with no pointer, and the night's drivers sit outside cosmic. The lesson outlines a `drone-view-workflow-budget` vaccine.

## Context helper
SW/context/study-any-spot.md is kept (e9eba39). The hourly summary was sent as a ledger note.

## Findings
- No asset card is closed when an instant flight reaches another place. not a vaccine: browser-only behaviour; owner core (WP01).
- Lines are read through the grid layer's test hook. A grid:lineQuery event in pilot-grid.js would be the contract form. not a vaccine: a design follow-up.
