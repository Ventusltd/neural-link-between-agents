# GE-WALK-STUDY: walk mode, wireframe and ground in Grid Explorer 202612062324

Lane GE1, 7 December 2026, read-only. Build tree 24cb7c18 (globalgrid2050 dafbee5a): September's code plus the new GridAtlas address and load message; October differs only in addresses.js. Tests: headless Chromium, 390x844, touch, network routed locally with a synthetic sloped terrain tile (`/tmp/vk/build/GE1/test_walk.py`).

## 1. Files and what they do

**Walk** comes in two kinds:
- **The bar's Walk, Drone and Map** (overlay.html `MODES`, `setMode`, `tick`; keys 1 to 3) slide the map camera at 10, 60 and 300 m/s. Joystick `#joy`, W A S D, Q/E turn, R/F tilt.
- **First person** (`mod/walk-fps.js`; View > First person, or V) is the real walk: eye 1.7 m up, 1.4 m/s, running 6 m/s. `place()` puts MapLibre's orbit centre ahead of the eye so the camera sits at the eye. Phones get a thumb joystick and drag-to-look. Table tops are solid. Hook: `window.walkFps`.

**Wireframe:**
- `place-frame.mjs`: the one coordinate system (100 m place keys, local metres, Mercator, BNG with OSTN15 via `world/`).
- The overlay's `wire` layer draws blocks of segments, each lifted by the terrain at its anchor. `perf.js` caches and culls, `wire-look.js` colours and fades, `morph.js` and `plan-view.js` flatten to the 2D plan.
- `pylons-real.js`: lattice towers by voltage at GridAtlas vertices, with infill at typical spans and none inside OSM substation fences. Three phases a side plus earth wire, sag span²/8a, "assumed" and "estimated" labels, and an exact `check()`. The bar's older "Pylons" is a second, simpler set (no sag); both can be on at once.
- `substations.js`: compounds at GridAtlas points, OSM fences (dashed where estimated), plinths.

**Ground:**
- The map DEM (AWS Terrarium to zoom 15) is what walking stands on.
- `lidar-stream.js` with `r5.mjs` fetches the EA 1 m DTM (and DSM) for the 2,048 m tile on arrival. It draws an 8 m mesh at measured heights, keeps a SHA-256 receipt and a polite request pace, and says so where there is no coverage. It answers `heightAt(e, n)`.
- `lidar-onsite.js`: a baked 1 m DTM at one farm.
- `world/layers/ground-grid.mjs`: a draped grid of measured ground only (1 m to 30 m, 10 m to 400 m).
- Level of detail: DEM tiles, pylons from zoom 14 (nearest 260), substations within 2.5 km.

## 2. What works

First person walks, runs and slides along tables, with no page errors. Tables are solid (in Node the same code stops at the first table top, 4.0 m out, as designed). Pylon geometry passes its exact check. `lidar-stream` keeps measured, estimated and absent ground apart best.

## 3. Walk bugs, with repros

1. **The joystick sticks after a cancelled touch** (bar Walk). touchStart at the top of `#joy`, then touchCancel: the knob stays up and the camera moves 2.0 m more in 1.5 s (P2). There is no pointercancel handler.
2. **First person walks by itself after re-entry** (TF4). Hold the joystick, switch first person off, lift the thumb, switch it back on: 17.3 m in 3 s untouched.
3. **The bar's Walk is a 10 m/s glide.** `#spd` reads "walk · 10 m/s · 36 km/h" (P1). The real walk is hidden in a menu.
4. **Walk, Drone and Map lie in first person.** Drone lights up but the camera stays in first person (P5); keys 1 to 3 are swallowed.
5. **`#info` is rewritten every frame**: other messages vanish within 100 ms (P6).
6. **Leaving and entering in one go starts a second animation loop:** twice the work per frame; speed holds (run 6).
7. **Unknown ground is shown as 0 m.** A DEM tile that has not loaded reads 0 in MapLibre 4.7.1; with tiles refused the line says "ground 0.0 m" (run 6).
8. **Eye height depends on frame rate** (TF4): 1.61 m at 60 frames a second, 1.43 m at 20, running up a 30% slope.
9. **Speed surges at the joystick rim** (TF4): 1.33 m/s at 0.95 deflection, 5.8 m/s at 0.96.
10. **Two-finger pitch and double-tap zoom stay on in first person**, and leaving always re-enables pinch-rotate.
11. **Only some things are solid** (code-read): pylons, fences, designs and `tables.js` tables can be walked through.
12. **The walker stands on the coarse DEM**, not `lidar-stream`'s 1 m DTM, so eye height errs by up to about 2 m. Looking above the horizon is impossible (pitch 85 maximum).

## 4. What ENGINE-1 and LIDAR-1 can reuse (photon rule)

Porting walk into ENGINE-1 waits for a renderer decision; tonight Drone View gets a "Walk here" link and a way back.

**Ready to vendor verbatim** (pure ES modules, no DOM), cited as `globalgrid2050@dafbee5a:energy-transition-simulator/202612062324/<path>`:
- `place-frame.mjs`, with `world/bng.mjs` and `world/ostn15.mjs`: place keys, ENU metres, BNG and OSTN15. Both lanes.
- `mod/lidar-stream/r5.mjs`: EA WCS source cards, the 2,048 m lattice, the measured-cell rule, the GeoTIFF decoder (from lidar-wire@4da605f), the receipt hash, the pacer. LIDAR-1's Python should keep the same rules and receipt.
- `world/layers/ground-grid.mjs`, for a later 3D renderer.
- `mod/substations-footprints.odbl.json`: OSM fences matched to GridAtlas points (ODbL), as LIDAR-1 clip polygons.

**Not verbatim:** `pylons-real.js`, `substations.js` and `walk-fps.js` are bound to `window.SIM` and MapLibre. Their geometry needs cutting into a pure module in a new dated build first; vendor that, never edited pieces.

## 5. Next

A new dated build, through PR 253's guard, fixes bugs 1 to 10 (with TF4's diff) and adds `walk=1`, `bearing` and a checked `back` link. Bugs 11 and 12 come later.
