# SN3: does a steering compass help, and the first one built (SATNAV-5, lane S3; owner addendum 36)

**Short answer: yes, it helps, and it is the only way flying by hand gets you to a named place today.** I tested a person flying by hand from 60 km away to Thorpe Marsh Substation. Without a pointer he missed every time, even when he set off in exactly the right direction. With the pointer he got there every time, in a straight line, and stopped about 1 km from it. The steering compass is now built. It is small and it never flies the aircraft for you.

## 1. What goes wrong when you fly by hand today

- **Nothing on screen says where the place is.** The testers sent to five substations found that the stick "cannot reach a named place. Nothing points to it, and he misses by 18 to 35 km" (F1). F5 missed by 11 to 59 km and F2 missed Heysham after 13 touches. Your own recordings show the same: you pass London at 59,000 km/h and are over Northamptonshire seconds later, and after a Fly here you turn on the spot looking for things.
- **The place's name shows up too late to steer by.** In T01's census the site's name first appears about 6 km away, looking straight down. Further out, the place you want looks like any other dot.
- **Distance is invisible.** The strip shows height and speed but not how far there is still to go, so you cannot tell when to ease off. That is how the overshoots happen.
- **A small push on the stick does nothing.** The stick ignores small nudges, so you can stay 15 degrees off course without noticing. In my first test the scripted pilot did exactly this. The pointer makes it visible at once.

## 2. The measurement (no browser; A2's harness with the page's own code and the real GridAtlas data)

The scripted person starts 60 km from Thorpe Marsh, 2 km up, facing north, and holds the stick through its own easing. He looks at the screen twice a second. Three starting points: Peak District, Nottinghamshire, Humber.

| | Gets there | Closest pass | Time | Path flown |
|---|---|---|---|---|
| **With the steering compass** (3 starts) | **3 of 3**, hover about 1.0 km away when the line says "below you" | 1.0 km | 401 to 407 s | 59.0 to 59.2 km for 60 km |
| **Without**, heading guessed 15 degrees off, as from a glance at a map (6 flights) | **0 of 6**: the name never appeared on screen | 12.6 to 18.0 km | gave up after 132 km | 2.2 times the distance |
| **Without**, heading exactly right (1 flight) | **0 of 1**: passed 2.8 km away and never saw the name | 2.8 km | gave up after 132 km | 2.2 times the distance |

The journey test at 10 km up gave the same answer at 60 and at 20 pictures a second: about 142 s, against 120 s for a perfect straight line at top speed, ending 1.9 km off, directly below.

## 3. What was built: the steering compass

- **Where it points.** The magenta mark on the heading tape at the top already came from SatNav's own bearing code, copied word for word. It now points at any target you set, measured against the way you are facing.
- **One line of words** under the strip, with a small magenta arrow: **"Thorpe Marsh Substation, 42 km straight line, ahead-left"**. It uses eight sides: ahead, ahead-left, left, behind-left, behind, and so on. A side only changes once you are clearly past its edge, so the words do not flicker.
- **How you set a target.**
  - A new **"Steer here"** button sits next to Fly here on any card that names a place: a tapped substation, a Find result, a Go to address, a tapped point. It sits on the card only, so there is no new permanent button.
  - Any Fly here that you stop with the stick keeps pointing at where it was going.
  - A SatNav Route sets it too (SN1's piece, merged in).
  - AI agents use `PILOT.steer`.
- **It never steers by itself.** Setting a target moves nothing. The test checks that place, heading and speed stay the same for 3 seconds.
- **It clears itself** when the place is below you: within 300 m, or within half your height up to 2 km. It then says "Thorpe Marsh Substation is below you". A tap on the line also clears it.
- **One hand.** You fly with the thumb you already use and read the words. Clearing is optional because arrival does it.
- **Honest.** It always says "straight line" and never "route" or "road".
- **Screen readers** hear the line when a target is set, when the side changes, and at 100, 50, 20, 10, 5, 2, 1 and 0.5 km. That came to 8 lines for the whole 60 km trip, never the same line twice in a row.
- **Light.** It adds 9 kB, which keeps the first load under the 1.2 MB limit. It makes nothing until the first target is set.

**What it feels like:** you tap Thorpe Marsh on the map, press Steer here, and the card folds away. The line says "60 km straight line, right". You push the stick right until it says "ahead" and the magenta mark sits in the middle of the tape, then push forward. The distance counts down, 50, 20, 10, 5. At about 5 km you ease off. The line then says it is below you and disappears, and you let go into a hover.

## 4. What SatNav code was used

SatNav's own direction pieces were already in Drone View's compass, copied word for word: the bearing and distance, the ahead/left/right/behind words with their anti-flicker margin, and the rotating arrow idea from SatNav's own screen. The steering compass is a thin layer on top. It keeps a single target, the compass's own, so SatNav's Route, Find, cards and agents all set the same thing. SatNav's arrival rule is a 15 m circle for someone on foot, so it was not reused. A drone needs a radius that grows with height.

**Toward the acid test:** you can now pick any place and fly there yourself, with the compass showing the way and how far is left, instead of only being flown there.

## Appendix for agents

- Branch pkg/SN3 at fa5146b, from train/4-pre 5d8926e, with pkg/SN1 merged in at 01d38ba.
  - New: tools/explore/theme/pilot-steer.js (8,983 bytes) and tools/explore/theme/headless/journeys/steer_thorpe.mjs.
  - Check tree pkg/SN3h is pkg/SN3 plus the SN1 and SN3 pilot.html hunks.
- Hunks: /tmp/vk/build/SN3/HUNKS/pilot.html.diff (one tag after pilot-stamp.js); see its README for B14's lazy-load form.
- Tests:
  - `node tools/explore/theme/headless/journeys/steer_thorpe.mjs` gives 22 checks at 60 and 20 frames a second.
  - test_pilot_static.py on pkg/SN3h: 106 passed.
  - ci.sh results are in READY.
  - Browser: 0 of 3 runs used. One look in the gate at 390x844 is worthwhile for the line inside #hud.
- Part 1 evidence: SN3-work/compare.mjs, cmp60.json, cmp60-err0.json.
- API: `PILOT.steer.set(lat, lon, label)`, `.clear()`, `.target()` and `.state()`. `.state()` returns {active, distanceM, bearingDeg, relativeDeg, side, words, kind: 'straight_line', by}. These live on the core's `PILOT.steer(fn)` hook, which still works unchanged.
- Known edge: after a hyperjump whose landing point differs from the compass record, the compass target may be adopted and then cleared on arrival.
- not a vaccine: a design and measurement finding (hand flight misses without a pointer); the journey test now holds it in ci.sh.
