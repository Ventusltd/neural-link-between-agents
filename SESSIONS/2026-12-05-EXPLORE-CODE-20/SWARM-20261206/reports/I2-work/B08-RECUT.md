# B08 re-cut (I2): t4/B08-recut @ d99cac4 on train/4-pre 56ce7f9 (to be re-cut last on train 5: NEXT.md step 12)

Held: merge it last (PILOTJS.md, "B08 lands last"); I2 re-cuts it on that head.

## Commits
1. 9665386, 6a40992: B08's own two test commits (test_pilot_gridoff.py, test_pilot_events.py), messages kept.
2. 350026a: B08's pilot.js hunk, three-way, no conflict.
3. c5c2960: B08's inject.py hunk. Conflict: train 3 had added 'highway', 'view' to the literal tuple B08 replaces.
   B08's side kept: the order read from pilot.html holds the old order plus arrival, back, compass, offline, stamp; it only
   places untagged modules, so the built page is unchanged.
4. a187207: B08's 22 module hunks, all clean. pilot-graph.js.on-WP03.diff not applied (the same change for another base).
5. e8c7682 (I2, pilot.js): core table declares data:host, data:fail, places (WP03 / B09 sends after B08 was cut).
6. 14c7f55 (I2, modules): declarations for star:pose, view:compose/change/set, highway:focus, gridatlas:ready,
   build:newer, stick:hover, subfind:near, zoomout:back; groups for hwy-beacons ('grid') and view-dim ('ground');
   pilot-offline.js fallback names the new GridAtlas host.
7. 7169049 (I2, B08's test): ratchet; pilot-stamp.js's own build.json allowed (not GridAtlas data); 'sheet' struck off KNOWN_DEAD.
8. 85e8a83 (I2, pilot.js): B08's ink counter called the canvas methods it captured, so a test that patches
   CanvasRenderingContext2D.prototype later saw nothing (WP15's twin counter: 0 calls where 144 were made, making
   test_pilot_lines3d.py's GRID-off check pass for nothing and its control fail). It now calls through the prototype.
9. 94efabc (I2, compass-glue.js): B08's compass hunk edited the generated pilot-compass.js; the same change is now in its
   source, and pilot_compass.py regenerates the hunked file byte for byte.
10. 741a5fe (I2, tests): test_pilot_highway.py and test_pilot_horizon.py checked inject.py's literal tuple; they now check
   the same names consecutive in the computed order. Ratchet 1,446.

## What B08 no longer does (said plainly)
- It no longer keeps pilot.js under 1,300 lines. The limit is now a ratchet at the count of the tree it lands on
  (1,446 on 56ce7f9; about 1,781 if it lands after N1, N2 and B06): never raised, lowered as code leaves the core.
- It never moved the places layer out of pilot.js, and does not now (its READY said so).
- It does not remove the dead `P.x &&` guards (its READY said so).

## Checks
No-browser tier on 741a5fe: no failure the candidate lacks. test_pilot_events.py 8 passed, test_pilot_static.py 96.
A2's harness: stray line 13 passed; I2's check /tmp/vk/build/I2/checks/b08_runtime.mjs 7 passed (no undeclared-event
warning at run time: before commits 5-6 there were 12, which test_pilot_gridoff.py fails on; PILOT.grid defaults;
every layer grouped; GRID off draws nothing in a grid layer). A8's node rules unchanged (6 passed, 12 expected, none broken).
Needs other owners: A8 one word (FOR-A8.md: qa-probe group 'ui', else A2's H13 and H17 report a warning); A2's
self-check reads inject.py's tuple (FOR-A2.md).
Note for WP08 / the coordinator: once test_pilot_gridoff.py is in the tree, gate.sh A sends it to the browser for every package (RULES.md).
11. 790b536 (I2, B08's test): test_pilot_gridoff.py read the voltage colours of before the view fold; now read from pilot-grid.js.
12. d99cac4 (I2, pilot.js): the undeclared-event check waits for window load (the parser may fire ready between script tags). Ratchet 1,447.

## Browser runs (I2's budget: 2 of 3 used, 1 left, kept for the final re-cut on train 5)
- Run 1 on 741a5fe: test_pilot_lines3d.py all passed (WP15's twin counter works with the ink fix); test_pilot_gridoff.py
  failed at "every voltage colour inked with everything on": {} (the stale palette; fixed in 790b536).
- Run 2 on 790b536, test_pilot_gridoff.py alone: every drawing check passed (all on, all off, 400 kV alone, PILOT.grid.set
  from outside); failed only on the run-time warnings "undeclared event highway:focus / highway:set" (the timing; fixed in
  d99cac4, proved on the harness: no warning from the modules, and an undeclared name still warns). Not yet re-run in a browser.
