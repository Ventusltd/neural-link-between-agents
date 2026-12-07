# FX1: fixing the tap and Find after the flight tests

Fix lane FX1, Opus builder, 6 to 7 December 2026. It acts on the findings of testers F1 to F5, T01 and T06, C5's vaccine, and the coordinator's added items from F2 and F3. Package pkg/FX1 has two commits on train/5-pre 42d85f6: 1ac8229 puts the landmarks back for train 5, and e9afb14 carries the fixes. Nothing was pushed and no browser was used. How I3 takes the package: /tmp/vk/build/FX1/READY.

## What was wrong
- **The tap went to the first layer that answered, not to the nearest one.** The core asked the layers from the top down and stopped at the first answer (pilot.js; C5's vaccine names this loop). A landmark, drawn on top and reaching 22 px, took taps meant for substations. At 20 frames a second F4 tapped Thorpe Marsh from 600 km up and landed 50 km away at Inkersall Grange Farm. F2 found the cause: the landmark diamond floats on a stalk above its spot, and at the whole country it covers Thorpe Marsh.
- **Find put the wrong part of a site first.** "Thorpe Marsh" listed the 66 kV point, 438 m from the 400 kV substation. That is because the shared name normaliser drops "Substation", so both names read the same.
- **Find knew only substations**, so the Cleve Hill solar farm could not be found by name, and GO said there was no such place.
- **Identical names looked the same**: "Exeter Substation" appeared twice.
- **Taps at country height:** one opened "Thorpe Marsh 275", and a tap on Pembroke opened "Penfro Converter Station". SUBS opened from the whole country listed a 66 kV primary first.
- **A flight cancelled by the stick left an unhandled "cancelled" error** (F3).

## What is built
1. **The nearest answer wins the tap.** The core asks every layer how far the tap is from what it drew. The layer only measures: it opens no card and changes nothing. The nearest answer wins, and a tie goes to the layer drawn on top. Only the winner opens its card. Every layer that takes taps now answers the question this way. A layer that does not answer is treated as before.
   - A landmark takes a tap only at its own spot on the ground, never at the floating diamond. A substation drawn on the same spot beats it, and a line passing through does not.
2. **Find by name**
   - (a) Parts of one site within 1.5 km keep the site's best place in the list and give the highest voltage first, so "Thorpe Marsh" opens on the 400 kV substation. The card says "Thorpe Marsh Substation, 400 kV". GO's back-up list (the Grid Highway graph) ranks the same way.
   - (b) Find also lists REPD projects by name, marked "Project · Solar · 373 MW · operational". It uses the Pipeline News pins if they are loaded, else the landmark extract already on the page. Nothing new is downloaded.
   - (c) When two rows share a name, each gets a place, for example "Exeter Substation, Devon". The place is the county of the nearest REPD row if the pins are loaded, else postcodes.io's county or district for that point (as GO uses it). With neither, no place is shown: it is unknown, not guessed.
   - GO's back-up list now uses Find's matching, so "Cleve Hill solar farm" finds the project. When nothing matches, it says "No substation or project of that name either".
   - From above 50 km, SUBS lists the highest voltage first and says so.
3. **Reaching a far site from high up.** No new button was needed.
   - VIEW > Whole network, then a tap, then Fly reaches a site 439 km away in 10 to 11.5 s and 4 touches at 60, 20 and uneven frame rates. The rail climb took 12 to 15 s. This was measured in the new journey far_tap_fx1.mjs: "6 of 6 there".
   - Where no marker is drawn, a tap from high up now names the highest-voltage named site within the finger's reach. The chip offers "Fly there" to that site.
   - From high up, a tap on one part of a site opens its highest voltage (Thorpe Marsh 275 opens the 400 kV substation). The tap goes to the site nearest the finger among those of the same class: Pembroke, not Penfro. Close up, every part keeps its own card.
4. **Landmarks load on B14's loader 3 s after start**, so the first load stays at 1,177,471 of 1,200,000 bytes. Without FX1, train/5-pre 42d85f6 is 1,168,766.
5. **Flights cancelled by the pilot are marked as handled** in zoomout and in the highway star pose.

## Results (each log's own summary line; package against train/5-pre 42d85f6)
- test_fx1_tap_find.mjs: "21 checks passed". Without FX1: 9 xfail.
- The tree's own headless harness: "21 files, 0 failed". test_pilot_static.py and test_pilot_graph.py: "143 passed".
- fly_f4 "14 legs there of 19" against "13". fly_f1 "14 red of 45" against "15". fly_f2 "15 legs, 14 arrived" against 14, but the cards now name the 400 kV site.
- T06's finding.mjs: "1 FAILED" against 4 on train/5-pre. The one left is the REPD panel's order, which is parked.
- Before the last rebase: T01 "64 checks passed, 5 xfail", the same as without FX1. F3: no unhandled rejection, against 2.
- ci.sh could not run. Gate runs held its lock for an hour, twice ("COULD NOT RUN ... Never a pass"). It is queued again, log /tmp/vk/build/FX1/runs/ci3.log. An earlier run on this branch found one red, the graph names harness, which is now fixed.

## Not done, and why
- The fingers, and the stick's speed: other lanes own them.
- Exact names ranked first, typing slips, and the order of projects in the REPD panel (T06, TF8). Finding is parked under owner addendum 59. A draft is waiting in /tmp/vk/build/FX1/HUNKS/t06-exact-names.diff.
- At the whole country, Pembroke and Penfro lie 0.3 px apart. When the finger falls between them, either may open. A card that names both would settle it.
- F3 counts the Cleve Hill substation as its target, so "Cleve Hill solar farm" now ends at the farm, 2.1 km away, and F3 scores it short. For those words, the farm is the right answer.
- Not seen in a browser or on a phone. test_pilot_landmarks.py was restored but not run.

## Toward the acid test
From the whole country, a tap now opens the thing under the finger, or names the nearest real site and flies there. Typing a site's name finds its main substation, or the project itself, and says where it is when two share a name. So a person can learn the network by place, not only by knowing coordinates.

not a vaccine: C5's nearest-tap-wins-across-layers (cvaa#9) already covers the loop; with this package its finding on cosmic should drop to 0.
