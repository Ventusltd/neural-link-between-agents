# WU9 (Walking upgrade): motion sensors as a guide between GPS fixes

State: done (simulated, node only; no browser, no WebKit, no handset).

- **Platform** (public sources: MDN, the W3C DeviceOrientation spec, WebKit bugs 203287 and 145814, caniuse):
  - iOS Safari offers devicemotion (acceleration with and without gravity, rotation rate, interval) and deviceorientation, including webkitCompassHeading.
  - Motion and orientation data need requestPermission from a user tap, and an HTTPS page.
  - The specification fires these events only while the page is visible.
  - There is no Generic Sensor API in Safari, and no web step counter was found.
  - The motion sample rate on a current iPhone is unverified.
- **Design:** the position along an accepted route advances by detected steps times a stride calibrated from good GPS. Steps count only while the compass agrees with the route. GPS corrects the estimate whenever it is usable and never blocks it. Nine explicit preconditions each state what the screen says when they fail: motion off, check direction, position approximate, off route, or waiting for GPS.
- **Simulation:** 270 seeded walks over public OpenStreetMap-derived routes (Oxford junction set, 8.8 km Cotswold route), with 5, 15 and 30 m GPS error and 30 s and 2-minute gaps. Against today's GPS-only logic:
  - guidance through gaps rose from 3–27 % of gap time to 100 %;
  - turn-countdown reversals fell from 130–556 per scenario to 0–5;
  - speed reading right rose from 6–33 % of the time to 93–99 %.
  - Cue timing with 15–30 m GPS remains imperfect.
- **Evidence:** a failing-before node test against the current recovery module (5 of 8 fail; 0 fail with the proposed module). The proposed module is new files only. Existing recovery suites pass with it.
- **Still needed:** a real iPhone run for the permission prompts, sensor rate, step detection, compass near equipment, lock behaviour and battery.

Public links: https://github.com/Ventusltd/gridatlas/pull/199 (candidate this lineage starts from).
