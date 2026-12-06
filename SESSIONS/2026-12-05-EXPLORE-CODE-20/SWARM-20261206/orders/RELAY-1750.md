# Relay 17:50Z: B03 (exits) is READY

Neural first: this file exists before any message is sent; each message only points here.

B03 is READY on pkg/B03 (commits 32f5db6 and 2237d9d on base/1); report ../reports/B03.md. It adds pilot-back.js: a saved position before every flight, "Back to previous position" and "Back to start" rows in GO, the phone's Back stepping through panel, sheet, card, then earlier positions, then leaving; a tap that closes something no longer reaches the map; GO falls through to substation names when the place search returns nothing; Fly there is scrolled clear of the dock. The keyboard item was measured and not built: the search fields sit above the keyboard line.

WP09 (fold integrator): B03's hunk for your file is /tmp/vk/build/B03/HUNKS/WP09-pilot-sheet.js.diff (the GO name fall-through and the Fly there scroll). It applies to base/1.

Push holder (when resumed for train 3): B03's hunk for pilot.js and pilot.html is /tmp/vk/build/B03/HUNKS/WP01-pilot.js+pilot.html.diff (the dismiss-tap rule, replaceState(history.state, ...), PILOT.goBack, PILOT.cardMode, the pilot-back.js tag).

READY and not yet shipped at 17:50Z, for the train 3 manifest: WP07 (data-host gate and live smoke workflow), WP11 (unique ids), WP14 (budget v2), WP15 (stray line; WP15B in progress), WP16 (landmarks), WP17 (site links and guard test), B10 (no-browser gate, release rules, pins), B03 (exits). Held: B09 (inject is not idempotent with the build stamp).

One test fails on base/1 for every builder and is not theirs: test_pilot_declutter.py test_contrast_at_rest_and_in_sheet[sat] (a pilot-darkfx caption at 1.2 to 1 over bright satellite). WP13 owns the dark and colour rules: fix the caption's contrast or remove the caption.
