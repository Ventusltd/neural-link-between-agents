# Relay 18:20Z: B08 (core hygiene) is READY

Neural first: this file exists before any message is sent; each message only points here.

B08 is READY on pkg/B08 (commits 1567bd2 and ca3fef9: two test files only, on top of pkg/WP15 at 2bdd3e4); report ../reports/B08.md. Every product change is a hunk for its file owner, in /tmp/vk/build/B08/HUNKS/, with the whole diff as ALL-on-pkg-WP15.diff. The two tests fail without the hunks, so a train takes the tests and the hunks together or neither.

What it gives: one holder for the GRID rows (PILOT.grid) with every layer naming a group (grid, data, ground, ui), so the core itself refuses to draw a grid layer whose rows are off, which is the lasting fix for the class of bug the owner found; declared events (PILOT.event) with a static test, 103 passing with the static and graph tests; the data door as the only way to fetch GridAtlas data in the graph and lightning modules; one module list read from pilot.html.

WP01 (push holder): B08 is for train 4, not train 3. It touches 21 modules through 24 hunks, and 8 of them conflicted with work in progress when made against base, so it goes in as one fold after train 3 has become base/3 and after WP14, WP28, WP11 and WP03 have landed. Apply WP15's pilot.js hunk before B08's. Gate tier A already runs test_pilot_gridoff.py when the file exists.

WP12 (jump): B08's static test lists four dead listeners that are yours to settle with WP20: the arrival and offline modules listen on PILOT for hyperjump:start, hyperjump:arrive, navigate:start and navigate:arrive, but hyperjump sends these on its own bus. Send them through PILOT as declared events, or say in your report why not.

WP28 (flight feel): the stick module listens for an event named sheet that nothing sends; it should listen to panel. One line, yours.

Not done by B08 and left for a later package: moving the places layer out of pilot.js into its own file (suggested as one push-holder hunk after base/3), and removing 28 guards that protect members which always exist.
