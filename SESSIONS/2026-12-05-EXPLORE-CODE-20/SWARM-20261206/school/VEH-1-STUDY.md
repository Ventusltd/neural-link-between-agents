# VEH-1: why Drone View stayed in one small area, and a national gear on JOY-1's accelerator

Lane VEH-1, 7 December 2026 (machine clock, UTC). Order: orders/VEH-1.md (owner addendum 78, 10:45: "I want an ultra fast
vehicle that can move around at national scale not be stuck in one tiny area"). Every number below comes from a named
file at a pinned commit or from a run named here. Code read with `git show` only (cosmic main 25f97a2; pkg/JOY-1 448f4dd,
whose files equal main's for everything read here except pilot-layers.js); /home/claude/cosmic was never checked out.

## For the owner, in five lines
- What kept you in a small area was the speed rule, not the data: the top speed is tied to your height, nothing ever
  climbs by itself, so holding the round button at 320 m tops out at 576 km/h, about 9 km a minute.
- The new national gear: keep holding the round button past its 4 s and the view climbs as it speeds up, up to a viewing
  speed of 72,000 km/h at 50 km, with the ground always moving at a readable rate. Let go and it comes down where the
  crosshair was pointing.
- Measured: Thorpe Marsh to Cleve Hill (285 km) in 30 s; Land's End to John o' Groats (969 km) in 65 s; it lands within
  about 200 m of the point you aimed at (31 to 220 m in four runs).
- The speed is labelled a viewing speed, not an aircraft's; a line under the top bar says the region and the nearest line.
- Still to fix (FLY-1's lane): the picture goes dark for 2 to 4 s while it climbs, until the coarse photographs arrive.

## 1. What actually keeps Drone View in a small area (cosmic main 25f97a2)
Ranked by effect, each with its lines (pilot.js unless named):
1. **The speed law ties the top speed to the height and cuts anything faster, every frame.** `LAW.cap` (1347-1352): a
   quarter of the height a second, at most 250 m/s, a twentieth of the height above 5 km; FAST held doubles it under the
   floor max(160 m/s, 0.38 x height). `LAW.step` (1370-1375) first does `v = min(speed, cap(agl, FAST))` (1371), so no
   speed above the FAST top for the current height survives a frame. At the owner's 320 m: 80 m/s with the stick, 160 m/s
   with FAST. Owner rule H23 (a small push at 100 m stays under 20 km/h) lives in this law; it stays.
2. **Nothing climbs by itself.** The "FAST climbs" floor (1415: above 160 m/s keep the ground 2.5 s of travel below) can
   never be reached by a speed the law allows: FLOOR_K 0.38 is under 1 / 2.5 = 0.4 (the comment at 1334-1335 says so on
   purpose). JOY-1's accelerator (pilot-stick.js 448f4dd: ACCEL_S 4 at line 122, top `LAW.cap(agl, true)` at 493) therefore
   flies at the height it starts at: 136 m/s after 3 s and 160 m/s from 4 s at 320 m, for as long as it is held.
3. **The only ways out were a second thumb or a jump.** The climb rail (1407-1408: 0.6 of the height a second above 600 m,
   no ceiling but MAXALT 1,000 km at 149) lets FAST rise to a tenth of the height a second, but nothing stops the climb
   short of space. The GO bar (pilot-goto.js), the hyperjump and navigate (pilot-hyperjump.js header 7-11: over 50 miles
   a supersonic arc, London to Glasgow about 2.9 s at 'hyper') and the zoom out (pilot-zoomout.js, PILOT.overview) all fly
   to a chosen place: none is steered on the way, and a touch cancels them. A module's own cruise (PILOT.steer, 1447-1454)
   is capped at FASTV[3] = 2,500 m/s (1451) and 600 m/s2 of acceleration (1401-1403), and any stick input cancels it.
   The highway's STAR pose (pilot-highway.js 17, 57: 900 m, pitch -28 degrees) is a place to look from, never a motion.
4. **Not the data.** The grid layers load national files (pilot-grid.js 25-29: GridAtlas atlas-v9, 4,106 lines of
   400 kV and 2,935 of 275 kV, on by default, 132 and 66 kV when switched on, 5,800 substations); the imagery and the
   terrain follow the camera anywhere (tileWindow, demAt). Only the old place layer is local (places.json: lines within
   6 km of a tour place), and the grid module draws the national network over it. The UKPN secondaries cover only their
   own box (pilot-ukpn.js COVER), which is the data's own extent.
5. **Not the dark navigator.** Its focus radius (pilot-dark.js 123-127: min(40 km, max(chosen, 8 s of flight, 1.6 x
   height))) applies only while DARK GRID is switched on (off by default, line 116), and the Grid Highway turns its
   vignette off (pilot-highway.js 74). At height it fades the screen beyond 40 km; it never stops travel. Its look is IG4's
   and is untouched.
6. **What you see on the way: the imagery window ends short of the screen.** The fine window is 5 x 5 tiles at the zoom for
   the height (zFine 310; tileWindow 314-323; 3 x 3 at z15 and finer on a phone, plus a 5 x 5 z13 cover below 3 km,
   326-331), centred a little ahead. Beyond it the ground is #020507 (drawSky 1077), with the stylised grid only while
   fine tiles are missing (1164). At 320 m and pitch -0.3 the screen reaches the horizon, about 60 km, and the windows end
   about 7 km out: a black band. Climbing, each zoom needs a new window, and the fallback only looks up to coarser cached
   tiles (tileAncestor 287-293), so the ground goes black until the new tiles land. That is FLY-1's subject (addendum 77).

## 2. Measured today: how far 60 s gets you, and what you see (browser run 1)
Headless Chromium at 390x844, device scale 3, touch, mobile; brun.sh ticket 164 (226 s); script
/tmp/vk/build/VEH-1/measure/veh_measure.py, results /tmp/vk/build/VEH-1/out/run1.json, pictures in out/shots/. The round
button and the rail pressed with real touch (CDP Input.dispatchTouchEvent). Imagery: one fixed 256 px JPEG for every tile
through an in-page throttle (6 at once, 350 ms each: a slow phone link), GridAtlas files from the local clone, every other
host refused. The host was loaded (load average 14.4 to 14.7 on 2 cores): 10.6 to 13.1 frames a second, and because the
core caps a frame's step at 0.05 s the simulation ran at about half the clock's speed. Distances are given against the
simulated time, which is what a phone at 20 or more frames a second would see in real time.

| Start: Thorpe Marsh, 320 m, heading for Cleve Hill | Moved | Top speed, height | Ground with no imagery | Frame work p50 / p95 |
|---|---|---|---|---|
| Round button held (base 448f4dd) | 1.2 km at 10 s, 2.8 km at 20 s, 4.4 km at 30 s; 160 m/s, so about 9 km in a full minute | 576 km/h at 320 m | 4.4 % mean, 6 % worst: the band beyond the window | 11.6 / 33.6 ms |
| Rail fully up and the round button, two thumbs (base) | 417 km in 18 s, overshooting Cleve Hill by 132 km | 360,000 km/h at 1,000 km (the ceiling) | 41.6 % mean, over half the screen for 9.7 s | 9.3 / 27.3 ms |
| GO bar's jump (navigate 'hyper', base) | 284 km in 3.4 s, 0.7 km from the target; no control on the way | 714,687 km/h true at 100 km | 65.6 % mean | 11.5 / 46.1 ms |
| **National gear** (pkg/VEH-1), Thorpe Marsh to Cleve Hill | 285.7 km, hover after 30.5 s | 72,000 km/h at 50 km | climb 37.8 % mean (worst 100 %), cruise 0 % once its tiles landed (2.6 s in), descent 2.7 % mean (worst 18 %) | 12.0 / 40.7 ms |

Pictures, on the build machine only (neural.py refused them: "looks binary; this repository takes text"), in
/tmp/vk/build/VEH-1/out/shots/ (run 1) and out/shots2/ (run 2): before-fast60-60s.jpg (576 km/h at 320 m: a 400 kV line and its pylons go by, a black
band beyond the imagery at the horizon), before-railfast-12s.jpg (21.9 km up with two thumbs: black ground with the grid
and the network only), after-tmchx-cruise.jpg (50 km up at 72,000 km/h: imagery to every edge, the 400 kV network and its
substations, the readout), after-tmchx-descent.jpg, after-tmchx-hover.jpg, after-lejgx-cruise.jpg (over the sea; that run's readout said
"nearest no mapped line on within ~20 km", since corrected to "no line switched on within 10 km"). The imagery in every picture is the one fixed test tile.

In words: the round button alone kept you within about 9 km a minute. Two thumbs could cross the country only by going
to 1,000 km, mostly over black ground. The GO jump crosses it in 3 seconds, mostly black, and you are a passenger.

## 3. The national gear (pkg/VEH-1 7879d17, new cartridge pilot-national.js)
Built on JOY-1's accelerator, with height tied to speed:
- **Hold.** For its first 4 s the round button is JOY-1's accelerator, unchanged (a 3 s hold at 320 m: 128.5 m/s, never
  over the law's 160, height kept; headless check 1). Held longer on its own (the left thumb may steer), the gear takes
  over. FAST held with the stick pushed forward (disc past half, the forward button, W) stays what JOY-1 and the speed law
  make it, the stick's raised top speed, and never climbs: 419 km/h at 233 m for as long as it is held, as
  test_pilot_law.py pins it, and owner rule H23 (headless check 1b: 6 s, 419 km/h at most, climbed 0.00 m). The viewing speed doubles every
  second (its growth eased in over 1 s, so no jolt) up to 20,000 m/s (72,000 km/h). The height follows: height = speed /
  0.4, so the ground under the view always moves at 40 % of the height a second. A feature takes about four seconds to
  cross the screen at every speed. The view tips down to 63 degrees from 3 km up, so the whole screen stays inside the
  core's 5 x 5 imagery window at the zoom for the height (z8 at 50 km): coarse imagery at height, and no black band beyond
  the window. The left thumb steers with the core's own turn rate.
- **Let go.** The ground point under the crosshair at that moment is the target. The speed falls away exponentially, so
  it stops with that point under the crosshair again. The height comes down on a log scale to the height the hold began
  at (150 to 900 m), and the pitch returns to the one you flew with, in about 1 s per halving of the height (2.5 to 8 s;
  7.3 s from 50 km). Then it hovers (addendum 9). Holding again climbs from there. A pinch or key zoom, a flight (Fly here,
  GO, a jump) or a steer module takes the camera back at once. The brake button starts the descent. The disc's forward and
  back are not read while it flies, because a steering thumb is never quite sideways.
- **Readout.** While engaged and coming down, one row under the top bar: "National gear: viewing speed 72,000 km/h, not an
  aircraft · 50 km up", then the region and the nearest line. The region is the ONS region in England, or the country,
  from postcodes.io's nearest postcode district within 25 km; "region unknown" when there is none or no answer. The
  nearest line is the nearest mapped line of a voltage switched on in GRID, from the grid module's own GridAtlas copy,
  for example "nearest 400 kV line (National Grid West Burton-Bicker) 6.2 km", or "no line switched on within 10 km" (the
  cells searched reach at least that far everywhere in GB). The HUD strip's SPD shows the same true viewing speed.
- **Kept.** pilot.js and the speed law are not touched: H23 and all low and slow flight are as before; the gear exists only
  after a 4 s hold. Release = hover. JOY-1's disc and accelerator, the overhead lines code (addendum 75) and the dark
  navigator's look (IG4) are unchanged. Under reduced motion the gear never engages. The module loads lazily, 3 s after
  the first picture (`pilot-lazy ... after 3000`), so the first load grows only by the UKPN and budget fixes: 1,133,913 to
  1,135,441 bytes, against a budget of 1,200,000.
- **How it moves the camera.** While engaged it writes the camera's place, height, pitch and speed in a frame listener,
  after the core's own step. The opening and inspection modules do the same. The heading stays the core's. This needs no
  shell change.

Headless (the page's own code and clock, tiles throttled 6 at once x 350 ms, the real GridAtlas release;
test_veh1_national.mjs, 12 checks):
| Trip | Press to hover | Let go at | Aim from the crosshair's ground point at the hover | Cruise ground with no imagery after its tiles land |
|---|---|---|---|---|
| Thorpe Marsh to Cleve Hill, 285 km | 30.3 s | 22.9 s | 175 m | 0 % over 511 frames |
| Land's End to John o' Groats, 969 km | 64.5 s | 57.2 s | 220 m | 0 % over 2,565 frames |
Ground rate at most 0.49 of the height a second (the law 0.4; the height lags the speed briefly while climbing). PF1's per-frame
limits at every sampled frame: strokes at most 3,740 (limit 9,000), ground drawImage at most 316 (limit 380). Lines drawn
from height in every sampled cruise frame of the first trip, and in 90 of 92 on the second (the other two had no 400 or 275 kV line
under the view). On pkg/JOY-1 448f4dd the traverse never arrives (no gear: 160 m/s at 320 m).

What the gear does not fix (FLY-1's lane, told in Neural at 11:2xZ): while climbing, z15 to z8 passes a zoom a second.
The fallback only looks up to coarser cached tiles, so on the throttled link the ground is over half black for about
3.6 s (headless: 2.8 s in the climb, 0.9 s at the start of the cruise) and the descent's last seconds reach 17 to 18 %.
FLY-1's coarser-at-speed rule (keyed on PILOT.cam.speed, which carries the true viewing speed) or a prefetch of the cruise
zoom on 'national:engage' would close it. The zoomout's "Back down" chip shows while above 25 km, and would fly back to
where the climb began. That is its existing never-lost feature. A follow-up could hide it while the gear is engaged.
With DARK GRID switched on, the focus vignette (40 km at most) darkens the screen at cruise height. That is the dark
navigator's look and is left as it is.

## 4. The coordinator's item: a gated load started during a hyperjump (test_pilot_hwy_perf.py)
`test_hyperjump_london_glasgow` failed in cosmic run 47793019457 (25f97a2, job "chromium-mobile 4", log read through
`gh api`) with "gated loads started during the jump: [.../ukpn-secondary-site-transformers.zip]". It passed on the same tree
in 47798345840. The same job skipped `test_street_with_ukpn` (the runner has no copy of the archive), so the test's router
aborts every archive request there. Causes, in pilot-ukpn.js and pilot-budget.js at 25f97a2:
1. **The archive was fetched inside the Worker** (workerSource, `K.acquire` with the Worker's own fetch). The budget's
   gate wraps window.fetch only, so pilot-ukpn checked the gate itself (gateOpen), then made the Worker, which fetched
   tens of milliseconds later, after its start-up. A jump that began in between saw the request start mid-flight.
2. **A failed archive was asked for again on every query.** The test opens with `dark=10`. The dark navigator asks the UKPN
   module for secondaries every 500 ms (refreshNear) and every second (refreshHalos). Each query called load(), and
   after each failure a new 2 MB attempt began: 12 archive requests and 13 Workers in the first 5 s (headless, base tree).
   One attempt sooner or later straddled the moment navigate was called.
3. **The budget's own release did not ask again.** A request held at the gate was let go in an idle callback up to a
   second after the release timer, without checking whether a jump had begun meanwhile.
Fixes (pkg/VEH-1): the page fetches the archive itself through window.fetch, so the request starts in the same task as the
gate's own check, and the Worker checks and unpacks the bytes off the main thread as before (kernel `fromBytes`, op
'bytes'). A failed archive's error stands for 30 s, then 2 min, then every 5 min, for the frame trigger and for other
modules' queries; they get "error" at once, never "none found". A person's own request (the list, a search, the U key, a
#ukpn= link) or the browser coming back online asks again at once. The budget asks the gate again at the moment each held
request would start. The test is not changed.
Proof: headless/test_veh1_gate.mjs (8 checks, deterministic). It runs that test's scenario on a fixed clock with a Worker
as a browser runs one (its own fetch, a 150 ms start-up) and jumps at 6 start times across the queries' cycle. On
448f4dd: red, the archive request started inside the jump at 2 of 6 start times. On pkg/VEH-1: green; one request at
1.5 s, none for 30 s, a query answered "error" in 0 ms, a U key press asks again at once. The release race: on the base
tree the held request started 2 s before the second jump arrived; on pkg/VEH-1 650 ms after it. In Chromium: run 2 below.
Related, not claimed: in the same job `test_vicinity_query_contract_states` got 'timeout' for UKPN. Its query waits for
the gate's boot hold, then (before) the Worker's start-up, against vicinity's 1.5 s wait. The archive now fails faster
(no Worker start-up), but the boot-hold wait remains.

## 5. Browser run 2 (pkg/VEH-1, brun.sh ticket 166, 259 s; the tree of 867f9fb less the stick-forward gate, added minutes later, which these traverses never touch)
Run 2 used the same setup as run 1, with one change: the page lets go at the exact frame the aim reaches the crosshair's
ground point (PILOT.boost(false); the finger is lifted after). That separates the landing from this harness's own polling
lag, which was 488 ms in run 1 and cost 2.2 km. Results in /tmp/vk/build/VEH-1/out/run2.json, pictures in out/shots2/. The
host ran at 12.4 to 13.1 frames a second.
| Trip | Press to hover (simulated) | Aim from the crosshair's ground point | Cruise: tiles landed after, then no-imagery worst | Climb no-imagery mean | Descent worst | Frame work p50 / p90 / p95 | Quality step |
|---|---|---|---|---|---|---|---|
| Thorpe Marsh to Cleve Hill, 284 km | 30.5 s | 132 m | 2.5 s, then 0 % | 55.5 % | 16.9 % | 7.2 / 17.3 / 21.2 ms | q1 throughout |
| Land's End to John o' Groats, 968 km | 64.7 s | 31 m | 3.2 s, then 0 % | 52.8 % | 18.6 % | 6.2 / 16.5 / 21.5 ms | q1 throughout |
No page errors. The PF1 governor's target is a 90th percentile under 28 ms: it never stepped down. The distance at each
simulated 10 s on the long trip was 9.6, 196, 397, 596, 797 and 965 km. The readout at cruise, from the picture, read
"National gear: viewing speed 72,000 km/h, not an aircraft · 50 km up / region unknown · nearest 400 kV line (National
Grid West Burton-Bicker) 6.2 km". The region is unknown here because this sandbox reaches no outside host.
The hyperjump gate test was run twice in the same ticket on pkg/VEH-1, with the UKPN archive absent as on the runner
(HWY_UKPN_ZIP=/nonexistent, HWY_PERF_STRICT=0, so only the structural gates fail it): "1 passed in 32.79s" and "1 passed
in 38.10s". Two passes in Chromium do not prove a flake gone; the deterministic proof is test_veh1_gate.mjs.

## What only a person or a phone can judge
How the climb and the descent feel under a real thumb on an iPhone (WebKit has not run here). Whether 72,000 km/h and
50 km is the right ceiling, and 40 % of the height a second the right ground rate (two constants, V_MAX and OMEGA in
pilot-national.js). Whether a 4 s hold before the gear takes over is right (ENGAGE_S, read from JOY-1's ACCEL_S). How the
real Esri tiles behave on a phone link while climbing (the run here used one fixed tile through a throttle).

not a vaccine: a study and a measurement; the package's headless tests hold the behaviour (test_veh1_national.mjs,
test_veh1_gate.mjs). For the gate finding: vaccine candidate "gated-fetch-not-in-worker" (a gated URL fetched from a Worker
source string cannot be held by the budget); not filed here.
