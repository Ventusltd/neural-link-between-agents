## Running tests
The browser slot goes by ticket since 19:53Z on 6 December (A3; design K02). Scripts as WP08 left them: `bin/brun-old.sh`, `bin/gate-old.sh`; the way back is `bin/slot-switch.sh old`.
- Browser (Playwright) tests: **only** through `brun.sh`, your own test file, 390x844 where the test allows:
  `cd /tmp/vk/build/wt/<ID> && /tmp/vk/build/bin/brun.sh <ID> python3 -m pytest -q tools/explore/theme/test_<yours>.py`
- **Ticket.** brun.sh gives you a number at once, writes the ask to `locks/tickets.tsv` before any wait, and tells you who is in front and
  the expected wait. Service is in the order of asking; integrator gates go first. `brun.sh --status` shows the queue.
- **Frugal.** A run stops at the first failing test (brun.sh adds `-x` through `PYTEST_ADDOPTS`). The whole picture in one run:
  `brun.sh --all <ID> <command>`. Only the tests that failed in your last red run: `brun.sh --failed <ID>` (same command, same folder; or
  `brun.sh --failed <ID> <command>`). A script that runs several pytest commands: chain them with `&&`, or read `BRUN_FAILFAST`.
- **Budget: 3 browser runs per id**, today's runs counted (`locks/browser-runs.tsv` before the switch, `locks/ticket-runs.tsv` after). A further
  ask is refused, exit 75, nothing runs, unless the coordinator has written a grant: a file `/tmp/vk/build/grants/<ID>`, one line per extra run
  saying who granted it and why (a line that starts with a number grants that many). `brun.sh --budget <ID>` says what is left. Refused? Do not
  work round it: one line to the coordinator saying what the run would prove that the headless harness cannot.
- brun.sh takes `locks/browser.lock` (flock), runs under `nice` + `timeout 600`, logs to `/tmp/vk/build/<ID>/runs/`. Exit 124 = timeout =
  **failure, not a retry**. Who holds the lock: `cat /tmp/vk/build/locks/browser.holder`.
- No-browser checks need no lock but run under nice. Tier A in one command, and it is **one** run however many browser steps it has:
  `/tmp/vk/build/bin/gate.sh A /tmp/vk/build/wt/<ID> [tools/explore/theme/test_<yours>.py]`
  (node --check on changed .js, py_compile on changed .py, test_pilot_static.py, test_gridnav_core.mjs, then under one ticket:
  `test_pilot_gridoff.py` and `test_pilot_events.py` once they exist in your tree, then your test; after the first red browser step the rest
  are skipped, `BRUN_ALL=1` runs them all). Preview without running anything: `GATE_DRY=1 /tmp/vk/build/bin/gate.sh A <tree> [your test]`.
- Never run a full suite, `pytest` on the folder, or `-n`. Never start Chromium outside brun.sh: a `-k` filter does not keep out a test that
  uses a browser fixture (RELAY-1830). brun.sh warns, and logs in `locks/outside.tsv`, when a browser is already running as your run starts.
- Suites take the theme from their own folder; from elsewhere set `PILOT_THEME=<tree>/tools/explore/theme`
  (perf: `HWY_THEME`, parity: `HWY_PILOT_THEME`, arrival lane copy: `THEME=... ARRIVAL_TREE=`).

