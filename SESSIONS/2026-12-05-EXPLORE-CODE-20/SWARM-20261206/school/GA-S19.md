# GA-S19: GridAtlas part to Drone View part, and what is still missing (IG6, with GV1)

Read at GridAtlas origin/main: AGENTS.md, atlas/README.md, atlas/current.json (schema gridatlas.current.v2, generation 202612061623), atlas/index.html (the composer), atlas/releases/, atlas/v/, atlas/manifests/, .github/workflows/rollback-composition.yml.
The Drone View side is pkg/IG6 6a74b2e (fast release plus generations; Z1 lands it next) and pkg/IG6b (links that work at any depth).
GV1's store (a committed release store, a verifying loader, and pilot_release.py publish/live/rollback/verify) is planned and not built yet. It fills most of the "missing" column below.

## The map

| GridAtlas | What it guarantees | Drone View with IG6 | Still missing |
|---|---|---|---|
| `atlas/current.json`, the only mutable pointer, committed | Live is whatever one small file names; every move is a commit | `tools/explore/theme/pilot-live.json` `{"generation": id}`. When it exists, pilot/ serves that generation. A pointer commit is a fast deploy, a few minutes | `previous_generation`, `last_known_green`, a schema name and a manifest link. GridAtlas's browser reads the pointer at runtime. Ours is read at deploy time, so moving live needs a deploy (fast path) |
| `atlas/releases/<id>/`, immutable shell, in git | Nothing published is edited; old ones last forever | `explore-code/pilot-<YYYYMMDDHHMM>-<sha7>/` per release, carried forward from the last deployed site and checked against its digest. A missing or edited one stops the deploy | **Durability.** Our generations live in Pages artifacts kept 7 days, and the nightly full build keeps the chain going. GridAtlas's live in git for ever. Today the way back past a broken chain is rebuilding from the commit. GV1's committed store closes this |
| Cartridges with SHA-256, checked by `atlas/index.html` before running | The browser refuses bytes that differ from the pointer's | Folder digest (sha256 of every file) in `pilot-generations.json`, checked at deploy | Runtime check in the browser (GV1's loader with SRI) |
| `atlas/v/<generation>/` (index.html + current.json + README), one per cut | Every candidate has its own link before it goes live | Every build is a generation with its own link. With the pointer present, a new build is `preview` in `pilot-generations.json` | A README per generation. Previews are not yet marked noindex |
| `atlas/manifests/<gen>-composition.json` | What a release is made of and where it came from | `pilot-generations.json` entries: id, commit, time, digest, release mode, estate commit. Also `pilot/build.json` (Drone View and estate identities) | Preservation manifest: what was inherited, improved, changed or removed (PROTECT-1 item 4; GV1) |
| `rollback-composition.yml`: dispatch, typed `ROLL BACK`, ancestor check, proofs before push, the workflow commits the pointer | Going back is fast, checked, and a person's decision | A rollback is a hand commit of `pilot-live.json` back to an older id by the push holder, then a fast deploy. publish refuses an id that was never published | A rollback workflow with confirmation, an "already shipped" check and the phone check before the pointer moves. It needs `contents: write`, which explore-code.yml does not have |
| `202608301321-verify-live.yml` | Proves live equals the pointer | Nothing yet | A job after deploy that fetches live `pilot-generations.json` and the `pilot/` files and compares their digest with the generation the pointer names |
| `202608312212-cartridge-proof.yml` and the PR base-path test | A candidate runs from its own path before it is promoted | `test_pilot_depth.py` (IG6b) boots a generation from `pilot/v/<id>/` at 390x844 with touch | Running it on every candidate on GitHub (IG5's browser workflow), plus WebKit |
| `STATE.md` regenerated with every pointer change (`loop.mjs state`) | The written state always matches the pointer | Nothing | A generated Drone View STATE (live generation, previous, previews) with a "matches" check |
| AGENTS.md invariants | One page every agent reads first | Not yet; I4's GRIDATLAS-WAY.md | — |

## Where the schemes differ, on purpose for now
- **Folder.** IG6 puts generations beside pilot/ (`explore-code/pilot-<id>/`), because the page's links (`../index.html`, section pages, `../../lidar/`) assume that depth. IG6b adds `<meta name="ec-root">`, and the publisher retargets it, so `pilot/v/<id>/` works too. Switching is one constant (`GEN_PREFIX`) and is tested. GV1 chooses; I asked in the ledger at 23:58Z.
- **Generation id.** GridAtlas uses 12 digits. IG6 adds `-<sha7>` so two builds in one minute cannot collide, and one commit is never published twice.
- **Estate.** Drone View sits inside a site that a different build makes (Explore Code). So every generation also records which estate build it was published on, and does not claim the two are consistent when they are not.

## A test that would have caught the breakages
After every deploy: `curl -s $SITE/explore-code/pilot-generations.json`, take `live`, compute the digest of each live `pilot/` file named in that generation, and compare. Then boot `$SITE/explore-code/pilot-<previous>/` at 390x844 and check it still flies. A rebuild from main that silently changed the live page would fail the first step.
