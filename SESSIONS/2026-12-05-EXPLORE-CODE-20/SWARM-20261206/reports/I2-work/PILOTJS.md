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

## Meeting 2: B06's ground renderer: no conflict, before or after N1 (corrected 20:50Z)
- Fact: B06's hunk applies with plain `git apply` on 852a1ab (N1 in) and three-way on eacac89; B06 re-cut it on 852a1ab
  (pkg/B06-recut b30258e). It touches none of N1's lines and none of N2's (N2's rail and pinch, base/3 911-924 / live
  build, untouched; B06's one line in frame() sits after demPause). I1's forecast F3 (a conflict after N1) is not
  reproduced; a likely cause is applying the hunk on a tree that already merged pkg/B06, whose own commits carry the
  same 335 changed lines (merging pkg/B06 gives byte for byte the pilot.js the hunk gives). Take one or the other, never both.
- Trial on A1's head 9bf1e0c (20:40Z): ci.sh --trial "0 (head) 9bf1e0c GREEN; 1 pkg/B06-recut 1308780 GREEN";
  A2's harness --strict "6 files, 2 failed" with and without B06, the same failing checks (H13 132 kV at 35 km;
  wide kinds 132 kV at 300 km dark view), both waiting for B11. Node: test_pilot_tiles.py + static 100 passed, 3 skipped;
  N1's test_pilot_law.mjs 25 and test_pilot_law_page.mjs 10 pass with B06 in.
- Coordinator's ruling (RELAY-2032): clean and green, so B06 goes in before N2, and N2 cuts on top. New order: N1 (in), B06, N2, B08 last.
- Shared functions to watch in the browser (no text overlaps): cancelFlight() (B06 adds preDrop); flyStep()/flyTo()
  (B06 prefetches from the end point WP28's (a) sets); hud() (B06's unknown ground per tile beside N1's HOVER strip);
  frame() (B06's terrain re-ask after demPause, above N1's law and N2's rail). Suites: test_pilot_tiles.py,
  test_pilot_stick.py, test_pilot_law.py, test_pilot_height.py, test_pilot_flyhere.py on the merged tree.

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

## The debt: pilot.js grows from 1,288 (train 3) to about 1,781 lines in train 4 (coordinator, INDEX.md point 29)
Blocks that could leave the core for modules, least risk first (line numbers on 0cbe208 = head 9bf1e0c + B06, 1,692 lines):
1. The speed law, `var LAW = (function () {...})()` to `PILOT.law = LAW` (1246-1282, about 37 lines). Pure, no state
   of the core, already tested in node on its own (test_pilot_law.mjs). Move to pilot-law.js loaded before the core
   reads it; frame() keeps the one call LAW.step(flyS, flyI). Lowest risk.
2. The data door, `// ---- data (W01-S19)` to `PILOT.data = {...}` (788-907, about 120 lines): fetchAny, the host
   order, retry, FAIL_TEXT. Self-contained behind PILOT.data; every module already goes through it. Must load first
   (before any module fetches), so it becomes a script tag before pilot.js or an IIFE at the top of the same bundle.
3. The places layer, pylons-real geometry (38-83), buildPlace (401-415), drawPlaces (1098-1182), about 150 lines:
   B08's own plan (R6 item 4, pilot-places.js). Touches flyToPlace framing, nearest() and the card, so it needs one
   owner and test_pilot_lines3d.py / the stray-line harness check as its proof.
4. The ground renderer, terrain and tiles (118-340: demAt, tileWindow, prefetchArrival, the cache) and drawSat/drawGrid
   (990-1097), plus groundDebug and PILOT.tiles (1575-1600), about 350 lines, most of it B06's. The largest saving and the
   most coupled: frame(), flyStep(), cancelFlight() and hud() call into it, and B06's comparison test pins its pixels.
   Do it as a lane of its own after train 4, with B06's test_pilot_tiles.py and A2's harness as the guard.
5. The label pass (flushLabels, 1183-1245, about 60) and the panel dock (727-787, about 61): moderate, both
   touched by many modules through PILOT APIs; later.
Moving 1 to 3 is about 300 lines (back to about 1,480 after B08 lands); with 4, about 1,130. Each move lowers B08's
ratchet in the same commit.

## pilot-ukpn.js: D1 (pkg/D1 db7b542, back-off) and N5 (e8ee8a7 in pkg/N5 1b4ce35, the frame) (21:20Z)
- Text: they do not collide. Both orders merge onto train/4-pre 5d8926e with no conflict (D1 then N5, and N5 then D1).
- Meaning: separate parts of the file. D1 changes the loading path: load(force), the back-off while the UKPN host
  fails (fail.n, fail.until), randomSite and the card's Retry use load(true), and P.ukpn gains retry() and backoff().
  N5 changes the drawing path: the nearest list kept between frames in typed arrays (refreshNear, at most once a
  second at a hover, 250 ms apart at least), names on the map in place of ids (siteName), and P.ukpn.stats(). The two
  hunks are next to each other only at the P.ukpn object (D1 adds retry/backoff before count, N5 adds stats after
  find): git puts both in.
- Order proposed: N5 first (READY, ci.sh green on A1's head with it, see the trials), then D1 when its browser red is
  settled (RELAY-2002: its back-off reports "timeout" where the contract and test_pilot_browser.py expect "error").
  D1's fix of that state does not touch N5's lines.
- Checks on the head with both: D1's test_pilot_ukpn_backoff.py 1 passed; N5's test_pilot_fluid.mjs 7 checks passed;
  ci.sh on 61bc931 (head 5d8926e + N5 + D1): "GREEN: 0 broken, 17 expected, 1 not run".
- A7's hunk 5 (the secondaries in view) changes which sites are drawn, which is N5's refreshNear: cut it again on
  top of N5 (and D1), as the coordinator says; it will meet N5's typed-array list, not D1.
