# GV1: protect Drone View the way GridAtlas does (report)

## Where it is
- Branch `pkg/GV1`, one commit `d0703c0`, on top of `pkg/IG6` `6a74b2e` (a fast-forward of it), as the coordinator
  asked. Worktree `/tmp/vk/build/wt/GV1`. Hand-off `/tmp/vk/build/GV1/READY`; queued for Z1 at 23:56Z. Nothing pushed.
- README for Z1 (what changes, how to go live, how to roll back, how to undo the package):
  `tools/explore/ci/DRONE-SEAL-README.md`.
- School map, updated: `SW/school/GA-S19.md`.

## What it does, in plain words
GridAtlas has three things: a shell that never changes, modules each pinned by a SHA-256 fingerprint, and one small
file that says which release is live. Drone View now has the same, built on IG6's generations (one scheme, not two):

1. **Every deploy is a sealed generation.** IG6 already publishes each deploy as `explore-code/pilot-<time>-<sha7>/`.
   GV1 seals it at publish time: `manifest.json` records the SHA-256 of every file, the shell (page plus `pilot.js`,
   `pilot.css`, `gridnav-core.js`, with a shell id), every module in page order, and what changed against the
   generation it was cut from (inherited, changed, added, removed; IG13's boundary manifest when the commit has one).
2. **The page checks itself.** Every core file and module tag carries `integrity="sha256-..."` from the manifest, so
   the browser refuses a file whose bytes differ. A small guard at the top of the page puts a red line on screen
   naming the file and linking the previous generation. Never a silent half-page.
3. **The pointer is the live composition.** `tools/explore/theme/pilot-live.json` names the live generation and the
   one before it, and pins the shell, every module's SHA-256 and the manifest's SHA-256, like GridAtlas's
   `atlas/current.json`. `pilot/` is always a copy of the generation it names. Going live and rolling back are each one
   commit of this file and `pilot-state.md`, made by `drone_seal.py live` / `rollback`, not by hand.
4. **Gate.** The deploy stops if a carried generation has any changed, missing or extra file, if the pointer names a
   generation that does not exist, or if anything differs from what the pointer pins. A pointer is refused unless that
   exact generation passed the phone-size check (Chromium 390x844 with touch, and WebKit; a WebKit waiver has to say who
   and why).
5. **Phone check.** `drone_preview.py` opens a generation's preview link on a phone-size browser and writes the
   record the pointer needs. A new `preview-check` job runs it after every deploy, in Chromium and WebKit, and keeps
   the record (artifact `drone-view-check`). It never fails the deploy.
6. **STATE, audit, rollback workflow**, as in GridAtlas: `pilot-state.md` is generated from the pointer and checked
   by a lint (`state --check`, and a test). `drone_seal.py audit` says what each generation is for: LIVE, ROLLBACK,
   CHECKED or PREVIEW. `.github/workflows/drone-view-rollback.yml` needs you to type ROLL BACK, refuses an unchecked
   or damaged target, commits only the pointer and STATE, and starts the fast deploy.

## Proved
- `python3 -m pytest -q tools/explore/ci/`: 33 passed (IG6's 13, adjusted to sealed pages and full pointers, plus
  the seal tests on the real Drone View page built by inject.py).
- Headless phone browser through `brun.sh GV1` (2 of 3 runs used):
  - `tools/explore/theme/test_pilot_seal_browser.py`: 3 passed in Chromium 390x844 with touch. Each preview starts
    sealed. The live link follows the pointer and rolls back. One changed byte in `pilot-grid.js` is refused on screen
    with the file named and a link to the previous generation, and the module does not run (screenshot
    `/tmp/pilot-seal-shots/refused-chromium.png`). The 3 WebKit cases were skipped (see below).
    Log `/tmp/vk/build/GV1/runs/20261206T234534Z-10916.log`.
  - The local Explore Code build (IG6's full build, 103 clones) with this package's fast path:
    `/tmp/vk/build/GV1/scripts/local_site_proof.py` PASS. The preview check passed. The pointer moved to that
    generation. A second deploy from a newer commit stayed a preview. `pilot/` served the pointer's generation, and
    both were sealed "ok". The gate passed. Log `/tmp/vk/build/GV1/runs/20261206T235431Z-6914.log`.
- `gate.sh A`: PASS.

## Update 00:20Z (push guard)
- The coordinator rebased onto main 7fde555 (IG5). The heads are 554d304 (IG6), 003974e (GV1) and 05bac4e (GV1
  fixes).
- The browser test now skips cleanly when there is no Playwright or no browser. Before, it stopped ci.sh's sweep with
  a collection error.
- The rollback workflow now pushes only with a GitHub App token (CVAA chaining-token). The App's secrets are
  documented, not added. Until the owner sets them up, the workflow hands the checked commit to the push holder as an
  artifact and ends red.
- `ci.sh` with CI_PRIORITY=2 is GREEN on 05bac4e (0 broken), and cvaa is GREEN. Log: `/tmp/vk/build/GV1/ci-05bac4e.log`.

## Not done or not proven
- **WebKit not run here.** The build machine's proxy blocks Playwright's download host. WebKit runs on GitHub, in the
  `preview-check` job and in IG5's workflow. The local WebKit cases skip and say so.
- **Workflows not run.** Neither the `preview-check` job nor the rollback workflow has run on GitHub yet. Both parse
  as YAML. The rollback workflow pushes to main with the workflow token. If branch rules forbid that, it will fail
  loudly.
- **Push order for Z1 (also in READY).** Push IG6 and GV1 together. A hand-written `{"generation": ...}` pointer (IG6's
  step 2) is now refused. Make the pointer with `drone_seal.py live --check` after the first sealed deploy.
- **Unsealed IG6 generations.** Generations IG6 publishes before GV1 lands are unsealed, so they cannot be pointed at.
- **On-demand modules.** They need B14's two-line hunk in `pilot-need.js` (copy `data-integrity` onto the script it
  creates) before the browser checks them.
- **Durability gap.** Generations live in the Pages site, carried from deploy to deploy (IG6), not in git as GridAtlas's
  are. If the chain is lost, a generation is rebuilt from its commit. Closing this means committing the generations.
  That is an owner decision because of their size (about 2 MB each).
- **Shells are not shared.** No shared `releases/<shell-id>/` folder: each generation carries its own shell, identified
  by shell id. This keeps one scheme with IG6.
- **Grid Explorer not covered.** The Grid Explorer half of PROTECT-1 (item 6) is not in this package.
