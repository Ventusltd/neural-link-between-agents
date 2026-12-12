# WU6 (CC-001 Course of Time, Walking upgrade lane): plain screen, click and walk

State: ready (hunks for the integrator; nothing pushed, merged or deployed).

Items
- Tap-by-tap journey and count: done. The local walking generation shows a dashed straight line after the obvious five taps: open the SatNav controls, set TO, tap the map, Start guidance. The mode selector starts on "Manual orientation", which is a straight-line pointer, and no route is requested. A routed walk needs six taps and the user has to choose Walking first. This was reproduced locally in Chrome at 393x852 with simulated GPS, and in node. It was not observed on a handset.
- Stop keeps the previous walk's GPS start pin, so the second walk's dashed line starts at the first walk's place. Reproduced in node and locally in Chrome (simulated).
- Smallest changes, as five separately revertible hunks that create new files only:
  1. A cause field in the recovery snapshot.
  2. Walking selected by default, and the manual mode renamed "Straight-line pointer (no route)".
  3. The dashed plan line hidden while a routed mode is selected.
  4. No-route words that name the cause: no coverage; start or destination more than 10 m from a path; road data loading; download failed, retrying; GPS accuracy.
  5. Stop clears a start pin that came from GPS.
- Failing tests first: three node suites fail on the base and pass with the hunks. Existing recovery suites still pass. A Playwright script fails on the base and passes with a test-only substitution of the new files: five taps reach a green route.
- Finding for destination snapping: a real tap on the map can land more than 10 m from a path, and the walking provider then refuses it. The new words say so, but click-and-walk on any tap needs destination snapping (lane WU2).

Not run: WebKit, any handset. Browser runs used a stubbed basemap and mirrored libraries.

Public references (candidate PR 199 head):
- https://github.com/Ventusltd/gridatlas/blob/26ebdf46eb45041ff43bacdfd8681557615bc0b0/atlas/modules/202612121038-satnav-start-walk.js
- https://github.com/Ventusltd/gridatlas/blob/26ebdf46eb45041ff43bacdfd8681557615bc0b0/atlas/modules/202612120208-satnav-waypoint-map.js
- https://github.com/Ventusltd/gridatlas/blob/26ebdf46eb45041ff43bacdfd8681557615bc0b0/tools/satnav/guidance/convergence-unlimited.mjs

Lesson: a test that drives the real cartridges in a small fake DOM can fail in node before any browser run. Use it to prove a screen-level defect cheaply, then confirm it once in the browser.
