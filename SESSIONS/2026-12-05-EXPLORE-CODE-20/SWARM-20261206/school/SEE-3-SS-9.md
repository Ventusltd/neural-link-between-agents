# SEE-3 study lane SS-9: the estate's view map, a reverse-link proposal, licence when linking

By SS-9, 7 December 2026, 10:49-11:05Z by the machine clock. This is the short version, filed early because COORD-INT (owner addendum 80) moves SS-9 to LIAISON-2. Read only: no product file was changed, nothing was committed to a code repository, nothing was pushed outside Neural, and no browser was run. Every claim comes from the code.

**Sources (pinned)**
- Drone View and Explore Code: cosmic `origin/main` 25f97a2, read with `git show` only. This is the DV6 source. Live is still Drone View 5 (202612070246-a6ce9a7, O-001).
- See Through: kuiper-belt `origin/main` 55cd1ee, edition see-through/202611020012/. The local clone is 14 commits behind, so `origin/main` was read.
- GridAtlas: gridatlas `origin/main` 1bccceb, read with `git show` only. The live composition is 202612062355 (v9.216, atlas/current.json).
- Grid Explorer and Pipeline News: globalgrid2050 `origin/main` 0ccf568.
  - Grid Explorer: `latest/` points to 202612062324. Drone View's Walk here targets 202612070220.
  - Pipeline News: edition 202611221850.
- Homepage: the owner bundle globalgrid2050-homepage@ae1ee75 index.html. globalgrid2050's catalogue/homepage-owner.json pins that bundle, and PR #260 (7777aab) imported it.

## 1. The view map today

How each link opens: **same** is a view shift in the same tab; **new** is a new tab; **overlay** is an iframe.

| from \ to | Drone View | See Through | Grid Explorer walk | GridAtlas | Pipeline News | Explore Code | Homepage |
|---|---|---|---|---|---|---|---|
| **Drone View** | | **none** (STV-1's slice) | same: "Walk here in Grid Explorer ›", `overlay.html?lon&lat&bearing&walk=1&back=<DV address with #at>` (pilot-walkhere.js:27, :47, :59) | same: the "Map" chip while inspecting (pilot-inspect.js:26-30, :395-419), `?latitude&longitude&zoom&alt[&node][&repd_ref]&project&source_app=pilot` (gridnav-core.js:329-330, :393-397). New tab from SUBS (pilot-subfind.js:352), REPD cards (pilot-repd.js:222) and lightning (pilot-lightning.js:685, :695) | new: "Open in Pipeline News" (pilot-ticker.js:45, :373; pilot-lightning.js:243, :695) | same: "‹ Explore Code" (pilot.html:9, ../index.html). Relabelled "‹ GridAtlas" when the visitor arrived from GridAtlas (pilot-back.js:173-178) | **none** direct |
| **See Through** | **none** | | **none** (SIM_URL is declared at descent.js:43 and never used) | **none** (ATLAS_URL is declared at descent.js:42 and never used) | none | none | none. Its only exits are "STAR KEY n · OPEN IT ON THE KUIPER" (descent.js:886) and the X, which steps back only to a same-origin referrer and otherwise goes to the Kuiper (descent.js:1005-1012) |
| **Grid Explorer** (202612070220) | same: "‹ Back to Drone View", shown only for an https `back=` on estate hosts (mod/walk-here.js:6-8, :12-21, :29) | none | | none (data reads only, overlay.html:44) | none | none | none |
| **GridAtlas** (202612062355) | same: "3D" in the card bar, "Open in Drone View (3D)" on cards and in the View menu, `?latitude&longitude&zoom[&node]&source_app=gridatlas` (202612061920-drone-view-handoff.js:5-27, :37-38, :133-141; no target attribute) | none | none | | none found. It only receives Pipeline News's MAP link (g203-regional-native-viewport.js:868, :905) | only through Drone View | none found |
| **Pipeline News** (202611221850) | none | none | none | new: "MAP", `rel="noopener noreferrer"`, old address ventusltd.github.io/gridatlas/atlas/ (map-entry.mjs:16) | | none | none found |
| **Explore Code** | same: nav "Drone View" (build.py:3328), "Fly there" (play.js:162, :171), Pilot mode (ide.js:92) | overlay plus new tab: `#sub=<name>&view=3d` or `#repo=..&view=kuiper` to the pointer ventusltd.github.io/kuiper-belt/see-through/. New tab only on screens under 360 px (seethrough.js:2-9, :68, :87, :98, :112; seethrough_index.py:34) | none in the index template | none in the index template (text only, build.py:245) | none in the index template | | same: "Part of: GlobalGrid2050" and nav (build.py:3314, :3326) |
| **Homepage** | same: section 14, the pointer code.globalgrid2050.com/explore-code/pilot/ | same: the pointer, plus edition 202610050609 | same: 202612062324 overlay.html | same: old address ventusltd.github.io/gridatlas/atlas/ and its v/ addresses | same: 202611221850 and the archive | same: section 13, old host ventusltd.github.io/cosmic/explore-code/ | |

**Missing links and loose ends, ranked for SS-10**
1. **Drone View to See Through** is missing. That is STV-1's slice.
2. **See Through to Drone View** is missing.
   - From a cross-origin deep link, See Through's own X ends at the Kuiper, not at Drone View. The referrer is cross-origin, so goHome takes `location.href = KUIPER_URL` (descent.js:1008-1011).
   - Only the browser's or phone's Back returns. One Back is enough, because the pointer uses `location.replace` (see-through/index.html:12).
   - STV-1's words should say so: "Back returns to Drone View". They should not promise that See Through's X does.
3. **See Through's hash takes only five keys:** sub, key, space, repo and view. Any other key shows "LINK FIELD <KEY> NOT UNDERSTOOD" (descent.js:912, :928). Drone View must add nothing else to the link: no `from=`, `back=` or `source_app=`.
4. **See Through's GridAtlas and Grid Explorer links are dead constants** (descent.js:42-43). A future edition could wire them.
5. **Several links use old hosts.**
   - The homepage links Explore Code and GridAtlas at their old hosts.
   - Pipeline News's MAP link and See Through's ATLAS_URL use the old GridAtlas address.
   - These pages still open because the old hosts redirect.
6. **Explore Code to Grid Explorer, GridAtlas and Pipeline News, and Drone View to the homepage, are links that don't exist.** Pipeline News, GridAtlas and Grid Explorer don't link to See Through either. These are notes for the owner, not for STV-1.
7. **GridAtlas's drone-view-handoff header is stale.** It still says "Development only: not promoted" (lines 2-3), but atlas/current.json lists the cartridge in the live composition.

**Pattern (for SS-1 and SS-10)**
- The view shifts with a way back open **in the same tab**: GridAtlas to and from Drone View, and Drone View to and from Grid Explorer. The return pose rides in `#at` or in a checked `back=`.
- **Look-ups open in a new tab**: Pipeline News, and GridAtlas from SUBS, REPD and lightning.
- **Only Explore Code uses an overlay**, for See Through.

## 2. Proposal for the owner, not for STV-1: a future dated See Through edition links back to Drone View

This would be a new folder, see-through/<new date>/, with the pointer moved by the owner. Edition 202611020012 stays exactly as it is.

**A. "Back to Drone View" when Drone View sent the visitor**
- The new edition accepts one more hash key, `back`, which carries Drone View's address with its `#at` pose.
- It checks the address the way Grid Explorer's walk-here.js:12-21 does: https only, estate hosts only, no user name or password.
- When the host is code.globalgrid2050.com, it shows "‹ Back to Drone View" in the same tab.
- Because `back` sits in the fragment, the pose never reaches a server. Grid Explorer's `back=` query does reach one.
- Drone View sends `back` only to an edition that understands it, so 202611020012 never sees an unknown key.

**B. "Open in Drone View" from any row, with or without `back`**
1. **lat, lon.** Take D0.lat[i] and D0.lon[i]. Row i equals GridAtlas atlas-v9 grid_substations.geojson feature i to within 2e-5 degrees for all 5,800 rows (ST-1, rows.txt).
2. **heading H.** Use See Through's camera bearing at the tap, normalised to 0-359 and rounded. On entry to 3D the bearing is -24, which gives 336.
3. **height h.** Use the camera height see3d frames the row from: reach = clamp(extent x 2.2 + 80, 140, 700) m, x 0.75 on a portrait phone, at pitch 62. For row 3446 on a 390 x 844 phone that is about 164 m up and 309 m back (ST-1 section 2). Clamp h to Drone View's range of 40 m to MAXALT (pilot.js:149, :1690-1697).
4. **Camera position.** Drone View's `#at` is the camera's position, not the point it looks at (poseStr, pilot.js:986-990). A pose carries no pitch, and on restore Drone View keeps its start pitch of -0.32 rad, 18.3 degrees down (pilot.js:139, :1730-1732). So place the camera behind the site at d = h / tan(18.3°), about 3.0 h. The camera point is dest(lat, lon, H + 180, d) on the R = 6378.137 km sphere (pilot.js:247; gridnav-core.js never uses 6371.0088).
5. **Link.** `https://code.globalgrid2050.com/explore-code/pilot/#at=<camLat 5 dp>,<camLon 5 dp>,<round h>,<round H>`. Drone View then opens hovering at that pose, with no swoop (pilot.js:1730-1732).
6. **Worked example.** Row 3446 with h = 164: d is about 495 m, and the link is `#at=53.57515,-1.08401,164,336` (the site is at 53.57921, -1.08706, GridAtlas feature 3446, "Thorpe Marsh", 66000).

**Alternative to B.** Use the GridAtlas hand-off form Drone View already reads: `?latitude&longitude&alt` (pilot.js:1699-1705). Drone View then frames the site by its own inspect rule (32 degrees down), so See Through does no camera maths, at the cost of a swoop. Leave `node` out unless Drone View publishes a substation id.

**Tests for that edition** (Chromium and WebKit):
- The link opens Drone View facing the row.
- A refused `back` shows nothing.
- An unknown key still names itself.
- 202611020012 is unchanged, byte for byte.

## 3. Licence and attribution when linking (a factual record, not legal advice)

**See Through's terms**
- The code is CERN-OHL-S v2 (LICENSE.md:5-7; NOTICE.md:3).
- The data is ODbL (NOTICE.md:16, :22-27). MapLibre is BSD-3 (NOTICE.md:38-39).
- The owner's grant: Ventus Ltd also licenses material it first published under CERN-OHL-S-2.0 under Apache-2.0, to the extent it holds the rights, effective 2026-12-05. Third-party material is excluded (cosmic tools/explore/theme/LICENSE-MANIFEST.md:3-6).

**A plain link needs no licence notice or credit in Drone View**
- A link conveys, copies and modifies none of See Through's source, products or data. The duties in CERN-OHL-S, Apache-2.0 and ODbL attach to conveying, redistributing or publicly using the work, and See Through shows its own credits (descent.js:39-41).
- An overlay that loads the live address is still not a copy.
- What Drone View should say is a matter of honesty, not licence:
  - SEE-2's label ("procedural model, sizes estimated by voltage class, not a survey");
  - the host it opens, the way Walk here says "Opens globalgrid2050.com in this tab" (pilot-walkhere.js:63).
- STV-1's link-only slice adds no LICENSE-MANIFEST row, because nothing is copied.

**The model.js row.** There is no LICENSE-MANIFEST.md in kuiper-belt. The row ST-1 meant is cosmic's tools/explore/theme/LICENSE-MANIFEST.md:25. At 25f97a2 it still labels kuiper-belt@2b2d48da see-through/202610050356/model.js (blob f4f93e96) plain "Apache-2.0". It should read "CERN-OHL-S-2.0 + Ventus Ltd Apache-2.0 grant (2026-12-05)", as rows 20-23 do. This is a one-line fix for whoever next touches the manifest (TRAIN owns its hunks). It is not part of the link.

**Tracking and personal data**
- **No tracking parameters or beacons.** No utm_, fbclid, gclid, gtag, analytics or sendBeacon appears in:
  - Drone View's theme JS and HTML;
  - See Through's edition (vendor/ excluded);
  - GridAtlas's handoff cartridge;
  - the homepage bundle's index.html.
- **What the URLs carry:**
  - places: the lat and lon of a camera or an asset;
  - zoom and alt;
  - node ids, REPD references, and fixed project labels ("never anything typed", pilot-fuse.js:6);
  - `source_app=pilot|gridatlas`. This is a functional flag that chooses the back label (pilot-back.js:176), not a tracker. There is no user, device or session id.
- **The See Through link.** It carries key, space, sub (a public substation name) and view, all in the fragment. A fragment is never sent to the server and never appears in the Referer.
- **The Referer.** Cross-origin, the default policy sends only `https://code.globalgrid2050.com/`. See Through's pointer keeps that origin in sessionStorage 'seeThroughFrom' for the session (see-through/index.html:12). `rel="noopener"`, the estate's usual choice, is enough.
- **One existing leak.** Walk here puts Drone View's pose in a query string (`back=`, pilot-walkhere.js:47), so globalgrid2050.com's server sees it. That is a place looked at, not the device's location. For See Through's future `back`, use the fragment.

## Not done (cut short by COORD-INT)

- No browser runs.
- Explore Code's section pages were not scanned beyond the index template and the theme scripts.
- GridAtlas's 22 cartridges were scanned by pattern, not read whole.
