# WALK study: the estate's site walk mode, for Drone View (2026-12-06)

Read only. Source: Ventusltd/globalgrid2050@9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad (both trees unchanged at bec6cdd6). Drone View: Ventusltd/cosmic@dd154210 `tools/explore/theme/`. Colours: gridatlas@a8ae42d5. All findings are read from code; no browser.

## What it is and where it lives

- **Site world** (`solar-design-studio/202609271853-site-world/`, `S/` below): its own raw WebGL 1 line renderer. Two views, "Walk" and "Drone", in `S/world/views.mjs:6-9`; the loop is `S/world/substrate.mjs`.
- **Simulator** (`energy-transition-simulator/202610290235/mod/`, `E/` below): `walk-fps.js` (165 lines, byte-identical in all 12 releases) walks inside a MapLibre camera; `wire-look.js` carries the site world's wire look across.
- `kuiper-belt@2b2d48da see-through/*/see3d.js:309` reuses the walk-fps joystick; nothing new there.

## Camera

- **Eye and speed.** Site world: eye 1.7 m, 8 m/s, 1.4 m/s with Shift, body radius 0.3 m; drone 25 and 5 m/s, floor 0.3 m above ground (`views.mjs:7-11`). Simulator: eye 1.7, walk 1.4, run 6 m/s (`walk-fps.js:9`), velocity eased (`:78`).
- **Ground follow.** Each step sets z = heightAt(x, y) + eye (`views.mjs:27-30`). The simulator smooths the eye a quarter of the way per frame (`walk-fps.js:54-55`).
- **Look.** Drag, 0.004 rad per pixel; stick sideways turns at 1.8 rad/s (`input.mjs:10, 52-58, 81`); pitch limit ±(90° − 0.01 rad) (`views.mjs:12`). Near plane 0.05 m (`substrate.mjs:181`).
- **Collision.** Boxes for tables, fences, stations; a blocked move tries x only, then y only, so the walker slides (`views.mjs:31-43`; `walk-fps.js:81-84` does the same against table-top segments in a 4 m hash).
- **Jump.** Real gravity, with a damped landing dip capped at 6 cm (`jump.mjs:15-30`).
- **Cost.** No frames at rest; 30 fps moving, 20 fps slow (`frame-gate.mjs:10-39`); resolution drops after 20 late frames (`device-budget.mjs:55-65`).

## Wireframe

- **Palette.** Background #0a0a0a (`lines.mjs:27`); one line colour #9cdbff (`S/index.html:23`).
- **Weights.** None: `gl.LINES` hairlines, one pixel. Weight is carried by alpha: 1 m grid 0.16, 10 m grid 0.42 (`ground-grid.mjs:22-23`); 0.85 over satellite, where a faint line vanishes (`wire-look.js:66`).
- **Depth fade.** Alpha = 1 − distance / fade, per vertex (`lines.mjs:16`). Fade is 450 m on foot, plus 2.5 m per metre of height, capped at 4 km; far plane 1.1 × fade (`fade.mjs:2, 10-17`).
- **Ground grid.** 1 m to 30 m and 10 m to 400 m, following the viewer in 10 m cells, segments cut to 2 m within 100 m so it drapes banks; drawn only on measured ground (`ground-grid.mjs:22-26, 66-106`).
- **Horizon.** No sky. Far ground drops by curvature with refraction, (1 − 0.13) / 2R (`lines.mjs:14-16`); a depth-only ground mesh hides lines behind hills (`lines.mjs:41-61`).

## Arrival and scale

- Targets over 3 km move the origin to the nearest kilometre and drop in from 400 m (`substrate.mjs:36, 144-152`); nearer ones glide.
- The glide is `descend()` (`nav-flight.mjs:149-178`): it eases through log(height) (equal time per halving); plan position arrives at 80 % of the time, leaving a vertical settle; duration 2 to 5 s (`:139-140`).
- Drone to Walk is a snap to ground + 1.7 m, refused inside a solid (`views.mjs:47-68`). `stringStand()` picks a clear spot facing the asset (`nav-flight.mjs:117-124`).

## Six techniques to lift

| # | Technique | Source (globalgrid2050@9a12d0e2) | Drone View file | How |
|---|---|---|---|---|
| 1 | Log-height descent with the vertical settle: the "drop" of addendum 10 and the landing | `S/world/nav-flight.mjs:139-178` | `pilot.js` flyStep (WP12) | Vendor verbatim; extend the existing arrival.mjs header entry |
| 2 | Fade distance that grows with height | `S/world/fade.mjs:2-17` | `pilot-horizon.js:40` fadeAt | Vendor verbatim |
| 3 | Eye-height ground follow, eased, re-seated every frame | `S/world/views.mjs:19-34`; `E/walk-fps.js:54-55` | `pilot.js:879` (the AGL floor) | Re-implement |
| 4 | Landing dip: touchdown and hover settle felt, not shown | `S/world/jump.mjs:17, 26-30` | `pilot.js` flight feel (WP28) | Vendor verbatim (`dipAt`) |
| 5 | Near ground grid, 1 m and 10 m, 10 m follow, measured ground only | `S/world/layers/ground-grid.mjs:22-26, 66-106` | `pilot-horizon.js` plan | Re-implement (Canvas 2D); cite the constants |
| 6 | Measured frame budget, zero cost at rest | `S/world/device-budget.mjs:49-65`; `frame-gate.mjs:10-39` | `pilot.js:892` step | Re-implement |

Vendored items need a row in `theme/LICENSE-MANIFEST.md`: the source is CERN-OHL-S-2.0 and `pilot.js` relies on a per-item Apache-2.0 grant.

## Verdict: land and walk

**Feasible, as a wire walk, as the last step of helicopter, hover, land, walk.** It fits addenda 9 and 11: a helicopter lands, the camera stays first person, and no new button is needed (descend to the floor to touch down; climb to lift off).

Four things in Drone View stop it today, all in `pilot.js`:

1. The floor is ground + 15 m (`:879`); walking needs 1.7 m.
2. The near plane is 2 m (`:200`); at eye height it clips the ground at your feet. The site world uses 0.05 m.
3. Stick acceleration is at least 30 m/s² (`:868`); walking needs a 1.4 to 8 m/s cap.
4. The grid step never goes below 100 m (`:666`).

Two limits remain and must be stated on screen, not hidden:

- Terrain is Terrarium zoom 12 (`:114`), about 24 m between heights at 51°N: the ground underfoot is an estimate.
- Imagery stops at zoom 15 (`:684`), about 3 m per pixel: a blur at eye height. So the walk should be drawn on the dark wire ground with imagery dimmed.

No collision data exists for substations; walk without solids first.

Colour: keep GridAtlas chrome (panel #071116, ink #e8f5f6, line #18343b). #9cdbff is already Drone View's wire (`pilot-horizon.js:27`); do not import #0a0a0a.
