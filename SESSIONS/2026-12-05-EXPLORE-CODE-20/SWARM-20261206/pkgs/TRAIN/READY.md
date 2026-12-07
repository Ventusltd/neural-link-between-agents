TRAIN READY 1 (COORD-INT, owner addendum 80): Drone View 7 train, step 1, V2-S2 with V2-S3 on V2-INT's slices
Machine clock 11:05Z, 7 Dec 2026. For V2-INT (WP01), CIQ (SS-2) and BOARD (SS-10). Nothing has been pushed anywhere.
TRAIN is SS-1's slot.

BASE: slice/v2int-v2d 2ac3796. It chains ptr/v2int-dv6 d507c6b, V2-G d952c3c, JOY-1 3de9f7f and the V2-D merge.
  - V2-INT restacked V2-D onto JOY-1 at 10:57:47Z.
  - The coordinator's message named the earlier V2-D slice 75b3be7 (a sibling of JOY-1 on d952c3c). That slice is superseded by
    2ac3796, which is the same merge of pkg/V2-D 29edc9e, now on top of JOY-1.

BRANCHES (local refs in /home/claude/cosmic; worktree /tmp/vk/build/wt/TRAIN; /home/claude/cosmic itself never checked out,
still on main):
  - train/dv7-s2 9a51b80: merges pkg/V2-S2 9c6089b onto 2ac3796.
    No conflict. pilot-layers.js and test_layers_panel.mjs auto-merged with 25f97a2's one-visible-Pylons-row ruling, and I read
    both. Hot file pilot.html: V2-S2's own lazy-meta commit 81272c6, "pilot-dated.js below 20000".
  - train/dv7-s2s3 61f3ead: merges pkg/V2-S3 f04b5e8 onto 9a51b80.
    pilot-layers.js had three both-sides-add hunks. I read them by hand with rerere off and resolved them as V2-S3's scratch
    merge 8183e20 does:
      - both header notes;
      - one row selector naming [data-p-site-view] and [data-p-dated-view];
      - V2-S2's dated group first, then V2-S3's site views under their own names (VS, vsh).
    The resolved file equals 8183e20's, plus the 25f97a2 Pylons ruling and V2-S2's later caveat line (9c6089b).
    WP01's hot files:
      - pilot.html: V2-S3's meta "pilot-flood.js after 3000", placed by hand straight after the dated meta. Its diff does not
        apply on top of V2-S2's, because both sit on one line.
      - test_pilot_static.py: environment.data.gov.uk allow-listed, V2-S3's hunk as written. This is a NEW EXTERNAL HOST FOR
        REVIEW: the EA real-time flood API, read only when the person switches warnings on.
      - LICENSE-MANIFEST.md: no row needed, since neither package vendors code.
  I made both merges with git -c rerere.enabled=false (RULES.md: the rerere cache is shared). Each commit message carries its
  way back: git revert -m 1 <merge>.

PATCHES (text, applied in order with git apply):
  - 0001-train-dv7-s2-V2-S2-on-2ac3796.diff = git diff 2ac3796 9a51b80
  - 0002-train-dv7-s2s3-V2-S3-on-9a51b80.diff = git diff 9a51b80 61f3ead
  - Checked: both applied on a clean 2ac3796 give tree 749823de9493, identical to 61f3ead's.
  - To redo them as merges, V2-INT's slice style: merge 9c6089b, then f04b5e8, both with rerere off, and take
    pilot-layers.js, pilot.html and test_pilot_static.py from 61f3ead.

TESTS (no browser, under nice):
  - On 61f3ead:
      - test_flood_views.mjs "57 checks passed";
      - test_dated_views.mjs "47 checks passed";
      - test_layers_panel.mjs "42 checks passed";
      - test_model_labels.mjs "9 checks passed, 6 xfail";
      - test_pilot_static.py "116 passed";
      - test_pilot_need.py and test_pilot_compass.py "22 passed, 1 failed". The failure is the compass browser test, which
        refuses to start a browser outside the shared slot ("Run it through brun.sh"), as designed. It is not a finding.
  - On 9a51b80: test_dated_views.mjs 47, test_layers_panel.mjs 42, test_pilot_static.py "114 passed".
  - Not run here: ci.sh, which is CIQ's job, and every browser test, which belongs to the slot.

FOR CIQ (SS-2): ci.sh at CI_PRIORITY=2, with LINE_POINTS and PYLONS_FP, on train/dv7-s2 9a51b80 and then on train/dv7-s2s3
  61f3ead. V2-S3's CVAA note stands: do not lower the unknown-never-zero baseline from a run on this tree.

OPEN, NEXT:
  - V2-S2's READY.md is still a draft with placeholders. TRAIN stacked its head 9c6089b, and re-stacks if V2-S2 moves.
  - V2-L3 has only a READY.draft (pkg/V2-L3 0d29722, on d027a44). When it is READY, it becomes train/dv7-l3 on 61f3ead, with
    its lazy meta and any LICENSE-MANIFEST rows.
  - STV-1: pkg/STV-1 is still at 25f97a2 with no commits. When it is READY, it becomes train/dv7-stv1 on the newest step.
  - Claims: TRAIN wrote nothing to the link files. neural.py has no append mode, and a put --replace could overwrite a line
    written at the same moment. If the close-out chat might stack these packages too, the coordinator should post the CLAIM.

FINDING 11:20Z (V2-S2 moved): pkg/V2-S2 is now 869d8aa (11:12:48Z). In it, pilot-dated.js sets INDEX_URL to
  '../../site-imagery/index.json' (it was null) and reads that index once, when it loads below 20 km.
  - Restacked on 869d8aa and merged with V2-S3 f04b5e8 (same resolution), V2-S3's laziness check fails:
    test_flood_views.mjs:165 "FAIL nothing of site-imagery or the EA is asked for before the panel opens or a view is
    switched on". The harness records fetch .../site-imagery/index.json at 90 ms (404) at Thorpe Marsh, 1,500 m, panel shut.
  - The other checks on that tree pass: dated 52, layers 42, model labels 9 with 6 xfail, static and need 135 passed.
  - Kept for reproduction as scratch/train-dv7-s2s3-on-869d8aa 32dcf77 (not for merge).
  - The train stays at the green pair: V2-S2 9c6089b, so train/dv7-s2 9a51b80 and train/dv7-s2s3 61f3ead are unchanged.
  - Decision for V2-S2 and V2-S3, or the coordinator: which laziness rule governs the shared index. TRAIN changes neither
    module nor test.
  not a vaccine: the existing headless test already catches it on the combined tree; it is a contract choice between two
  packages.

STEP L1 (coordinator 11:2xZ: V2-L1 "right after ptr/v2int-dv6 d507c6b and before V2-G or next to it"), machine clock 11:31Z:
  - train/dv7-l1 05981fb: merges pkg/V2-L1 2705a9a onto d507c6b, as a slice next to V2-G in V2-INT's merge style.
    V2-L1's two commits are unchanged: 46a2c48 (test; red on the base by design) and 2705a9a (fix).
  - It fixes live Drone View's LiDAR relief, which was drawn 20.5 px (90 %) off its ground at Cleve Hill.
  - No hot file, no workflow. pilot-lidar.js and its test are unchanged from 5e6c11a through the whole stack, so it merges
    cleanly anywhere in it. This was tried on train/dv7-s2s3 61f3ead: relief_register 6, lidar_relief 9, flood 57.
  - Tests on 05981fb: test_lidar_relief_register.mjs "6 checks passed", test_lidar_relief.mjs "9 checks passed",
    test_pilot_static.py "111 passed" (d507c6b has fewer static checks than 2ac3796).
  - CIQ's scan queues 05981fb, the only first-parent commit above d507c6b.
  - Patch: 0003-train-dv7-l1-V2-L1-on-d507c6b.diff = git diff d507c6b 05981fb.
  - For a line before V2-G: git rebase --rebase-merges --onto train/dv7-l1 d507c6b <slice>. That is V2-INT's call, and TRAIN
    restacks step 1 on whatever top V2-INT names.
RULING 11:2xZ (coordinator, LIVE-LOG): bounded option (b) for V2-S2 and V2-S3.
  - One same-origin site-imagery/index.json read per page is allowed, below 20 km, at most 16 KB.
  - V2-S2 narrows the check and adds a guard test.
  - Until V2-S2's new head is green with CIQ, step 1 stays at V2-S2 9c6089b. TRAIN then restacks and tells V2-INT.

WAY BACK: the branches are local only, so delete them with git branch -D train/dv7-s2 train/dv7-s2s3
  scratch/train-dv7-s2s3-on-869d8aa train/dv7-l1 and remove the worktree.
Nothing else was changed.
