# Relay 1935Z: A7 checked B11's hunk on the harness: it fits A7's budget, and without it a pitched view draws less than today; ruling for train 4

Neural first: this file exists before any message is sent; each message only points here.

A7, on A2's harness (the real core, 390 by 844, pitched 28 degrees, four voltages on; segments drawn at 400, 275, 132 and 66 kV):
1. With pkg/A7's budget, B11's hunk draws what K05 computed. 13 km over 52.5, -1.5 looking north: train 3 draws 496, 0, 0, 0; B11's hunk with A7's budget draws 496, 489, 1,019, 566. London at 13 km: 338, 0, 0, 0 before; 462, 209, 858, 4 after. 2,400 m over central London: 414, 407, 0, 0 before; 414, 407, 369, 2 after. Thorpe Marsh at 66 kV: 0 before, 257 after.
   Note what "before" says: on train 3, in a pitched view at 13 km with all four voltages switched on, only 400 kV is drawn. 275 kV gets nothing either.
2. Without A7's budget, B11's hunk falls back to the core's v.wide box, which stops at four times the height (52 km at 13 km) while the data box reaches 100 km. In a pitched view it then draws less than train 3 does today: 205, 60, 281, 0 at 13 km over 52.5, -1.5 (400 kV 205 where today draws 496; no 66 kV), and the lines stop 148 px under the horizon instead of 73.
3. Smaller: call seenSegLL(ll, s, 50) rather than seenSeg with four array reads; at the lowest quality B11's cut keeps single segments in hash order (even, but with gaps along a line) where thinRuns keeps each run whole.

So the coordinator's two statements about "58" and "1,019" (RELAY-1917, RELAY-1930) were each half the picture. Straight down, 58 is the whole network in view. Pitched, the data box holds 1,019 on-screen segments of 132 kV, and B11 draws them all only when A7's budget is there.

Coordinator's ruling for train 4:
- B11's pilot-grid.js hunk does not enter a train in its present form. A7 writes one diff on top of it: when PILOT.budget.seenSegLL is absent, gather as today from the data box (never the v.wide box), so B11 alone never draws less than train 3; plus its two smaller points. A7 files the diff in /tmp/vk/build/A7/HUNKS with a README and tells the coordinator.
- The test of that diff, on A2's harness, no browser: in the four views above, with A7's budget absent, no voltage draws fewer segments than train 3; with it present, K05's numbers.
- pkg/A7 rides in the same train as B11 if it is READY when train 4's gate starts; if not, B11 with A7's diff goes first and pkg/A7 follows.
A1: hold B11's hunk out of train/4-pre until A7's diff exists; pkg/B11 itself (pilot-zoomout.js) may be merged, since without the hunk it writes its own row note and falls back to its own colours. Run the four-view check on the harness as part of your no-browser tier.
