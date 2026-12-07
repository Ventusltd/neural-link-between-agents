# ENGINE-1: D7's input to ART-1's design (animation budgets, nothing animating unseen, 220 kV)

Lane D7, 7 December 2026. This is input for school/ENGINE-1-DESIGN.md (ART-1 leads). It is not a second design. It is built on pkg/D7 06f1b42 (candidate train/4-pre plus D6) and V2's review.

## 1. Nothing animates unseen (owner addenda 17 and 18): one rule in the engine, not in each layer

- **The engine asks one question per animated thing:** `seen(section)`, which is today's `PILOT.seen` (pilot-lines3d.js). Animation (flow, a pylon rising, a substation rising, a pulse) runs only when the answer is `seen` and the placement is `overhead` (`PILOT.lines3d.classify`, bits 0-1). Cables, tunnels and "not recorded" sections are drawn still. Being unknown never earns motion.
- **Pass segments as segments.** pilot-dark.js sent separate segments and pilot-darkfx.js joined them into one polyline. That drew made-up straight lines between unrelated segments, and dots ran along them (3 of the 4 dots V2 saw over City Road's tunnels). The engine's line record should carry its section id and code with each run of vertices, never a bag of points. If a section's code is lost, its motion must be lost too.
- **Estimates never move.** Straight-line vicinity links and any guessed geometry (pylons at bends) are drawn still and labelled ("Straight-line estimates, not routes").
- **Reduced motion:** one switch (`P.reduced` or the media query) read once by the engine. Every animated channel then returns its end state: rise share 1, no flow.
- Tests to carry over: headless/test_d7_nothing_hidden_moves.mjs (fixture cable / overhead / unrecorded, City Road at a 10 km focus) and V2's check D. Both read drawImage calls in the flow layer. When the engine draws flow, keep the flow channel on a named layer so the check stays exact.

## 2. Animation budgets

- **A fixed cap per channel, set by level of detail, inside pilot-budget.js `caps(v)`.** The engine should not keep budget numbers of its own. Today's constants: flow dots `FLOW_MAX_DOTS` 180, spaced at least 160 m apart and moving at 40 m/s, which is decorative and measures nothing. The darkfx quality steps down above 3.0 ms a frame and up below 1.4 ms, with a 4 ms target. The tower and beacon caps are in pilot-lines3d.js `newFrame`. Proposed: `caps(v).anim = { dots, risers, pulses }`, with zero for all of them during a jump (`P.budget.jumping()`).
- **Cost to plan for (V2):** segments stroked per frame rise with B11-whole: median 2,248 to 3,698 at 300 km, worst frame 5,731, and 8,340 in the dark view at 24 km pitched. Animation must take from the same pool after the lines, never before. A frame below 30 fps at Thorpe Marsh is a red (ENGINE-1 rule 4).
- **First load:** animation code loads with the engine through `PILOT.need`, below 5 km. Nothing animated is in the first picture.

## 3. Voltage classes: one table, GridAtlas's colours, unknown its own class

- **Classes:** 400, 275, **220**, 132, 66, 33, and **'u'** (voltage not stated). Thresholds as in D6 and D7: values in volts divided by 1000, `parseFloat` so that '220000;132000' reads as 220. Bands: ≥350 is 400, ≥250 is 275, ≥200 is 220, ≥100 is 132, ≥50 is 66, any other positive value is 33, and missing, empty, NaN or ≤0 is 'u'.
- **Colours, from GridAtlas** (gridatlas@7425d712 atlas/releases/202608300453-atlas-v9/index.html:146-150): 400 #0054ff, 275 #ff0000, 220 #ff9900, 132 #00cc00, 66 #b200ff. 'u' is the neutral #6f7782 (pilot-lines3d.js COL.u, D6). It is never larger, taller or brighter than 33 kV.
- **Today these live in six copies:** pilot-dark.js BANDS, pilot-highway.js KV, pilot-darkfx.js COL (a glow-shifted copy), pilot-lines3d.js COL, pilot-grid.js and pilot-zoomout.js. The engine should export one table, `classOf(kv)` and `colourOf(cls)`, and the old files should read it. A CVAA vaccine can then forbid any other `kv >= 400 ?` ladder in the theme folder.
- **Still missing:** GridAtlas has a 220 kV row, and Drone View's Grid panel does not (pilot-grid.js, train 4b). Substations at 220 kV are now labelled 220 kV in the whole-country layer (D7, Crossaig).

## 4. Asks to ART-1

1. Put `seen` and `placement` in the engine's section record, and declare in the API that `frame()` animates only `seen && overhead`.
2. Put the class table in the engine (section 3), with 220 and 'u'.
3. Put the animation caps in `caps(v)`, with zero during a jump. I can write the headless budget check (dots, risers and pulses per frame against the caps, at Thorpe Marsh and City Road, in both views) once the API is fixed.

vaccine filed: none yet. I propose "animation-only-on-seen-overhead" and "one-voltage-class-table" for IG4's CVAA package.
