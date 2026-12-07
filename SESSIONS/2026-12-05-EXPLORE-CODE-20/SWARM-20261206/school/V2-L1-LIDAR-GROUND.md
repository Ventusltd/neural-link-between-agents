# V2-L1: LiDAR measured ground at Cleve Hill (OS square TR06), checked by eye

VR-2 lane V2-L1 (qualitative check), 7 December 2026, 09:30Z to 11:25Z by the machine clock. Order: orders/VR-2.md.

## Verdict: good with caveats

- **The measured ground itself is right.** It lines up with an independent copy of the same EA survey to within
  0.25 m (3 cm RMS in height). It shows the sea wall, the dykes and drains and the substation platform where they are.
  It has no seams between tiles and no holes on land, and "no data" is never drawn as 0 m. The height scale is right:
  the Graveney sea wall stands 3.6 to 4.1 m above the marsh behind it.
- **Caveats:** the survey predates the Cleve Hill Solar Park and its substation, so the ground there is pre-construction
  ground (problem 2). Over the estuary the data has straight-edged survey blocks and a flattened channel (problems 3 and 4).
  The 6.25 cm height steps show as faint contour rings in the relief (problem 5).
- **One fault in the live relief layer (Drone View 5):** the shading was drawn up to tens of pixels away from its own ground
  and from the satellite under it (problem 1). It is fixed and tested in package pkg/V2-L1 (SW/pkgs/V2-L1/, READY for V2-INT).
  It is not pushed.

## What was checked
- **Data:** Ventusltd/drone-view at 1c6697e317c1, `lidar/terrain/TR06/202612070105-47726047913/`. There are 983 Terrarium
  tiles at z14 to z16 plus 3 JSON files: 986 files, 19,000,176 bytes. Every file matches its SHA-256 and byte count in
  `manifest.json` (sha256 58a11495f17cfb45d6863ac14db969ed5cc01501adf868ca688eea37859f92bb). `index.json` is
  b272d81fbfcc09f64624bee25e7cce448e997479c14cc0897bc571c772dfec37.
  The source is the EA LIDAR Composite DTM 1 m (Source Cooperative copy), OGL v3, survey years not stated. The live site
  serves the same build: explore-code.yml installs `lidar-tr06-tiles.tar.gz` from cosmic's lidar-tr06 release (run
  47726047913, published once at 01:05:26Z, index.json 25,021 bytes).
- **Relief layer:** cosmic main 5e6c11a, `tools/explore/theme/pilot-lidar.js`, with the relief from commit 3d7d9ae.
- **Method:** the tiles were decoded here in Python (Pillow 13.0.0, numpy 2.5.3) into one mosaic per zoom. Hillshades use
  the relief's own sun (azimuth 315, altitude 45, slopes exaggerated x3). OSM came from GridAtlas's footprints, because
  Overpass was refused (see Refusals).
- **References:**
  - an independent EA 1 m DTM sample held in British National Grid (GridAtlas `mod/lidar-onsite/repd6502.json`:
    20,030 points at 5 m, 8 one-km tiles round 603057 E 163995 N);
  - OSM substation outlines (GridAtlas `mod/substations-footprints.odbl.json`, ODbL, traced from aerial imagery);
  - 44 solar park tracks and 24 inverter bunds estimated from Esri imagery dated 29 March 2025 (GridAtlas
    `mod/ac-trenches-6502.json`, ESTIMATED).

## Results
| Check | Result |
|---|---|
| Encoding | Terrarium. The blue channel is a multiple of 16 in all 57.5 M valid cells (vstep 0.0625 m) and alpha is only 0 or 255, so pilot-lidar.js's decode is right. |
| Height range and scale | -3.0 to 108.1 m ODN; the highest point is in the Blean woods at 51.3066 N 0.9778 E. Five N-S profiles across the Graveney sea wall, at 0.935 to 0.975 E: the crest is 5.3 to 5.9 m in four of them and 4.1 m at 0.955 E (not looked into further). The marsh behind is 1.5 to 2.1 m and the foreshore 0.6 to 1.1 m. The wall is 16 to 25 m wide at half height. Right scale. |
| Seams between tiles | None at z14, z15 or z16. At z16 the mean step across a tile edge is 0.041 m and inside a tile 0.041 m (p99 0.375 m for both, 1,388 edges). Each zoom agrees with the next: z15 against the 2x2 mean of z16 gives median -0.03 m, MAD 0.06 m; z14 against z15 gives 0.00 m and 0.05 m. |
| Holes and no data | No data is alpha 0, never 0 m. Exact 0.0 m appears 81,082 times, the same as its neighbouring values, so there is no spike. Inside the square 2.40 km² has no data, almost all one patch over the sea at 51.382 to 51.391 N, 0.972 to 1.017 E (around 16/32949/21827), plus 210 specks of under 100 cells at its edge. **No hole on land.** |
| Offset against the independent EA DTM (BNG) | RMS 0.028 m at zero shift. The best shift is 0.00 m E, 0.00 m N on a 0.25 m grid. Test of the method: a 1 m shift raises RMS to 0.065 to 0.085 m and is found exactly. The build's transform differs from the 7-parameter Helmert by 2.1 m E and 0.4 m N, which fits OSTN15 as the index names it. |
| Offset against imagery-traced features | The tracks taken from 2025 imagery run along the LiDAR drains and the sea wall's inner toe, with no offset visible in 1.5 m cells. OSM outlines 1810 and 5558 to 5562 sit on the platform, and each of the four ovals encloses a round structure. By eye they agree within about 2 m. |
| Sea wall along the Swale | Continuous from the mouth of Faversham Creek (51.345 N 0.896 E) to Seasalter (51.347 N 0.99 E), with its borrow dyke behind it; the Sheppey shore wall is visible across the Swale. |
| Dykes and drains | The Graveney Marshes drain network and fleets are there, continuous across tile edges. |
| Substation platform | A raised flat platform at 51.338 N 0.941 E on the north foot of Cleve Hill, with a balancing pond beside it, under OSM 1810 and 5558 to 5562 (Cleve Hill 400 kV and the London Array onshore substation). |

## Problems (tile ids z/x/y)
1. **FAULT, relief drawing, live in Drone View 5. Fixed in pkg/V2-L1.**
   - What: drawRelief drew every z16 tile as a fixed 2x2 mesh of affine triangles, but a perspective view is not affine.
   - Measured: at the sheet's Cleve Hill site (camera over 51.33974 N 0.93878 E, tile 16/32938/21841; heading 30) on a
     390x844 screen, as median / 90 % / worst distance from each drawn point to its own ground point:
     - 150 m tilt 45: 4.6 / 20.5 / 154.8 px;
     - 233 m tilt 12: 4.1 / 15.6 / 43.9 px;
     - 100 m tilt 20: 4.4 / 23.5 / 88.8 px.
   - This is Drone View's own code in the node harness. A camera model puts it at about 7 m (median) and 13 to 15 m
     (90 %) on the ground at the sheet poses.
   - Under it, the satellite is drawn with up to 4x4 quads per smaller tile, so the shading of the sea wall and drains did
     not lie on the sea wall and drains seen in the picture.
   - After the fix (head 2705a9a), same measure:
     - 150 m tilt 45: 0.75 / 1.61 / 4.29 px, 198 relief triangles a frame;
     - 233 m tilt 12: 0.72 / 1.62 / 4.28 px, 132 triangles;
     - 100 m tilt 20: 0.70 / 1.43 / 4.01 px, 234 triangles.
   - Triangle cost: 36, 28 and 28 were drawn before; the cap is 640. At 40 m some error is left near the bottom edge
     (90 % 1.7 to 2.1 px, worst 11 to 14 px, 208 to 280 triangles).
   - Projection cost: 948, 859 and 972 ground points projected a frame, against 90 before. A first version of the fix
     projected over 5,000, because it kept splitting the tiles behind the camera. Quads wholly behind the camera are now
     dropped at once, and the test holds the count under 2,000.
   - Phone frame cost with LiDAR on was not measured: PF1's budget test serves no LiDAR index.
2. **CAVEAT, survey date: pre-construction ground at the solar park.**
   - OSM outline 5653 (centre 51.33992 N 0.93868 E, tile 16/32938/21841) is the sheet's "Cleve Hill Solar Park 400 kV"
     site. It lies on undisturbed field, with the field's drains running past it.
   - The 44 tracks and 24 bunds seen on 2025 imagery leave no trace in the LiDAR. Track height minus the fields 12 m to
     either side has a median of +0.000 m over 13,874 samples.
   - So the composite predates the solar park. The label's "not verified against today's site" is right and matters most
     at this very site. The older platform (problem-free) is in the survey.
3. **CAVEAT, source data over water: survey patchwork in the estuary.**
   - A straight-edged block of roughly 2.6 x 2 km at 51.362 to 51.382 N, 0.979 to 1.017 E (z16 x 32946 to 32953,
     y 21828 to 21835) stands about 1.9 m above the -2.75 m water west of it (-0.8 m against -2.75 m).
   - Its diagonal west edge crosses 51.370 N at 0.9855 E (16/32947/21832).
   - It follows survey blocks, not ground. Drone View shows it as straight lines and a step over the water, and the relief
     exaggerates slopes x3. It is not a build fault.
4. **CAVEAT, source data: flattened channel.**
   - The Swale west of Faversham Creek is exactly -3.0 m over 519,025 z16 cells (1.2 % of valid cells, about 1.16 km²),
     from 51.345 to 51.357 N and 0.871 to 0.919 E (16/32926 to 32935/21836 to 21839).
   - No cell anywhere is below -3.0 m. This is a flattened water surface or a floor in the source, drawn as flat ground
     at -3 m (not 0 m). It is not a measured bed.
5. **CAVEAT, height steps visible in the relief.**
   - Heights are stored in 6.25 cm steps. On flat mud and marsh each step shades as a faint line (alpha about 37 to 46 of
     255), which reads as contour rings on the foreshore.
   - Example: 51.348 N 0.950 E (16/32940/21838), where 92.2 % of neighbouring cells are equal and 7.8 % are exactly
     0.0625 m apart.
   - It is a look, not a data error. Options: rebuild at 1/256 m (probe.json: z16 PNG mean 51 kB against 19 kB), or smooth
     flat ground before shading. Not changed here.
6. **MINOR, relief drawing, not fixed: tile-edge seams in the shading.**
   - shadeRGBA uses the edge pixel itself in place of the pixel beyond a tile edge, so the outer row and column of each
     tile get half the slope.
   - On the sea wall tiles 16/32939 to 32941/21838 to 21840, 18.7 % of edge pixels differ from neighbour-aware shading by
     more than 25 of 255. On Cleve Hill (16/32938 to 32940/21841 to 21843) the share is 40.6 %, with a maximum of 346 (a
     light/dark flip).
   - It is not visible at a glance in my renders. On slopes near the camera it may show as a faint grid every 382 m.
   - Fix: shade with the neighbours' edge pixels when they are loaded, and shade again when a neighbour arrives.
7. **MINOR, build label.**
   - index.json `reprojection.ostn15: false` and lidar-tr06.yml's "OSTN15 not the first operation" warning are false
     negatives. projinfo's summary names the OSTN15 grid operation as "OSGB36 to WGS 84 (9)", without the word OSTN15.
   - Evidence the grid was used:
     - the measured 2.1 m shift against Helmert;
     - the build log (cosmic run 47726047913, job 146324483562) shows "Downloading
       https://cdn.proj.org/uk_os_OSTN15_NTv2_OSGBtoETRS.tif", then operation (9) listed first with no "grid missing",
       then the warning.

## Pictures (/tmp/vk/build/V2-L1/png; EA LiDAR OGL v3, OSM outlines ODbL; not published)
| File | Size | SHA-256 | What it shows |
|---|---|---|---|
| v2l1-overview-z14.png | 2048x2048 | 2dc2252bf287198db4d83ecd0b112151b1b28e9b92e4b759518e665b2270708f | All of TR06 as a tinted hillshade, no data in magenta, -3.0 m cells in cyan, OSM outlines in yellow. The rotated BNG square; the Swale and the Sheppey shore; the sea wall line; Faversham Creek; the Blean ridge; the no-data patch in the NE sea; the straight survey blocks in the estuary; the cyan Swale channel. |
| v2l1-sub-z16.png | 1200x1200 | d57594681311af43c523d4b4c98aabafdc9f60a15e7040b43289f3a468d925d0 | ±450 m round the platform. The raised platform with outlines 1810 and 5558 to 5562 on it, two more round structures without outlines, the access road, field drains, and outline 5653 on plain field to the NW. |
| v2l1-seawall-z16.png | 1200x1200 | 1d37bb11f7d76a30982aff015aed11158ba5ee9e50a8d8c361819f124cc6a8c2 | The Graveney sea wall as a pale ridge with its dyke behind, foreshore to the north, N-S drains to the south. |
| v2l1-platform-4x-z16.png | 880x880 | bcf9471cc069e725216894350c9c4bb444b312f6d53365c020b6bb2fcb42a488 | The platform at 4x in grey with the outlines; each oval encloses a round structure. |
| v2l1-solarpark-tracks-z16.png | 4240x2074 | 628f83a4e7cbd4ab103949b41fb6a3b7f9ff89d947e338e7cbcedebcb54fee7d | Graveney Marshes in grey with the 2025-imagery tracks (yellow) and bunds (cyan). The tracks follow the drains and the wall's toe; no works in the LiDAR. |
| v2l1-band-z16.png | 1400x1400 | e64a57706c1352def384ea3f189db9ffd3473311de24f3e7ca705d7eee4e028d | South of Cleve Hill: the railway, the A299 junction, a natural ridge and valley. Checked as not a strip artifact. |
| v2l1-rightstep-z16.png | 1000x1000 | 20dc24150f26bd998f1733edc7b9c0505eabc5ab8b35575acc9b496357a2f5e0 | Seasalter levels against the Whitstable slope; the A299 ends at a removed bridge, as a DTM should. |
| v2l1-seapatch-z16.png | 1800x1800 | 00a126f714e5be8cf4aad5dcf60efdcc568a8abd5e628e9d032ff9d9e082638e | The straight-edged survey block in the estuary (problem 3). |
| v2l1-cyan-z16.png | 1200x1200 | f382db0a6faa4bc88d493f126e02b174180430ff824e24149635de4dcccba759 | The Swale channel at exactly -3.0 m (cyan) between the walled shores (problem 4). |
| v2l1-relief-as-drawn-seawall-z16.png | 1544x768 | 46326f1393b79fe549750cbb9cd9a7a271ce2a6a50b8d7c0958f976a1ecf94a6 | The relief exactly as shadeRGBA makes it, 3x3 tiles over mid grey (left), against neighbour-aware shading (right). Contour rings on the foreshore (problem 5). |
| v2l1-relief-as-drawn-clevehill-z16.png | 1544x768 | 04921a96c24dc5bf36130f6f04222ba1a4f0fdd18089a84b8cc1164be17d173e | The same on Cleve Hill (problem 6). |
| v2l1-relief-seam-closeup.png | 1040x512 | 2002dea1e4cfc5f11b120da7027dba7a3f01507e7a7c3efb9b33aa5221e09347 | A tile corner at 4x, as drawn against neighbour-aware; the difference is hard to see. |

## Pictures through GitHub's runners (real satellite)
- Run: cosmic drone-view-browser run 47791886427 (what=sheet), dispatched 09:37:38Z.
  - Targets: live (`/explore-code/pilot/`) and live with `?lidar=1`.
  - Site and poses: the clevehill site at 150:45, 233:12, 500:35 and 1500:60.
- Result: PASSED in chromium-mobile and webkit for both targets.
  - Log line: `IG5-DV ... cells=4 ok=4 esri_tiles=77 failed=0 page_errors=0 sha=a6ce9a739a18` (Drone View 5).
  - Esri tiles per cell: 43 and 9 at the first two poses, 0 later (already cached).
- Pictures: artifacts dv-sheet-chromium-mobile (16045844194, 10.3 MB) and dv-sheet-webkit (16046253478, 11.9 MB),
  kept 30 days. I could not see them here.
- Limit: the log's credit text stops at 110 characters, before any LiDAR label, so the logs do not show whether the relief
  was on in those cells.

## Fix package (not pushed)
- Branch: pkg/V2-L1 at 2705a9a, worktree /tmp/vk/build/wt/V2-L1, on cosmic main 5e6c11a.
- Commits: 46a2c48 adds the test; 2705a9a is the fix.
- Files: tools/explore/theme/pilot-lidar.js (+40 -13) and the new tools/explore/theme/headless/test_lidar_relief_register.mjs (+137).
- Base: pilot-lidar.js is the same blob (2511b29) in 5e6c11a, the dv5b train d027a44 and today's main 25f97a2, so `git am`
  applies on any of them.
- Test: it fails on 5e6c11a (20.5 px at 90 %) and passes after the fix. test_lidar_relief.mjs is unchanged and green.
- ci.sh on the head 2705a9a: "ci.sh with cvaa: GREEN" (0 broken, 16 expected and already known, 1 not run; 320.6 s). Details in READY.md.
- Copies: SW/pkgs/V2-L1/ (two format-patch files and READY.md) and /tmp/vk/build/V2-L1/READY.

## Refusals (reported, not worked round)
- Overpass: CONNECT 403 from the proxy for overpass-api.de, overpass.kumi.systems, maps.mail.ru and
  overpass.private.coffee (one try each).
- code.globalgrid2050.com: CONNECT 403 when reading the live lidar/index.json (one try).
- GitHub API to OSGeo/PROJ-data, for the OSTN15 grid: "not enabled for this session". Not attached; the Helmert-plus-bbox
  method made it unnecessary.
- Actions artifacts: not tried, because the order says the blob host refuses them.

## Reproduce
- Scripts: SW/school/V2-L1-scripts.md (one fenced block per script, plus the commands used; run with `python3 -I`).
  - decode.py: decode and checks.
  - render.py: pictures (V2L1_DETAILS sets the crops).
  - profiles.py: sea wall.
  - xcorr_onsite.py: offset against BNG; args DE 2.1, DN 0.43.
  - fp_register.py, tracks.py: OSM and imagery features.
  - relief_tiles.py, seam_crop.py: relief as drawn.
  - extra.py: no data, steps, quantisation.
  - hist.py: values.
  - affine_model.py: camera model.
- Inputs: the drone-view clone above and the GridAtlas files at
  /home/claude/src/globalgrid2050/energy-transition-simulator/202609282123/mod/.

Findings for the vaccine rule:
- Problem 1: `vaccine filed: test_lidar_relief_register.mjs` (pkg/V2-L1 46a2c48).
- Problems 2 to 4: `not a vaccine: properties of the source survey, a judgement by eye`.
- Problem 5: `not a vaccine: a look choice (vstep)`.
- Problem 6: `not a vaccine: not fixed yet; a neighbour-aware shading test belongs with its fix`.
- Problem 7: `not a vaccine: a one-off label in a build script`.
