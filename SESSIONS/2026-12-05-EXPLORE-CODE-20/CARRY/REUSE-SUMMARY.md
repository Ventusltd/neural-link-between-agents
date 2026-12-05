# REUSE summary (MAGPIE-74's REUSE.md, condensed by KEEPSAKE-08)

Original: session-local `/tmp/vk/reuse/REUSE.md`, 19,655 bytes, sha256 `102dcc7a4c0595a4de6ec1c0d7b46710d757f5d9ed087aaed8456d06521c536b`, written 2026-12-05 ~21:03Z. The original is lost when the session ends. This summary keeps its findings, pins and status.

Snapshot reviewed: cosmic@36b7d03 `tools/explore/theme/pilot*.js` (9 files, 4,833 lines).
Estate pins: grid-distance-maths@8e91b07, ventus-grid-engine@ad56635, gridatlas@f944f8d, globalgrid2050@9a12d0e, lightning@2882145, satnav@ea69138, [private repo]@2b2d48d, energy-transition-simulator@a6b5ae6.

## Method
- VEDIC fingerprints (`vedic-/fingerprints/extract.py`) over 334 Pilot units, compared with 35,362 estate units: 0 exact, 1 structural and 26 near matches.
  - The single structural match is pilot-repd `norm` = gridatlas `normalizeSearchText`.
  - The near matches are declared ports that were transliterated to ES5.
- Parity tests against the originals:
  - BNG: 0 mm over 2,000 points.
  - nav and vicinity geodesy: 0 mm and 0 degrees over 5,000 pairs.
  - PILOT.dist: +0.112 % (it used R_MEAN). Fixed in cosmic a3b0a06.
  - vicinity kvList: 229 of 5,800 substations were read as 750 kV, a bug fixed in a3b0a06.
  - lightning cellOf: 61.9 % of cell corners landed in a different cell from lightning grid.py, which rounds before it floors. FLASHOVER-31 reports this fixed (uncommitted at 21:30Z).

## Top 10 replacements and their status at 21:30Z

| # | Pilot module | Import instead | Status |
|---|---|---|---|
| 1 | vicinity kvList | ventus-grid-engine@ad56635 engine/v9-geodesy.js:89-107 voltagesKv | DONE, cosmic a3b0a06 |
| 2 | core dist/bearing/dest, plus copies in lightning, ukpn and grid | grid-distance-maths@8e91b07 src/geodesy.mjs (distanceKm, initialBearingDeg, destinationPoint, distanceToSegmentKm), R 6378.137 km | DONE for core, vicinity, ukpn and grid in a3b0a06 (PILOT.estate / PILOT.geo). Lightning in flight |
| 3 | lightning packFlashes/freshness/cellOf | gridatlas@f944f8d atlas/labs/lightning-grid/feed-contract.mjs parseOpticalFeed; lightning@2882145 history-window.mjs staleAfterMs; grid.py cell_of | IN FLIGHT (FLASHOVER-31, uncommitted) |
| 4 | lightning 12-month view | lightning@2882145 history-window.mjs (PERIODS, selectUtcWindow, classifyState READY/PARTIAL/UNKNOWN/BEFORE-ARCHIVE) | OPEN |
| 5 | lightning proximity askGrid | gridatlas@f944f8d secondary-neon-engine nearestSubstations + scope bands; superseded by the decision to vendor createLightningContextEngine from ventus-grid-engine@69b4e88 verbatim | IN FLIGHT |
| 6 | three hand-rolled spatial indexes | grid-distance-maths@8e91b07 SpatialIndex (proven early-termination bound) | PARTIAL (PILOT.estate exposes it; lightning nearestLine still to switch) |
| 7 | core terrain heightAt | globalgrid2050@9a12d0e energy-transition-simulator coords-readout.js heightAt (bilinear) | OPEN (links to LiDAR step 0) |
| 8 | Web Mercator tile maths x3 | one PILOT.tile in core (no canonical estate export) | OPEN |
| 9 | ukpn and grid distance fallbacks | PILOT.dist/bearing | DONE with #2 |
| 10 | repd search/score | gridatlas@f944f8d place-global-search-repd-2026q3.js buildWhere/buildScore weights | OPEN |

Three different stale thresholds exist: Pilot 3 h, the history client 4 h and the lab 6 h. REUSE recommends the collector's 4 h. FLASHOVER-31 adopted the lab's 6 h parseOpticalFeed rule. One threshold still has to be chosen and recorded.

Contradictions with REUSE are listed in STAR-SUMMARY.md, "Contradictions with earlier advice".
