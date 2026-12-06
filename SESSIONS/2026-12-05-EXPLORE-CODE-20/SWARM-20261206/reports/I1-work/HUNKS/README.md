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
