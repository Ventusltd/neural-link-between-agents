# V2-L1 READY: the LiDAR relief lies on its ground (and on the satellite) in perspective

Lane V2-L1 (VR-2, qualitative check of the TR06 LiDAR ground at Cleve Hill). Full report: school/V2-L1-LIDAR-GROUND.md. Never pushed.

## Base and commits
- Base: cosmic main **5e6c11a** (live Drone View 5).
- Commits on pkg/V2-L1 (worktree /tmp/vk/build/wt/V2-L1):
  - `46a2c48` headless: test_lidar_relief_register.mjs (new file; test only);
  - `2705a9a` pilot-lidar.js: the relief is split where perspective needs it (head, 2705a9a3...).
- Files: `tools/explore/theme/pilot-lidar.js` (+40 -13), new `tools/explore/theme/headless/test_lidar_relief_register.mjs` (+137).
  No hot file, no workflow.
- pilot-lidar.js is the same blob (2511b29) in 5e6c11a, the dv5b train d027a44 and main 25f97a2 (checked by the GitHub
  contents API), so the patches apply to any of them.
- `git am` of the two patches on 5e6c11a gives tree 3344afd, the same as 2705a9a.
- Patches here: `0001-headless-test-...patch` (sha256 f42ba364971a23e40570057feb638f656da165f037334930237cf1156099e1bc),
  `0002-pilot-lidar.js-...patch` (sha256 abebb22b5fb041eee9e97a0b23133dbad97d31938c2d8bf969753a07c85bde92).

## The fault (live in Drone View 5)
drawRelief drew every z16 LiDAR tile as a fixed 2x2 mesh of affine triangles. A perspective view is not affine, so the
middle of each big triangle landed away from its ground point. The satellite under it is drawn with up to 4x4 quads per
smaller tile, so the shading of the sea wall and drains did not lie on the sea wall and drains in the picture.

Measured on Drone View's own drawing (node harness, 390x844, the sheet's Cleve Hill site, heading 30), as median / 90 % /
worst on-screen distance from each drawn texture point to where the frame's view projects its ground point:

| Pose | Before (5e6c11a) | After (2705a9a) | Relief triangles, before -> after |
|---|---|---|---|
| 150 m, tilt 45 | 4.6 / 20.5 / 154.8 px | 0.75 / 1.61 / 4.29 px | 36 -> 198 |
| 233 m, tilt 12 | 4.1 / 15.6 / 43.9 px | 0.72 / 1.62 / 4.28 px | 28 -> 132 |
| 100 m, tilt 20 | 4.4 / 23.5 / 88.8 px | 0.70 / 1.43 / 4.01 px | 28 -> 234 |

A camera model puts the old error at about 7 m (median) and 13 to 15 m (90 %) on the ground at the sheet poses.

## The change
- New `reliefQuad` splits a quad, at most 4 times, while its projected centre lies more than 2.5 px from the middle of the
  diagonal its two triangles share, or while a corner is behind the camera.
- At most 640 triangles a frame; the camera's tile comes first in ringFor's order.
- Quads off the screen, or wholly behind the camera, are dropped at once.
- `RELIEF.tol`, `RELIEF.depth` and `RELIEF.maxTris` are new keys, settable through `PILOT.lidar.relief.config()`.
- `relief.stat()` gains `proj`: the ground points projected for the relief in the frame.
- Ground points projected a frame: 948, 859 and 972 at the three poses, against 90 before. Without the wholly-behind
  drop it was 5,355 to 6,465; the test now fails above 2,000.
- Shading, label, fetching, gain and the arrival gate are unchanged.

## Tests
- `node tools/explore/theme/headless/test_lidar_relief_register.mjs`
  - On 5e6c11a it FAILS: "off by 4.6 px (median), 20.5 px (90 %), 154.8 px (worst) over 316 points; 36 triangles in 10 tiles".
  - On 2705a9a: "6 checks passed".
  - Without the wholly-behind drop it fails the cost check: "5355 ground points projected for the relief in one frame".
- `node tools/explore/theme/headless/test_lidar_relief.mjs` (the relief's own test, unchanged): "9 checks passed" on 2705a9a.
- ci.sh:
  `CI_PRIORITY=3 LINE_POINTS=/tmp/vk/build/I3/lp/data/line-points/202612061900 PYLONS_FP=/home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json /tmp/vk/build/wt/L01/tools/explore/theme/ci.sh /tmp/vk/build/wt/V2-L1`
  - On the head 2705a9a: **"ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)"**. Its summary line: "ci.sh GREEN: 0 broken, 16 expected, 1 not run; no browser process seen; 320.6 s; tree 2705a9a091b3bc65ba231c5c4bb61bbe6ebb0fa8; started 2026-12-07T11:15:39Z". cvaa GREEN (pin 1278b447a7e6; 0 broken findings). headless:lidar_relief_register and headless:lidar_relief are green. Log: /tmp/vk/build/V2-L1/ci-2705a9a.log (sha256 e699f31760177e7c275b9ac96d74c2998be5b6ddd21a74860b61b28b741b6366).
  - Previous head d6bcfdb (same fix without the wholly-behind drop and the proj counter): **"ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)"**; 0 broken, 16 expected, 1 not run; 391.5 s.
  - Earlier head 250658c (depth 3, two poses): **"ci.sh with cvaa: GREEN (jobs rc 0, cvaa rc 0)"**; 0 broken, 16 expected
    (all waiting on other packages or known reds on base: B10 gate, PERF fixes 3 and 7, legibility, lightning, H27, H29,
    H34, H37, model_labels), 1 not run (See Through, by design); 469 s.

## Risks and what is not checked
- **Cost:** relief drawImage calls rise from about 30 to 130-234 a frame at Cleve Hill below 300 m, and to 280 at 40 m
  tilt 12. The cap is 640. The phone frame time with LiDAR on is not measured: PF1's budget test (test_pf1_phone_budget.mjs
  on main) serves no LiDAR index, so the relief does not draw there. If needed, lower `maxTris` or raise `tol` through
  relief.config.
- **At 40 m** some error is left near the bottom edge (90 % 1.7 to 2.1 px, worst 11 to 14 px).
- **Not seen in a real browser here:** brun.sh was not used. The real-satellite sheet (cosmic drone-view-browser run
  47791886427) pictured the live page only. A `ref:` target needs the branch on GitHub, and nothing is pushed.
- **Not in this package:** tile-edge seams in the shading (report, problem 6) and the 6.25 cm contour rings (problem 5).

## Hunks wanted
None.
