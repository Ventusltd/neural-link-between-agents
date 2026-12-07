# CVAA for Drone View: the GridAtlas way and the owner's model, as vaccines (IG4, 7 December 2026)

Order: owner addenda 53, 54, 59 and 61 (orders/GRIDATLAS-SCHOOL.md, orders/VR-1.md). For an agent with no memory of tonight, Claude or ChatGPT.

## What a vaccine is here
CVAA (github.com/Ventusltd/cvaa) runs vaccines on a folder:
- Each vaccine is a Markdown file in `vaccines/`, with five sections (Disease, Symptom, Antibody, Dose, Provenance).
- The antibody is a small JavaScript function. It reads a data-only context of the folder that `inoculate.mjs` builds, and returns findings.
- Antibodies run sandboxed: no file system, no network, five seconds.

Drone View runs CVAA in two places:
- ci.sh's `ci_cvaa.sh`, at one pinned CVAA commit. A vaccine may report up to its count in `ci_cvaa_baseline.tsv`, and a count only falls.
- The deploy workflow, on the built site, before anything is uploaded (`tools/explore/ci/cvaa_site.py`).

## The vaccines (CVAA branch `ig4/drone-view-vaccines`, on fold 1278b44)
| vaccine | guards | reads | tonight |
|---|---|---|---|
| drone-live-equals-pointer | GRIDATLAS-WAY rule 1: pilot/ is byte for byte the generation the pointer names (SHA-256, hashed as drone_fast.py does); the pointer's manifest and module digests match | built site | runs on IG6 sites |
| drone-generations-immutable | rule 2: no published generation edited, deleted or unlisted; files match the generation's own manifest.json (GV1) | built site | runs |
| drone-rollback-is-a-pointer-move | rule 3: a pointer commit changes only pilot-live.json and pilot-state.md; the way back is intact | tree history, site | skips until pilot-live.json exists |
| drone-gate-before-deploy | rule 4: a blocking ci.sh job stands in front of every Pages deploy; no always() without success | workflows | red on main and 4c (3) until IG5-gate plus IG4's hunk |
| drone-no-test-weakened | rule 4: no bound loosened, skip added, assertions dropped or ratchet raised (excused only by "owner addendum N" in the subject) | test history | 10 on 4c (locations to read) |
| drone-pylon-art-preserved | rule 5: pilot-pylons.js present, loaded, lattice() and attach() drawn; no commit removes the tower code net | tree, history | 1 (018159d, in the window) |
| drone-phone-proof-two-engines | rule 6: a workflow runs Drone View in WebKit and Chromium at a phone size | workflows | immune on 4c (IG5's workflow) |
| drone-preview-boots-from-own-link | rule 7: each generation has its page and build.json, and loads nothing from the live copy | built site | runs |
| drone-state-generated | rule 8: pilot-state.md is generated and names the pointer's generation | tree | skips until GV1's pointer |
| preservation-manifest | H1 1: a module removed in a generation's manifest needs an owner's ruling | site manifests | coming (GV1's seal) |
| rule-filter-empties-real-data | H1 2: a drawn count measured on real data does not fall to zero | site drawn.json | coming (counts step) |
| drone-ground-not-black | VR-1: no black ground in measured sheets; a test guards it | tree, site | immune (test_pilot_tiles.py) |
| drone-labels-stay | VR-1: label counts do not fall to zero; no net removal of label code | site, history | immune |
| terrain-unknown-never-zero | TF20 1: a ground or terrain read never falls back to 0 (`?? 0`, `|| 0`, `: 0`) | sources | 7 on 4c (pilot.js PILOT.ground and its callers) |
| card-says-not-live | TF20 2: the cards say "Illustrative public-data model; not live." | tree | 2 on 4c until pkg/TF20 |
| model-provenance-tag | TF20 4: model provenance tags are measured, derived, estimated or procedural | sources | skips (no tags in Drone View yet) |
| dark-view-look-preserved | owner addendum 61: the owner-approved dark view look reference exists, changes only on his ruling, and its guard reads it; each generation's measured look matches | tree, site | red until pkg/IG4-cvaa lands the reference |
| pylon-positions-said-estimated | TF20 5: the pylon LABEL, NOTE and layer title say "estimated positions" | tree | immune on 4c, red on train/5-pre |

GRIDATLAS-WAY rule 9 (unknown is never zero) is C4's `unknown-never-zero-in-code`, already in the fold.

## The owner's dark view look (addendum 61)
`tools/explore/theme/headless/test_dark_view_look.mjs` records the page's own drawing calls on A2's headless harness. There is no browser and it takes about 15 s. It runs in the Grid Highway with imagery refused (the stylised grid), at three poses:
- the page's start, London at 230 m heading 10, which is the owner's screenshot;
- Thorpe Marsh at 294 m;
- Abham at 233 m.

Per look layer it records colours and segment counts (the cyan wire, the horizon line, the orange outline `stroke:255,171,46`, the voltage halos), and every label with its colour and font.

`preserve/dark-view-look.json` is the reference, measured on live cosmic 05bac4e. The test:
- fails when a look layer, a colour or a label goes, or when density leaves 0.75 to 1.33;
- lists added colours, new layers (the pylons) and data-layer changes without failing them.

Results:
- Proven red on a copy with the orange outline recoloured, and on one with the horizon line recoloured.
- Green on live, train/4c-pre, train/5-pre and pkg/ART-1.

## How to run
- All vaccines on a tree: `node inoculate.mjs <tree> --no-write` (from a CVAA checkout at the pin).
- As ci.sh does: `tools/explore/theme/ci_cvaa.sh <tree>`.
- The built site: `python3 tools/explore/ci/cvaa_site.py --cvaa <cvaa clone> --site _site/explore-code`.
- The proofs: `node tools/drone-view.test.mjs` (18 immune on a clean tree and site, each red on its broken copy) and `node tools/selftest.mjs`.

## Packages and hand-offs
- CVAA branch `ig4/drone-view-vaccines`, for the coordinator to merge. Merge it without squashing (or re-pin), because ci.sh pins a commit.
- cosmic branch `pkg/IG4-cvaa` on pkg/L01b, for Z1. It contains:
  - the pin and baseline in ci_cvaa.sh;
  - cvaa_site.py;
  - the look test and its reference.
- Workflow hunks in /tmp/vk/build/IG4/HUNKS:
  - `explore-code.yml.on-IG5-gate.diff`: ci.sh with CVAA in the gate job, and the site check after publish. With it, rules 4 and 6 are immune.
  - `explore-code.yml.on-4c.diff`: the site check only.

## Not vaccines, and why
- TF20 6 (REPD capacity 0 read as not stated): whether a 0 in the data means "not stated" is a fact about the data. C4's vaccine catches the coercion, and TF20's headless test catches the behaviour.
- MapLibre answering exactly 0 before a DEM tile loads: a runtime fact. TF20's walk test holds it.
- TF20 3 (no return nudges): held until the coordinator rules on the word list.
