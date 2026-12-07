# V2-S3 flood views: the products checked by eye, and the layers built

V2-S3 (order VR-2; owner addenda 63, 64 and 68: flood monitoring "could be valuable"), 7 December 2026, 09:31 to about
11:00Z by the machine clock. Package pkg/V2-S3 (two commits on train/dv5b-pre d027a44); nothing pushed.

## For the owner, in five lines
- At a site's 5 x 5 km box, Drone View can now show two flood views, each off until switched on: the radar water
  estimate and the Environment Agency's flood zones. Nothing you have changes; with both off the picture is identical.
- Each says what it is, on screen and in the panel: "Radar water estimate, 6 Dec 2026, not a measured flood" and
  "EA Flood Map for Planning zones, not a live flood".
- Cleve Hill: the radar's "water" is the tidal Swale and real ponds, not a flooded farm. About 9 ha of shiny panel faces
  also read as water, and the label says so. The whole farm lies in Flood Zone 3, behind its sea walls: planning context.
- Little Crow: radar water is one lake in the south-west corner; the site is outside Zones 2 and 3.
- No flood warning is shown unless the EA's live service answers the phone, with the time of the reading. When it does
  not answer, the row says none is shown. This machine cannot reach the EA, so the live path is proved only in tests.

## 1. What was looked at
- The products in drone-view pull request #10: `imagery/sites/202612070325-47741748570/` (branch
  imagery/import-sites-47741748570, 30acc52), copied byte for byte from data-grid-gb site-imagery run 47741748570
  (V2-S1's import; its zip SHA-256 equals GitHub's digest). The coordinator is merging #10.
- For each box: the radar water estimate (`s1/water-estimate-20261206.png`, 500 x 500 on the box's 10 m BNG grid), the
  zones (`flood/flood-zones.geojson`, WGS84), and the same box's newest Sentinel-2 true colour as the reference.
- How: sheets of true colour, then radar water over it, then zones over it, with a 1 km grid (scripts and numbers below).
  Zones went from WGS84 to the box grid with pyproj's best available operation, the one the build used ("OSGB36 to
  WGS 84 (6)", Helmert; the OSTN15 grid was not on the runner). Each polygon was filled on its own mask, so a hole never
  erases another feature. The sheets are on this machine (`/tmp/vk/build/V2-S3/look/*.png`); Neural takes text.
- Shares were counted from the PNGs and agree with the manifests (Cleve Hill 0.1096, Little Crow 0.0018).

## 2. Cleve Hill, repd-6502 (BNG 600560 161500 to 605560 166500)
**EA flood zones (222 areas): in the right place. Show, as planning context.**
- Zone 3 covers the Graveney marshes, the whole solar farm behind its sea walls, Sheppey's south shore and the low
  ground round Faversham and Oare creeks: 1,523 ha (61 % of the box). Zone 2 adds 32 ha (V2-S1: 1,502 and 31 ha by an
  affine fit; the small gap is the hole handling).
- The zones stop where the ground rises: the glasshouse hill, Oare, the fields in the south-east, and Cleve Hill itself.
- The Swale's channel is outside the zones, and its edges follow the shoreline seen in the true colour.
- 175 features are zone 3 and 47 zone 2 (`flood_zone` FZ3/FZ2; `flood_source` sea, river, river and sea). Origins vary:
  modelled, recorded, direct rainfall model, and mixtures, so the row lists them rather than saying "modelled".
- Two features (55 and 66) are GeometryCollections: 21 polygons and 3 stray lines left by the build's clip to the box,
  all zone 3. A drawer that takes only Polygon and MultiPolygon drops them (the real count falls from 175 to 173).

**Radar water estimate, 6 Dec 2026, 17:40 UTC (Sentinel-1C): plausible. Tidal water and ponds, not a flooded site.**
- 11.0 % of the box is radar-dark: 27,405 cells, 274 ha.
- 92 % of those cells (25,199) lie north of the sea wall: the Swale's channel as it was at the radar's hour.
- Real water south and south-west of the farm shows too: a lake by Faversham and the ponds near the glasshouses.
- 990 cells (9.9 ha) lie within the farm's extent on the picture: specks on the panel blocks. These are panel faces
  reflecting the radar away, not water. V2-S1 counted about 900 on the blocks; the label now says "about 9 ha of panel
  faces read as water".
- The radar's tide and the true colour's tide differ (V2-S1). The row gives the capture hour from the scene id.

## 3. Little Crow, repd-6557 (BNG 491020 408010 to 496020 413010)
- Radar water estimate, 6 Dec 2026, 17:41 UTC: 0.18 % (455 cells), one lake in the south-west corner, beside the
  steelworks' edge. Nothing on the site. Show.
- EA flood zones (10 areas): zone 3 19.0 ha and zone 2 5.1 ha along the stream and lake in the south-west corner, plus
  slivers at the north-east edge. The site is outside Zones 2 and 3. Show.

## 4. Placement: how close the drawing is to the data
- The radar picture is laid between the box's own WGS84 corners (the manifest's polygon_wgs84), bilinearly, as a mesh of
  affine triangles on the ground (up to 8 x 8 cells; one per 180 px of the box's span). Against the exact BNG to WGS84
  transform at 51 x 51 points, bilinear from the four corners is within 0.62 m at Cleve Hill and 0.67 m at Little Crow.
  An affine from three corners would be 4.9 and 5.3 m out: the box is turned 2.3 and 1.1 degrees off true north.
- The build used the Helmert operation both ways (warping the radar into BNG, and the box corners back), so the two
  stay consistent. Its absolute accuracy is a few metres; the radar's cells are 10 m.
- The zones are drawn once onto a 1,024 px picture over the box's WGS84 bounds (about 5 m a pixel), clipped to the box.

## 5. The licence of the flood zones
- The build recorded "not stated by the service" (the OGC API's collection gave none).
- The Environment Agency's own record on data.gov.uk, "Flood Map for Planning - Flood Zones" (publisher Environment
  Agency, last updated 22 Oct 2026), names the licence "Open Government Licence", says "Use of this data is subject to
  the licence identified", gives the attribution "(c) Environment Agency copyright and/or database right 2025. All
  rights reserved.", and lists the very OGC API address the build read. Read on 6 Dec 2026 through the fetch tool's
  stored copy, so it is a summary of the page, not its bytes.
- The Defra Data Services Platform record (same dataset id, 04532375-a198-476e-985e-0579a0a11b47) gives the same
  attribution and names no licence in its text.
- The EA's collections endpoint on its geoservices host was refused to the fetch tool (robots); not retried.
- So the label says the licence with that source, and only for a view whose source is that address. Any other source
  reads "licence unconfirmed", with what the build recorded. data-grid-gb could record the EA's statement itself.

## 6. What was built (pkg/V2-S3: 4431920, f04b5e8 on d027a44)
- `pilot-flood.js` (new, lazy, 41,000 bytes): three rows in TF15's views and layers panel, all off by default.
  - Radar water estimate: drawn inside the box only; the row gives the capture date and hour, the share radar-dark,
    the platform and, for the checked Cleve Hill picture only, the panel faces. On screen, a caption in two or three
    lines at the box's corner (a 54-character label does not fit a 390 px screen in one line), and the credit line.
  - EA zones: zone 2, then zone 3 over it, fills only (the EA serves zones in grid chunks); GeometryCollection members
    drawn; a feature whose zone the file does not state is drawn as such, never guessed.
  - EA warnings: read by the browser from the EA's real-time API only when switched on, again every 15 minutes while
    on; levels 1 to 3 are in force; each with its own time and the read time. Not reached: "none is shown".
- Lazy: nothing is fetched until the panel opens or a view is switched on. A box's manifest and pictures load only
  over the box (within about 2 km), below 25 km. Each picture's bytes are checked against the manifest's SHA-256 where
  the browser has crypto.subtle; a mismatch is refused and said; elsewhere the row says "not checked here".
- `pilot-layers.js` (TF15): a third group, site views, fed by `PILOT.viewSources` (SAT-1 design section 3). Hidden with
  no source, so the section is as before. V2-S2's dated views can register the same way.
- First load: 1,124,058 bytes against 1,123,960 on d027a44 (+98, the lazy meta tag). Code loaded when needed: 133,527
  bytes against 97,869 (+35,658: this module and the panel's group).

## 7. Tests and checks
- `headless/test_flood_views.mjs`: 56 checks on the package, 57 with the lazy meta. Red on d027a44 (no module), red with
  the module but not the panel group, red with the GeometryCollection branch taken out ("areas: 1 in zone 3").
  It checks the labels, lazy loading, inside-the-box clipping on screen, SHA-256 refusal, the licence with its source and
  the unconfirmed case, the one-picture caveat, warnings (none, an alert, not reached), 404, offline, 30 km, and the
  frame call for call against the frame without flood layers (the dark navigator unchanged).
- TF15's panel test 40 checks, TF20's labels 9 and 6 xfail (as on d027a44); on Drone View 6 (25f97a2) plus this package,
  the panel test 42 and this test 57. Both commits cherry-pick cleanly onto 25f97a2.
- CVAA on the package: GREEN, no new finding. Its "LOWER" lines (unknown-never-zero 9 to 7) are not a cure: the vaccines
  read a 4 MiB snapshot, and the new files push pilot-highway.js:48 and pilot-inspect.js:215 out of it. Do not lower
  the baseline from this run.
- ci.sh at priority 3 with I3's LINE_POINTS and PYLONS_FP, on pkg/V2-S3-ci 301578b (the package plus WP01's two hunks):
  "ci.sh GREEN: 0 broken, 15 expected, 1 not run; no browser process seen; 252.9 s", "ci.sh with cvaa: GREEN"; I5 recorded
  15 expected on d027a44 too (NEXT.md); headless:flood_views "57 checks passed".

## 8. Not proved here
- The live EA read against the real service: the EA host is refused by this machine's proxy, so CORS is unverified.
  V2-QA's GitHub phone run should show a read time or "not reached", never a stale "none in force".
- Frame cost on a phone (at 2.5 km the two views drew 75 textured triangles); colours and caption legibility on a real
  screen over satellite and over the dark navigator.

## Findings
1. Two GeometryCollections in Cleve Hill's zones hold zone 3 (V2-S1). Fixed in the drawer, pinned by test.
   not a vaccine: one drawer's data-shape case, pinned by headless/test_flood_views.mjs.
2. A 54-character label is culled by the core's placer on a 390 px screen. Drawn as a two-line caption, tested.
   not a vaccine: a measurement of this module's words.
3. TF15's row words drop a note that begins with the state's own word ("could not load ...", "loading ..."). Worded
   round here; worth a line in pilot-layers.js. not a vaccine: a wording trap in one panel, noted for TF15.
4. The flood-zones licence is not recorded by the build. not a vaccine: a data-grid-gb fix (record the EA's statement).
5. CVAA's bounded snapshot hides findings when files are added. not a vaccine: noted for C1, who owns the baseline.
