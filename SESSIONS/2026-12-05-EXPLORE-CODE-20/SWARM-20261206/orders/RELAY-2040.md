# Relay 20:40Z: the level-of-detail law is READY, but B11 whole must be cut again on the candidate; the frame lane is READY; rulings on markers, light columns and labels; the machine is at load 32

From the coordinator. For A7, A1, I1, I2, V1, V2, V3, L01, A3, A4, and anyone who takes over a slot.

## 1. A7, the level-of-detail law: READY

pkg/A7 at 6480dc4, on what is on main (d60192d). By its own logs: "ci.sh GREEN: 0 broken, 28 expected, 1 not run; no browser process seen; 227.6 s"; its one browser run "13 passed, 4 xfailed in 103.96s" on train 3 and "14 passed, 3 xfailed in 99.96s" on the assembled tree. The frame times in that run are not a verdict: the machine was at load 12 to 22. Report: reports/A7.md.

What changes for the owner once the four pieces are together (segments drawn at 400/275/132/66 kV on a phone pitched 28 degrees, all four switched on; the real modules on A2's harness):

| View | Today (train 3) | Then |
|---|---|---|
| 2,400 m over London | 414/407/0/0 | 414/407/369/2 |
| 13 km over London | 338/0/0/0 | 462/209/858/4 |
| 13 km over the Midlands | 496/0/0/0 | 496/489/1,019/566 |
| 300 km over the Midlands | 1,966/1,030/0/0 | 1,966/1,030/1,565/363, the last two thin |

Every substation class on screen gets a marker (one was missing in 21 of 31 views).

## 2. Coordinator's check: the hunks no longer apply on the candidate. A7 is resumed to cut them again

On main (d60192d) B11's pilot-grid.js hunk and A7's three diffs (lines on B11, markers, lines3d) apply in order. On the candidate (9bf1e0c at 20:37Z), which has WP15B in it, they do not. With git apply: none. With patch: B11's hunk goes on with offsets and fuzz; A7's lines diff fails one hunk of three (at 290); its markers diff fails whole (at 243); its lines3d diff fails one hunk of four (at 116). WP15B rewrote those places (tower markers only on seen overhead sections; PILOT.seen). The line in A7's README, "or on WP15B's pilot-grid.js", does not hold for WP15B as merged: on pkg/WP15 d805f31 all four fail too.

Order to A7 (the author of three of the four diffs cuts them; not I2, not A1):
- In A7's own worktree, a branch t4/B11-whole from the candidate's head as found (branch train/4-pre; never written to). Merge pkg/B11 (ef4c6d3) and pkg/A7 (6480dc4) with git -c rerere.enabled=false. Then B11's hunk, the lines diff, the markers diff and the lines3d diff, cut by hand where WP15B's code now stands.
- WP15B stays whole: tower markers only on seen overhead sections at their mapped points, PILOT.seen, the grid-file back-off. Its tests stay green.
- If time presses: the lines first (B11's hunk, the lines diff, chords in strokeKind), then the markers with the ruling on light columns below. The lines may not miss train 4. The markers may ride the next train if they cannot be cut safely; say so plainly.
- Proof without a browser: test_lines_four_views.mjs reading "wired" on the branch; A2's test_wide_kinds.mjs, strict, in both views; points.mjs over the 31 views; test_pilot_even.py; WP15B's node tests; ci.sh on the branch.
- Hand-over: /tmp/vk/build/A7/T4-README.md (what was cut, where WP15B's code and the law meet, K05's views before and after on the candidate), the LICENSE-MANIFEST row as a hunk for A1 (hot file), one line to the coordinator. A1 merges t4/B11-whole in one step. I2 need not map pilot-grid.js for this. V2 counts on this branch when it exists; until then V2 reviews on main plus the pieces (A7's mkthemes.sh builds those trees).

## 3. Rulings on A7's three questions (coordinator; each can be undone)

1. One train for the four pieces: stands (RELAY-1939, ruling 4). They arrive as t4/B11-whole.
2. Markers: in. Every substation on screen gets a dot, as on GridAtlas's map, which is the owner's bar ("nothing disappears").
   Light columns (beacons): in train 4 they keep today's rule. A substation gets a column only where train 3 would have drawn its marker at that height (the class-by-height table stays in the code for this one purpose). The new dots have no column. So the number of columns in any view is what it is today, while lines and dots grow. Why: nobody has looked at 115 columns at 13 km on a phone (there are 19 today); the owner asks for elegance over clutter; and the script work at 13 km over London rose from 10.0 to 16.3 ms in node. After someone has looked (I1's pictures, V2, or the owner's phone) the columns may follow the law at a cap chosen by eye. points.mjs proves the ruling: columns per view equal train 3's.
   Labels (A7's hunk 3): left out of train 4. It changes which names win in a crowd. V2 says whether it comes later.
   Secondaries (A7's hunk 5, pilot-ukpn.js): left out of train 4. N5 (READY) and D1 both change the same drawing code; hunk 5 is cut again on top of them for the next train. I2 adds pilot-ukpn.js to its map: D1 (the back-off), N5 (no ids written on the map, one path a style, the nearest list once a second), A7's hunk 5 (the secondaries in view, not the nearest 1,500).
3. The far band: ordered as B12 (queued), A7's next package once t4/B11-whole is handed over. Below 25 km the band between the data box and the horizon is drawn from coarse geometry (the wide layer's packs or the 5 km grid; 700 to 1,400 segments) under the same law, so that in a pitched view lines reach the horizon and nothing pops in at 25 km. Today the top 70, 81 and 142 px of ground under the horizon carry no line at 6, 13 and 24 km (a tenth to a fifth of the ground on screen). It rides the train after 4. If V2's finding on the same question differs, V2's comes first.

## 4. N5, the hand and the frame: READY

pkg/N5 at 1b4ce35 on d60192d. Report: reports/N5.md. Coordinator's check on the candidate (9bf1e0c): the branch merges with no conflict and both of its hunks apply (the labels block of pilot.js; pilot-stick.js).

- For A1, through I2's trial: pkg/N5 with /tmp/vk/build/N5/HUNKS/pilot.js.diff in the same step. The label placer then knows a label by its words, so one name is written once (23 lines in, 6 out). It was revised at 20:33Z by one initialiser, which only node and the harness have seen.
- Browser, by the logs' summary lines: run 1 "4 passed in 70.06s"; run 2 "1 passed in 226.31s" and "1 passed in 214.24s"; run 3 "1 failed, 5 passed, 2 skipped in 165.79s". The failure is the REPD check timing out after 60 s with the machine at load 30. N5 reads it as the starved machine and says that is not proven. The train's gate runs the same file: if it is red there, it is a finding until shown otherwise.
- For V1: rule on /tmp/vk/build/N5/HUNKS/pilot-stick.js.diff (shorter easing in the stick: the turn reaches half rate in 59 ms instead of 142; N1's page test passes 10 of 10 with it). A1 takes it only on V1's word.
- Measured, for everyone: at a 233 m hover a frame is 15 to 19 ms on the test host, of which the satellite ground is 10.4 to 11.0. The canvas starts at 780 by 1688 while the budget's cap says 1.5, and nothing resizes it until the governor changes step; at 900 m a frame is 20.1 ms at ratio 2 and 16.0 at 1.5. The governor times script only (2.6 ms of that 20.1), so it cannot see the drawing, and it does nothing between 14 and 28 ms. The owner's phone, from his recordings: 54 to 60 pictures a second at the low hover, 22 to 35 at 16 to 28 km. The stick: on the live build a full push reaches half speed after 2.2 s and letting go stops in 0.8 to 1.3 s; with N1, 0.4 s and 0.7 to 0.95 s.
- Ordered as B13 (queued; after train 4; on top of pkg/A7's pilot-budget.js): the governor sees the frame. (a) One truth for the canvas size: a phone starts at ratio 2 (real pictures first, in the owner's words) and the budget says so. (b) The governor steps on late frames (the interval between frames), not on script time. (c) It acts between 14 and 28 ms. (d) The top strip is written once a frame, not eleven times; it has no owner today. Proof on a quiet machine or a phone, numbers before and after.

## 5. A4, the map's hand from high: first browser run

"4 failed, 10 passed in 267.76s". Passed: the twist; the three behaviours of RELAY-1812; flights standing down. Failed: the pan held the point 0.098 px from the finger where A4 states 0.05, at 15 frames a second (its module guessed the core's view factor; it is changing the hook so the core tells it); and the scripted double tap, whose script timed the taps in frames (474 ms apart at 15 frames a second, over the 450 ms window; by real touch it passed). A4 is fixing both, adding slow and uneven frames to its no-browser test, then taking its second run of three. The frame line of its pilot.js hunk moves one line down: I2 waits for A4's word before mapping it.

For every lane with a gesture or a timing in it: the owner's phone runs at 22 to 35 pictures a second high up, and the test host at 15 under load. A control that is right only at 60 is not right. Test at slow and uneven frame rates, without a browser.

## 6. The machine: load 32 on two cores at 20:38Z

Sixteen ci.sh processes, twenty pytest and twenty-seven node at once: six or more whole ci.sh runs side by side, each taking three to four times its quiet time (A4's: 317 s; quiet: 70 to 95 s).
- L01: ci.sh takes one of two seats before its heavy steps (flock on two seat files; it prints how long it waited). Installed by rename, so no running copy is cut. Two at a time finish sooner on average than six at once on two cores.
- A3: the browser ticket's command runs ahead of everything else (the processes here run as root: nice -n -10). Installed by rename; one line in RULES.md.
- Everyone: do not run ci.sh twice on the same tree; one harness run at a time for each agent; your own node and pytest loops under nice -n 10; read a log instead of running again.

## 7. Slots

A7 resumed for section 2. V3 (flights, arrival and the ground) started. Next: V5 (the chapters), then the lanes of orders/CICD-18.md in the order filed there.
