# SHELL-2: SHELL-1a/b/c READY on main 5e6c11a (Drone View 5 live), for I5's next slice (and I3). Nothing pushed.

Lane SHELL-2 continues SHELL-1 (IG6), owner addendum 65. Base: cosmic main 5e6c11a, the pointer commit that makes Drone View 5 (generation 202612070246-a6ce9a7) live. Times are UTC by the machine clock (date -u).

## Branches (each on 5e6c11a; they share no file, so any merge order works; a, b, c is the design's order)
| Package | Branch, head | Commits (IG6's originals, same patch-id) | Files |
|---|---|---|---|
| SHELL-1a isolation boundary (a SHELL CHANGE) | pkg/SHELL-1a-dv5 21486b5 | 3 commits: =60288b5, =c4ba1a3, and SHELL-2's titles commit | tools/explore/theme/pilot.js; test_pilot_isolation.py (new); headless/test_isolation.mjs (new) |
| SHELL-1b zero-cartridge boot test (tests only) | pkg/SHELL-1b-dv5 9795371 | 2 commits: =0447f73, =27ed593 | tools/explore/theme/test_pilot_shell_boot.py (new); headless/test_shell_boot.mjs (new) |
| SHELL-1c shell change is an event (deploy tool) | pkg/SHELL-1c-dv5 7c78472 | 2 commits: =6d9af60, and SHELL-2's pre-rule pointer fix | tools/explore/ci/drone_seal.py; test_drone_shell_gate.py (new); DRONE-SEAL-README.md |
Test tree: pkg/SHELL-2 44ba5e7 (5e6c11a plus the three merged). pilot.js is a hot file. Its hunk is /tmp/vk/build/SHELL-2/HUNKS/pilot.js.diff (sha256 dcbd37f1ef86...); it applies cleanly to main's pilot.js, which 5e6c11a does not change.

## What SHELL-2 added on top of IG6 (two small commits, each with its own tests)
- **1a, plain names.**
  - Drone View 5 added five cartridges with no plain name, so the stop line would have read "Need", "Walkhere" or "Fuse". Also, lines3d and N4's pylons were both called "Pylons". Now: GridAtlas link, Slate ground, Module loader, Pylons, Walk here; lines3d is Line markers.
  - A cartridge may name itself: PILOT.module(name, {title}). A new cartridge (MOD-1's hudfold, ENGINE-1) then needs no shell change for its name.
  - Two headless checks. One proves the title is used. The other proves no two cartridges share a name on screen; it fails on IG6's table.
- **1c, pointers written before the rule. COORDINATOR TO RULE.**
  - **The live pointer (5e6c11a) is that case.** drone_seal without 1c made it; it moves the shell 8dd0c581b38fc0d7 -> 863dadc67001c95d and has no previous_shell or shell_change key.
  - **With IG6's first cut:**
    1. The deploy that lands 1c, and every deploy after it, stops at drone_fast publish's pointer gate.
    2. `drone_seal.py rollback` from live is refused, and the rollback command cannot take a reason.
  - **The fix.**
    - Such a pointer is read as it was made.
    - A rollback from it records itself as kind "rollback".
    - The first move under the rule needs the record.
    - It has 3 new tests, 2 of which fail on the first cut. IG6's 6 tests are unchanged.
  - **The cost.** A pointer hand-edited to delete both keys reads like an old one; its diff shows the edit.
  - **Proven end to end** with the real trees and tools: scripts/dryrun_record.py, dryrun/dryrun.json.

## Results (each by its own summary line)
- **Browser, the start-fault case** (brun ticket 122, SHELL-2's run 1 of 3, phone-size Chromium 390x844 with touch, offline; WebKit is not on this machine):
  - Test tree (then cc25e14, the same package files), test_pilot_isolation.py + test_pilot_shell_boot.py: "4 passed in 14.52s". A planted start fault and a planted draw fault stop alone; no real cartridge stops; the line is on screen; the healthy cartridge runs; W flies; the shell alone boots and draws the dark navigator grid.
  - Control on Drone View 5's own theme:
    - isolation: "1 failed, 1 passed" ("PILOT.cartridges() is missing: there is no isolation boundary");
    - shell boot: "2 passed".
  - Logs: runs/brunA.out, runs/b1-*.log.
- **Headless** (A2's harness, in the tree):
  - run.mjs on the test tree: "23 files, 0 failed" (isolation 9, shell boot 5, art1 gate 99, pylons 39).
  - On 44ba5e7:
    - test_pilot_static.py: "109 passed";
    - test_drone_shell_gate.py + test_pointer_from_log.py: "13 passed";
    - with 1c, on the live pointer: `drone_seal.py state --check` "matches" and `gate` "pass".
  - tools/explore/ci/ whole: "1 failed, 41 passed". The 1 is pre-existing on Drone View 5 itself ("1 failed, 32 passed" there): test_drone_seal.py::test_every_core_and_module_tag_is_sealed_with_the_manifest_digest still wants a script tag for the on-demand pilot-pylons.js. Owner: GV1 with B14. Not weakened. ci.sh never runs tools/explore/ci/.
- **ci.sh** (L01's, CI_PRIORITY=3, CI_LOCK_WAIT=10800, LINE_POINTS=/tmp/vk/build/I3/lp/data/line-points/202612061900, PYLONS_FP=/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json) on wt/SHELL-2: PENDING (queued 02:31Z; log ci-combined.log).
- **Pictures: unchanged.**
  - **Timing-free (the proof).** A2's harness recorded every draw call, with every path point, at 156 poses: ART-1's 4 places × 14, and TF8's 20 sites × 5 including the owner's dark view at 233 m and 12 deg. Drone View 5's theme against the test tree's:
    - "156 poses, identical 156, different 0";
    - 6,735 calls and 4,269 pylon towers on each side; no cartridge stopped;
    - sensitive: a one-unit change of the pylon steel blue is caught at 102 of 156 poses (all with towers). Script: scripts/draw_identity.mjs.
  - **Browser sheets** (TF8's vr_sheet-124fc4a.py, ART-1's bench pinned 8c882a6baa73, tiles refused, so the ground is the stylised grid; sheets in vr/sheets/):
    - **TF8's 20 sites × 5 poses** (ticket 123), "vr_sheet: RED (1 worse of 100)":
      - 99 same or better, all 20 dark-view cells included.
      - The 1 is "ERROR (test rig): render scale differs" on DV5's own picture.
      - Bytes: 89 of 100 identical.
    - **ART-1's 4 places × 14 poses** (ticket 122), "vr_sheet: RED (3 worse of 56)": two rig scale flags (one of them on byte-identical PNGs) and thorpe_100_60 "STEEL 405 to 200".
    - **Second take of both builds** (ticket 129, run 3 of 3):
      - **The same Drone View 5 build against itself:** "vr_sheet: RED (4 worse of 56)". The same thorpe_100_60 "STEEL: 405 to 199", the same pylons-note LOOK, and three rig scale flags.
      - **Take 2, before against after:** ART-1 poses "RED (4 worse of 56)", all 4 rig scale flags, no STEEL, PYLONS or BLACK. TF8's subset (5 sites × 5 poses, 5 dark-view cells) "vr_sheet: GREEN (0 worse of 25)".
      - **Byte identity is the same size either way.** The same build against itself: 39 of 56 and 13 of 25 identical. Before against after: 40 of 56, 36 of 56 and 89 of 100.
      - Pylon tower counts never differ in any pair.
    - No line from the boundary appears on either side.
    - So these RED lines are the rig's own noise (a finding for TF8, in TO-COORD.md), not SHELL-1a. Only a person can accept pictures (rule 1). The sheet PNGs are in vr/sheets/.

## The shell change record (SHELL-1c's format; prepared, not ruled): SHELL-CHANGE-RECORD.md
- from 863dadc67001c95d (Drone View 5, live);
- to 8d63060c62111fa9 (Drone View 5 + SHELL-1a);
- kind change;
- reason "cartridge isolation boundary (SHELL-1 a): a cartridge that throws while it starts, or 3 times in 10 s, is switched off by itself with one plain line on screen and the rest runs; a cartridge may name itself (PILOT.module title)";
- ruling by coordinator, recorded in ops/LIVE-LOG.md first. drone_seal writes from and to itself.

If the slice also changes pilot.js, pilot.css or gridnav-core.js, "to" is that slice's shell, and the reason names every shell change. Shell ids were measured exactly as drone_seal seals; the method reproduces 4b's 8dd0c581b38fc0d7 and DV5's live 863dadc67001c95d.

## Preservation (rule 1)
Nothing the owner has is removed or changed:
- the drawing is identical at 156 poses;
- the only addition he can see appears only when a cartridge fails: "<Name> module stopped; the rest is running";
- PILOT.cartridges() is a new read-only list;
- 1b and 1c change no product file.

## Risks and gaps (named)
- **False stops.** A real cartridge throwing 3 times in 10 s is now switched off for the session, where before it was only logged. Not seen in 23 headless files, the browser fixture or 474 browser cells.
- **ENGINE-1 is not covered.** grid-engine.mjs registers with P.on after an await, so its listeners count as the shell's own. It needs a door (TO-COORD.md).
- **Still to build:** the M6 one-door lint, a verify-live job, and the views and layers panel listing cartridges.

## Roll back
git revert of the package's commits on its branch. Live: drone_seal.py rollback (with 1c it records itself).

## Messaging
Refused (session cap), so the answers to MOD-1's five proposals and to ART-1 are in TO-COORD.md. Writing into MOD-1's own file was refused by the sandbox and not retried.

Findings:
- 1c pre-rule pointers: not a vaccine: a one-off transition between pointer formats, held by test_drone_shell_gate.py.
- Cartridge names: not a vaccine: held by headless/test_isolation.mjs.
- test_drone_seal on-demand tag: not a vaccine: a stale expectation (GV1, B14).
- ENGINE-1 boundary gap: not a vaccine: a design gap.
- vr_sheet noise: not a vaccine: a test-rig judgement for TF8.
