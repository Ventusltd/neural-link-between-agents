# SEE-3 SS-6: what each app does best, and where each thing should send the visitor (short version)

SS-6, a study lane of SEE-3 (owner addendum 76), 7 December 2026, 10:40 to 11:05Z by the machine clock. Filed short,
as COORD-INT asks (owner addendum 80); SS-6 now becomes OWNER-Q. Study only: no product file was changed, nothing was
committed to a code repository, no browser was run, and nothing was pushed except this page and ledger notes through
neural.py. Every claim is from reading code at the commits below. "Today" means the live generation unless it says main.

The owner, verbatim: "If see through does certain things better why change it just shift views with deep links like we
do with pipeline news and gridatlas"; and "What I like about drone view is the code of the overhead lines".

Read at: cosmic main 25f97a2 and the live Drone View generation 202612070246-a6ce9a7 (pilot-live.json); kuiper-belt
2b2d48d see-through/202611020012 (unchanged up to 55cd1ee, ST-2); globalgrid2050 ed931eb (Grid Explorer, and Pipeline
News edition 202611280922, V9.78, the one the homepage links at globalgrid2050-homepage ae1ee75); gridatlas 1bccceba,
live generation 202612062355 (git show only); Explore Code's 5 December cut and cosmic tools/explore.

## The view routing table (for the owner, one minute)

| What you are looking at | Send the visitor to | Deep link today |
|---|---|---|
| A substation | See Through: its 3D model | See Through takes a substation by identity today. No link from Drone View yet: STV-1 builds it |
| An overhead line | Stay in Drone View: its pylons and wires | GridAtlas cards already open Drone View at a place ("3D", same tab) |
| A cable (underground) | Stay in Drone View (a still line, no towers); the whole route is GridAtlas | "‹ Map" and "Open this place in GridAtlas (2D map)", same tab, by place |
| A project or REPD site | Pipeline News for the record; GridAtlas for the place and its nearest substations | GridAtlas by REPD number, from Pipeline News MAP (same tab on a phone) and Drone View's REPD card (new tab). Pipeline News opens on a name search (`?q=`), not on one project by its REPD number |
| A site to walk | Grid Explorer: first person on LiDAR ground | "Walk here in Grid Explorer", same tab. Live Drone View 5 opens it in map view; the walk-and-back version is on main, not live |
| A data record | The app that holds it: GridAtlas (an asset), Pipeline News (a project), Explore Code (the code and data files) | Explore Code section pages: yes. An asset: by place only. A project: by name search only |

Never send a line or a cable to See Through. It stands towers on every line it captures, cables included: 20,118 of
56,085 towers nationwide stood on ways tagged power=cable (ST-1, SEE-1-SEETHROUGH.md section 1.4).

## The addresses

| View | Address form | Read by |
|---|---|---|
| See Through, one substation | `https://ventusltd.github.io/kuiper-belt/see-through/#key=<K>&space=63340120796&sub=<name>&view=3d` | descent.js:905-946 |
| See Through, by name (first match wins) | `.../see-through/#sub=<name>&view=3d` | descent.js:926 |
| Drone View, a pose | `https://code.globalgrid2050.com/explore-code/pilot/#at=<lat>,<lon>,<height m>,<heading>` | pilot.js:1692-1698 |
| Drone View, from GridAtlas | `.../explore-code/pilot/?latitude=..&longitude=..&zoom=..[&node=repd:<ref>]&source_app=gridatlas` | pilot.js:1701-1706; pilot-fuse.js |
| Drone View, a REPD site | `.../explore-code/pilot/#repd=<ref>` | pilot-repd.js:465-469 |
| GridAtlas, a place | `https://gridatlas.globalgrid2050.com/?latitude=..&longitude=..&zoom=..&project=..&source_app=pilot` | pilot-inspect.js:403-410 |
| GridAtlas, a REPD project and its vicinity | `https://ventusltd.github.io/gridatlas/atlas/?repd_ref=<R>&project=..&technology=..&capacity_mw=..&latitude=..&longitude=..&zoom=12&journey=vicinity&origin_type=repd&origin_id=repd:<R>&radius_km=10&name=..` | Pipeline News map-entry.mjs:16; automation/journey_entry_ui/20261118/model.mjs |
| Grid Explorer, walk here | `https://globalgrid2050.com/energy-transition-simulator/202612070220/overlay.html?lon=..&lat=..&bearing=..&walk=1&back=<Drone View address with #at>` | mod/walk-here.js:1-8 |
| Explore Code, a section | `https://code.globalgrid2050.com/explore-code/s/<n>.html` | pilot-lightning.js:221 |
| Pipeline News, the register searched | `https://globalgrid2050.com/uk_renewables_pipeline/202611280922/?q=<text>&technology=<t>` (search and filters, not identity) | scripts/plugins/projects-v9-8.js:370-380 (found by SS-1) |

## What each app does best, and what it hands on

- **Drone View.** Best: flying a local window over satellite ground on a phone; the overhead lines (pylons at the mapped
  points of sections tagged overhead, sagged conductors, lines on their mapped route, "Pylons: estimated positions":
  addendum 75, protected); the dark navigator look (protected); REPD, lightning and vicinity screening; the pose kept in
  the address (#at, written on pagehide: pilot.js:1006-1007). Hands on: substations (flat: `BY_RULE = false`,
  pilot-pylons.js:100-101; fences on only 1,591 of 5,800 rows, ST-2), the national map, walking.
- **See Through.** Best: one substation as a whole compound in 3D on real terrain (fence, a gantry where each line lands,
  busbars, transformers, bays, towers marching out), built up in construction order, for every one of 5,800 rows by one
  rule, with BY RULE and FENCE MAPPED or ESTIMATED on screen (ST-1). Hands on: lines and cables, navigation, flight.
- **Grid Explorer.** Best: walking at eye height (1.7 m) on real terrain with Environment Agency LiDAR 1 m streamed on
  arrival, and designing on that ground (GE-WALK-STUDY.md). Hands on: the grid map and the substation model.
- **GridAtlas.** Best: the whole country at every voltage and every zoom (addendum 23); search over 5,800 substations,
  places and projects; 64 layers; VICINITY lines with distance and voltage; a REPD project by its exact number. Hands on:
  3D. It cannot open a substation by identity: its receiver's only identity is the REPD number
  (deep-link-receiver-manifest.json: "EXACT_REPD_REF_ONLY"), and no live module reads `node=`.
- **Pipeline News.** Best: the project register (REPD gauges and list, news, the A4 report with legal evidence) and MAP,
  which hands a project to GridAtlas by REPD number. Hands on: maps. Its address opens a search (`?q=`) and filters, but
  not one project by its REPD number.
- **Explore Code.** Best: the code and data behind every drawing (1,196,463 lines from 69 repositories in 1,927 section
  pages, each file with a plain-English synopsis and its exact lines). It hosts Drone View, and its See Through mode
  already opens See Through by name, in an overlay or a new tab (SEETHROUGH.md). Hands on: the grid itself.

## The one link STV-1 should build now: Drone View to See Through, a substation by identity, in the same tab

`https://ventusltd.github.io/kuiper-belt/see-through/#key=<K>&space=63340120796&sub=<name>&view=3d`

- The row j is the GridAtlas atlas-v9 grid_substations index that Drone View already loads (pilot-grid.js:19, :28).
  See Through's row is the same index for all 5,800 (ST-1).
- K = `Math.floor((j + 0.5) * 63340120796 / 20000)`, See Through's own expression with its frozen sky (descent.js:26,
  :977; kuiper-law.js:40). Its live sky is larger (cosmos/wafer-meta.json address_space 119,845,243,951 at 2b2d48d,
  123,012,491,777 at 55cd1ee), and See Through remaps a key sent with `space=` (descent.js:934-938). Worked rows:
  Thorpe Marsh 66 kV row 3446, K 10915086316; Thorpe Marsh Substation 400 kV row 530, K 1680096704; Thorpe Marsh 275
  row 3138, K 9939648455; Drax 1182, K 3744984642; Drax 1368, K 4334047765 (exact integer arithmetic; STV-1's test
  should compare with the key See Through writes back on arrival).
- `sub` must not be empty. The flight starts only when the key names a substation and `sub` is present (descent.js:925).
  1,340 of the 5,800 rows have no name, so send a stand-in such as the voltage class, or the link waits for GO.
- Send no other field. See Through reads only sub, key, space, repo and view; anything else prints "LINK FIELD ... NOT
  UNDERSTOOD" (descent.js:912, :928). So no `source_app=` and no `back=`.
- Use the stable address. It forwards the query and the hash with location.replace (see-through/index.html), and See
  Through itself only uses replaceState (descent.js:459, :906), so one Back returns to Drone View. The homepage and
  Explore Code use the same address.
  Superseded at 11:51Z: the coordinator's ruling R1 (ops/LIVE-LOG.md) has STV-1 link the dated edition
  `see-through/202611020012/` instead, as the editor recommended; the same hash works on both.
- Back is the phone's Back. See Through's own X goes to the Kuiper unless the visitor came from its own host
  (descent.js:1005-1011), so from Drone View it does not return. Say "Back returns here" in Drone View.
- Same tab follows the Drone View and GridAtlas pair (NAVIGATE-CONTRACT.md section 6: "Both open in the same tab
  (`location.assign`), so Back returns"; "‹ Map"; GridAtlas's "3D"; Walk here), and Pipeline News's MAP on a phone.

## The next three links, later

1. **GridAtlas substation card to See Through**, the same identity link, as a new GridAtlas cartridge beside
   drone-view-handoff. GridAtlas is the central navigation system (addendum 20); its search finds every substation but
   can open only its place. A draft PR and a new generation, for the owner. In the same change GridAtlas's "3D" can carry
   `node=sub:<slug>-<kv>`, which Drone View already reads (pilot-fuse.js header).
2. **See Through to Drone View**, in a future dated See Through edition (the owner's "later idea", SEE-2 point 3; SS-9's
   lane): "fly the lines here in Drone View" at the same substation. Visitors who start in See Through (homepage, Kuiper,
   Explore Code) reach the overhead lines, and those who came from Drone View get a real way back.
3. **Pipeline News: open one project from its REPD number**, in a new dated edition under its own release rules. Then
   Drone View's REPD card and lightning list can send the visitor to the record itself. Today Drone View's "Open in
   Pipeline News" sends a name search, `?technology=solar&q=<name>`, to the older edition 202611221850
   (pilot-lightning.js:243, :445); a name can match more than one project.

Not a build, a release step: Walk here's `walk=1` and "‹ Back to Drone View" are on cosmic main (b6b0054, Grid Explorer
202612070220) but not in live Drone View 5 (a6ce9a7 still names 202612062324, map view only). They go live with the next
pointer move.

## For SS-10: flags

- Nothing here changes See Through or the overhead lines; the link only reads.
- Ruling needed, hidden rows: Drone View marks 853 rows hidden (indoor or underground by their OpenStreetMap tags;
  Eggborough 2057 is one) and 3,356 not recorded (ST-2). See Through raises an open-air compound by rule on every row.
  Addendum 17 says nothing that cannot be seen animates; addenda 71 and 74 say use See Through as it is. Recommendation:
  offer the link on all 5,800 rows with SEE-2's honest label, adding "mapped as indoor or underground" on hidden rows.
- Tab: Pipeline News's MAP is a new tab on a desktop and the same tab on a phone ("Opens the grid map in this tab. Use
  Back to return to these results.", automation/mobile_map_ui/20261118-v942/navigation.mjs:1-14, found by SS-1);
  Drone View and GridAtlas open each other in the same tab. So the same tab matches the estate on phones, as SEE-2 chose.
  Drone View itself mixes them: "‹ Map" and GO's row in the same tab; substation find, the REPD card and the lightning
  list in a new tab (pilot-subfind.js:352). SS-1's lane.
- Correction, 11:05Z: the first filing said Pipeline News's MAP always opens a new tab and that Pipeline News reads only
  `?sort=`. Both were wrong: my search left out its scripts/ folder. SS-1's section A has the right account.
- The name link `#sub=Thorpe%20Marsh` lands on row 3446 (66 kV), not the 400 kV station (row 530); 91 names are shared
  by 213 rows. The identity link avoids both.
- No tool refused anything in this lane.
