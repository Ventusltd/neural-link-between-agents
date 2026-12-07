# SEE-3 / SS-1: how the estate deep-links today (study only)

Lane SS-1 of SEE-3, written 7 Dec 2026, about 11:00Z, for SS-10 (editor). Study only: nothing built, nothing pushed outside Neural.

Owner, 10:35 (addendum 74), verbatim: "If see through does certain things better why change it just shift views with deep links like we do with pipeline news and gridatlas"

Read at these heads (read-only, `git show`; nothing checked out):

| Repo | Head read | What it is |
|---|---|---|
| Ventusltd/cosmic | origin/main `25f97a2` (Drone View 6 preview, STV-1's base) | Drone View, Explore Code |
| Ventusltd/globalgrid2050 | origin/main `0ccf568c` (fetched 10:45Z) | Pipeline News (`uk_renewables_pipeline/<edition>/`), Grid Explorer (`energy-transition-simulator/<build>/`) |
| Ventusltd/gridatlas | origin/main `1bccceba` = live generation `202612062355` | GridAtlas |
| Ventusltd/globalgrid2050-homepage | origin/main `ae1ee75` | the homepage bundle that globalgrid2050.com imports, pinned at that commit in globalgrid2050 `catalogue/homepage-owner.json:2-3`. Local, so nothing was attached. |
| Ventusltd/kuiper-belt | origin/main `55cd1ee` (fetched) | See Through |
| Ventusltd/ventus-grid-engine | origin/main `ad56635` | `deeplink/receivers.json` |

Where Pipeline News lives: the build graph (`/tmp/base/explore-code/build_graph.json`) lists a `pipelinenews` repo, which holds the architecture and old releases. The served product, though, is the dated editions in globalgrid2050 under `uk_renewables_pipeline/`. The homepage's current edition is V9.78, `202611280922`.

## 1. The answer in brief

The estate uses two link patterns, and they are kept apart on purpose.

1. **View shift** (from one app to another at the same place). A plain `<a href>` that opens in the same tab: no `target`, no `rel` needed, no `window.open`, no history call, no unload listener. The href is built when the link is used, from the place in view. Identity goes in the query string. The phone's or browser's Back returns. Users of this pattern:
   - Drone View to GridAtlas (fuse row, card link, the arrival's "‹ Map");
   - GridAtlas to Drone View ("3D");
   - Drone View to Grid Explorer ("Walk here");
   - Pipeline News to GridAtlas on phones;
   - the homepage to every app.

   The owner ruled this way for the GridAtlas hand-off: "All are plain links in the same tab, so the browser's Back returns" (cosmic `tools/explore/theme/NAVIGATE-CONTRACT.md:192-199`).
2. **Reference link** (a side fact inside a sheet or card). `target="_blank"` with `rel="noopener"` for estate pages, or `rel="noopener noreferrer"` for third parties and in Pipeline News. Drone View uses it for its REPD card, substation finder, lightning card and ticker. Pipeline News uses it for MAP on a desktop.
3. **No overlay.** No Pipeline News or GridAtlas link opens an overlay or iframe. Only Explore Code's See Through mode (`seethrough.js`) does. By addendum 74 ("An overlay is used only if the Pipeline News / GridAtlas pattern uses one"), STV-1 should therefore use the same-tab view shift, not the overlay.

## 2. Link families, one by one

### A. Pipeline News to GridAtlas ("MAP"), the family the owner named

- **URL** (globalgrid2050 `uk_renewables_pipeline/202611280922/`):
  - Base link: `https://ventusltd.github.io/gridatlas/atlas/?repd_ref=<ref>&technology=<t>[&latitude=&longitude=&zoom=12]`. Built by `buildAtlasDeepLinkV9_7`, `scripts/core/atlas-receiver-v9-7.js:236-255`; the fixed parameter list is at `:11`. Coordinates are sent only when the REPD geometry is valid (`:232-234`).
  - The route is compiled in from the engine's published contract (`:51-65`, from ventus-grid-engine `deeplink/receivers.json`). A live check after paint can replace the route or withdraw the links, but never blocks the page (`:161-216`).
  - `map-entry.mjs:7-22` then wraps the link through `buildJourneyUrl`, which adds `journey=vicinity&origin_type=repd|substation|datacentre&origin_id=repd:<ref>&radius_km=10&project=<name>&name=<name>`. It adds `news_context_url` only when that is an immutable dated edition URL (`automation/journey_entry_ui/20261118/model.mjs:12-31`).
- **How the place is identified:** by identity, the REPD reference (or the substation's or data centre's source id). Coordinates come second, and no typed name is used. GridAtlas reads `longitude, latitude, repd_ref, technology, project` (default "Deep-linked project"), `capacity_mw, status, zoom`. The zoom (3 to 18) is framed for a 393 px screen (gridatlas `atlas/modules/202612020205-secondary-neon-engine.js:6716-6753`). The live GridAtlas no longer follows the journey part: "Journey remains discontinued" (`atlas/modules/202611222000-vicinity-entry.js:1`). It ignores the extra keys and adds a VICINITY button from `repd_ref`, latitude and longitude (`:4-10`).
- **Label:** "MAP", with the title "Explore nearby assets and documented network connectivity; not a connection assessment" (`map-entry.mjs:16-17`). When there is no link, the row says "NO MAP" (`:19`) or "MAP unavailable: …" (`atlas-receiver-v9-7.js:259-264`).
- **Same tab or new tab:** both, depending on the device. The markup says `target="_blank" rel="noopener noreferrer"` (`map-entry.mjs:16`). On touch (`pointer: coarse`), the V9.42 module turns this into `_self` (same tab) and keeps the new tab on a desktop. It sets `data-map-navigation="current-tab|new-tab"` and `aria-description="Opens the grid map in this tab. Use Back to return to these results."` (`automation/mobile_map_ui/20261118-v942/navigation.mjs:1-14`). The same policy is restated in `repd-expanded.mjs:126-135`: "current-tab with Back on touch, native desktop new-tab otherwise. Both modes use the same real URL". The general "MAP ATLAS" link has no target, so it is same tab everywhere (`index.html:293`). The navigation module loads before map-entry (`index.html:316-317`).
- **Back:** before leaving, and only on an unmodified touch tap, Pipeline News uses `history.replaceState` to save:
  - its filters, in the URL (`technology, status, county, q, sort`, years);
  - `{page, x, y, left}` in the history state.

  This is `navigation.mjs:15-31`, plus the category in `map-entry.mjs:55-69`. On Back, the back-forward cache keeps the page as it was; after a full reload, the page restores itself from those saved values (`navigation.mjs:35-54`, `map-entry.mjs:70-89`). GridAtlas's own root page forwards with `location.replace('./atlas/'+search+hash)`, so that hop adds no history entry and Back is not trapped (gridatlas `index.html:2`).
- **Tests:**
  - `automation/mobile_map_ui/20261118-v942/navigation.browser.mjs:22-38`, Chromium only: on a phone, `target=_self`, a tap stays in one page, and Back restores `q=2470`; on a desktop, a popup opens.
  - `automation/v942_preview/browser.mjs:24-36` and `public.mjs:28,46`: `_self` on mobile, and Back restores the search.
  - The route is pinned by `testcode/drivers/link-targets.mjs`, which is cited at `atlas-receiver-v9-7.js:35-36`. I did not read testcode.

### B. Links into Pipeline News

- **Homepage:** `https://globalgrid2050.com/uk_renewables_pipeline/202611280922/`, a dated edition (homepage `data/homepage.json:858`, static `index.html:21`). Same tab (see F).
- **Drone View ticker:** the same pinned edition, plus `#headlinesHeading`, a section anchor rather than a place (`PN_EDITION`, `PN_URL`, `PN_NEWS`: cosmic `pilot-ticker.js:44-46`). Labels: "Open in Pipeline News" and "Open Pipeline News". They open in a new tab with `rel="noopener"` (`:355, :364, :373, :399`). The source links use "Original · <source>" with `noopener noreferrer` (`:373`).
- **Search form Pipeline News accepts:** `?q=<text>` (and `technology=`), read at load in `scripts/plugins/projects-v9-8.js:377`. This is search, not identity, and no other app uses it today.
- **GridAtlas back to Pipeline News:** none in the live generation. I searched the shell and all 22 live cartridges, and none mentions Pipeline News. The return goes only through the browser's Back, which is how See Through will behave too.

### C. GridAtlas to Drone View ("3D")

- **URL:** `https://code.globalgrid2050.com/explore-code/pilot/?latitude=<6dp>&longitude=<6dp>&zoom=<2dp>[&node=repd:<ref>]&source_app=gridatlas` (gridatlas `atlas/modules/202612061920-drone-view-handoff.js:57-69`). The `node` is sent only when the page's own address names that REPD reference and the card shows it (`:84-92`).
- **Labels:**
  - "3D" in a card's bar (`role=button`, `aria-label="Open in Drone View (3D)"`);
  - "Open in Drone View (3D)" as a card line;
  - "Open this view in Drone View (3D)" in the View menu;
  - hint: "Drone View opens in a hover, looking at this point, where the same ground fills the screen." (`:37-40, :135-139, :197-202`).
- **Same tab or new tab:** same tab, with no target and no rel (`:105`, "Same tab, so the browser's Back returns to this map"). The href is set on pointerdown, touchstart, focus, keydown and click. With no place, the link has no href, `aria-disabled=true` and a title giving the reason (`:106-117`). The module has no unload listener (`:11-12`).
- **Back:** in Drone View, "‹ Explore Code" is relabelled "‹ GridAtlas" (`aria-label`/`title` "Back to GridAtlas") when the start URL has `source_app=gridatlas`, there is an entry behind, and the referrer is GridAtlas (cosmic `pilot-back.js:170-179`). Tapping it runs `history.back()` (`pilot.js:1662`).
- **Tests:**
  - gridatlas `tools/drone-view-handoff/handoff.test.mjs:155-175, 219-220`. Line 172: `assert.equal(target, null) // same tab: Back returns to this map`.
  - cosmic `headless/test_back_gridatlas_label.mjs:20, 35-38`.
  - cosmic `headless/journeys/gridatlas_round_trip.mjs:1-10`.
- **Note:** the cartridge header (`:3`) still says "Development only: not promoted". The live composition `202612062355` loads it (`atlas/current.json`, `drone-view-handoff`), so the header is out of date. This is not a defect.

### D. Drone View to GridAtlas: the view shift, and the reference links

- **View shift** (cosmic `tools/explore/theme/pilot-fuse.js`):
  - URL: `https://gridatlas.globalgrid2050.com/?latitude=<5dp>&longitude=<5dp>&zoom=<z>[&alt=<m>][&node=<id>](&repd_ref=<ref>|&project=Place%20from%20Drone%20View)&source_app=pilot` (`:168-182`; constants at `:35-37`). `repd_ref` is sent only while the visitor is still looking at the linked site. The card name comes only from the data, never from typed text (`:183-189`).
  - Labels: the GO row "Open this place in GridAtlas (2D map)", with the sub-line "The 2D map of the place at your crosshair" and a "↗" icon marked `aria-hidden`. The card link is "Open in GridAtlas (2D map)". Unusable state: the title "Place unknown just now; try again when the view has settled" (`:38-39, :202-226`).
  - Tab and rel: same tab, no target, no rel. The href is built on pointerdown, touchstart, mouseenter, focus, keydown, contextmenu and click (`:191-200`).
  - Back: "no history entry, no unload listener: the phone's Back leaves at once" (`:10`; contract `:235-237`).
  - The arrival's "‹ Map" (`pilot-inspect.js:407-421`, header `:27`) uses the same builder. Its `aria-label` is "Back to the map: this place in GridAtlas", and it opens in the same tab.
- **Reference links (new tab):**
  - REPD card "GridAtlas ↗": `GA+'atlas/?repd_ref=<ref>'`, `target=_blank rel=noopener` (`pilot-repd.js:222`).
  - Substation finder "Open in GridAtlas", in the Pipeline News MAP format (`project, latitude, longitude, zoom=12`, `pilot-subfind.js:14-18, :73-82`). New tab with `rel=noopener`, `aria-label="Open <name> in GridAtlas (new tab)"` (`:298, :352`).
  - Lightning "Open in GridAtlas" (`pilot-lightning.js:685, :695`).
- **Tests:**
  - `test_pilot_fuse.py:524-536`: exact labels, and no `target` on the row or the card.
  - `test_pilot_fuse.py:548-555`: no window listener at all, and the module source must not contain `unload`, `pushState`, `replaceState`, `history.`, `location.assign`, `location.replace`, `window.open` or `target=`. This is the guard to copy.
  - `headless/journeys/gridatlas_round_trip.mjs:5-10`: the round trip lands within 2 m, Back closes a sheet first, then leaves to GridAtlas. Note that this test exits 0 with "skipped, no harness" when the harness is missing (`:21-22`), so a skip reads as green.

### E. Drone View to Grid Explorer ("Walk here"), and Grid Explorer's way back

This family is the closest to the See Through view shift.

- **URL:** `https://globalgrid2050.com/energy-transition-simulator/202612070220/overlay.html?lon=<5dp>&lat=<5dp>&bearing=<deg>&walk=1&back=<this page's URL with #at=lat,lon,height,heading>` (cosmic `pilot-walkhere.js:44-49`). The pose comes from `back()`, which keeps the page's other hash keys and drops `#place` and `#view` (`:36-43`). The link is pinned to a dated build that reads these parameters (`BUILD`, `:25-30`). Grid Explorer reads `lon, lat, bearing` (globalgrid2050 `energy-transition-simulator/202612070220/overlay.html:48-51`).
- **Labels:**
  - "Walk here in Grid Explorer ›";
  - lead line: "Walk on the ground here, at eye height (1.7 m), in Grid Explorer: the same place, facing the way you face now.";
  - small line: "Opens globalgrid2050.com in this tab. The ground there comes from open terrain tiles: an estimate, not a survey. Its "Back to Drone View" brings you back to this view." (`:56-63`).
- **Tab and rel:** same tab, with `rel="noopener"` and no target (`:59`). The href is set on pointerdown, focus and mouseenter (`:61`).
- **Back, two ways:**
  - The phone's Back.
  - Grid Explorer's "‹ Back to Drone View" link (or "‹ Back" for other estate hosts), titled "Back to where you came from: <host>". It opens the `back` address in the same tab, and only if that address is https, on an estate host, with no credentials (`energy-transition-simulator/202612070220/mod/walk-here.js:6-8, :12, :17-33`).
- **Tests:** cosmic `test_pilot_walkhere.py:67-75` (the address) and `:78-86` (the way back is this pose; the host is on Grid Explorer's allowlist). No test in globalgrid2050 guards `walk-here.js`.

### F. Homepage to the apps

- **Links:** plain `<a href>` only, same tab, no target and no rel (`assets/versioned-homepage.js:54-58`). URLs must be https with no credentials, and links to github.com or githubusercontent.com are refused (`:43-53`). The static fallback `index.html` has no `_blank` anywhere.
- **Targets** (`data/homepage.json`):
  - See Through: stable pointer `https://ventusltd.github.io/kuiper-belt/see-through/` (`:151`);
  - GridAtlas: `atlas/v/202612040127/` (`:310`). This lags behind the accepted `202612062355`; it is not my scope;
  - Pipeline News: dated edition (`:858`);
  - Grid Explorer: dated build `202612062324` (`:980`);
  - Drone View: live route (`:1388`).
- **Place identity:** none. These are front doors, not place links.
- **Tests:** `tests/test_drone_view_entry.py:14-29`, and `tests/test_grid_explorer_entry.py:21-37`, which also lists See Through as a child of Grid Explorer.

### G. Grid Explorer's links out

None besides the way back (E). In the latest build `202612070939`, GridAtlas appears only as a data host (`mod/find-go.js:7`, `mod/pylons-real.js:17`, `overlay.html:44`). Its note matters for hosts: "the old ventusltd.github.io/gridatlas address now answers with a cross-origin redirect that Safari refuses" (`pylons-real.js:12-13`). That refusal applies to data fetches; a page navigation still follows the redirect, so Pipeline News's MAP links still arrive, one hop later. I did not measure this: `curl` from the sandbox got no connection to the live sites (code 000).

### H. The one existing See Through link (Explore Code), to contrast

- **What it does:** cosmic `tools/explore/theme/seethrough.js` opens `https://ventusltd.github.io/kuiper-belt/see-through/#sub=<name>&view=3d`, which is search by name (`:1-5, :94-97`; base at `seethrough_index.py:34`). It uses a full-screen `role=dialog` iframe with "Close" and a "New tab" link (`target=_blank rel=noopener`), and offers "Open in a new tab" after 15 s (`:60-91`). Screens under 360 px get `window.open(url,'_blank','noopener')` (`:92-98`).
- **Why not to copy it:** this is the overlay pattern addendum 74 rules out for Drone View. It also links by name, not by key.

## 3. What this means for the See Through shift (for SS-10 to rank)

1. **Same tab.** Every view shift in the estate is same tab, and Pipeline News, the family the owner named, switches to same tab exactly on phones. A new tab or an overlay would break "shift views".
2. **Copy the guards with the code.** These are cosmic `test_pilot_fuse.py:548-555` (the banned history, unload, open and target calls; no window listener) and gridatlas `handoff.test.mjs:172` (`target === null`). Add a WebKit round trip, because the V9.42 browser test is Chromium only.
3. **Back means the phone's Back, nothing in See Through.** See Through's own X goes back only to a same-origin page (kuiper-belt `see-through/202611020012/descent.js:1005-1011`). Drone View is on `code.globalgrid2050.com`, another origin, so the X sends the visitor to the Kuiper, not to Drone View. The label should therefore say "use Back to return", as Pipeline News's `aria-description` does. A back link inside See Through would need a new dated edition, which addendum 74 item 3 rules out.
4. **The pose is already written on leaving.** `pilot.js:981-1008` writes `#at=lat,lon,height,heading` with `replaceState` when the camera has been still for 1 s, when the page is hidden, and on `pagehide`. `startAt` puts a four-part pose back at once (`:1692-1711, :1730-1732`). `pilot-walkhere.js:36-43` shows how to build the pose at tap time.
   - Point for SS-4: the tap usually happens with pilot-back's own same-URL entry on top (`pilot-back.js:127-134`). Back from See Through lands on that entry. "Walk here" and the fuse GO row live in sheets too, so they behave the same today. SS-4 should confirm this on WebKit.
5. **Pin the dated See Through edition rather than the stable pointer.**
   - The pointer is a hop. `see-through/index.html:12` does use `location.replace('202611020012/'+search+hash)`, which keeps the hash and adds no entry. But `:7` also has a `meta refresh` to the bare folder, which would drop the hash if it ever ran first.
   - The estate pins the dated build whenever the parameters are read by that build: Grid Explorer `BUILD` (`pilot-walkhere.js:25`) and Pipeline News `PN_EDITION` (`pilot-ticker.js:44`).
   - Proposed: `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=..&space=..&sub=..&view=3d`. SS-2 should confirm.
6. **Identity first.** Every place-carrying link in the estate goes by identity (`repd_ref`, `node=sub:<slug>-<kv>`), with coordinates as fallback and never a typed name. For See Through, the identity is key plus space. Explore Code's `#sub=` is search by name and is the weaker form.
7. **Unusable state.** Use an anchor without href, with `aria-disabled="true"` and a title giving the reason (`pilot-fuse.js:194-196`, GridAtlas `:110-111`); Pipeline News shows "NO MAP". A control that does nothing silently is the defect `atlas-receiver-v9-7.js:226-231` warns about.
8. **Hosts.** See Through has no CNAME (kuiper-belt has no `CNAME` file), so `ventusltd.github.io` is its real host and there is no redirect. Pipeline News still names `ventusltd.github.io/gridatlas/atlas/` (from `receivers.json`) and pays one redirect.
9. **Neither See Through nor the overhead lines change.** The pattern changes only Drone View: one anchor, one URL builder and one test.

## 4. The pattern STV-1 should copy, in five lines

1. Use one plain `<a>` (the TF15 row and the near-substation button), opening in the same tab. Do not add `target`, `rel`, `window.open`, history calls or unload listeners. Set the href at use time, as `pilot-fuse.js:191-200` does.
2. Use the href `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=<s>&sub=<name>&view=3d`, built from the matched row by position. If there is no row, leave out the href, set `aria-disabled="true"`, and give the reason in the title.
3. On the tap, call `PILOT.pose.write()` (pagehide also does it), so this entry holds `#at=lat,lon,height,heading` and the phone's Back reopens Drone View at the same pose.
4. Label it in the estate's way: verb, app, then the honest line. For example: "See Through ›", with the small line "Opens See Through at <Name> in this tab: procedural model, sizes estimated by voltage class, not a survey. Use Back to return."
5. Guard it with `test_pilot_fuse.py:548-555`'s banned list and GridAtlas's `target === null` assertion. Add a Chromium plus WebKit round trip: tap, check See Through's hash names the right key, go back, and check `#at` is unchanged.
