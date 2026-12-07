# ST-2 report (SEE-1 compare)

Page: school/SEE-1-COMPARE.md (Neural dbcd3624, 2704179f, 22acc520). Ledger notes 09:46Z to 10:37Z (ranked gaps, a correction).

- Sites: Thorpe Marsh (row 3446, the owner's pose verbatim), Cleve Hill 1810, Bicker Fen 1326, Eggborough 2057; See Through
  kuiper-belt 55cd1ee vs Drone View 5 cosmic 5e6c11a (local build = deployed manifest, 69 of 71 files; 2 differ by stamp).
- Ranked gaps: 1 MODEL off (pilot-pylons.js:101 BY_RULE=false); 2 DATA gate (fence only if PILOT.seen, 1,591 of 5,800;
  Eggborough hidden); 3 RENDERER (lines flat, no spans to gantries, :168); 4 CAMERA (lens 2.4x smaller, 68 m unframed);
  5 MOTION (no build-up; rule 12 ruling); 6 line look; 7 OSM detail (Cleve Hill nearly flat in both); 8 LiDAR not the cause.
- Black cells for FLY-1: live sheet logs (run 47740773735) show 8-14 % near-black ground at 2,500 m tilt 35 at all four
  sheet places with 0 tiles failed; local pictures have no imagery.
- Browser runs: 5 of 6. Runs 3-5 void (my error: Playwright Python pause_at takes seconds). Proxy refusals quoted.
- Nothing committed or pushed to cosmic or kuiper-belt; neural.py pushes Neural by design.
