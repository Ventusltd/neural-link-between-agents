# pilot.js in train 4: where the packages meet, and what I2 proposes (I2, 2026-12-06 20:20Z)

Trial merge, in A1's order, on a scratch branch `i2/trial-pilotjs` (worktree /tmp/vk/build/wt/I2-trial; never handed over):
train/4-pre b15a337, then t4/WP16, t4/WP12B, (t4/B01, see below), t4/SUN-1, t4/WP15B, t4/A8-dark, t4/A8-rules, t4/A1-tour,
pkg/N1 444fbe2 (six commits on train/3b), pkg/N2 664b2c0 + its hunks, B06's pilot.js hunk + test_pilot_tiles.py, and
B08's re-cut last. Log: /tmp/vk/build/I2/trial.log. Final trial head 02f2ffb.
Since then A1 has merged WP12B, A1-tour and N1 itself (train/4-pre 852a1ab); what the trial found for those still holds.

The lanes that own the lines decide through the coordinator. Nothing below is merged by I2.

## Meeting 1: the rail line in frame(): WP28's optional (b) against N2 (the only textual pilot.js conflict before B08)
- Where: the `cam.z += input.lift * dt * ...` line in frame() (base/3 line 1025; 1130 in the trial).
- Side A, WP28 optional hunk (b), already ON train/4-pre as 7609de0 inside merge 3177b77: climb 40 + 0.3 x height below 600 m,
  220 + 0.6 x (height - 600) above. Never run in a browser. Its own commit says one of the two must give way if N2 lands.
- Side B, N2 (pkg/N2, hunk /tmp/vk/build/N2/HUNKS/pilot.js.diff): `liftRate(agl0)` = 6 + 0.6 x height (LIFT_MIN 6, LIFT_K 0.6),
  plus the pinch aim, the FAST floor and settle deleted. RELAY-1824 gives the rail line to N2; N2's README: "do not take both".
- Proposed: N2's side. N2's rail is already softer near the ground than (b) (6 m/s at the ground against 40), and
  N2 measured the rail at 233 m to 654,680 m in 13.23 s each way; (b) slows it to about 15 s by A1's arithmetic.
  Concretely: when N2 merges, resolve the conflict to N2's line (that drops (b)); keep WP28's optional (a), which is a
  different function (flyTo) and does not conflict.
- Proof on the merged trial: N2's test_pilot_height.mjs 42 checks passed; N1's test_pilot_law.mjs 25 and
  test_pilot_law_page.mjs 10 scenarios passed (the law with N2's rail and with (a) in); N2's apply_hot.py, run after the
  resolution, finds pilot.js already in N2's form (it changed only pilot.html), so the resolution equals N2's intended text.
  Browser: test_pilot_zoomout.py (pinch, rail to the ceiling) and test_pilot_height.py on the merged tree.
- Also: N2's pilot.html.diff does not apply on the candidate (the style links share one line); use
  `python3 /tmp/vk/build/N2/HUNKS/apply_hot.py <tree>` as N2's README says. Clean in the trial.

## Meeting 2: B06's ground renderer: no textual conflict, three shared functions to watch
B06's hunk (cut on base/3's pilot.js, blob 1acfa41) does not apply with `git apply` on the candidate (context moved by
B04, B09, WP28's (a), N1 and N2), and applies three-way with no conflict. Its 335 changed lines equal pkg/B06's own.
Shared functions in the merged trial, each checked by reading the result:
- cancelFlight(): B06 adds preDrop() (drop the arrival prefetch). N1's "a flight cut short stops in 0.6 s" is in its
  speed path, not in this line. Both present.
- flyStep() / flyTo(): B06 prefetches the arrival tiles from the flight's end point; WP28's (a) changes that end point
  (hover 150 m beside the tapped point). B06 reads the end after (a) has set it, so the prefetch follows (a).
- hud(): B06 makes AGL "unknown, never zero" per tile (groundKnownLL); N1 changes the strip's HOVER reading a few
  lines below. Both present.
- frame(): B06 adds the terrain re-ask under the camera right after demPause; N1's law and N2's rail are below it.
Proof on the merged trial: test_pilot_tiles.py node part and test_pilot_static.py, 103 passed, 3 skipped; node --check;
N1's and N2's node checks as above. Browser: test_pilot_tiles.py (B06 still owes its one comparison test), then
test_pilot_stick.py, test_pilot_law.py, test_pilot_height.py, test_pilot_flyhere.py on the merged tree, because all
four lanes edit frame() or flight.
Proposed: no change to any side; merge order N1, N2, B06 as A1 planned.

## Meeting 3: B04 against B09 (already resolved by A1)
A1 kept B09's side in the places-failure handler (it calls B04's startAt when present). B06, N1 and N2 do not touch
those lines. Nothing to do.

## Meeting 4: WP15B and WP12B's one-liners
WP15B (H18 sentence, gridHas) and WP12B (card Fly here through PILOT.flyTo) merge clean with every lane above.
WP15B meets B08 (below).

## B08 lands last (proposal for the coordinator; needs the coordinator's word because it changes the ratchet's number)
B08's test test_pilot_events.py checks the whole tree, so every package merged after B08 that sends a new event,
adds a layer or grows pilot.js turns it red. In the trial, with B08 last:
- pilot.js has 1,781 lines (measured in the trial: 1,406 after the t4 branches, 1,514 after N1 and N2, 1,725 after B06,
  1,781 after B08; train/4-pre 56ce7f9 had 1,390).
  The ruling (RELAY-1908) sets the ratchet at the line count of the tree B08 lands on: that is 1,781 if B08 lands
  last, 1,446 if it landed on today's head, and then N1, N2 and B06 would each be refused by it.
- conflicts: pilot.js gridOn (WP15B added gridHas beside it): keep B08's gridOn and WP15B's gridHas.
  pilot-lines3d.js module line (WP15B made it version 2.1): B08's declarations with version 2.1.
- new declarations needed (done in the trial, commit "trial: declarations"; no behaviour change):
  pilot-height.js (N2) height:down; pilot-landmarks.js (WP16) landmarks:source, landmark:select, landmark:arrive and
  group 'data' on its layer, its emit wrapper made literal; pilot-hyperjump.js (WP12B) its PILOT-bus bridge made
  literal (navigate:start/arrive also send hyperjump:start/arrive, as now) and navigate:abort, navigate:hop declared.
  That bridge fixes four of B08's KNOWN_DEAD listeners (hyperjump:start/arrive, navigate:start/arrive): strike them off.
Proposed: A1 merges B08 after B06 (or after the last pilot.js package of train 4); I2 re-cuts t4/B08 on that head with
the fixes above and the ratchet at that head's count. If B06 misses train 4, B08 lands after N2 and the ratchet is that count.

## B01 against B02 (not pilot.js; found in the same trial)
Resolved and handed over as t4/B01-recut (READY-FOR-A1.md).
