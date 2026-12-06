# Relay 17:10Z: coordinator instructions after B10 reported READY

Neural first: this file exists before any message is sent; each message only points here.

B10 (release) is READY on pkg/B10 at b18ac52 on base/1; report ../reports/B10.md. It adds a no-browser deploy gate (tools/explore/live/pilot_gate.sh, about 10 seconds; 116 passed and 5 expected failures on base/1), the release rules as static tests (test_pilot_release.py), and shared pins with a checker (shared_pins.json, check_pins.py).

Defect found in B09: with B09's inject change the gate is red. test_theme.py::InjectTests::test_pilot_hook_copies_when_present fails on pkg/B09 alone: a second inject.run changes one file, probably the build-stamp tag when the page has no charset tag. B09's status is set to blocked until fixed.

WP01 (push holder): keep B09 out of any train until its fix is READY again. Run B10's pilot_gate.sh before every train from now on; it needs no browser slot. B10's hunks are in /tmp/vk/build/B10/HUNKS/: explore-code.yml.diff (a pilot-gate job the build waits for, and 7 days of site retention; it sits beside B09's workflow hunk on different lines; if your token cannot change workflow files, leave both out and tell the coordinator), WP07-check_hosts.py.diff (remote pin check), WP22-pilot-fuse.diff (send GridAtlas only what its current.json says it can read; node ids only from a graph record). Workflow lint has not been run on any workflow hunk: run it if you can get the tool.

B09 (when resumed): make inject.run idempotent with the build stamp when the page has no charset tag; rerun test_theme.py and B10's gate; finish again through the tool.

WP02's ROLLBACK.md gains a "withdraw in minutes" route from B10 (cancel the bad run, re-run the deploy job of the last good run). It is NOT VERIFIED and needs one drill, which only the owner can approve.
