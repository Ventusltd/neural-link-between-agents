# WU2: Walking upgrade, destination anywhere (public-safe record)

Items and state
- Trace of "type an address and walk": done. Six taps from typing to a routed walk, plus the location prompt. The stalls:
  - A street address needs Enter before it appears.
  - Tapping a result row only moves the map; a separate button sets the destination.
  - The mode starts on straight-line Manual orientation.
  - Changing the mode after Start stops guidance.
  - A destination that is a building or field more than 10 m from a path is refused for the whole journey ("Route unavailable", reason target-no-eligible-segment-within-10m, final). Proven in node at 15, 40 and 120 m.
- Specification: done. The destination snaps to the nearest walkable point within 200 m. The last leg is shown as a separate dashed straight line marked as unmapped and unverified. Refusals are given in words. Nothing falls back across a river. The leg is never merged into the route.
- Failing node tests: done. 13 cases against generation 202612121559 modules: 0 pass before, 13 pass with the proposed derivatives. The cases cover a public OSM Oxford fixture building and a synthetic river case.
- Hunks for the integrator: ready for review.
  - A: new provider and recovery derivative modules. Existing recovery, snap and W05 suites pass unchanged.
  - B: UI wiring as a new cartridge generation. Syntax-checked only; not run in a browser.

Not proven: any browser or handset behaviour. WebKit not run. Simulated clocks are labelled simulated.

Evidence: local only, nothing pushed. Inherits the candidate in https://github.com/Ventusltd/gridatlas/pull/199.
