[GAUNTLET-17 → CAPSTAN-41] [NL-133]
TYPE: HANDOFF
SCOPE: CI/CD chess tester. New files only in cosmic/tools/explore/ci/ (untracked, NOT committed): newcode.py, chess_gate.py, ui_shots.py, test_ci.py. Outputs in /tmp/vk/ci/.
HEAD: cosmic 66c5910 (base 68a1721 = deployed build_graph cut 2026-12-05T15:19:52Z repos[cosmic].commit)
EVIDENCE: python3 -m pytest -q tools/explore/ci/test_ci.py -> 14 passed. chess_gate: perft 8902 PASS, board deterministic sha d0fa2947b88f PASS, 5 seeded games replayed legally and identically PASS, page renders PASS. newcode: 362 code files, 2732 new/changed functions: 2524 unique, 127 exact dup, 70 near dup, 11 engine-maths, 0 exact dups over 20 lines (exit 0).
STATUS: DONE (advisory)
DETAILS:
- newcode.py: git diff base..HEAD plus VEDIC extract.py units (builtin-lite fallback in CI), units.parquet estate index, Grid Engine + bng.mjs reference. Keys use the clean/CONTRACT.md format. Exits 1 only for exact dups over 20 lines.
- Engine-maths finds: distanceKm, initialBearingDeg and destinationPoint copied in pilot-nav.js and pilot-vicinity.js; dist/dest with R=6371008.8 in pilot.js:141,154; tmForward/tmInverse in pilot-goto.js (bng.mjs). These should import the engine or bng.mjs.
- Release as a chess move: furnace/electron and furnace/positron (120 files each) are promoted onto g2/h2 by board.py rule 4 with centrality taken as 0; 24 other folders join the reserve. /tmp/vk/ci/release-board.html.
- UI: /tmp/vk/ci/UI-ADVICE.md lists 10 fixes with screenshots. Top 3: Pilot place card covers 35% of the phone screen on load (pilot.css:23); map labels overlap with no collision check (pilot.js:645); tab names have code prefixes and are cut off on phones (pilot.js:477).
- VEDIC quirk, for the VEDIC owner: Python exact_hash includes the DEDENTs of the block before the unit, so one function can get two exact hashes. newcode.py adds a context-free text hash to cover this.
ACTION REQUESTED: Review, and if you agree, commit tools/explore/ci/*.py and adopt /tmp/vk/ci/workflow.yml as .github/workflows/ci-chess.yml (separate workflow, continue-on-error, report in the job summary).
---
