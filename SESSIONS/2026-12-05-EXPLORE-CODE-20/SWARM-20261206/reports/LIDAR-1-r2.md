# LIDAR-1 report (7 December 2026, about 05:00Z)

## Delivered
- First real LiDAR substation models: data-grid-gb run 47738562099 built Thorpe Marsh, Cleve Hill and Bicker Fen from the EA
  composite DTM + First Return DSM 1 m (Source Cooperative COGs; requests data.source.coop 16, environment.data.gov.uk 0).
  Generation 202612070303-47738562099, 4.3 MB: data-grid-gb PR #22 (open). Pembroke and Denny North: no source automated.
- TR06 measured ground tiles in drone-view: PR #5 (open), 986 files, 19.0 MB, verify ok, current.json unchanged.
- Cosmic: the relief layer + label (pkg/LIDAR-1; 3d7d9ae in train/dv5-pre; increments 3e7b0e3, 10652c2, 2700e82 enqueued) and
  the explore-code.yml lidar unpack step (pushed by the coordinator, 6c4c307).
- Merged: data-grid-gb #15, #16, #17, #20; drone-view #2, #3, #4.
- Open, in order: drone-view #5, data-grid-gb #22, drone-view #6 (substation importer), data-grid-gb #23 (fence rule, Overpass
  mirrors).
- School: LIDAR-1-STUDY.md, LIDAR-1-PROCEDURAL-SPEC.md, LIDAR-1-HANDOFF-ART-1.md (revised).

## Tests
- data-grid-gb: 32 offline tests; drone-view importer: 11; cosmic: headless test_lidar_relief.mjs 9 checks (fails on 62f03fb,
  passes here), browser test 1 passed (Chromium 390x844), ci.sh on 2700e82 RED only on headless:pylons' missing LINE_POINTS
  data (same in TF1, ART-1, I3, TF15 logs), cvaa GREEN.

## Not done
- Satellite comparison: there is no imagery on this machine.
- Towers and the OSM cross-check: Overpass was unreachable from the runner (#23 adds mirrors).
- Wales and Scotland have no automated source.
- Phone frame time is for PF1. WebKit was not run.
- The next substation run is after 00:00Z on 8 December (R5).

## Findings
1. The EA service refused WCS through the 1-hour back-off (run 47722099392). not a vaccine: a third-party refusal, obeyed.
2. Lattice gantries read as trees without return counts. not a vaccine: a classification limit, fixed by the fence rule in #23.
3. The relief label was not one of TF20's ground states. not a vaccine: TF20's checkLabel is the standing check (2700e82).
