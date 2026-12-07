# SEE-1 QA (ST-5): phone-size checks of substation quality

Lane ST-5, QA for SEE-1 (owner addenda 69, 71, 72). It works with V2-QA. Clock: the machine clock, which matches GitHub's.
Evidence lives in GitHub run logs (ids below) and in /tmp/vk/build/ST-5/ on the build machine. Nothing pushed by ST-5.

## STATUS (updated 10:22Z 7 Dec)

- Live Drone View 5 baseline: done in both engines at both of the owner's poses (below). It cannot show WebGL or frame
  time, because the workflow does not print them yet.
- CI/CD check package: READY in pkgs/ST-5/ (READY.md, two format-patch variants), also in /tmp/vk/build/ST-5/FOR-COORD.
  Waiting for the coordinator to push it (workflow file). Once it is on main, every drone-view-browser run prints, in
  Chromium and WebKit at 390x844:
  - WebGL yes or no;
  - model=webgl|2d|none|error;
  - frame time at Thorpe Marsh (owner, 68 m, heading 300) and Eggborough (owner, 320 m, heading 242);
  - page errors.
- ST-3's preview: not published yet, so nothing to check. Asked of ST-3 (ledger 10:11Z): report the 2D fallback through
  `PILOT.budget.statsExtra('subdetail', ...)`.
- Local headless runs used: 2 of the 4 granted (brun runs 1 and 2). Two remain for ST-3's preview.

## Checks

### 1. Live Drone View 5, the owner's poses, GitHub runners, 390x844 with touch (09:48Z to 09:54Z)

| pose | run | engine | build.json | Esri tiles | failed | lit share | page errors |
|---|---|---|---|---|---|---|---|
| Thorpe Marsh `#at=53.57809,-1.08390,68,300` | 47793676625 | Chromium | a6ce9a7 (DV5) | 43 (z13 25, z15 9, z18 9) | 0 | 0.764 | 0 |
| same | same | WebKit | a6ce9a7 | 43, settled in 8.0 s (Chromium 3.6 s) | 0 | 0.765 | 0 |
| Eggborough `#at=53.73018,-1.07702,320,242` | 47794247385 | Chromium | a6ce9a7 | 37 | 0 | 0.757 | 0 |
| same | same | WebKit | a6ce9a7 | 34, settled in 7.5 s | 0 | 0.757 | 0 |

- In both runs the credit names Esri and "AWS Terrain Tiles"; "Imagery offline" never appears.
- Each run is red only from walk webkit, Grid Explorer's known fault. The live jobs pass.
- Verdict: live DV5 opens cleanly at both poses in both engines.
- What these runs cannot say: whether a substation model drew, the frame time, and anything about WebGL. The package
  adds those.
- The Eggborough position is reconstructed. The screenshot gives HDG 242 and AGL 320; the position is the Drax to
  Eggborough line's GridAtlas vertex 11, 3.9 km NE of Eggborough 400 kV, at a bearing of 242. About 11 towers between
  camera and substation match the owner's picture.

### 2. Local headless renders (build machine, Chromium 158, 390x844 at 3x; no imagery and no terrain here)

The renders used the package's own probe code (dv.py probe), on an offline bench that answers GridAtlas from the local
clone.

| target | pose | WebGL | model | frame p50 / p90 (ms) | page errors |
|---|---|---|---|---|---|
| Drone View 5 (5e6c11a) | Thorpe 68 m | yes (llvmpipe) | none: no substation model in the build | 33 / 83 | 0 |
| Drone View 5 | Eggborough 320 m | yes | none | 33 / 50 | 0 |
| Drone View 6 (25f97a2) | Thorpe | yes | none | 33 / 67 | 0 |
| Drone View 6 | Eggborough | yes | none | 33 to 50 / 67 to 83 | 0 |
| See Through (kuiper-belt 55cd1ee) | its own link, Thorpe Marsh | yes | webgl: 166 groups, 17,873 segments | 733 / 1,050 (software WebGL) | 0 |
| See Through | its own link, Eggborough Substation | yes | webgl: 94 groups, 10,707 segments | 600 / 733 | 0 |

Looked at:
- **Drone View 5 at the owner's Thorpe pose.** The substation ahead is drawn flat: a wire outline on the ground, a marker
  column and the label "Thorpe Marsh". These are the "flat subs" of addendum 72.
- **See Through at Thorpe Marsh.** It shows a wireframe compound: mapped fence, lattice gantries, transformers, busbars,
  and conductors leaving on towers. The chips read "66 KV · BY RULE · BAYS 9 TOWERS 68 · FENCE MAPPED".

Findings:
- **The owner's link lands on the 66 kV site, not the 400 kV compound.** See Through's `#sub=Thorpe%20Marsh` opens
  "Thorpe Marsh · 66 kV" (53.5792, -1.0871), because the exact name match wins. The owner's Drone View pose looks at the
  same 66 kV site: it is 244 m ahead, at a bearing of 301, against a heading of 300. Thorpe Marsh 400 kV is 68 degrees to
  the left, off a portrait screen. For ST-2 and ST-3: compare the 66 kV site, or name "Thorpe Marsh Substation" for the
  400 kV compound. Not a vaccine: a reading of the owner's link.
- **Frame time for WebGL targets is not decidable on a runner.** Without a GPU, See Through's WebGL view at 3x ran at
  1 to 2 frames a second here, while Drone View's 2D canvas ran at 20 to 30. On a phone the GPU changes this. So on
  GitHub's runners WebGL frame times are comparisons within one job (new version against See Through and live), not a
  phone verdict. Not a vaccine: a property of the test machine.
