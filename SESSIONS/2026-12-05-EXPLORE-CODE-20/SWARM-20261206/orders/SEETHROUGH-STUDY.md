# SEETHROUGH-STUDY (Fable, read only): See Through's substation radar scanner, for Drone View

Owner (2026-12-06 17:01), addendum 16 in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md: "the see through app substation radar scanner can allow even more code to be deployed into pilot."

You read; you edit no product code; no browser. Read ../NEURAL-FIRST.md and the owner brief (every addendum binds; 16 and 17 are about this study), and ../reports/KUIPER-STUDY.md if it exists.

## Read (local clones, read only)
- /home/claude/kuiper-belt/see-through/: README.md, and the newest folder 202611020012 whole: descent.js (star field, radar sweep arm, GO and the fall), kuiper-law.js, model.js, see3d.js, pf.js, grid-data.js, vendor/joystick.js, NOTICE.md, LICENSE.md. Skim the three earlier folders for what each added.
- /home/claude/kuiper-belt/learn-the-kuiper/: the modules radar.js, radar-test.html and realgame.js in 202610050010, and descent.js where See Through came from.
- Drone View today: /home/claude/cosmic/tools/explore/theme/pilot*.js (pilot.js, pilot-subfind.js, pilot-hyperjump.js, pilot-zoomout.js, pilot-graph.js, pilot-stick.js), LICENSE-MANIFEST.md in that folder, and the ledger reports ../reports/WP11.md, WP14.md, WP15.md, WP16.md.
- /home/claude/cosmic/SEE-THROUGH.md and tools/explore/theme/seethrough.js: say in one line how that differs from the kuiper-belt app.

## Deliver: a report under 1,000 words at /tmp/vk/kuiper/SEETHROUGH-STUDY.md, every claim with its key (repo@sha path:lines)
A. What See Through does, step by step, in plain words: the star field of 5,800 substations and how each star gets its place; the radar scanner (what the sweep arm does, how it lights stars, how a drag grabs it, what a tap picks); GO and the fall from the stars to a substation; the four views; the joystick; the deep links.
B. What Drone View already has of each step, what it lacks, and which of See Through's functions could be vendored verbatim, with file and lines, the target file in Drone View, size S or M, and the licence steps (CERN-OHL-S v2 into a folder that grants Apache-2.0 "to the extent it holds the rights": follow the existing rows of LICENSE-MANIFEST.md).
C. Fit to the owner's addenda. In particular: the scanner as the cockpit instrument of a helicopter doing grid work (addenda 9 and 11); the fall as the supersonic drop (addendum 10); the star field as the cluster view of the SCADA design (addenda 14 and 15); always dark with GridAtlas colours (7 and 8); LiDAR only after arrival. And addendum 5 with its clarification in addendum 16: See Through's model.js draws towers by rule with infill at a typical span (its header cites pylons-real.js:60-91). Say exactly which parts of its tower drawing rest on mapped points and which are assumed, so only the first is carried over. Addendum 17 adds: nothing underground is animated; say which of See Through's animations (the substation rising, towers standing up) need the "can this be seen" test before they run, and how See Through itself decides today.
D. A ranked list of at most six lifts, each with source lines, target file, vendor or re-implement, size, an acceptance test, and which existing package or design lane it belongs to (WP12, WP19, WP20, WP28, B05, K06, K07, K08).

## Finish
python3 /tmp/vk/build/bin/neural.py note SEETHROUGH-STUDY "..." when you begin; then python3 /tmp/vk/build/bin/neural.py finish SEETHROUGH-STUDY --report /tmp/vk/kuiper/SEETHROUGH-STUDY.md --status done --summary "<two sentences>" --lesson "..." (up to three). Hand back ten lines.
