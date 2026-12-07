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
