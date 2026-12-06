# I1 hunks (test only; nothing that ships)

## test_pilot_subfind.py.diff
Owner of the file: WP09 (who folded B02's tests; B02's builder has finished). Written by I1 on the coordinator's word (R3, REDS.md).
Purpose: B04's pose in the address writes #at=lat,lon,height,heading after one second of stillness, whatever the panel does.
Two checks that mean "opening SUBS writes nothing to the address" (lines 440 and 493 on train/4-pre 12013ea) compared the whole hash
and failed once that write fell inside the test (493 failed in the browser on 56ce7f9; 440 has the same race). The hunk compares the hash
with the at= key removed (helper _no_at). Every other key is still compared, and the recent-searches value is unchanged.
Base: train/4-pre 12013ea. Applies with: git apply /tmp/vk/build/I1/HUNKS/test_pilot_subfind.py.diff
Checked: py_compile; the helper on five hashes; A2's harness (/tmp/vk/build/I1/bin/subs_hash.mjs): after a tap on SUBS the hash differs only by
at= (equal without at=), and a q= written by the page is still caught. Browser: see REDS.md R3 (run on the next I1 group).

## Product hunks for Z1's train 4 gate reds (coordinator's rulings 21:58Z). Base: train/4-pre 5d8926e. Each applies alone with git apply.

### R4-pilot-hyperjump.js.diff (owner: WP12B's file; must ship)
The arrival row in the HUD's top strip ("<place> · 800 m away") never stands over an open card: hudArrived() leaves it empty
while a card is up (the card already names the place), and a card that opens later clears it (two MutationObservers on the
body's and the card's class/hidden). Nothing else changes: with no card open the row still shows on arrival.
Checks (A2 harness): /tmp/vk/build/I1/bin/tour_hud.mjs, after the place tour's Next: row shown at 0.3, 1.5, 4 and 10 s without the
hunk, never with it. Control /tmp/vk/build/I1/bin/tour_hud_control.mjs: card closed, a flight lands: row shown; card opened: row gone
(without the hunk the row stays: control fails as it should). test_pilot_hyperjump.py no-browser parts pass.

### R5-pilot-landmarks.js.diff (owner: WP16's file)
The Landmarks section goes after the Place tour section in the GO sheet (anchor p-sheet-h-places, was p-sheet-h-go), so
"Fly between places" is on screen at 390x844 without scrolling. One word.
Check, browser (I1 run 9, 21:56Z): head 5d8926e with this change, test_pilot_declutter.py::test_every_feature_still_reachable: 1 passed
(red in Z1's gate without it).

### R6-pilot-inspect-and-pilot.js.diff (owner: N3's files; pilot.js is a hot file, one line)
pilot.js: the 'depart' event carries instant: true when the move is instant (o.instant or reduced motion), additive.
pilot-inspect.js: no fold of the sheet or the card for an instant move: it folds only for a flight the person sees.
Checks (A2 harness): /tmp/vk/build/I1/bin/dark_fold.mjs (tap DARK in the sheet, then a scripted instant flyTo): sheet folds on 5d8926e,
stays with the hunk. N3's own headless/test_arrival_inspect.mjs: 23 checks passed with it; test_pilot_inspect.py node simulation 11 passed.
