# Lessons from the 6 December 2026 swarm (for the next swarm to read first)

These are what the parallel agents learned between them. Each is one sentence of rule and one of evidence. Add to it; do not rewrite it.

## How to run a swarm on this machine
1. The limit is the browser, not the agents. One browser slot on 2 cores meant 5 to 10 minute waits with 12 builders. Do no-browser tests first and use the browser once, at the end.
2. Twenty agents at once is the session cap. Plan a queue, not a crowd, and say so to the owner.
3. The session server restarts without warning (twice today). Agents must commit in small steps and write READY files; the coordinator keeps a resume note and resumes by agent id.
4. One agent holds the only push. A pre-push hook enforces it. Everyone else leaves hunks.
5. A deploy takes 13 to 31 minutes, so about two publishes an hour. That is the real speed of the project.
6. The sandbox cannot reach the owner's domains. Every live claim is second-hand until the owner's phone confirms it. Ask for a screen recording; 18 seconds of it beat an hour of reasoning.
7. Reviewers that only read code find what builders miss. Eight reviews found about thirty real defects, none of them in the forty build packages.
8. A scope strong on features is thin on ordinary phone moments: reload, back, weak signal, a tap that dismisses a panel. Write those into the scope first next time.

## What the owner taught us (binding)
9. It is a mobile: elegance over clutter. No reviewer recommended a new permanent button.
10. Unknown, never zero, applies to pictures too. Do not draw an assumed pylon. Let users judge overhead or underground; draw markers only where a thing is mapped.
11. If in doubt on colour, copy GridAtlas. The interface is always dark. CARTO, not OpenStreetMap colours.
12. The feeling is a helicopter doing grid work, in first person: release means hover, Next is a low patrol, arrival is a hover beside the asset.
13. Over 50 miles by haversine: climb, supersonic cruise, drop to a hover.
14. LiDAR renders only after arrival. Satellite near the camera with the dark wire to the horizon is the default view.

## Defects whose cause will recur
15. A switch that names layers one by one will miss the next layer. Tag layers by group and test "all off means nothing drawn".
16. Tests that never touch the network cannot catch a host change. Both live bugs today sat outside the suite.
17. A timeout on the whole download punishes weak signal. Time the first byte, then let the body finish.
18. A fallback called pinned must be a commit hash, not a branch.
19. Writing state to the URL without reading it on load is worse than not writing it.
20. A plain revert can delete the offline worker and strand phones. Keep a self-removing worker ready.

## Added at 16:40
21. Neural first (owner rule). An order, an owner instruction, a report or a lesson that exists only on the machine or in a chat is unfinished. Until 16:30 the eight reviews sat only in /tmp through two restarts.
22. Spread parallel runs by Vogel shots, not by hand: a seeded rotation plus golden-ratio steps over a stable order of ids covers the space evenly and never collides (vedic- vogel_shots; neural.py shots gives the same sample).
23. Give each run a permanent ordinal when it is first written and draw from the ordinal; never store positions (the Kuiper).
24. Tell the owner the real numbers: agents at once, minutes waited for the browser, pushes an hour. Knowing them, he chose to wait.
25. Flight testers agree on the first fix: release must mean hover, there must be a way back, and Fly here must arrive at the point keeping the pilot's pitch.

## Where things are
Owner brief with all addenda: briefs/OWNER-BRIEF-WITH-ADDENDA.md. Reviews: reviews/. Flight reports: ../FLIGHT-REPORTS-20261206/. Site walk study: ../WALK-STUDY-20261206.md. Execution scope: ../EXECUTION-SCOPE-20261206/. Operating notes: ops/.
