# JOY-1: Drone View's stick against Grid Explorer's joystick and its ancestor, and why FAST did nothing

Lane JOY-1, 7 December 2026 (machine clock, UTC). Order: orders/JOY-1.md (owner addendum 70, 09:37). Every number below
comes from a named file at a pinned commit or from a measured run named here; nothing is from memory.

## The owner's words and what was measured
"The pylons are good but the joystick is horrible and fast button does noting, reliable fast button info just a circular
button with no make and make it work like an acceptor - the grid explorer joystick code is a lot better it was called solar
design studio before compare with fresh agent".

Sources read (git show only; /home/claude/cosmic was never checked out):
- Drone View: cosmic `tools/explore/theme/pilot-stick.js` and `pilot-stick.css` at train/dv5b-pre d027a44 (byte-identical
  to live main 5e6c11a for these two files), and the core's FAST and speed law in `pilot.js` at d027a44 (lines 573-604 FAST,
  1324-1376 the law, 1388-1404 the frame, 1633-1639 `PILOT.stickInput`).
- Grid Explorer: globalgrid2050 `energy-transition-simulator/202612070220/overlay.html` (commit eb71d3c0, blob 1cc0a326:
  `#joy`/`#knob` CSS lines 12-13, joystick lines 116-152) and `mod/walk-fps.js` (commit 59b04279, blob 2618adb9: lines
  160-188 and 316-326); the published 202612062324 overlay (b6146deb, blob ffdd271e) differs only in the release handling.
- Solar Design Studio (Grid Explorer's ancestor): `solar-design-studio/<dated>-site-world/world/input.mjs`. 202609262041
  (blob b9f01769) and 202609262200 (8922d23a) have no click handling; from 202609270005-site-world-v3 to 202609271853 the
  file is one blob (14be1a74b8ee, last touched by f647681f). Its speeds are in `views.mjs` (Walk 8 m/s, Drone 25 m/s).

Measured: browser run 1 of 4 (brun.sh ticket 142, 108 s, Chromium headless at 390x844, device scale 3, real touch through
CDP `Input.dispatchTouchEvent`), script /tmp/vk/build/JOY-1/measure/joy_measure.py, results
/tmp/vk/build/JOY-1/out/run1-before.json. Each scenario starts in a hover at the owner's screenshot pose (53.72, -1.06,
320 m above ground, heading 242); the thumb goes down at the centre of the disc, slides to p x the full travel, holds about
2 s and lifts. Grid Explorer runs its own overlay code with a stand-in for MapLibre that records the camera it is told
(its Drone mode, 60 m/s). CDP rounds touch points to whole pixels, so "25 %" is 12 of 49 px in Drone View (0.245) and 12 of
51 px in Grid Explorer (0.235; its disc box is 122 px with the border).

## Why FAST did nothing (confirmed)
`pilot-stick.js:22-25` (d027a44): "FAST (#p-fast): hold to boost ... While it is held the stick's top speed is higher ...
flies nothing by itself". In the core (`pilot.js:573-604`) the button only calls `setBoost(true/false)`; the law's target is
`LAW.cap(agl, boost) x LAW.frac(thr, yaw)` (`pilot.js:1358`), and with no stick input `frac` is 0, so the target is 0 at any
boost. Browser run 1: FAST held alone for 2 s at 320 m: 0 m/s in every frame, and the page showed "FAST is held, not
switched on: push the stick forward and hold FAST to go faster." With the stick at 50 % and FAST held (two fingers) the
speed went from 9.15 to 18.29 m/s: FAST only doubled what the stick asked for, and at 50 % the stick asked for little.

## Side by side
| | Drone View 5b (d027a44) | Grid Explorer overlay (202612070220) | Grid Explorer walk-fps.js | Solar Design Studio input.mjs |
|---|---|---|---|---|
| Where the thumb lands | floating origin: the touch-down point is the centre (pilot-stick.js:462-470) | absolute: the reading is from the disc's centre; the knob jumps under the thumb (overlay.html:127-128) | the same, with the disc's own size: (h - 10), h = half width (318-320) | absolute: centre is rest (input.mjs:30-35) |
| Full deflection | R = 60 - 44/4 = 49 px from the touch point | 50 px from the centre (10 px inside the ring) | (h - 10) = 50 px | STICK_PX = 45 px |
| Shape | circle | circle | circle | square (each axis clamped) |
| Dead zone | 18 % (DEAD 0.18, about 9 px) | none | none | none |
| Response | soft square a(0.35 + 0.65a) after the dead zone, then the core's frac^1.5 and turn lock: 25 % gives 0.6 % of the top speed, 50 % gives 11 %, 75 % 42 % | linear: f x speed | linear | linear |
| Knob | 44 px faint ring; travel up to 49 px (its rim 11 px past the ring) | 40 px filled rgba(160,220,255,.6); travel 40 px (rim on the ring) | the same knob | 48 px, travel 45 px |
| What the stick controls | up: forward (the speed law); down: brake, never reverse; sideways: turn; climb on the separate rail | up/down: forward/back; sideways: turn (60 deg/s at full) | up/down: forward/back; sideways: strafe; turn by drag or Q/E | up/down: forward/back; sideways: turn (1.8 rad/s) |
| Speed | the core's: top = 0.25 x height (10 to 250 m/s; 0.05 x height above 5 km); 80 m/s at 320 m; FAST held: x2 under a floor | the mode's: Walk 10, Drone 60, Map 300 m/s; Shift x3 | 1.4 m/s; the rim (0.95, back under 0.85) runs at 6 | Walk 8, Drone 25 m/s; Shift slow |
| How speed builds | module ease (TAU_IN thr 0.2 s) then the core's slew (TAU_UP 0.4 s, at least top/0.8 per second): 90 % about 1.0 to 1.3 s after the press | at once (the next frame) | eased 1/8 s (1 - exp(-8 raw)) | at once |
| How it decays (let go) | coast 0.1 s, then a half-cosine to a hover in 0.6 to 1.2 s (addendum 9; F01) | at once | eased 1/8 s, still in about 0.8 s by the clock | at once |
| Turn | the core's 0.9 rad/s x curve: 51.6 deg/s at most; eased in 0.18 s, out 0.07 s | 60 deg/s x joy.x, at once | Q/E 90 deg/s; drag to look | 1.8 rad/s x x |
| Several fingers | each part has its own pointer (disc, rail, forward, brake; FAST the core's) | one joystick plus map drag; any move with a button down | joy.id and a separate look pointer | the stick's id and a separate look pointer |
| Release events | pointerup, pointercancel, lostpointercapture, window blur, page hidden | pointerup, pointercancel, lostpointercapture (202612062324: pointerup only) | the same plus window blur (letGo) | pointerup, pointercancel, window blur |
| Look | thin ring rgba(255,255,255,.42) with a dark halo, no fill; faint knob; cyan only while touched (owner, 6 Dec: "almost transparent") | disc filled rgba(255,255,255,.08), border .3; knob solid light blue | the same | border, fill .04; knob .12 |
| Where | lower left, 10 px in | lower right, 24 px in, 40 px up | the same | lower left |

## Measured in the browser (run 1, 320 m, top speed 80 m/s; heading rate over the last second of the hold)
| Thumb | Drone View 5b | Grid Explorer (Drone mode, 60 m/s) |
|---|---|---|
| forward 25 % | 0.52 m/s (2 km/h) at 2 s; 90 % of it 1.2 s after the press | 14.1 m/s (51 km/h) from the first frame |
| forward 50 % | 9.15 m/s (33 km/h); 90 % at 1.0 s | 29.4 m/s (106 km/h), at once |
| forward 100 % | 80 m/s (288 km/h); 90 % at 1.3 s | 60.0 m/s (216 km/h), at once |
| let go from 100 % | a hover 1.04 s later (strip HOVER at 1.07 s) | stopped in the next frame |
| turn 25 % | 1.7 deg/s | 16.0 deg/s |
| turn 50 % | 12.3 deg/s | 30.6 deg/s |
| turn 100 % | 48.7 deg/s | 59.8 deg/s |
| touchcancel at 100 % | a hover 1.01 s later | stopped (202612070220); 202612062324 never stopped: still 60 m/s 1.5 s later |
| FAST alone 2 s | 0 m/s, and a help line | (none) |

In words: Drone View's disc did almost nothing for the first half of its travel (2 km/h at a quarter, 33 km/h at half,
then 288 km/h at the rim), turned at 1.7 deg/s at a quarter, and came up to speed in about a second; Grid Explorer's is
proportional and immediate. That is the "horrible" in the owner's words. Solar Design Studio's pad is the same idea as Grid
Explorer's (absolute, linear, no dead zone), with a square clamp and a 45 px travel.

## What JOY-1 brings over (pkg/JOY-1, on train/dv5b-pre d027a44)
- Lifted verbatim (photon rule): walk-fps.js:318-320, the joystick's reading of a thumb (`joyAt`), with its `knob` set to
  null so its knob line does nothing; Drone View places its own knob so its rim reaches the ring at full deflection, as
  Grid Explorer's 40 px knob does in its 120 px disc. LICENSE-MANIFEST.md has the row (globalgrid2050@59b04279, blob
  2618adb9; CERN-OHL-S-2.0 with the Ventus Ltd Apache-2.0 grant; published 7 December, after the grant's 5 December date:
  the owner to confirm it covers these three lines).
- Ported with their lines: the stick values are the reading, linear (forward = -joy.y, turn = joy.x; overlay.html:139,
  :141), with no dead zone and no soft square of the stick's own; the 1/8 s ease on the way in (walk-fps.js:175); the three
  release events (overlay.html:131-135; Drone View already had them).
- The speed stays the core's law of the stick value (LAW.frac = value ^ 1.5 of the top speed for the height, unchanged).
  The reason is an owner rule: H23 in test_highway_rules.py ("a small push at 100 m moves, steadily, at under 20 km/h",
  numbers from FLUID-5, "which the owner may overrule"). With the law kept, that push is 19.4 km/h and H23 passes; with a
  purely linear speed (Grid Explorer's f x speed) it is 32.4 km/h and H23 fails (measured on this package before the
  choice). Making the speed linear is one line (send the stick value's 1.5-th root, as the accelerator does) once the
  coordinator or the owner rules on H23's number. At the owner's working height the two are close in plain speed anyway:
  at 320 m a quarter, half and full push give 36, 102 and 288 km/h here, against 54, 108 and 216 km/h in Grid Explorer's
  Drone mode, where the old disc gave 2, 33 and 288.
- Kept from Drone View, each by an owner rule: the height-scaled top speed (Grid Explorer's fixed 60 m/s cannot serve 15 m
  to 1,000 km), let go = hover (addendum 9; Grid Explorer stops dead), the brake never reverses, the core's turn rate
  (51.6 deg/s at full; Grid Explorer turns 60: matching it is a core change in pilot.js, a shell change, not made), the
  core's turn lock (a thumb hard over with up to about 12 % forward still turns on the spot; Grid Explorer has none), the
  see-through look (6 December), the disc on the left (addendum 41).
- FAST becomes the accelerator: a plain ring with no text, named "Accelerate (hold)". Held (pointer, Enter or the F key,
  through the core's own hold), it flies forward along the heading, its share of the top speed rising on a smoothstep over
  4 s from the speed already flying, up to the top speed with FAST held (the core's LAW.cap(agl, true), twice the stick's at
  320 m); it passes the stick's own top at about 2 s. Let go: the existing settle to a hover (1.3 s at most). The left
  thumb steers while it is held; the turn does not eat its share (the law's curve is inverted and its turn lock made up
  for the accelerator alone).

## After: measured in the browser (run 3 of 4, pkg/JOY-1 448f4dd, the same script and pose as run 1, 83 s)
| Thumb | Drone View 5b (run 1) | pkg/JOY-1 (run 3) | Grid Explorer Drone (run 1) |
|---|---|---|---|
| forward 25 % | 0 at 0.5 s, 0.52 m/s at 2 s (2 km/h) | 8.8 m/s at 0.5 s, 10 m/s from 1 s (36 km/h) | 14.1 m/s at once (51 km/h) |
| forward 50 % | 1.1 at 0.5 s, 9.15 m/s (33 km/h) | 24.8 at 0.5 s, 28.3 m/s (102 km/h) | 29.4 m/s (106 km/h) |
| forward 100 % | 3.6 at 0.5 s, 51 at 1 s, 80 m/s at 2 s | 39.4 at 0.5 s, 80 m/s from 1 s (288 km/h) | 60 m/s (216 km/h) |
| let go from 100 % | a hover 1.04 s later | a hover 1.01 s later | stopped at once |
| turn 25 / 50 / 100 % | 1.7 / 12.3 / 48.7 deg/s | 12.7 / 25.9 / 50.9 deg/s | 16.0 / 30.6 / 59.8 deg/s |
| touchcancel, lost window | a hover 1.01 / 1.02 s later | a hover 0.96 / 0.98 s later | stopped (0220); never (2324) |
| FAST / accelerator alone | 0 m/s for 2 s, and a help line | 8.4, 26.6, 82.9, 136.2 m/s at 0.5, 1, 2, 3 s; a hover 1.21 s after let go | (none) |
| accelerator, left thumb steering right half | (FAST flew nothing) | 25.6 deg/s while it rose to 129 m/s at 3.5 s; both let go: a hover 1.20 s later | (none) |
| accelerator with the disc at half | 18.3 m/s with FAST | 141 m/s at 2.5 s; a hover 1.25 s after both let go | (none) |

The same in the headless harness (the page's own code and clock, test_joy1_*.mjs): disc 10/25/50/75/100 % = 9/36/102/187/
288 km/h, each the law's target of the stick value within 1 %, and the stick value the travel share within 1 %; turn
12.9/25.8/51.6 deg/s on the spot; accelerator 15/70/156/259/366/463 km/h at 0.5 to 3 s, a hover 1.28 s after let go. One
thing the browser could not do: lift one finger of two through CDP (a touchMove without the finger left it down, so FAST
stayed held); the accelerator let go while the left thumb keeps steering is proven in the harness only (a hover 1.27 s
later, still turning at 25.8 deg/s). With the left thumb hard over the accelerator tops out lower: the core caps the stick
value at 1, so its turn lock still takes (1 - 0.25 x |turn|) ^ 1.5 of the top (82 % at half a turn, 65 % at full).

## The open "stick 30 % slower on train 5" question (TF7)
Settled by measurement, not by a guess: the disc at full deflection gives the law's top speed, unchanged (at 10 km up 500
m/s: 200 km in 400 s, train 5's number); what changed is everything below full (no dead zone, no soft square of the
stick's own). The accelerator held gives 1,000 m/s there within 4 s: 200 km in about 202 s.

## What only a person or a phone can judge
How the new disc feels under a real thumb on an iPhone (WebKit); whether he wants the speed itself linear (H23's number
then needs his ruling); and whether the accelerator's 4 s ramp to twice the stick's top speed is right for him (one
constant, ACCEL_S in pilot-stick.js).

not a vaccine: a comparison and a measurement; the package's tests hold the behaviour (test_joy1_accelerator.mjs,
test_joy1_curve.mjs, test_joy1_multitouch.mjs).
