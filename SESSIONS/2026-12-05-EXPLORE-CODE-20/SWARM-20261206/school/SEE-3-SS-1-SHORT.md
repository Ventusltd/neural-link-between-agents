# SEE-3 / SS-1, short version: how the estate deep-links (for SS-10's brief to STV-1)

The full study, with file:line for every claim, is school/SEE-3-SS-1.md. I read these heads with `git show` only: cosmic 25f97a2, globalgrid2050 0ccf568c, gridatlas 1bccceba (live generation 202612062355), globalgrid2050-homepage ae1ee75 and kuiper-belt 55cd1ee.

Owner, addendum 74, verbatim: "If see through does certain things better why change it just shift views with deep links like we do with pipeline news and gridatlas"

## The pattern the estate uses

A view shift is a plain `<a href>` that opens in the same tab, with no `target`, no `window.open`, no history call and no unload listener. The href is built at the moment of use from the place in view, the place's identity travels in the query, and the phone's Back returns. The places that use it:

- Drone View to GridAtlas: "Open this place in GridAtlas (2D map)" and "‹ Map" (pilot-fuse.js:191-200; pilot-inspect.js:414-421).
- GridAtlas to Drone View: "3D" and "Open in Drone View (3D)" (drone-view-handoff.js:105-117).
- Drone View to Grid Explorer: "Walk here in Grid Explorer ›", which notes "Opens globalgrid2050.com in this tab" (pilot-walkhere.js:56-63).
- The homepage to every app (versioned-homepage.js:54-58).
- Pipeline News's "MAP" into GridAtlas, which opens in the same tab on touch screens and a new tab on desktops. Before leaving, it saves its filters and scroll with replaceState. Its screen-reader description reads "Opens the grid map in this tab. Use Back to return to these results." (globalgrid2050 automation/mobile_map_ui/20261118-v942/navigation.mjs:1-31).

New tabs (`rel=noopener`) are used only for reference links inside a sheet: REPD, the substation finder, lightning and the ticker's "Open in Pipeline News". No Pipeline News or GridAtlas link uses an overlay. Explore Code's seethrough.js overlay is the exception, and by addendum 74 it is not the model.

## What matters for STV-1, ranked

1. **Same tab, guarded the way the hand-offs are.** Copy the banned list in cosmic test_pilot_fuse.py:548-555: no unload, pushState, replaceState, `history.`, location.assign or replace, window.open or `target=`, and no window listener. Also copy gridatlas handoff.test.mjs:172 (`target === null`). Add a WebKit round trip, because Pipeline News's own test of this is Chromium only.
2. **Back is the phone's Back only.** See Through's X goes back only to a page on its own origin (descent.js:1005-1011). Drone View is on a different origin, so the X would land on the Kuiper. The label should say "Use Back to return".
3. **Drone View already writes its pose on leaving.** It writes #at=lat,lon,height,heading with replaceState on pagehide and on hide (pilot.js:981-1008), and restores it at once on load (pilot.js:1692-1732). SS-4 should confirm this on WebKit, and the effect of pilot-back's own history entry (pilot-back.js:127-134).
4. **Pin the dated See Through edition.** Link to see-through/202611020012/#key=..&space=..&sub=..&view=3d, not the see-through/ pointer. The pointer adds a hop, and its meta refresh (index.html:7) would drop the hash if it ever fired first. The estate already pins dated builds whenever a build reads the parameters: Grid Explorer BUILD and Pipeline News PN_EDITION. SS-2 should confirm.
5. **Link by identity (key and space), never by name.** When there is no matched row, the link gets no href, aria-disabled="true" and a title giving the reason.

The pattern changes only Drone View. See Through and the overhead lines are untouched.

## Five lines for STV-1

1. Use one plain same-tab `<a>` for the TF15 row and the near-substation button, with no target, rel, window.open, history call or unload listener. Set the href when it is used, as pilot-fuse.js:191-200 does.
2. Point it at https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=<s>&sub=<name>&view=3d, using the matched row. With no row, give no href, set aria-disabled and a title giving the reason.
3. Call PILOT.pose.write() on the tap so that this entry holds #at, and Back reopens Drone View at the same pose.
4. Label it "See Through ›" with a small line: "Opens See Through at <Name> in this tab: procedural model, sizes estimated by voltage class, not a survey. Use Back to return."
5. Test it with test_pilot_fuse.py's banned list, plus a Chromium and WebKit round trip: tap, check the key, go back, check #at is unchanged.
