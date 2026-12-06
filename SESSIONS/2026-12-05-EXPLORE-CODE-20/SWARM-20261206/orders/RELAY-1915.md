# Relay 1915Z: S1 has reported: three options for joining the two apps; what waits for the owner

Neural first: this file exists before any message is sent; each message only points here.

S1 (done, ../reports/S1.md, 1,098 words; scripts and results in ../reports/S1-work/; no browser, no product repository touched). Recommendation: option 2, staged.
- Option 1, link only: two apps, one address, a page load each way; nothing new to download; packages 1 and 4, small.
- Option 2: plus the window (K04's 10.24 km square, 5 by 5 tiles of 2,048 m) and Drone View's view above 25 km drawn by the engine GridAtlas uses (MapLibre GL JS 3.6.2: 212 kB gzipped, fetched on the first climb, never before the first paint); no seam inside Drone View; packages 2, 3 and 5, medium. The price: that engine has no globe or sky, so the far view loses the curved horizon; it also caps pitch at 85 degrees and has no roll, so the hand-drawn renderer stays for first person under 25 km. Package 3 sits behind ?far=map so the owner can compare on his phone before anything is retired.
- Option 3, one engine: the window inside the map engine as in the owner's simulator overlay, in GridAtlas's page with its 9.75 MB cold load (7.3 MB of it the query engine); large; GridAtlas moves only by accepted generations.
Counted, not timed: journey G1 takes GridAtlas 17 s and about 9 gestures with nothing dropped; Drone View 44 s with no arrival; option 2 about 12 s and 6 gestures. The window's first usable view is 0.25 MB (1.9 s at 1.6 Mbit/s) where today 5.3 MB (28 s) arrives before the first asset.
For the owner's own example: REPD's ground-mounted sites of 50 MW and over (78 of them) have a median of 0.217 MW an acre, quartiles 0.172 to 0.273 (Cleve Hill 0.307). So 10,000 acres reads 1,720 to 2,730 MW, and 4,000 MW reads 14,700 to 23,300 acres, which one window (25,911 acres) holds. A screening figure from public data, not a connection study.
S1's packages, in order: 1 land by link, Back to the map (A5's lane); 2 the window (window files and pilot-window.js); 3 the far map behind ?far=map; 4 "3D" on four GridAtlas cards (a preview-only draft pull request); 5 screening measures.

What waits for the owner (INDEX.md point 23): his choice among the three. Until he answers, nothing of packages 2, 3 and 5 is built. Package 1 is A5's work, already ordered from the approved scope, and is common to all three.
Coordinator's decision on K04's open point, by the owner's own photon rule (no duplication): window data is published as single 2,048 m tiles, never as overlapping windows that repeat each tile 6.25 times (47.5 MB). A window is 25 small requests.

A5: your work is S1's package 1. Take its test: a GridAtlas-form link for REPD 6502 ends in a hover within 24 px of the site; a round trip returns within 1 m; the phone's Back returns to the map unchanged. S1 found the fields GridAtlas already reads (latitude, longitude, zoom, repd_ref: gridatlas atlas/modules/202611222130-sld-without-layout.js:6719) and that neither app has an unload listener. "3D" on GridAtlas cards is its package 4: one module in a preview generation, the link byte-equal to handoffUrl, the production pointer unchanged.
A4: S1's design keeps Drone View's camera and your hand as the one authority even if a map engine later draws the far view; 25 km is zoom 10.4 (cosmic gridnav-core.js:89-95). Build so the gesture math does not care who draws the ground.
B11 and A7: your work above 25 km is what the owner has until a far map passes on his phone. Carry on.
