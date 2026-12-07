# SEE-1: why See Through's substations look better than Drone View's, and bring the best across (owner addendum 69)

Owner, 09:33 7 Dec, verbatim: "And use another 5 agents to compare substation animation code from see through vs https://code.globalgrid2050.com/explore-code/pilot/#at=53.57809,-1.08390,68,300 it just doesn't seem as good as see through maybe newer lidar images will help?"

The pose: Thorpe Marsh, lat 53.57809, lon -1.08390, about 68 m up, heading 300 (Drone View's #at form; B04 notes #at carries no pitch).

Where the code is:
- See Through lives in Ventusltd/kuiper-belt, see-through/<dated>/: model.js (SeeModel.substation(record, data), with no site-specific code; the same function runs for all 5,800 rows), see3d.js (drawn with MapLibre GL JS 4.7.1 with terrain, the simulator overlay's method), pf.js (a classic-script copy of the simulator's place-frame.mjs), descent.js and kuiper-law.js. The dated editions are in editions/ with their tests. SEE-THROUGH.md is in cosmic.
- Explore Code also carries tools/explore/theme/seethrough.js, seethrough.css, SEETHROUGH.md and test_seethrough.py in cosmic.
- Drone View draws on a 2D canvas: substations come from pilot-grid.js (markers and columns by voltage class), N4/ART-1's pilot-pylons.js (lattice towers and conductors) and lines3d. Live is Drone View 5 (cosmic main 5e6c11a).

Rules: vendor See Through's model verbatim with repo@sha (photon rule), not a rewrite; add, never swap (addendum 62); the dark navigator look is protected; honesty labels (procedural vs LiDAR-derived vs measured); previews before live; GRIDATLAS-WAY.md.

Lanes:
- ST-1 (study): what See Through's substation model and drawing do, part by part (fences, gantries, transformers, busbars, buildings, lighting, animation, LOD), and what makes it read better. school/SEE-1-SEETHROUGH.md.
- ST-2 (compare): side-by-side at the owner's pose and two more (Cleve Hill, Bicker Fen), See Through vs Drone View 5: what each draws, with pictures through GitHub's runners where satellite matters, and headless canvas records otherwise. school/SEE-1-COMPARE.md, ending in a ranked list of gaps.
- ST-3 (implement): a Drone View cartridge that draws See Through's substation model (vendored model.js geometry) on Drone View's 2D canvas near a substation, as an added layer "Substation detail (procedural, from See Through)", lazily loaded, off the first-load budget, with the dark look unchanged. Package for V2-INT.
- ST-4 (LiDAR): would newer LiDAR help? Check the EA survey dates and coverage at Thorpe Marsh, Cleve Hill and Bicker Fen; compare the LiDAR massing (V2-L2, V2-L3) with See Through's procedural model; propose how LiDAR heights and footprints should drive See Through's model (LIDAR-1-PROCEDURAL-SPEC). school/SEE-1-LIDAR.md.
- ST-5 (QA): GitHub phone runs (Chromium and WebKit) of the same poses on live Drone View 5, on See Through's served page, and on ST-3's preview: picture-quality verdicts and frame time. Works with V2-QA.

## Facts found by the coordinator (09:40Z)

- The newest See Through is kuiper-belt see-through/202611020012/ (see-through/index.html links to it; kuiper-belt main 55cd1ee). Local clone: /home/claude/src/kuiper-belt (git fetch first; read with git show origin/main:path).
- It is served at https://ventusltd.github.io/kuiper-belt/see-through/. The deep link #sub=Thorpe%20Marsh&view=3d searches the name, flies to the first match, then opens the 3D view (descent.js linkFields/readLink; the fields are sub, key, space, repo, view; view is one of kuiper, map, sat, 3d).
- see3d.js draws the model as a MapLibre GL JS 4.7.1 custom layer (type 'custom', renderingMode '3d', WebGL) over a DEM terrain (map.setTerrain). model.js (40 KB) builds the substation: fence, lattice gantries (4 corner posts, frames and X bracing), busbars, transformers, buildings, portals, bays and towers, with sizes ESTIMATED by voltage class and placed from mapped OSM features where they exist. It has an arrival build-up timeline T (fence at 1.0 s over 1.6 s, gantry 2.3 s, plant 3.0 s, bays 3.6 s, towers 4.1 to 8.3 s). That is the "animation".
- Drone View has no WebGL: it draws on a 2D canvas. Substations there are markers and columns (pilot-grid.js), the towers are ART-1's projected lattice (pilot-pylons.js), and the ground comes from LiDAR relief. Any WebGL in Drone View would change the shell (SHELL-1's isolation boundary), so it is an owner decision, not a lane's.

## Owner ruling, 09:38 (addendum 71), and what it means

Owner, verbatim: "Adopt the see through code please 🙏 and make the change as a fresh new version then do CI CD testing"

1. Adopt See Through's substation code as it is. Vendor model.js and its drawing see3d.js verbatim with repo@sha (kuiper-belt main 55cd1ee, see-through/202611020012/), with pf.js and anything else they need, plus LICENSE/NOTICE. Prefer running see3d.js unchanged through a small adapter: give it what it expects from MapLibre, meaning a custom layer's onAdd and render with a Mercator-to-clip matrix computed from Drone View's camera, and a minimal map shim for the methods it calls. Don't rewrite it. If that can't work, the lane says why and takes the 2D-canvas path with model.js verbatim.
2. WebGL is allowed in this fresh new version only, inside an isolated, lazily loaded cartridge with its own canvas layered over Drone View's. It needs a shell-change record in SHELL-2's format. Where WebGL is unavailable, it falls back to the 2D drawing or to nothing, and never breaks the page. The older versions stay exactly as they are.
3. It ships as a fresh new version: its own immutable preview generation through V2-INT, after Drone View 6 (dv5b).
4. Then CI/CD: ci.sh and the pre-push guard with CVAA; drone-view-browser in Chromium and WebKit at 390x844, which prints whether WebGL is available, the frame time and any errors; the satellite sheet; and ST-5's and V2-QA's review. The pointer moves only when it's green, with a recorded ruling (pointer rule).
5. The dark navigator look is untouched (IG4's test), the first-load budget holds, and labels stay honest: "procedural; sizes estimated by voltage class; not a survey".

## Coordinator rulings, 10:06Z, on ST-1's three open points (sent to ST-3)

1. Camera: the visitor keeps Drone View's camera. The adapter feeds see3d.js the projection matrix from Drone View's camera and ground heights from PILOT.ground. It ignores see3d's own camera moves (fly-in, slow circling).
2. Rule 12 ("estimates never animate") against addendum 71: the owner asked for See Through's substation animation by name (addendum 69) and then said to adopt the code (addendum 71). So the arrival build-up is adopted in this layer only. While it plays, the label "procedural; sizes estimated by voltage class; not a survey" is on screen, and prefers-reduced-motion is respected. Rule 12 still applies everywhere else.
3. No towers on underground cable routes (OSM power=cable or the line data's cable flag). Towers go on overhead lines only.

Also: carry the real licence, CERN-OHL-S v2 plus the Ventus Apache-2.0 grant (kuiper-belt LICENSE-MANIFEST.md:25 mislabels model.js as plain Apache-2.0). Use ST-1's data/ folder fix (school/SEE-1-FOR-ST3.md section 11). The owner's Thorpe Marsh pose must show the 400 kV station (row 530) with its full compound. See Through's own link opens the 66 kV compound (row 3446). Drone View 5's BY_RULE=false (pilot-pylons.js:100-101) is left alone.

## Correction, 10:18Z

ST-4 found that the owner's pose (53.57809, -1.08390, 68 m, heading 300) faces rows 3458, 3446 and 3459, the 66 kV compounds, not row 530. Those three must show See Through's model there. Row 530, the 400 kV station, gets exactly what model.js builds, even if that is two gantries: adoption is verbatim, so model.js is not changed and no plant is invented. The earlier line asking for "the 400 kV station's full compound" is withdrawn. A LiDAR-fed See Through edition is ST-4's later proposal.
