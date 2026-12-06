# GIFTS study: two owner picks for Drone View (2026-12-06)

Read only; the four pure modules were run in Node. `S/` = Ventusltd/globalgrid2050@9a12d0e2 `solar-design-studio/202609262041-site-world/world/`; `C/` = same commit, `solar-bess-topology-v7/cable-geometry-visualiser/`; `pilot.js` = Ventusltd/cosmic@dd154210 `tools/explore/theme/`.

## A. Site world 202609262041

One loop (`S/substrate.mjs:68-86`): input, step, re-seat on the ground, view built at the eye, draw. Modules, with vendoring verdicts (addenda 9 to 11; nothing here serves 10):

- **views.mjs** (pure). Walk: eye at 1.7 m, 8 m/s. Drone: free height, 25 m/s, floor 0.3 m. Shift is precise: 1.4 and 5 m/s (`:7-11`). One `step` serves both (`:19-34`). *Vendor with land and walk; now take reverse only.*
- **frame-gate.mjs** (pure). Draws only on change: 30 frames a second moving, 20 precise, none at rest (`:16`). *Vendor* into `pilot-budget.js`, loop `pilot.js:892-894`: a still hover can cost no frames.
- **device-budget.mjs** (pure). 20 late frames in a row cut resolution a fifth; 120 on time raise it a tenth (`:15-25`, not WALK's `:49-65`). *No:* a governor exists (`pilot-budget.js:208-209`, hwy-integration).
- **camera.mjs** (pure). Yaw and pitch to a direction; perspective and view matrices. *No:* Canvas 2D needs none (`pilot.js:191-201`).
- **input.mjs**. Keys, mouse and touch become one state: forward, rise, turn, slow (`:66-76`). *Cannot:* F is fast mode and Shift descends (`pilot.js:996, 992`).
- **lines.mjs**. WebGL hairlines, uploaded once, drawn relative to the eye (`:12-15, 66-74`), gone by 450 m. *Cannot:* Drone View is Canvas 2D (`pilot.js:83`).

Licence: the four pure files are the same git blobs (frame-gate `b47cf531`, views `336bb5f3`) in Ventusltd/graphics-engines-open-source@79e0bd8e `web/versions/202609262227-site-world/world/`, MIT. Vendor from there, notice kept, as `LICENSE-MANIFEST.md:39` does. Anything else, `C/` included: CERN-OHL-S-2.0 plus the Apache-2.0 grant.

**Controls.** F toggles Drone and Walk (`S/input.mjs:6`); Space up, Q down (`:72`). "Under tables" is the 0.3 m floor and a body 0.3 m tall, confirmed in Node with a test table; this release loads none.

**Why it feels like being the drone.**

1. The eye is the aircraft: the world is drawn round it (`S/substrate.mjs:81`). No model.
2. The thumb is the velocity. Let go: it stops and holds height. It turns on the spot, climbs vertically and flies backwards (`S/views.mjs:21-26`).
3. Body scale over measured ground: 1 m LIDAR, a 1 m grid rushing 30 cm below.

It has no momentum, bank or dip (WP28's branch has). Its gift is the last 15 metres under Drone View's floor (`pilot.js:879`), honest only over loaded LIDAR ground.

**Simpler than 202609271853.** 8 modules and 567 lines against 183 and 28,648, three of them unchanged there; the screen is the world, not panels. Worse: a costlier grid, no hill occlusion, a fixed fade.

## B. Cable geometry visualiser

**Models.** Geometry capture only: no rating, sizing or compliance (`C/index.html:22-27`). LV in practice: 199 of 239 cable-diameter rows are 1.5 kV or below; 32 are 33 kV and 8 are 66 to 132 kV.

**Geometry and drawing.** For cable diameter d, a trefoil group is 2d by 1.87d, a flat one 3d by d (`C/calculations.js:69-83`). Groups fill rows and gaps add; trench width is the formation width (no side clearance, bedding or duct); depth is cover plus formation (`:85-115`). Canvas 2D, scaled to fit: a circle per cable, ground line, trench, dashed cover line (`C/rendering.js:48-121, 187-273`).

**What transfers.** The arithmetic and the section, as a card figure after arrival: a card is data, a line style is a claim.

**Mapped facts.** In the tagged files behind WP15 and WP39 (same commit, `repd_grid_atlasv7/data/grid_{66,132,275,400}kv.geojson`), 2,639 of 14,439 ways are `power=cable`. `location=underground` is on 2,142; 63 are tagged above ground. `cables` and `circuits` are both on 824. Depth or bore: 19, all cable tunnels: the only recorded section dimensions. Trench depth, conductor size, spacing, formation: none.

Beside a mapped cable: draw the recorded cables in their circuits, unscaled; print "depth, size, spacing, formation: not recorded"; draw a trench only where `location=underground` is recorded. Dimensions come only from a site record (the tool's JSON snapshot fits, `C/rendering.js:348-411`), never from its defaults (900 mm cover, 45 mm cable).

**Limits.** Leave the `C/data.js` tables: generic sources, estimated LV rows. Above LV, the estate's better source is the later site world: an X-ray view of buried works (`xray.mjs`, `trench-section.mjs`) over `data/trench-sections.json` (12 sections to 132 kV, each with source and status). The files Drone View streams today carry no placement tag. 2,639 ways are what contributors mapped, not the network: never a nationwide view.

## Lifts, ranked

1. **Ground never zero** (re-implement, S). `S/layers/terrain.mjs:46-61`, `S/substrate.mjs:31-41` to `pilot.js:132-137` (`awsLL`). An unloaded tile beside loaded ones reads 0 m, a loaded one its nearest pixel: the height readout steps.
2. **Frame gate** (vendor, M). `S/frame-gate.mjs:1-40` to `pilot-budget.js` and `pilot.js:892-894` (`step`).
3. **Reverse at a hover; Shift precise** (re-implement, S). `S/views.mjs:21-26`, `S/input.mjs:70-74` to `pilot.js:868, 992`.
4. **Cable section on the card** (vendor arithmetic, redraw in GridAtlas colours, M). `C/calculations.js:11-15, 69-118`, `C/rendering.js:187-273` to new `pilot-section.js`.
