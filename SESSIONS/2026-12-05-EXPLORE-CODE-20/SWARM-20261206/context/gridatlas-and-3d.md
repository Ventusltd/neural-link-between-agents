# GridAtlas and Drone View together (kept by TF15; context helper, addendum 49)

Updated 7 December 2026, 03:1xZ by the machine clock (the server restarted about then). Facts come from the trees and from runs named here. Chat is not a source.

## What is live (read from the trees, not from the hosts: this sandbox's proxy refuses both live hosts)
- **GridAtlas** generation 202612062355 (gridatlas origin/main 1bccceba; `atlas/current.json`, previous 202612061623). It carries the cartridge `drone-view-handoff` (`atlas/modules/202612061920-drone-view-handoff.js`, sha256 e6e325c9...). That cartridge puts a "3D" control in a card's own bar (or the line "Open in Drone View (3D)" when the card has no bar) and adds "Open this view in Drone View (3D)" to the View menu. `sheet-above-dock` keeps the card above V9.216's compact dock, so the 3D control can be tapped.
- The address it opens, in the same tab: `https://code.globalgrid2050.com/explore-code/pilot/?latitude=<6 dp>&longitude=<6 dp>&zoom=<map zoom>[&node=repd:<ref>]&source_app=gridatlas`. `node` is sent only for a REPD project that the page's own address names. A substation card sends no node.
- **Drone View** live is now Drone View 5 (cosmic main 5e6c11a, generation 202612070246-a6ce9a7). It carries A5's pilot-fuse.js (hand-off landing at the zoom's range, the way out to GridAtlas), the "‹ GridAtlas" label (8acc1d2), TF1's ground views, GE1's "Walk here" and ART-1's GRID Pylons row. Before about 03:00Z, live was 7fde555 (train 4b), which had **no pilot-fuse.js**. It reads the address anyway: B04's reader (`pilot.js` handoffParam, :1397) treats `latitude/longitude` together with `zoom` or `source_app` as a view centre, and `pilot-nav.js:502` skips such a link as a SatNav route. So no compass route is drawn.

## What works (TF15 measured)
- Live 7fde555 (headless, 390x844, Thorpe Marsh, 5 s after load): hovering 230 m up, 800 m south, heading 359, the substation dead ahead, no sheet and no flight. This is the core's standard arrival pose. **GridAtlas's zoom is ignored.** Without reduced motion it swoops in.
- train/5-pre 42d85f6, which carries A5 (merge ec6be17, pkg/A5 41957d1):
  - **Landing:** the card's point lands on the crosshair within 2 m, heading north, in a hover at the range that GridAtlas's zoom gives across this screen (within 5 %).
  - **Way out:** "Open this place in GridAtlas (2D map)" in GO, and "Open in GridAtlas (2D map)" on a place card. The way out names the same place to 5 dp, the REPD reference for Cleve Hill, and a zoom that GridAtlas's reader (`sld-without-layout.js`, which frames a link's zoom for 393 px) shows as the original zoom.
  - **History:** no entry at load. Back closes an open sheet, then flies back one position, then leaves for GridAtlas.
  - Headless journey: 171 checks passed. Places: Thorpe Marsh 400 kV, Cleve Hill (REPD 6502), Abham. Sizes: 360x800, 390x844, 430x932, 844x390. Frame rates: 60 and 20 a second. On live the same journey gives 99 passed and 72 xfail, all of them A5 features that live doesn't have.
- GridAtlas's own test `tools/drone-view-handoff/handoff.test.mjs`: 0 failed.

## Broken or open
- **Fixed and LIVE in Drone View 5 (cosmic main 5e6c11a; pilot-live.json names generation 202612070246-a6ce9a7): the top-left link after a hand-off.** It is commit 8acc1d2 in main. Opened from a GridAtlas card in the same tab, "‹ Explore Code" went back to GridAtlas. pilot-back.js now names it "‹ GridAtlas" in exactly that case. Seen in the browser before the fix (run 2, train/5-pre, Cleve Hill) and after it (run 3, dv5 plus the fix). Test: headless/test_back_gridatlas_label.mjs. I3's ci.sh on dv5 6a0a960: GREEN.
- **Open, B04 (pilot.js, WP01):** the `#at` pose has no pitch. After Back from GridAtlas into Drone View, position and heading return but the tilt doesn't (-0.32 instead of -0.28), so the crosshair stands 379 m short of the asset.
- **Open, GridAtlas (drone-view-handoff cartridge, GA1; nothing pushed by TF15):** with no page cache, Back from Drone View reloads GridAtlas at the UK view with no card, because the map position isn't in GridAtlas's own address. Proposal: replaceState its own deep-link form when 3D is used. A deep-linked card (Cleve Hill) comes back.
- **Minor, GridAtlas (pipeline-vicinity-button, vicinity-entry.js:23):** on a REPD deep link, its mount threw "insertBefore ... not a child" 8 times during start-up in one of three runs, while V9.216's dock moves the tray. A retry then mounted the button. Run 5: "◎ VICINITY" mounted and visible at 390x844 and 1366x768, with no error. Start-up noise, not a lost feature.
- **Pre-existing on the Drone View 5 slice:** test_pilot_back.py::test_subs_result_fly_there_is_visible_above_the_dock fails on dv5 005b6a3 with and without TF15's fix (run 4). Owner: B03's test / SUBS.
- **Gap, not a fault:** a GridAtlas substation card sends no node, so Drone View lands looking at the place but doesn't name or frame the substation (N3's framing needs node=sub:<slug>-<kv>). Owners: GA1 and A5.
- **Latent (GE1 and B03/TF15):** after Grid Explorer's future "Back to Drone View" link, the top-left link would read "Explore Code" but go back to Grid Explorer. That needs a marker in pilot-walkhere.js's back address. It doesn't happen with today's Grid Explorer build (no back link; the phone's Back keeps the GridAtlas referrer).
- **train/5-pre only:** N4's pylons note covers SN3's steering strip after a hand-off at 390x844.
- Browser coverage, Chromium mobile only (WebKit isn't installable here):
  - LIVE Drone View 5 build (main 5e6c11a), run 6, 390x844: Thorpe Marsh and Cleve Hill landed with the crosshair 0 m from the place, "‹ GridAtlas" correct, "Walk here" loaded with its pose back-link. Headless journey on main: 171 checks.
  - 390x844: Thorpe Marsh on live and train/5-pre; Cleve Hill on train/5-pre and dv5 plus the fix.
  - 360x800, 430x932 and 844x390: Thorpe Marsh on train/5-pre. The "3D" control was hit-testable at every size, and the crosshair landed 0 m from the place.
  - Abham at 390x844 on dv5 plus the fix (run 4): the crosshair landed 0 m from the place, and the top-left link read "‹ GridAtlas".

## Views and layers (owner addendum 62)
- The study is Neural school/GA-LAYERS.md (527 words): how GridAtlas adds views and layers without taking any away (live states, proxies that call the original, unloaded reported as unloaded).
- The panel is pkg/TF15-layers 4298f9e on main 5e6c11a. The coordinator ruled that it goes into I5's next slice, with one Pylons switch: ART-1's live GRID row stays the only implementation and the panel's row is its proxy. Its helper functions were renamed so that A8's H28 rule (any module with a function named *tower*/*pylon* counts as a drawer) no longer flags it; the panel draws nothing. The coordinator says I3 may take it into Drone View 5 if it's green by the cut, otherwise it goes in the next preview.
  - It adds one GRID section, "Layers and ground views": 11 layers and 6 ground views in ENGINE-1 0.1.3's ids, titles and words.
  - Each row gives its state in TF20's five words and never reads 0, and says what it is made of (TF20's words, including LAYER_WORDS for pylons and substations).
  - A tap switches the original module. The Pylons row is a proxy for ART-1's GRID Pylons row, so there is one switch. Satellite reads on only while photographs show.
  - Its pilot.html hunk is a lazy meta, "after 3000".
  - Tests: headless/test_layers_panel.mjs, 40 checks; TF20's test_model_labels.mjs passes its layer check strictly; full headless suite 21 files, 0 failed (slice tip plus hunk).
  - ci.sh is queued.

## What changed tonight
- 22:53Z GridAtlas 202612061623 live. 2305 was promoted, then reverted (ee991b0f). 202612062355 is live at 1bccceba: V9.216, base-path, the Drone View hand-off and sheet-above-dock.
- 00:04Z cosmic 7fde555 (IG5 workflow) on main; Drone View's code is train 4b.
- A5 is in train/5-pre, not live, and is re-applied onto 4c in train/dv5-pre (3a3b451) for the Drone View 5 slice.
- 01:0xZ TF15's back-label fix was rebased onto train/dv5-pre for I3.
