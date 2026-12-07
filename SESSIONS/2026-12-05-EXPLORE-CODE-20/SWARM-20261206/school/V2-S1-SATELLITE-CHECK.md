# V2-S1 satellite check: every site-imagery picture, by eye

V2-S1 (VR-2, owner addendum 68), 7 December 2026, 09:45 to 10:10Z (machine clock).

**What was looked at:** drone-view PR #10, `imagery/sites/202612070325-47741748570/`.
- Source: data-grid-gb site-imagery run 47741748570 (main 309b4c4a), artifact 16025414730.
- The zip's SHA-256 equals the digest GitHub records. The importer's `verify` gives ok.
- It got into a repository through drone-view PR #9's new `site-imagery-import` workflow (run 47792766762).

## For V2-S2, V2-S3 and the owner, in five lines
- Both boxes are in the right place, fully covered, and their newest pictures are cloud-free. They can be shown, dated and credited as they are.
- **Little Crow is being built.** Between 28 Nov 2025 and 8 Aug 2026, a grid of access tracks, a perimeter and a site compound appeared inside the September survey box. By 3 Dec 2026 the fields are grassed, and no panel rows show at 10 m. REPD Q3 2026 still says "Awaiting Construction": a neutral note, not a status.
- **The Cleve Hill change picture is the tide, not building.** About 25 of its 31 points are the Swale and its creeks (low tide and haze in 2025, high tide in 2026). The panel blocks show no strong fall.
- **Radar water and flood zones can be shown with their words:** "an estimate" and "planning context, not an event". At Cleve Hill the farm stands in Flood Zone 3 behind its sea walls, and radar marks 9 ha of panel faces as "water".
- **No hold.** Four caveats (below), and three small data faults to carry. None stops showing.

## How I looked
- Every box picture was opened at full size, on sheets with a 1 km grid and the site's anchors (REPD points, the September survey box corners).
- Overlays:
  - change and radar water drawn over true colour;
  - flood polygons drawn on the box grid (affine fit from the box corners, residual 0.13 px);
  - z13 and z14 tiles stitched with the box outline.
- Close-ups where something looked odd: the plume, the striped block, the Cleve Hill estuary, the August shadow.
- Shares were measured from the PNGs and compared with the manifests.
- Neural keeps the measurements and scripts in `evidence/V2-S1/` (measure.json, look.py, zoom.py, split.py, fz.py).
- The JPEG sheets are on this machine at `/tmp/vk/build/V2-S1/evidence/*.jpg`. Neural refused them ("this repository takes text"), and I did not work around that. look.py makes them again from the PR #10 branch.

## Little Crow, repd-6557 (box E 491020-496020, N 408010-413010; basemap newest capture 13 Jun 2025)

**Sentinel-2 true colour, 3 Dec 2026 (newest, tiles)**: **show**
- The place is right:
  - Scunthorpe steelworks fill the west half: long sheds, sidings, lagoons.
  - The track grid lies inside the September survey box.
  - Woods are to the east, and housing at the south-east and south-west.
- Whole box covered (no transparent cell). Box cloud 0.1 %, and none seen.
- Dark, with long shadows (December sun), but natural colours and no saturation.

**True colour, 28 Nov 2025 (earlier, tiles)**: **show, with a caveat**
- A steam plume from the steelworks shows at the west edge: about 1 km², with Sentinel-2's coloured band fringes, 2 km from the site.
- Otherwise clear (box cloud 0.3 %).

**True colour, 8 Aug 2026 and 22 Sep 2026 (extra, box picture only)**: **show**
- Clear (box cloud 0.6 % and 0 %).
- The fresh tracks and compound show brightest here.

**Change, 28 Nov 2025 to 3 Dec 2026**: **show, with a caveat**
- Measured from the picture: 3.73 % fell strongly (manifest 3.70 %) and 13.0 % rose (12.9 %).
- 1.2 points lie inside the survey box: the new track lines, perimeter and compound.
- 2.5 points lie outside it: crop changes in the fields north of the site, and works surfaces.
- The striped blue-grey block at the site's east edge was already there in Nov 2025, so it is not new.
- The plume leaves some green speckle at the west edge.

**Radar VV, 6 Dec 2026**: **show**
- Lines up with the true colour. The works and the town saturate white, and the fields are bright (wet ground).

**Radar water estimate, 6 Dec 2026**: **show, as "an estimate"**
- 0.18 % radar-dark: one lake in the south-west. Nothing on the site.

**EA flood zones (10 areas)**: **show, as planning context**
- 17 ha of Zone 3 and 5 ha of Zone 2 along a stream and lake in the south-west corner.
- 5 slivers under 0.2 ha at the north-east edge, cut from the tidal zone by the box edge.
- **The site is outside Zones 2 and 3.**

**Flood snapshot**: **show only as "as of 03:21Z 7 Dec, not live"**
- No warnings, no station within 5 km.

## Cleve Hill, repd-6502 (box E 600560-605560, N 161500-166500; basemap newest capture 29 Mar 2025)

**True colour, 23 Nov 2026 (newest, tiles)**: **show**
- The place is right:
  - the panel blocks on Graveney Marshes;
  - the substation compound;
  - the Swale, with Sheppey across it;
  - Faversham and Oare creeks;
  - Faversham town and the glasshouses.
- Whole box covered. Box cloud 1.7 %, and nothing seen: high tide, clear.

**True colour, 23 Nov 2025 (earlier, tiles)**: **show, with a caveat**
- Small clouds and their shadows on the east edge and over the Swale, and thin haze over the estuary (box cloud 6.4 %).
- The farm is plainly visible.

**True colour, 9 Jul 2026 and 25 Aug 2026 (extra)**: **show**
- July is clear, at low tide.
- August has one cloud shadow over fields in the south-east (box cloud 1.4 %).

**Change, 23 Nov 2025 to 23 Nov 2026**: **show, with the caveat on screen**
- Measured: 31.1 % fell strongly (manifest 31.1 %).
- 25.2 points lie in the estuary band north of the farm's sea wall (rows 0-185): the Swale and Sheppey's shore, at a different tide, plus 2025 haze.
- 2.0 points lie within the farm's extent: creek edges, and a field block at its north-east corner turning bare. The panel blocks themselves show none.
- About 3.9 points lie elsewhere, mostly fields to the south and the creeks.
- **Not construction:** the farm was built before both dates.
- Never quote 31 % as change on land.

**Radar VV, 6 Dec 2026**: **show**
- Lines up: a dark tidal channel, a bright substation, tracks.
- The radar's tide (17:40Z) differs from the optical one's.

**Radar water estimate, 6 Dec 2026**: **show, as "an estimate"**
- 11.0 % radar-dark: 92 % of it is the Swale channel, plus real ponds south of the farm.
- About 900 cells (9 ha) are specks on the panel blocks: panel faces, not water.

**EA flood zones (222 areas)**: **show, as planning context**
- Zone 3 covers 1,502 ha (60 % of the box), including the whole farm behind its sea walls. Zone 2 covers 31 ha.
- The zones stop at the higher ground (the glasshouse hill, Oare, and Cleve Hill itself beside the REPD point).

**Flood snapshot**: **show only as "as of 03:23Z 7 Dec, not live"**
- No warnings. Its "1 station" is a rainfall gauge, not a river gauge.

## Checks that hold for both sites
- **The box is inside the frame.** Every box picture is 500 x 500 on the box's BNG grid, with no transparent cell. The z11-z14 tiles fill the box outline exactly, with no gaps or seams. BNG north shows its expected small turn in web mercator. No tile lies outside the box (the importer refuses one).
- **Capture dates are right.** Every Sentinel view's date equals the date in its scene id and the date in its title.
  - Little Crow: 3 Dec 2026, 28 Nov 2025, 22 Sep 2026, 8 Aug 2026.
  - Cleve Hill: 23 Nov 2026, 23 Nov 2025, 25 Aug 2026, 9 Jul 2026.
  - Radar for both: 6 Dec 2026, Sentinel-1C relative orbit 59.
- **Licence lines are right.** "Contains modified Copernicus Sentinel data 2026" on the 2026 views, "... 2025" on the 2025 views, "... 2025-2026" on the change pictures. The radar licence is CC-BY-4.0, as the catalogue gives it.
- **"Newer than the basemap" is proven.** Every Sentinel scene is later than the basemap's newest capture (13 Jun 2025 and 29 Mar 2025). The Little Crow basemap predates the tracks.
- **Not checked by eye:** the basemap and Wayback views. No Esri bytes are stored; they are listed with their capture dates only.

## Three data faults to carry (none blocks showing)
1. **Two GeometryCollections in Cleve Hill's flood zones** (features 55 and 66). The clip to the box leaves polygons with stray LineStrings. A drawer must take their Polygon members, or 17 ha of Zone 3 goes missing. The EA also serves zones in grid chunks: draw fills, not chunk outlines. Fix in data-grid-gb `flood.py` by keeping only polygonal parts.
2. **The flood-zones licence is not recorded.** The manifest says "not stated by the service". Show that, or record the EA's own licence statement in data-grid-gb. Never invent it.
3. **Change pictures count water.** data-grid-gb could leave out cells that the scene classification calls water (class 6) in either scene. Until then the Cleve Hill caveat stays on screen.

Findings 1 to 3: vaccine filed: none (data-grid-gb fixes, not CVAA). The rules this check relied on (Copernicus year, dates against scene ids and titles, tiles inside the box, no Esri bytes) are tests in drone-view #9 (`tests/test_site_imagery_import.py`).
Little Crow's construction and Cleve Hill's tide: not a vaccine, an observation.
