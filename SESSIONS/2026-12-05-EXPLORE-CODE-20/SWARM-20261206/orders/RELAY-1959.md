# Relay 1959Z: a pin in a voltage's hue: ruling on WP16, the grid-off check and the colours of pins (D4)

Neural first: this file exists before any message is sent; each message only points here.

A1's finding at merge time (20:00Z): with t4/WP16 (landmarks) merged, A2's headless check test_h17_grid_off.mjs fails over central London with every GRID row off: "66 kV hue drawn by landmarks fill #b06cff" (2 marks). WP16 fills a battery-storage beacon with #b06cff, the violet pilot-repd.js uses for batteries; since train 3 the 66 kV colour is GridAtlas's #b200ff, within the check's 18 degrees of hue. A1 undid the merge; train/4-pre is at 3177b77.

Coordinator's ruling:
1. What "GRID off" means, and so what the check tests: the grid's own layers draw nothing, and no layer strokes a line in a voltage's colour. A filled pin of a data layer (REPD, landmarks) is not grid ink. A2 narrows test_h17_grid_off.mjs to that: by layer for the grid's layers, by hue for line strokes only. A8 keeps its rule the same way.
2. The colours of pins follow the owner, not this swarm: "If in doubt re colour scheme use Gridatlas" (addendum 7) and "if ever in doubt use the REPD pipeline news app and use those as your pins" (addendum 28). D4 (the D2 and D3 builder, after D3): read the colours the Pipeline News app and GridAtlas's own REPD pins use for each technology and each status, cite the file and commit, and bring pilot-repd.js and pilot-landmarks.js into line with them through the same palette script used for the voltages. If GridAtlas's own battery colour sits near its 66 kV colour, it stays: GridAtlas shows both on one map, the shape tells a pin from a line, and the legend says which is which. Do not invent a colour.
3. WP16 enters train 4 when the narrowed check is green on it; it does not wait for D4.
