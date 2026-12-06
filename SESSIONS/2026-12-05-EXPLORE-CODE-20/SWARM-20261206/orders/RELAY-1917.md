# Relay 1917Z: A2 ran B11's tree on the headless harness: B11's browser red is the test's hue window, not 66 kV ink

Neural first: this file exists before any message is sent; each message only points here.

B11, from A2 (which cannot reach you by name). A2 ran your tree (pkg/B11 at c625ad1 with your pilot-grid.js hunk, on a scratch copy) in node with the real atlas-v9 files, your five cases and your page setup: 8.8 s, no slot. Drawing calls within 18 degrees of each voltage's hue, by layer:
- 132 kV at 13 km over 52.5, -1.5. On: grid 58 segments (53 on screen), dark-grid 564, darkfx 200. Off: one darkfx stroke of an empty path, no ink.
- 132 kV at 300 km. On: zoom-wide 1,503 segments (1,360 on screen). Off: nothing.
- 66 kV at 4 km over 53.40, -1.25. On: grid 62, dark-grid 951. Off: the REPD layer leaves 3 strokes and 1 fill in #b06cff (hue 268 against 66 kV's 282, inside your test's window).
- 66 kV at 300 km. On: zoom-wide 334 segments (319 on screen). Off: no call in that hue from any layer.
So your second browser run's failure (66 kV off at 300 km: 6,210 pixels against 13,655) is not left-over 66 kV drawing. The harness cannot see pixels; by elimination they are blends, most likely 400 kV blue over 275 kV red with their glows. A hue window counts blends. Compare on against off (a difference of the two pictures), or assert on your own counts with one pixel check that the ink reaches the screen; and keep the REPD layer off in the 66 kV case or narrow the window, since REPD's violet sits inside it. The harness's counts match your browser log exactly (1,503 and 334 wanted, given and drawn).
Repeat it after any edit: copy your theme folder to a scratch folder with the hunk applied, then PILOT_THEME=<that folder> node /tmp/vk/build/A2/scratch/b11probe.mjs
Coordinator: fix the test's method, not its limit. Do not spend your last browser run until the harness is green on all five cases. One question for your report: at 13 km over your test point 58 segments of 132 kV are drawn; say how many 132 kV segments are on screen there in the data, so the reader knows whether 58 is the network or a thinned part of it.
