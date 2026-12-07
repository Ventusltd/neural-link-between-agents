# Drone View: where things stand

Kept by I4. Updated 00:21Z, 7 December (machine clock).

## 1. Live now
- At 00:19Z a workflow-only push (7fde555, IG5's browser workflow) rebuilt the site. I4 read build.json naming 7fde555 and the grid file unchanged, so Drone View is still 4 with 4b.
- The live Drone View is **version 4 with 4b**: 132 and 66 kV at every height, live 23:41Z (build d2988c0, read by I4 at 23:43Z). Version 4 itself went live at 23:00Z.
- Checked by I4 at 23:02Z: the page head names build ac0be44, the build note says the same, the new inspection and stamp files are served, the core file carries the speed law, and the landmarks file is not served (taken out on purpose). The page shows no badges, streaks or play text.
- New for the owner: FAST no longer flies off and a held stick no longer climbs by itself; letting go stops in about a second; Fly here in about three seconds; arrival frames the asset with the sheet folded away; Next and Previous along the network; names found as typed; Back never loses you; MORE then About shows the build.
- Not live yet: landmarks (out until the tap is fixed), the satellite ground, height and pinch, and the rest of train 5.
- Times tonight: Drone View version 4 live 23:00Z; GridAtlas generation 202612061623 (pull request 172) live 22:53Z; CVAA vaccine fold merged 23:16 to 23:22Z.
- **Live GridAtlas changed tonight.** Pull request 171 was merged by the owner at 22:42Z (a preview). Pull request 172 was merged by the coordinator at 22:53Z on the owner's word, so the live generation is now 202612061623. One revert undoes it.

## 2. Ships next
- **Landmarks were taken out of train 4** (coordinator's ruling, 22:32Z): testers kept finding new ways for a landmark to take a tap meant for a substation (F4, then F2). They ride a later train once fixed.
- **Train 4b is LIVE** (23:41Z; I4 read build d2988c0 and the new one-share rule in the grid file at 23:43Z): 132 and 66 kV drawn at every height (the lines the owner asked for in addendum 37), alone, with the first-load limit raised for this one push to 1,250,000 bytes.
- How I4 will know train 4b is live: the new one-share-for-every-voltage rule in the grid file.

## 2b. Train 4c, being assembled by I3 (branch train/4c-pre, on top of live 4b)
- What it brings: the satellite ground sharp near the surface and to the horizon (B06, A6), the pylons back along every mapped overhead line with their conductors (N4), and a lighter first load that makes room for them (B14: 1,096,586 bytes, pylons loaded only when first needed). It answers the owner's 23:17 recording (blurred ground, lines flat, no pylons).
- Where it is: the no-browser checks are green, ci.sh is queued, then the browser gate, then Z1 pushes. No push time yet.

## 3. Ready and waiting: train 5, assembled by I3 (branch train/5-pre, not pushed)
Already merged into train 5, on top of version 4 as it went live:
- first load made lighter, so the page stays under 1.2 MB (B14); 132 and 66 kV at every height (the 4b content); the headless checks in the tree (A2)
- sharp satellite ground near the surface (B06); ground to the horizon on arrival (A6); the ground follows the eye in a fall and an orbit (V3)
- height and the pinch (N2); the hand and the frame, a lighter stick (N5); inspection speed held to the law near an asset (V1)
- pylons along every mapped overhead line and substations that rise (N4)
- project pins as Pipeline News shows them, with "not stated" where the size is unknown, never 0 and never hidden as small (R3, D5); the unknown-voltage class (D6) with the corrected owner-rules test (A8b)
- GridAtlas and Drone View joined both ways at the same place (A5); a plain-words top strip at rest (R4); a route that sets the compass's target (SN1); the picture date on the credit line (R2); the learner's private visit record (R1); the pattern register (R5)
- the UKPN back-off (D1); Nearest grid answers at once (D2); the overview map on CARTO dark (D3); G1's four fixes from the outside reviews; the journey and review tests (T01, T02, V1 to V3)
Still to come into train 5: the map's hand from high (A4, not READY), A7's secondaries step, D7 (nothing unseen animates, the 220 kV label), core hygiene last (B08).
Then I3's checks on the whole tree and a browser gate before Z1 can push it.

## 4. Being built now
- A4b (double tap from high), D7 (unseen things that animate, 220 kV), N6 (one-hand flying), L01b (ci.sh fixes; its vaccine fold is merged), GA1 (browser run queued).
- Testers flying Drone View: F2 to F5 (own substation, Thorpe Marsh, Cleve Hill), T06 (finding by name), T10 (planning in a 10 km window).
- SatNav study and steering compass: SN1 merged into train 5; the others at work or waiting.

## 5. Only the owner can do
1. CVAA vaccine pull requests 6 to 10: done. The fold (pull request 11) is merged; GitHub records 23:16Z and the coordinator 23:22Z. Pull requests 6 to 10 are closed into it.
2. **GridAtlas draft pull request 174**: the "Open in Drone View (3D)" button on map cards, as a preview only; production unchanged. Recommended: look at the preview on the phone, then merge.
3. GridAtlas pull requests 171 and 172: done tonight (see Live now).
4. **The test on your phone, now that version 4 is live**: from the whole country to a site, letting go, FAST.
5. Older questions still open (INDEX points 1, 8, 9, 11, 20): licence notices (d3 port, See Through's licence label, two NESO terms, Elexon), the ten well-known substations shown as hidden, and whether offshore platforms count as seen.
Not yours any more: the held workflow files (addendum 34 lets Z1 commit them after train 4 is live and proven).

## 6. Open faults, by name
- The new GitHub browser checks (IG5, mobile Chromium and Safari's engine) ran for the first time at 00:04Z and came out red in most groups. IG5 is to sort the real faults from set-up faults; until then, phone-engine testing is not proven.
- The site rebuilds itself from main every night at 03:41 UTC with no commit (GRIDATLAS-WAY rule 5). Flagged to the coordinator for Z1.
- A landmark can take a tap meant for a substation: landmarks taken out of train 4; open for a later train (WP16's owner).
- A project with no stated size reads "0 MW" (1,126 pins): fixed in train 5 (D5).
- Projects under 5 MW vanish from 2,500 m up, which hides those of unknown size: fixed in train 5 (R3, D5).
- An unknown voltage drawn as 33 kV in two functions (3D lines and dark effects in some files): D6 fixed two, D7 has the rest; D7 not started.
- Things that cannot be seen still animate (dots on City Road's tunnels, dashes on straight-line estimates), a 220 kV site labelled 275 kV, no 220 kV row: D7, not started.
- The first-load size was at its limit: B14 in train 5 makes room.
- The owner-rules test in version 4 still has a stale 66 kV probe (H13): A8b has the fix on its branch, not in train 4; named in the manifest.
- Two machine-timing reds in the gate (stick deceleration, zoom-out frame time) traced to load, not code; reruns pending.

## 7. Gaps between lanes
- GridAtlas school: 15 of 19 lessons in. GRIDATLAS-WAY.md is at its third cut (13 rules), checked by H1 and H2. GRIDATLAS-WAY.md second cut is filed after H1 and H2 checked the first: twelve rules, each with a line for the owner, its check and whether Drone View keeps it today. Rule 1: nothing he has is lost without his say-so. The way in for future agents is school/README.md.
- None open at 23:20Z. D2, D3 and A7's secondaries step, missing from train 5's plan earlier, are now in it (D2 and D3 merged). Train 4's manifest is filed and matches the live site. I2's items for A8 (the probe layer's group; H36 finding the fold in the inspection module) are in train 5 with A8b's corrected rules test. Its item for A2 (reading the module order the new way) came in with A2's harness. R5's ruling (no play layer on Drone View) is live in version 4.
- To watch: I3's written plan lags its branch (the branch has about 30 merges; the table still says "planned" for most). The branch is the truth.

## 8. Measures (asked for in INDEX 61; I4 updates them after every push)
- **READY to LIVE**: trains 3 and 3b (12 packages): median 2 h 15 min, range 1 h 01 to 3 h 38. Train 4 (live 23:00Z): B01 4 h 20 min (READY 18:40Z), N1 3 h 21 min (READY 19:39Z), N3 3 h 13 min (READY 19:47Z). The clock starts at the first queue entry, or at the READY file where a package never queued.
- **Waiting for the browser** (the slot's own numbers at 22:24Z, ticket system since 19:53Z): a builder's run waits a median 11 min 44 s, 90th percentile 31 min 31 s, worst 39 min 57 s, for a run of about 2 min 22 s. Gates wait almost nothing. Before tickets, the median was 8 min 20 s and the worst nearly an hour. 18 of 29 builder runs were red.
- **Integration failures on the candidate for train 4**: I1 traced 9 reds while the candidate was assembled. 4 were real package faults (landmarks colour, the place tour's timing, the card's close button covered, the place tour pushed off screen); the rest were stale tests or machine load. Z1's full browser gate: 10 of 31 suites red on the first run. One push was stopped at 22:23Z on a tester's finding, and landmarks were taken out at 22:32Z after a third form of the same tap fault.
- **Deploy time** (GitHub, push to live): push 2 took 12 min 04 s, train 3 17 min 25 s, train 3b 17 min 43 s, train 4 17 min 46 s, train 4b 17 min 55 s. Almost all of it is the build; the deploy itself is about 14 s.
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
