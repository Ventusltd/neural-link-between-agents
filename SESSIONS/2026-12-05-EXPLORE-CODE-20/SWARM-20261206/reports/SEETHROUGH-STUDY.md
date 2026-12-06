# SEETHROUGH-STUDY: See Through for Drone View

Keys. ST: kuiper-belt@2bc002f1 see-through/202611020012 (d descent.js, m model.js, s see3d.js). LK: same commit, learn-the-kuiper/202610050609. DV: cosmic@1b975ca3 tools/explore/theme (p pilot.js). M: measured, neural-link-between-agents@bdd8784, this swarm, reports/SEETHROUGH-STUDY-work: ST's model run unchanged in Node over 5,800 rows.

## A. What See Through does

1. **Stars.** 20,000 stars take evenly spaced keys of the code wafer; a key gives radius √(key+0.5) and a golden-ratio turn (d:977,1107-1108; ST/kuiper-law.js:43-55). A star is a line of code, not a substation (d:11): star j lands on row j of the release file (M rows), the rest gather round row p mod 5,800 (d:979-980), in one eased blend (d:600-609).
2. **Scanner.** Rings, ticks and an arm turning 60° a second with a fading wedge (d:192-198,558,688-707). Stars up to 34° behind it are redrawn larger; at rest they sit in 360 bearing buckets, so a frame visits only the wedge (d:644-674). A drag past 12 px points the arm at the finger and selects nothing (d:1129-1140). A tap picks the nearest star within 28 px and flies to its substation (d:1026-1034). Typing lights matches amber, each with a rim light at its bearing (d:676-681,739-757).
3. **GO and the fall.** GO takes the exact name, else the first containing it (d:414-425), rises to the stars, then runs a fixed 10 s clock whatever the distance: hold, gather, zoom 9, hold, zoom 16 (d:427-447,543-552). The camera then tips into 3D by itself; the model draws for 5.6 to 9.6 s (d:897; m:451; M).
4. **Views.** KUIPER stars only; MAP CARTO dark; SAT Esri imagery; 3D the map tipped, with terrain and the wire model (d:356-390).
5. **Joystick.** 3D and touch only: push flies, sideways turns, release stops (s:271-282,301-314).
6. **Links.** `#sub=<name>` searches and flies; `#key=<k>&space=<S>` is the identity; arrival writes the link (d:902-969).

cosmic's seethrough.js only frames this app by `#sub` or `#repo` (DV/seethrough.js:97,111).

## B. Drone View: has, lacks, can vendor

- Lacks field and scanner: Whole network draws only 400 and 275 kV (DV/pilot-zoomout.js:28,69); bearings are list text (DV/pilot-subfind.js:141,301); all 5,800 rows are joined (DV/pilot-graph.js:10-12).
- Has tap to card (p:1069-1076), name search (DV/pilot-subfind.js:181-190), arc flight (p:308-335) and `?node` links (DV/pilot-hyperjump.js:238-246); no 50 mile rule, no name link.
- Rise: towers at vertices plus infill (p:248-259,742-745), removed on train 3 (cosmic@171d4835 pilot.js:249-250); a substation is a square (p:769-777).

**Vendor verbatim** into `pilot-scope.js` (S each): arm and wedge d:192-198,558,700-707; rings d:688-697; star pass and sweep light d:621-675; gather d:600-609; tap and grab d:1026-1030,1117-1142; rim lights d:676-681,739-757 (K07's 739-775 runs into the spider). Into `pilot-seemodel.js` (M): m and pf.js whole.

**Licence** (DV/LICENSE-MANIFEST.md:3-16, test_pilot_static.py:248-259): a row per origin file with 40-hex commit and blob (d 5a81bceb, m f4f93e96, pf.js 786a9caf); grant "CERN-OHL-S-2.0 + Ventus Ltd Apache-2.0 grant (2026-12-05)"; the destination header carries the "additionally licenses" sentence and the key (as p:13-16); MapLibre and OpenStreetMap tables stay out. Simpler: the scope blocks stand unchanged, bar five phone-landscape lines, in LK/modules/descent.js (blob ddb8b021), Apache-2.0 by LK/NOTICE.md:7-11 (M same). Row :18 calls ST's model.js Apache-2.0; ST/LICENSE.md:5-6 says CERN-OHL-S v2.

## C. Fit to the addenda

- **9, 11.** Put the scope on the crosshair, turned by heading (ST is north up); grab only inside the ring, since a drag already looks round (p:1082-1087); none of ST's twelve buttons (d:1070-1100) or sounds; add reduced motion (ST has none). Word the arm as display, not sensing.
- **10.** Keep the grammar, up to the field then down (d:430,544-546); drop the clock, half of it holds; use the shared haversine, not ST's radius (d:113-116).
- **14, 15.** The gather runs both ways unchanged, joining cluster view and geography. ST's star keys are re-cut as the wafer grows (d:934-938,989-999): use K04's addresses.
- **7, 8.** Always black, cyan instrument, amber attention, GridAtlas line colours (d:24,38,1044). LiDAR: ST loads terrain only in 3D (s:172).
- **5, 16.** Mapped: the route; a tower at each line vertex, those under 60 m merged (m:173-174), stopping at mapped outlines (m:186-187). A vertex is a line point, not a mapped tower. Assumed: infill at the class span (m:178-179); tower shape and height (m:150-167); conductors and sag (m:431-441); and that the way is overhead: only coordinates are read (s:45-57) and the release has no power tag (M props). Measured: 56,085 towers, 3,527 infill; 20,118 stand on ways tagged power=cable, at 853 substations (St John's Wood: 186). On ways tagged line: 35,448 at vertices, 519 infill. Carry vertex towers only, on seen sections: filter `data.lines`, skip `est` groups (m:427) and spans.
- **17.** Test first: the substation rising, which runs for every row by itself, no tag read (d:374-375,897); towers and conductors (m:416-446). Drop the busbar "energise" flash (s:259). ST's one rule, "towers only on a published overhead circuit" (d:786-787), guards the 2D spider and needs an engine pack the page never loads (d:463-500; ST/index.html:10-16). Inside the fence 5,612 outlines are mapped (M); plant is by rule unless mapped (m:308-371): owner to rule.

## D. Lifts, ranked

1. **Scanner** (vendor, M; K07, WP19): lines and file as B. Test: 5,800 stars; at rest a frame examines 36 buckets; a tap within 34 px opens that card; a ring drag moves the arm, not the heading; reduced motion stills it.
2. **Mapped-only model after arrival**, `pilot-seemodel.js` (vendor m, pf.js; re-implement s:136-150 in Canvas 2D; M; WP20, K08). Test: row 303, St John's Wood, draws no tower and nothing rises; nationwide at most 35,448 towers, no infill.
3. **Gather both ways**, `pilot-scope.js` (vendor d:600-609, S; K06). Test: out and back returns every star within 1 px.
4. **Warp grammar**, `pilot-hyperjump.js` (re-implement d:427-435,543-552, S; WP12, K08). Test: over 80.467 km the leg passes field height; time grows with distance; a stick touch hovers.
5. **Bearing lights**, `pilot-scope.js` (vendor d:676-681,739-757, S; B05), fed by its nearest list and `subfind:results` (DV/pilot-subfind.js:242-245). Test: each match's rim light within 1° of its bearing.
6. **Link grammar**, `pilot-hyperjump.js` (re-implement d:902-929, S; B05, WP12). Test: `#sub=Drax` flies to the first of two rows (d:922-925); the arrival link reopens the same.
