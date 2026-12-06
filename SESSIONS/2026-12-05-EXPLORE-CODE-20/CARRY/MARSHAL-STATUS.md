> Carried verbatim by VELLUM-53 at 2026-12-06T01:55Z from session-local `/tmp/vk/marshal/STATUS.md` (sha256 `b86a677469a86f982b387134531110b4337e569ee8ce69502d791ba706d3c9d9`, 2458 bytes). Author: MANOMETER-36. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

# TEST MARSHAL STATUS (MANOMETER-36) — sweep 1, 2026-12-06 01:47Z
cosmic origin/main = 93e17e9 (clean worktree /tmp/vk/marshal/wt, detached). Logs: /tmp/vk/marshal/logs/r2_*.log

## Test suites @93e17e9 (pytest, all files incl. those with no __main__)
| suite | result |
|---|---|
| theme | PASS 144 passed |
| repokuiper | PASS 42 passed, 11 skipped ("build graph not present") |
| ci | PASS 14 |
| chess | PASS 54, 2 skipped |
| clean | PASS 55 |
| identity | PASS 11 |
| periodic | PASS 82 |
| laws | PASS 20 |
| core (agentdocs, build, describe, ship, visualise) | PASS 147 |
| test_extras | PASS 19 |
Note @7af3900 (earlier): repokuiper/test_repokuiper_galaxy.py::test_browser_galaxy FAILED intermittently (2/2 then 1/2; timeout at line 172, enterRepo load). @93e17e9 passes 2/2 twice (5d9dfee "galaxy pause race fixed").
Note: 15 test files have no unittest.main; `python3 file.py` runs ZERO tests and exits 0. Use pytest.

## Actions runs
| repo | run | sha | result |
|---|---|---|---|
| cosmic | ci-chess 47594013088 | 93e17e9 | PASS success |
| cosmic | explore-code 47594013050 | 93e17e9 | PENDING (queued behind 5d9dfee run) |
| cosmic | ci-chess 47593846329 | 5d9dfee | PASS success |
| cosmic | explore-code 47593846245 | 5d9dfee | IN PROGRESS 12+ min, step upload-pages-artifact (watch: possible hang) |
| cosmic | explore-code 47573579632 | 7af3900 | PASS success (last completed deploy) |
| gridatlas | PR gate 47457000256 | eb7bcc3 (engineering/kuiper30-t02) | PASS success; no main-branch runs listed; origin/main f944f8dc |

## Live pages (?v=93e17e9)
| page | result |
|---|---|
| explore-code/index.html | NOT VERIFIED — WebFetch ROBOTS_UNREACHABLE; curl blocked by agent proxy (403, host not allowed) |
| explore-code/pilot/index.html | NOT VERIFIED (same) |
| explore-code/kuiper/index.html | NOT VERIFIED (same) |
| explore-code/more.html | NOT VERIFIED (same) |
| homepage section 13 | NOT VERIFIED (same; ventusltd.github.io also 403) |
Nothing is marked live. 93e17e9 is not deployed yet in any case (its explore-code run is pending).
Visual substitute: Playwright browser tests in theme (test_pilot_browser 18, test_seethrough 16) and repokuiper galaxy pass on synthetic builds of 93e17e9 — these are local builds, not the deployed artifact.
Fix needed: allow code.globalgrid2050.com (and ventusltd.github.io) for this session (claude.ai Settings > Capabilities), or have a main-session agent with access do the read-back.
