# V2-G: merge request for the coordinator

The owner, 09:28 on 7 December, was asked whether to rename the Grid Explorer bar's Walk button, which is really a 10 m/s glide. He answered "4. Glide".

**Ventusltd/globalgrid2050 PR #261**: https://github.com/Ventusltd/globalgrid2050/pull/261
- Branch `v2g/ets-glide-rename`, head `eedc63e9`, on main `7777aabd`. Merge it with a merge commit. Way back: `git revert -m 1 <merge>`, which removes the folder, its versions-list line and its identity.
- **New dated folder:** `energy-transition-simulator/202612070939` (tree `d354fd5fd7159444f9cbd927967cf940acb6c1bf`). It is a child of `202612070220`, which is unchanged, as is every other dated tree. `latest/` and the homepage still open `202612062324`.
- **Words only.** The bar's Walk button reads "Glide". The words that name it match:
  - the View menu ("Glide (1)");
  - the Controls help ("Glide (1), Drone (2), Map (3).");
  - the speed line ("glide · 10 m/s · 36 km/h");
  - the rows-from-satellite hint;
  - first person's help ("V, or Glide, Drone or Map, to leave.");
  - the LiDAR arrival line ("Arrived (Glide)").
- The button had no tooltip, and none is added.
- The id `walk`, the mode key, MODES (pitch 80, zoom 18.5, 10 m/s), key 1 and the joystick are unchanged.
- Files that differ from 202612070220: `overlay.html`, `mod/menu-bar.js`, `mod/walk-fps.js` and `mod/lidar-stream.js`. Also changed: the versions list line, `PRESERVATION.md` (appended) and `protected-releases.json` (identity appended).
- **#253 guard:** `python3 scripts/check_grid_explorer_releases.py` reports "Protected release trees verified: 16", both locally on eedc63e9 and in GitHub's preserve-grid-explorer job 146544397668 (run 47794398670). The PR step, that no dated tree in main changed, finds 15 dated trees unchanged.
- **GitHub checks on eedc63e9:** preserve-grid-explorer, gate and size-guard all succeeded. The PR is mergeable and clean.

**Walk here still lands in the first-person walk, not the glide.**
- In node, walk-here.js runs on both builds with `?lon&lat&bearing=90&walk=1`. First person comes on, facing 90. The page stays in its map view: the mode is 'map', the speed line reads "map ·" and Glide is not lit. Parent and child give the same result ("glide twin: 17 passed, 0 failed" at 60, 20 and 2 frames a second).
- In browser run 2 (headless Chromium 390x844 with touch, brun ticket 143), walk=1 with bearing 90 and a back address gives:
  - first person on, started by walk-here.js, facing 90, eye 1.698 m;
  - only first person lit, with Glide not lit and the speed line reading "map · 300 m/s";
  - the "Back to Drone View" link.
  
  The parent gives the same.

**The other tests**
- Words-only check: PASSED. Undoing an explicit list of replacements gives back 202612070220's bytes exactly, and the other 124 files are byte-identical.
- Node twin: every mode, lit button, camera number and first-person state is identical frame for frame. WALK-2's and TF4's walk tests give the same results on both builds: 14/14, 9/9, 8/8 and 13/13.
- Browser run 2: "17 passed, 1 failed". The one FAIL is the same in the parent. Entering first person from the glide, at the default place on GE1's synthetic slope, leaves the eye at 2.92 m (parent: 2.81 m), and walk-fps itself says "nearest the map allows". Through walk=1 the eye is 1.698 m in both.
- Browser run 1: "12 passed, 6 failed". All six came from the harness in both builds: headless Chromium's resting mouse pointer at (0, 0) made the menu switch from View to File.
- Not run: WebKit, or a physical phone.

**Drone View hunk (for V2-INT, only after #261 is merged and served):** `pkgs/V2-G/pilot-walkhere.js.to-202612070939.patch`
- What it does: changes one line in cosmic `tools/explore/theme/pilot-walkhere.js`, from `var BUILD = '202612070220';` to `'202612070939'`.
- Checked: `git apply --check` succeeds on cosmic main 25f97a28 and on train/dv5b-pre d027a44, which hold the same file. Cosmic's `test_pilot_walkhere.py` gives "6 passed" with it (and 6 passed without it).
- Recommended: yes. The walk is identical, and people who arrive by Walk here then see the bar's "Glide" label that the owner chose.
 MERGED: Ventusltd/globalgrid2050 #261 merged at 2026-12-07T10:14:37Z (GitHub merged_at) as merge commit 0ccf568c. latest/ and the homepage still open 202612062324: promoting 202612070939 is the owner's call (OWNER-QUEUE Q5, prepared in pkgs/GE). Recorded by HANDOVER (COORD-INT) on the coordinator's instruction, 11:20Z.
