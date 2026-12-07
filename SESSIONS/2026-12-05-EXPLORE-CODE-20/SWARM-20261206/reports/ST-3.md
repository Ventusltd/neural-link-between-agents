# PARKED: ST-3, See Through's substation model inside Drone View (SEE-1, owner addenda 69, 71, 72)

This package is parked on the coordinator's instruction at 10:3xZ on 7 December. The owner said at 10:35: "If see through
does certain things better why change it just shift views with deep links". STV-1 (orders/SEE-2.md) takes that path. Nothing
here ships unless the owner asks for it later. Nothing has been pushed. There is no READY file, only /tmp/vk/build/ST-3/PARKED.

## Where it is
- **Package:** pkg/ST-3 27289fd, one commit on train/dv5b-pre d027a44, local only.
  - The patch is `0001-SEE-1-ST-3-See-Through-s-substation-model-in-Drone-V.patch` (SHA-256 a19e88ece04f...).
- **Test tree:** pkg/ST-3-ci 3565bc6, which is 27289fd plus the three hunks below, local only.
- **Hunks for WP01's hot files.** Each passes `git apply --check` on d027a44.
  - `hunk-pilot.html.diff`: one lazy meta, "pilot-subdetail.js below 2000".
  - `hunk-inject.py.diff`: PILOT_FILES rows that serve the vendored file and its licence files.
  - `hunk-LICENSE-MANIFEST.md.diff`: five rows.
  - `hunk-LICENSE-MANIFEST.md.line25-optional.diff`: corrects cosmic LICENSE-MANIFEST.md:25. That row is for kuiper-belt
    model.js and says plain Apache-2.0. See Through's LICENSE.md says CERN-OHL-S v2, so the row should read CERN-OHL-S-2.0
    plus Ventus Ltd's Apache-2.0 grant.

## What it does (works)
- **Vendored verbatim.** vendor/see-through-202611020012/see-through.js holds pf.js, model.js and see3d.js of
  kuiper-belt@55cd1ee, byte for byte between markers. The git blob ids are checked by `seethrough_vendor.py --check` and by the
  test. LICENSE.md, NOTICE.md and the CERN-OHL-S text are kept beside it.
- **Run unchanged.** pilot-subdetail.js runs see3d.js as written. It supplies a minimal MapLibre map over Drone View's camera
  and a WebGL canvas of its own over #pv, with pointer events passing through.
  - Headless check: the matrix puts every vertex within 1 px of the core's projectXYZ.
  - The visitor keeps the camera. See Through's keys stay off the page.
  - Data: the outline file Drone View already streams, atlas-v9 with cable sections removed, and See Through's saved
    detail. Overpass is refused.
  - Where WebGL is missing, the 2D path draws the same model.
- **Tests.**
  - headless test_subdetail.mjs: 27 checks passed. It fails on d027a44.
  - run.mjs: "27 files, 0 failed".
  - test_pilot_static: 113 passed. First load is 1,124,066 bytes, against 1,123,960 on d027a44.
  - IG4's dark-look test: 15 passed.
- **ci.sh: not run.** It was queued at priority 3 and cancelled at the park, before it reached the lock.
- **Browser, Chromium only, 390x844 at 2x.** Three runs. WebGL was available (llvmpipe, a software renderer). Final SHA-256s:
  - base d027a44, and the layer switched off: both 3aadaf1115b7..., byte-identical;
  - WebGL: 6de1be2d0e5d...;
  - 2D fallback: 7cedfcdfc492...;
  - build-up frames: 45fc7b6586b3..., 7d70fcc254cb..., e9579d790473..., 64a1306c3147...;
  - reduced motion: 6cd10c272bfe...;
  - heading 232: 1736328a6ff2...
  WebKit was not available here.

## What is left
1. **ci.sh green.**
2. **WebKit and phone frame time.** On this host's software GL the frame time could not be decided: base p50 33 ms against
   WebGL 83 to 100 ms.
3. **Thorpe Marsh has no saved OpenStreetMap detail, and Overpass is not reached.** The proxy answered "CONNECT tunnel failed,
   response 403". So busbars and bays are drawn by rule.
   - With cables removed, row 530 builds two gantries, exactly as model.js does.
   - ST-4 proposes a LiDAR-fed edition.
4. **Towers can be drawn twice** where the Pylons layer also draws them.

## The shell change it would need
- None in drone_seal.py's sense. The shell id stays 8d63060c62111fa9, because the core files are untouched.
- The owner's ruling 2 still asks for a record, because the package adds a WebGL canvas. The record is SHELL-CHANGE-RECORD.md
  here, written for the LIVE-LOG.
- BY_RULE in pilot-pylons.js is left off and untouched. This layer is separate and labelled.
