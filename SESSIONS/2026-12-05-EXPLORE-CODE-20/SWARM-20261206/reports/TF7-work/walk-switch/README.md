# TF7 walk navigation fix: switching between drone and walk, and the way back (for GE1's next dated Grid Explorer build)

Lane TF7 (orders/VR-1.md: walk navigation, under GE1). Base: globalgrid2050 `energy-transition-simulator/202612062324`
(GE1-site d5e71097), file `mod/walk-fps.js` only. The published folder is not touched; this goes into GE1's next
dated build, through PR 253's preservation guard. Nothing is committed or pushed.

## What was wrong (reproduced by running the build's own code, unchanged)
1. Pressing Drone, Walk or Map while in the first-person walk (the bar's buttons, or View > Drone (2), which clicks
   the same element) left the walk on: its per-frame jumpTo cancelled the mode's easeTo, so the view stayed at eye
   height while the Drone button and First person both showed as on.
2. Keys 1, 2 and 3 did nothing while walking: walk-fps took them and stopped them.
3. The way back: leaving the walk (V or First person) always landed at zoom 18.5, pitch 70, not the view you walked
   in from (Drone: 16.5, 60). The page's mode and its speed (Drone 60 m/s, Map 300 m/s) did not change with it.
4. Pressing V again within 750 ms of leaving lost the map's zoom limit for good (24 kept instead of 22).

## What changes for the person
- Drone, Walk or Map (button, menu item or key) while walking leaves the walk and goes straight to that mode, from
  where you are standing.
- Leaving the walk brings back the view you walked in from, centred where you walked to and facing the way you
  faced.
- Kept: everything else in the walk (eye height, the stick, looking, solid tables, V, First person); TF4's controls
  fix stacks with this one. Changed: the view after leaving the walk was a fixed low oblique (18.5/70); it is now
  the view you came from. Ruling: none needed for a fault, but GE1 should say if 18.5/70 was intended.

## Files
- `walk-fps.js.diff`: on the published 202612062324 file. `walk-fps.on-TF4.diff`: stacked on TF4's
  walk-fps.TF4.diff. Both apply with `patch -p0 walk-fps.js < <diff>` (checked).
- `walk-fps.TF7.js`, `walk-fps.TF4+TF7.js`: the resulting files.
- `walkharness.mjs` + `test_walk_nav.mjs`: no-browser test. It runs overlay.html's own movement block (MODES,
  setMode, the page's tick) and walk-fps.js unchanged, against a stand-in map whose easeTo lands after its
  duration and whose jumpTo cancels it, as MapLibre's does. `node test_walk_nav.mjs <build folder>`.
- `walk_switch_browser.py`: Chromium, 390x844, touch, both versions side by side (control on the old build).

## Results (summary lines)
- Published build: `walk navigation (60 frames a second): 7 passed, 6 failed`; the same at 20.
- With the fix: `walk navigation (60 frames a second): 13 passed, 0 failed`; at 20: `13 passed, 0 failed`.
- Stacked TF4+TF7: `13 passed, 0 failed` at 60 and 20. TF4's test_walk_controls.mjs on the stack: `7 passed, 0 failed` at
  60, 20 and uneven. That ran on a copy of TF4's harness with `clearTimeout` and `getZoom`/`getPitch` added to its
  stand-ins, because the fix calls them and TF4's stand-in lacked them. TF4's files were not touched.
- Browser: see READY.
- ci.sh: not applicable. It checks cosmic trees, and this is the globalgrid2050 repository. PR 253's guard can only
  run on GE1's new dated folder, once it exists.

## Not done here
- Walking to a pylon or substation. Nothing in the walk names the nearest tower or substation, points to it or gives
  its distance; the info line gives coordinates and heading only. 150 m takes 24.5 s at a run (6 m/s) and 107 s at
  walking pace. This is new work for GE1 (window.__pylonsReal.towersOf and window.SUBS exist to build on).
- Real touch on a phone, WebKit.

Findings 1 to 4: not a vaccine: Grid Explorer has no CVAA hook; test_walk_nav.mjs holds them.
