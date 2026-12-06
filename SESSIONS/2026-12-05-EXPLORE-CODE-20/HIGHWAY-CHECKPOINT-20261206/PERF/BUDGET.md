# Grid Highway phone budget (lane PERF, GOVERNOR-47)

Files: `pilot-budget.js` (drop-in module, loads first), `apply_perf.py <theme dir>` (5 small anchored edits; idempotent;
no-ops without the module), `test_pilot_hwy_perf.py` (static + headless CPU-throttled frame-time gate).

## Caps by level of detail (v.lod; ZOOMOUT thresholds 4 = 25 km+, 5 = 150 km+)

| lod | name | segment pool / frame (all line layers together) | labels phone / desktop | node markers | lowest node kV | lines drawn | country-wide geometry | UKPN | REPD |
|---|---|---:|---|---:|---:|---|---|---|---|
| 0 | street (<800 m) | 4000 | 8 / 22 | 600 | 33 | 400 275 132 66 | mapped | points | all, max 800 |
| 1 | local (<2.5 km) | 4000 | 6 / 16 | 500 | 66 | 400 275 132 66 | mapped | points | all, max 800 |
| 2 | district (<6 km) | 3500 | 5 / 12 | 400 | 132 | 400 275 132 | 450 m coarse | cells | >=5 MW, 600 |
| 3 | county (<25 km) | 3000 | 4 / 10 | 300 | 275 | 400 275 132 | 450 m coarse | off | >=20 MW, 400 |
| 4 | region (25-150 km) | 2500 | 4 / 10 | 250 | 275 | 400 275 | 1 km snap | off | >=50 MW, 250 |
| 5 | national (150 km+) | 2500 | 3 / 8 | 150 | 400 | 400 275 | 2.5 km snap (5 km above 400 km) | off | >=100 MW, 120 |
| JUMP (flight > 2 km) | | min(1500, tier) | 1 / 2 (target) | 80 | 400 | 400 275 | tier's | off | off |

Measured from the real atlas-v9 files (`_count.py`): GB 400+275 kV after vertex-snap dedupe = 4,827 segments at 2.5 km,
2,378 at 5 km (11,833 at 1 km, culled to the view at lod 4). Snap keeps connectivity and merges parallel circuits;
`PILOT.budget.snap(lines, m)` does it in one pass.

The pool is shared: a layer calls `P.budget.take(id, want)` and draws what it is granted, 400 kV first, so a spent pool
drops 66, then 132, never 400. Glow is at most 3 strokes per path; bloom only at quality 0 and never in a jump.

## Quality governor (on device, real ms)
Work per frame = core frame callback to the end of its microtask checkpoint. Window p90 > 28 ms for 2 s: step down;
< 14 ms for 4 s: step up; canvas resize at most every 2 s.

| q | canvas pixel ratio cap (`PILOT.dprCap`) | effects | segment pool |
|---|---|---|---|
| 0 | 2 | glow + bloom + flow dots | x1 |
| 1 (phone start) | 1.5 | no bloom | x1 |
| 2 | 1.25 | no flow dots | x0.75 |
| 3 | 1 | single-pass lines, labels -1 | x0.5 |

## Lazy loading (fetch gate inside `PILOT.data.fetchJSON` and `window.fetch`)
Held during a jump, during the first 1.5 s / until ready, and for 600 ms after arrival, then released in an idle callback:
UKPN archive, REPD registry, grid_132kv, grid_66kv, graph.json. 132/66 kV also wait until lod <= 3 (not drawn above).
UKPN loads in a Worker, so `apply_perf.py` also makes its autoload ask `P.budget.allow('ukpn')`.
Graph: built only when `navigate(via:'network')` or next/previous is first used, before departure (never mid-flight).
400/275 kV + substations load on Highway entry (needed at every level).

## Frame-time targets (phone-equivalent ms; 390x844 @3x; all layers on)
| scenario | p50 | p95 | max |
|---|---:|---:|---:|
| cruise lod 3 (12 km) | 33 | 50 | |
| whole network (600 km) | 33 | 50 | |
| hyperjump London -> Glasgow | | 50 | 120 |
| street with UKPN (300 m) | | 50 | |
Phone-equivalent: CPU throttle / scale from an in-page benchmark against `HWY_REF_PHONE_BENCH_MS` (160 ms, an ASSUMED
reference mid-range phone = Lighthouse 4x of a ~40 ms desktop; recalibrate on a real phone and set the variable).
Not a claim about any phone model.

## Results on this host (2 cores, load average 9-12, so noisy)
- hyperjump London -> Glasgow (PILOT.flyTo fallback): PASS. p50 13.4, p95 33.7, max 97.3 ms phone-eq; jump overlay
  applied (pool <= 1500, labels <= 2); zero gated requests during the flight.
- cruise lod 3: p50 25.2 PASS, p95 58.4 FAIL (target 50); governor went to q3 (dpr 1). Layers add up to only ~5 ms raw
  of ~50 ms raw work (dark-grid 1.3, grid 0.7, dark-halo 0.7, darkfx 0.7, repd 0.6, dark-mask 0.6): the rest is ground
  and sky, label placement (getBoundingClientRect of chrome every 250 ms), HUD DOM writes and rasterising the frame.
  Next profile targets: HUD writes only on change, labelAvoid only on resize/sheet events, dark-mask fill at lower res.
- whole network: skipped until ZOOMOUT is integrated (PILOT.maxAlt). Street with UKPN: not run this round (machine load).
