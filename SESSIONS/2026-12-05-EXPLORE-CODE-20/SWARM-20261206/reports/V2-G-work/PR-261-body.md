The owner, 7 December 2026 (order VR-2, lane V2-G), asked whether the Grid Explorer bar's Walk button, which is really a 10 m/s glide, should be renamed. His answer: **"4. Glide"**.

This adds a **new dated candidate**, `energy-transition-simulator/202612070939`, a child of `202612070220` (merged in #259). Every dated tree already in main is untouched. `latest/` and the homepage still open `202612062324`.

**What changes for the person: only words**

| Where | 202612070220 | 202612070939 |
|---|---|---|
| The bar's first view button (right end of the menu bar) | Walk | Glide |
| View menu item | Walk (1) | Glide (1) |
| Controls help | "Walk (1), Drone (2), Map (3). ..." | "Glide (1), Drone (2), Map (3). ..." |
| Speed line (View menu) | walk · 10 m/s · 36 km/h | glide · 10 m/s · 36 km/h |
| Rows-from-satellite hint | "Walk (1) to walk between them." | "Glide (1) to glide between them." |
| First person's help | "V, or Walk, Drone or Map, to leave." | "V, or Glide, Drone or Map, to leave." |
| LiDAR arrival line | "Arrived (Walk): ..." | "Arrived (Glide): ..." |

The button had no tooltip, and none is added.

**What does not change.** These stay as they are: the button's id (`walk`), the mode key, `MODES` (pitch 80, zoom 18.5, 10 m/s, or 30 with Shift), key 1, the joystick, and everything that modules and tests find by id. First person keeps its name and its behaviour: View > First person (or V), eye at 1.7 m, a 1.4 m/s walk and a 6 m/s run. Drone View's "Walk here" (`walk=1`) still opens first person, never the glide.

**Files.** Only `overlay.html`, `mod/menu-bar.js`, `mod/walk-fps.js` and `mod/lidar-stream.js` differ from 202612070220. The changes are words and comments, plus the one expression that prints "glide" for the mode key `walk`. Also changed: `energy-transition-simulator/index.html` (one line in the versions list), `PRESERVATION.md` (appended) and `protected-releases.json` (identity appended: tree `d354fd5f`).

**Tests**
- Words-only check (`check_words_only.py`, no browser): "words-only check: PASSED". Undoing an explicit list of replacements in the four files gives back 202612070220's bytes exactly. The other 124 files are byte-identical.
- Node, using TF7's harness (the build's own overlay movement block and walk-fps.js, on a stand-in map): "glide twin: 17 passed, 0 failed" at 60, 20 and 2 frames a second.
  - One scripted session is played on both builds, frame for frame: the bar's button, W, Shift, keys 1, 2 and 3, the joystick with a cancelled touch, first person, walking, and the bar's button pressed while walking.
  - At every step, every mode, lit button, camera number and first-person state is identical in the two builds.
  - walk=1 (walk-here.js) lands in first person, facing the bearing. The page stays in its map view and Glide is not lit.
- WALK-2's and TF4's node walk tests give the same results on both builds: controls 14/14 (60, 20, uneven), solids 9/9, nearest 8/8, navigation 13/13 (60, 20).
- Headless Chromium, 390x844 with touch, network routed locally (GE1's routing), on a read-only snapshot of this head's bytes (eedc63e9), against 202612070220:
  - **Browser run 2** (brun ticket 143, 10:05 to 10:09Z by the machine clock, harness `test_glide_run2.py`): log line "17 passed, 1 failed".
    - Words. The bar reads Glide, Drone, Map (parent: Walk, Drone, Map). The button has no tooltip. The View menu reads "Glide (1)", "Drone (2)", "Map (3)", and "First person" keeps its name and tooltip. The Controls help reads "Glide (1), Drone (2), Map (3)." (parent: "Walk (1), ...").
    - The bar fits at 390x844, 360x800, 430x932 and 844x390: after About, inside the screen, no overflow.
    - Glide tapped by touch: pitch 80, zoom 18.5, the button lit, "glide · 10 m/s · 36 km/h". The parent's Walk gives the same camera with "walk · 10 m/s · 36 km/h". With W held, both glide at 10.0 m/s (each frame's move over its capped frame time). The LiDAR arrival line says "Arrived (Glide)" (parent: "Arrived (Walk)").
    - Key 1 (after key 3), and a touch tap on View then "Glide (1)" (after key 2), both give the glide, and the menu closes.
    - View > First person by touch taps: first person comes on, and its help says "First-person walk" and "V, or Glide, Drone or Map, to leave". Glide tapped while walking: first person goes off and the glide comes on, as before.
    - **Walk here** (walk=1, bearing 90, back): first person, started by walk-here.js, facing 90, eye 1.698 m. Glide is not lit, the page stays in its map view ("map · 300 m/s") and the Back to Drone View link shows. The parent behaves the same (first person, 90, eye 1.698 m, only first person lit). No page errors.
    - **The one FAIL is the same in the parent.** Entering first person from the glide, at the default place on GE1's synthetic slope, leaves the eye at 2.92 m (parent: 2.81 m), and walk-fps itself says "eye 2.9 m (nearest the map allows)". Through walk=1 the eye is 1.698 m in both. The rename touches no first-person code (the node twin is frame-identical), so it is noted for a later walk lane and not changed here.
    - In the parent, the harness's last tap (Walk while walking) timed out after 15 s. The candidate's passed.
  - **Browser run 1** (ticket 139): "12 passed, 6 failed", all six from the harness, in both builds. Headless Chromium keeps a mouse pointer at (0, 0), over the "File" title. After a touch tap opened View, a fake mouse move "entered" File, and the menu's desktop hover-to-switch opened File, so the later steps did not run. Run 2 first parks the pointer over the map and guards each step on its own.
  - Pictures, which stay on the lane's machine because the record refuses binary files: the bar, the View menu, the Controls help, first person and Walk here at 390x844.
- Not run in WebKit or on a physical phone.

**Guard.** `check_grid_explorer_releases.py` reports "Protected release trees verified: 16". The PR step (no dated tree in main changed) passes locally: 15 dated trees unchanged.

**Drone View's Walk here** still points at 202612070220 (cosmic main 25f97a28). Once this pull request is merged and served, a one-line hunk switches it to 202612070939. That hunk is for V2-INT; with it, cosmic's `test_pilot_walkhere.py` gives "6 passed".

**Way back.** `git revert -m 1 <merge commit>` removes the folder, its versions-list line and its identity. Nothing else points at it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015ELZDE6TmnksKXryh91ALT
