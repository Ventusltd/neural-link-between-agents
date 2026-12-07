TRAIN READY, revision 2 (COORD-INT, owner addendum 80): Drone View 7 train, step 1, V2-S2 with V2-S3 on V2-INT's chain
Machine clock 11:36Z, 7 Dec 2026. For V2-INT (WP01), CIQ (SS-2) and BOARD (SS-10). Nothing has been pushed anywhere.
TRAIN is SS-1's slot.

BASE: V2-INT's slice/v2int-v2d 77ec239, rebuilt by V2-INT at 11:30:52Z. The chain is:
  ptr/v2int-dv6 d507c6b
  -> V2-G d952c3c
  -> V2-L1 49aa11e (test) and 13a5640 (fix). V2-INT placed V2-L1 itself, right after V2-G.
  -> JOY-1 a98da67 (merge)
  -> V2-D 77ec239 (merge).
  77ec239 is 2ac3796 plus V2-L1's two files, exactly.

BRANCHES (local refs in /home/claude/cosmic; worktree /tmp/vk/build/wt/TRAIN; /home/claude/cosmic itself never checked out,
still on main):
  - train/dv7-s2 cbe5f49: merges pkg/V2-S2 9c6089b onto 77ec239.
    No conflict. pilot-layers.js auto-merged with 25f97a2's one-visible-Pylons-row ruling, and I read it.
    Hot file pilot.html: V2-S2's own lazy-meta commit 81272c6, "pilot-dated.js below 20000".
  - train/dv7-s2s3 b57fc86: merges pkg/V2-S3 f04b5e8 onto cbe5f49.
    pilot-layers.js had three both-sides-add hunks. I read them by hand with rerere off and resolved them as V2-S3's scratch
    merge 8183e20 does:
      - both header notes;
      - one row selector naming [data-p-site-view] and [data-p-dated-view];
      - V2-S2's dated group first, then V2-S3's site views under their own names (VS, vsh).
    WP01's hot files:
      - pilot.html: "pilot-flood.js after 3000", placed by hand straight after the dated meta.
      - test_pilot_static.py: environment.data.gov.uk allow-listed, V2-S3's hunk as written. This is a NEW EXTERNAL HOST FOR
        REVIEW: the EA real-time flood API, read only when the person switches warnings on.
      - LICENSE-MANIFEST.md: no row needed, since neither package vendors code.
  - Both trees equal revision 1's (9a51b80 and 61f3ead) plus V2-L1's two files, exactly. The three resolved files are
    byte-identical to revision 1's.

PATCHES (text, applied in order with git apply):
  - 0004-train-dv7-s2-V2-S2-on-77ec239.diff = git diff 77ec239 cbe5f49
  - 0005-train-dv7-s2s3-V2-S3-on-cbe5f49.diff = git diff cbe5f49 b57fc86
  - Checked: both applied on a clean 77ec239 give tree d2c7f5d7603a, identical to b57fc86's.
  - Superseded and kept only as history:
      - 0001 and 0002 were revision 1, on 2ac3796.
      - 0003 was train/dv7-l1 05981fb (V2-L1 as a merge on d507c6b). V2-INT placed V2-L1 itself at 11:29:53Z, so that branch
        is deleted and was never needed.

TESTS (no browser, under nice):
  - On b57fc86:
      - test_flood_views.mjs "57 checks passed";
      - test_dated_views.mjs "47 checks passed";
      - test_layers_panel.mjs "42 checks passed";
      - test_model_labels.mjs "9 checks passed, 6 xfail";
      - test_lidar_relief.mjs "9 checks passed";
      - test_pilot_static.py "116 passed".
  - On cbe5f49: dated 47, layers 42, static "114 passed", test_lidar_relief_register.mjs "6 checks passed".
  - Not run here: ci.sh, which is CIQ's job (its train/dv7* scan queues cbe5f49 and b57fc86), and browser tests, which
    belong to the slot.

FINDING AND RULING (V2-S2 and V2-S3):
  - V2-S2's newer head 869d8aa makes pilot-dated.js read site-imagery/index.json when it loads below 20 km. Combined with
    V2-S3, test_flood_views.mjs:165 goes red ("nothing of site-imagery or the EA is asked for before the panel opens or a view
    is switched on"). Kept for reproduction as scratch/train-dv7-s2s3-on-869d8aa 32dcf77, which is not for merge.
  - Coordinator's ruling (LIVE-LOG): bounded option (b). One same-origin site-imagery/index.json read per page is allowed,
    below 20 km, at most 16 KB, for the on-arrival offer. EA hosts and every product or tile stay behind opt-in.
  - V2-S2 narrows the check, names the ruling in its own commit, and adds a guard test.
  - Until that head is green with CIQ, step 1 stays at V2-S2 9c6089b. TRAIN then restacks and tells V2-INT.
  - not a vaccine: the existing headless test catches it on the combined tree; it is a contract choice between two packages.

NEXT:
  - V2-L3 has only a READY.draft. Its pilot-layers.js and test_layers_panel.mjs conflict with V2-S2 and V2-S3, and V2-L3 is
    resolving that itself (/tmp/vk/build/V2-L3/conflict-S2S3). Its LICENSE-MANIFEST.md rows apply cleanly on the train. Its
    pilot.html meta must be placed by hand after the flood meta.
  - STV-1: first commit 4cbda50, not READY. A trial merge onto the train is clean, with no hot file yet. It links the
    see-through/ pointer, not the dated edition 202611020012/ the brief asks for (M2); BOARD has the note.

WAY BACK: the branches are local only, so delete them with git branch -D train/dv7-s2 train/dv7-s2s3
scratch/train-dv7-s2s3-on-869d8aa and remove the worktree. Nothing else was changed.
