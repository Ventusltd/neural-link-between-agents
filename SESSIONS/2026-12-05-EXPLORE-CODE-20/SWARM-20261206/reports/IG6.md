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

## Update 01:36Z: live, measured, pointer in place

**What is live.**
- **IG6 and GV1 are on cosmic main:** 7fde555..05bac4e, pushed 00:41:21Z (IG6 554d304, GV1 003974e and 05bac4e).
- **The pointer is on main:** 4ba6e44, pushed 01:32:04Z by the coordinator, which I made and handed over. It holds only
  tools/explore/theme/pilot-live.json and pilot-state.md, and it pins generation 202612070045-05bac4e.

**First run, run 47724064287: a full build, as designed.**
- Push to deployed took 18 min 40 s: plan 20 s ("no last full build to start from"), build 17 min 53 s, deploy 16 s, then the
  preview check 1 min 33 s.
- It published the first sealed generation, 202612070045-05bac4e, which carries train 4b's Drone View files.
- The phone check on the deployed site passed in Chromium (390x844 with touch) and in WebKit.

**Second run, run 47729649809: the first fast run.** This is the pointer commit.
- Push to deployed took 59 s: plan 7 s, fast 26 s, deploy 16 s. A full build took 18 min 40 s. Then the preview check took 1 min 23 s.
- The gate passed, and the log said: "generation 202612070132-4ba6e44 published; live 202612070045-05bac4e (preview
  202612070132-4ba6e44); 2 generations; chain continued". That is exactly what my local dry run predicted.

**Read back from the live site (WebFetch):**
- `pilot-generations.json`: live 202612070045-05bac4e, live_decided_by tools/explore/theme/pilot-live.json, preview
  202612070132-4ba6e44. The first generation's digest is unchanged (3c1b20c7...).
- `pilot/index.html` meta tags: pilot-generation 202612070045-05bac4e, pilot-build and pilot-estate 05bac4e.
- `estate-build.json`: 05bac4e, built 00:45:08Z, run 47724064287, cut 00:54:32.
- The generation's manifest: shell 8dd0c581b38fc0d7, 53 modules, and it is the first sealed generation.
- The phone check of the preview generation passed in Chromium and in WebKit (job 146336150083).

**How I got the pointer's check record and manifest digest.** This sandbox's proxy refuses the artifact host and the live
site, so I could not download either directly.
- I rebuilt the generation locally from 05bac4e, using the run's PILOT_BUILT_UTC (from the log), its run id, and the
  estate cut (read back).
- The rebuild's folder digest equals the live digest 3c1b20c7..., and that digest covers every file, manifest.json
  included. So the local copy is byte for byte the published one, and manifest_sha256 126dd387... is the live manifest's.
- The check record was copied from the GitHub job log ("chromium_mobile: pass", "webkit: pass") and says that it was.
- As extra evidence, drone_preview's Chromium check on the identical local copy also passed (seal ok, manifest 126dd387).

**126dd387 against 3c1b20c7 is not a mismatch.** 126dd387 is the SHA-256 of the generation's manifest.json, which is what
the pointer pins. 3c1b20c7 is IG6's folder digest over every file's path and SHA-256, which is what pilot-generations.json
records. They are two different measures, and both match the live site.

**Other work this session.**
- school/GA-S19.md is written with GV1.
- pkg/IG6b (links that work at any folder depth, test_pilot_depth.py passed in Chromium) is ON HOLD, because GV1 kept the
  layout with generations beside pilot/.

**Next.**
- 4c will publish as a preview generation. Taking it live is the same two-file pointer commit, and it takes the fast
  path, so about a minute.
- Roll back the pointer: revert 4ba6e44, or run drone_seal.py rollback.

## Update 02:15Z
**4c's deploy.** Run 47731214870 was a full build by design: 37 files outside the Drone View pattern changed, for example
LICENSE-MANIFEST.md, art1_bench.py and headless/*. Push to deployed took 19 min 17 s.
- The pointer gate held through the full build: 4c became preview generation 202612070149-a3a7650, and live stayed
  202612070045-05bac4e.
- The phone check of the preview passed in Chromium and in WebKit.

**pkg/IG6-log 90c4812, queued.** The preview-check job now also prints its check record and the generation's manifest
into the log, byte for byte (base64 with SHA-256). The new script pointer_from_log.py turns those lines into what
`drone_seal.py live` needs (4 tests passed). The next pointer can then be made from the job log alone, with no local
rebuild. WebFetch read-back is now refused here, because a permission prompt went unanswered.

**SHELL-1.** Done in the same session; see reports/SHELL-1.md and school/SHELL-1-DESIGN.md.
