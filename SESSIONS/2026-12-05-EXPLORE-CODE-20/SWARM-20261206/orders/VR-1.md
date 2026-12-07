# VR-1: the only work tonight (owner addendum 59)

Owner, 00:17, verbatim: "Remember I want almost like a virtual reality model of the grid super imposed on satellite data and lidar used to enhance procedurally and grid explorer walk mode developed that's all the 20 agents should I test and develop all night that's all"

The whole swarm now does three things, and testing of those three things, nothing else:
A. A near virtual-reality model of the GB grid laid over the satellite picture: lines by voltage, lattice pylons with conductors and sag, substations, REPD projects, flow animation, on real terrain. This is ENGINE-1, grid-engine.mjs.
B. LiDAR enhancing the procedural model: measured LiDAR heights and shapes set the procedural pylons' heights, the substation massing and the ground. The model stays procedural where LiDAR has nothing, and the label says which is which (measured, LiDAR-derived, procedural).
C. Grid Explorer's walk mode developed: a ground-level, first-person walk through the model, with its bugs fixed. It is developed in a new dated Grid Explorer build (via PR 253's guard) and ported into the engine as a camera mode in Drone View.

Everything off these three stops after its current step: finding and search, compass steering, survey cards, badges and tone sweeps, train 5's other slices. File what you have as READY or as notes; nothing is thrown away.

The rules still apply: GRIDATLAS-WAY.md, the preservation rule (nothing the owner has is lost), previews before live, phone budgets, and honesty labels. No second engine: ENGINE-1 gathers the existing code, Grid Explorer's walk mode, wireframe and terrain are vendored verbatim with repo@sha, and LIDAR-1's outputs come from data-grid-gb.

Lanes:
- ART-1: engine lead (A). Facade first, then development in steps, each one a preview with a picture sheet.
- D7: engine animation (A): conductor flow, rise and fall, nothing animating unseen, reduced motion.
- TF1: ground (A): satellite and terrain draping, the offline ground, horizon, no black frames.
- FX1: engine performance on a phone (A): frame time, memory, bytes, levels of detail at 390x844.
- TF2: placement accuracy (A): lines, substations and REPD against the data files at 10 km windows.
- LIDAR-1: LiDAR into the procedural model (B): watch data-grid-gb build run 47721102547, check models against imagery, and define how LiDAR heights drive pylons and substations.
- TF20: labels (B): measured, LiDAR-derived and procedural are clear everywhere; unknown is never zero.
- GE1: walk mode lead (C): study, then bug fixes in a new dated Grid Explorer build.
- TF4: walk controls (C): thumbs, ground following, stopping, eye height.
- TF7: walk navigation (C): moving between drone and walk, walking to a pylon or substation, the way back.
- TF15: round trip (A and C): GridAtlas, 3D, walk and back.
- TF8: visual regression (A, B and C): fixed-pose picture sheets at 20 sites, before and after each package.
- IG5: GitHub browser runs (WebKit) for the engine and walk previews.
- IG6 and GV1: release protection; previews for every engine and walk step.
- IG4: CVAA vaccines for preservation of the model (pylon art, ground, labels).
- I3: integrates A, B and C packages only, as small preview slices.
- Z2: ships 4c (the pylons) and then the engine and walk previews.
- I4, H1, H2: overview, why, and what and how, kept to VR-1.
