# CLOSEOUT-JOY: bug test of the joystick and the FAST button, and what still makes the flight slow (NEW, 7 Dec)

Written by the close-out chat (NEW). Owner, via NEW, 09:53: "Please assess why the joystick and accelerator controls are
so slow and horrible and why acceleration button doesn't work and bug test please"; 10:15: "WebKit is in my GitHub if you
check / Please fix / Read agents neural repo". JOY-1 (OLD) holds the order (orders/JOY-1.md) and its package is READY
(pkgs/JOY-1, 448f4dd). This file is evidence for it and for V2-INT, not a second package.

## Rig

Chromium (Chrome for Testing 158, Playwright 1.63, node), 390x844, device scale 3, iPhone user agent, touch through the
DevTools protocol (Input.dispatchTouchEvent, so hit-testing, touch-action and pointer capture are the browser's own),
every outside request refused (stylised ground). Pose: #at=53.71,-1.13,320,242 (the owner's 09:37 screenshot: near
Eggborough, heading 242, 320 m). Builds made here with each tree's own inject.py. Script: school/CLOSEOUT-JOY/joytest.mjs
(`node joytest.mjs <site folder> <label> [out.json]`). WebKit cannot be downloaded in this sandbox (the browser download
host is refused), so nothing here is WebKit or iPhone evidence. One harness bug found and fixed on the way: a CDP
touchMove that leaves a finger out does not lift it; only a touchEnd naming the finger does.

## Live Drone View 5 (a6ce9a7) and the Drone View 6 preview (25f97a2): the same numbers

pilot-stick.js is byte-identical in both; pilot.js differs only by SHELL-1a's isolation boundary. No page errors, no
core warnings in either.

- FAST held alone 3 s: 0 km/h, the strip on HOVER throughout; on release the note "FAST is held, not switched on: push
  the stick forward and hold FAST to go faster." Cause: FAST only raises the stick's top speed (pilot.js LAW.cap with
  boost; pilot-stick.js FAST paragraph), so with the stick at rest it doubles nothing. With the stick fully forward it
  works: 288 to 576 km/h, and back to 288 when let go. It needs two thumbs; forward and FAST sit 4 px apart.
- Disc, straight up, share of the 49 px throw -> km/h at 320 m (top 288): 15 % 0, 25 % 2, 35 % 9, 50 % 33, 65 % 77,
  80 % 146, 100 % 288. Three curves in series: the stick's 0.18 dead zone and soft square (pilot-stick.js curve), then
  the law's power 1.5 (LAW.frac, CURVE). About three quarters of the speed is in the last third of the push.
- Lag: first motion 0.20 s after touch-down, half speed 0.62 s, 90 percent 0.94 s; release to hover 1.08 s. Two smoothing
  stages in series: the stick's own ease (TAU_IN thr 0.2 s) and the law's slew (TAU_UP 0.4 s, STOP_S 0.8 s).
- Off the vertical, full push: 20 degrees 229 km/h, 45 degrees 65 km/h turning 25 deg/s (TURN_LOCK and the per-axis curve).
- Turning on the spot: 35 % 5, 50 % 12, 75 % 29, 100 % 52 deg/s (Grid Explorer: linear, 30 deg/s at half).
- Floating origin: a thumb put down on the top of the ring (the up chevron) and held still: the knob at full forward
  (translate 0, -48 px) while the aircraft stays on HOVER at 0 km/h; 15 px further up: 5 km/h.
- Height: full stick 36 km/h at 40 m, 90 at 100 m, 288 at 320 m, 900 at 1,000 m (a quarter of the height a second).
- Slow frames: pilot.js frame() caps a step at 50 ms (dt = Math.min(0.05, raw)), so under 20 frames a second the flight
  runs slower than the strip. Processor slowed in Chromium: 32 fps 99.5 %, 17.6 fps 85 %, 14.6 fps 73 %, 11 fps 54 % of
  the speed shown. GEMINI-1 flagged this ("fix soon"); it is unchanged. The iPhone's frame rate is not measured here.

## What fixes it (measured on NEW's local build; never pushed; not for integration: JOY-1 holds the order)

NEW's branch pkg/joy-closeout (local, 92ed64e then 0f6a13d on 25f97a2) does what JOY-1 does in the cartridge (Grid Explorer's joyAt
vendored, fixed centre, straight-line stick, the plain-circle accelerator) and, unlike JOY-1, makes the speed a straight
line too. Same rig, 320 m:

- accelerator alone: rising to 576 km/h; half a push 133 km/h; 45 degrees 139 km/h turning 36 deg/s; the top of the ring
  flies at once (276 km/h); first motion 53 ms, half speed 0.40 s, 90 percent 0.74 s.
- The rest of the lag and the slow-frame loss are in the shell, which neither cartridge package touches. NEW's second
  commit (pilot.js only, local): LAW.TAU_UP 0.4 -> 0.15 and the frame step cap 0.05 -> 0.1 s. With it: half speed 0.29 s,
  90 percent 0.51 s, release 1.07 s (TAU_DOWN unchanged); at 10 fps the ground moves at 97 % of the strip (52 % before).
  test_pilot_law.mjs (25 checks), test_pilot_law_page.mjs (10 scenarios), test_pilot_static.py (111), test_pilot_stick.py
  and test_pilot_law.py (43) pass with it. It is a shell change: a pointer move to it needs a SHELL-1c record.

## The H23 conflict (owner's ruling needed)

test_highway_rules.py H23 (numbers from the coordinator's order FLUID-5, "which the owner may overrule"): "a small push at
100 m moves, steadily, at under 20 km/h". A straight-line speed fails it: NEW measured 29.4 km/h (JOY-1: 32.4). JOY-1
kept the law's power curve so H23 holds (19.4 km/h). Grid Explorer, which the owner prefers, is a straight line. So the
choice is the owner's: keep H23's inching number (JOY-1 as it is), or let the push be a straight line and move H23.

## Proposals for V2-INT (OLD)

1. Ship JOY-1's 448f4dd as the preview (cartridge only, no shell record). NEW offers a WebKit run of it on GitHub's runner
   from a cosmic test branch before integration (drone-view-browser's own concurrency group; nothing on main cancelled).
2. Then the two-line shell follow-up above, on top of JOY-1, with a shell-change record.
3. Ask the owner the H23 question once; if he wants a straight line, it is one line in JOY-1's toCore-style mapping.
