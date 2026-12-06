# IG3: the integration board

Order: orders/INTEGRATE-18.md (IG3), with addendum 44 (use the estate's own visualisers). Product: cosmic branch pkg/IG3 at d15955f, one commit on main ac0be44 (train 4 as pushed). Not pushed: Z1 ships it with a train.

Owner's copy, open now (private to him): https://claude.ai/artifact/LaygARCA9v4csSUd8VwvbM (snapshot written 23:03:56Z).

## What it is
One static page, tools/explore/swarm/integration/. Every package with a READY record sits on one Kuiper map, so the owner can see where each one is between READY and live.
- **Placement.** Each train is a ring in a hex cell. The cell is fixed by the train's name: the centre holds READY packages that are in no plan yet, and trains 3, 3b, 4, 4b, 5 and 5b fill the first ring around it. Inside its ring, a package is placed by the wafer (Vogel) law on its place in that train's order. The order comes from the T5.md step, the push log's order, or else the READY time. A new package never moves another one.
- **State.** Six states, each with its own colour and its own mark, so colour is never the only signal: READY (hollow), re-tested clean (dot), in the candidate (white ring), shipped (triangle), live (double ring) and set aside (cross). A red ! means the latest re-test found that the package does not merge on the candidate.
- **Labels and cards.** Each body is labelled with its package, owner lane and train, for example "D3 · WP13 · T5". Tapping a body opens its card: why it is in that state, the re-test result, its READY time and how long it has waited, its trains, its IG1 merge group, its links, the files it touches and its records.
- **Edges.** These come from IG1's genome, each drawn in its own line style: does not merge with (solid; IG1 has recorded none so far), must land before (dashed, with an arrow), tests that read a file the other package changes (dotted), and the same file changed by both.
- **Plain-words list.** A list beside the map is complete without the map. On a phone it opens from "list and measures"; on a wide screen it sits on the left. It is written into the HTML, so it reads without JavaScript and works with a screen reader. It holds the STATUS.md measures quoted as I4 wrote them (READY to LIVE, the browser wait, READY work not yet live), plus a waiting count and a READY-to-live median worked out from the files. It also covers the states, the edges, the trains, every package grouped by state, the packages T5 names that have no READY record yet, and the sources with their sha256 values.
- **Engine.** repokuiper.js, repokuiper.css and SUN-1's swarm-data.js are vendored byte for byte from cosmic@ac0be44. VENDORED.json records each git blob id, and test_board.py checks them. The board only transforms the engine's output: states become the engine's roles, plus the names, marks, edges and card. The page makes no request beyond its own files. The engine's one read of its universe is answered from memory, so no blob: or data: URL is used.
- **Explore Code.** Each card links to the estate's own map view (code.globalgrid2050.com/explore-code/visual/#view=map&repo=cosmic&edges=1). The link is never loaded by the page. The visualiser's file ids are stable only within one cut, so the link opens on cosmic rather than on a single file.
- **Publishing.** extras.py has a new copy-step entry (slug integration), so the page publishes at explore-code/integration/.

## Regenerate after each move
`python3 tools/explore/swarm/integration/build_board.py` (stdlib only). By default it reads /tmp/vk/build and this swarm, and writes beside itself. The log summary line is one line, for example: `IG3 board: 59 packages (ready 11, clean 8, candidate 18, shipped 12, live 9, aside 1), 18 edges, 5 trains, written ...`. Use `--out DIR` to write somewhere else and `--now` to fix the time.

To refresh the owner's artifact, run the script with `--out /home/claude/ig3-artifact`, then republish index.html, board-data.js and board.json with publish_files using slug 9e9c1b35-e159-4c78-9c42-0b013f3fc74c. A session with the artifact tool has to do this; the script cannot publish.

## How each state is decided (from files only)
A package's state follows its latest appearance in a train.
- **live:** the train was pushed (PUSH-LOG.md) and LIVE-LOG.md says "Verdict: train X is live".
- **shipped:** the train was pushed, but LIVE-LOG.md has no live verdict for it yet.
- **set aside:** listed in T5's set-aside section, or "taken out" in the push log (WP16, from train 4).
- **in the candidate:** a MERGED row in T5, or in-head in IG4/RETEST.md.
- **re-tested clean:** clean or clean-green in RETEST.md. The IG4 block inside the READY record is used when the table has no row for the package.
- **READY:** everything else. A RETEST conflict is stated on the card.
- READY records that offer nothing to merge (no-package: WP02, WP04, WP05, WP08, WP39, L02) are shown, but left out of the waiting count.

## At 23:03:56Z
59 packages: 9 live, 12 shipped (train 4, pushed 22:42Z, no live verdict yet), 18 in the candidate, 8 re-tested clean, 11 READY, 1 set aside (WP16). There are 18 genome edges. IG1 has recorded no merge-conflict pairs; the edges are prerequisites, test dependencies and shared files.

Packages that are back with their lane, according to IG1 and IG4: B08, D2, R3 and R4. In no train plan: L01, R2, SN1, WP07, D4.

## Tests
- test_board.py: 9 passed, with no browser and no network. It covers:
  - a fixture of every source file, which pins each state, train, owner, order and edge, including the wording of edge direction;
  - SUN-1's own toUniverse run through node, which puts each package at the wafer law in its train's cell, and an arrival that moves nothing;
  - the vendored blobs, no requests, every package in the list, the committed snapshot, and no play devices.
- test_board_browser.py: 2 passed through brun at 390x844 (phone, touch) and 1280x800. It checks one body per package in its state's colour, the whole map in view at home, a tap that opens the card with the package, its owner lane and its train, a list holding every package where a tap selects that package on the map, 44 px taps, only the page's own files requested, and no errors. Screenshots are in /tmp/vk/build/IG3/shots.
- test_extras.py (19) and SUN-1's test_swarm.py (13) still pass.
- Browser runs used: 3 of 3.

## Not done / for others
- Neither I nor a browser test has opened the published artifact inside the claude.ai viewer. The page needs only its own files, and nothing loads from outside, so it should work under the viewer's policy. If the map does not draw there, the list still reads.
- The board does not refresh itself. Whoever makes a move (I3, IG4, Z1, I4) runs the script. Wiring it into retest.py or IG1's regen.sh would make that automatic; that is a one-line change in their scripts.
- READY to LIVE worked out from the files (median 2 h 38 min over 8) differs from I4's 2 h 15 min over 12, for two reasons. The file clock falls back to the lane's finish time where a package never queued, because IG4 now rewrites the READY files and their file times move. And a package whose latest part rides train 4 (WP09, WP12, WP15, WP28) counts as shipped, not live. I4's figure is the one quoted as the measure.
