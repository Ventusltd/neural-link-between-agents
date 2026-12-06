# ENGINE-1: one animation engine for the whole UK grid (owner addendum 55)

Owner, 23:44, verbatim: "It's looking good, go large on the animation engine, create an .MJS file for it if that's the right term essentially we are creating an animation of the entire UK power grid using satellite photos and DNO and TSO and OSM coordinates and REPD"

What it is: Drone View's animation engine as one JavaScript module file, `tools/explore/theme/grid-engine.mjs` (an .mjs file is a JavaScript ES module). It draws and animates the whole UK grid over satellite pictures:
- Ground: satellite imagery tiles with an honest credit and picture date, and a better offline ground than black.
- Lines: TSO (NGET, SPT, SSEN Transmission) and DNO lines, plus OSM coordinates, by voltage from 400 kV down to 11 kV.
- Pylons: lattice towers along overhead lines, rising as you approach, with conductors and sag (September and October art via N4 and ART-1). Pylons placed at line bends are labelled as estimated.
- Substations that rise; REPD projects as pins with "not stated" where the size is unknown, never 0.
- Animation: flow along lines, rise and fall with level of detail, nothing animating unseen (D7), and reduced motion respected.

Rules (these are not optional):
1. No second engine. ENGINE-1 gathers the existing code (pilot-pylons.js, pilot-grid.js's line layer, B11 and A7's level-of-detail law, B06 and A6 ground, D6 and D7) behind one module with a clear API: init(map), setData(sources), frame(camera, t), dispose(). The old files become thin wrappers or are retired only after a side-by-side comparison. That follows the preservation rule: whatever it inherits, improves, changes or removes is declared, and nothing is removed without the owner's say-so.
2. The GridAtlas way. The engine is a cartridge with a SHA-256 in the generation manifest. It ships first as a preview generation, then goes live when the pointer moves. It must pass GRIDATLAS-WAY.md's invariants and the CVAA vaccines.
3. Data honesty. Every source is named with its licence (LICENSE-MANIFEST), and nothing is shown as live when it isn't. Unknown is never zero. Estimated geometry is labelled.
4. Budgets. The first load stays under 1,200,000 bytes, so the engine loads lazily below 5 km through PILOT.need. Frame time is measured on the phone profile at 390x844, and a frame drop below 30 fps at Thorpe Marsh is a red.
5. Evidence. ART-1's matched-pose sheet (four places, eight heights, animation frames) is the acceptance test. It must not get worse in any cell compared with N4 and ART-1, and the black frame must be explained.

Lanes:
- ART-1 leads: design note first (school/ENGINE-1-DESIGN.md, the API and which existing code goes where), then the module.
- D7 joins after lesson S8 (animation budgets, unseen things that animate, 220 kV).
- GV1 makes it a cartridge.
- I3 integrates it after 4c.
- Testers verify it in step 3 of the school order.
Order of work: 4c preview (pylons) first; ENGINE-1 design in parallel; the engine itself rides train 5 as a preview.
