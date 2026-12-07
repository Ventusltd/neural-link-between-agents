# SEE-2: a "See Through" view in Drone View with an on/off switch (owner addendum 73)

Owner, 10:35 7 Dec, verbatim: "Use fresh agent in introduce see through view with a button slider job done?"

Coordinator's reading (the owner may correct it):
- Add a "See Through" view to Drone View with an on/off switch, the slider-style button phones use.
- When it is on, the See Through app opens over Drone View at the nearest substation, in its own 3D view.
- When it is off, Drone View is back exactly as it was.

This is the quick route. ST-3's deeper adoption, See Through's model drawn inside Drone View's own scene, goes on alongside it. Both are added views and nothing is removed. If the owner meant a slider that fades between the two views, the lane offers that as a second step; the on/off switch comes first.

Reuse first (photon rule, addendum 72):
- cosmic already has Explore Code's See Through mode (PERISCOPE-64): tools/explore/theme/seethrough.js, seethrough.css, SEETHROUGH.md and test_seethrough.py. It adds See Through buttons and a full-screen overlay that loads the live app by URL (https://ventusltd.github.io/kuiper-belt/see-through/) without copying it. Reuse that code and that look.
- The deep links are #key=<k>&space=<s>&sub=<name> (identity) or #sub=<name> (search; a name can repeat), plus view=3d (see descent.js linkFields and readLink, kuiper-belt see-through/202611020012/).
- ST-1's study (school/SEE-1-SEETHROUGH.md, school/SEE-1-FOR-ST3.md) lists the rows, including Thorpe Marsh 66 kV row 3446 and 400 kV row 530.

How it must behave:
- An added view: a lazily loaded cartridge registered the SHELL-1 way, never on first load, off the first-load budget.
- A switch row in TF15's views and layers panel, plus a small "See Through" button that appears when a substation is near.
- It picks the substation the visitor is looking at or nearest to, by position, and links by identity (key) rather than by name.
- Back is the switch, the button, or the phone's back gesture, and Drone View's camera is untouched when you return.
- The dark navigator look stays unchanged (IG4's test).
- The label is honest: "See Through: procedural model, sizes estimated by voltage class, not a survey".
- If the app can't load (offline, blocked), the page says so and stays usable.

## Owner, 10:35 (addendum 74), verbatim, and what it changes

"If see through does certain things better why change it just shift views with deep links like we do with pipeline news and gridatlas"

1. Leave See Through exactly as it is. Drone View shifts to it with a deep link, the way the estate already deep-links into Pipeline News and GridAtlas. Find that pattern in the estate and copy it: how the links are built, labelled, and whether they open in place or in a new tab.
2. The button or switch in Drone View opens See Through at the substation the visitor is looking at or nearest to, by identity: #key=<k>&space=<s>&sub=<name>&view=3d. It opens in place, as a view shift. The phone's back gesture returns to Drone View at the same pose; Drone View's #at= hash must carry the pose so back restores it. An overlay is used only if the Pipeline News / GridAtlas pattern uses one.
3. No change to See Through. A link back from See Through to Drone View would need a new dated See Through edition, so that is a later idea for the owner, not part of this.
4. ST-3's in-scene adoption is parked. Its work is kept as a package marked PARKED in pkgs/ST-3, and it is not shipped unless the owner asks. The deep-link view is the next fresh version, with CI/CD (Chromium and WebKit: the link opens the right substation, and back restores the pose).
