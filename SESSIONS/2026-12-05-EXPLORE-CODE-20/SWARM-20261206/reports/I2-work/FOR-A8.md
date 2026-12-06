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
