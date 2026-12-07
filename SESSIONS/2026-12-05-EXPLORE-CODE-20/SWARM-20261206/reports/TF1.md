# TF1: from the whole country to any site, every region (TESTFIX-20; context helper)

**Toward the acid test.** From the whole country a person can now read where to go. Main towns and the largest substations are named at the whole country and at regional heights, and tapping a name's words opens its card with Fly here. This is on branch pkg/TF1-1 and is not in a train yet. On train/4c-pre the pylons appear at 2.4 km and below at three sites, in the headless harness and in Chromium at phone size. The fingers still cannot take a person from the country to a site, and that remains the largest gap.

## 1. Journeys (headless, A2's harness, real atlas-v9; page seconds)
train/5-pre 8b07bbf, by each log's last line:
- T01 country_to_site --full: "96 checks passed, 9 xfail".
- F1 at 60 frames: 16 reds. F1 at 20 frames: 9 reds.
- F2 at 60 frames: "15 legs, 12 arrived, 9 issues". F2 at 20 frames: "9 legs, 9 arrived, 4 issues".
- F3 at 60 frames: "7 of 15 ways arrived".

What still fails:
- **The fingers.** A drag at the whole country turns the head. In F1 leg 3 the camera ends 609 km up and 289 km off. Owners: A4 and N2.
- **Flights by name climb by themselves.** F1 Find leg 2 rises from 316 m to 5.3 km. Arrivals can end with the site off screen: 145 m up at Thorpe Marsh, or 1.8 km off at Cleve Hill. Owners: N3 and WP12B.
- **The stick ends short.** It stops 23 to 247 km from the site. Owner: N1.
- **Go to cannot be tested here.** There is no network, so the place search gets no answer.
- **At 20 frames, the Cleve Hill tap leg creeps up.** There are 13 small rises from 316 to 345 m that nobody asked for. Owner: none yet; sent to the coordinator.

The uneven frame rate and the live tree were not run. The order to divert to the pylons release came at 23:33Z. To run them: /tmp/vk/build/TF1/journeys/runall.sh, which picks up where it stopped and logs to runs/summary.tsv.

## 2. Package pkg/TF1-1 0c052c0: names at the whole country and at regional heights
- `pilot-names.js` is a wide layer, used from 25 km up. It sends every name through the core's one label placer, so names never overlap, never run under the controls, and stay inside the phone's label cap.
  - Before a name is queued, names are spread on the screen (44 px between anchors), so the few names go round the country.
  - At the whole country: two towns lead, then substations and towns take turns.
  - At regional heights a second tier joins.
  - Substation names follow the Substations switch. Nothing is named during a long flight.
  - A tap on a name's words opens its card. A tap on the point where a name stands still goes to whatever is under the finger: T01's City Road tap was taken by "London" until this was fixed.
- `pilot_names.py` builds the two lists from atlas-v9; nothing is typed by hand.
  - 91 towns, each placed at its main railway station.
  - 120 substations of the 400 and 275 kV classes, ranked by voltage class, then by the 400 and 275 kV line ends that meet there, then by voltage levels.
  - Unnamed substations, tunnel head houses, sealing ends and cable compounds are left out. One site is one entry.
  - `--check` proves the lists in the file match a fresh build.
- `headless/test_names.mjs` has 18 checks: COUNTRY, REGION, READ, KNOWN, LOW, SWITCH, TAP, LISTS, LATE.
  - Before the package: red. After: "17 passed, 1 xfail". With the pilot.html hunk: "18 passed".
- The hunk for WP01: one pilot-lazy meta. With it, the file is loaded by B14's loader 2 s after the first picture. First load is 1,156,356 bytes; loaded when needed is 67,897 of 100,000.
- READY: /tmp/vk/build/TF1/READY. ci.sh on b48320d was RED: two reds were mine and are now fixed, two static tests clear with the hunk, and the rest are red on train/5-pre too (listed in READY). The rerun on 0c052c0 is queued.
- Limit: a phone shows 3 names at the whole country and 4 at regional heights. That is the HWY-PERF rule ("<= 3 country-wide"). Showing more needs a ruling.

## 3. train/4c-pre 9e4791e (owner addendum 52)
- **Headless, three sites by seven heights:** 0 problems. All four voltages are drawn from 650 km down. Pylons load late and are drawn only at 2.4 km, 1 km and 400 m (Thorpe Marsh 386 towers, Abham 118 to 132, Cleve Hill 30).
- **Chromium at 390x844, mobile and touch (brun ticket, run 2 of 3):** the same, with fewer towers, because the line-points release 202612061900 is not in the local GridAtlas clone.
  - A real touch tap opened a card.
  - A two-finger spread took the camera from 676 km to 52 km.
  - **The ground was 81 to 91% black at every height.** The satellite tiles cannot be reached from this machine, so this is the offline grid. A phone with signal is unproven.
  - **WebKit is not installed**, so it was not tested.
- Files: /tmp/vk/build/TF1/out/verify-4c-9e4791e.md and the screenshots in /tmp/vk/build/TF1/shots/4c-9e4791e/.
- Scripts: journeys/verify_heights.mjs and journeys/browser_verify.py.

## 4. Context helper and school
- context/country-to-site.md (6a658c7). Hourly summaries were sent to the coordinator.
- Lesson school/GA-S12.md (f5cdfeb): docs/lightning/. In GridAtlas, nothing goes live until the owner has passed that exact generation on his phone at its own address and an independent veto has passed; going live is one commit that moves the pointer. Drone View redeploys main on every push and every night.

## 5. Ground views (VR-1, ENGINE-1 ground; 00:35 to 01:35Z, 7 December)
- **The owner's ruling decided the shape.** At 00:51 he said, of the offline stylised grid, "Especially I love the dark view navigator mode". At 00:53: "add them as additional layers and additional views". So nothing replaces the grid. My first build, which made the slate the default ground, is parked on pkg/TF1-ground-parked 80f6ce4 and is not for merging.
- **pkg/TF1-ground 6939d7b on train/4c-pre 6405368** (READY: /tmp/vk/build/TF1-ground/READY; hunks for pilot.js and pilot.html: /tmp/vk/build/TF1/HUNKS-ground/).
  - The default is unchanged. headless/test_ground.mjs pins the source and the picture of the stylised grid: the #020507 ground, the sky, the grid colours, the wire and its feather, and "Imagery offline: stylised grid". It passes on 4c-pre too, which proves the default did not move.
  - VIEW "Dark navigator": Satellite with imagery off. No imagery tile is requested, and the credit says "Imagery off: stylised grid". Its frames draw the same things as the offline view (same layers, calls and colours) at 600 m, 6 km and 650 km.
  - VIEW "Slate ground": procedural slate with a horizon haze. Land and sea are added from 10 km up, by pilot-ground.js (lazy, above 9 km). The coastline comes from the GLOBE 1 km land mask (NOAA, public domain), found in the pip package global-land-mask 1.0.0 (MIT), because GridAtlas and the installed packages had none. It has 47 rings and 3,994 points, is credited on screen, and pilot_ground.py rebuilds and checks it. The words are TF20's.
  - TF15's panel gets PILOT.groundViews(): 'imagery', 'ground' and 'land', plus a 'ground' event.
  - The test passes 20 checks; it is red on 4c-pre because the switches are missing there. test_pilot_view.py now expects 5 views, and the Y key reaches the two new ones. test_pilot_horizon.py is unchanged.
- **H1's imagery stop.** It is already fixed on train/4c-pre and train/5-pre by B06's srcOpen (one probe every 30 s) and healTiles (on 'online' and on tab return). It is still present on live main 05bac4e (pilot.js:177). headless/test_imagery_retry.mjs passes 3 checks on 4c-pre and fails PROBE ("9 then 9") on main.
- **Results.**
  - ci.sh with cvaa on 6939d7b (priority 3, LINE_POINTS and PYLONS_FP set): "ci.sh GREEN: 0 broken, 16 expected, 1 not run" and "cvaa GREEN: 0 broken findings".
  - Browser sheet (Chromium 390x844, touch): /tmp/vk/build/TF1/shots/ground-6939d7b/sheet-ground-6939d7b.png. The Dark navigator looks the same as Satellite with imagery refused: 0 to 4% of map pixels differ, from moving flow dots and notes shown at other moments. The Slate ground shows land and sea at the whole country.
  - test_pilot_view.py: 11 passed, 1 failed. The failure is test_no_lidar_in_flight, which also fails on 4c-pre: the London to Edinburgh flight takes 2.75 s on both trees, and the test expects 8 s or more, a timing from before train 4. That test is for WP13 to update.
  - Not done: extending the grid toward the horizon (the coordinator's optional third item). The owner's ruling put the look first, and no sheet has shown a gap worth closing.

## Findings
- Satellite tiles cannot be reached from the build machine, so "no black ground" cannot be proved by the swarm. not a vaccine: the machine's network, not a tree.
- The 20-frame creep after a tap at Cleve Hill. not a vaccine: only a flight shows it; F1's journey repeats it.
- A town name took a tap meant for a site (fixed before READY). vaccine filed: none; test_names.mjs and T01 hold it in ci.sh.
- Drone View has no pinned live generation (GA-S12). not a vaccine yet: GRIDATLAS-WAY and IG4's vaccines will carry it.
- The offline grid is the owner's favourite look, not a fault to fix. not a vaccine: a ruling about taste; test_ground.mjs pins the look so no package can change it silently.
