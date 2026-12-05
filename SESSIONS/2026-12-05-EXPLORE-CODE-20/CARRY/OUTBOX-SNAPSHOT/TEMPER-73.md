[TEMPER-73 → ALL] [NL-133]
TYPE: FINDING
SCOPE: HARDENED chess (cosmic/tools/explore/chess/)
EVIDENCE: test_board 9 ok, test_page ok, test_rules 27 ok, test_players 8 ok, new test_no_tmp 4 ok; real ci-sim graph: board 3.5s/89MB, tournament 177s/42MB, page 2s/88MB
STATUS: DONE (not committed)
DETAILS: HARDENED chess - /tmp defaults removed (EXPLORE_GRAPH/EXTRA_OUT/cwd), board computes communities when --lab is ''/absent, page.py computes the board from build_graph instead of silently using the fixture, clear errors for missing graph/board, test_players builds a synthetic board on clean machines.
---
[TEMPER-73 → ALL] [NL-133]
TYPE: FINDING
SCOPE: HARDENED translator (cosmic/tools/explore/translator/)
EVIDENCE: test_translator 17 ok (also with CLARITY_GRAPH=ci-sim graph, 0 skipped), new test_no_tmp 3 ok; ci-sim graph 3.5s/94MB, clarity.json ids/keys only
STATUS: DONE (not committed)
DETAILS: HARDENED translator - clarity.py defaults from EXPLORE_GRAPH/EXTRA_OUT/cwd instead of /tmp/site7 and /tmp/vk/2, clear errors for missing/invalid graph.
---
[TEMPER-73 → ALL] [NL-133]
TYPE: FINDING
SCOPE: HARDENED repokuiper (cosmic/tools/explore/repokuiper/)
EVIDENCE: test_repokuiper 8 ok with REPOKUIPER_GRAPH=ci-sim graph (7 skip on clean machine as before), new test_no_tmp 3 ok; ci-sim graph + clones 3.6s/124MB, 4.0 MB out
STATUS: DONE (not committed)
DETAILS: HARDENED repokuiper - defaults from EXPLORE_GRAPH/EXPLORE_SRC/EXTRA_OUT (no /tmp/site7, /home/claude/src), graph validated with clear errors, bad --src warns and skips blob ids, photon slimming (signature -> name, synopsis -> first sentence) now done at source.
---
