# SHELL-1 report (lane IG6, owner addendum 65): a bulletproof shell, first steps

Built in cosmic, as the coordinator ruled after addendum 66. Nothing is pushed: three packages for I3, all on main 4ba6e44,
all for after the 03:00Z freeze. The design is in school/SHELL-1-DESIGN.md.

## Packages
- **SHELL-1a: cartridge isolation boundary** (pkg/SHELL-1a c4ba1a3; READY /tmp/vk/build/SHELL-1a/READY).
  - **What it does.** In pilot.js, work a cartridge hands the shell runs inside a boundary. A cartridge that throws while
    its script first runs, or 3 times in 10 s afterwards, is switched off by itself. Its layers stop drawing, its
    listeners stop being called, and one plain line says "<Name> module stopped; the rest is running".
    `PILOT.cartridges()` lists the cartridges and which are stopped.
  - **Headless proof** (A2's harness in node, no browser):
    - It fails on main: there is no `PILOT.cartridges`.
    - It passes on the branch: 7 checks.
    - Applied onto train 4c a3a7650, it fits cleanly, and the whole headless suite passes: 14 files, 0 failed, so no real
      cartridge is stopped by mistake.
  - **Still open.** The browser test for the start-fault case needs one more slot run. IG6's 3 runs are used; a grant was
    asked for and not yet given.
  - **This is a shell change.** Its pointer move needs a SHELL-1c record.
- **SHELL-1b: zero-cartridge boot test** (pkg/SHELL-1b 27ed593).
  - The shell alone starts, flies with W and draws the dark navigator grid, both in the browser (2 passed, phone-size
    Chromium) and headless (5 checks on main, on 4c, and on 4c plus 1a).
  - The shell already boots with nothing, so there was nothing to fix. The test now guards that. It fails on a mutant
    whose core leans on a cartridge.
- **SHELL-1c: a shell change is an event** (pkg/SHELL-1c 6d9af60).
  - drone_seal.py refuses a pointer move to a changed shell id unless the pointer carries a record: from, to, reason, and
    a ruling by the coordinator or the owner. A cartridge change stays routine. A rollback records itself.
  - The deploy gate checks the record against the previous generation's own manifest.
  - Tests: 39 passed. 5 of the 6 new tests fail on main.
  - Today's pointer stays valid.

## Not finished
- **ci.sh at priority 3** (with LINE_POINTS and PYLONS_FP) was queued at 01:46Z behind about 2.5 hours of work and had not
  run when I handed back. Logs: /tmp/ig6/ci3-*.log.
- **The one-door lint (M6)** is designed in SHELL-1-DESIGN.md but not built. The same goes for integrity on on-demand
  loads (B14's two lines) and the pilot.js split, which comes after the freeze.
- **Ventusltd/drone-view:** attached, nothing pushed. The coordinator then ruled that the code stays in cosmic.
