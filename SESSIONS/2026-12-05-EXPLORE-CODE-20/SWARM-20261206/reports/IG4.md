# IG4 report: the automatic re-test, lesson S6, and CVAA for Drone View (7 December 2026, about 01:45Z)

Lane IG4 (Opus), orders INTEGRATE-18 (IG4), GRIDATLAS-SCHOOL (S6, CVAA workflow), VR-1, and the coordinator's relays (owner addenda 53, 54, 59, 61). Nothing was pushed. No branch was moved except my own new ones. No conflict was resolved for another lane.

## 1. retest.py: the automatic re-test (INTEGRATE-18 IG4)
`/tmp/vk/build/bin/retest.py`, standard library only, nice 10. For each READY package (branch and named hunks; overrides in `IG4/packages.json`; scope in `IG4/scope.json`) it works in a throwaway detached worktree of the candidate head:
- It merges the branch with `git -c rerere.enabled=false merge --no-ff`, then applies the hunks (git apply, then -3).
- It records clean or conflict. Two kinds of package count as in-head: one already in the head, and one landed by squash (at least 80% of its added lines already in the head).
- Only a clean result runs L01's ci.sh. It runs at priority 3 on L01b's queue, waiting up to 3 h; a run that could not run is not cached.
- It writes an `IG4-RETEST` block back into the READY. The block holds the package commit, candidate parent, integration commit, `merges clean on <head sha>: yes` (the line C1's vaccine looks for), the ci.sh summary line and broken checks new against the head, the dependencies found (branches carried that the head lacks, and lanes named in the READY), the status and the time. A branch with no READY gets the block in `IG4/blocks/<ID>.md`.

After the round:
- It writes `IG4/RETEST.md`.
- Conflicts go to the owning lane's record (`neural.py note <ID>`), deduplicated. A wrong one is withdrawn by a follow-up note.
- The clean-green list goes to I3's record.
- It regenerates IG3's board (coordinator's step; log line "board rc 0: IG3 board: 65 packages ...").

`--watch` runs a round whenever the head or a package moves, stops a round when the head moves before a ci.sh run, and restarts itself when the script changes. `--forecast` runs one `ci.sh --trial` of all clean-green branches.

Runs:
- Merge rounds on train/5-pre (22:44Z to 23:37Z). Conflicts went to the owners; the old-train READYs found landed went in-head.
- Head ci.sh: 8b459f5 "ci.sh RED: 7 broken, 15 expected, 1 not run; 471.8 s", d5377e0 "ci.sh RED: 6 broken, 15 expected, 1 not run; 521.3 s".
- Under VR-1 (00:50Z) the scope narrowed to train/4c-pre with pkg/ART-1, pkg/ENGINE-1, LiDAR and walk work:
  - ART-1 merges clean.
  - ENGINE-1 merges clean and carries ART-1 (a dependency found).
  - TF4 conflicts on 4c: it was cut on train 5 and carries about 25 train-5 packages. Noted to TF4.
  - GE1 has no cosmic package: its walk build is in globalgrid2050.
  - LIDAR-1 has no READY or branch.

No package ci.sh result came back tonight:
- The coordinator stopped my train/5-pre run, because the lock was jammed.
- Since then the queue has been ten or more priority-3 tickets behind I3's priority-2 runs, and the 4c head keeps moving.

So I3 has had no clean-green list from me yet. The loop runs detached (pid in `pgrep -f "retest.py --watch"`) until 05:30Z or until `/tmp/vk/build/IG4/STOP` exists. It will likely stop when this session ends. To restart: `cd /tmp/vk/build/IG4 && setsid nohup nice -n 10 python3 /tmp/vk/build/bin/retest.py --watch --forecast --until 05:30 > watch.out 2>&1 &`.

## 2. Lesson S6 (GRIDATLAS-SCHOOL)
SW/school/GA-S6.md, 695 words, committed with neural.py put (eda7445). It covers GridAtlas's 202608301321-verify-live.yml (live-bytes after every push, one alarm issue) and docs/OPERATIONS.md.
- Invariant: after every change to main, a check that can fail proves the public site serves exactly the committed bytes of the generation the pointer names.
- Drone View: not kept. push2proof says it never proves what the host serves, and the nightly rebuild can change live unseen.
- Test: a live-bytes job for explore-code/pilot/, with a one-byte drill.

## 3. CVAA for Drone View (owner addenda 54, 59, 61)
- **CVAA package**, for the coordinator to merge: branch `ig4/drone-view-vaccines` in /home/claude/src/cvaa, b12017a and ee4c78a on the fold 1278b44. Merge without squashing, or re-pin.
  - 18 vaccines: GRIDATLAS-WAY rules 1 to 8, H1's preservation-manifest and rule-filter-empties-real-data, the model kept (ground not black, labels stay), TF20's terrain-unknown-never-zero, card-says-not-live, model-provenance-tag and pylon-positions-said-estimated, and dark-view-look-preserved.
  - Rule 9 is C4's unknown-never-zero-in-code, already in the fold.
  - inoculate.mjs gains bounded data-only context: ctx.droneView, which hashes generations exactly as drone_fast.py does and reads GV1's manifests, the pointer, history and the look reference; and ctx.modelLines.
  - Proofs: `node tools/drone-view.test.mjs` gives "all 18 immune on the clean fixture and red on their broken copy". `tools/selftest.mjs` gives "all antibodies fire on disease and stay silent on health". On a real generation built by IG6's publish from train/5-pre files, the digest agrees with drone_fast.py, and one byte turns both site vaccines red.
- **cosmic package**, for Z1: `pkg/IG4-cvaa` 0dccee9, which is pkg/L01b 974c8cf plus one commit. It merges clean onto train/4c-pre a3a7650.
  - ci_cvaa.sh pins ee4c78a, with six baseline lines measured on 4c 6405368. Result: "cvaa GREEN ... 0 broken findings" on 4c, with and without this package's files.
  - `tools/explore/ci/cvaa_site.py` checks the site before upload: GREEN on the real site, RED on one byte.
  - The owner's look: `headless/test_dark_view_look.mjs` and `preserve/dark-view-look.json`. It is the Grid Highway with imagery refused, at the page's start (the owner's screenshot pose), Thorpe Marsh and Abham. It records look-layer colours and segment counts, and labels. The reference was measured on live 05bac4e.
    - "15 checks passed" on live, 4c, train 5 and ART-1. The pylons are listed as a new layer.
    - Red on a copy with the orange outline recoloured ("darkfx colours changed: gone stroke:255,171,46"), and on one with the horizon line recoloured.
    - ci.sh runs it with the other headless files.
  - Workflow hunks in /tmp/vk/build/IG4/HUNKS:
    - `explore-code.yml.on-IG5-gate.diff` (apply --check clean on 19e15f2): ci.sh with CVAA in IG5's gate job, which ran only pilot_gate.sh, plus cvaa_site.py after each publish. With it, drone-gate-before-deploy and drone-phone-proof-two-engines are immune.
    - `explore-code.yml.on-4c.diff` (clean on a3a7650): the site check only.
- Notes for future agents: SW/school/CVAA-DRONE-VIEW.md (neural 0ea7133). TF20 was answered by message. Its proposal 6 and the MapLibre DEM point are not vaccines (a data fact, a runtime fact); proposal 3 is held for the coordinator's word list.

## Findings
1. Drone View deploys with no ci.sh job in front of the Pages deploy (explore-code.yml on main and 4c). vaccine filed: drone-gate-before-deploy (cvaa b12017a)
2. PILOT.ground returns 0 for unknown ground (pilot.js:191), and six callers fall back to 0 (4c). vaccine filed: terrain-unknown-never-zero (cvaa ee4c78a)
3. train/5-pre 42d85f6 lacks the pylons' "estimated positions" words (06ccdf2), so a train-5 release would undo 4c's labels. vaccine filed: pylon-positions-said-estimated (cvaa ee4c78a)
4. The owner's dark view look had no guard. vaccine filed: dark-view-look-preserved (cvaa ee4c78a)
5. The cards lack "not live" on 4c and train 5 (TF20's finding). vaccine filed: card-says-not-live (cvaa ee4c78a)
6. Ten weakened-test locations in 4c's last 150 test commits, for example 8f0201b, where test_pilot_height_page.mjs raises a bound from 0.01 to 0.15, and e2fab92, where test_pilot_pylons.py loses 45 assertion lines. vaccine filed: drone-no-test-weakened (cvaa b12017a)
7. Correction: browser-tests-wait-on-condition (489 against 472 on 4c) is C3's fold vaccine (cvaa#6), not IG4's. not a vaccine: a correction of the record

## Open
- The coordinator merges the CVAA branch and pushes it to GitHub. The workflow hunks clone it from GitHub, so they need the commit there first.
- Z1 lands pkg/IG4-cvaa and the pin together. Then lower dark-view-look-preserved to 0 in the baseline.
- On GitHub the look test needs a GridAtlas checkout, or it skips, and a skip fails under HEADLESS_NOSKIP. ART-1's gate has the same need.
- No package ci.sh result came back tonight: section 1 gives the queue state.
