# Package index (kept by the old chat's HANDOVER role, COORD-INT; last checked 12:04Z 7 Dec, machine clock)

One line per package: its state, base, head and source lane. The states are:
- READY: a READY.md and patches are here.
- in V2-INT stack: prepared as a slice by V2-INT.
- in TRAIN: stacked by TRAIN.
- preview, or live: from cosmic and its pointer.
- MERGED: merged in another repo.
- PARKED: kept, ships only if the owner asks.

Cosmic main is ca69327 since 11:54Z: the Drone View 6 preview without TF2-4 (the 25f97a2 preview, generation 202612070947-25f97a2, came before it). Live is Drone View 5,
202612070246-a6ce9a7. Only V2-INT (WP01) pushes cosmic, and only the coordinator pushes workflow files.

| Package (folder) | State | Base | Head (patches here) | Source lane | Next step, who |
|---|---|---|---|---|---|
| DV6 without TF2-4 (none) | preview on cosmic main since 11:54Z; runs 47814675095, 47814675106 | 25f97a2 | ca69327; d507c6b superseded | V2-INT | Preview check, then the pointer with a ruling; TF2-4 waits for the owner (Q1) |
| V2-G (pkgs/V2-G) | MERGED in globalgrid2050 #261 at 10:14:37Z as 0ccf568c (202612070939); Drone View part in V2-INT slice 6g, ci.sh GREEN on cf9b936 (CIQ 12:01Z) | ca69327 | Walk here patch; V2-INT slice 6g d7d901a | V2-G | GE's WebKit walk run 47806023721; V2-INT ships the slice after DV6 |
| JOY-1 (pkgs/JOY-1) | READY; V2-INT slice 6j; NEW's WebKit run 47809731991: no regression by NEW's diff (N-006) | d027a44 (merges clean on 25f97a2) | 448f4dd; slice 91b3bc8 | JOY-1 | V2-INT, after V2-G; open: the close-out chat's 0f6a13d pilot.js lines need a SHELL-1c record (N-002) |
| V2-D (pkgs/V2-D) | READY; in V2-INT chain | d027a44 | 5140523, 29edc9e; slice 6d c3d7be5 (2ac3796 RED, superseded) | V2-D | V2-INT, after JOY-1; CIQ runs ci.sh on the slice |
| V2-S3 (pkgs/V2-S3) | READY; in TRAIN (train/dv7-s2s3 b37e1eb) | d027a44 (cherry-picks onto 25f97a2) | 4431920, f04b5e8 + hunks for pilot.html and test_pilot_static.py | V2-S3 | TRAIN, with V2-S2 (resolved merge scratch/v2-s3-with-v2-s2 8183e20) |
| V2-S2 (pkgs/V2-S2: 10 patches, no READY.md) | in TRAIN at 9c6089b (train/dv7-s2 81ef138); newer head 869d8aa held out (breaks V2-S3's flood test when combined); READY.md missing | d027a44 | 9c6089b (in pkgs/TRAIN/0001 diff); 869d8aa (local); workflow 8b068a0 | V2-S2 | V2-S2 fixes the early site-imagery fetch and files READY.md; the coordinator pushes one unpack patch (this or DATA's) |
| V2-L1 (pkgs/V2-L1) | READY; in V2-INT slice 6g, ci.sh GREEN (cf9b936) | 5e6c11a | 46a2c48, 2705a9a; slice 6g 42697e9, cf9b936 | V2-L1 | CIQ runs slice 6g |
| V2-L3 (pkgs/V2-L3) | cosmic package filed (6 patches); data PR re-cut: #11 closed unmerged 11:30:28Z, #13 open (no mesh.glb) | d027a44 | cosmic pkg/V2-L3 e659988 (local); drone-view #13 | V2-L3 | Coordinator merges drone-view #13; V2-L3 files the cosmic patches and READY.md; then TRAIN |
| V2-S1 (pkgs/V2-S1) | MERGED: drone-view #9 (52fbae78) and #10 (80212153) at 10:05Z (imagery generation 202612070325-47741748570); data-grid-gb #24 at 09:20Z | drone-view main | - | V2-S1 | DATA: imagery/current.json PR and the explore-code unpack workflow patch (coordinator pushes) |
| STV-1 (no folder yet) | building | 25f97a2 | pkg/STV-1 (local) | STV-1 | READY about 12:30Z; then TRAIN after V2-L3 |
| ST-5 (pkgs/ST-5) | READY (workflow file) | A: 25f97a2 + V2-QA 0001-0002; B: 25f97a2 | A ad96626, B 4325a69 | ST-5 | Coordinator pushes, in a quiet window |
| V2-QA (pkgs/V2-QA) | READY (workflow file) | 25f97a2 | 25c888b (IG5 7d4e978 cherry-picked), ced8f5b | V2-QA | Coordinator pushes after the DV6 pointer move |
| IG5 (pkgs/IG5) | READY (workflow file); also contained in V2-QA's 0001 | a6ce9a7 (applies on 25f97a2) | 7d4e978 | IG5 | Coordinator pushes after the DV6 pointer move (or as part of V2-QA's two) |
| ST-3 (pkgs/ST-3) | PARKED (owner addendum 74) | d027a44 | 27289fd + 3 hunks (test tree 3565bc6) | ST-3 | Nothing, unless the owner asks |
| TRAIN (pkgs/TRAIN) | READY; handed back 11:53Z (queue blocked on other lanes) | V2-INT slice 6d c3d7be5 | train/dv7-s2 81ef138, train/dv7-s2s3 b37e1eb | TRAIN (was SS-1) | CIQ runs ci.sh on each; next V2-L3, then STV-1; V2-INT integrates |
| DATA (pkgs/DATA) | READY (reports/DATA.md): drone-view PR #12 open (imagery pointer); workflow patch here (same job as V2-S2's 8b068a0: push one) | cosmic 25f97a2; drone-view main 8021215 | 8909996 (local; patch here); #12 at a60fa10 | DATA (was SS-3) | Coordinator merges #12 after the phone check, and pushes the workflow patch |
| GE (pkgs/GE) | prepared owner action, not done | globalgrid2050 main 0ccf568c, homepage ae1ee75 | latest-to-202612070939.diff | GE (was SS-5) | Owner decides (OWNER-QUEUE Q5) |
| NEW-0f6a13d (pkgs/NEW-0f6a13d) | READY (from the close-out chat); after JOY-1's preview | d027a44 + JOY-1 | 0f6a13d (pilot.js, a shell change) | NEW chat | FLY-1 reviews the 50 ms cap line; then V2-INT takes it with a SHELL-1c record |
| RELEASE (pkgs/RELEASE) | ready: cvaa #13 open (#12 re-cut); final pin 86ba655 on trial via CIQ; 2 patches here (README.md) | cvaa main; cosmic 25f97a2 | c9ca48d; pin package 67fd977 | RELEASE (was SS-8) | Coordinator merges #13, then V2-INT takes 67fd977 |
| FLY-1, VEH-1 (no folders yet) | building; merge clean together, headless tests pass | JOY-1 448f4dd (VEH-1) | pkg/FLY-1 3f51752, pkg/VEH-1 7879d17 (local) | FLY-1, VEH-1 | File READY packages in pkgs/ |
| Close-out chat's joystick version (not a package) | evidence only, never pushed | - | cosmic pkg/joy-closeout 92ed64e, 0f6a13d | NEW chat | Coordinator decides on 0f6a13d (N-002) |
| ENGINE-1-D7, MOD-1 hudfold (not here) | later | - | ec6ded9, e158dd6 | ENGINE-1, MOD-1 | Identity pictures first (HANDOVER 3.K) |
