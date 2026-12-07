# JOY-1 package (owner addendum 70): Grid Explorer's joystick in Drone View; FAST becomes a plain accelerator

Base: cosmic train/dv5b-pre d027a44fe319dfb3313b238cc8f0c01d0535c187. Head: pkg/JOY-1 448f4dd2f5568b0147ed668147649c8ce803fdd0 (one commit; the patch in this folder, `git am` on d027a44, rebuilds its tree exactly). Merges clean onto cosmic main 25f97a2 (Drone View 6 preview). Not pushed. V2-INT integrates from /tmp/vk/build/JOY-1/READY; this is the same record for a reader who sees only GitHub and Neural.

```
JOY-1 READY for V2-INT (owner addendum 70, 7 Dec 09:37: "the joystick is horrible and fast button does noting ... just a
circular button with no [mark] and make it work like an [accelerator] - the grid explorer joystick code is a lot better").
Order: SW/orders/JOY-1.md. Not pushed. Nothing deployed.

Branch pkg/JOY-1 in /tmp/vk/build/wt/JOY-1, base train/dv5b-pre d027a44. Head 448f4dd2f5568b0147ed668147649c8ce803fdd0, one
commit. git merge-tree 25f97a2 448f4dd: clean (25f97a2 = cosmic main, Drone View 6 preview).
Patch: /tmp/vk/build/JOY-1/patches/0001-Drone-View-stick-JOY-1-owner-addendum-70-Grid-Explor.patch (git am on d027a44
rebuilds 448f4dd's tree exactly: checked). Neural: pkgs/JOY-1/ (the patch and READY.md), school/JOY-1-COMPARE.md.

Files (10), all under tools/explore/theme/:
  pilot-stick.js            the disc and the accelerator (below); version 3 -> 4
  pilot-stick.css           the FAST label rule removed; #p-fast::before/::after { content: none }; look otherwise unchanged
  LICENSE-MANIFEST.md       WP01's hot file. HUNK WANTED: /tmp/vk/build/JOY-1/HUNKS/LICENSE-MANIFEST.md.diff (identical to the
                            branch's change): rows for walk-fps.js (verbatim, CERN-OHL-S-2.0 + the Ventus Apache-2.0 grant) and
                            overlay.html (parameters only, reference only)
  headless/joy1_common.mjs, headless/test_joy1_accelerator.mjs, headless/test_joy1_curve.mjs, headless/test_joy1_multitouch.mjs   new
  test_pilot_law_page.mjs, test_pilot_stick.py, test_pilot_law.py                                                                    updated (below)
No pilot.js, pilot.html, inject.py or workflow change: NOT a shell change (no SHELL-1c record needed). The pointer is not touched.

What it does
- Disc: Grid Explorer's joyAt vendored verbatim (Ventusltd/globalgrid2050@59b04279 energy-transition-simulator/202612070220/
  mod/walk-fps.js:318-320, blob 2618adb9; the same reading as overlay.html:127): the thumb's place from the disc's centre, full
  deflection 10 px inside the ring, a circle; the knob lands under the thumb (its rim on the ring at full, as Grid Explorer's).
  The stick values are that reading, linear (forward = -joy.y, turn = joy.x): the old 0.18 dead zone, soft square and floating
  origin are gone from the disc (the rail keeps its own). Ease 1/8 s in (walk-fps.js:175). Pull back = brake, never reverse.
  The speed stays the core's law of the stick value (LAW.frac = value ^ 1.5, unchanged), because the owner rule H23
  (test_highway_rules.py: "a small push at 100 m ... under 20 km/h") holds with it (19.4 km/h) and fails with a purely linear
  speed (32.4 km/h, measured). Linear speed is one line once H23's number is ruled on.
- FAST -> the accelerator (#p-fast, the core's own button, same place, size, id and keys): no visible text, no label attribute,
  no tooltip; aria-label "Accelerate (hold)". Held (pointer, Enter, or the F key, through the core's 'boost' hold) it flies
  forward along the heading, its share of the top speed rising on a smoothstep over 4 s (ACCEL_S) from the speed already
  flying, up to the top speed with FAST held (LAW.cap(agl, true)); it passes the stick's own top at about 2 s. Let go: the
  existing release = hover settle (addendum 9), handed over in the same event (no braking frame). The left thumb steers while it
  is held (its share is not eaten by the turn). A hidden page lets it go. FAST's higher top speed for the stick is kept while
  held. The "FAST is held, not switched on" help line is gone (a press always flies now).

Speeds (browser run 3, Chromium 390x844 real touch, 320 m, top 80 m/s; run 1 = d027a44 and Grid Explorer, same script and pose)
  disc 25 / 50 / 100 %:  10 / 28.3 / 80 m/s = 36 / 102 / 288 km/h   (d027a44: 0.52 / 9.15 / 80 m/s; GE Drone 14.1 / 29.4 / 60)
  speed at 0.5 s, 100 %: 39.4 m/s (d027a44: 3.6; GE at once)          let go from 100 %: a hover 1.01 s later (d027a44: 1.04)
  turn 25 / 50 / 100 %:  12.7 / 25.9 / 50.9 deg/s                      (d027a44: 1.7 / 12.3 / 48.7; GE: 16.0 / 30.6 / 59.8)
  accelerator alone:     8.4 / 26.6 / 82.9 / 136.2 m/s at 0.5 / 1 / 2 / 3 s; a hover 1.21 s after let go (d027a44: 0 m/s, help line)
  accelerator + left thumb steering right half: 25.6 deg/s while rising to 129 m/s at 3.5 s; both let go: a hover 1.20 s later
  touchcancel / lost window at 100 %: a hover 0.96 / 0.98 s later. GE 202612062324 after touchcancel: never stopped (60 m/s).
  TF7's "30 % slower on train 5": the disc at full is the law's top, unchanged (10 km up: 500 m/s, 200 km in 400 s); the
  accelerator gives 1,000 m/s there within 4 s (200 km in about 202 s).

Tests
- New, headless (node, the tree's harness; run: node tools/explore/theme/headless/test_joy1_<name>.mjs):
  test_joy1_accelerator.mjs "10 checks passed": held 3 s the speed rises steadily (no slower frame, faster each half second,
    no jolt past the ramp's peak, past the stick's top at 3 s, under the FAST top); let go a hover within RELEASE_MAX_S (1.28 s)
    and it stays one, height held; a tap latches nothing; no text, the name "Accelerate (hold)"; F and Enter; forward, brake, rail.
  test_joy1_curve.mjs "14 checks passed": stick value = travel share within 1 % (stated tolerance) at 10/25/50/75/100 %, speed =
    the law's target of it within 1 %; turn 25/50/100 % = that share of the core's rate within 1 %, on the spot; the reading is
    GE's joyAt exactly; the thumb lands where it touches; pull back brakes; lets go on pointercancel, lostpointercapture, a lost
    window, and a hidden page (the accelerator too).
  test_joy1_multitouch.mjs "2 checks passed": left thumb steering half + accelerator (half the turn rate, rising, share not
    eaten); the accelerator let go while the left still steers: a hover in 1.27 s, still turning; disc + rail + accelerator.
  On d027a44 each is red: accelerator "0.5 s into the hold: 0.00 m/s"; curve "the stick value 0 (sent 0) for 0.1 of the
  travel"; multitouch "turning 12.70 deg/s".
- Updated where they pinned what addendum 70 changes (each cites it in the test): test_pilot_law_page.mjs (FAST tap/held/label/
  help line; B steady speed now the law of 0.72 instead of under 120 km/h; the 27,815 m small push 1,081 km/h, a twelfth of the
  recording, instead of 20-400 km/h; inching at a quarter of the travel instead of 0.42; the wobble at a tenth instead of a
  quarter: a quarter forward hard over now creeps, the core's turn lock still holds a tenth); test_pilot_law.py (the same
  scenarios in Chromium); test_pilot_stick.py (test_fast_is_held_never_switched_on -> test_accelerator_is_held_never_switched_on;
  test_floating_origin_first_touch_never_jumps -> test_thumb_lands_where_it_touches_grid_explorer_reading; the hint and the F
  key's label checks). The owner rules (test_highway_rules.py, H22 and H23 included) are not touched and pass.
- ci.sh (L01, CI_PRIORITY=3, LINE_POINTS=/tmp/vk/build/I3/lp/data/line-points/202612061900, PYLONS_FP=.../202609282123/mod/
  substations-footprints.odbl.json): "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 269.2 s; tree
  448f4dd2f5568b0147ed668147649c8ce803fdd0" and "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)"; it also reports
  test_pilot_keymap.py::test_help_line_and_labels_are_not_hand_written FIXED since the baseline. Log /tmp/vk/build/JOY-1/out/ci-95fe3dc.out.
- Browser (brun.sh, Chromium only on this machine, 390x844 touch; also 375x667, 430x932, 1366x768 inside the suite): run 2
  test_pilot_stick.py + test_pilot_law.py "43 passed in 305.38s"; run 1 and run 3 the measurements above
  (/tmp/vk/build/JOY-1/out/run1-before.json, run3-after.json). 3 of my 4 granted runs used. WebKit not run here: V2-QA's
  GitHub run is the first in Safari's engine.
- IG4's dark look (test_dark_view_look.mjs at pkg/IG4-cvaa 0dccee9, its reference): "15 checks passed" on 448f4dd and on d027a44.
- First load (test_pilot_static.py first_load): 1,123,960 -> 1,132,781 bytes (budget 1,200,000); test_pilot_static.py 111 passed.

Preservation (rule 1): kept: the disc, the rail, the forward and brake buttons, the FAST button itself (id, place, size, keys F
and Enter, the core's hold and its higher stick top speed), release = hover, the see-through look and the owner's dark
navigator. Changed, by addendum 70: the disc's reading and response (no dead zone, no soft square, no floating origin), the
FAST label (gone) and what FAST does alone (it flies), the help line and hint wording. Removed: nothing else.

Not proven here, and who can: a real thumb on an iPhone (WebKit; V2-QA, then the owner); lifting one finger of two in the
browser (CDP's touchMove without a finger left it down; proven headless only).
Open for a ruling (coordinator or owner): (1) linear speed for the disc needs H23's inching number changed (32.4 km/h at 100 m
for its push); (2) the walk-fps.js lines were published 7 Dec, after the Apache grant's 5 Dec date: the owner to confirm it
covers them; (3) Grid Explorer turns 60 deg/s at full, Drone View's core 51.6 (a core change, not made).
Way back: do not take the commit, or git revert it (one commit, no data, no pointer).
```
