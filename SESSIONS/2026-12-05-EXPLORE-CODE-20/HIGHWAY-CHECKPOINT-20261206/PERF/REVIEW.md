# PERF review of Highway lane drop-ins (GOVERNOR-47), 15:00 London

Must-fix (budget):
1. DARKSCADA `pilot-highway.js` hwy-national: two national 400/275 layers would exist (this and ZOOMOUT zoom-wide).
   Keep ONE: ZOOMOUT zoom-wide draws (it has `wide: true` and pre-simplified levels); DARKSCADA styles it or is dropped
   at lod >= 4. As written: NAT_CAP 9000 segments x 3 strokes (27k stroke-segments, budget 2,500 x <=3); scans every
   coarse segment with no cell index; fills the cap 275-first so a full pool loses 400 kV; no `wide`/`maxLod`, so
   ZOOMOUT's gate hides it at lod >= 4 anyway. Fix: delete the layer, or `cap = P.budget ? P.budget.take('hwy-national', 2500) : 2500`, loop 400 first, `wide: true`.
2. ZOOMOUT zoom-wide: no cap. Add `var cap = P.budget ? P.budget.take('zoom-wide', 2500) : 2500` and stop adding
   lineTo when spent; loop 400 before 275 for the cap (draw order can stay 275 under 400); node markers capped by
   `P.budget.caps(v).nodes`. Its minLen drop (1.5 km at lod 5) removes short connecting spans: `P.budget.snap` keeps them.
3. LINES3D: `setLineDash` per band per frame for cables is slow on phone Canvas (the darkfx header already notes it);
   use the darkfx dot-sprite approach, or dash only at lod 0. PT_BUDGET 2400 / BEACON_CAP 120 phone: fold into the
   shared pool (`take('lines3d', 2400)`) and `caps(v).nodes`; skip catenary/towers when `caps(v).towers` is false
   (and always during a jump).
4. HORIZON: `pts.sort` + createLinearGradient every frame; cache the gradient by (hy, h) and the sorted ring by origin
   version. MAX_LEVELS 18 is fine; cap total lines at 128 on phone.
5. HYPERJUMP: good (uses core flyTo, duration/peak). Its `source` should be 'hyperjump' (budget also detects >2 km).
   navigate(via:'network') must await `P.graph.load()` BEFORE calling flyTo (the budget holds graph.json during jumps).
6. GRAPH: graph.json 168 KB, fine; `path()` allocates 4 typed arrays of N per call (ok, not per frame). Never call it
   from a frame callback.
7. OFFLINE: 400 tiles x CONC 4 prefetch must pause while `P.budget.jumping()` and during first paint.
8. Core (ZOOMOUT apply_core): honour `PILOT.dprCap` in resize() (apply_perf.py does it); its pitch/zoom code is fine.
   HYPERJUMP core-patch and ZOOMOUT both add `o.duration` (clamps 0.3-60 vs 0.5-12): integrate ONE.
Integration order: apply ZOOMOUT, HYPERJUMP core patch (dedupe duration), then `apply_perf.py`, then lane modules.
