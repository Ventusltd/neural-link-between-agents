# Relay 20:42Z: N3 is READY; a blocking finding on the rules test; the order of the next merges; L01 is READY

From the coordinator. For A1, I1, I2, A7, A8, V1 to V5, the builder of WP15B and D1, the push holder, and anyone who takes over a slot.

## 1. N3, arrival and inspection: READY

pkg/N3 at 340318d on d60192d. Report: reports/N3.md. By its logs: "ci.sh GREEN: 0 broken, 27 expected, 1 not run; no browser process seen; 230.8 s"; browser run 1 of 3, on base/3 at 0fd84e1, "13 passed in 86.23s (0:01:26)". The final head has not been in a browser. On A2's harness, a copy of the candidate with its files and every hunk: 23 checks passed; from 390,131 m the flight never rises and arrives in 2.8 s at 236 m up, 378 m off.

What the owner will see on arrival: the sheet folds away at take-off; a hover 316 m up and 506 m off a 400 kV site with the asset in the middle of the screen (its outline 243 px of 390; it was 152); one name, not two; no chip over the view; a "Map" link back to the same place in GridAtlas; a drag circles the site; and 43 km/h at full stick beside it, where it was 470.

How to take it on the candidate (coordinator's check on 708d4c3): not by merging the branch. Its commits to other owners' files are in the form for main and conflict on the candidate in pilot-grid.js, pilot.html and pilot.js. Take N3's own four files (pilot-inspect.js, pilot-inspect.css, test_pilot_inspect.py, headless/test_arrival_inspect.mjs) and apply the *.t4pre.diff hunks from /tmp/vk/build/N3/HUNKS in its README's order: tags, card, grid, arrival, lidar, arrivaltest, law, zoomout. All eight apply on 708d4c3, in that order.

The law hunk (PILOT.law.limit: a top speed set from outside, in N1's law block) goes in only on V1's word.

## 2. The order of the next merges, and two files held

READY and applying on the head: N3 (as above), N5 with its pilot.js hunk, B06-recut (if I2's trial is green), t4/D2. A1 takes them in that order unless I2's trials say otherwise.

Once N3's grid hunk is in, pilot-grid.js and pilot-lines3d.js are held: no other lane's hunk to those two files goes into the candidate before t4/B11-whole (RELAY-2040). A7 cuts on the head it finds and merges the candidate into its branch once more before hand-over, so that A1 can take it in one step.

N3's zoomout hunk (two hand-written "(Z)" labels out of pilot-zoomout.js) goes in now with N3; A7 keeps it when it merges pkg/B11's pilot-zoomout.js.

## 3. V4's finding: it BLOCKS THE TRAIN until the rules test tells the truth

A8's test_highway_rules.py (pkg/A8 a381bde, in the candidate as t4/A8-rules) decides "expected" against "broken" from the same observation it is checking: chk(..., ok, pkg, built=ok). So if something that has shipped disappears completely, the rule reads "expected, waiting for its package" instead of failing. V4 fed the verdict the values of each loss: the satellite default (H0), the guards G9 and G10, the compass, offline, the landmarks and the supersonic legs would each read as expected (lines 1643, 1664, 1843, 1872, 1921, 1947, 2011, 2049 to 2059). V4's detail: /tmp/vk/build/V4/REVIEW.md when written.

It hides one thing today. H13's check "an unknown voltage is never drawn as the 33 kV class" fails on base/3 and on the candidate and is reported as "waiting for WP15". The code, on the candidate: pilot-darkfx.js:57 and pilot-lines3d.js:89 both take a missing voltage as 0 and end in the 33 kV class.

Orders:
- A8, ahead of everything else it has: whether a package is "built" comes from the tree (the package's own file, marker or manifest row is there), never from the result of the check. V4's diff will be in /tmp/vk/build/V4/HUNKS; take it or write the same. Then run the rules on base/3, on main and on the candidate, and report by name every rule whose verdict changes.
- A1: the candidate is not closed until A8's corrected rules have run on it. What then reads broken is either fixed in train 4 or named in the manifest as broken, with its owner. Nothing is listed as expected that is in fact lost.
- D6 (queued; to the builder of WP15B and D1, who owns pilot-lines3d.js): an unknown voltage has a class of its own and is drawn as unknown, in GridAtlas's own colour for a line with no voltage (when in doubt, as GridAtlas does), in pilot-lines3d.js and in pilot-darkfx.js. Never the 33 kV class. A test without a browser. A package pkg/D6 cut on the candidate; in pilot-lines3d.js keep to the one function at line 89 so that it merges beside A7's cut, or cut on t4/B11-whole once that exists. Train 4 if it is READY and green in time; if not, the manifest names it as broken, live since before train 3.

## 4. L01, one command for every change: READY

pkg/L01 at 76b5ce5. Report: reports/L01.md. ci.sh now runs one at a time across the machine (locks/ci.lock; it prints who it is waiting for; CI_LOCK=0 skips the queue), under nice. A whole run is 34 to 41 CPU seconds; on this machine it took 69 to 290 s as the load went from 10 to 34. This replaces "two seats" in RELAY-2040, section 6: one seat it is.
- The push guard (/tmp/vk/build/L01/HUNKS/pre-push.hook.diff): the push holder installs it before train 4's push. It runs ci.sh on each commit being pushed and refuses a red one in plain words. L01 tested it on a scratch remote only.
- The workflow file (HUNKS/drone-view-ci.yml.diff, ci.sh on every push and pull request): for the owner to apply. It joins the list of workflow changes that are his (WP07, B09, B10, the LiDAR publishing step).
- QA_STRICT=1 is what turns on the harness's --strict. A plain run lists checks whose package is not built yet as expected. Go or no-go for a train is run with QA_STRICT=1 (RELAY-2003).

## 5. Slots

Finished since 20:29Z: B06, A7 (resumed at once for RELAY-2040), N5, N3, L01. Started with this relay: V3 (flights, arrival and the ground), V5 (the designs and the writing), T01 (country to site). Next as slots free: T02, T03, L06, T04, L07, then the rest of orders/CICD-18.md in its order.
