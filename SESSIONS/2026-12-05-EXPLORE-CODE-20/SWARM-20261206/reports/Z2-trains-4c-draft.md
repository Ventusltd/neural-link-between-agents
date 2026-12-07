# Train 4c (push 7): the pylons, the sharp ground, a lighter first load. First train through the pointer (preview, then a pointer move)

Push holder: WP01, held by Z2 (takeover from Z1). Product repo: Ventusltd/cosmic, branch main. A fast-forward from main.
Assembled by I3 on train/4c-pre. Order: owner's 23:17 recording (blurred ground, flat lines, no pylons), owner addendum 50
(pylons back), coordinator 00:3xZ: 4c goes out as a preview generation, and going live is a pointer move (owner addendum 60:
"publish a designed frozen version in max 3-4 hours").

## What it is
- B14 (pkg/B14 306c8ea + apply_hot): comments are kept out of what is served; modules first needed later load when needed
  (pilot-need.js). The first-load limit is back to 1,200,000 bytes (measured on the tree: 1,096,631; pylons 48,938 loaded
  when needed).
- A2 (pkg/A2 3c1c02c): the headless harness is in the tree (test files only), with B14's late-scripts hunk, so ci.sh proves
  B14 and N4 from the tree.
- B06-recut b30258e: the satellite ground is sharp near the surface (z16 to z18), a z13 cover follows the camera, and the
  arrival tiles come first.
- A6 (pkg/A6 cc5b3b2, six commits squashed): the wire to the horizon draws from memory at rest; the seam is checked where
  B06's cover ends.
- N4-recut f71b3dc: lattice pylons along every mapped overhead line, with conductors, loaded when first needed (below
  5,000 m). Positions are said to be estimated wherever a person reads them (label, note, layer title, line card).
- Test fixes: test_no_tower_coarse turns the pylons off and prints its count; H28 counts an assignment only;
  test_pilot_pylons.py arrives at 316 m when N3 is in the tree; test_pylons.mjs's last line is counted; B06's and N4's
  browser tests wait on conditions (CVAA browser-tests-wait-on-condition 489 -> 470, baseline 472).
- ART-1: HEAD_ART1

## Inherited, improved, changed, removed (preservation rule; GRIDATLAS-WAY rule 1)
- Inherited unchanged: everything in Drone View 4 + 4b (132 and 66 kV at every height, the inspection pose, Next and
  Previous, Find by name, Back, MORE > About).
- Improved: the ground near the surface and to the horizon; the first load is lighter.
- Restored: the lattice pylons that commit 018159d emptied on 6 December (STATUS section 9). They now stand only at mapped
  points of overhead lines, and they are labelled as estimated.
- Changed: modules first needed later now load on demand (pilot-need.js), not on the first load.
- Removed: nothing visible.
- Original visual experience: compared with the September and October art at matched poses on ART-1's sheet (see
  Evidence). Until that comparison has a measure, it is a human look, not an automatic pass.

## Base and head
- Base: BASE_SHA (main before this push).
- Head: HEAD_SHA, branch train/4c-pre. No workflow file is changed (zero diff under .github against main). sw.js is not
  changed.

## Gate (on the head)
GATE_LINES

## Evidence
- Verifies: T06 (/tmp/vk/build/T06/READY, 4c section: 39fcfe3; find by name 3.2 s against 20 s live; red: no lattice at
  2 km or 500 m, which ART-1 answers); TF3 (/tmp/vk/build/TF3/TF3.md section 2: pylons green at five spots; two small card
  reds for the next slice); TF1 (/tmp/vk/build/TF1/out/verify-4c-9e4791e.md).
- Picture sheets: T06 /tmp/vk/build/T06/4c/sheet-{thorpe,abham,cleve}.png; ART-1 matched poses ART1_SHEET.
- Seal (GV1) on 4c, emulated locally (drone_fast assemble, stamp and publish, then drone_seal verify): "2 generation(s),
  intact". Chromium preview check of the sealed local generation: LOCAL_PREVIEW.
- Ground: not judgeable in the sandbox (satellite and terrain hosts refused). The preview link on a phone is the check.
- WebKit: only on GitHub (the preview-check job and IG5's workflow); not installable on the build machine.

## Way back
- While 4c is a preview: nothing to undo. Live stays on the pointer's generation.
- Once the pointer moves to 4c: `python3 tools/explore/ci/drone_seal.py rollback && python3 tools/explore/ci/drone_seal.py
  state --write`, then commit pilot-live.json and pilot-state.md alone and push as the holder (fast path, minutes). The
  pointer goes back to the 4b generation PREV_GEN.
- The code itself: one revert commit that makes the tree equal BASE_SHA, pushed as a fast-forward by the holder.
  Rehearsed on scratch/z2-rollback-4c (tree back to 7fde555, 309723a): "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)".

## Read-back markers
- The preview at https://code.globalgrid2050.com/explore-code/pilot-GEN/ serves pilot-pylons.js and pilot-need.js (absent in 4b).
- pilot-generations.json lists GEN as preview while the pointer names PREV_GEN; pilot/build.json names PREV_SHA until the
  pointer moves.

## Honesty
An illustrative network model from public data; not live; not for engineering studies. Pylon positions are estimated from
mapped line points, not surveyed. The owner's phone is the real check.
