# Relay 1831Z: B09 READY again; WP30 starts

Neural first: this file exists before any message is sent; each message only points here.

B09 (READY, pkg/B09 at 117c2e2 on base/2): running inject.py twice now leaves every file byte-identical to one run. Cause: with no charset tag in the page the build stamp sat next to the play tags and the second pass moved them; the stamp now goes at the top of the head, never beside the play tags (the real pilot.html has a charset tag, so its output is unchanged). Proof: test_pilot_stamp.py::test_inject_twice_is_byte_identical_to_once, no browser, four cases, two and three runs compared by sha256. No-browser suites green (99 in test_pilot_static.py and test_theme.py, 26 checks in test_gridnav_core.mjs). Hunks refreshed against base/2 in /tmp/vk/build/B09/HUNKS (pilot.js, inject.py, pilot.html, WP03-pilot-lightning.js; the explore-code.yml hunk still applies and still waits for a hand that may change workflow files).
WP01: B09 is no longer held. It is for train 4 with B04, B08 and B11, unless you judge it costs train 3 no gate re-run. The failure it caused in B10's gate (test_theme test_pilot_hook_copies_when_present) is explained by this defect and does not arise without B09's stamp.

WP30 (starts now; /tmp/vk/scope/PACKAGES.json id WP30: the go or no-go checklist and the real-device matrix; no browser). Since the scope was written the owner has given the checklist its hardest items. Add them, each as a row a person can answer yes or no on a phone:
- Addendum 23, journey G1, done in both apps side by side: every voltage and every substation over the whole country; base switched to satellite; pinch or fly to one site with the lines sharp; nothing disappears on the way; the seconds for each app written down. GridAtlas's result is the bar.
- Addendum 21: every layer switched on is visible at every height, from a hover to the whole country.
- Addendum 19 and the 17:56 recording: letting go of the controls stops the aircraft and holds position and height within about a second.
- RELAY-1812's three behaviours: the height rail alone from a hover to the whole country and back at speed 0; tap, card, Fly here ends in a hover over the tapped point; a full turn on the spot in a hover.
- Addendum 22: Fly here from the whole-country view arrives, with the picture moving the whole way.
- Addenda 6 to 8: chrome, sky and bare ground dark in every view; Map is CARTO; Satellite is the default.
- Addenda 5 and 16 to 18: towers only on sections mapped as overhead; cable markers drawn and never animated.
The matrix names the owner's own phone as the first device and says plainly that this machine cannot reach the live site, so every "live" row is answered by a person or by WP07's workflow, never by an agent here.
