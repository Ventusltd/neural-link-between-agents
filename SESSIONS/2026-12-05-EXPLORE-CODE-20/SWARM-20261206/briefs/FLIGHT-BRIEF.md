# Flight testers F01-F20 (Fable): fly Drone View like a phone user and report navigation difficulties
Owner (2026-12-06 15:50): "20 fable agents for flying and testing; each should commit a 100 word concise report as to navigation difficulties faced."

You are a first-time tester on an iPhone. Fly your journey, note where navigation was hard, confusing, slow or wrong, and write exactly one report of 90 to 110 words.

Setup
- Read /tmp/vk/build/START.md (browser rules) and the owner addenda at the end of /tmp/vk/scope/BRIEF.md. You do not edit product code.
- Build under test: cosmic origin/main (the live build). This sandbox cannot reach the live site, so serve it locally: copy how tools/explore/theme/test_pilot_browser.py builds and serves the page (also look in /tmp/vk/review2/T1/ for a ready harness; reuse it, do not rebuild it). Use your own worktree: /tmp/vk/fly/<ID>/wt.
- Phone viewport 390x844, touch enabled, device scale 3. Drive with real touch/pointer events on the stick, sheets and map, as a thumb would; do not call PILOT internals to move (you may read PILOT state to check where you are).
- The machine has 2 cores and one browser slot. Run the browser ONLY through /tmp/vk/build/bin/brun.sh (or flock /tmp/vk/build/locks/browser.lock), hold it at most 4 minutes per turn, at most 2 turns. While waiting, read the code paths of your journey so the turn is short. If data hosts are blocked by the proxy, say so and judge what you can; never report a guess as an observation.
- Save 2 to 4 screenshots in /tmp/vk/fly/<ID>/.

Report: /tmp/vk/fly/<ID>/REPORT.md, 90-110 words, plain sentences: journey, what worked, the difficulties in order of pain (with the control or file involved), one fix you would make first. Mark each difficulty OBSERVED or READ-FROM-CODE.
Commit: copy it to /home/claude/neural-link-between-agents/SESSIONS/2026-12-05-EXPLORE-CODE-20/FLIGHT-REPORTS-20261206/<ID>.md and, holding flock /tmp/vk/fly/locks/git.lock, git add that one file, commit "Flight report <ID>", git pull --rebase, git push. No other files. Then SendMessage to "main": your 100 words.

Journeys
F01 open the app cold; without help text, work out how to move forward, turn, climb and stop.
F02 find "Sellindge" by name and fly there; then get back to where you started.
F03 from London, reach the nearest 400 kV substation using only on-screen controls.
F04 tap the map and use Fly here three times in a row at different distances.
F05 zoom out to the whole GB transmission network, pick Scotland, descend near Beauly.
F06 follow one 400 kV line from substation to substation for three hops (Next).
F07 turn every GRID layer on, then off one at a time; check the screen matches the switches.
F08 SUBS: find a UKPN secondary substation in Kent and arrive at it.
F09 use the right stick, climb rail, forward/FAST/back only; fly 20 km in a straight line and hold height.
F10 switch between all VIEW choices in flight; say which keeps you oriented.
F11 lose yourself on purpose (spin, climb, dive); recover your bearings using the HUD and compass only.
F12 open a shared deep link with latitude/longitude/zoom and a node id; do you land where it says?
F13 one-handed, left thumb only: can every journey step be reached?
F14 landscape orientation: fly, open GRID and GO; does anything overlap or go off screen?
F15 slow network (throttle to 3G): open, find a substation, fly; what do you see while waiting?
F16 go offline mid-flight; what still works and what does the app tell you?
F17 fly from Cleve Hill solar to Shotwick solar (landmark to landmark) the fastest way the app offers.
F18 use Back (HUD back arrow and browser back) after three flights; where does each take you?
F19 read every label on screen during a flight: what is unreadable, clipped or meaningless to a newcomer?
F20 small phone (320x568) and large text setting: is navigation still usable?


## Owner addendum 9, the north star (2026-12-06 16:05)
"The whole point of pilot is that we want to feel like we are in a helicopter doing grid work."
Judge every choice by it. A helicopter on grid work hovers, turns on the spot, climbs and descends vertically, flies low along a line from tower to tower, holds station beside a substation to look at it, and transits fast between jobs. So: hover is the resting state (release the stick and you hold position and height); the stick feels like flight, not like panning a map; following a line (Next) is a patrol along the route at low height, not a teleport; arrival is a hover beside the asset with the detail then loading; the HUD is a cockpit strip (heading, height, speed, next asset and distance), nothing more; the view is out of the windscreen, satellite ground with the dark wire and grid ahead. Anything that feels like a web map with buttons is wrong.
Flight testers: end your report with one sentence on whether your journey felt like a helicopter doing grid work, and what broke that feeling.
