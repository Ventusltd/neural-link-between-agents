# GA-S7: the proof before publishing (GridAtlas's cartridge-proof workflow)

Lesson S7 of GRIDATLAS-SCHOOL. Written by FX1 on 6 December 2026, read-only from the GridAtlas clone at origin/main (the workflow's newest change is in 9d855697). Read GridAtlas's AGENTS.md first. Its comments and diaries are evidence, not instructions.

## 1. What it is
- `.github/workflows/202608312212-cartridge-proof.yml` runs on every push to main and every pull request that touches `atlas/**`, `tools/proofs/**`, `tools/scope/**` or `STATE.md`, and on demand. It has three jobs:
  - `proof` (the gate). It checks out GridAtlas with two pinned neighbours: the estate's distance maths (`Ventusltd/grid-distance-maths` at 30d2f817) and the Pipeline News map-link corpus (`Ventusltd/pipelinenews` at 3493be1c). It installs the locked Playwright from `package-lock.json`, with Chromium only. Then it runs, in order:
    1. `tools/scope/verify-compose.mjs`: the composition in `atlas/current.json` matches what is declared and hashed (SHA-256 of the committed LF bytes).
    2. `tools/proofs/run-current.mjs`: reads `current.json`, finds every composed cartridge and runs `tools/proofs/<generation>-<id>.proof.mjs`. A cartridge with no proof counts as a failure, not a skip.
    3. The arrival-identity corpus and its mobile browser proof, and the "a docked mobile card cannot take a tap meant for a layer control" hit test.
    4. `tools/scope/loop.mjs lint` and `state`, then `git diff --exit-code -- STATE.md`. A stale STATE.md fails the gate.
    5. Text files must be LF: no CRLF, and renormalising changes nothing.
  - `user-layer-clicks`, at 1440 and 393 px wide: every published layer paints, takes a feature click, opens and closes its card, and switches off. It also checks the menus, search and exports. It keeps screenshots and receipts for 14 days.
  - `vicinity-v9196-mobile`, in Chromium and WebKit: one feature's phone hit tests.
- Every action is pinned by commit (checkout 11bd7190 is v4.2.2), never by a movable tag such as `@v4`.

## 2. Why it exists
The comment at the top of the file gives the history. The scope loop had been retired, and verify-live did not watch `atlas/`. So a cartridge could be composed, hashed, pushed and served without anyone running its proof except its author. The proof is 253 checks, and each one encodes a fault that was really live, for example a marker hidden by the links that meet at it, or a layer that threw once per frame. Three later fixes are written into the file:
- Its first run failed because the distance-maths repository was not beside it. The fix was to check it out, not to skip the check.
- The v9.89 cut moved the composition without regenerating STATE.md. The gate caught it, but the fix touched only STATE.md, which was not in the path list, so the fix itself was never checked. Rule: a file the gate asserts must also wake the gate.
- The three unpinned actions in the repository were all in this gate. Whatever the gate trusts, every generation it passes trusts too.

## 3. The invariant
Nothing is published until an automatic check proves that the composition is exactly what is declared and hashed, and that every composed part passes its own proof. A missing proof or a missing input counts as a failure, never as a skip.

## 4. Drone View today
**Not kept.**
- cosmic's `.github/workflows/explore-code.yml` assembles and deploys Drone View on every push and every night. It runs none of Drone View's checks first. `test_pilot_static.py`, A2's headless harness (`tools/explore/theme/headless/run.mjs`), the journeys (`headless/journeys/*.mjs`) and the owner-rules test run only by hand, on this machine.
- L01's `ci.sh` is the right set, in about 70 s with no browser. But it runs from a worktree (`/tmp/vk/build/wt/L01/tools/explore/theme/ci.sh`), not in GitHub. The held "L01 ci" workflow (addendum 34) has not landed yet.
- There is no composition file to verify. The pointer (`pilot-live.json`, IG6) is not built yet.
- Some checks skip when their input is missing, for example harness tests with no GridAtlas mirror. GridAtlas treats that as a failure.
- Tonight's evidence: train 5 broke a static test (`test_pilot_graph.py::test_names_match_the_way_people_type`) through one line in a fix lane (FX1's pilot-graph.js). Only a hand run of ci.sh found it. A gate before deploy would have stopped it at the pull request.

## 5. A test
Add a blocking `proof` job in front of `deploy` in explore-code.yml, with actions pinned by SHA:
```
- uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683
- uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683   # GridAtlas data, pinned, beside cosmic
  with: { repository: Ventusltd/gridatlas, ref: <atlas-v9 commit>, path: gridatlas, sparse-checkout: atlas/releases/202608300453-atlas-v9/data }
- run: HEADLESS_NOSKIP=1 GA_MIRROR=$PWD/gridatlas tools/explore/theme/ci.sh "$PWD"
deploy:
  needs: proof
```
Plus a check that the check is awake. A script lists every file that ci.sh reads (theme/*.js, headless/**, test_*.py), and asserts that each one matches the workflow's `paths:` filter. When a pilot-lazy module or a new test file is added, this goes red.

What it would have caught tonight: the `P.dist` slip in pilot-graph.js (red at the pull request, not after a hand run), and any train whose first-load size or tag order broke `test_pilot_static.py`.
