# Drone View: where things stand

Kept by I4. Updated 22:42Z, 6 December. Read top to bottom; each part is a few lines.

## 1. Live now
- The live Drone View is **version 3b**: letting go of the stick makes the aircraft hover. Pushed 19:58Z.
- Checked by I4 at 22:08Z on the served file pilot-stick.js: it says stick version 3 with WP28, the settle speed 233, and "let go to hover". The train 4 file pilot-landmarks.js is not served yet (not found), as expected.
- Not on the live site yet: the speed law that stops FAST running away, Fly here in about three seconds, arrival and inspection, landmarks, 132 and 66 kV from height.
- Live GridAtlas is unchanged (generation 202611222343).

## 2. Ships next
- **Train 4 (the design freeze)**, by Z1. Candidate at d87de44. What it adds: the speed law (FAST no longer flies off or climbs by itself), Fly here in about three seconds, arrival and inspection beside the asset, landmarks with a tap that picks the substation under the finger, the build stamp, Next and Previous along the network, finding names as people type them, Back that never loses you, and no play layer on the Drone View page (no badges, streaks or praise).
- Where it is: the browser gate has run; six reds were traced by I1 and the two real ones fixed (the card's close button covered after the place tour; the place tour pushed off a phone screen by Landmarks). The push was held at 22:23Z on tester F4's finding (a landmark taking a tap meant for a substation). Z1 has fixed it: a landmark now answers only on its own diamond and never when a substation is within reach. The arrival row now stays empty while a card is open, and a scripted placement no longer folds the sheet. Candidate now d87de44. Last browser checks and ci.sh are running. Push expected about 22:55Z.
- **Train 4b**, straight after: 132 and 66 kV drawn at every height (the lines the owner asked for in addendum 37), alone, with the first-load limit raised for this one push to 1,250,000 bytes.
- How I4 will know each is live: train 4, the served landmarks file with the substation-first tap and the speed law in the core file; the build stamp in the page head; train 4b, the new one-share-for-every-voltage rule in the grid file.

## 3. Ready and waiting (for train 5, assembled by I3 on branch train/5-pre)
Order (I2's plan, now I3's): first B14 makes room under the 1.2 MB first-load limit (built: trial stack 1,145,869 bytes with ground, hand, 132 kV and pylons in), then the satellite ground (B06), height and the pinch (N2), the map's hand from high (A4), the hand and the frame (N5), the arrival height cap (V1's pair), megawatts not stated (D5), the UKPN back-off (D1), the secondaries (A7), Nearest grid at once (D2), the overview map on CARTO dark (D3), core hygiene last (B08).
I3 has started: train/5-pre holds the 132 kV branch on top of the train 4 candidate (1,237,630 bytes, over the limit until B14). Waiting for B14, A8b, A6 and D7 to be READY.

## 4. Being built now
- A4b (double tap from high), A6b (ground to the horizon), A8b (the owner-rules test corrected), N6 (one-hand flying), B14 (first load), R2 (picture date, view in words), L01b (ci.sh fixes and folding the five vaccine pull requests into one).
- Testers flying Drone View: F2 to F5 (own substation, Thorpe Marsh, Cleve Hill), T06 (finding by name).
- SatNav study and steering compass: SN1 and SN3 at work, SN2, SN4, SN5 waiting.

## 5. Only the owner can do
1. **Vaccine pull requests on CVAA, 6 to 10** (or one fold of them that L01b is preparing). What they are: automatic checks that stop five kinds of swarm mistakes coming back. If yes: merge them on GitHub (or the fold when it appears). Recommended: yes; nothing waits on it.
2. **GridAtlas draft pull request 174**: the "Open in Drone View (3D)" button on map cards, as a preview only; production unchanged. Recommended: look at the preview on the phone, then merge.
3. **GridAtlas pull requests 171 then 172**: the loading fix for the custom domain. 171 adds a preview but also changes one workflow file, so it is yours to merge. 172 makes generation 202612061623 the live GridAtlas: only you can accept a live generation, after a look on a real phone, naming the generation.
4. **The test on your phone** once train 4 is live: country to a site, letting go, FAST.
5. Older questions still open (INDEX points 1, 8, 9, 11, 20): licence notices (d3 port, See Through's licence label, two NESO terms, Elexon), the ten well-known substations shown as hidden, and whether offshore platforms count as seen.
Not yours any more: the held workflow files (addendum 34 lets Z1 commit them after train 4 is live and proven).

## 6. Open faults, by name
- FAST runs away and a held stick climbs: live today; fixed in train 4.
- 132 and 66 kV missing from height: live today; fixed in train 4b.
- A project with no stated size reads "0 MW" (1,126 pins): D5, train 5.
- Projects under 5 MW vanish from 2,500 m up, which hides those of unknown size: R3, train 5 (needs B14 first).
- An unknown voltage drawn as 33 kV in two functions (3D lines and dark effects in some files): D6 fixed two, D7 has the rest; D7 not started.
- Things that cannot be seen still animate (dots on City Road's tunnels, dashes on straight-line estimates), a 220 kV site labelled 275 kV, no 220 kV row: D7, not started.
- The first-load size is at its limit: B14, first in train 5.
- The owner-rules test still has a stale 66 kV probe in train 4 (H13): A8b has the fix on its branch, not in train 4; named in the manifest.
- Two machine-timing reds in the gate (stick deceleration, zoom-out frame time) traced to load, not code; reruns pending.

## 7. Gaps between lanes (nobody has them yet)
- I3's train 5 plan (22:12Z) now lists nearly every READY package (harness, hand-off, pylons, Pipeline News pins, top strip, pattern register, learner pieces, G1's fixes, the journey and review tests, A8b with D6, D7, B08 last). Still in no plan: **Nearest grid at once (D2)**, **the overview map on CARTO dark (D3)**, **A7's secondaries step**, and R2 once READY. I2's plan had all three. Told to the coordinator and I3.
- I2's two items, now owned: **A8** (the rules test, A8b) gives its probe layer a group and lets H36 find the sheet's fold in the inspection module: both on A8's branch, not READY; I3 holds B08 until then. **A2** reads the module order the new way once B08 lands: done in A2's harness, which I3 takes as step 2.
- R5's ruling (play layer off the Drone View page) is carried out in train 4 by Z1: closed.

## 8. Measures (asked for in INDEX 61; I4 updates them after every push)
- **READY to LIVE**, for the 12 packages live so far (train 3 and 3b): median 2 h 15 min, quickest 1 h 01 min (WP09), slowest 3 h 38 min (WP11). The clock starts at the package's first queue entry, or its READY file where it never queued. Train 4 packages have not gone live yet. The oldest is B01, READY at 18:40Z, so 3 h 47 min and counting at 22:27Z.
- **Waiting for the browser** (the slot's own numbers at 22:24Z, ticket system since 19:53Z): a builder's run waits a median 11 min 44 s, 90th percentile 31 min 31 s, worst 39 min 57 s, for a run of about 2 min 22 s. Gates wait almost nothing. Before tickets, the median was 8 min 20 s and the worst nearly an hour. 18 of 29 builder runs were red.
- **Integration failures on the candidate for train 4**: I1 traced 9 reds while the candidate was assembled. 4 were real package faults (landmarks colour, the place tour's timing, the card's close button covered, the place tour pushed off screen); the rest were stale tests or machine load. Z1's full browser gate: 10 of 31 suites red on the first run. One push stopped at 22:23Z on a tester's finding (F4: the landmark still takes taps meant for a substation).
- **Deploy time** (GitHub, push to live): push 2 took 12 min 04 s, train 3 17 min 25 s, train 3b 17 min 43 s. Almost all of it is the build; the deploy itself is about 14 s.
- **Verified rollback time**: none yet. No rollback has been done on the live site; the way back has only been rehearsed on this machine (L02).
- **READY work not yet live**: 42 READY records. About 12 go live with train 4, B11 and A7 with train 4b, most of the rest in train 5. Some of the 42 are tools or documents that never ship to the page.
