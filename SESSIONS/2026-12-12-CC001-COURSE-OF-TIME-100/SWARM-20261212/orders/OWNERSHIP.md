# Ownership register (kept by G05; first issue by the coordinator)

Refreshed 17:16Z, 12 December 2026, from `neural.py show` (State) and `git worktree list` / local branches on the build machine (Checkout). State is "active" only when the run record says active; "pending" means queued, not started ("pending (deferred)": record stopped by the coordinator before it started, see orders/RELAY-1620.md); "done" means finished (the finish status in brackets when not done). Local branches only; nothing is pushed; push is disabled in every checkout.

| Agent | State | Repository | Branch or folder | Checkout (actual) | May write | No-touch |
|---|---|---|---|---|---|---|
| G01 | active | GridAtlas (release) | engineering/cc001-cot-release-* (release PR branches) and rehearsal/g01-* (rollback rehearsal), local; merges on GitHub per RELAY-1700 | wt/G01, engineering/cc001-cot-release-202612121650 at dc87c110 | checkpoints/RELEASE.md; executes rebase merges of G03 preview and release PRs, one version at a time, only on all-green exact-head checks (RELAY-1655, RELAY-1700) | no direct push to main; no edit of published files; boundary 2 except the release step moving atlas/current.json and STATE.md |
| G02 | done | none | private lane folder | - | no product file | all product files (read-only) |
| G03 | done (ready) | GridAtlas | engineering/cc001-cot-walking engineering/cc001-cot-walking-2 engineering/cc001-cot-walking-3 g03-* (local; versions to 202612121650, handed to G03b) | - | finished; was sole GridAtlas product writer until handover to G03b | main (no direct push); every published file and generation; .github/workflows/ except the one named pull-request workflow edit (RELAY-1655 point 5); test thresholds; 192 MiB gate |
| G03b | active | GridAtlas | engineering/cc001-cot-walking-* from -4 onward (local; pushed only by the GridAtlas builder per RELAY-1655) | wt/G03, engineering/cc001-cot-walking-4 at ee83d030 | sole GridAtlas product writer (takeover of G03): new derivative modules and new generations, Walking versions four onward | main (no direct push); every published file and generation; .github/workflows/; test thresholds; 192 MiB gate |
| G04 | active | none | private lane folder | - | no product file | all product files (read-only) |
| G05 | active | Neural | this swarm folder | - | orders/OWNERSHIP.md (sole --replace) | everything else here |
| G06 | pending (deferred) | Cosmic | scratch/cc001-cot-drilldown (local, from 4f512ff) | not created | additive files under tools/explore | boundary 3 (published Estate Galaxy, Pipeline, Flow, Wafer; PR 7 not merged) |
| G07 | done | none | private lane folder | - | no product file | all product files (read-only) |
| G08 | active | none | private lane folder | - | no product file | all product files (read-only) |
| G09 | active | none | private lane folder | - | no product file | all product files (read-only) |
| G10 | pending | none | private lane folder | - | no product file | all product files (read-only) |
| W01 | done | none | private lane folder | - | no product file | all product files (read-only) |
| W02 | done | none | private lane folder | - | no product file | all product files (read-only) |
| W03 | done | none | private lane folder | - | no product file | all product files (read-only) |
| W04 | done | none | private lane folder | - | no product file | all product files (read-only) |
| W05 | done | none | private lane folder | - | no product file | all product files (read-only) |
| W06 | done | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W06-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W07 | done (ready) | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W07-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W08 | done | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W08-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W09 | done (ready) | GridAtlas | own detached worktree | wt/W09, (detached) at 26ebdf46 | new files tools/proofs/cc001-cot-W09-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W10 | done | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W10-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| R01 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R02 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R03 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R04 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R05 | done | GridAtlas (tests only) | own detached worktree (WU3, dense-cell limit) | wt/R05, (detached) at 26ebdf46 | new test files named for R05 (per its note) | all existing files; hunks go to G03 |
| R06 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R07 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| R08 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| R09 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| R10 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| E01 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| E02 | done (blocked) | none | private lane folder | - | no product file | all product files (read-only) |
| E03 | done | none | private lane folder | - | no product file | all product files (read-only) |
| E04 | done | none | private lane folder | - | no product file | all product files (read-only) |
| E05 | done | none | private lane folder | - | no product file | all product files (read-only) |
| E06 | done | none | private lane folder | - | no product file | all product files (read-only) |
| E07 | done | none | private lane folder | - | no product file | all product files (read-only) |
| E08 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| E09 | pending (deferred) | none | private lane folder | - | no product file | all product files (read-only) |
| E10 | pending (deferred) | Cosmic | own detached worktree | not created | hunks for G06 only (new files under own ID) | all existing files |
| WU1 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (start anywhere) | wt/WU1, (detached) at 552a14d4 | new failing node tests and hunks for G03, in files named for WU1 | all product code; hunks go to G03 |
| WU2 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (destination anywhere) | wt/WU2, (detached) at 2b72fbef | new failing node tests and hunks for G03, in files named for WU2 | all product code; hunks go to G03 |
| WU4 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (cold start on mobile data) | not created | new failing node tests and hunks for G03, in files named for WU4 | all product code; hunks go to G03 |
| WU5 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (turn guidance) | not created | new failing node tests and hunks for G03, in files named for WU5 | all product code; hunks go to G03 |
| WU6 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (plain screen) | not created | new failing node tests and hunks for G03, in files named for WU6 | all product code; hunks go to G03 |
| WU7 | done (ready) | none | private lane folder (ten-kilometre survey walk) | - | lane folder only (no scope in the orders; per its note) | all product files (read-only) |
| WU8 | done (ready) | none | private lane folder (walking access rules) | - | lane folder only; switchable-rules hunk for G03 (per its note) | all product files (read-only) |
| K01 | active | GridAtlas (audit); CVAA | own detached GridAtlas worktree; CVAA worktree wt/K01-cvaa on local branch k01/* (estate guardian) | wt/K01, (detached) at ee83d030 | checkpoints/GUARDIAN.md, NOTES-K01.md, lane folder; CVAA vaccine records on its local k01/* branch (per its note; CVAA has no other writer); verifies after every merge that no published file changed (RELAY-1700) | all existing files |
| M01 | done | GridAtlas (measurement) | own detached worktree at RN11 ccd2f41 (road data memory) | wt/M01, (detached) at ccd2f41a | new files named for M01 and checkpoint (scope not in the orders) | all existing files |
| M02 | done (ready) | none | private lane folder (memory-bounded loader) | - | new loader under lane folder (per its note) | all product files |
| L01 | active | GridAtlas | engineering/cc001-cot-roads-layer and engineering/cc001-cot-roads-layer-2 (local, not pushed; preview generation on current main per its C0 assignment) | wt/L01, engineering/cc001-cot-roads-layer at 75fb757f | new files only: cc001-cot-roads-layer*, its own new preview generation (atlas/v/202612121715 and successor) on its own branch; checkpoints/ROADS-LAYER.md | all existing files |
| RL1 | active | none | private lane folder (estate rules adviser) | - | checkpoints/RULES-FAST.md and lane folder (per its note) | all product files (read-only) |
| F01 | done | none | private lane folder (deterministic routing over all map data; guidance without GPS) | - | checkpoints/ARCHITECTURE-F01.md, lane folder, hunks for G03 (per its note) | all product files (read-only) |
| WU9 | done (ready) | none | private lane folder (motion sensors between GPS fixes) | - | UPGRADE-WU9.md, node simulations, hunks for G03 (per its note) | all product files (read-only) |
| LB1 | done (ready) | GridAtlas (hunks); satnav-training- (own local clone) | own detached GridAtlas worktree; branch engineering/cc001-cot-library-shelf in a local clone of satnav-training- (per its note) | wt/LB1, (detached) at 4b83d7b5 | new files named for LB1 and tools/satnav/vendor/shelf/ in wt/LB1 as a hunk for G03b; library shelf in satnav-training- (local) | all existing satnav files; GridAtlas product files (hunks go to G03) |
| DS1 | done (ready) | none | private lane folder (professional-use notice and safety wording) | - | checkpoints/DISCLAIMER-DS1.md, tests and a hunk for G03b (per its note) | all product files (read-only) |

## Worktrees and local branches that exist

Shared read-only worktrees: wt/baseline (GridAtlas 55f613f, V9.216.6, detached) and wt/candidate (GridAtlas 26ebdf46, PR 199 head, V9.216.8, detached). Nobody writes there.

| Worktree | Repository | Branch | HEAD |
|---|---|---|---|
| wt/G01 | gridatlas | engineering/cc001-cot-release-202612121650 | dc87c1106018 |
| wt/G03 | gridatlas | engineering/cc001-cot-walking-4 | ee83d03096de |
| wt/K01 | gridatlas | (detached) | ee83d03096de |
| wt/K01-cvaa | cvaa | k01/cc001-vaccines-20261212-b | 650f3ecd9b05 |
| wt/L01 | gridatlas | engineering/cc001-cot-roads-layer | 75fb757fa0c5 |
| wt/L01b | gridatlas | engineering/cc001-cot-roads-layer-2 | 1913656e1a81 |
| wt/LB1 | gridatlas | (detached) | 4b83d7b55244 |
| wt/M01 | gridatlas | (detached) | ccd2f41a1a3b |
| wt/R05 | gridatlas | (detached) | 26ebdf46eb45 |
| wt/W09 | gridatlas | (detached) | 26ebdf46eb45 |
| wt/WU1 | gridatlas | (detached) | 552a14d46530 |
| wt/WU2 | gridatlas | (detached) | 2b72fbefd094 |
| wt/baseline | gridatlas | (detached) | 55f613f3a56f |
| wt/candidate | gridatlas | (detached) | 26ebdf46eb45 |
| compass (main checkout) | compass | main | e200c888acbc |
| cosmic (main checkout) | cosmic | main | 4f512ff62215 |
| cvaa (main checkout) | cvaa | main | e7111eed506e |
| gridatlas (main checkout) | gridatlas | main | 55f613f3a56f |
| kuiper-belt (main checkout) | kuiper-belt | main | e45abbcd7ddc |
| satnav (main checkout) | satnav | main | ea69138ca5d5 |
| star-maker (main checkout) | star-maker | main | 2c477b0cc673 |
| stars (main checkout) | stars | main | 2f9f22892225 |
| testcode (main checkout) | testcode | main | a8a215982b13 |

Local branches other than main: cvaa: k01/cc001-vaccines-20261212 2fa239e; cvaa: k01/cc001-vaccines-20261212-b 650f3ec; gridatlas: engineering/cc001-cot-release-202612121636 7497d4a; gridatlas: engineering/cc001-cot-release-202612121650 dc87c11; gridatlas: engineering/cc001-cot-roads-layer 75fb757; gridatlas: engineering/cc001-cot-roads-layer-2 1913656; gridatlas: engineering/cc001-cot-walking fb28745; gridatlas: engineering/cc001-cot-walking-2 552a14d; gridatlas: engineering/cc001-cot-walking-3 4b83d7b; gridatlas: engineering/cc001-cot-walking-4 ee83d03; gridatlas: g03-v2-pre-main c9d96f1; gridatlas: g03-v3-pre-main defb9d8; gridatlas: g03b-v4-pre-1705 8367224.

## Conflicts

- Local branch g03b-v4-pre-1705 in gridatlas is not in any ownership claim.
- F02 has a run record (active) but no row in the register yet; G05 adds it at the next refresh once its scope is known.

## Notes

- G03b modified existing file tools/proofs/202611222000-vicinity-entry.proof.mjs [commit-M] in wt/G03 (allowed only as integrator; G08 to review).
- G03b modified existing file tools/proofs/202612060240-base-path.proof.mjs [commit-M] in wt/G03 (allowed only as integrator; G08 to review).
- G03b modified existing file tools/proofs/202612062335-sheet-above-dock.proof.mjs [commit-M] in wt/G03 (allowed only as integrator; G08 to review).
- G03b modified existing file tools/twin/replicate-generation.mjs [commit-M] in wt/G03 (allowed only as integrator; G08 to review).
- G03b modified existing file ools/twin/replicate-generation.mjs [M] in wt/G03 (allowed only as integrator; G08 to review).
- GridAtlas: G03b (takeover of G03 since 16:59Z) is the sole product writer and, since orders/RELAY-1655.md, the only agent who may push (branches engineering/cc001-cot-* only). Others write only new files named for their own ID in their own worktrees; hunks go to G03. Any write outside that is listed under Conflicts.
- Scopes for WU7, WU8, K01, M01, M02, L01 and R05 worktree are not written in the orders; the register records them from each agent's own Neural note. Coordinator to confirm.
- Cosmic: G06 (sole product writer) and E10 (hunks only, own worktree). Paths do not overlap by claim.
- Brief items with no owner in the order: 81 82 83 85 86 87 88 90 (coordinator to assign or defer).
