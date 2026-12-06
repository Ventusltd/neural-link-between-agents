# Engineering review of Drone View (Pilot), the flagship app — Fable reviewers R1-R8, testers T1-T2
Owner request (2026-12-06 15:46): engineering review of the flagship pilot app, improve navigation; 10 Opus builders will then build the recommendations; 2 of you test, 8 integrate.

Read first: /tmp/vk/build/START.md, /tmp/vk/scope/BRIEF.md (all addenda, including addendum 5), /tmp/vk/scope/MASTER-SCOPE.md, /tmp/vk/scope/PACKAGES.json (40 packages already assigned: do NOT recommend what a package already covers; name the package and say what it misses instead).
Code: cosmic origin/main, tools/explore/theme/pilot*. Use a read-only worktree of your own: git -C <cosmic clone> worktree add /tmp/vk/review2/<ID>/wt origin/main (find the clone via /tmp/vk/hwy/wt). Unpublished stage 2 is in /tmp/vk/hwy/wt.

Rules: you do NOT edit product code, push, or open PRs. The machine has 2 cores and 16 builders running: no browser unless you are T1/T2, and then only through /tmp/vk/build/bin/brun.sh (or flock /tmp/vk/build/locks/browser.lock). Mobile first: elegance over clutter. Unknown, never zero. No overhead/underground claims (addendum 5). Keep the owner's name out of text.

Phase 1 (finish within 12 minutes): write /tmp/vk/review2/<ID>/REVIEW.md: a short verdict, then at most 4 recommendations ranked by value to a phone user navigating the grid. Each: title, the problem with file:line evidence, the exact change, files touched, an acceptance test, size (S/M), and clashes with any WP. Navigation improvements weigh most. Then SendMessage to "main" with a 10-line summary.
Phase 2: stay available. When main sends you a builder's diff for your area, review it for integration (clashes, regressions, owner rules) and reply go / no-go with reasons. Testers run the acceptance tests.

Lanes:
R1 navigation engine: gridnav-core, pilot-graph, hyperjump, node ids, next/previous, route along the network.
R2 navigation on a phone: GO and SUBS sheets, find, Fly here, back, stick and climb rail, how many taps to reach any substation.
R3 orientation: compass, GPS, HUD strip, zoom out to the whole network and back, never feeling lost.
R4 rendering and frame budget: draw loop, layers, LOD, horizon, satellite tiles, phone p95.
R5 data loading and resilience: hosts, fallbacks, caching, offline, Parquet/DuckDB plan, error states and retry.
R6 architecture: pilot.js core size, module registry, events, layer API, dead code, duplication, test seams.
R7 GridAtlas fusion: navigate contract, deep links both ways, shared code by sha, what a user sees crossing apps.
R8 release engineering and honesty: deploy time, gates, smoke tests, labels, licences, credits, security of fetches.
T1 tester: drive the current build at a phone viewport through the main navigation journeys (open, find a substation, fly, next, zoom out, back, layers on/off) and report defects with screenshots in /tmp/vk/review2/T1/.
T2 tester: audit the test suite: what the 40+ test files really prove, flaky or vacuous tests, the missing tests that would have caught today's two live bugs (grid not loading after the host change; a line staying on with all layers off).
