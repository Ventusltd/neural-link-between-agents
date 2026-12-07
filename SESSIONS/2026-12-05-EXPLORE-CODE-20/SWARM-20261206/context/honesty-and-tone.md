# Honesty and tone (kept by TF20; context helper, addendum 49). Updated 7 December 00:4xZ by the machine clock.

The owner's rules: unknown is never shown as zero; "illustrative public data, not live" and "not a connection study"; estimated
geometry is labelled; a neutral, government-level tone with no badges, streaks, points, praise or anything built to pull a
person back (addenda 38 to 40; chess-like considered play is fine); nothing he has is removed without his say-so.
Since owner addendum 59 (orders/VR-1.md, 00:17) this lane checks labels in the model: measured, LiDAR-derived and procedural
must be clear on every pylon, substation, ground and walk view, and unknown is never zero. Trees: train/4c-pre, ENGINE-1's
previews, and GE1's walk build.

## Measured tonight (TF20's sweep, 00:15 to 00:25Z)
Headless harness (A2), 390x844, the page's own scripts with the real atlas-v9 files from the GridAtlas clone. The sweep read every
panel, the cards a tap opens, canvas labels and aria/title text at Thorpe Marsh, Cleve Hill and Abham (2,500, 500, 233, 100 and
40 m), plus the whole-country view. Script: /tmp/vk/build/TF20/probe/sweep.mjs; texts and results sit beside it.
Trees: live 7fde555, train/4c-pre 52c91b4, train/5-pre 42d85f6.
- No 0 standing in for unknown in any text, and no NaN, undefined or null. Unknowns read "voltage not stated", "operator not
  mapped", "not recorded", "unknown (terrain not loaded)", "MW not stated" (train 5).
- No reward, praise or pull-back wording in Drone View's pilot*.js (PO1's patterns from test_no_reward_wording.py).
  Explore Code's play.js and play.css (badges, streak, code of the day, hunt, praise toasts), and one dead pilot.css rule, are
  still in all three trees. PO1 f452b16 removes them; it is not merged anywhere yet.
- "not live": the whole-country substation card (pilot-zoomout.js), the Offline panel and the highway, hyperjump and graph
  readouts say it. **The substation and line cards at every lower height (pilot-grid.js) did not.** Nor do the REPD, UKPN,
  find-by-name, Nearest and the core's OSM cards. pilot.html and pilot.js carry no "not live" or "illustrative" line of their own.
- "not a connection study": only in the highway, hyperjump, graph and zoom-out notes; none appeared at rest or on a site card.
  Nearby wording: "Not connection, route or capacity assessment" (Vicinity) and "not a connection offer" (find).
- Pylons in 4c and 5: every text that names pylons says "estimated positions" and that shape and sag are drawn by voltage
  class, not surveyed (06ccdf2). Substation columns: "column height = voltage class, not capacity or load".

## Fixed or offered by TF20
- pkg/TF20 7c8c3ea, on train/5-pre: the substation and line card's source line ends "Illustrative public-data model; not live."
  (pilot-grid.js srcLine). Test: headless/test_card_not_live.mjs. It fails before; after, 17 checks pass and 1 is xfail.
  Hunk for WP01: /tmp/vk/build/TF20/HUNKS/pilot.js.diff, which puts the same line once on any data card that lacks it
  (18 of 18 with it, HEADLESS_STRICT=1). ci.sh: see /tmp/vk/build/TF20/READY when it is written.
- Grid Explorer walk (GE1's build energy-transition-simulator/202612062324, mod/walk-fps.js): unknown terrain read
  "ground 0.0 m (open terrain tiles, an estimate)", and the eye was set 1.7 m above sea level. Patch and test for GE1's next
  dated build: /tmp/vk/build/TF20/ge1/walk-fps.js.diff and test_walk_unknown_ground.cjs (fails on the published file, 8 of 8
  pass with the patch). The published build is not edited (rule 3).

## Model labels (VR-1 lane B): where each part stands
- Pylons, 4c: procedural and labelled ("estimated positions", "drawn by voltage class, not surveyed").
- ENGINE-1 facade v0 (6909ce4): no labels of its own yet. LiDAR substation meshes are an empty slot ("not built").
- Grid Explorer walk build: the LiDAR ground already says which is which: "measured ground: EA LiDAR 1 m ... receipt <sha>";
  DSM minus DTM is "derived"; nodes lifted to the coarser DEM are drawn dotted as "estimated"; outside coverage, "no measured
  ground here" (never 0 m). The walk line calls the walker's ground "open terrain tiles, an estimate" even where measured
  ground is streamed beside it: right for the eye height, but the two words sit side by side. Worth one line for GE1.
- Drone View's LiDAR (pilot-lidar.js): "Detailed ground (1 m LiDAR survey): not published on this site" at rest.

## Rulings recorded
- R1's return line (coordinator, about 00:37Z): a plain resume such as "Resume at <place>" is fine. Anything that counts
  visits, mentions time since the last one, or nudges a return goes. R1's current words, row by row, and two open questions
  (the last visit's day and times; "opened N cards") are in reports/R1.md. Parked in train 5; no code changed.

## Open, with owners
- Data cards without "not live" beyond the grid's: WP01 (pilot.js hunk above).
- PO1 f452b16 (Explore Code's reward devices): waiting for an integrator; not in live, 4c or 5.
- 0 MW for unstated capacity: live and 4c still have D5's old behaviour. Fixed in train 5 (D5, R3). The sweep did not reproduce
  "0 MW" in live with the REPD layer on (the labels and panel it read showed none), so the count in STATUS.md stands unverified
  by TF20.
- 220 kV classed and labelled as 275 kV in the whole-country card (pilot-zoomout.js packNodes): D7.
