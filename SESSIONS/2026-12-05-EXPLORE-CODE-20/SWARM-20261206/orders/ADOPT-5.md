# ADOPT-5: five Opus lanes adopt the best of the 20,000 words and build it (owner, 20:53)

Owner, verbatim: "Use 5 opus agents to review the fable 20,000 words and adopt the best part and implement alongside my scope requests"

Each lane owns one chapter of reports/PLAY-20000.md (and its abstract), reads V5's review (/tmp/vk/build/V5/REVIEW.md, INDEX 46) and the owner's addenda, and:
1. Picks the best ideas of its chapter: the few that most serve the acid test (addenda 27, 28), fit "elegance over clutter, no new permanent buttons, lightweight", and do not duplicate a lane already ordered (check orders/ and runs/). A short list, each with why, cost and what it replaces.
2. Builds the top one or two as packages pkg/<ID>-<n> on the candidate (branch train/4-pre, read only; own worktree), new files where possible, hunks for other owners' files, no-browser tests on A2's harness, ci.sh green, READY in /tmp/vk/build/<ID>/. Not before the next train if it touches held files (pilot-grid.js, pilot-lines3d.js until t4/B11-whole).
3. Files the rest as proposals in reports/<ID>.md, in plain words for the owner (no code in the body).

R1 chapter 1 (the learner and the thousand hours: sessions, one thing at a time, a good ending, unknown taught).
R2 chapter 2 (the world: real pictures, scale, flight, the site walk; picture date on the credit line; "view in words").
R3 chapter 3 (the pins: REPD as Pipeline News shows them, status ladder, operational sites to fly through, drawn tour, megawatts per acre). First item: make the pins match Pipeline News (V5 finding 1), with the owner's rule unknown never zero.
R4 chapter 4 (the navigator: GridAtlas as the head-up display, the command row in GridAtlas's order, never lost, plain-words top strip).
R5 chapter 5 (the swarm and the patterns: missions made and placed with the Kuiper law; the pattern catalogue as tests).
Common: ops/LEARN.md, PRIORITIES.md, RULES.md; Opus; no web tools; browser only through brun.sh; never push; report results by the log summary line.
