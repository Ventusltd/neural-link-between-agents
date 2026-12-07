# ST-5 package: the probe in drone-view-browser: substation model, frame time, and the See Through shift (SEE-1, SEE-2)

READY 10:55Z 7 Dec (machine clock = GitHub clock). Final version, re-aimed at STV-1's See Through shift (owner addendum 74).
It is a workflow file, so the coordinator pushes it. ST-5 pushes nothing.

## Base and how to apply

One commit, `.github/workflows/drone-view-browser.yml` only (+548 / -3). Two variants of the same change:

- **A (if V2-QA's package goes first):** `0001-drone-view-browser-the-substation-probe-every-run-sa.patch`.
  - The file name is kept from the first cut; the content is the final version.
  - Base: cosmic main 25f97a2 (Drone View 6) plus pkgs/V2-QA/0001 and 0002.
  - Apply: `git am pkgs/V2-QA/0001-*.patch pkgs/V2-QA/0002-*.patch pkgs/ST-5/0001-*.patch` on 25f97a2.
  - Local commit ad96626 on pkg/ST-5-probe.
- **B (main as it is now):** `on-main-25f97a2/0001-drone-view-browser-the-substation-probe-every-run-sa.patch`.
  - Apply: `git am` on 25f97a2.
  - Local commit 4325a69 on pkg/ST-5-probe-main.

Both were checked with `git am` on a clean 25f97a2 at 10:55Z. The result is byte-identical to the linted worktrees.

Timing: its push starts a full drone-view-browser run on main. Do not push it while a Drone View preview's explore-code run
is pending.

## What it prints, and why

Why: owner addenda 69 to 75, and the coordinator's two lists for ST-5:
- WebGL, model or fallback, frame time at Thorpe Marsh and Eggborough, and page errors.
- The See Through shift: the switch and the near-substation button appear; the link opens See Through at the right row;
  See Through reaches its 3D view; back restores the #at pose, including WebKit's back-forward cache.

No existing job prints any of these, and runner PNGs cannot be downloaded from this sandbox, so the log has to say it.

A new job `probe` runs on every run, whatever `what` says. It runs in both engines at 390x844, 3x, with touch.
`what = probe` runs it alone.

Sites:
- `thorpe` is the owner's link `#at=53.57809,-1.08390,68,300`. The shift must land on See Through row 3446, 3458 or 3459.
- `eggborough` is the owner's 09:37 screenshot (HDG 242, AGL 320). The screenshot shows no position, so it is
  reconstructed on GridAtlas's Drax to Eggborough line, vertex 11 (53.73018, -1.07702).
- Optional: `clevehill` and `bickerfen`.

Targets:
- Push and pull request: `this=ref:<sha>`, `live`, and `seethrough=st:<url>` (See Through's own identity link for each
  site's row, as the reference).
- Dispatch: `probe_targets`. The default is live, preview=gen:preview and seethrough.

Log lines:
- `ST5-GL`: WebGL, WebGL2 and the renderer.
- `ST5-PROBE`:
  - `model=webgl|2d|none|error`, read from ST-3's PILOT.subdetail (parked), from stats "subdetail", or from
    SeeThrough3D;
  - frame p50, p90 and max, and frames over 50 ms;
  - Drone View's work p95;
  - lit share;
  - the build-up (drawn against the model's clock).
- `ST5-ERRORS`: page errors, console errors and failed hosts.
- `STV1 ... switch row=... panel button=... near button=... declared=...`: is the shift declared, and is it visible at
  the pose?
- `STV1 ... link: opened in place|new tab|overlay; key= space= sub= view=`: a key (identity) and view=3d are required.
- `STV1 ... see-through: 3d=yes|no webgl=... stands at row N -> ok|WRONG ROW (expect 3446,3458,3459); errors there N`.
- `STV1 ... back: history back, back-forward cache|reloaded|same document; hash same; moved m, height m, heading deg;
  frames; errors after -> ok|FAIL`.
  - Limits: the camera within 3 m, 2 m height and 1 degree; frames drawing; no new errors.
- `STV1 ... PASSED|FAILED: reasons`. A build without the shift prints "not in this build" and does not fail.
- `IG5-DV <engine> probe:<target> PASSED|FAILED`. `results/probe-<target>.json` joins the summary table. Pictures go in
  the `dv-probe-<engine>` artifact, including one after back.

Chromium runs with the back-forward cache on (Playwright turns it off by default; phones have it on). WebKit runs with
its defaults.

Verdicts:
- A Drone View target fails if its page does not start, a page error occurs, the model reports an error, or any STV1
  check fails.
- If See Through cannot reach 3D because the engine has no WebGL, that is a note, not a failure.
- Frame time and WebGL are printed, never judged: GitHub's runners have no GPU.
- See Through targets never turn a run red.

## Checked

- actionlint 1.7.9 is clean on both variants. The embedded dv.py compiles.
- No-browser flow tests pass:
  - 4 probe cases: a model still building at +10 s gets looks at +16 and +24 s; nothing near; a row that is off and then
    the 2D fallback; See Through.
  - 3 shift cases: passed via the back-forward cache; a wrong row plus a pose moved after a reload, which fails with both
    reasons; not in this build.
- The earlier cut (same probe, without STV1) ran three times on the build machine (brun runs 1 to 3, Chromium 158,
  offline bench) on Drone View 5 (5e6c11a), Drone View 6 (25f97a2), See Through (kuiper-belt 55cd1ee) and ST-3's
  cartridge (1473ddc). Results are in school/SEE-1-QA.md.
- **Not yet run in a real browser: the STV1 part** (no build has the shift yet), and nothing has run on GitHub. WebKit
  cannot run here.

## Live Drone View 5 baselines (from the existing workflow; kept)

Thorpe pose:
- Run 47793676625.
- Chromium and WebKit: build a6ce9a7, 43 Esri tiles, 0 failed, lit 0.76, 0 page errors.

Eggborough pose:
- Run 47794247385.
- Chromium: 37 tiles. WebKit: 34 tiles.
- 0 failed and 0 page errors in both.

Both runs are red only from walk webkit, Grid Explorer's known fault.

## Way back

`git revert <the commit>`. Nothing else depends on it.
