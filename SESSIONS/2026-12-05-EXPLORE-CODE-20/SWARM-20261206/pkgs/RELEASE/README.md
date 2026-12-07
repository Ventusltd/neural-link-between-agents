# RELEASE package: the CVAA PR 12 re-cut and cosmic's pin move

READY 11:20Z 7 Dec, from lane RELEASE (orders/COORD-INT.md; HANDOVER section 3.I). Machine clock = GitHub clock.

There are two parts.
- Part 1 is the re-cut in Ventusltd/cvaa, which is open now as a PR. The coordinator merges it.
- Part 2 is the matching pin change for cosmic's guard (ci_cvaa.sh and its baseline). It is a package, not pushed.

RELEASE pushed only the cvaa branch `release/pr12-recut` and opened the PR.

## 1. cvaa #13: https://github.com/Ventusltd/cvaa/pull/13

- Head: c9ca48dbec16e5e3f0a3492ca86f084b16402e74, on main e6d0678. It is one commit, with the subject stamp 202612071111 taken from `date -u` at commit time (author time 11:11:47Z). The commit is signed.
- Content:
  - #12's 22 files (ig4/drone-view-vaccines, ee4c78a). Each blob equals its ee4c78a blob, and the 86 vaccine files match the 86 lock entries.
  - cvaa.json: two historical generation corrections, for ece1a27 (recorded 202612062121, corrected 202612062138) and 1e9dd7a (recorded 202612062133, corrected 202612062151). Both commits were folded into main by #11, and they made main fail its own monotonic-utc-generations check. The antibody checks each correction against the Git author time; nothing is waived.
- Local check (`node inoculate.mjs . --no-write` in the cvaa tree): monotonic-utc-generations is immune. Three findings remain, all trillion-loop D5 on diary/20261129-satnav-gridatlas-full-teleprint-review.md lines 9, 44 and 45.
- The cvaa selftest job will still be red, for two reasons that are also red on main e6d0678 (job 146289832477):
  1. the three D5 diary lines;
  2. 202608301447-selftest.yml expects exactly 5 rules not evaluated. Main has had 20 since dc04524, and this PR makes it 38.
- Decisions for the coordinator:
  1. Merge #13 with a merge commit, not squash or rebase. Cosmic's pin is c9ca48d itself.
  2. Close #12, which this supersedes.
  3. For the diary lines, choose: reword the dated diary, add a dated ratchet in cvaa.json "allow", or leave it red.
  4. Update the selftest workflow's expected list of not-evaluated rules (a workflow file, the coordinator's to push).

## 2. Cosmic's pin move: 0001-Drone-View-CI-RELEASE-CVAA-pin-1278b44-c9ca48d-cvaa-.patch

- The patch is on cosmic pkg/L01 974c8cf, which is the guard as installed at /tmp/vk/build/wt/L01 and copied in SW/ops/guard-kit. It is local commit 67fd977 on branch pkg/RELEASE-cvaa-pin in /tmp/vk/build/RELEASE/cosmic. It applies with `git apply --check` on pkg/L01.
- It changes two files:
  - tools/explore/theme/ci_cvaa.sh: the default pin moves from 1278b447a7e6 to c9ca48dbec16.
  - tools/explore/theme/ci_cvaa_baseline.tsv: six new lines, measured with ci_cvaa.sh at the new pin on cosmic main 25f97a2: drone-gate-before-deploy 3, drone-no-test-weakened 9, drone-pylon-art-preserved 1, terrain-unknown-never-zero 8, card-says-not-live 1, dark-view-look-preserved 2. The five old lines are unchanged.
- guard-kit/ci_cvaa.sh and guard-kit/ci_cvaa_baseline.tsv hold the two resulting files, ready to copy. SHA-256:
  - ci_cvaa.sh: 80e05bac668b59b9561c545a84cbe95832d3d5bd61fe454d0c042f163c99e107
  - ci_cvaa_baseline.tsv: cf4165c8caff072493724087db0ba3dab571a1fff0083a0c6e5ffe3a48a587ae
- Evidence, each from ci_cvaa.sh's own last line:
  - Main 25f97a2 at the new pin with the new baseline: "cvaa GREEN: pin c9ca48dbec16; 61 vaccines ran, 11 fired, 0 broken findings, 11 vaccines within the baseline, 24 not evaluated (never counted as a pass); 48 s".
  - Main 25f97a2 plus pkgs/V2-D 0001 and 0002 (applied with git am): "cvaa GREEN: pin c9ca48dbec16; 61 vaccines ran, 10 fired, 0 broken findings". It prints LOWER for dark-view-look-preserved (now 0) and unknown-never-zero-in-code (now 8).
  - Main 25f97a2 at the new pin with the OLD baseline: "cvaa RED ... 24 broken findings". The pin and the baseline must move together, in one step, or not at all.
- Install, only after #13 is merged:
  1. Keep the old two files: `cp /tmp/vk/build/wt/L01/tools/explore/theme/ci_cvaa{.sh,_baseline.tsv} /tmp/vk/build/RELEASE/backup/`.
  2. Copy guard-kit/ci_cvaa.sh and guard-kit/ci_cvaa_baseline.tsv into /tmp/vk/build/wt/L01/tools/explore/theme/. This is the hook's ci.sh, so whoever installs it should be V2-INT as WP01's guard owner, or the coordinator.
  3. Run ci.sh with cvaa once on main, or on the next candidate (CIQ, CI_PRIORITY=2). The last line must read "ci.sh with cvaa: GREEN".
  4. Put the same two files into SW/ops/guard-kit, so the kit and the guard agree.
- Timing:
  - Install between trains, right after a push has been read back, never while a candidate's guard run is going: a new pin can turn a candidate that passed under the old one red.
  - Until then, trial it on any tree with: `CI_CVAA_SHA=c9ca48dbec16e5e3f0a3492ca86f084b16402e74 CI_CVAA_BASELINE=<pkgs/RELEASE/guard-kit/ci_cvaa_baseline.tsv> ci.sh <tree>`. The pin is fetched by its sha from GitHub if the cvaa clone lacks it.
- Way back: restore the two files from pkg/L01 974c8cf (pin 1278b447a7e6, five lines), or from the backup taken in step 1.
- What the new vaccines would stop, so the train knows:
  - drone-no-test-weakened (cap 9) counts a non-tool skip added to an existing test file, a loosened bound, or 5 or more assertion lines dropped. A brand-new test file is exempt, and a commit whose subject names the owner's addendum is not counted.
  - terrain-unknown-never-zero (cap 8) counts any new `P.ground(...) || 0`.
  - card-says-not-live (cap 1) counts a card without "Illustrative public-data model; not live."
  - terrain-unknown-never-zero's lines include pilot-lines3d.js:94 and pilot-pylons.js:211, which are the protected overhead lines (addendum 75). Those two wait for the owner; nobody lowers them by editing those files.
- Superseded: IG4's ee4c78a pin (cosmic pkg/IG4-cvaa 0dccee9). ee4c78a's commits break monotonic-utc-generations, so it can never reach cvaa main.
