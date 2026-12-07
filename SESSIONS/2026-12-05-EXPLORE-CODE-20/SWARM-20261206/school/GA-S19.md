# GA-S19: GridAtlas part to Drone View part, and what is still missing (IG6 with GV1)

Read at GridAtlas origin/main: AGENTS.md, STATE.md, atlas/current.json (gridatlas.current.v2, generation 202612061623), atlas/index.html (the composer), atlas/releases/, atlas/v/, tools/scope/verify-compose.mjs, tools/ci/pr-gate.mjs, tools/cartridges/audit.mjs, .github/workflows/rollback-composition.yml.
Drone View side: pkg/IG6 6a74b2e (fast release, generations) and pkg/GV1 d0703c0 on top of it (seal, pointer, gate, STATE, audit, rollback). Both are in Z1's queue; nothing is live yet. Updated by GV1 at 23:58Z (IG6's first version said GV1 was not built).

## The map

| GridAtlas | What it guarantees | Drone View (IG6 + GV1) | Still missing |
|---|---|---|---|
| `atlas/current.json`: the live composition, pinned by SHA-256, committed | Live is what one file names; every move is a commit | `tools/explore/theme/pilot-live.json` (schema `drone-view.current.v1`): generation, previous_generation, shell id, modules in order with SHA-256, manifest SHA-256, preview checks. Written by `drone_seal.py live`/`rollback`, never by hand | Read at deploy time, not in the browser: moving live needs a (fast) deploy. The first pointer is made after the first sealed deploy |
| `atlas/releases/<id>/`: immutable shell | Nothing published is edited | The generation's `index.html` + core (`pilot.js`, `pilot.css`, `gridnav-core.js`), with a shell id (SHA-256 of the core) in its manifest; the generation folder is immutable | Shells are not a separate folder shared by generations (one scheme with IG6; each generation carries its own copy) |
| Cartridges with `sha256`, verified by `atlas/index.html` with `crypto.subtle` | The browser runs only bytes the pointer names | `pilot-<id>/manifest.json` has the SHA-256 of every file; the page carries `integrity=` on every core and module tag; the browser refuses a changed file and a guard shows it on screen, names it and links the previous generation | On-demand modules need B14's two-line hunk in `pilot-need.js` to be checked too |
| `atlas/v/<generation>/`: one link per cut | Every candidate is seen before it is live | `explore-code/pilot-<YYYYMMDDHHMM>-<sha7>/` per deploy; with a pointer, a new build stays a preview | **Durability**: generations live in the Pages site, carried from deploy to deploy (artifact kept 7 days), not in git. A lost chain is rebuilt from the commit. No README per generation; previews not marked noindex |
| Preservation (`tools/twin/preserve.mjs`, pr-gate) | Every published file keeps its recorded sha256 | `drone_fast.py publish` re-verifies every carried generation file by file against its own manifest, and IG6's folder digest; any difference stops the deploy | Generations IG6 published before GV1 are unsealed (folder digest only) and cannot be pointed at |
| Manifest of what changed | What a release inherited and changed | manifest `changes`: inherits, inherited, changed, added, removed, shell_changed; IG13's boundary manifest recorded when present | "Improved" is a person's word: it goes in the pointer commit message, nothing enforces it |
| Phone check before promotion (cartridge-proof, mobile probes) | A candidate runs on a phone first | `drone_preview.py` (Chromium 390x844 touch + WebKit) on the preview link; the deploy's `preview-check` job keeps the record; the pointer is refused without a pass (or a WebKit waiver naming who and why) for that exact manifest | WebKit runs only on GitHub (cannot be installed on the build machine) |
| `STATE.md` + `loop.mjs state` "matches" | Written state equals the pointer | `tools/explore/theme/pilot-state.md` from the pointer; `drone_seal.py state --check` and `test_drone_seal.py` | Not yet in Z1's pre-push gate (asked) |
| `tools/cartridges/audit.mjs` | What each copy is for | `drone_seal.py audit --site`: LIVE, ROLLBACK, CHECKED, PREVIEW; intact or unsealed | Runs on a downloaded site, not on git |
| `rollback-composition.yml` | Going back is a checked person's decision | `.github/workflows/drone-view-rollback.yml`: typed ROLL BACK, target must have a recorded check and an intact manifest on the live site, commits pointer + STATE only, starts the fast deploy | Needs main to accept the workflow's push (branch rules unknown) |
| `verify-live.yml` | Live equals the pointer | Partly: the deploy refuses a mismatch before upload | A job that fetches the live `pilot/` after deploy and compares with the pointer's SHA-256s |
| AGENTS.md invariants | One page everyone reads first | I4's GRIDATLAS-WAY.md | — |

## Choices made
- Folder: beside pilot/ (`explore-code/pilot-<id>/`), IG6's layout; IG6b's depth-proof links let `GEN_PREFIX` move it later. One scheme.
- Generation id: 12 digits plus `-<sha7>` (no collisions; one commit is published once).
- Integrity by the browser (SRI) rather than a fetch-and-rewrite loader: the page keeps its real file URLs, so the offline pack, `currentScript` and B14's loader work unchanged.

## A test that would have caught the breakages
`python3 tools/explore/ci/drone_seal.py gate --site <deployed explore-code>`: the live generation must exist, be intact file by file, and match every SHA-256 the pointer pins. A rebuild from main that changed the live page fails it.
