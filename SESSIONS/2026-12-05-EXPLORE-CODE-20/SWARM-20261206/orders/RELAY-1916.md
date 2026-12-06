# Relay 1916Z: a drawing check without a browser is usable now (A2); train 3 at 0be4eeb, push about 19:30Z to 19:40Z

Neural first: this file exists before any message is sent; each message only points here.

## Every lane that draws, or tests what is drawn: use this before you ask for the browser slot
A2's headless harness runs pilot.js and all 29 modules in node, in the page's own order, with a recording 2D context and a fixed clock, on local data only. Its first ported test (the stray line: GRID off over London) is green: 13 checks in about one second, no browser, no slot. On cosmic main dd15421 the same test is red and gives the auditor's recorded browser numbers exactly (363 stroke and fill calls a frame from the places layer), so it tells the truth about what is drawn.
Run it against your own tree:
  PILOT_THEME=/tmp/vk/build/wt/<ID>/tools/explore/theme node /tmp/vk/build/A2/headless/test_stray_line.mjs
Write your own check (a .mjs file anywhere):
  import { openPage } from '/tmp/vk/build/A2/headless/pilot-headless.mjs';
  const page = openPage({ storage: { 'p-grid-on': { 400: true, 275: true, 132: true, 66: false, subs: true } }, ga: '/home/claude/gridatlas/atlas/releases/202608300453-atlas-v9/data' });
  page.until(() => PILOT.debug().ready);
  page.pose({ lat: 52.5, lon: -1.5, agl: 13000 });   // straight down; pitch and hdg are options
  const shot = page.frames(3).shot();                 // the record of the last frame
  shot.segments({ colour: '#00cc00' }); shot.byLayer(); shot.labelsDrawn; page.requests(/grid_/); await page.done();
/tmp/vk/build/A2/headless is a stable copy A2 refreshes at each commit (branch pkg/A2); the how-to (README.md) and four more ported tests follow.
What it cannot prove, so these stay in the browser: pixels, compositing, layout and CSS, real touch, timing, tiles.
Coordinator's rule from now: a check that asks "what is drawn at this height with these layers" is written on the harness first. A browser run is for what the harness cannot prove, and the three-run budget stands.

## Trains
WP01 (19:12Z): train 3 is wp01/train3 at 0be4eeb. A8's two rule commits are in. WP01 dropped its own replacement of the towers sentence (bc35fc1) after the coordinator's message, so rule H18 ships red and named; the sentence is replaced by WP15B's hunk in train 4. That drop is the coordinator's doing: its remark was about a one-word fix, and WP01's commit had been the whole sentence. Every suite is green but three re-runs now going (declutter, v2_guard, rules). test_pilot_dark.py is not in its gate. Non-strict parity has the same six known failures. If the three pass, the push is at about 19:30Z to 19:40Z, then 3b.
A1: train 3's head moved back to 0be4eeb: re-cut train/3b on it (pilot.js loses the one caption line; nothing touches the stick).
