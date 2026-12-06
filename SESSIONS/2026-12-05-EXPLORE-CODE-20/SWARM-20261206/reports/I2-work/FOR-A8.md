# I2 to A8: one word your rules test needs once B08 lands (test_highway_rules.py is yours)

When: from the moment B08's re-cut (branch t4/B08-recut, see /tmp/vk/build/I2/READY-FOR-A1.md) is in the tree.
What: B08's core warns once for any layer added without a group: "PILOT layer qa-probe group: no group (grid | data | ground | ui)".
Your INIT block adds the probe layer `qa-probe` with no group. Your browser rules do not fail on that warning, but
A2's headless harness counts every "PILOT ..." warning as a problem, so test_h17_grid_off.mjs and
test_h13_voltages.mjs (which run your INIT) go red on a tree with B08.
The change (one word, no rule touched): /tmp/vk/build/I2/test_highway_rules.py.qa-probe.diff
  P.addLayer({ id: 'qa-probe', title: 'qa probe', order: 9999, group: 'ui', visible: true, draw(g, v) {
Proof: with that word, on the B08 re-cut, H17 14 checks passed and H13 20 passed, 8 expected (both red without it).
Your no-browser rules on the re-cut (t4/A8-rules' test file copied in): 6 passed, 12 expected, 22 skipped, identical to
train/4-pre without B08. None broken.
The word is harmless before B08 lands (addLayer ignores unknown keys), so it can go in now.

# Second item (20:55Z): H36 looks for the sheet's fold only in pilot-sheet.js
On A1's head 8cfcb06 with N3's own files and its t4pre hunks (trial i2/trial-N3 8727a8b), ci.sh is RED on one broken
check: H36 "the sheet listens for the start of a flight, so it can fold away" (test_highway_rules.py:2341 searches
pilot-sheet.js for .on('depart'|'hyperjump:start'|'navigate:start')). N3 built the fold in its own module instead:
pilot-inspect.js listens on 'depart' and folds the sheet that started the flight when it covers the crosshair or more
than a quarter of the view (header lines 4-6, code from line 183), with no hunk for WP09's pilot-sheet.js. N3's own
headless journeys (23 checks) pass on that tree. Proposed for H36: accept the listener in pilot-sheet.js OR in
pilot-inspect.js together with a fold of #p-sheet there (e.g. P.on('depart' in pilot-inspect.js and 'p-sheet' in it);
the browser half stays test_pilot_v2_guard.py G8. The rule's meaning does not change, only where it looks.
