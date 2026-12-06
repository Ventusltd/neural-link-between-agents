# IG6: fast Drone View deploy, with immutable generations (report)

## Where it is
- Branch `pkg/IG6`, one commit `6a74b2e`, on main `d2988c0` (train 4b). It replaces my earlier `2408a41`. Worktree
  `/tmp/vk/build/wt/IG6`, hand-off record `/tmp/vk/build/IG6/READY`, in the queue for Z1. I have not pushed anything.
- Files: `.github/workflows/explore-code.yml` (changed); new `tools/explore/ci/drone_fast.py`,
  `tools/explore/ci/test_drone_fast.py`, `tools/explore/ci/DRONE-FAST-README.md` (what it changes and how to roll back).
  inject.py, build.py and the Drone View files are not touched.

## What it does
- A new `plan` job finds the last full build whose site is still kept and compares its commit with the pushed one.
  The run is fast only if every file changed since that full build is a Drone View file (`theme/pilot*`,
  `test_pilot_*`, or inject.py where only its Drone View part changed). Comparing against the last full build, and not
  only the previous push, means a change whose full build never ran still gets one.
- The `fast` job downloads that full build's site and replaces only the copy of the repository at the site root and
  `explore-code/pilot/`. Every other Explore Code file stays exactly as the full build made it.
- The full build keeps its steps and still runs for every other change, every night, and for a manual run (the
  default). It is also the fallback: if a fast run fails, the full build runs in the same workflow run.
- Two identities are written down, so nothing claims to be consistent when it is not. `explore-code/estate-build.json`
  holds the commit and time of the full build behind the Explore Code pages. `pilot/build.json` and a
  `<meta name="pilot-estate">` tag hold the Drone View commit, the estate commit, whether they are the same commit, and
  which files differ between them.
- Generations (PROTECT-1, added after the restart): every deploy publishes the Drone View build as a dated folder,
  `explore-code/pilot-<YYYYMMDDHHMM>-<sha7>/`, that is never changed afterwards. Earlier generations are carried over
  from the last deployed site and checked against the digest recorded when each was published. If one is missing or
  changed, the deploy stops. `explore-code/pilot-generations.json` lists them, with live and preview. If
  `tools/explore/theme/pilot-live.json` exists, it decides which generation `pilot/` serves, and new builds are only
  previews. Going live and rolling back are each a one-line pointer commit, and those take the fast path. Without that
  file, the newest build is live, as today. Adding the pointer, the phone-size preview check and the manifest is GV1's
  part.
- The folders sit beside `pilot/`, not under `pilot/v/` as PROTECT-1 says. The page's relative links (`../index.html`,
  section pages, `../../lidar/`) only work one level under explore-code/. If GV1 makes those links work from any depth,
  the folder can move by changing one setting (GEN_PREFIX).

## Measured and proved
- A full deploy today: 17 min 21 s for d60192d (run 47694684904) and 17 min 46 s for ac0be44 (run 47711739419), almost
  all of it the clone and the estate build.
- Locally I could reach neither the artifact download host nor the live site (both refused), so I ran one full build
  here instead: build.py over 103 clones took 458 s, plus inject.py. Against that build:
  - the fast path's `pilot/` was identical to what a full build makes from the same commit;
  - every Explore Code file outside `pilot/` was identical to the base;
  - the root copy matched the pushed tree;
  - the earlier generation was carried over unchanged, and the new generation was identical to the page as built.
  - The fast steps took about 3 s here.
- Tests: `python3 -m pytest -q tools/explore/ci/test_drone_fast.py`: 13 passed. These cover the fast and full
  decisions, the inject.py rule, assembly against the full path, both stamps, a generation that was changed or is
  missing, and the pointer's preview and rollback.
- Expected time on GitHub for a fast run: about 1.5 to 3 minutes (plan job, two artifact downloads of about 85 MB,
  upload, deploy). I have not measured this.

## Not done or not proven
- I have not watched a run yet: Z1 has not pushed it. The first run after the push is a full build by design, because
  the commit changes the workflow and no estate record exists yet. The first fast run is the next Drone View-only push,
  or a manual run with `mode: auto`. To watch it:
  `gh api 'repos/Ventusltd/cosmic/actions/runs?per_page=3' --jq '.workflow_runs[]|[.id,.status,.conclusion,.created_at,.updated_at]|@tsv'`.
- The workflow has not been checked by actionlint, because installing it was refused here. It parses as YAML, and I
  read the job conditions by hand.
- If B10's pilot-gate goes in: add it to `plan`'s needs, and add `needs.pilot-gate.result == 'success'` to the `if:`
  lines of `build` and `deploy`. Both use always(), so without that a red gate would not stop them.
- Each generation adds about 2 MB to the site, and nothing is pruned. Pruning would be an owner decision. If no
  deployed site was kept for 7 days, the generation list starts again and says so in `chain`. Every generation can be
  rebuilt from its commit.
- Roll back: revert the commit; it is fast with no risk. After a revert, `pilot/` is the newest build again and the
  generation folders drop off the site. Their artifacts are kept for 7 days.
