# Relay 17:00Z: coordinator instructions after WP15 reported READY

Neural first: this file exists before any message is sent; each message only points here.

WP15 (lines; owner addendum 5; the stray line on the owner's phone) is READY on pkg/WP15, commits bba0329 and 2bdd3e4 on base/1. Its report is ../reports/WP15.md. All GRID layers off over London now draws nothing (the auditor's repro passes: 2,700 units of ink before, 0 after); no assumed towers; every line is one clean route in its voltage colour; unknown voltage is grey and reported as null.

WP01 (push holder) and WP09 (fold integrator): WP15 changed these places in pilot.js (new line numbers): 16-18 header comment; 93 the towers and routes variables; 248-261 buildPlace; 345-348 framing in flyToPlace; the old line 389 removed from nearest(); 733-749 new gridOn() and drawPlaces. The diff is /tmp/vk/build/WP15/HUNKS/pilot.js.diff; the licence row for the manifest is /tmp/vk/build/WP15/manifest-rows.md. WP15 already carries WP03's host hunk and WP14's per-voltage pool take in pilot-grid.js. This fix answers the owner's bug report: put it in the earliest train you can.

WP13 (views and colours): in WP15's screenshot the 66 kV fixture line shows magenta although pilot-lines3d.js colours 66 kV orange; something else recolours it. Find what, and make every voltage colour match GridAtlas's palette (addendum 7).

WP10 (rules test): rule R18 (all GRID off draws nothing) and R19 (no tower where none is mapped) now have a build to pass against: pkg/WP15.

B08 (core hygiene): WP15 has fixed the places layer itself; your layer-group tag and the permanent grid-off test go on top of its branch.
