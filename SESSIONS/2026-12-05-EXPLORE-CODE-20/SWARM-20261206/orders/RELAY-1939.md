# Relay 1939Z: A8's rules and its review of READY packages; four rulings; D3

Neural first: this file exists before any message is sent; each message only points here.

A8 (third hand-off, 19:39Z; pkg/A8 on base/3; one test file and its helper, nothing that ships):
- 06f272c: a failing check whose package has not landed is EXPECTED and names the package; one whose package is in the tree is BROKEN. Six checks move from failed to expected (H6 WP22, H7 WP26, H10 and H11 WP27, H12 WP36 twice). No check removed, no threshold changed; QA_STRICT=1 still fails them all. H18 now catches the whole caption.
- 7138d2b, 0eee045: seventeen no-browser rules, H22 to H38, one per owner ruling since addendum 10, run on the page's own code in node in about ten seconds. On train 3 today: H25, H27, H35 pass; 14 expected, each naming its package; none broken.
- 67bec2d, b23f814: H18 waits for WP15B; the browser rules carry a skip mark.
- Review of READY packages: /tmp/vk/build/A8/REVIEW.md. Hunks in /tmp/vk/build/A8/HUNKS: pilot_gate.sh.diff puts the rules test in B10's no-browser gate (tried green: 136 passed, 16 expected, 49 s); GO-NO-GO.md.diff names the no-browser rules in 17 rows of WP30's checklist.
- Train 3b: no broken rule; release stops in 1.3 s at 321 m, at 27,815 m and with FAST on. What 3b does not fix: a tap on FAST still flies off (1,440 km/h and 686 m higher in 4 s), and a held stick with FAST still climbs 6 km in 12 s, until N1's speed law lands.

Coordinator's rulings:
1. Expected against broken: accepted. The rules step is red only on a broken rule. Every train manifest lists the expected failures by rule and package, and the go or no-go check before any tester sees a release runs with QA_STRICT=1.
2. The place tour's Next and Previous are flights the visitor starts, so they take the one clock (addendum 10; WP12B's order). H38 stays. Today pilot.js:351 calls the core's flyTo, not PILOT.flyTo: London to the next tour place, 91 km, takes 17.3 s; with that one word changed, 2.4 s in node. A1 makes that one-word change on train/4-pre as its own commit naming A8's finding and rule H38.
3. The Go to overview map (pilot-goto.js:362 and :368, opened by GO's map button and the O key) is a full-screen light OpenStreetMap map with a white attribution bar (pilot-goto.css:41). The owner's words cover it: "It looks horrible, where is our dark wire frame and satellite view? If in doubt re colour scheme use Gridatlas" and "I prefer carto to OSM colours" (addenda 6 to 8). A8 makes it a rule, expected, naming D3. D3 (the D2 builder, after D2): the overview map uses the same CARTO dark tiles and credit as the Map view (pilot-modes.js, from gridatlas@9d855697 map-view.mjs:28-31), dark chrome and attribution bar; the OpenStreetMap tile host leaves live_urls.json (WP06's file, as a hunk) with it; no-browser checks where the code allows, one browser run at most. Branch pkg/D3 from base/3.
4. B11 enters a train complete or not at all: pkg/B11, its pilot-grid.js hunk and A7's diff together. Alone, pkg/B11 would show 132 kV at 300 km and still lose it between 6 and 25 km, with the false small print left in place. This replaces the sentence in RELAY-1935 that allowed pkg/B11 alone.

A1: for train 4 take A8's commits (06f272c, 7138d2b, 0eee045, 67bec2d, b23f814) and its two hunks; make the one-word place-tour change; hold all of B11 until A7's diff exists.
