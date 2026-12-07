# Drone View: where things stand

Kept by I4. Updated 06:03Z, 7 December (machine clock, which equals GitHub's). I4 resumed after the server restart. Agents cannot message the coordinator until the owner writes again, so this page is the channel. Since 00:17 the owner wants three things only, and their testing (addendum 59, orders/VR-1.md). This page follows those three, plus what is live.

## 1. Live now
- **Drone View 5 is live since 03:13:57Z** (GitHub clock), by a pointer commit (cosmic 5e6c11a). The live generation is 202612070246-a6ce9a7; the previous one, 202612070045-05bac4e (4b), stays published as the way back. Evidence: deploy run 47740773785's log says "live 202612070246-a6ce9a7". The fast path took 1 min 25 s from push to deploy. **Read back at 03:18 to 03:19Z** by IG5's live check (run 47741365844, GitHub's phone browsers, real network): the served build.json names a6ce9a7 in both Chromium and WebKit; satellite tiles load (76 and 64, none failed); the credit names Esri; the picture is not black (65% and 73% of pixels lit); no page errors. An earlier live job (run 47740773735) read the page 20 seconds before the deploy finished, so it saw 4b. Read back again at 04:02Z (run 47746301105): still a6ce9a7, in both engines. I4's own page reads need an approval that nobody can give tonight.
- What the owner gets: pylons with lattice towers and conductors along every mapped overhead line (estimated positions, said on screen), with a Pylons switch in GRID that returns the stylised dark look; sharper satellite ground; "not stated" instead of 0 MW; two more views; GridAtlas and back; "Walk here" into Grid Explorer's walk; the LiDAR relief at Cleve Hill (not on by default); honesty labels.
- Flags from the coordinator's ruling (LIVE-LOG 03:10Z): in Safari's engine the 3D-lines test counted **0 towers** (H3 has since shown the pylon suite with towers standing in that engine, so the open question is the two older marker tests); **pylons on a real iPhone are not yet seen**; one WebKit tap test timed out (A5's page); three Chromium tests expect every module at load, while Drone View 5 loads two later by design. The real-satellite picture sheet (run 47739367293) had 72 of 72 cells good in Chromium and WebKit at 390x844.
- **Way back**: revert 5e6c11a (or drone_seal.py rollback), a fast deploy of about a minute.
- **GridAtlas**: generation 202612062355 is live (I4 read the live pointer at 01:05Z: 22 parts, including the Drone View hand-off button). It went live under delegated authority: the owner is to accept it or say "revert" (revert 1bccceba).
- **Grid Explorer**: build 202612062324 is the main link, with its Walk button (I4, 01:05Z). Two rounds of walk fixes are merged and deployed as dated builds: 202612070054 (globalgrid2050 #258, 02:10Z) and 202612070220 (#259, 03:15Z). The fixes: no drift after the thumb lifts, eye held at 1.7 m, solid pylon legs and fences, and the nearest asset described under the cross. The site's deploy step succeeded both times. A later acceptance step for Pipeline News V9.22 failed in WebKit ("393px application JS errors"); that is another app on the same site. The main link and Drone View's "Walk here" still open 202612062324 until promoted.
- **LiDAR**: the measured 1 m ground for square TR06 (Cleve Hill) is on the site under lidar/ (deploy log 02:41Z). **The first LiDAR substation models were built** at 03:03Z (data-grid-gb run 47738562099, "verify: 3 site folders, 0 problems"): Thorpe Marsh, Cleve Hill and Bicker Fen, as height rasters, massing meshes and previews. They are estimated from the Environment Agency composite (read from Source Cooperative's copy), as-built "unknown", kept on the review branch lidar/snapshot-47738562099, not yet checked against pictures, and not in Drone View.

## 2. The three things tonight

### A. A near-VR model of the grid over the satellite picture (ENGINE-1, led by ART-1)
- **Train 4c is served as a preview since 02:06Z** (cosmic a3a7650): generation 202612070149-a3a7650, at /explore-code/pilot-202612070149-a3a7650/. Live is unchanged, still 4b's generation, chosen by the pointer, until a pointer commit promotes 4c. Evidence: the deploy log ("generation 202612070149-a3a7650 published; live 202612070045-05bac4e (preview 202612070149-a3a7650); 3 generations; chain continued"). GitHub's preview check then opened that preview on the served site and passed it in phone Chromium and in WebKit (seal and a tap; not the full journeys). I4's own page reads are blocked from 02:07Z: the fetch tool's permission prompt for the site was not answered.
- What 4c brings: pylons with full lattice towers from 8 pixels and up to 6 km and at speed (ART-1), with conductors along every mapped overhead line (positions labelled as estimated); the sharp ground (B06); REPD "not stated" instead of 0 MW (D5, TF20); a first load of about 1.1 MB. **The horizon (A6) was taken out**: its own browser check failed over the new ground.
- **Drone View 5** (frozen at 6a0a960; manifest trains/5.md), **live since 03:13:57Z** (see Live now). On top of 4c it adds:
  - a Pylons row in GRID, on by default; off gives back the stylised dark navigator exactly. "Pylons: estimated positions" is written on screen;
  - two more views in VIEW (Dark navigator, Slate ground); the default look is unchanged;
  - GridAtlas and back (A5, TF15);
  - "Walk here" in GO, which opens Grid Explorer's first-person walk at the place (still the 202612062324 build);
  - honesty labels (TF20), and Explore Code pages without reward devices (PO1);
  - a LiDAR relief layer from the Environment Agency's 1 m heights at Cleve Hill (square TR06), with the measured-ground credit. It shades the ground wherever LiDAR tiles are loaded, inside TR06 only; it is not on by default.
  Not in it: the horizon (A6), lines on their exact mapped route (TF2-2), TF15's views panel.
- At 02:21Z the coordinator pushed workflow changes (3573627): IG5's browser fixes and live imagery check, no browser schedule, the LiDAR TR06 data unpacked into the site as lidar/, and the preview check's record printed in the log. It deployed at 02:42Z as preview generation 202612070224-3573627, which passed the preview check in phone Chromium and WebKit. The site now carries the lidar/ folder (deploy log). Pointer unchanged.
- Drone View 5 was first served as a preview at 02:59Z (generation 202612070246-a6ce9a7; preview check passed in phone Chromium and WebKit), then made live by the pointer at 03:13:57Z.
- **The engine**: ART-1 has built the comparison sites (September and October pylon art, Drone View before and now). D7 has filed how the engine animates (only seen overhead sections, one voltage table, nothing in a jump). TF1 has the ground, waiting on a ruling about the offline ground against A6's horizon. FX1 is measuring phone cost. TF2 checks placement of lines, pylons, substations and projects at five 10 km windows.

### B. LiDAR enhancing the model (LIDAR-1, labels by TF20)
- The LiDAR substation build (data-grid-gb) has produced no site yet; the fix (pull request 16) is merged and a new build is running.
- Separately, a measured LiDAR ground model (the 1 m terrain) for the 10 km square TR06, around Cleve Hill, was built and published as data at 01:05Z (cosmic release lidar-tr06). Whether Drone View shows it is not yet checked; the existing hook is behind ?lidar=1. LIDAR-1 defines how measured heights set pylon heights, substation massing and the ground. Labels will say measured, LiDAR-derived or procedural, and unknown is never zero.

### C. Grid Explorer's walk mode (GE1 lead; TF4 controls; TF7 navigation; TF15 round trip)
- GE1 has studied the walk mode, wireframe and ground of the newest dated Grid Explorer build, 202612062324 (read only), ahead of fixes in a new dated build behind globalgrid2050 pull request 253's guard.
- TF4 has stopping journeys green at 60, 20 and uneven frame rates. It reproduced a "creep" upward during the look-round after arrival at Cleve Hill, which comes from the orbit around the nose point.
- TF7 is testing flying to a target by hand at 2, 20 and 200 km.

### The bulletproof shell (owner, 01:33)
- SHELL-2: built and tested, not live. A part that fails switches off alone with a note while the rest runs; the shell starts with no parts; a change to the shell itself needs a written reason; the first piece of pilot.js is moved out unchanged. ci.sh and the vaccines are green on 51db00f; drawing identical at 156 of 156 views (his dark view included); MOD-1 144 of 144. It rides the next release (I5's candidate d027a44).

### Testing across all three
- TF8 keeps fixed-pose picture sheets at 20 sites, before and after each package.
- IG5's first GitHub run in phone browsers: Chromium 24 passed and 12 failed; Safari's engine 19 passed, 16 failed and 1 flaky. Most Safari-only reds are tests using a Chrome-only tool, so the test is at fault, not the page. IG5 is sorting the rest.

## 3. Release protection (needed before 4c and every preview)
- **The pointer is live since 01:33Z** (cosmic 4ba6e44). Drone View now serves the generation the pointer names, 202612070045-05bac4e (version 4b). The next build, 202612070132-4ba6e44, became a preview at its own address instead of going live. I4 read both back at 01:35Z. That push took the new fast path: 58 seconds from push to live, instead of about 18 minutes.
- GV1 and IG6 are **live since 01:00Z** (cosmic 05bac4e). They bring dated generations, a SHA-256 seal per generation, a page that visibly refuses changed modules, and a rollback workflow. I4 read back the first generation, 202612070045-05bac4e, at its own address. Since 01:33Z the pointer names it.
- The nightly rebuild at 03:41 UTC still runs. Since the pointer went live it cannot change which Drone View you see, only the rest of Explore Code (GRIDATLAS-WAY rule 5).

## 4. Only the owner can do
1. Accept GridAtlas generation 202612062355 (his V9.216 with the Drone View 3D button), made live by the coordinator under delegated authority, or say "revert" (one commit: revert 1bccceba).
2. Try live Drone View 5 on the phone, and above all say whether the pylons stand on the iPhone (unproven in Safari's engine). If anything is worse than 4b, one revert of 5e6c11a brings 4b back in about a minute.
3. Tap the permission prompts waiting on the phone (the agents' page-reading tool is waiting for approval to read the live site).
4. The owner's morning note is final in MORNING.md (I4, commit c9d8087, 04:47Z, 400 words, checked line by line by H3 against the run logs).
5. Older questions still open (licence notices, hidden substations, offshore platforms): INDEX points 1, 8, 9, 11 and 20.
Done tonight: the CVAA vaccine fold, GridAtlas pull requests 171 and 172, then generation 202612062355.

## 4b. Waiting for the coordinator
- Drone View 5b (I5, candidate d027a44: PF1, the shell parts SHELL-1a/b/c, Walk here pointed at 202612070220, TF2-4, TF15's layers panel, TF20-5, the lazy-module test fix): ci.sh and the vaccines green; waiting for two rulings (SHELL-1c; one Pylons row or two).
- ENGINE-1-D7 (ec6ded9) READY for I5: the unknown-voltage colour and the animation of unseen things, fixed in the engine package.
- The homepage listing fix (globalgrid2050 #260, checks green), still open.
- LiDAR merges, in order: drone-view #5, data-grid-gb #22, drone-view #6, data-grid-gb #23 (LIDAR-1 has handed back).

## 4c. Other repositories
- Grid Explorer: #253 (the guard), #258 and #259 are merged. Promoting a walk build to the main link is a separate step.
- **DATA-1 done**: the owner said "Push it" at 03:26Z. The search plane (partitioned Parquet for DuckDB, a manifest per dataset, a query module, 16 tests, a size guard) is merged in the drone-view repository as pull request 7 (merge 642a730b, 03:28:59Z).
- For the owner to decide: Grid Explorer's bar button "Walk" is still a 10 m/s glide (the real walk is View, then First person, or V). Renaming it "Glide" is his call.
- SAT-1 pilot (run 47737902154): the newest clear Sentinel-2 scenes are 3 Dec 2026 at Little Crow and 23 Nov 2026 at Cleve Hill, both newer than the Esri basemap (June 2025 and March 2025). Change pictures against a year earlier were made. Not in Drone View.
- LiDAR: data-grid-gb #17 (towers tiles, offline tests green); the drone-view repository's #5 (TR06 measured ground tiles as a generation, not live). The LiDAR substation build was dispatched again at 02:53Z from a mirror and is running.

## 5. Parked by VR-1 (kept, not lost)
Train 5's other parts (the fingers, finding and search, the compass steering, pins from Pipeline News, the top strip and more) are READY or on train/5-pre and wait. I4's documentation package (pkg/DOCS-GA, three commits, not pushed) can go in later: its ci.sh run was stopped after waiting behind the lock, so it has not run.

## 6. Open faults, by name
- The globalgrid2050 homepage listed Drone View 4 and 5 both at the live address (ab444a6). The fix is ae1ee75 (each release at its own generation address), with the site pin in globalgrid2050 #260 (checks green), waiting for the coordinator.
- GridAtlas and back is checked in Chrome's engine only; in Safari's engine its test failed on its own stand-in page, before reaching Drone View.
- Pylons in Safari's engine: the pylon suite shows towers standing (18 in its own record, job 146359670137); two older marker tests in the 3D-lines suite counted none, cause unknown (H3's correction to the 03:10Z flag). Not seen on a real iPhone (IG5, ART-1). Note: the dark WebKit picture measured at 03:13Z (14% lit) was 4b's page; Drone View 5 measured 73% lit in WebKit at 03:19Z.
- Grid Explorer 202612062324 in Safari's engine: page errors from failed LiDAR requests to the Environment Agency's service (IG5 walk check: 1 of 11 checks failed, 6 failed requests). Walk lanes GE1 and TF4.
- Two older 3D-lines marker tests find no towers in Safari's engine, while the pylon suite finds them standing; the cause is to be found. Pylons are not yet seen on a real iPhone.
- LiDAR build: no site produced yet; the second build is running.
- The upward creep in the look-round after arrival (pilot-inspect.js orbit): TF4 found it; to the walk/controls lanes.
- The nightly 03:41 UTC rebuild without a commit: Drone View is now safe from it (pointer); the Explore Code estate is not. Tonight it had not started by 04:03Z (GitHub has been starting it about 9 hours late).
- IG5's red phone-browser groups, being sorted.
- Unknown voltage drawn as 33 kV, and unseen things animating: fixed in D7 (READY), not live.

## 7. GridAtlas school
- 15 of 19 lessons are in. GRIDATLAS-WAY.md is at its third cut (13 rules; rule 1: nothing the owner has is lost without his say-so), checked by H1 and H2. The way in for future agents is school/README.md, and ops/RULES.md binds every lane to it.

## 8. Measures (asked for in INDEX 61; I4 updates them after every push)
- **READY to LIVE**: trains 3 and 3b (12 packages): median 2 h 15 min, range 1 h 01 to 3 h 38. Train 4 (live 23:00Z): B01 4 h 20 min (READY 18:40Z), N1 3 h 21 min (READY 19:39Z), N3 3 h 13 min (READY 19:47Z). The clock starts at the first queue entry, or at the READY file where a package never queued.
- **Waiting for the browser** (the slot's own numbers at 22:24Z, ticket system since 19:53Z): a builder's run waits a median 11 min 44 s, 90th percentile 31 min 31 s, worst 39 min 57 s, for a run of about 2 min 22 s. Gates wait almost nothing. Before tickets, the median was 8 min 20 s and the worst nearly an hour. 18 of 29 builder runs were red.
- **Integration failures on the candidate for train 4**: I1 traced 9 reds while the candidate was assembled. 4 were real package faults (landmarks colour, the place tour's timing, the card's close button covered, the place tour pushed off screen); the rest were stale tests or machine load. Z1's full browser gate: 10 of 31 suites red on the first run. One push was stopped at 22:23Z on a tester's finding, and landmarks were taken out at 22:32Z after a third form of the same tap fault.
- **Deploy time** (GitHub, push to live): push 2 took 12 min 04 s, train 3 17 min 25 s, train 3b 17 min 43 s, train 4 17 min 46 s, train 4b 17 min 55 s, the workflow push 7fde555 15 min, the release protection 05bac4e 18 min 38 s, train 4c a3a7650 19 min 13 s, Drone View 5 a6ce9a7 17 min 24 s (all full builds); the pointer push 4ba6e44 took the fast path in 58 s. Almost all of it is the build; the deploy itself is about 14 s.
- **Verified rollback time**: none yet. No rollback has been done on the live site; the way back has only been rehearsed on this machine (L02).
- **READY work not yet live**: about 32 READY records after train 4 (42 before; about 10 went live, and landmarks stayed out). B11 and A7 went live in train 4b; most of the rest is in train 5. Some of the 42 are tools or documents that never ship to the page.

## 9. What Drone View had on the evening of 6 December and has lost since (short table, asked for by H1)
Compared with cosmic 31af584 (live about 15:21Z) and live d2988c0. The evidence is the commit in each row.

| What was there | When and why it went | Did the owner ask for that? | What brings it back |
|---|---|---|---|
| 3D lattice pylons with crossarms along the lines | Commit 018159d (WP15, 17:35Z, live in train 3 at 19:44Z). It applied the rule "towers only where a section is tagged overhead" to GridAtlas's files, which carry no such tags, so every pylon went. | No. He asked (addendum 5) to stop claiming overhead or underground by style, and to show towers where there are pylons. The coordinator's note at 17:01Z already called "no towers anywhere" too little. Addendum 50 asks for them back. | N4's pylons at the mapped points of overhead lines, using the same lattice tables (in train 4c, being assembled now). ART-1 checks it against his September art, picture by picture. |
| Pylons rising in order of distance over 2.2 seconds | Same commit, 018159d. | No. | N4 brings a rise back, See Through's timing: each pylon 0.7 s, nearest first. ART-1 compares the two. |
| Conductors raised to crossarm height, with sag between towers | Same commit, 018159d ("no raised lines, no sag"). | Partly. Addendum 5 asked not to claim overhead by style; addendum 50 asks for raised conductors back. | N4's conductors strung between its pylons, with sag by voltage class (train 5); ART-1. |
| Towers assumed at every mapped corner of a line, with extra ones between | Same commit, 018159d. | Yes, in effect: addenda 5 and 17 say draw only what the source supports. | Not coming back as assumptions. N4 stands pylons only at mapped points. |
| Street map view (OpenStreetMap tiles) | Commit 985c783 (WP13, train 3). | Yes (addenda 6 to 8: satellite, dark wireframe, CARTO map). | Not coming back. |
| Landmarks (project beacons) | Never live. They were in the train 4 candidate and were taken out at ac0be44 (22:42Z) because a landmark took taps meant for a substation. | No; it was a fault. | FX1's tap fix, then a later train. |
Not checked yet: anything lost in the ground drawing (his 23:17 recording shows blurred ground and a black block). That is B06 and A6, both in train 5.
