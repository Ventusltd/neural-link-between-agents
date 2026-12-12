# WU4: Walking cold start on mobile data (public summary)

State: done. These are node tests and a model. Nothing ran in a browser or on a phone, and no product code changed.

**Sequence.** The first Walking route of a session downloads, in this order:
1. 13 same-origin modules
2. proj4 from a public CDN (plus two nested modules)
3. the road manifest
4. one column file per easting column
5. the Parquet parts, two at a time
6. hyparquet and fzstd, at the first decode

That is 21 downloads for a rural cell and 28 for a dense one. The libraries and a completed manifest are reused by the next attempt. The column and parts are downloaded again on every attempt and every route.

**Model (simulated network).** Rural first route: about 1.8 s on good 4G, 11 s on a 3G-like link (400 kbit/s, 400 ms) and 33 s on one bar (100 kbit/s, 1 s). Only good 4G fits one 8 s attempt. On 3G-like the route appears on the second attempt, after "Route request timed out". On one bar it never appears ("retry budget exhausted").

**Failing tests.** These run against the integrator's local generation:
- a 9 s download never completes inside a journey;
- completed files are downloaded again by the next attempt;
- a first route that keeps making progress is still timed out;
- choosing Walking early does not help, because nothing loads before the first fix.

A failed library import is retried; that is not a defect.

**Proposed changes (as new modules, for the integrator):**
1. Start loading the libraries and the manifest when the SatNav panel opens or Walking is chosen.
2. Keep downloads across attempts, still SHA-256 checked on every use.
3. Give the first route a budget renewed by progress (up to 45 s), with the words "Loading road data 3 of 7".
4. Serve the three MIT-licensed libraries same-origin and hash-pinned (described only; about 0.4 MB, within the 5 MB per-file guard).

With changes 1 to 3, the model's rural first route takes 8 s on 3G-like (3 s with warm-up) and 22 s on one bar (12 s with warm-up). Dense town cells still need the separate way-cap fix.

Unproved: phone and browser timings, WebKit, real radio conditions.
