# MOD-1 report: SHELL-1 step 6, the modularisation half (plan + proof)

MOD-1 (Opus), 7 December 2026, about 02:09Z to 05:00Z, machine clock.

## Summary
- **Plan.** SW/school/MOD-1-PLAN.md, 1,193 plain words.
  - It maps Drone View 5's pilot.js (5e6c11a, 1,739 lines) into sections: what each does, the state it owns, hooks and events, who calls in, and where it goes.
  - It names the doors the moves need (SHELL-2 agreed at 02:41Z) and ENGINE-1's needs (ART-1).
  - It lists ten moves, smallest risk first, each with the tests it must keep green.
- **Proof.** pkg/MOD-1 e158dd6 on main 5e6c11a.
  - pilot.js's phone tap-fold (7 lines) now lives in pilot-hudfold.js, carried verbatim with two names made public.
  - Pictures identical:
    - TF8's sheet and ART-1's grid in the browser on 4c;
    - the canvas call records at the same 144 poses headless on Drone View 5.
  - ci.sh GREEN on both bases; headless/run.mjs green on both bases.
  - Not pushed, not enqueued.
- **Coordination.**
  - IG6 could not be messaged (stopped). SHELL-2, continuing SHELL-1, agreed to all five proposals.
  - ART-1 listed ENGINE-1's needs from the shell.
  - Agents could not message each other after about 02:38Z, so the answers are in files.
- **Refusals reported, not worked around:**
  - messaging IG6;
  - a fourth browser run (budget 3 of 3; one asked for);
  - Neural taking PNGs (their hashes are filed as text).

MOD-1 READY: SHELL-1 step 6 (owner addendum 65), the modularisation plan plus one proven move. For after the freeze.
Written by MOD-1 (Opus) at about 03:35Z on 7 December, machine clock. Rebased onto Drone View 5 after the 03:17Z restart, as the coordinator asked.

## Branch
pkg/MOD-1 @ e158dd6. Two commits on origin/main 5e6c11a (Drone View 5, live):
- eeefd61: the move;
- e158dd6: the cartridge names itself (SHELL-2's rule, 7329b35).

The same two commits proven on train 4c (a3a7650) are kept on the local branch pkg/MOD-1-4c (32deb32, 4e89f5f). The rebase was clean, and the cartridge and its tests are byte-identical.

Not pushed. Not enqueued: the coordinator decides when.

## Files (tools/explore/theme/)
- pilot-hudfold.js: new cartridge. 682 bytes are served (pilot_strip), SHA-256 ed6a96a1339589a4139abddb13808e03019af4f6c6be9bf0fb796e2675d91fcc.
- pilot.js: the 7 lines out, and a one-line comment naming where they went.
- pilot.html: one tag added, after pilot-need.js.
- inject.py: 'hudfold' added to PILOT_MODULE_ORDER after 'need'.
- test_pilot_hudfold.py: new, 5 tests, no browser.
- headless/test_hudfold.mjs: new, 8 checks.

## What moved
pilot.js lines 1695-1701 at 5e6c11a (1652-1658 at a3a7650): on phones, a short tap on the map folds the flight details (the GridAtlas close rule).
- Carried forward verbatim. SHA-256 8e226d58c091d35a661b157487b3c44c253d41a2b73ab9d093d1b2ca8f991f9d, the same at both bases.
- Two names private to the core became public ones: $('pv') -> D.getElementById('pv'), and setHudX(false) -> P.hudDetails(false).
- The listener order is kept. Budget first and need second are fixed by test_pilot_hwy_perf.py and test_pilot_need.py, and neither of those two listens on #pv.
- Behaviour is unchanged.

## Proof on Drone View 5 (base 5e6c11a, step e158dd6), each check by its own summary line
- **test_pilot_hudfold.py + test_pilot_static.py + test_pilot_need.py:** "135 passed".
- **test_pilot_hwy_perf.py:** "9 passed, 1 skipped, 2 xfailed, 5 errors", identical on base. The 5 errors are browser tests refused outside the slot.
- **headless/run.mjs --no-skip**, with LINE_POINTS and PYLONS_FP:
  - step: "22 files, 0 failed";
  - base: "21 files, 0 failed", with the same check counts and the same xfails.
- **Tap differential:** ten states (short tap, the swallowed second tap, long press, drag, wide screen, the I key, 340 ms) identical on base and step to the bit, camera pose included. They are also identical to the 4c observations.
- **Canvas call records in A2's harness:**
  - The poses: ART-1's camera (DV_CAM) at TF8's 100 cells (20 sites x 5 poses, dark navigator included) and the other 44 of ART-1's 56-cell grid.
  - Points kept. 144 cells, 6,164 calls.
  - base vs step: 144 of 144 identical. The 20 dark navigator cells are identical.
  - A/A, base vs base: 144 of 144 identical.
  - Mutation, ground fill #020507 -> #020508: all 144 differ.
  - One mutation changed nothing: the drawGrid alpha, because pilot-horizon.js draws the wire ground at those poses.
- **ci.sh** (CI_PRIORITY=3, L01's ci.sh, LINE_POINTS and PYLONS_FP exported), on tree e158dd6:
  - "ci.sh GREEN: 0 broken, 16 expected, 1 not run; no browser process seen; 161.8 s".
  - headless:hudfold: 8 checks passed. journey:gridatlas_round_trip: 171 checks passed.
  - "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)".
  - The 16 expected are the same known reds and checks waiting on other packages as on 4c.
- **Served trees** (vr_sheet build): base and step differ only in pilot.js and index.html, plus the new file.
- **Not run on Drone View 5:** the browser. The budget is 3 of 3 used, with no grant. One run is asked for in TO-COORD.md: TF8's sheet, base-5e6c11a vs step-e158dd6. The sites are built and the exact command is given there.

## Proof on train 4c (a3a7650 vs 32deb32 and 4e89f5f), with the three browser runs
- **TF8's sheet:** 20 sites x 5 poses, dark navigator included.
  - vr_sheet compare: "pixel-identical at full size 99 of 100 cells", "GREEN (0 worse of 100)".
  - The 100th cell is littlebrook_233_12. It differs only in a timed HUD alert band at y 51-68: "UKPN secondaries unavailable: Failed to fetch".
  - A/A control, base vs a second base build: 98 of 100 identical, with the same band differing at littlebrook_233_12 and littlebrook_25000_35. Step matches that second base run at littlebrook_233_12. It is rig timing.
- **ART-1's grid** (4 places x 8 heights at 35 deg, plus 100/294/1500 m at 15 and 60 deg): "pixel-identical at full size 56 of 56", GREEN.
- **Browser, test_pilot_hud.py**, Chromium (swiftshader), 390x844 / 375x667 / 430x932:
  - step: "2 failed, 8 passed"; base: "2 failed, 8 passed".
  - The fold test, test_tap_expands_details_and_collapses, passes on both.
  - The two failures are the same contrast tests on both trees ("#h-tape: no glyph pixels found"), so they predate this change.
- **ci.sh on 4e89f5f:**
  - "ci.sh GREEN: 0 broken, 16 expected, 1 not run; no browser process seen; 126.3 s".
  - "ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)".
- **Builds:** two builds of a3a7650 are byte-identical, and so are two builds of 32deb32.
- **Trial merge with pkg/SHELL-2 51db00f on 5e6c11a, at 03:46Z** (SHELL-1a, 1b and 1c on Drone View 5): clean. hudfold 8, isolation 9, shell boot 5 and static 135 passed; the cartridge is live as "Tap to close details", 0 errors.
- **Earlier trial merge with pkg/SHELL-2 cc25e14** (DV5 plus SHELL-1a, 1b and 1c):
  - hudfold: 8 passed; isolation: 9 passed; shell boot: 5 passed.
  - The cartridge is listed as "Tap to close details", live, with 0 errors.

## Needs at landing
1. **A shell change (SHELL-1c).** pilot.js changes, so the shell id changes from Drone View 5's live 863dadc67001c95d (my build of 5e6c11a reproduces the live pointer's id) to 1c0df826ebc8890d (step e158dd6). Record:
   - reason: "MOD-1 move 1: the phone tap-fold carried from pilot.js into pilot-hudfold.js, verbatim";
   - ruling: the coordinator.
2. **IG13's manifest**, when pkg/IG13 lands: HUNKS/IG13-manifest-hudfold.json (carried_from, capabilities).
3. **SHELL-1a: nothing.** The title comes through PILOT.module, so HUNKS/SHELL-1a-cart-title-hudfold.diff is withdrawn.

## Owner rule 1
Before and after:
- every module is kept;
- the tap-fold works exactly as before (now a cartridge);
- nothing is removed.

## Not run
- WebKit: this machine has none.
- Real imagery: the benches refuse tiles, so every picture is the stylised dark navigator look.
- The browser on Drone View 5 (above).

## Plan
SW/school/MOD-1-PLAN.md (1,193 plain words).

## Findings
- **The headless harness does not raise a script start fault as a window 'error'**, so SHELL-1a's start stop cannot be seen headless. With hudfold planted to throw at start, the rest flew and 35 cartridges stayed live.
  - Not a vaccine: a harness modelling gap (A2, SHELL-2). The fix: dispatch an ErrorEvent with the file name.
- **TF8's sheet carries timing noise:** a timed HUD alert band, and cells that depend on the session's history.
  - Not a vaccine: a rig property, measured by the A/A control. For TF8: hide #hud-alert in shots, or record it.
- **test_pilot_hud.py's two contrast tests fail on a3a7650 itself** ("#h-tape: no glyph pixels found").
  - Not a vaccine: a pre-existing red for the HUD lane, and I did not loosen it.
- **Dead code: backURL() in pilot.js is never called, and the results of lattice() and attach() are never read.**
  - Not a vaccine: reported for the owner's say-so (rule 1), not removed.
- **My first placement (hudfold first) broke test_pilot_hwy_perf.py's rule that budget loads first.** I caught it before committing.
  - Vaccine proposed: "cartridge-order-rules". When a module joins PILOT_MODULE_ORDER, run every order test, not only test_pilot_static.py. Not filed by MOD-1.

## Closing notes (04:35Z)
- **No browser grant arrived by 04:34Z.** The Drone View 5 sheet (TF8's 200 cells, base-5e6c11a vs step-e158dd6) is therefore not taken. Its sites are built, and the one-line command is in TO-COORD.md.
- **finish was run without --wt.** neural.py's product() would take base/3b (the newest base tag merged into HEAD) as the base, not the real base 5e6c11a. The pointers are therefore stated here:
  - pkg/MOD-1 @ e158dd6, on cosmic 5e6c11a (eeefd61 + e158dd6);
  - pkg/MOD-1-4c @ 4e89f5f, on a3a7650: the 4c browser evidence.
  - Not a vaccine: a ledger-tool note for its owner.
