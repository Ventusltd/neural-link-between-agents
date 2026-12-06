# Study any spot (kept by TF3; context helper, addendum 49). Updated 7 December 00:0xZ.

The owner's words (addendum 48): "study any spot on the map". Tap it, learn what is here and what is near.

## What works on live (origin/main ac0be44) and on train/5-pre
- A tap on bare ground shows the goto chip: coordinates, OS grid reference, distance from you, Fly here; a double-tap flies there. A tap on a substation, line or project opens that asset's own card.
- Vicinity panel (VGE): "Deploy at tapped point" lists up to 30 nearest substations / UKPN / REPD with straight-line distance; only from the panel, not from the tap.
- Steering compass (SN3, in train 5): "Steer here" on any card that names a place.

## What was weak (before TF3)
- The tap said almost nothing: no substations, lines, projects or ground height near the spot.

## What changed tonight
- pkg/TF3-1 (READY for I3): `pilot-spot.js` + `.css`. A tap on bare ground, or a 600 ms long press, opens one card "This spot":
  place line (OS grid ref, distance from you, ground height or "Ground height unknown here"); nearest three substations with voltage
  (or "voltage not stated"), straight-line distance and direction, plus the nearest at 275 kV or above when none of the three is;
  nearest line or cable of each voltage switched on (others "Not checked", never none); REPD within 5 km with status and MW
  ("Status not stated", "MW not stated"; register not loaded is said, "not the same as none nearby"); Fly here and Steer here on
  each row; caption "Straight-line estimate, not a route. Illustrative public data, not live". The goto chip is folded into the card;
  double-tap still flies. Loaded 2 s after first picture (B14 lazy meta: hunk /tmp/vk/build/TF3/HUNKS/pilot.html.diff). No new button.
- Test: headless/journeys/spot_study.mjs, 30 checks at 60 and 20 frames a second.

## Open / owners
- Lines are read from the grid layer's packed sections (`PILOT.layer('grid')._api.lines`): works, but a `grid:lineQuery` contract event in pilot-grid.js (W05) would be cleaner. Owner: whoever next touches pilot-grid.js.
- Projects need the REPD layer loaded once (Projects panel); the card says so rather than fetch on its own.
- Ground height is the terrain model (AWS terrain tiles), approximate; LiDAR where pilot-lidar.js has hooked in.
- Not yet seen in a browser at phone size (card layout with many rows): one look in I3's gate.
