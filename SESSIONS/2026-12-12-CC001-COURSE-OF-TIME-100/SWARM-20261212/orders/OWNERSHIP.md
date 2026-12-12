# Ownership register (kept by G05; first issue by the coordinator)

Refreshed 16:12Z, 12 December 2026, from `neural.py show` (State) and `git worktree list` / local branches on the build machine (Checkout). State is "active" only when the run record says active; "pending" means queued, not started ("pending (deferred)": record stopped by the coordinator before it started, see orders/RELAY-1620.md); "done" means finished (the finish status in brackets when not done). Local branches only; nothing is pushed; push is disabled in every checkout.

| Agent | State | Repository | Branch or folder | Checkout (actual) | May write | No-touch |
|---|---|---|---|---|---|---|
| G01 | done (ready) | none | private lane folder | - | no product file | all product files (read-only) |
| G02 | active | none | private lane folder | - | no product file | all product files (read-only) |
| G03 | active | GridAtlas | engineering/cc001-cot-walking (local, from 26ebdf46; new generation 202612121556, not pushed) | wt/G03, engineering/cc001-cot-walking at 2b72fbef | new derivative modules and a new generation only, if a defect is proven by a failing regression | boundary 2 (current.json, STATE.md, atlas/releases/, existing generation files, .github/workflows/, homepage, 192 MiB gate, test thresholds) |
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
| W06 | active | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W06-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W07 | done (ready) | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W07-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W08 | active | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W08-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W09 | done (ready) | GridAtlas | own detached worktree | wt/W09, (detached) at 26ebdf46 | new files tools/proofs/cc001-cot-W09-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| W10 | done | GridAtlas | own detached worktree | not created | new files tools/proofs/cc001-cot-W10-* and fixtures under own lane folder | all existing files; hunks go to G03 |
| R01 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R02 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R03 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R04 | done | none | private lane folder | - | no product file | all product files (read-only) |
| R05 | done | none | private lane folder | - | no product file | all product files (read-only) |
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
| WU1 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (start anywhere) | wt/WU1, (detached) at 2b72fbef | new failing node tests and hunks for G03, in files named for WU1 | all product code; hunks go to G03 |
| WU2 | done (ready) | GridAtlas (tests only) | own detached worktree or lane folder (destination anywhere) | wt/WU2, (detached) at 2b72fbef | new failing node tests and hunks for G03, in files named for WU2 | all product code; hunks go to G03 |
| WU4 | active | GridAtlas (tests only) | own detached worktree or lane folder (cold start on mobile data) | not created | new failing node tests and hunks for G03, in files named for WU4 | all product code; hunks go to G03 |
| WU5 | active | GridAtlas (tests only) | own detached worktree or lane folder (turn guidance) | not created | new failing node tests and hunks for G03, in files named for WU5 | all product code; hunks go to G03 |
| WU6 | active | GridAtlas (tests only) | own detached worktree or lane folder (plain screen) | not created | new failing node tests and hunks for G03, in files named for WU6 | all product code; hunks go to G03 |

## Worktrees and local branches that exist

Shared read-only worktrees: wt/baseline (GridAtlas 55f613f, V9.216.6, detached) and wt/candidate (GridAtlas 26ebdf46, PR 199 head, V9.216.8, detached). Nobody writes there.

| Worktree | Repository | Branch | HEAD |
|---|---|---|---|
| wt/G03 | gridatlas | engineering/cc001-cot-walking | 2b72fbefd094 |
| wt/K01 | gridatlas | (detached) | 2b72fbefd094 |
| wt/L01 | gridatlas | engineering/cc001-cot-roads-layer | 26ebdf46eb45 |
| wt/M01 | gridatlas | (detached) | ccd2f41a1a3b |
| wt/R05 | gridatlas | (detached) | 26ebdf46eb45 |
| wt/W09 | gridatlas | (detached) | 26ebdf46eb45 |
| wt/WU1 | gridatlas | (detached) | 2b72fbefd094 |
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

Local branches other than main: gridatlas: engineering/cc001-cot-roads-layer 26ebdf4; gridatlas: engineering/cc001-cot-walking 2b72fbe.

## Conflicts

- Worktree wt/K01 (gridatlas, (detached)) is not in any ownership claim.
- Worktree wt/L01 (gridatlas, engineering/cc001-cot-roads-layer) is not in any ownership claim.
- Worktree wt/M01 (gridatlas, (detached)) is not in any ownership claim.
- Worktree wt/R05 (gridatlas, (detached)) is not in any ownership claim.
- WU1 wrote tools/satnav/line/orient16-recovery-safe-g03w04wu1-inherited.test.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU1 wrote tools/satnav/line/orient16-recovery-safe-g03w04wu1.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU1 wrote tools/satnav/regional/cc001-route-provider-segment-wu1.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU1 wrote tools/satnav/regional/cc001-satnav-segment-wu1.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU1 wrote tools/satnav/regional/cc001-walking-pilot-segment-wu1.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU1 wrote tools/satnav/regional/cc001-walking-segment-snap-wu1-inherited.test.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU1 wrote tools/satnav/regional/cc001-walking-segment-snap-wu1.mjs [??] in wt/WU1 outside its claim (new failing node tests and hunks for G03, in files named for WU1); overlaps the repository writer.
- WU2 wrote tools/satnav/line/orient16-recovery-safe-wu2.mjs [??] in wt/WU2 outside its claim (new failing node tests and hunks for G03, in files named for WU2); overlaps the repository writer.
- WU2 wrote tools/satnav/regional/cc001-route-provider-segment-wu2.mjs [??] in wt/WU2 outside its claim (new failing node tests and hunks for G03, in files named for WU2); overlaps the repository writer.
- WU2 wrote tools/satnav/regional/cc001-satnav-segment-wu2.mjs [??] in wt/WU2 outside its claim (new failing node tests and hunks for G03, in files named for WU2); overlaps the repository writer.
- WU2 wrote tools/satnav/regional/cc001-walking-destination-snap-wu2.mjs [??] in wt/WU2 outside its claim (new failing node tests and hunks for G03, in files named for WU2); overlaps the repository writer.
- WU2 wrote tools/satnav/regional/cc001-walking-pilot-segment-wu2.mjs [??] in wt/WU2 outside its claim (new failing node tests and hunks for G03, in files named for WU2); overlaps the repository writer.
- Local branch engineering/cc001-cot-roads-layer in gridatlas is not in any ownership claim.

## Notes

- G03 modified existing file tools/twin/replicate-generation.mjs [commit-M] in wt/G03 (allowed only as integrator; G08 to review).
- GridAtlas has several writers by design: G03 (product files, sole) and W06-W10 (new files under tools/proofs/cc001-cot-<ID>- only, separate worktrees). Path prefixes do not overlap; any write outside them is listed above.
- Cosmic: G06 (sole product writer) and E10 (hunks only, own worktree). Paths do not overlap by claim.
- Brief items with no owner in the order: 81 82 83 85 86 87 88 90 (coordinator to assign or defer).
