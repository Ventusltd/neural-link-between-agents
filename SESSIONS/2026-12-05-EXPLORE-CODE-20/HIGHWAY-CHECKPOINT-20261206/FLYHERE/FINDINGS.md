# FLYHERE findings (WAYPOINT-61, saved by the coordinator)
Base: cosmic origin/main 3d674be. Regression test test_pilot_flyhere.py: on main 4 failed, 2 passed; with fix.diff 6 passed.

Root causes:
1. Phone feedback loop: pilot-stick.js lift() DOCKS includes .p-hud-bottom, while core layoutSlots() places that slot (the tap chip) above #p-bl. Chip and stick push each other up about every 0.5 s (Fly here jumped between y=612 and y=414). The tap lands on the canvas, so nothing flies and a new chip appears. Fix: remove .p-hud-bottom from DOCKS.
2. Near points fly backwards: flyTo stops 800 m short along the bearing, so a target under 800 m away ends behind the camera. Fix: when the heading comes from the camera (no o.hdg, not _swoop, more than 50 m away), the stop-short distance is at most half the distance.
3. SatNav follow retakes the camera after Fly here: flyTo did not end PILOT.steer. Fix: clear steerFn and emit steer:cancel {reason:'flyTo'}.

Checked fine: Pick on map closes the sheet first, one flight, no tap fall-through, focus returns to #p-cat-go; no double flights; altitude and heading are smooth.
Left for the lead: Fly here always opens the GO TO card, which has a redundant Fly here; focus falls to body after the chip is removed.
