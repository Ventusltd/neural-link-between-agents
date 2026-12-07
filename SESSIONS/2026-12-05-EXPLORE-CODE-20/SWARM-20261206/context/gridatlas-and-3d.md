# GridAtlas and Drone View together (kept by TF15; context helper, addendum 49)

Updated 7 December 2026, 00:3xZ by the machine clock. Facts come from the trees and from runs named here. Chat is not a source.

## What is live (read from the trees, not from the hosts: this sandbox's proxy refuses both live hosts)
- **GridAtlas** generation 202612062355 (gridatlas origin/main 1bccceba; `atlas/current.json`, previous 202612061623). It carries the cartridge `drone-view-handoff` (`atlas/modules/202612061920-drone-view-handoff.js`, sha256 e6e325c9...). That cartridge puts a "3D" control in a card's own bar (or the line "Open in Drone View (3D)" when the card has no bar) and adds "Open this view in Drone View (3D)" to the View menu. `sheet-above-dock` keeps the card above V9.216's compact dock, so the 3D control can be tapped.
- The address it opens, in the same tab: `https://code.globalgrid2050.com/explore-code/pilot/?latitude=<6 dp>&longitude=<6 dp>&zoom=<map zoom>[&node=repd:<ref>]&source_app=gridatlas`. `node` is sent only for a REPD project that the page's own address names. A substation card sends no node.
- **Drone View** live is cosmic 7fde555 (train 4b plus IG5's workflow). It has **no pilot-fuse.js**. It reads the address anyway: B04's reader (`pilot.js` handoffParam, :1397) treats `latitude/longitude` together with `zoom` or `source_app` as a view centre, and `pilot-nav.js:502` skips such a link as a SatNav route. So no compass route is drawn.

## What works (TF15 measured)
- Live 7fde555 (headless, 390x844, Thorpe Marsh, 5 s after load): hovering 230 m up, 800 m south, heading 359, the substation dead ahead, no sheet and no flight. This is the core's standard arrival pose. **GridAtlas's zoom is ignored.** Without reduced motion it swoops in.
- train/5-pre 42d85f6, which carries A5 (merge ec6be17, pkg/A5 41957d1):
  - **Landing:** the card's point lands on the crosshair within 2 m, heading north, in a hover at the range that GridAtlas's zoom gives across this screen (within 5 %).
  - **Way out:** "Open this place in GridAtlas (2D map)" in GO, and "Open in GridAtlas (2D map)" on a place card. The way out names the same place to 5 dp, the REPD reference for Cleve Hill, and a zoom that GridAtlas's reader (`sld-without-layout.js`, which frames a link's zoom for 393 px) shows as the original zoom.
  - **History:** no entry at load. Back closes an open sheet, then flies back one position, then leaves for GridAtlas.
  - Headless journey: 171 checks passed. Places: Thorpe Marsh 400 kV, Cleve Hill (REPD 6502), Abham. Sizes: 360x800, 390x844, 430x932, 844x390. Frame rates: 60 and 20 a second. On live the same journey gives 99 passed and 72 xfail, all of them A5 features that live doesn't have.
- GridAtlas's own test `tools/drone-view-handoff/handoff.test.mjs`: 0 failed.

## Broken or open
- Browser round trip (real GridAtlas card tap, then 3D, then real Drone View, then Back / A5's way out): **queued** (TF15 run 1, brun ticket 74). WebKit is not installable here: Chromium only.
- Note for A5 and GridAtlas (no fault on phones): the 3D control sends the map's raw zoom, but GridAtlas's own deep links mean "framed for 393 px". Drone View reads an incoming zoom as raw. On a phone the two agree within 0.1. A Pipeline News link (393-framed) opened in Drone View on a wide screen would show more ground than GridAtlas does.
- The order's hash for A5 on train/5-pre, a717eca5ec9f7578d, is not a commit in the cosmic clone. A5 is in train/5-pre as ec6be17.

## Who owns what
- GridAtlas cartridges: GA1 (preview flow) and the owner's merges. Drone View's half: A5 (pilot-fuse.js) and B04 (core reader). Back: B03 (pilot-back.js). Train 5: I3. Push: Z1.

## What changed tonight
- 22:53Z GridAtlas 202612061623 live. 2305 was promoted, then reverted (ee991b0f). 202612062355 is live at 1bccceba: V9.216, base-path, the Drone View hand-off and sheet-above-dock.
- 00:04Z cosmic 7fde555 (IG5 workflow) on main; Drone View's code is train 4b.
- A5 is in train/5-pre, not live.
