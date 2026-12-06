# GA-S14: GridAtlas's tests/ and the WebKit probes (mobile testing)

Lane GE1. Read at GridAtlas origin/main 8a36eba8, after its AGENTS.md. Read-only.

## 1. What it is

- `tests/` holds just one file, `tests/g203-03-gps-camera.test.mjs`. It is a plain Node test that cuts the GPS handlers out of the real candidate cartridge source, runs them against a fake clock, a fake map and a fake `navigator.geolocation`, and checks the rules in order: one watch only, no cached fix, a poor or stale fix never moves the camera, a pinch or drag pauses follow, an old watch's callback is refused. It needs no browser.
- The real mobile testing is elsewhere:
  - `tools/proofs/*.browser.mjs` covers Vicinity A4, every layer click, all controls, deep links, the arrival sweep and Lightning.
  - `tools/custom-domain/base-path-browser.py` is the base-path probe at 390x844 with touch, in `chromium` or `webkit`.
  - `tools/satnav/*-browser.py` are the SatNav handoff probes.
- `.github/workflows/202608312212-cartridge-proof.yml` runs these in CI:
  - Vicinity proofs as a `browser: [chromium, webkit]` matrix;
  - layer clicks and controls at `width: [1440, 393]`;
  - screenshots and receipts uploaded as artifacts.
  - A comment there says an Android-sized Chromium is "an emulation, not a physical-device claim".

## 2. Why it exists

Two things went wrong before.

- A green desktop Chromium run did not prove that the page worked on an iPhone. Safari is WebKit, and it behaves differently on exactly the points that break phones: redirects, CORS refusals, a request that never settles, and gestures.
- Exit codes alone lied. The base-path probe's history (commits 07197c9a to 7425d712) shows four problems:
  - a missing DuckDB extension looked like a failed feature until "not run" got its own exit code (3, never a pass);
  - a WebKit page hung for 30 minutes until every wait was bounded and each page got its own process with a 300 s limit;
  - in WebKit the follow-up of a routed 301 never settled, so the old address is now made to fail at the network level, which is what Safari reports as "Load failed";
  - each probe also loads a control (the old V9.197 composition) that must FAIL. That proves the probe can see the defect at all.

All of this was written the day the CNAME went on. That same redirect is what removed the pylons from Grid Explorer.

## 3. The invariant

A mobile change counts as proven only when it has passed in WebKit and in touch Chromium at a phone size, through the page's own code, with bounded waits, and with a control run showing that the old build fails the same check.

## 4. Drone View and Grid Explorer today

- Drone View keeps this only in part.
  - cosmic's `tools/explore/live/smoke_live.py` has a `webkit-phone` profile (iPhone 13, 390x844), next to Chromium desktop, phone and slow-phone profiles.
  - But the per-feature suites, `tools/explore/theme/test_pilot_*.py` (with `conftest.py`), are Chromium-only.
  - None of them loads a control build that must fail.
- Grid Explorer (globalgrid2050 `energy-transition-simulator/`) had no mobile probe at all. That is how the September overlay lost every line and pylon in Safari with nothing on screen.
- My fix's own check (`/tmp/vk/build/GE1/test_ets_pylons.py`) does follow the control pattern: the September build must show 0 lines while the new one draws towers. But this build machine has only Chromium in `/opt/pw-browsers`, so it is not yet a WebKit pass. Unknown is not zero.

## 5. A test that would have caught it

Add a `webkit-phone` run of the Grid Explorer and Drone View probes, with the old address failing at the network level as GridAtlas does it:

```
# probe outline (Python Playwright), run for engine in [chromium, webkit]
ctx = browser.new_context(viewport={'width':390,'height':844}, is_mobile=(engine=='chromium'), has_touch=True)
page.route('https://ventusltd.github.io/gridatlas/**', lambda r: r.abort('failed'))   # Safari "Load failed"
page.goto(LIVE_URL + '?lon=-1.7611949&lat=51.1871717')                           # a mapped 132 kV vertex
page.wait_for_function("Object.keys(__pylonsReal.lines).length===3", timeout=60000)  # bounded
assert all(n > 0 for n in page.evaluate("Object.values(__pylonsReal.lines).map(a=>a.length)"))
assert page.evaluate("__pylonsReal.count()") > 0
# control: the previous live build must FAIL the same assertions, or the probe proves nothing
```

In CI: `strategy.matrix.browser: [chromium, webkit]`, each page in its own process with a hard time limit, exit 3 for "not run", and screenshots uploaded. Run it on every pull request that touches a dated folder, and again after each Pages deploy against the served address.
