# WP12B report: one clock for every flight; jump events on the PILOT bus

Branch pkg/WP12 (/tmp/vk/build/wt/WP12), rebased onto base/2 = 1b975ca. The rebase was clean except one hunk at the URL line, where base/2 and WP12 had made the same R7 change; I kept WP12's form. Tip 4fe0169; WP12B commits e5d6199 (rebase test fix), then the one-clock, test-fix and country-view commits up to 4fe0169. Not pushed.
Files: tools/explore/theme/pilot-hyperjump.js, tools/explore/theme/test_pilot_hyperjump.py.
Hunk for the push holder: /tmp/vk/build/WP12/HUNKS/pilot.js.diff (one line). The core card's own "Fly here" button calls the local flyTo; the hunk changes it to PILOT.flyTo so that it goes through the seam too.

## What changed
1. One seam. When pilot-hyperjump.js loads, it captures the core flight and replaces PILOT.flyTo with a wrapper, so pilot.js needs no edit for the seam itself. All six sheets (SUBS pilot-subfind.js:257/268, GO pilot-goto.js:253, REPD pilot-repd.js:231, UKPN pilot-ukpn.js:328, vicinity pilot-vicinity.js:339, line cards pilot-grid.js:343), Fly here, B03's Back (source 'back'), the GPS fly-to and WP16's plain-flyTo fallback all call PILOT.flyTo at call time, so they now get:
   - over 50 miles (LONG_LEG_KM 80.467): the core arc at the navigate clock (durMs at P.hyperjump.flySpeed, default 'hyper'), with the cruise kept above Mach 1 and the peak from peakM;
   - at or under 50 miles: a low transit (fast:false, so no climb even between 5 and 80 km, where the core used to arc) on the core's own short-hop clock (2.2 s + 0.6 s per km, 2.2 to 5 s). A short Fly here hop is unchanged.
   One function, clockMs(km, speed), is that clock. navigate uses it for single-leg jumps; multi-hop network trips keep their per-hop budget.
   Passed through untouched: instant cuts, the first-arrival swoop, a caller-set duration (zoom out, Back down), SatNav route legs (source 'nav') and the module's own legs.
   A wrapped flight is a full jump: navigate:start / arrive / abort, the HUD line, highway:focus and the arrival line with the name. The stick (the core's userTook) cancels it to a hover, with one navigate:abort.
2. PILOT bus. navigate:start, navigate:hop, navigate:arrive and navigate:abort are also emitted on PILOT, and hyperjump:start / hyperjump:arrive go with start / arrive. The payload is the same, plus lat, lon and node at the top for pilot-arrival.js and pilot-offline.js. Each fires once per jump; the tests check this for a sheet flight and for a multi-hop network jump. These are plain emits because PILOT.event (B08) is not in base/2; when B08 lands, declare these six names.
3. Speed readout:
   - km/h below Mach 1;
   - "MACH n.n" from Mach 1 to Mach 10 (WARP_MACH);
   - beyond Mach 10, "WARP · n s left", always with HEIGHT and "km to go".
   No 700,000 km/h appears on screen. The true numbers (speedMs, kmh, mach, heightM, kmLeft, secondsLeft, peakSpeedMs, profile) are in P.hyperjump.telemetry() for the performance report. Seconds left come from the core's own flight clock (PILOT.debug().flight), so the count stretches when frames slow down.
4. From the whole-country view (addendum 22, the sixth recording). Any flight that starts above its leg's cruise height (peakM(km), at least 2 km) is a fall, never a climb. It is the core's constant-zoom descent, with the ground moving the whole way, timed by the one clock for the straight-line distance (ground distance and height). Chesterfield from 390 km is planned at about 2.8 s; before, the height stayed at 403,731 m for 16 s and more. arrival.profile is 'descend'. navigate legs use the same rule. The readout's speed is now measured in three dimensions from successive frames (the core's cam.speed counts the ground track only), so a fall shows a real number.
5. Kept: the 50 mile rule, the stick cancelling to a hover, the HUD readouts, "Next connected node unknown", and everything from WP12.

## Tests
17 tests in test_pilot_hyperjump.py. The new ones:
- each of the six sheets' exact option sets at 300 km takes the navigate wall time within 1.0 s (planned duration equal within 2 ms), climbs more than 10 km, passes Mach 1 and sends the four events once;
- 30 miles from a sheet stays low;
- a short Fly here hop keeps the core clock;
- stick cancel gives a hover and one abort;
- network navigate sends one start and one arrive;
- the pass-through cases send no events;
- WARP readout plus telemetry;
- the addendum 22 take: from 390 km, Fly here to Chesterfield Substation with the line card's options. No climb, the picture moves in at least 90% of frames, a hover within 1.5 s of the planned time (under 4 s), and the readout counts the fall.
Command: `cd /tmp/vk/build/wt/WP12 && /tmp/vk/build/bin/brun.sh WP12 python3 -m pytest -q tools/explore/theme/test_pilot_hyperjump.py`. Result: 17 passed in 125 s at 4fe0169 (log /tmp/vk/build/WP12/runs/20261206T183337Z-29108.log).

## H21 (owner-rules test): needs a decision
The long-leg checks (peak 10 km or more, above Mach 1) now pass from a sheet as well as from navigate. The tests check both from sheets; peakM gives 91 km for 260 km. H21's short-leg check (6 km hop "subsonic") cannot pass while short legs keep fast timing:
- the core's smootherstep peaks at 1.875 times the average speed, so 6 km in 5 s peaks at about 2,250 m/s;
- staying subsonic would take at least 33 s for 6 km and about 7 minutes for 49 miles.
This conflicts with the coordinator's 18:30 ruling (no cap on short legs unless the owner asks) and with "Fly here unchanged". I left short legs fast. Either the owner asks for a cap or WP10 drops "and subsonic" from H21. If the owner wants a cap, it is one line in oneClockFly and clockMs.

## What the other branches need to rebase
- B01: carries its own copies of my first three commits (c9905e7, 4c6c83f, af5516e) on base/2. Drop those and rebase onto pkg/WP12. Expect textual conflicts in leg() (I call coreFly; B01 calls P.flyTo, which is still correct because source 'hyperjump' passes through), in navigate's `total` line (clockMs) and in emit() (PILOT bus). There is no behaviour clash: B01's patrol legs pass through the wrapper.
- B03: no conflict. PILOT.goBack flies with source 'back', which now takes the one clock (a Back over 50 miles is supersonic). Its pilot.js hunk does not touch my hunk's line.
- WP28: no file overlap. The stick's take() calls the core's userTook, which cancels a wrapped flight to a hover; my wrapper turns that into navigate:abort. If WP28 adds its own PILOT.flyTo calls for Fly here, they get the one clock automatically.
- WP16: uses gridatlas.navigate; its plain-flyTo fallback is covered by the seam.
- WP20 / WP36: their PILOT listeners for hyperjump:* and navigate:* are live once this folds (RELAY-1820 item).

## GridAtlas side by side (addendum 23)
Not run here. GridAtlas's G1 (country to one site by pinch, nothing disappearing) takes about 17 s by the owner's hand. Drone View's tap-and-fly from 390 km is now a fall of about 2.8 s plus arrival. Whether every voltage stays drawn on the way down is K05's and B11's part, not this package's.

## Not covered by the seam
- pilot.js's own card button (line 459) calls the local flyTo. It needs the one-line hunk in HUNKS/pilot.js.diff before it takes the one clock.
- The deep link on load (_swoop) stays the core's arrival swoop.
