# CROSSTEST notes (TWINFIX-31)

Files
- `test_gridnav_parity.py`: Playwright parity test, Drone View (3D) vs GridAtlas (2D), for `window.gridatlas.navigate`.
  It is written against CONTRACT v1 (`/tmp/vk/hwy/CONTRACT/CONTRACT.md`). Run only this file:
  `python3 -m pytest -q /tmp/vk/hwy/CROSSTEST/test_gridnav_parity.py -rs`
- `gridnav-harness.js`: a small stand-in for the GridAtlas side. It builds `window.gridatlas` on top of the vendored
  `GRIDNAV` core, using atlas-v9 `grid_substations.geojson` for byId/byName and postcodes.io for postcodes. The test
  uses it only when the GATLAS preview page (`/ga/atlas/`) does not expose `window.gridatlas.navigate`. Test scaffolding,
  not shipped.

What it checks (23 cases)
1. The API surface: `navigate` returns a Promise, and `PILOT.gridatlas.navigate === window.gridatlas.navigate`.
2. Both apps give the same node for: a substation by name (two cases), its node id in both directions, two postcodes,
   a 10-figure and an 8-figure OS grid ref, a BNG easting/northing, a `{lat,lon}` object and a "lat, lon" string.
   For each, it requires: the same `id`, `kind` and `kv`, and positions within 1 m of each other (haversine, R = 6378.137 km).
   It also checks each result against a known position: within 5 m for substations, 1 m for postcodes and lat/lon.
3. On arrival, `here()` equals the record the Promise resolved with.
4. Errors: both apps reject with a `NavigateError` and the same code, and the camera does not move:
   - unknown postcode, name or id give `UNKNOWN_TARGET`;
   - postcode provider returning 503 gives `UNAVAILABLE`, and the message says "unknown";
   - bad grid ref gives `BAD_TARGET`; lat 999 gives `OUT_OF_RANGE`;
   - "Iver Substation" gives `AMBIGUOUS`, with the same candidate ids in both apps.
5. Hand-off round trip, both ways (DV->GA->DV and GA->DV->GA): `handoff({base})` is called, and the shared params are
   moved onto the other app's local base URL. Every leg must land on the same node id and within 1 m.
6. A hyper flight with real motion (Sundon to Cottam): both apps arrive, each takes 3.6 s or less, the two durations are
   within 50 ms of each other, and both land in the same place.

Network: nothing external is called. postcodes.io is answered from a fixture (LU5 6JN, SW1A 1AA; EC1A 1BB returns 503).
`ventusltd.github.io/gridatlas/*` is served from the GATLAS worktree, so both apps read the same substation file.
Other hosts are blocked, apart from the CDN hosts listed in `HWY_PASS_HOSTS`.
Reduced motion is on by default so flights are instant, except in the hyper-flight test.

Env: `HWY_PILOT_THEME`, `HWY_GA_ROOT`, `HWY_GA_PATH` (default `atlas/`), `HWY_GA_MODE` (auto|app|harness),
`HWY_GRIDNAV_CORE`, `HWY_STRICT=1` (fail instead of skip if an app has no API), `HWY_ARRIVE_MS`, `HWY_READY_MS`.

Status at hand-over (14:5x London)
- Neither app has the API yet. `/tmp/vk/hwy/wt` has no Highway module and GATLAS has no navigate, so the default run
  gives 1 passed (geodesy radius check) and 22 skipped, each skip with its reason. Re-run once HWY-LEAD has folded
  PILOTFUSE and GATLAS has vendored the core.
- Self-check: with the CONTRACT core plus the harness on both sides, all 23 passed. A negative check then shifted
  postcodes 2 m on one side and added a -kv suffix to its ids. That gave 8 failures, with clear messages: 2.226 m
  disagreement, id mismatch, `UNKNOWN_TARGET` on a foreign id, and hand-off falling back to a `pt:` id.

Contract points for the lead (likely sources of real parity failures)
1. Brief vs contract on errors: the brief says errors return "unknown". The contract uses
   `BAD_TARGET`/`OUT_OF_RANGE`/`AMBIGUOUS` for malformed, out-of-range or ambiguous input. The test follows the
   contract: same code in both apps, and the text must say "unknown" only for `UNKNOWN_TARGET` and `UNAVAILABLE`.
2. Id rule 3.3 can be read two ways ("-kv when the same site has several voltage levels"). Is the suffix added only
   when several OSM features share a name, or always for multi-voltage sites? Both apps must build ids the same way
   from the same atlas-v9 file, or name/id/hand-off parity fails. The negative check showed exactly this failure.
3. The OS grid ref and BNG cases pass only if both apps use the core's Helmert transform. An OSTN15 path in either app
   would be about 3.5 m off and fail the 1 m check, as it should.
4. Fixed test targets: Sundon 'TL 03130 27222' (from Drone View's `refOf`), 'Cottam Substation', 'Walpole Substation',
   and 'Iver Substation' (two OSM sites, so expected `AMBIGUOUS`).
