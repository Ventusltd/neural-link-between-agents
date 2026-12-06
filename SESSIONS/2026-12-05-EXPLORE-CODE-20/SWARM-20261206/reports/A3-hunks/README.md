# A3 hunks

One hunk, for the push holder (WP01). A3 edits no product repository.

## conftest.py.diff: a new file, tools/explore/theme/conftest.py

Owner: WP01 (the push holder decides when it lands). Made against wp01/train3 at 0be4eeb; it adds one file and touches no other, so it applies to any tree: `git apply /tmp/vk/build/A3/HUNKS/conftest.py.diff`.

Purpose: on the build machine a test may start a browser only inside the shared slot. Twice on 6 December a browser was started outside it by mistake (RELAY-1830: a -k filter does not keep out a test that uses a page fixture). With this file such a test fails at once, before any browser starts, with one sentence:

> This test starts a browser, and on this machine a browser may start only inside the shared slot. Run it through brun.sh, for example: /tmp/vk/build/bin/brun.sh <your id> python3 -m pytest -q <this test file> (a -k filter does not keep a browser test out; the rules are in /tmp/vk/build/RULES.md).

How it decides: "inside the slot" means this process, or one of the processes that started it, holds /tmp/vk/build/locks/browser.lock (or any browser*.lock there) open. No environment variable is involved, so nothing has to be exported and nothing can leak. Checked with stand-in tests and a stubbed launch, so that no browser could start while the guard was tried:

| Started how | Result |
|---|---|
| plain `python3 -m pytest` in an agent's shell | refused, the sentence above, once per browser test; tests that need no browser pass |
| brun.sh (ticket version) | runs |
| brun.sh as WP08 left it (`exec 9>lock; flock 9; ... 9>&-`) | runs |
| WP01's gate2.sh (`( flock 9; nice timeout pytest ) 9>lock`) | runs |
| START.md's fallback (`flock <lock> timeout 600 ...`) | runs |
| a machine with no /tmp/vk/build/locks (CI, a laptop) | the file does nothing |
| tools/explore/live/pilot_gate.sh (Playwright replaced by its stand-in) | green, 132 passed and 3 xfailed with and without the file |

It refuses in two places: before a test that uses a fixture named browser, page or context is set up, and inside Playwright's launch, launch_persistent_context, connect and connect_over_cdp once a test file has imported Playwright. On 0be4eeb 35 files in the folder start a browser: 31 in a fixture named browser; the other four (test_highway_rules.py, test_ide.py, test_pilot_compass.py, test_seethrough.py) launch elsewhere and have imported Playwright by then, so the second place catches them. None is left uncovered. A test that skips is never refused: skip marks are judged first.

Replay of RELAY-1830 on this tree, launch stubbed: `pytest test_pilot_keymap.py -k "not browser"` selects seven tests that use the page fixture; all seven are refused with the sentence, the four that need no browser pass.

Before it lands, know:
- It guards the theme folder only. tools/explore/swarm/test_swarm_browser.py and stand-alone scripts (smoke_live.py, base-path-browser.py, the flight scripts) are not covered; the same file can sit beside any of them.
- A command run under `brun.sh --gate` or `--hold` must take the lock for its browser steps (call brun.sh for each, as gate.sh does, or flock the lock as gate2.sh does). A bare pytest directly under --gate would be refused, rightly: it holds no lock.
- The switch for the push holder if the guard itself is ever at fault: `PILOT_BROWSER_SLOT=off`. If /proc cannot be read the guard lets the test run.
- Seen while testing, not caused by this file: on 0be4eeb `test_pilot_keymap.py::test_help_line_and_labels_are_not_hand_written` is red without a browser (pilot-arrival.js: a hard-coded key hint "(X)" in a label).
