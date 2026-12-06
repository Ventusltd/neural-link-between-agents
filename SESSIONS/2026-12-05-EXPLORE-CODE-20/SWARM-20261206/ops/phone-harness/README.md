# T1 phone harness for Drone View (reusable by the flight testers)

Serves a local build of Drone View and drives it as a phone would: 390x844, touch, device scale 2, iPhone user agent,
real grid data. Nothing here edits product code. On the build machine it lives in `/tmp/vk/review2/T1/`.

## What is in it

| File | What it does |
| --- | --- |
| `bin/drv.py` | The shared driver. `serve()` builds `pilot/` with the theme's own `inject.py` into a temp folder and serves it on 127.0.0.1. `phone(p, block=())` opens a touch context; every outside request is fetched by Python through the agent proxy with normal TLS checks and cached in `cache/`, so reruns are quick and repeat exactly. `block=('substring', ...)` refuses matching URLs to force failure states. `show(pg, label)` lists the visible controls with position, size and a COVERED flag. `shot(pg, name)` writes `shots/<name>.png`. |
| `bin/drv.py` helpers | `read_state(pg)` (position, height, heading, speed, open panel, card, tap chip, note, HUD text; it only reads `PILOT`), `hav_km()`, and real touch gestures: `stick(ctx, pg, right, up, hold_ms)`, `rail(ctx, pg, up, hold_ms)`, `pinch(ctx, pg, start_px, end_px)`, `touch_drag(...)`. |
| `bin/explore1.py` | Opens the app and every category sheet; lists the controls. |
| `bin/journey.py <prefix>` | First pass: open, find a substation, grid Find, Next and Previous, climb and descend, every GRID layer off, phone Back. |
| `bin/extras.py` | Keyboard cover of the find fields, a tap outside an open sheet, grid data failure with every host refused. |
| `bin/final.py <prefix> <steps>` | Second pass, each flight followed to a standstill. Steps: `alloff dismiss goname fly tour zoom back fail`. |
| `bin/runA.sh` | Example of two runs in one browser turn. |

## Run it

One browser at a time, always through the lock:

    cd /tmp/vk/review2/T1
    /tmp/vk/build/bin/brun.sh <YOUR-ID> python3 bin/final.py myrun fly,tour > myrun.out 2>&1
    grep -v '^127.0.0.1' myrun.out        # drops the web server's request lines

Another tree: put `PILOT_THEME=<tree>/tools/explore/theme` in front. The default is `wt/`, a read-only worktree of
cosmic origin/main (dd15421). `wt-base1/` is tag base/1 (1c84d43), the tree the builders start from.
Your own screenshots folder: put `PILOT_SHOTS=/tmp/vk/fly/<ID>` in front; the default is `shots/` here.

A flight of your own, about ten lines:

    import sys; sys.path.insert(0, '/tmp/vk/review2/T1/bin')
    from drv import *
    from playwright.sync_api import sync_playwright
    srv, tmp, url = serve()
    with sync_playwright() as p:
        browser, ctx, pg, errs = phone(p)
        pg.goto(url, wait_until='load'); pg.wait_for_timeout(7000)
        stick(ctx, pg, up=1, hold_ms=4000)              # left thumb forward for 4 s
        print(read_state(pg)); shot(pg, 'my-first-shot')
        browser.close()
    srv.shutdown()

## Limits of this sandbox (not product defects)

- The proxy refuses gridatlas.globalgrid2050.com, ventusltd.github.io, the satellite and terrain tile hosts and both
  place geocoders. Grid data therefore arrives through the app's own raw.githubusercontent.com fallback, the ground is
  the stylised grid ("Imagery offline"), and place search by town or postcode cannot be judged here.
- A refused host fails at once. The 8 second wait a hung host causes on a real phone is not exercised.
- Headless Chromium has no on-screen keyboard. Keyboard cover is judged by geometry: an iPhone keyboard with its bar
  is about 336 px tall, so anything below y = 508 on an 844 px screen is taken as covered.
- Two cores shared with many builders: flights are slower than on a phone. Compare distances and states, not seconds.
- The queue for the browser lock was 5 to 15 minutes per turn on 6 December. Write the whole turn as one script, wrap
  each step in try/except with a screenshot, and check the syntax with `python3 -m py_compile` before you queue.

Logs of every turn: `/tmp/vk/build/<ID>/runs/`. Findings of this lane: `REVIEW.md` beside this file (in the ledger:
`reports/T1.md`). The scripts are also kept in the Neural Link ledger under `ops/phone-harness/bin/`, so the harness
can be rebuilt on another machine: copy them into a `bin/` folder, add a worktree of the tree to test as `wt/`, and
change the `T1 = Path(...)` line in `drv.py` and the `sys.path.insert` line at the top of each script.
