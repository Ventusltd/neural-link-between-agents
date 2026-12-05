# CI advice (GAUNTLET-17, CI/CD chess tester; condensed by KEEPSAKE-08)

Originals were session-local and are lost when the session ends:
- `/tmp/vk/ci/UI-ADVICE.md`: 6,709 bytes, sha256 `2ad3e3eddd460d4d5776e3e7f63ece562ec3405df79a3e36b0651b4f8561902b`.
- `ci-newcode.md`: sha256 `bc7def00490438303ad104f8fe59390db5323a44292489538c70ac97c8162261`.
- `ci-chess.md`.
- `workflow.yml`: sha256 `46de26c91d52ec65a4d4b7e4b34a604b406e57f89e41a506f598ccdf91cb164b`.
- Screenshots in /tmp/vk/ci/shots/.

## What is durable now
- cosmic a3b0a06 committed the following (Actions run 47571559273: ci-chess success at a3b0a06):
  - `tools/explore/ci/newcode.py`
  - `chess_gate.py`
  - `ui_shots.py`
  - `test_ci.py` (14 tests)
  - `.github/workflows/ci-chess.yml` (advisory, continue-on-error, report in the job summary)
- `.github/workflows/ci-chess.yml` had further UNCOMMITTED edits in the cosmic working tree at 21:30Z.

## Gate results at 66c5910 (base 68a1721)
- chess_gate:
  - perft 1..3 = 20 / 400 / 8902: PASS.
  - Board deterministic, sha256 d0fa2947b88f: PASS.
  - 5 seeded games replayed identically: PASS.
  - Page renders: PASS.
- newcode:
  - 362 code files and 2,732 new or changed functions.
  - 2,524 unique, 127 exact duplicates, 70 near duplicates, 11 engine-maths.
  - 0 exact duplicates over 20 lines, so exit 0.
  - The engine-maths copies were geodesy in pilot-nav and pilot-vicinity and BNG tmForward/tmInverse in pilot-goto. The geodesy part was addressed by PILOT.estate in a3b0a06.

## UI advice, top 10
Measured with Playwright Chromium at 390x844 touch and 1366x768.

1. On phones the place card covered 35 % of the first screen. It now starts collapsed (a3b0a06).
2. Map labels overlap. Reuse pilot-grid's occupancy boxes and cap labels at about 12.
3. Tab names had code prefixes and were cut off. They are now plain names (a3b0a06). A right-edge fade is still open.
4. "Go to" appears twice, and two different things are both called "Map". Keep one entry, and rename the second "Pick on map".
5. The card prints 40-hex keys in 10 px text, and its file links are under 44 px. Show repo@short path:line, and use 12 px text and 44 px taps.
6. The footer credit is truncated and repeats OSM. Merge the credits and make the expander 44 px tall.
7. to 10. Smaller chess and Pilot polish. See the original if it still exists; otherwise re-run `python3 tools/explore/ci/ui_shots.py`.

## Proposed release gate (ChatGPT advisor round 2, issue #133 comment 7445415121, section 5)
- Run a separate parallel acceptance job on the same artifact and exact head, with an 8-minute budget and a 10-minute hard timeout.
- It covers unit and schema tests, Chromium and WebKit at 390x844, bounded live-source probes, and payload and frame budgets.
- If the network is unavailable the result is BLOCKED, never PASS.
- Acceptance stays a separate human decision.
- Status: NOT adopted yet.
