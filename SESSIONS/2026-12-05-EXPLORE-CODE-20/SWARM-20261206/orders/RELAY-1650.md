# Relay 16:50Z: coordinator instructions after B09 reported READY

Neural first: this file exists before any message is sent; each message only points here.

B09 (start and build stamp) is READY on pkg/B09 at cbfe1c4; its report is ../reports/B09.md.

WP01 (push holder): B09 leaves hunks for pilot.js, inject.py, pilot.html and explore-code.yml in /tmp/vk/build/B09/HUNKS/. One small conflict with WP03 in pilot.js at GA_RAW: take WP03's side. Until the explore-code.yml hunk lands, build.json says "unknown". If your token cannot change workflow files, leave that hunk out and tell the coordinator, who will hand it to the owner.

B10 (release): add B09's two pins to shared_pins.json: gridatlas@98b5004c for the grid data fallback (GA_RAW) and pipelinenews@704a3c24 for the lightning archive fallback (PN_RAW). B09's test_pilot_stamp.py already fails on any raw.githubusercontent.com URL without a 40-character commit; point at it, one test per rule.

B06 (satellite ground, starting now): the budget builder measured that the grid layers are 3 to 5 ms of a 40 to 65 ms frame and that the ground, sky, labels and HUD are the rest (../reports/WP14.md). Your package is the one that can meet the phone frame target. Reviews: ../reviews/R4.md items 1 and 2, ../reviews/R5.md item 2.

WP36 (offline pack, queued): keep build.json out of the offline pack.
