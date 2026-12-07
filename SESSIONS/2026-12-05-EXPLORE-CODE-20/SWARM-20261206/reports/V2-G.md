# V2-G: the Grid Explorer bar's Walk reads "Glide" (order VR-2, owner addendum 68)

Lane V2-G (Opus), 7 December 2026, 09:30Z to about 10:20Z by the machine clock. The owner, 09:28: "4. Glide" (rename the bar's Walk, a 10 m/s glide). Read first: reports/WALK-2.md, school/GE-WALK-STUDY.md, /tmp/vk/build/WALK-2/MERGE-ME, school/GRIDATLAS-WAY.md, ops/RULES.md.

## What there is now
- **globalgrid2050 PR #261**, branch `v2g/ets-glide-rename`, head `eedc63e9` on main `7777aabd`. Not merged yet: the coordinator merges. MERGE-ME is in /tmp/vk/build/V2-G/MERGE-ME and in Neural at pkgs/V2-G/MERGE-ME.md.
  - The PR adds a new dated candidate, `energy-transition-simulator/202612070939` (tree `d354fd5f`). It is a child of `202612070220`, which is unchanged, as is every other dated tree. `latest/` and the homepage still open `202612062324`.
  - #253 guard: "Protected release trees verified: 16", locally and in GitHub job 146544397668. The PR step finds 15 dated trees unchanged. GitHub checks on eedc63e9 all succeeded (preserve-grid-explorer, gate, size-guard), and the PR is mergeable and clean.
- Worktree /tmp/vk/build/wt/V2-G is a sparse checkout, because the disk is 98% full. Lane folder: /tmp/vk/build/V2-G.

## What changed: words only, in four files
| Where | 202612070220 | 202612070939 |
|---|---|---|
| The bar's first view button | Walk | Glide |
| View menu item | Walk (1) | Glide (1) |
| Controls help | Walk (1), Drone (2), Map (3). | Glide (1), Drone (2), Map (3). |
| Speed line | walk · 10 m/s · 36 km/h | glide · 10 m/s · 36 km/h |
| Rows-from-satellite hint | Walk (1) to walk between them. | Glide (1) to glide between them. |
| First person's help | V, or Walk, Drone or Map, to leave. | V, or Glide, Drone or Map, to leave. |
| LiDAR arrival line | Arrived (Walk) | Arrived (Glide) |

The four files are `overlay.html`, `mod/menu-bar.js`, `mod/walk-fps.js` and `mod/lidar-stream.js`. The button had no tooltip, and none is added.

Unchanged: the id `walk`, the mode key, MODES (pitch 80, zoom 18.5, 10 m/s), key 1 and the joystick. First person (View > First person, or V) and Drone View's Walk here (walk=1) keep their names and behaviour.

## Tests (each by its own summary line)
- Words-only check (`check_words_only.py`): "words-only check: PASSED". Undoing an explicit list of replacements gives back 202612070220's bytes exactly, and the other 124 files are byte-identical.
- Node twin (`test_glide_twin.mjs`, on TF7's harness): "glide twin: 17 passed, 0 failed" at 60, 20 and 2 frames a second.
  - Both builds are played frame for frame. Every mode, lit button, camera number and first-person state is identical.
  - walk=1 lands in first person with the page in its map view and Glide not lit.
- WALK-2's and TF4's node tests give the same results on both builds: controls 14/14, solids 9/9, nearest 8/8 (60, 20, uneven) and navigation 13/13 (60, 20).
- Browser run 2 (brun ticket 143, headless Chromium 390x844 with touch, routed): "17 passed, 1 failed".
  - These all pass: the words; the bar at 390x844, 360x800, 430x932 and 844x390; the Glide tap giving the same camera as the parent's Walk; 10.0 m/s in both; key 1; View > Glide (1); View > First person and its help; Glide tapped while walking; Walk here; no page errors.
  - The one FAIL is the same in the parent (finding 2).
- Browser run 1 (ticket 139): "12 passed, 6 failed", all from the harness (finding 1).
- Not run: WebKit, or a physical phone.

## Walk here still lands in the first-person walk
walk=1 with bearing 90 gives:
- first person on, started by walk-here.js, facing 90, eye 1.698 m;
- only first person lit, with Glide not lit and the speed line reading "map · 300 m/s" (the page stays in its map view);
- the Back to Drone View link shown.

The parent gives the same, and so do both builds in node.

## Findings
1. Headless Chromium keeps a mouse pointer resting at (0, 0), over the "File" title. After a touch tap opened View, a fake mouse move "entered" File, and the menu's desktop hover-to-switch opened File. This happened in run 1, in both builds, and stopped every later step. Run 2 parks the pointer over the map first, and guards each step on its own. not a vaccine: a behaviour of the test rig that only a browser run can see; the lesson is below.
2. Entering first person from the glide, at the default place on GE1's synthetic slope, leaves the eye at 2.92 m (parent: 2.81 m), and walk-fps says "eye 2.9 m (nearest the map allows)". Through walk=1 the eye is 1.698 m. The rename touches no first-person code, so this is left for a later walk lane and was not investigated here. not a vaccine: a camera behaviour that only a browser can show.
3. In the parent's run 2, the harness's last tap (Walk while walking) timed out after 15 s; the candidate's passed. This was not investigated. not a vaccine: a one-off in the test rig.
4. neural.py refuses binary files, so the pictures stay in /tmp/vk/build/V2-G/shots/ (the bar, the View menu, the Controls help, first person, Walk here). Reported, not worked around. not a vaccine: a tool rule.

## Follow-ups (not mine to do)
- V2-INT, once #261 is merged and served: pkgs/V2-G/pilot-walkhere.js.to-202612070939.patch (also in /tmp/vk/build/V2-G/HUNKS/). It changes one line in cosmic `tools/explore/theme/pilot-walkhere.js`, BUILD from 202612070220 to 202612070939.
  - `git apply --check` succeeds on cosmic main 25f97a28 and train/dv5b-pre.
  - With it, cosmic's `test_pilot_walkhere.py` gives "6 passed".
  - Recommended, so that Walk here arrivals see "Glide".
- IG5 / Z1, after the merge: dispatch drone-view-browser with what=walk and walk_build=202612070939, to see the candidate in WebKit.
- The owner: promoting a candidate to latest/ stays his call.

## Way back
`git revert -m 1 <merge of #261>`.

## Files
reports/V2-G-work/ holds:
- check_words_only.py, test_glide_twin.mjs (it needs TF7's tf7harness.mjs, which is in reports/WALK-2-work/), test_glide_run2.py and selftest_glide_eval.py (an offline check of the harness's checks);
- the node outputs, the browser logs for runs 1 and 2, the run 2 JSON, and the PR description.

## Lesson
In headless Chromium with touch emulation, a mouse pointer rests at (0, 0). Any hover-driven control under it, such as a menu that switches on hover, can react to the fake mouse moves that follow a tap. Park the pointer over a neutral area before touch tests, and guard each step so that one failure does not hide the rest.
