# I2: branches ready for A1 to merge into train/4-pre

I2 never writes in A1's worktree. Every branch is in the cosmic clone; every sha below is the one the tests ran on.
No-browser tier = /tmp/vk/build/I2/bin/nb.sh (I2's copy of A1's nb.sh; logs under /tmp/vk/build/I2/nb/<label>-<sha>/):
B10's pilot_gate.sh, node --check and py_compile, every theme test with Playwright stubbed (verdict: no failure the
candidate does not also have), A2's stray-line check. Also A2's harness, all of it (run.mjs), and A8's node rules
(t4/A8-rules' test file copied onto the tree, PILOT_GATE=1).

| id | branch @ sha | on | what it holds | conflicts and how I resolved them | tests run | left for the browser |
|---|---|---|---|---|---|---|
| B01 | t4/B01-recut @ 1586b02 | train/4-pre 852a1ab (WP12B, A1-tour and N1 already in) | B01's seven commits, messages kept (Next and Previous land on substations through junctions, patrol, trail, route() as a dry run, G.hops) + B01's NAVIGATE-CONTRACT.md hunk (A1's commit, message kept) | two, both with B02 (already in the candidate). test_pilot_graph.py: both sides add a separate section; both kept (B02's typed-name test, then B01's hops test). pilot-graph.js: B01's G.hops added before B02's typed-name search (ranked/G.find); B01's old G.find body, which B02 had already replaced, dropped. The resolutions sit in the cherry-picked commits a6bf946-equivalent (tests) and 91ce148 (G.hops) | tier: no new failure (pilot_gate 147 passed); test_pilot_graph.py node checks: test_names_match_the_way_people_type (B02) and test_b01_hops_land_on_substations (B01) both pass, 17 passed in all; A2's harness 6 files, 0 failed; A8's node rules 11 passed, 7 expected, none broken (H38 passes) | test_pilot_hyperjump.py: B01 has NEVER passed a browser on its final base; test_pilot_graph.py browser part |
| B08 | t4/B08-recut @ 741a5fe | train/4-pre 56ce7f9 | NOT TO MERGE YET: see PILOTJS.md "B08 lands last". Holds B08's two test commits, its 24 hunks (pilot.js, inject.py, 22 modules; all re-applied, none dropped), and I2's fixes for work that landed after B08 was cut | details in /tmp/vk/build/I2/B08-RECUT.md | tier green on 741a5fe (no new failure), A2 harness, A8 node rules unchanged | test_pilot_gridoff.py and test_pilot_lines3d.py: one I2 run queued (ticket 3), result to be added here |
