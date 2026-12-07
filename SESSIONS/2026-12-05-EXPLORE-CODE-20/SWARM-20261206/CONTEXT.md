# CONTEXT: what we are doing tonight, and why (kept by H1; updated 01:20Z, 7 December (machine clock)

One page. If this disagrees with STATUS.md on a fact, STATUS.md wins on the fact; this page is about intent.

## Tonight's only work (addendum 59, 00:17, VR-1)
"Almost like a virtual reality model of the grid superimposed on satellite data, LiDAR used to enhance procedurally, and Grid Explorer walk mode developed." A: the model (ENGINE-1, grid-engine.mjs: lines, lattice pylons with sag, substations, REPD, flow, on terrain). B: LiDAR sets heights and massing as a visitor would see them, not engineering detail (addendum 58); every item labelled measured, LiDAR-derived or procedural. C: walk mode, fixed in a new dated Grid Explorer build. Everything else stops after its current step. Freeze 03:00Z, publish Drone View 5 by 04:00Z (addendum 60): pointer move, read back, picture sheet, manifest, homepage listing; a plain-words morning summary. The acid test still holds: GridAtlas finds, the 3D view shows.

## What the owner is trying to achieve
- **The acid test** (addendum 27): on his phone, he can easily navigate GridAtlas in 3D, to learn project development geospatially. This is the definition of done.
- **What "GridAtlas in 3D" means** (addendum 28): GridAtlas is the navigator and head-up display (search, layers, vicinity, the whole country). Drone View is the 3D view of the same place, with real satellite pictures first, so a person feels the scale of the grid. The two are joined both ways at the same place (addendum 20).
- **What he wants to do with it** (addenda 20, 48): survey land and grid with ease, and study any spot on the map: tap it and learn what is there and what is near. Plan a 1,000 or 10,000 acre site, or a cluster of charging points, inside a window of about 10 by 10 km.
- **Who it is for** (addenda 30, 32): everyone, from a child explorer to a 400 kV power-systems PhD, and AI agents. Geospatial animation and navigation of the grid; not a tool for serious studies. He reads the product, not code.
- **The long view** (addendum 30): 10,000 hours over 24 years to 2050. What he learns tonight must still work in 2050: how you move, find, read a card, get back, and what the colours and honesty words mean never change.
- **Why it exists** (addendum 14): compress time, so a member of the public sees the answer to a grid question in seconds; let people and government see where the bottlenecks are, by measured facts, not accusations.
- **Tonight**: tested on GitHub and shipped by 03:30 to 05:30 on 7 December (addendum 46). Authority is delegated; anything can be rolled back; nothing irreversible without its way back written first.

## Standing rules (the line we hold)
0. Add, never withdraw (addenda 61, 62): new looks and layers are added beside the old; the dark navigator look he loves (stylised grid, moving dots, orange substation outlines) is protected as a first-class choice, and satellite stays the default.
1. Unknown is never zero: "not stated", "not recorded", "unavailable", never 0 or a guessed class.
2. Illustrative public data, not live; not operational telemetry; not a connection study. Estimates are labelled "straight-line estimate, not a route".
3. Only what can be seen may move: pylons and rising substations only where the source tags them overhead or outdoor; nothing underground, indoors or estimated animates.
4. A layer he switches on is drawn at every height, or its row says why.
5. Neutral, government-level, professional tone. No badges, streaks, points, praise or anything built to pull a person back; considered play like the chess is fine. No emoji, no hype.
6. Evenhanded facts with sources and dates; no organisation named at fault; no ranking of assets by harm; no protection or access detail.
7. Satellite and dark chrome are the default; never open on a light view. GridAtlas is the reference for colour and for how navigation should feel ("when in doubt, do the same test in GridAtlas").
8. Letting go means hover. Any touch stops an automatic flight.
9. Preservation (23:22): nothing established is removed or degraded without the owner's say and a side-by-side comparison; a replacement ships with or before the removal; tests never changed to expect worse. Every release says what it inherited, improved, changed or removed.
10. Protect Drone View like GridAtlas (addendum 51, PROTECT-1): immutable dated generations, a preview link first, live and rollback as a one-line pointer change. Testing for pictures, touch and layout in headless mobile browsers (390x844, Chromium and WebKit).
11. Neural first; at most 20 Opus agents; no force pushes; anything for the owner in plain words, no file names or numbers alone.

## The few decisions that matter most right now
- **Live at 00:15Z:** Drone View 4 + 4b (stop, speed law, 3 s Fly here, 132 and 66 kV at every height). GridAtlas 202612061623. Grid Explorer fixed as a new dated build (202612062324; old builds frozen). GridAtlas 202612062355 live since 00:10Z with the "3D" button (all earlier cartridges kept). TF15: the button lands over the place on live; the arrival zoom waits for A5. Ready to land: 4c (pylons, sharp ground). Contract: school/GRIDATLAS-WAY.md (rule 1: nothing lost without his say-so).
- **Owner asks also in flight:** one animation engine file, grid-engine.mjs (ENGINE-1: wrap existing code, no second engine); LiDAR models of major substations (LIDAR-1: heights and shapes at about a metre, not equipment; weeks at the polite request rate; five pilot sites first).
- **Now, in order (addenda 52, 53):** (A) pylons and sharp ground live fast inside a protected release: 4c = B14 + N4 + B06 + A6, first as a preview generation, then live by moving a pointer; then 5a the fingers, 5b ART-1, Grid Explorer (GE1) separately. (B) Drone View gets GridAtlas's structure: an immutable shell, SHA-256-checked modules, one release pointer (GV1, IG6). Learning before making: every lane studies GridAtlas's process (GRIDATLAS-SCHOOL) and tests against it all night; no new features until GRIDATLAS-WAY.md exists.
0. **He judges by what he sees** (addendum 50, 23:17): on train 4 at Thorpe Marsh he saw blurred ground, a black untextured block, lines flat on the ground and no pylons, and called it worse than his September Grid Explorer art. Pictures are now a release criterion: a phone-size side-by-side sheet (Drone View, GridAtlas satellite, September overlay) at fixed spots before each push (ART-1). Train 5 should carry the ground (B06, A6) and the pylon art with the fingers.
1. **The way from GridAtlas into 3D must be on the live site, not only in a preview.** The "Open in Drone View (3D)" button exists only as preview 202612061920 (draft PR 174). Merging 174 keeps production unchanged. For the acid test the live GridAtlas generation (now 202612061623) needs a composition that includes the button, checked at phone size. Now NIGHT.md item 7, owner GA1 (also checks live GridAtlas at phone size).
2. **Ship the trains, then the hands.** Train 4 is live since 23:00Z (stop, speed law, 3 s Fly here, arrival; landmarks out). 4b was pushed 23:23Z (d2988c0): (132 and 66 kV at every height, his explicit ask) next. In train 5, the map's hand (pinch where the fingers are, drag to pan: N2, A4) matters most: every tester (T01, F1 to F5) found the fingers never reach a site, and that is the gesture GridAtlas taught him.
3. **Find and tap must land on the right thing.** Testers found: "Thorpe Marsh" picks a 66 kV point first; Penfro opens for Pembroke; the solar farm cannot be found by name in GO; from the whole country nothing is named. Studying any spot needs a tap to say what is here and near (nearest substations by voltage and distance, projects within reach), not only "location only".
4. **Honesty faults that are live now get a slot tonight**: moving dots over tunnels and dashes on estimates (D7, running since about 22:20Z), an unknown voltage drawn as 33 kV, "0 MW" for unknown size (D5), pins under 5 MW (and all unknowns) vanishing from 2,500 m (R3).

## Open questions H1 is watching
- The sandbox cannot reach the satellite host, so every picture made here shows the stylised grid (his 00:51 screenshot was one of ours). The satellite column of each picture sheet must come from GitHub (IG5); sandbox pictures get a caption. The give-up after 8 failed tiles (pilot.js:177) is still a real fault: TF1 adds retry with backoff.
- The pointer is being pinned (IG6, Z2) before 03:00, so the 03:41Z nightly rebuild cannot change live; 4c then goes out as a preview at once.
- The pylons the owner wants are ART-1's: N4 alone draws 0 to 1 lattice towers a view (233 m to 2.5 km), ART-1 13 to 18 plus the black-frame fix; ART-1 must be READY in 4c before its preview. A named red may go to a preview, never to live.
- LiDAR at Cleve Hill already streams after arrival (bare earth, flat marsh: little to see). "LiDAR relief" hillshade layer inside TR06 adopted (LIDAR-1), with the honest fallback line.
- Drone View 5 freeze list (NIGHT.md 00:55Z): 4c pylons, ART-1, A5, TR06 ground label, Walk here link, TF20 card line, PO1 badge removal; hard cut at 02:30 for anything not green.
- The renderer: Drone View draws on a flat 2D canvas; GridAtlas and Grid Explorer draw on the GPU (MapLibre GL, real terrain). Near-VR fits the GPU. Asked: keep ENGINE-1's API renderer-neutral and measure the canvas ceiling; develop walk mode in Grid Explorer tonight and link Drone View to it at the same place, port later.
- Vaccine for the morning's CVAA fold: "a rule filter that leaves zero items on real data fails the gate" (the pylon loss).
- I4 is building the table of what was lost since cosmic 31af5841 (in STATUS.md).
- Why the pylons went: WP15 (cosmic 018159d, 17:35Z) applied "towers only where tagged overhead" to a file with no tags, so zero towers; N4 (the fix) is still only in train/5-pre. Asked for a table of everything removed since cosmic 31af5841.
- Live GridAtlas 202612061623 at phone size: GA1 checking now.
- STATUS.md part 5 still files PR 174 under "only the owner"; since addendum 46 it is the coordinator's (NIGHT item 7).
- Is integration tooling (genome, boards, statements) helping trains move, or becoming its own product? IG1 found no conflicts among 15 pending packages: the limit is now deploy time and the browser slot.
