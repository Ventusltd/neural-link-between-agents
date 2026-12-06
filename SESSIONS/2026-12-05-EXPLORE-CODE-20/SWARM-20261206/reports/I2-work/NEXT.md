# Next version (train 5): merge order, held files, what each step needs (I2, 21:50Z)

For whoever assembles train 5 (Z1 holds A1's role for the frozen train 4). Base: the train 4 tree Z1 ships
(train/4-pre at 5d8926e when this was written). On every step: ci.sh on the merged tree
(/tmp/vk/build/wt/L01/tools/explore/theme/ci.sh <tree>, or --trial <head> <branches...>), then A2's harness
(node /tmp/vk/build/A2/headless/run.mjs --strict, PILOT_THEME=<tree>/tools/explore/theme). Compare to the head's own
strict failures (on 5d8926e: 2 files, both waiting for B11).
Maps and evidence: /tmp/vk/build/I2/PILOTJS.md (pilot.js, pilot-ukpn.js, the debt), READY-FOR-A1.md, B08-RECUT.md.

## Settle first: the first-load code budget (test_pilot_static.py::test_photon_rule_file_sizes, 1,200,000 bytes)
On 5d8926e the page's code (pilot*.js, .css, .html) is 1,183,283 bytes. B06 alone takes it to 1,200,312 (312 over);
with N5 1,204,655. ci.sh --trial 5d8926e pkg/B06-recut 1b4ce35 a211910: head GREEN, then RED at B06 on this check only.
Every package below adds code, so train 5 cannot be assembled under this limit as it stands. Moving blocks from
pilot.js into modules (PILOTJS.md, the debt) does not help: every module loads at first paint. Choices, for the
coordinator (and, as it is the owner's photon rule, for the owner):
  (a) load the modules not needed at first paint on demand (largest: pilot-compass.js 61 kB, pilot-lightning.js 60 kB,
      pilot-estate.js 58 kB, pilot-hyperjump.js 55 kB); a design lane of its own;
  (b) minify what is served (the build copies sources byte for byte today);
  (c) raise the limit, with the owner's word.
Until one is chosen, B06 and everything after it is red on ci.sh.

## Order (each step names what it needs)
1. B06, pkg/B06-recut b30258e (the satellite ground). Merges clean on 5d8926e; red only on the budget above.
   Browser: test_pilot_tiles.py (4 passed on 1661c36), then test_pilot_stick.py, test_pilot_law.py, test_pilot_flyhere.py.
2. N2 (height and the pinch), pkg/N2 8f0201b, as INDEX point 49 says: first V1's /tmp/vk/build/V1/HUNKS/pilot.js.before-N2.diff
   (puts the rail line back to base/3's form, taking out WP28's optional (b) 7609de0; N2's side stands, INDEX 29),
   then python3 /tmp/vk/build/N2/HUNKS/apply_hot.py <tree> (pilot.js and pilot.html). Never N2's old pilot.js.diff.
   Checks: node test_pilot_height.mjs (42 passed in I2's trial with the rail resolved to N2); browser test_pilot_height.py,
   test_pilot_zoomout.py.
3. A4 (the map's hand from high), pkg/A4 29b8985, on N2's pinch. Its pilot.js frame line moved one line down: wait
   for A4's own word on its hunk (coordinator, 20:45Z).
4. N5 (the hand and the frame), pkg/N5 1b4ce35 + /tmp/vk/build/N5/HUNKS/pilot.js.diff + its stick hunk (V1: yes).
   On 8cfcb06: merge and hunk clean, ci.sh GREEN, harness identical to the head.
5. N3's law, replaced: V1's pair in one step, pilot.js.law-limit.diff and pilot-inspect.js.cap-height.diff (N3's own files
   and seven hunks are already in train 4 as 12013ea, without its law hunk). Check: pkg/V1
   headless/reviews/test_inspect_limit.mjs, 3 passed. Note for A8: H36 looks for the sheet's fold only in
   pilot-sheet.js; N3 folds it from pilot-inspect.js (FOR-A8.md, second item). Red on ci.sh until A8 widens H36.
6. D5, pkg/D5 a211910, as a git merge after N5 (the plain diff fails at pilot-repd.js:365; three-way clean).
   On 8cfcb06 after N5: ci.sh GREEN.
7. D1 (UKPN back-off), pkg/D1 db7b542, after N5. No collision in pilot-ukpn.js (PILOTJS.md); with N5 on 5d8926e
   ci.sh GREEN. Its "timeout" red is not D1's (coordinator, 21:40Z: WP14's fetch gate).
8. A7's hunk 5 (the secondaries in view), cut again on top of N5 and D1 (it meets N5's nearest-list cache).
9. B11 whole: A7 cuts t4/B11-whole on the candidate (pkg/B11 ef4c6d3, its pilot-grid.js hunk, A7's diff, pkg/A7 6480dc4)
   as one branch, all or nothing (RELAY-1939 ruling 4). test_pilot_hwy_perf.py's fix2 check must accept
   evenShare('zoom-wide') (RELAY-1930). Gate with A2's test_wide_kinds.mjs in both views (RELAY-1948).
10. D2, t4/D2 73491bd (I2's cut on 96d3e43; not in train 4). Re-check on the new head; it clears the two legibility reds.
11. D3, pkg/D3 c42137a (the overview map on CARTO dark) + its hunk for WP06's live_urls.json
    (/tmp/vk/build/D3/WP06-live_urls.json.hunk.diff). Not yet trialled by I2.
12. B08 LAST (coordinator, INDEX 29): t4/B08-recut 790b536 re-cut by I2 on the head after step 11, with the fixes proved in
    the trial (PILOTJS.md "B08 lands last": declarations for N2's height:down, WP16's landmarks events and group,
    WP12B's hyperjump bridge made literal, gridOn beside WP15B's gridHas, lines3d version 2.1) plus declarations for
    whatever steps 1-11 add, and its ratchet set to that tree's pilot.js line count. Needs A8's one word (qa-probe
    group 'ui', FOR-A8.md) and A2's self-check change (FOR-A2.md). Browser: test_pilot_gridoff.py (its palette fixed in
    790b536; rerun queued as I2's run 2 of 3).

## Held files (one writer at a time)
- pilot-grid.js, pilot-lines3d.js: held for t4/B11-whole (coordinator, 20:45Z).
- pilot-ukpn.js: N5, then D1, then A7's hunk 5.
- pilot.js: B06, N2 (via V1's before-N2 hunk), A4, N5, V1's law-limit, then B08 last. B08's ratchet counts all of them.
- inject.py: B08 replaces the module tuple with the order read from pilot.html; any package that edits the tuple
  (D2 does) lands before B08, and B08's re-cut keeps its own side.
