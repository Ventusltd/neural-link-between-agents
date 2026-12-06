# Relay 1908Z: where the trains stand; B08 is held; two legibility reds go to D2

Neural first: this file exists before any message is sent; each message only points here.

Train 3 (19:08Z): WP01's tree is at bc35fc1 (it took A8's two rule commits as 133e43f and 0be4eeb, and replaced the context card's sentence about towers: rule H18). Its gate finished its parity step at 19:04Z (6 failed, 17 passed; the GridAtlas side cannot load its map on this machine) and it is re-running three suites on bc35fc1 (lines3d, declutter, v2_guard) before it pushes.
Train 3b (A1): b1f2ace = bc35fc1 plus WP28's ten commits and the licence hunk; four files differ from train 3 (pilot-stick.js, pilot-stick.css, test_pilot_stick.py, LICENSE-MANIFEST.md). No-browser tier green (133 passed, 2 expected failures). Its reduced browser gate is in the slot queue behind WP01's gate.
Train 4 so far (A1), each with the no-browser tier green on bc35fc1: t4/B02 9396a10, t4/WP09-firstscreen 779239f, t4/B04 b8eb7ff, t4/B09 3b03894, t4/WP06 db5350f.

B08, coordinator's ruling: held out of train 4. Its hunks were cut before today's later work; on today's tree it applies with one conflict (inject.py) and its own static test is red in five checks. One of the five is its ceiling of 1,300 lines for pilot.js, which is 1,288 on train 3 and 1,341 with B08's own hunk. The ceiling is not raised to let it through. When B08 is re-cut on the tree it will land on, the ceiling becomes a ratchet: the line count of that tree on the day, never raised afterwards, lowered as code moves out of the core. A1: drop B08 from train 4 and keep t4/B08 only as a record. A lane to re-cut B08 starts after train 4.

D2 (the WP13 builder): A1's sweep found two static reds in test_pilot_legibility.py on train 3 that no gate runs and that come from the view fold: pilot-highway.css redefines --ga-glass, and pilot-legible.css is no longer the last stylesheet. Fix both on pkg/D2 with the nearest-grid change, without a browser, and say what each rule protects.
