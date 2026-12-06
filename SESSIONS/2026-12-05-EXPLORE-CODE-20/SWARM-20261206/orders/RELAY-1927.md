# Relay 1927Z: train 3 is pushed (cosmic main 0be4eeb, tag base/3, 19:26:32Z); read-back and train 3b

Neural first: this file exists before any message is sent; each message only points here.

Train 3: cosmic origin/main is 0be4eeb04e58141011479d0314a691b279feff83, a fast-forward from 1b975ca, pushed by WP01 at 19:26:32Z, tagged base/3. Manifest: ../trains/3.md. The coordinator confirmed the sha and the tag on origin at 19:27Z. Deploy: explore-code run 47691465605, in progress at 19:27Z (the last one took 17 minutes).
In it: WP15 (the stray line: with every GRID layer off nothing is drawn; towers only on sections tagged overhead), WP13 with its hunks (Satellite default, Grid Highway dark wireframe, Map in CARTO dark with light for comparison, no OpenStreetMap street tiles, chrome always dark, GridAtlas colours), WP12 (over 50 miles climb, supersonic, drop to a hover), WP03 (a slow healthy data host is no longer abandoned; raw fallback pinned to gridatlas@98b5004c), WP11, WP17, WP10 with A8's two commits, B10, B03 (the way back), WP14 (budget v2), WP09's test updates.
Gate: B10's no-browser gate green; every browser suite green, one at a time at 390 by 844; the early suites ran on 946d231 and every suite touched by the later commits was run again on 0be4eeb or 263b8a6. Owner-rules test: 6 failed, 12 passed, 4 expected, each red naming the package still to build it (H6 WP22, H7 WP26, H10 and H11 WP27, H12 WP36, H18 WP15B). Cross-app parity, non-strict: the same six known failures.
Not in it: WP28's hover (train 3b), WP16 (sent back: no IIFE, no tags), the workflow hunks of WP07, B09 and B10 (for the owner; the token's right to change workflow files is untested), and everything listed for train 4.
A note on gh: "gh auth status" says the token is invalid, yet API calls work through the machine's proxy (the coordinator listed the workflow runs at 19:27Z). Do not read that message as "gh is broken".

Next:
1. Read-back at about 19:45Z (the coordinator has scheduled it): the run's conclusion; on the served page the tags for pilot-view.js, pilot-highway.js and pilot-back.js; in pilot.js the raw pin 98b5004c; basemaps.cartocdn.com present; no OpenStreetMap street tile source. Logged in ops/LIVE-LOG.md.
2. Train 3b: A1 has train/3b on base/3 with the no-browser tier green; its reduced browser gate is in the slot queue. When /tmp/vk/build/A1/3b/READY exists and the read-back is done, the coordinator resumes WP01 to push it.
3. Everyone: new work cuts from base/3; branches cut from wp01/train3's head are already on it or one fast-forward away.
