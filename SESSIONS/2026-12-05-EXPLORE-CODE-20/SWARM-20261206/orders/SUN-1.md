# SUN-1 (Opus builder): the swarm as a Kuiper universe in Explore Code

Owner (2026-12-06 16:22, 16:24): "display bars of active agents and time elapsed"; "use explore code to do gracefully through visualisers and Kuipers which will sunflower the randomised parallel runs."

Starts after KUIPER-STUDY has reported (reports/KUIPER-STUDY.md): read it first and use the form of the law it says to copy.

## What to build
One new Explore Code page, "Swarm": every agent run of a swarm drawn as a body placed by the Kuiper law, with a plain list of bars beneath. Phone first.

- Data is streamed, never copied (photon rule). The page fetches runs/index.json of a swarm from raw.githubusercontent.com/Ventusltd/neural-link-between-agents/main/<swarm folder>/runs/index.json (schema swarm-runs.v1; open to cross-origin reads). Default swarm: SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206. `?swarm=<folder>` picks another, so a later swarm needs no rebuild. No other external host; no CDN.
- Placement uses the estate's existing engine and law, not a second one: the same function the Kuiper universes use (tools/explore/repokuiper/repokuiper.js; cite file and lines, and reuse it through the window.KUIPER plugin contract where it fits). A run's ordinal is `seq` in its record: radius by the square root of seq, one golden-angle turn per run. Positions are computed in the browser and never stored, so a run never moves; the oldest sit at the centre and the newest at the rim.
- Encoding: colour by role (coordinator, integrator, builder, reviewer, tester, flyer, study) from the site palette, GridAtlas colours where in doubt, always dark. Status never by colour alone: active has a slow pulse and a ring, ready and done are solid, queued is hollow, stopped, blocked and failed carry a mark and the word. Size by elapsed minutes on a square-root scale; a run with unknown times is drawn at the smallest size and says "time unknown".
- Bars: beneath the canvas, one row per active run (name, a bar of elapsed time, minutes), then the counts of active, finished and queued. Elapsed time ticks in the page each second for active runs. The page re-reads the index every 60 seconds and when it becomes visible again, and shows "ledger written <time>" from `generated`. Say on screen that the ledger can lag by a few minutes.
- Card on tap: title, role, model, status, started, ended, summary, lessons, and links to the order, the report, the patch and the product branch and commit. Every statement carries its key (Kuiper's first law: no claim without a key).
- Lessons: one view listing every lesson across the runs, newest first, with a link to LESSONS.md.
- Honest wording on the page: recorded by the agents and the coordinator; times marked approximate where the coordinator estimated them; a run with no end time is not assumed finished. No personal data and no owner name.

## Rules
Mobile first at 390 px: 44 px taps, no sideways scroll, reduced motion switches the pulse off. No new permanent buttons beyond the page's own header. The page appears in the Explore Code navigation and llms.txt the way the other pages do (see how build.py and the Kuiper build hook add pages). Photon rule and no CDN. Only WP01 pushes; you commit on branch pkg/SUN-1 in /tmp/vk/build/wt/SUN-1 from the newest base tag.

## Tests
A unit test that the placement is the engine's own function and gives the same coordinates as a Kuiper universe for the same ordinals. A browser test at 390x844 against a fixture copy of runs/index.json with every network request blocked: the number of bodies equals the number of runs, the active count matches, a tap opens the card with its links, reduced motion stops the pulse, the chrome is dark. A static test that the only external host is raw.githubusercontent.com.

## Finish
neural.py note SUN-1 at each milestone; neural.py finish SUN-1 --report <file> --wt /tmp/vk/build/wt/SUN-1 --lesson "..." ; then hand back.
