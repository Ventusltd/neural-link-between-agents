# WP12B (the WP12 builder, resumed): one clock for every flight; jump events on the PILOT bus

Why: the warp design lane measured it (../reports/K08.md, package "One clock"; numbers in ../reports/K08-work/results.txt). `navigate` at hyper flies the median 260 km leg in 2.65 s and the longest real leg (1,259 km) in 3.06 s. But six sheets in stage 2 as pushed (cosmic@1b975ca3: SUBS, GO, REPD, UKPN, vicinity, line cards) call the core flight instead, which takes 20.6 s for that leg, and the 50 mile rule (owner addendum 10) sits in `navigate` only. So the owner's supersonic rule does not apply when he presses "Fly there" in a sheet, which is how most flights start.

## Build, on top of pkg/WP12
1. One clock and one profile for every flight the user starts: the six sheets, Fly here, landmark stops (WP16), back flights (B03's PILOT.goBack) and deep links. Prefer one seam to six edits: when the hyperjump module is present, PILOT.flyTo hands the leg to the same profile and timing that `navigate` uses (if that needs a line in pilot.js, leave it as a hunk for the push holder). Read pkg/B01, pkg/B03 and pkg/WP28 and keep them working: say in your report what each needs to rebase.
2. Keep: over 50 miles climb, supersonic cruise, drop to a hover; at or under 50 miles a low transit; the stick cancels to a hover; the HUD readouts; "Next connected node unknown".
3. Send hyperjump:start, hyperjump:arrive, navigate:start and navigate:arrive through the PILOT bus as well as your own, so the arrival countdown and the offline pause hear a jump (RELAY-1820.md and RELAY-1830.md; use PILOT.event to declare them when B08's hunks are in the tree, plain emits until then).
4. The speed readout. The lane notes that the true speed of a three second jump from London to Glasgow reads about 700,000 km/h. Choose the display that is both true and readable, state it in your report, and keep the true number available to the performance report: for example MACH n while it means something, and the word WARP with kilometres to go and seconds left beyond that.

## Tests
From each of the six sheets, a flight of about 300 km takes the `navigate` time within a stated tolerance and passes Mach 1; a 30 mile flight from a sheet stays low; a short Fly here hop is unchanged in duration; cancel by stick leaves a hover; the four events arrive on the PILOT bus exactly once per jump; rule H21 of the owner-rules test passes from a sheet as well as from `navigate`.

## Finish
python3 /tmp/vk/build/bin/neural.py note WP12B "..." when you begin; neural.py finish WP12B --report <file> --wt /tmp/vk/build/wt/WP12 --lesson "..."; then hand back. Run browser tests in the background with a long timeout.
