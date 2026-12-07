TRAIN READY, revision 3 (COORD-INT, owner addendum 80): Drone View 7 train, step 1, V2-S2 with V2-S3 on V2-INT's chain
Machine clock 11:50Z, 7 Dec 2026. For V2-INT (WP01), CIQ (SS-2) and BOARD (SS-10). Nothing has been pushed anywhere.
TRAIN is SS-1's slot.

BASE: V2-INT's slice/v2int-v2d c3d7be5, rebuilt by V2-INT at 11:40Z on the coordinator's 11:36Z ruling: Drone View 6 ships
without TF2-4 for now. The chain is:
  25f97a2
  -> ca69327, 25f97a2 with the TF2-4 merge 4b1770a reverted. It is the DV6 preview V2-INT pushed at 11:39Z.
  -> V2-G d7d901a
  -> V2-L1 42697e9 (test) and cf9b936 (fix)
  -> JOY-1 91b3bc8 (merge)
  -> V2-D c3d7be5 (merge).
  No DV6 pointer commit (d507c6b) is in this chain. TF2-4's files (pilot-grid.js, pilot-zoomout.js and its two tests) and
  the pointer files do not overlap V2-S2's or V2-S3's.

BRANCHES (local refs in /home/claude/cosmic; worktree /tmp/vk/build/wt/TRAIN; /home/claude/cosmic itself never checked out,
still on main):
  - train/dv7-s2 81ef138: merges pkg/V2-S2 9c6089b onto c3d7be5.
    No conflict. pilot-layers.js auto-merged with 25f97a2's one-visible-Pylons-row ruling, and I read it.
    Hot file pilot.html: V2-S2's own lazy-meta commit 81272c6, "pilot-dated.js below 20000".
  - train/dv7-s2s3 b37e1eb: merges pkg/V2-S3 f04b5e8 onto 81ef138.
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
  - The three resolved files are byte-identical to revisions 1 and 2.

PATCHES (text, applied in order with git apply):
  - 0006-train-dv7-s2-V2-S2-on-c3d7be5.diff = git diff c3d7be5 81ef138
  - 0007-train-dv7-s2s3-V2-S3-on-81ef138.diff = git diff 81ef138 b37e1eb
  - Checked: both applied on a clean c3d7be5 give tree a99350f8c123, identical to b37e1eb's.
  - Superseded and kept only as history:
      - 0001 and 0002 were on 2ac3796.
      - 0003 was V2-L1 on d507c6b; V2-INT placed V2-L1 itself.
      - 0004 and 0005 were on 77ec239, before the TF2-4 ruling.

TESTS (no browser, under nice):
  - On b37e1eb:
      - test_flood_views.mjs "57 checks passed";
      - test_dated_views.mjs "47 checks passed";
      - test_layers_panel.mjs "42 checks passed";
      - test_model_labels.mjs "9 checks passed, 6 xfail";
      - test_lidar_relief.mjs "9 checks passed";
      - test_pilot_static.py "116 passed".
  - On 81ef138: dated 47, layers 42, static "114 passed".
  - Not run here: ci.sh, which is CIQ's job, and browser tests, which belong to the slot.
  - CIQ's scan base was d507c6b, which is not in this chain. CIQ should scan from ca69327 or c3d7be5.

CANDIDATE train/dv7-s2s3-next (11:49Z), with V2-S2's head after the ruling, for CIQ:
  - 89c63cc merges pkg/V2-S2 833363d onto c3d7be5. Tests: dated "60 checks passed", layers 42, static 114.
  - 6e46335 merges pkg/V2-S2-floodcheck a7b5912, which is V2-S3 f04b5e8 plus V2-S2's one-commit change to V2-S3's
    test_flood_views.mjs (the ruling's allowed read). pilot-layers.js, pilot.html and test_pilot_static.py are
    byte-identical to b37e1eb's.
  - Tests on 6e46335: flood 57, dated 60, layers 42, model labels 9 with 6 xfail, lidar_relief 9, static and need
    "135 passed".
  - Patches: 0008-next-V2-S2-833363d-on-c3d7be5.diff and 0009-next-V2-S3-with-floodcheck-on-89c63cc.diff.
  - On CIQ green for 6e46335, TRAIN moves train/dv7-s2 to 89c63cc and train/dv7-s2s3 to 6e46335, deletes -next, and tells
    V2-INT. Until then the train stays at V2-S2 9c6089b (81ef138, b37e1eb), as the ruling says.
  - V2-S2's READY.md is still a draft (READY.final.draft).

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
scratch/train-dv7-s2s3-on-869d8aa train/dv7-s2s3-next and remove the worktree. Nothing else was changed.
