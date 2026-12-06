# SUN-1 (Opus builder): the swarm as clusters of Kuipers in Explore Code

Owner (2026-12-06): 16:22 "display bars of active agents and time elapsed"; 16:24 "use explore code to do gracefully through visualisers and Kuipers which will sunflower the randomised parallel runs"; 16:52 "build clusters of kuipers like these ... in order to organise their random unrelated turns using Helmut Vogel coherence" (addenda 12, 13 and 15 in ../briefs/OWNER-BRIEF-WITH-ADDENDA.md).

Starts after KUIPER-STUDY has reported. Read ../reports/KUIPER-STUDY.md first, and ../reports/K01.md and K03.md if they exist.

## What the owner pointed at: use these, do not redesign them
- The Kuiper universes (live at /explore-code/kuiper/index.html; source cosmic tools/explore/repokuiper/). A galaxy of bodies; tap a body for a card with its key and ordinal k; "open its Kuiper" enters that universe; bodies sit inside cluster circles; the selected body's edges are drawn as arcs; "travel in" opens a reader on the content itself. Toolbar: back, home, edges, names, x-ray, pause, find.
- The Estate map (live at /explore-code/visual/index.html#view=map; source tools/explore/visualise.py layout_map and tools/explore/visual/app.js). Clusters packed as circles, sub-clusters as circles inside, items as dots on sunflower spirals.
Look at the contact sheet of the owner's recording, /tmp/vk/vid3/sheet.jpg, and his screenshot, /mnt/user-data/uploads/a36a3fc0-image.png, before you design anything.

## What to build
The swarm, drawn with that grammar and, wherever it can be, that code.
- Galaxy: a swarm's clusters (index.json `clusters`, the lanes of work), and later the series of swarms.
- Universe: clusters as rings (keyed by their label, as the galaxy keys communities); each run a body inside its cluster's ring, keyed by `k` in index.json (the first 32 bits of sha256 of the run's key, exactly as the universes key a file), sized by its turns or minutes, coloured by role. Status is never colour alone: active has a slow pulse, queued is hollow, blocked, stopped and failed carry a mark and the word.
- A run's own ring: its turns (`notes` in its record, each with its permanent number `n`) as moons, the way a file's functions are moons.
- Edges: `uses` and `used_by`, drawn as arcs for the selected run, the way the file universes draw imports.
- Card: title, role, model, status, times, summary, lessons, the key (the record's path in the repository) and the ordinal; links to the order, the report, the patch and the product branch and commit. No claim without a key.
- Travel in flies the camera into the run's own ring, as the universes do (repokuiper.js:473,590). The reader opens from the card's "report page" and "order page" links, as "section page" does there (repokuiper.js:472; theme/ide.js:134-136), with the text fetched from the same source.
- Bars: beneath the canvas, one row per active run with its elapsed time ticking each second, then the counts of active, finished and queued, and "ledger written <time>" from `generated`. Re-read every 60 seconds and on becoming visible. Say on screen that the ledger can lag by a few minutes.
- Data is streamed, never copied: raw.githubusercontent.com/Ventusltd/neural-link-between-agents/main/<swarm folder>/runs/index.json (schema swarm-runs.v1; fields cluster, seq, notes, turns, uses, used_by). Default swarm SESSIONS/2026-12-05-EXPLORE-CODE-20/SWARM-20261206; `?swarm=<folder>` picks another. No other external host; no CDN.
- Honest wording: recorded by the agents and the coordinator; times marked approximate where the coordinator estimated them; a run with no end time is not assumed finished. No personal data, no owner name.

## From the Kuiper study (../reports/KUIPER-STUDY.md, section E): binding
Give the engine runs/index.json in its own shape (repokuiper/build.py:231-242): clusters as rings, runs keyed by `k`, `uses` as edges, turns as moons. `seq` is the run's issued key and is shown on the card; fed to the engine as k it would put every body on the ring's inner edge. Do not port the Estate map's circle packing: it runs only in Python, re-flows on every arrival, and its licence notice is unsettled. If rings must not overlap, use hex cells by first appearance, as the Wafer view does (visual/app.js:138-202). State on the page the law it draws. Never a form that places by rank.

## Rules
Reuse the estate's placement and packing code; cite file and lines; if a piece exists only in Python, say so in your report and port it once with its source recorded, never twice. Mobile first at 390 px: 44 px taps, no sideways scroll, reduced motion switches the pulse off, always dark, GridAtlas colours where in doubt. The page joins the Explore Code navigation and llms.txt the way the Kuiper pages do. Only WP01 pushes; you commit on branch pkg/SUN-1 in /tmp/vk/build/wt/SUN-1 from the newest base tag.

## Tests
A unit test that placement is the engine's own function and gives a Kuiper universe's coordinates for the same ordinals. A browser test at 390x844 against a fixture copy of runs/index.json with every network request blocked: bodies equal runs, clusters equal the index's clusters, the active count matches, a tap opens the card with its links, edges draw for a run that has them, travel in shows the report text, reduced motion stops the pulse, the chrome is dark. A static test that the only external host is raw.githubusercontent.com.

## Finish
python3 /tmp/vk/build/bin/neural.py note SUN-1 "..." at each milestone; neural.py finish SUN-1 --report <file> --wt /tmp/vk/build/wt/SUN-1 --lesson "..."; then hand back.
