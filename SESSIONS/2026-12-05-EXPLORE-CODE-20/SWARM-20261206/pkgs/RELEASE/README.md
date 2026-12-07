# RELEASE package: the CVAA PR 12 re-cut and cosmic's pin move

READY 11:20Z 7 Dec, revised 11:40Z (cvaa #14 and the final pin 86ba655), from lane RELEASE (orders/COORD-INT.md; HANDOVER section 3.I). Machine clock = GitHub clock.

**Final pin: 86ba655a4c441867b6e980e892b0d1f1befa82ea** (cvaa #14, stacked on #13). Apply 0001 then 0002 on pkg/L01 974c8cf, or copy guard-kit/ (the final files).

## 0. cvaa #14: https://github.com/Ventusltd/cvaa/pull/14 (coverage never falls silently; the coordinator asked for this at 11:3xZ)
- Head: 86ba655, which is #13's c9ca48d plus one commit stamped 202612071130 from `date -u` (author time 11:30:27Z).
- What it changes: inoculate.mjs's bounded read of code and text grows from 4 MiB to 16 MiB. That read is behind trillion-loop, unknown-never-zero-in-code and the code half of gesture-gaps-in-milliseconds.
- Why: cosmic carries 6.65 MiB of code and text in 605 files. At 4 MiB the read stopped inside tools/explore/theme/, so about 115 files were never scanned. unknown-never-zero-in-code says so only when it has nothing else to report.
- Measured on cosmic main 25f97a2:
  - 4 MiB: unknown-never-zero-in-code 9, trillion-loop 34 with its D0 truncated line.
  - 16 MiB: unknown-never-zero-in-code 12. The 4 MiB read hid pilot-lightning.js:839, pilot-lines3d.js:89 and pilot-modes.js:147.
  - 16 MiB, trillion-loop: 34, with no D0 truncated line and one more D4.
  - Run time: 81 s against 55 s, and no antibody came near its 5 s cap.
- On 25f97a2 plus the four waiting workflow patches (IG5 7d4e978, V2-QA 0002, ST-5's probe, DATA's site imagery), the 16 MiB findings are those of main, line for line. At 4 MiB the same tree reads 7: two findings hidden, with nothing fixed.
- Proof for the coordinator: with the budget raised, DATA's patch drops nothing.
- Consumers pin a CVAA sha, so nothing changes for them until they move their pin.
- Merge #13 first, then #14, both with merge commits.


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

## 2. Cosmic's pin move: 0001 (pin c9ca48d) and 0002 (pin 86ba655, the final one)

0002, local commit 7a6262f on top of 67fd977:
- pin 86ba655;
- the baseline's comment re-measured with the whole tree read: unknown-never-zero-in-code 12, within its cap; trillion-loop 34. No cap changes.
- trillion-loop's 34 is now also the tripwire: if the read is ever cut again, D0 makes it 35 and the guard goes red.

0002's evidence, each from ci_cvaa.sh's last line:
- main 25f97a2: "cvaa GREEN: pin 86ba655a4c44; 61 vaccines ran, 11 fired, 0 broken findings";
- main plus the four workflow patches: "cvaa GREEN ... 11 fired, 0 broken";
- main plus pkgs/V2-D: "cvaa GREEN ... 10 fired, 0 broken".

Final guard-kit/ SHA-256:
- ci_cvaa.sh: 717b6b305cefd2b6864ea16f7f754988c10d60252a209e8c37e29d93da7c7a62
- ci_cvaa_baseline.tsv: 732316de4c7953bbe14d231cf80035ed32311966e06fc44457b6d5573488f50d

What follows is 0001's original text, at pin c9ca48d:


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
- Install, only after #13 and #14 are merged, with the final files from guard-kit/:
  1. Keep the old two files: `cp /tmp/vk/build/wt/L01/tools/explore/theme/ci_cvaa{.sh,_baseline.tsv} /tmp/vk/build/RELEASE/backup/`.
  2. Copy guard-kit/ci_cvaa.sh and guard-kit/ci_cvaa_baseline.tsv into /tmp/vk/build/wt/L01/tools/explore/theme/. This is the hook's ci.sh, so whoever installs it should be V2-INT as WP01's guard owner, or the coordinator.
  3. Run ci.sh with cvaa once on main, or on the next candidate (CIQ, CI_PRIORITY=2). The last line must read "ci.sh with cvaa: GREEN".
  4. Put the same two files into SW/ops/guard-kit, so the kit and the guard agree.
- Timing:
  - Install between trains, right after a push has been read back, never while a candidate's guard run is going: a new pin can turn a candidate that passed under the old one red.
  - Until then, trial it on any tree with: `CI_CVAA_SHA=86ba655a4c441867b6e980e892b0d1f1befa82ea CI_CVAA_BASELINE=<pkgs/RELEASE/guard-kit/ci_cvaa_baseline.tsv> ci.sh <tree>`. The pin is fetched by its sha from GitHub if the cvaa clone lacks it.
- Way back: restore the two files from pkg/L01 974c8cf (pin 1278b447a7e6, five lines), or from the backup taken in step 1.
- What the new vaccines would stop, so the train knows:
  - drone-no-test-weakened (cap 9) counts a non-tool skip added to an existing test file, a loosened bound, or 5 or more assertion lines dropped. A brand-new test file is exempt, and a commit whose subject names the owner's addendum is not counted.
  - terrain-unknown-never-zero (cap 8) counts any new `P.ground(...) || 0`.
  - card-says-not-live (cap 1) counts a card without "Illustrative public-data model; not live."
  - terrain-unknown-never-zero's lines include pilot-lines3d.js:94 and pilot-pylons.js:211, which are the protected overhead lines (addendum 75). Those two wait for the owner; nobody lowers them by editing those files.
- Superseded: IG4's ee4c78a pin (cosmic pkg/IG4-cvaa 0dccee9). ee4c78a's commits break monotonic-utc-generations, so it can never reach cvaa main.
