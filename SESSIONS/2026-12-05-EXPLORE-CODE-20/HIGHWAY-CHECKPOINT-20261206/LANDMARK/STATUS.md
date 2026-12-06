# LANDMARK lane: STATUS (paused on coordinator STOP, 2026-12-06). NOT READY.

## Data findings (verified)
Source: GridAtlas data/repd_browser_registry_202611132345.json (schema gridatlas.browser-registry.v1, 11,329 records,
"REPD Q3 2026 (October 2026 extract, cleaned) · DESNZ"). This is the file pilot-repd.js streams (PILOT.data.GA + data/...).
Rule: status == 'operational' AND ((technology in solar/solar_roof AND capacity_mw > 48) OR (technology == bess AND capacity_mw > 100)).
Strictly greater than; null/blank capacity or unknown status means not a landmark.
- 30 qualifying records: 25 solar + 5 BESS, 0 rooftop, 0 without coordinates, 0 operational with unknown MW.
- 29 sites: Cleve Hill has 2 records at the same point (6502 solar 373 MW + 7856 BESS 150 MW, Quinbrook).
- Cleve Hill qualifies (repd:6502, 51.338767, 0.913885). Shotwick qualifies (repd:2347, 72.2 MW, Foresight Solar Fund, 53.240892, -3.022718).
- Left out at exactly the threshold: Southwick Estate 48.0, Owls Hatch Road 48.0, Minchens Lane BESS 100.0, Capenhurst Lane BESS 100.0.
- GridAtlas has NO REPD site polygons, so framing has to come from the REPD point plus a footprint estimated from capacity.

## Design decided (nothing written yet)
- pilot-landmarks.js: pure selector (UMD, so node can build/test with it) plus a runtime module. A small seed pilot-landmarks.json
  (30 rows, source sha256) published as pilot/landmarks.json (needs one inject.py PILOT_FILES line). When repd:ready fires, the
  live registry replaces the seed.
- Beacon: layer wide:true, order ~95; screen-space diamond on a stalk, gold, filled by technology colour; pulse only off-jump and
  without reduced motion; obeys PILOT.budget.caps(v) (jump -> simple glyph, no glow, no labels).
- GO: section inserted after [aria-labelledby=p-sheet-h-go]: Prev/Next landmark plus <details> list (tour order). Keys '{' '}'
  ('[' ']' are taken by the core).
- navigate: window.gridatlas.navigate('repd:<ref>', {speed:'hyper', source:'landmark', alt, dist, hdg}). Wrap P.graph.byId so
  repd: ids resolve. Fallback: pass the record object. Frame: pitch -0.95; slant = 1.2*r/tan(min half-FOV from v.f);
  r = sqrt(area/pi) with solar 2.0 ha/MW and BESS 0.025 ha/MW (estimate, labelled as such).
- ARRIVAL coordination: patch pilot-arrival.js with P.arrivalClaims (a claim vetoes the countdown in begin()) and
  P.arrival.view(v, {persist:false}). Fallback: P.arrival.skip() and restore localStorage pilot.view.
  Switch only from Highway to Sat; restore on depart/leave radius unless highway:set/mode fires from the user while active.
- Card: name, technology, MW, status, "REPD operator or applicant (as published)" plus truth note, ref, record updated,
  REPD credit and extract date. "Open in GridAtlas (2D)" link with lat/lon/zoom only (lead decision 6), data-p-fuse="card".
- Test: test_pilot_landmarks.py modelled on ARRIVAL's harness (copy theme, inject, Playwright 390x844).

## Coordinator decisions (15:14)
- Approved: the 30-row pilot-landmarks.json (published as pilot/landmarks.json), replaced by live REPD once loaded; record source, extract date and sha.
- Approved: add hooks to pilot-arrival.js (a landmark flag that skips the LiDAR countdown; a satellite switch not saved as the user's choice).
- Approved: { and } for previous/next landmark.
