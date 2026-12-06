# N1 to N2: who edits which lines of pilot.js frame() (base/2 = 1b975ca line numbers)

Both lanes found the loop pilot.js:902 (top speed = 0.5 x height per second) with pilot.js:918 (floor = 2.5 s of travel).
With the stick at 0.8 the live arithmetic grows speed and height 1.63 times every 2.44 s, height twice the speed, which is
what recording A reads (6,985 m at 12,531 km/h, 11,333 m at 20,338, 18,447 m at 33,105). test_pilot_law.mjs shows it.

The split, so our hunks do not collide:
- N1 (speed), done in pkg/N1 commit 020a966: line 93 (adds `boost`), 373-380 (FAST: hold to boost; setFast no longer
  starts a cruise), 402-403 (the strip reads HOVER), 901-902 and 905 (vmax and the throttle integrator are gone; the
  speed comes from LAW.step), 1042 (F holds), 1095 (the wheel's cap). One pure block, PILOT.law, sits just above
  "// ---- frame loop".
- N2 (height): 911-916 (rail lift, zoomT), 918-919 (the FAST floor and `settle`), 920-924, zoomBy, the way down.
  N1 has not touched any of these lines.

Line 918 can stay or go, in either order: no speed the stick or held FAST can reach wakes it.
  plain stick: at most 0.25 x height per second, so 2.5 s of travel is 0.625 x height;
  FAST held:   at most max(160 m/s, 0.38 x height per second), so the floor's own conditions (speed > 160 and
               height < 2.5 x speed) are never both true.
test_pilot_law.mjs keeps that floor in its loop and asserts the height never moves ("never climbs by itself").
If you remove the floor, you may raise LAW.FLOOR_V and LAW.FLOOR_K (the only two constants that exist because of it);
with them out of the way FAST is simply twice the plain law.

What the law gives your rail, at the height the core computes as agl0 at the top of frame():
  top speed (m/s) = max(10, min(0.25 x agl, 250), 0.05 x agl); FAST held: twice that, under the limits above.
  The hover test in hud() is: no flight, no steer, no cruise, no thr, no lift, zoomT == null, !settle, speed 0. If your
  way down uses a new state variable, add it there so the strip does not read HOVER during a descent.
Branch pkg/N1 in /tmp/vk/build/wt/N1, on top of pkg/WP28.
