# Shell-change record for ST-3's cartridge (SEE-1, owner addendum 71, ruling 2), in SHELL-2's format

Prepared by ST-3, 7 December 2026, about 10:35Z by the machine clock. Nobody has ruled on it yet: the ruling belongs to the
coordinator, recorded in ops/LIVE-LOG.md before the preview's pointer move (pointer rule, 01:30Z).

## What changes, and why it needs a record
- **The shell id stays the same.** drone_seal.py builds the id from the core files only (pilot.js, pilot.css, gridnav-core.js),
  and this package changes none of them.
  - d027a44 built with inject.py: 8d63060c62111fa9.
  - pkg/ST-3 with WP01's three hunks (pkg/ST-3-ci) built the same way: 8d63060c62111fa9.
  - Both were measured with /tmp/vk/build/SHELL-2/scripts/shell_id.py.
  - So `drone_seal.py live` will not ask for a record. When from equals to, it writes `shell_change: null` (drone_seal.py:440-456).
- **The record is still required.** Ruling 2 of addendum 71 asks for one, because this cartridge brings WebGL into Drone View for
  the first time. It adds a canvas of its own and a GPU context of its own. That makes it a declared change to what the shell
  hosts, even though the core bytes do not move.
- **Where it goes.** The coordinator's LIVE-LOG line, with the JSON below quoted. The JSON cannot go into pilot-live.json through
  drone_seal.py, because the id does not change.

## The record, in drone_seal.py's shape
```json
"previous_shell": "8d63060c62111fa9",
"shell_change": {
  "from": "8d63060c62111fa9",
  "to": "8d63060c62111fa9",
  "kind": "change",
  "reason": "SEE-1 (owner addenda 69, 71, 72): the Substation detail cartridge (pilot-subdetail.js) draws See Through's model.js and see3d.js, vendored verbatim, on a WebGL canvas of its own over #pv (pointer events pass through), loaded lazily below 2,000 m near a substation; where WebGL is missing or lost it draws on the 2D canvas or nothing; the core files are unchanged",
  "ruling": {"by": "owner", "note": "addendum 71, 09:38 7 Dec: 'Adopt the see through code please ... make the change as a fresh new version then do CI CD testing'; ruling 2 in orders/SEE-1.md: WebGL in this fresh version only, isolated, lazily loaded, its own canvas; coordinator's LIVE-LOG line: <to be written>"}
}
```

## The isolation, as built (pilot-subdetail.js)
- **The canvas.** One canvas, class p-subdetail-gl, aria-hidden, `pointer-events: none`. It is inserted straight after #pv and is
  `display: none` whenever nothing is drawn.
  - A watchdog runs on requestAnimationFrame, outside the PILOT bus. It hides the canvas within 300 ms once the cartridge stops
    drawing: stopped by SHELL-1a, above the level of detail, switched off, in a jump, or above 2,600 m.
- **The context.** One WebGL context: alpha, premultiplied, antialias, no depth, low power.
  - If the context is lost, or any WebGL call throws, the cartridge switches to the 2D path.
  - The 2D path works from the same See Through state and stays inside the phone budget.
- **No globals.** model.js, see3d.js and pf.js run inside one function, with stand-ins for window, document, fetch, the frame
  clock and requestAnimationFrame. So window.SeeModel, window.STPF and window.SeeThrough3D are never set on the page. Their keys,
  joystick, pad and labels are never attached to it. Their camera moves (easeTo, jumpTo, the orbit) are not obeyed.
- **No new host.** The fetch stand-in answers only three things:
  - the outline file Drone View already streams;
  - GridAtlas atlas-v9 through the page's data door;
  - See Through's saved detail, from its frozen edition on ventusltd.github.io.
  The live Overpass POST is refused and counted (stats().refused).
- **The way back.**
  - The layer's own switch (stored in p-subdetail-on, and also in the views and layers panel).
  - At release level, the pointer goes back to the previous generation (drone_seal.py rollback). That needs no ruling, because
    the shell id is the same.

## The command (whoever makes the preview's pointer, after the ruling)
```
python3 tools/explore/ci/drone_seal.py live --generation <the preview's generation id> --check <its check record>
# no --shell-change: the shell id does not move; the ruling above is quoted in ops/LIVE-LOG.md instead
```
