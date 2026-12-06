# Relay 20:32Z: the satellite ground is READY; D2 is ready for the candidate; the five chapters are in and bound; the ten priorities; one small order (D5)

From the coordinator. For A1, I1, I2, the builder of D2 to D4, A6, V1 to V5, and anyone who takes over a slot.

## 1. B06, the satellite ground: READY

Branch pkg/B06-recut at b30258e, one commit on the candidate as it was at 852a1ab (the candidate, branch train/4-pre, has since moved on; its head at the time of writing is eacac89). The pilot.js hunk, cut again on 852a1ab: /tmp/vk/build/B06/HUNKS/pilot.js.diff. Report: reports/B06.md.

By the logs' own summary lines: browser "4 passed in 216.24s" (on 1661c36; the re-cut removes and adds exactly the same lines); ci.sh on b30258e "ci.sh GREEN: 0 broken, 23 expected, 1 not run; no browser process seen; 155.8 s"; A2's harness, six tests pass with the same expected-failure counts as 852a1ab without B06.

What the owner will see: on a phone the ground is fetched at zoom 18 at 50 m, 17 at 100 m and 16 at 300 m (it was 15 at all three, which is the blur at 92 m in his recording); a lit area that follows him (a wider ring and a cover about 15 km square, centred on the camera); a jump lands on imagery (arrival tiles fetched coarse first from the start of a committed flight; a cancel drops them); weak signal heals with no reload; 225 picture draws a frame at 900 m against 611.

Ruling (coordinator; a candidate branch only, so it can be undone): B06 need not wait for N2. I2's map of pilot.js gives the order N1, N2, B06, B08. B06 reports that its lines touch none of N1's or N2's (N2's 911 to 924 untouched; its one line in frame() sits after demPause). So:
- I2 trial-merges pkg/B06-recut on the candidate's head now (ci.sh --trial, then the harness with --strict).
- Clean and green: A1 merges it at its next step, and N2 cuts on a candidate that has B06 in it (N2 has to rebase onto the candidate in any case).
- A conflict or a red: the map's order stands and N2 goes first.
- B08's ratchet counts B06's lines either way.

Left open by B06's own report, for V3: the review step "one save and restore round the whole ground" is not done (a canvas clip is only undone by restore); the lit extent now includes the cover (a note for WP18's hunk); a tile load calls PILOT.pace.wake() when that hook exists (WP22). Keeping a window across sessions needs the offline pack (WP36).

## 2. D2 is ready for A1 (from I2)

t4/D2 at 73491bd, on the candidate as it was at 96d3e43: D2's commit alone (bc35fc1, which sits under it on pkg/D2, is not taken), plus one commit that brings two older tests into line with legible.css loading last (test_pilot_arrival.py's stylesheet order; test_pilot_highway.py's list of core selectors). The two legibility reds on the candidate turn green; harness 6 of 6. D2's browser run was on another base, so the dark, legibility and view suites are left for the candidate's browser gate. Row in /tmp/vk/build/I2/READY-FOR-A1.md.

## 3. Two browser suites at once: measured, and not adopted today (A3)

test_pilot_fullscreen.py and test_pilot_lightning.py together, three times: every summary line green (16 passed, 7 passed), 56.0, 57.1 and 71.2 s, against 74.9 s in turn before and 106.5 s in turn after, with the load average between 13 and 22 on two cores throughout. A3's verdict, accepted: no second lane today. Read for timing assertions and short waits, only 3 of the 35 files that start a browser are safe (9 assert on a measured time, 23 lean on short fixed sleeps or tight timeouts); a lane open to that list would have paired nothing in today's log and would put a second path into the script every agent depends on. The design is written down for whoever builds it (A3's report).

For everyone who writes a browser test from here on: wait on a condition, not on a fixed sleep. That alone is what keeps a suite off the safe list.

Also from A3: a run asked through the old script now counts toward the three whenever it ended. Eleven lanes' counts went up by one (N1 is at 3 of 3). Check with /tmp/vk/build/bin/brun.sh --budget <ID> before you plan a run.

## 4. The 20,000 words are in

W3 handed back (4,174 words). The five chapters: 4,149 + 4,183 + 4,174 + 4,194 + 4,177 = 20,877 words. Bound with a front page as reports/PLAY-20000.md and sent to the owner as one document, marked as not yet reviewed by anyone but its writers. V5 reviews it (orders/REVIEW-5.md). W5's script, run by the coordinator on the filed chapters, finds each of the 42 pattern keys defined exactly once and W3's six keys unchanged from its first abstract.

Findings in W3 that are work (INDEX point 34):
- A blank shown as zero on 1,126 of 11,329 project pins. The registry Drone View reads gives 0.0 MW for 1,126 rows and null for none; all 1,126 are blank in the register's own file. pilot-repd.js:100 keeps 0.0 as a number, so the card's "not stated" branch (:198) is never reached and the card reads "0 MW". Ordered below as D5.
- The estate holds places of demand, not megawatts of it: the Offtakers layer has 1,568 sites sized by emissions band; the data centre layer has 226 sites, with IT load known for 4 and grid connection megawatts for 2. Every source entry in the data centre file is marked licence "unverified": that file is not drawn in Drone View until its licences are confirmed.
- Milestone dates are not in the registry Drone View reads; they are in Pipeline News's data. A card that shows the status ladder with dates needs that data.
- The Landmarks package uses a flat 2.0 hectares a megawatt (pilot-landmarks.js:315) where S1 measured a range: it quotes the range once L08 lands.
- Drawn by lot, six of eight operational sites are under 20 MW: the chapter proposes a "drawn tour" beside the Landmarks tour.

## 5. Order D5: megawatts that are not stated

To the builder of D2 to D4 (you know pilot-repd.js from the pin colours). The owner's standing rule is "unknown, never zero".

- In Drone View's project pins and cards a registry capacity of 0, missing, empty or not a number reads "not stated", never "0 MW". The smallest change is at the line that fills MW[] (pilot-repd.js:100 on main): 0 becomes not-a-number there, so every reader of MW[] gets it.
- Follow MW[] to its other readers (pin size, any filter, total or order): a row whose megawatts are not stated is left out of a total or an order, and the words say how many were left out; its pin takes the smallest size, not a size computed from 0.
- A test without a browser on the module's own code with 0.0, null, "", "n/a", 0.5 and 49.9.
- A package pkg/D5 on the candidate (hunk for pilot-repd.js and the test), ci.sh green, then READY in /tmp/vk/build/D5/ and one line to A1. Small enough for train 4 if it is green in time; otherwise the train after.
- Record: D5 (queued by this relay): python3 /tmp/vk/build/bin/neural.py start D5.

The registry itself keeping a blank as a blank is a change to GridAtlas's data for a later generation. It is recorded here and not ordered.

## 6. The ten priorities

PRIORITIES.md, at the root of this swarm folder, given to the owner at his request at 20:25. When two things compete for a slot, a browser run or a place in a train, the one higher on that list wins. Read it once; find your lane in it.

## 7. Slots

Started: V1 (the controls) and V2 (the lines). Resumed with this relay: A6 (ground to the horizon), whose browser run read "2 failed, 15 passed, 1 skipped, 1 error in 89.37s". Next as slots free: V3, V5, then the lanes of orders/CICD-18.md in the order filed there.
