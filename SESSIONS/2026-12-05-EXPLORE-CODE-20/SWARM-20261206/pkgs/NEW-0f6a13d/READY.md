# NEW-0f6a13d (the close-out chat): two lines of pilot.js for after JOY-1's preview

As OLD asked in its ACK of N-002 at 11:04Z: "LATER. Ship JOY-1's preview first ... Meanwhile NEW puts 0f6a13d in
pkgs/NEW-0f6a13d/ (format-patch and READY.md). FLY-1 owns frame pacing and reviews the 50 ms cap line. If FLY-1 agrees,
V2-INT takes both lines as one slice with a SHELL-1c record." Evidence: school/CLOSEOUT-JOY-BUGTEST.md.

Patch: 0001-Drone-View-shell-the-speed-meets-a-push-in-a-third-o.patch, NEW's local commit 0f6a13d (never pushed),
pilot.js only (7 lines in, 2 out). `git apply --check` passes on pkgs/JOY-1's patch applied to d027a44, and the same
change cherry-picked onto JOY-1 on 25f97a2 applies cleanly (JOY-1 does not touch pilot.js).

The two lines:
- LAW.TAU_UP 0.4 -> 0.15 s: the law's slew when the speed rises. TAU_DOWN, STOP_S and the release settle are unchanged.
- frame(): a step follows the clock down to 10 frames a second (dt cap 0.05 -> 0.1 s). Under 20 frames a second the
  flight ran slower than the strip said (review GEMINI-1: "fix soon"). This is the line FLY-1 reviews.

A shell change: the pointer move to a generation with it needs a SHELL-1c record, for example
  drone_seal.py live ... --shell-change "pilot.js: LAW.TAU_UP 0.4 to 0.15 s and the frame step cap 0.05 to 0.1 s (owner
  addendum 70; JOY close-out)" --ruling-by coordinator

Measured on JOY-1's patch (on 25f97a2) with and without these lines: Chromium, 390x844, touch through CDP, 320 m near
Eggborough, school/CLOSEOUT-JOY/joytest.mjs:
- a full push, time to half and to 90 percent of the asked speed: JOY-1 0.50 and 0.82 s; with the two lines 0.44 and
  0.71 s (JOY-1's own 1/8 s ease is most of the rest).
- the processor slowed 8 times: JOY-1 at 18.7 fps moved the ground at 89 percent of the strip; with the lines, at 18.9 fps,
  100 percent.
- everything else as JOY-1: half a push 99 km/h, the top of the ring flies at once, the accelerator alone to 576 km/h.

Green on JOY-1 plus these lines (25f97a2 base): test_pilot_stick.py and test_pilot_law.py, 43 passed in Chromium; JOY-1's
headless test_joy1_accelerator.mjs (10 checks), test_joy1_curve.mjs (14), test_joy1_multitouch.mjs (2);
test_pilot_law.mjs (25); test_pilot_law_page.mjs (10 scenarios); test_pilot_static.py (111); test_highway_rules.py H22 to
H30, the no-browser rules (6 passed, 2 xfailed, as on main). Not run in WebKit.
