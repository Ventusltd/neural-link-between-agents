# ST-5 package: the substation probe in drone-view-browser (SEE-1, owner addenda 69, 71, 72)

READY 10:20Z 7 Dec, revised 10:26Z (it now reads ST-3's own cartridge API) and 10:31Z (later looks at a model still building) (machine clock = GitHub clock). Workflow file only: the coordinator pushes it. ST-5 pushes nothing.

## Base and how to apply

One commit, `.github/workflows/drone-view-browser.yml` only (+341 / -3). Two variants of the same change:

- **A (use this if V2-QA's package goes first):** `0001-drone-view-browser-the-substation-probe-every-run-sa.patch`.
  Base: cosmic main 25f97a2 (Drone View 6) + pkgs/V2-QA/0001 + 0002 (V2-QA's head ced8f5b). Local commit a5729ea on pkg/ST-5-probe.
  `git am pkgs/V2-QA/0001-*.patch pkgs/V2-QA/0002-*.patch pkgs/ST-5/0001-*.patch` on 25f97a2.
- **B (main as it is now):** `on-main-25f97a2/0001-drone-view-browser-the-substation-probe-every-run-sa.patch`.
  Base: cosmic main 25f97a2. Local commit 5329eb6 on pkg/ST-5-probe-main. `git am` it on 25f97a2.
  If V2-QA's package then follows, it conflicts only in the dispatch inputs list (both add inputs before `shards:`).

Both were checked with `git am` on a clean 25f97a2 worktree: they apply, and the result is byte-identical to the
worktree that was linted. The probe code is identical in A and B.

Timing: its push starts a full drone-view-browser run on main (the workflow file is in the paths). Do not push it while a
Drone View preview's explore-code run is pending (a newer push replaces a pending explore-code run). It does not touch
explore-code.yml or anything Drone View serves.

## What it prints, and why

Why: the owner's ruling (addendum 71) is to adopt See Through's code as a fresh new version of Drone View and then run
CI/CD. The coordinator asked that every drone-view-browser run shows, in Chromium and WebKit at 390x844: whether WebGL is
available; whether the substation model drew, or the fallback did; the frame time near Thorpe Marsh and near Eggborough;
any page errors. No existing job prints these. The sheet prints tiles, dark share and credit. The live check prints tiles,
credit, lit share and page errors. The PNGs are artifacts this sandbox cannot download, so the log has to say it.

A new job `probe` runs on every run, whatever `what` says. It runs in both engines at 390x844, 3x, with touch. With
`what = probe` it runs alone (no suites, no walk, no sheet).

Sites:
- `thorpe` is the owner's 09:33 link, `#at=53.57809,-1.08390,68,300`.
- `eggborough` is the owner's 09:37 screenshot: HDG 242, AGL 320, near the Drax to Eggborough line. The screenshot shows
  no position, so the position is reconstructed. It is GridAtlas grid_400kv "Drax to Eggborough Line" vertex 11
  (53.73018, -1.07702), 3.9 km NE of Eggborough 400 kV, with a bearing of 242 to it. About 11 towers between camera and
  substation match the picture. Correct it in PROBE_SITES if the owner's own link turns up.
- Optional: `clevehill` and `bickerfen`, each 500 m short of the substation at 150 m.

Targets:
- Push and pull request: `this=ref:<sha>` (built on the runner with that tree's inject.py), `live`, and
  `seethrough=st:https://ventusltd.github.io/kuiper-belt/see-through/`.
- Dispatch: `probe_targets`. The default is live, preview=gen:preview and seethrough. A spec is the sheet's (URL, gen:,
  ref:), or `st:<url>` for See Through, which opens its own `#sub=<name>&view=3d` link and its own camera as the
  reference.

Log lines (grep for `ST5-`):
- `ST5-GL <engine> browser <name> <version>`, and per target `webgl=<bool> webgl2=<bool> renderer=... version=...`.
- `ST5-PROBE <engine> <target> <site> <window> webgl=yes|no model=webgl|2d|none|error frame_p50= p90= max= n= long=
  work_p95= q= dpr= lit3= lit10= errors= | <why> | draws/t 1s:<groups>/<model clock> 3s:.. 6s:.. 10s:.. | row <id>=<state>`.
  - The window is `arrival` (from the page being ready) or `row_on` (after the substation row is switched on).
  - Frames are timed from +0.5 to +10 s, the same window for every target.
  - A model still loading or building at +10 s gets two more looks, at +16 and +24 s.
  - `long` counts frames over 50 ms.
  - `draws/t` shows the build-up animation: draw groups against See Through's own clock T.
- `ST5-PROBE <engine> <target> <site> start: ...` (See Through: how long its model took to build, and which substation
  the search landed on).
- `ST5-ERRORS <engine> <target> <site> page=<n> console=<n> failed_requests={host: n} | first page errors | first console errors`.
- `IG5-DV <engine> probe:<target> PASSED|FAILED cells= failed= sha=<build.json sha>`. `results/probe-<target>.json` joins
  the summary table. Pictures at +3 and +10 s go in the `dv-probe-<engine>` artifact.

How "model or fallback" is told, in this order:
1. **ST-3's cartridge, `PILOT.subdetail.stats()`** (pilot-subdetail.js, read from ST-3's worktree at 1473ddc).
   - `frame.mode` is `webgl` or `2d` when it drew; the 2D path is the fallback.
   - It also gives the segments drawn, the standing models with See Through's own phase and clock, and the vendor
     file's state.
   - When nothing drew it says why, for example "no substation within 2 km". `frame.glWhy` says why WebGL was refused.
   - `PILOT.subdetail.row()` gives the row's state.
2. `PILOT.budget.stats().subdetail`, if a cartridge reports through the stats extension point.
3. `window.SeeThrough3D.state()`, which is See Through's own page API.
4. The layers-panel row (TF15's catalogue) whose id or title names the substation detail. If it is off, it is switched
   on and timed again.
5. A `pilot-lazy` meta, or a `PILOT.modules()` name, that names the cartridge. Then "none" reads "declared but not drawn
   here" instead of "not in this build".

Verdicts:
- A Drone View target fails if its page does not start, a page error occurs, or the model reports an error.
- WebGL and frame time are printed, never judged. GitHub's runners have no GPU, so WebGL is software and canvas raster is
  software. Compare targets within one job and engine, never with a phone. PF1's budget (frame p90 28 ms on the phone)
  cannot be decided on a runner.
- See Through is printed in full but never turns a run red.

## Checked

- actionlint 1.7.9: clean, on both variants and on the base.
- The embedded dv.py compiles. YAML parses. A has 10 dispatch inputs and B has 9.
- The same dv.py probe was run twice on the build machine: brun.sh runs 1 and 2 of ST-5, Chromium 158 headless,
  390x844 at 3x. An offline bench answered GridAtlas from the local clone, gave See Through's dark style an empty style,
  and refused everything else, so there was no imagery and no terrain.
  - Drone View 5 (5e6c11a) and 6 (25f97a2), both poses: WebGL yes (llvmpipe), model=none ("no substation model in this
    build"), frame p50 33 to 50 ms, p90 50 to 83, 0 page errors.
  - See Through (kuiper-belt 55cd1ee): model=webgl.
    - Thorpe Marsh: model built 17.0 s after load, 166 draw groups, 17,873 segments. The link lands on "Thorpe Marsh",
      the 66 kV site.
    - Eggborough Substation: model built 15.6 s after load, 94 groups, 10,707 segments.
    - Software-WebGL frames took 600 to 1,050 ms. 0 page errors.
  - ST-3's cartridge (cosmic 1473ddc with its three hunks applied in a scratch copy; not yet published), brun run 3:
    - Thorpe Marsh: model=webgl. 4 models standing, the nearest an unnamed 275 kV site in OSM. Segments go 0, 4, 46,
      46 at +1, +3, +6 and +10 s: the build-up. The row says "Substation detail: procedural; sizes estimated by voltage
      class; not a survey". Frame p50 83 ms and p90 167 ms against 33 and 67 without it; Drone View's work p95 is 34 ms
      against 7. 0 page errors.
    - Eggborough: model=none, "no substation within 2 km". At the owner's 09:37 pose the substation is 3.9 km away.
      Frame time as without the cartridge. 0 page errors.
  - Pictures were looked at (`/tmp/vk/build/ST-5/local2/probe/`, `/tmp/vk/build/ST-5/local3/probe/`).
- A no-browser flow test of the probe passes its 4 cases, on a scripted page (`scripts/test_probe_flow.py` on the build
  machine): a model still building at +10 s, nothing near, a row that is off and then the 2D fallback, and See Through.
- Not yet run on GitHub. WebKit cannot run here.

## Way back

`git revert <the commit>`, or delete the `probe` job and the two inputs. Nothing else depends on them.
