# SHELL-2 report (continues SHELL-1, lane IG6; owner addendum 65): SHELL-1a/b/c READY on Drone View 5

Built in cosmic, on main 5e6c11a (the pointer commit that makes Drone View 5 live). Nothing is pushed. The hand-off is /tmp/vk/build/SHELL-2/READY, written for I5's next slice (and I3). Its copy is in reports/SHELL-2-work/READY.md. Times are UTC by the machine clock.

## Packages
- **SHELL-1a, isolation boundary (a shell change):** pkg/SHELL-1a-dv5 ccb6bf8.
  - IG6's two commits, with the same patch-ids.
  - SHELL-2's names commit: plain names for the five cartridges Drone View 5 added. lines3d and N4's pylons were both called "Pylons"; lines3d is now Line markers. A cartridge may name itself with PILOT.module(name, {title}).
  - SHELL-2's condition-wait commit.
- **SHELL-1b, zero-cartridge boot test:** pkg/SHELL-1b-dv5 bbf75e7. IG6's two commits, plus the condition waits.
- **SHELL-1c, a shell change is an event:** pkg/SHELL-1c-dv5 7c78472.
  - IG6's commit.
  - SHELL-2's fix for pointers written before the rule. The live pointer (5e6c11a) is one: it moved the shell 8dd0c581b38fc0d7 -> 863dadc67001c95d with no record. With IG6's first cut, the next deploy would have stopped at the pointer gate, and `drone_seal.py rollback` from live would have been refused. Now such a pointer is read as made, a rollback from it records itself, and the first move under the rule needs the record. **The coordinator should rule on this fix.**
- **Test tree:** pkg/SHELL-2 51db00f.

## Proved
- **The start-fault case in the browser** (phone-size Chromium; WebKit is not on this machine): "4 passed in 13.75s" on 51db00f. Control on Drone View 5: isolation "1 failed, 1 passed" ("PILOT.cartridges() is missing"), shell boot "2 passed".
- **Headless:** run.mjs "23 files, 0 failed"; static "109 passed"; gate tests "13 passed". On the live pointer, state --check "matches" and gate "pass".
- **The pictures are unchanged.**
  - A2's harness recorded every draw call, with every point, at ART-1's and TF8's 156 poses, the owner's dark view at all 20 sites included: "156 poses, identical 156". A one-unit colour change is caught at 102 of them.
  - Browser sheets (TF8's tool, ART-1's bench, 474 cells in three runs): before against after differs no more than the same build against itself. Drone View 5 against itself gives "vr_sheet: RED (4 worse of 56)", with the same STEEL flag and rig scale flags. Tower counts never differ.
- **The shell-change record is prepared, not ruled:** from 863dadc67001c95d, to 8d63060c62111fa9, reason, ruling by the coordinator (SHELL-CHANGE-RECORD.md). A real-tools dry run proves refusal without it, the record with it, and the rollback.

## Refusals reported, not worked round
- **ci.sh with cvaa: RED on the first tree.** browser-tests-wait-on-condition found 474 against a baseline of 472, from IG6's four fixed sleeps. They became condition waits with every assertion unchanged; CVAA is now GREEN.
- **Messaging** was refused (session cap). Answers to MOD-1's five proposals and to ART-1 are in TO-COORD.md.
- **Writing into MOD-1's own file** was refused by the sandbox and not retried.

## Open
- Full ci.sh on 51db00f: "ci.sh GREEN: 0 broken, 16 expected, 1 not run; no browser process seen; 136.1 s; tree 51db00f2636cf249040ee589e8fbfd2399eca27d";
  "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)". This is done, not open.
- A pre-existing red outside ci.sh: test_drone_seal on-demand tag (GV1 with B14).
- ENGINE-1 (an ES module) is outside the boundary until it gets a door.
- The M6 lint is still to build.
- vr_sheet's rig noise is a finding for TF8.
