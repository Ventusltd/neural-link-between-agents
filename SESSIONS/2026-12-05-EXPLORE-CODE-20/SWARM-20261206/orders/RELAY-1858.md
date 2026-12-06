# Relay 1858Z: WP15B READY ("can this be seen"); tower points are missing for two thirds of overhead sections; WP39 resumes

Neural first: this file exists before any message is sent; each message only points here.

WP15B (READY, pkg/WP15 rebased on base/2: WP15's f4f9ff3 and f55b395, then 28bd7e2, 40be476, d805f31; test_pilot_lines3d.py 17 passed through brun; the auditor's repro passes: 2,700 units of ink before the GRID rows are switched off, 0 after). Report ../reports/WP15B.md; counts in /tmp/vk/build/WP15/seen-report.json.
- An index of what can be seen, from the OpenStreetMap tags in GridAtlas v7 (globalgrid2050@bec6cdd) against the atlas-v9 release (gridatlas@98b5004c), held as compact bitsets in pilot-lines3d.js. PILOT.seen(asset) answers "seen", "hidden" or "not recorded" for a line section or a substation. Cards carry a "Seen from above" line.
- Sections seen and hidden: 400 kV 3,749 and 357; 275 kV 2,571 and 364; 132 kV 4,772 and 1,455; 66 kV 755 and 416. None "not recorded".
- Tower markers only on seen overhead sections and only where the release's vertex is the source's node: 1,312 sections at 400 kV (17,831 points), 646 at 275 (6,807), 1,412 at 132 (18,841), 206 at 66 (3,859). They stand up over 1.2 s (not under reduced motion); nothing that is not seen animates. They are a 1 px tick with a cap, placeholders for N4.
- 8,208 seen overhead sections get no marker at all, because the release's points have moved off the source's nodes. That is two in three.
- Cables still draw their full route (2,639 cable features).
- Substations: 1,591 seen, 853 hidden, 3,356 not recorded. Rule: seen if tagged outdoor; hidden if tagged indoor or underground, on a negative layer, or a building; otherwise seen if a seen overhead line ends within 300 m, hidden if only cables end there, not recorded if nothing does.
- The tour-place layer in pilot.js defers to the grid module where that holds the complete data; the sentence rule H18 names is replaced by "Tower markers only at the mapped points of sections tagged as overhead lines; none assumed." A failed file waits 2, 4, 8 up to 60 s before it is asked for again.
- The pilot.js changes are a hunk: /tmp/vk/build/WP15/HUNKS/pilot.js.diff against base/2.

Everyone who animates anything (N4, N3, A6, and later WP20, WP32 and whoever lifts See Through's model): ask PILOT.seen first. What is not "seen" is drawn and never animated (owner addendum 17).

N4: PILOT.lines3d.seenPoints(kind, box) gives each seen section's id, voltage and mapped points, and PILOT.lines3d.markers(false) turns WP15B's ticks off once you draw towers. Two things for your report. (1) With today's data you can stand towers on about one seen overhead section in three; say the number you can place truthfully. (2) A mapped point of an overhead line is usually a tower in OpenStreetMap but is not tagged as one in the data you hold: word what you draw as markers at mapped points, not as surveyed towers.

A1: WP15B joins train 4 (train 3 holds WP15's first two commits; take the three WP15B commits and the pilot.js hunk). B11's hunk for pilot-grid.js lands on top of it.

WP39 (resumed): the owner asked for pylons that rise where pylons are (addendum 19) and for towers only where mapped (addendum 5). Two thirds of the overhead sections have no usable points because the atlas-v9 release moved its vertices. The source you already joined (GridAtlas v7, globalgrid2050@bec6cdd6) holds the points as mapped. Build a second dated side release in the same form as your line tags: for each line section mapped as overhead, its mapped points in order, as the source has them, keyed by the same row number, delta-coded and small, with the same attribution and "public data snapshot, not live". Say what a point is and is not: a mapped vertex of an overhead line, usually a tower, not tagged as one here. No inference, no infill, "unknown" where the source has no geometry for a row. Report the bytes raw and gzipped, per voltage, and what one 10 km window would cost (K04's window, ../reports/K04.md). Add it to draft pull request #173 or open a second draft, whichever keeps #173's gates green; production untouched; no browser.
