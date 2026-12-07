# SEE-1 QA (ST-5): phone-size checks of substation quality

Lane ST-5, QA for SEE-1 (owner addenda 69, 71, 72). It works with V2-QA. Clock: the machine clock, which matches GitHub's.
Evidence lives in GitHub run logs (ids below) and in /tmp/vk/build/ST-5/ on the build machine. Nothing pushed by ST-5.

## STATUS (final, 10:58Z 7 Dec; handed to V2-QA and SS-8)

- Live Drone View 5 baselines: done in both engines at both of the owner's poses (check 1). Kept.
- CI/CD package: FINAL in pkgs/ST-5/ (READY.md; variant A on 25f97a2 + V2-QA 0001/0002, variant B on 25f97a2).
  - It was re-aimed at STV-1's See Through shift (owner addendum 74). Every drone-view-browser run will log (STV1 lines),
    in Chromium and WebKit at 390x844:
    - the switch row and the near-substation button;
    - the link (in place, new tab or overlay; key, space, sub, view=3d) and the row See Through stands at (Thorpe:
      3446, 3458 or 3459);
    - See Through's 3D view, with WebGL and errors there;
    - back to the same #at pose, saying whether the back-forward cache restored the page.
  - The ST5 lines (WebGL, in-scene model, frame time, page errors) stay.
  - Waiting for the coordinator to push it (workflow file). The STV1 part has run only in no-browser flow tests.
- ST-3's in-scene cartridge was checked locally before it was parked (check 3).
- STV-1's preview: not built yet. V2-QA checks it on GitHub's runners once the package is on main (ledger note to V2-QA).
- Local headless runs used: 3 of the 4 granted.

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

### 3. ST-3's cartridge before publication (local, Chromium 158, 390x844 at 3x; brun run 3, 10:24Z)

What was checked: cosmic 1473ddc (pkg/ST-3), with its hunks for pilot.html, inject.py and LICENSE-MANIFEST.md applied in
a scratch copy, built with its own inject.py. No imagery and no terrain on this machine.

| pose | WebGL | model | drawn segments at +1, +3, +6, +10 s | frame p50 / p90 (ms) | work p95 (ms) | page errors |
|---|---|---|---|---|---|---|
| Thorpe 68 m, heading 300 | yes | webgl, 4 models standing | 0, 4, 46, 46 (the model's clock 1.9 to 8.9 s of 5.6) | 83 / 167 (DV6 without: 33 / 67) | 34 (without: 7) | 0 |
| Eggborough 320 m, heading 242 | yes | none: "no substation within 2 km" | 0 | 33 / 50 | 10 | 0 |

Against the order's questions:
- **Appears near the substation only: yes.** At Thorpe 4 models stand within 2 km. At the Eggborough pose nothing loads,
  because Eggborough 400 kV is 3.9 km away.
- **Labelled: yes.** "procedural; sizes estimated / by voltage class; not a survey" stands beside the model, and the
  layers row says the same.
- **Build-up animation: yes.** At +3 s only the gantry posts are rising. At +10 s gantries, busbars, droppers, the fence
  and the conductors leaving on towers are all there.
- **No page error.**
- **Dark navigator look:** unchanged around the model by eye (cyan wire ground, blue horizon, blue 400 kV and red
  275 kV lines). The formal check is IG4's test_dark_view_look in the push run.
- **Frame time: not decided.** Here the page's work p95 rises from 7 to 34 ms, past the 28 ms at which PF1's governor
  steps quality down, and frames from 33 to 83 ms (p50). This machine's WebGL is software (llvmpipe), so it is not a
  phone's number. The GitHub probe gives both engines on one runner, and only a real phone settles PF1's 28 ms p90.

Findings, for ST-3, V2-INT and the coordinator:
- **The owner's 09:37 Eggborough view gets no model.** The cartridge loads within 2 km and below 2,000 m; the substation
  in his screenshot is 3.9 km away. Widening the radius costs frame time. Not a vaccine: a design choice for the owner.
- **Drone View's marker column still stands through the model.** The tall red and magenta beacon at the substation stays,
  because the layer is added, not swapped. Whether to dim it while a model stands is the owner's call. Not a vaccine: a
  look question.
- **At 68 m the honesty words overlap the model and a 275 kV line.** They stay readable. Not a vaccine: a placement
  judgement.
- **Rule 12 ("estimates never animate") and the build-up.** The build-up animates plant that is placed by rule, so it is
  estimated (ST-2 raised this at 10:07Z). It needs the coordinator's ruling before the pointer moves. Not a vaccine: a
  ruling.
