> Carried verbatim by KEEPSAKE-08 at 2026-12-05T21:33Z from session-local `/tmp/vk/pilot200/CONTRACT.md` (sha256 `611a41a8d123ab419102e56534160de3cd36d954ca1a0b41ec9c4408df19fd88`, 10281 bytes). Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable. Screened with the NL-133 relay rules (private repository names, personal names and listed terms replaced).

# PILOT module contract v1 (W01 / ALTIMETER-58, 2026-12-05)

Everyone builds against this. Core = `theme/pilot.js` (W01). Each workstream ships `theme/pilot-<name>.js` (+ optional `pilot-<name>.css`).
If you need something not listed here, post a REQUEST to ALTIMETER-58 (outbox) rather than reaching into pilot.js internals.

## 1. Loading
- pilot.html (W10) loads, in order: `pilot.css`, module CSS, then `<script src="pilot.js"></script>`, then each `<script src="pilot-<name>.js"></script>` (plain, no defer/async, no modules, no libraries, no CDN).
- `window.PILOT` exists synchronously as soon as pilot.js has run (before places.json loads). Things that need the camera running or place data go in `PILOT.ready(fn)`.
- Every module file must be an IIFE that starts with `if (!window.PILOT) return;` and registers itself:
  `PILOT.module('ukpn', { version: '1', owner: 'W04' });` (QA lists `PILOT.modules()`).
- A module must work (or degrade quietly) if any other module is missing. Talk to other modules only through `PILOT.on/emit`.
- No globals besides `window.PILOT`. CSS: prefix every class/id with `p-<name>-` (e.g. `.p-ukpn-card`). Core owns unprefixed ids.

## 2. Coordinates and units
- Public API speaks WGS84 `lat, lon` in degrees, altitudes in metres, headings in degrees (0 = north, clockwise), distances in metres, speeds m/s.
- Internally the camera lives in local metres around a floating origin (x east, y north, z up = metres AMSL). The origin MOVES (on long flights and whenever the camera drifts > 20 km). Never cache local x/y across frames unless you re-project on the `'origin'` event. Prefer the lat/lon helpers below.
- `PILOT.fromLatLon(lat, lon)` -> `[x, y]` local metres (current origin).
- `PILOT.toLatLon(x, y)` -> `[lat, lon]`.
- `PILOT.dist(lat1, lon1, lat2, lon2)` -> metres (haversine). `PILOT.bearing(lat1, lon1, lat2, lon2)` -> degrees.
- `PILOT.ground(lat, lon)` -> terrain metres AMSL (0 when DEM not loaded/offline; never throws).

## 3. Camera
- `PILOT.cam` -> live object `{x, y, z, yaw, pitch, speed}` (local m, radians, m/s). Treat as READ-ONLY; steer with flyTo/stop.
- `PILOT.camLL()` -> `{lat, lon, alt, agl, hdg, pitch, speed}` (alt AMSL m, agl m, hdg deg, pitch rad).
- `PILOT.flyTo(lat, lon, opts)` -> Promise resolving `{lat, lon}` on arrival (rejects with `'cancelled'` if interrupted by user input or another flyTo). opts (all optional):
  - `alt` metres above ground at arrival (default 230; 0-6000 clamped to >= 15 AGL)
  - `dist` stand-off metres from target (default 800; 0 = hover directly over, looking down)
  - `hdg` arrival heading deg (default: auto, faces the target)
  - `pitch` arrival pitch rad (default -0.26; -1.45 straight down)
  - `label` beacon text drawn at the target (default none). `beacon: false` hides the beacon.
  - `instant` true = jump with no animation (also forced when prefers-reduced-motion).
  - `fast` `'auto'` (default) | true | false. Auto uses the FAST arc for > 5 km.
  - `source` short string for analytics/HUD, e.g. `'ukpn'`, `'goto'`. `id` optional asset id.
  Emits `'depart'` then `'arrive'` with `{lat, lon, source, id}`.
- `PILOT.stop()` cancels any flight (holds position, speed 0).
- `PILOT.flyToPlace(i)` flies to code place i (places.json); `PILOT.places()` -> array (may be empty before ready).
- `PILOT.setSpeed(mps)`; `PILOT.setFast(level)` level 0..3; `PILOT.fast()` -> current level.

## 4. FAST MODE (core)
- Levels: 0 = normal (max 140 m/s), 1 = 400 m/s, 2 = 1000 m/s, 3 = 2500 m/s (161 km ~ 1 min). Speed changes ease (no jumps); altitude auto-rises with speed (cruise floor ~ speed x 2.5 s) so the ground stays readable; FOV widens a little and speed streaks draw (both off under reduced motion).
- Long flyTo (`fast:'auto'` and > 5 km): climb - cruise - dive arc; duration ~ 3 s + 2.2 x log2(km) (100 miles ~ 19 s); peak altitude scales with distance (cap 12 km). Origin is re-centred mid-flight; tiles/DEM pause loading above 3 km AGL.
- Controls: `F` key / `FAST` button cycles 0-1-2-3-0; `Shift+F` drops to 0. Emits `'fast'` `{level}`.

## 5. Drawing layers
`PILOT.addLayer(layer)` -> layer; `PILOT.removeLayer(id)`; `PILOT.layer(id)`; `PILOT.setLayerVisible(id, bool)`; `PILOT.layers()`.
```
{ id: 'ukpn',            // unique, = your module name (sub-layers 'ukpn-labels' etc.)
  title: 'UKPN secondary substations',
  order: 50,             // draw order: ground 0 (core), lines 30, assets 50, labels 70, HUD-like 90
  visible: true,
  credit: 'UKPN secondary sites (UK Power Networks Open Data, ...)',  // exactly as GridAtlas gives it; shown while visible
  draw: function (g, v, now) {},     // every frame, after ground
  pick: function (sx, sy, v) { return null || { title, html, lat, lon, id } }, // tap test, CSS px
  onOrigin: function () {}           // optional: origin moved, re-project caches
}
```
- `g` is the 2D context in CSS pixels. Do not leave transforms/clip/shadow/globalAlpha changed (save/restore).
- `v` (view helper, valid for that frame only):
  - `v.project(lat, lon, alt)` -> `{x, y, d}` screen px + depth m, or `null` if behind camera/too near. `alt` = metres AMSL; pass `null` to sit on the ground.
  - `v.projectXYZ(x, y, z)` same with local metres.
  - `v.line(a, b)` adds a clipped segment to the current path; a/b = `[lat, lon, alt|null]`.
  - `v.w, v.h` CSS px; `v.f` focal px; `v.cam` = camLL(); `v.bbox` `{s, w, n, e}` rough visible ground box (use for viewport loading); `v.radius` m of that box; `v.lod` 0 near/low ... 3 high/fast (draw less when high); `v.reduced`; `v.mode`.
- Keep draw cheap: cull by `v.bbox` first; budget ~2 ms per layer on a phone.
- Tap: core calls `pick` on visible layers from highest order down; first non-null wins and core shows it in the shared card (`title` text, `html` trusted from your module - escape data with `PILOT.esc`). Nothing picked -> `'tap'` event `{lat, lon, sx, sy}` (W02 uses this for tap-to-fly).

## 6. Modes (W03 owns the modes; core provides the hook)
- Built-in ground renderers: `'sat'` (Esri World Imagery + AWS terrain, existing) and `'grid'` (stylised offline grid).
- `PILOT.registerMode(name, { title, credit, ground: function (g, v, now) {}, enter(), exit() })` - `ground` replaces the core ground draw while active.
- `PILOT.setMode(name)`; `PILOT.mode()` -> name. Emits `'mode'` `{name}`. Unknown name -> no-op + console warning.

## 7. HUD, panels, card, notes
- `PILOT.hud(slot, html)` -> slot element. Slots: `'top'` (row under the header), `'left'`, `'right'`, `'bottom'` (above the flight pad), `'status'` (small text line). `html` null/'' clears. Several modules share a slot via keyed sub-slots: `PILOT.hud('right:ukpn', html)`.
- `PILOT.panel(name, html, opts)` -> panel body element. A bottom sheet (mobile) / side sheet (>= 900 px) with one tab per panel. opts `{ title, open: bool, icon: 'text <= 3 chars' }`. `PILOT.openPanel(name)`, `PILOT.closePanel()`. Emits `'panel'` `{name, open}`.
- `PILOT.card({ title, html, lat, lon, cap })` shows the shared place/asset card (`cap` = small caption, e.g. `'UKPN SECONDARY SUBSTATION'`). `PILOT.card(null)` restores the code-place card.
- `PILOT.note(text, ms)` toast (role=status). `PILOT.esc(s)` HTML-escape.
- `PILOT.credit(id, text)` registers an attribution line shown in the footer (null removes). Layers with `credit` are handled automatically.
- All tap targets >= 44 px; nothing may cause sideways scroll at 390 px; respect `PILOT.reduced`.

## 8. Events
`PILOT.on(name, fn)` -> unsubscribe function; `PILOT.off(name, fn)`; `PILOT.emit(name, data)` (modules may emit their own namespaced events `'ukpn:select'`).
Core events: `ready`, `frame` `{dt, now}`, `depart`, `arrive`, `origin` `{lat0, lon0}`, `mode`, `fast`, `tap`, `pick`, `panel`, `resize`.
`PILOT.onFrame(fn)` = `on('frame', fn)` - fn(dt seconds, now ms); runs after the camera update, before drawing. Do not draw here (use a layer).

## 9. Data
- `PILOT.data.fetchJSON(url, opts)` -> Promise of parsed JSON; memoised and de-duplicated per URL; opts `{ cache: true, timeout: 20000 }`. Rejects with an Error whose message includes the URL host.
- `PILOT.data.fetchText(url, opts)` same for text/CSV.
- `PILOT.data.GA` = `'https://ventusltd.github.io/gridatlas/'` (base for GridAtlas published data). Photon rule: never copy big datasets into cosmic; stream from the published URLs, load by viewport.
- `?offline=1` => `PILOT.offline === true`; modules must not fetch and should show a short honest note.

## 10. URLs and state
- Core writes `#at=lat,lon` (5 dp) on arrival at a non-place target and `#place=i` for code places; reads `#at=lat,lon[,altAGL]` at start. Other modules may add their own `&key=value` via `PILOT.hash(key, value)` / `PILOT.hash(key)` (core keeps the rest intact).

## 11. Tests (W10 relies on these)
- `window.__pilot` stays (back-compat for existing tests).
- `PILOT.version === '1'`, `PILOT.modules()` -> `[{name, version, owner}]`.
- `PILOT.debug()` -> `{fps, layers: [{id, ms}], origin: [lat0, lon0], fast, mode}`.

Status: PUBLISHED 20:20Z. Changes after publication are additive only and announced in /tmp/vk/neural/outbox/ALTIMETER-58.md.

## 12. Additions (additive, after publication)
- `PILOT.steer(fn | null)` (W09 request): while set and no flyTo is running, core calls `fn(dt)` each frame and applies the returned `{hdg, speed, agl, pitch}` (any subset) with its own easing: turn rate capped, speed eased (up to 2500 m/s), AGL eased; the FAST altitude floor is skipped while steering. Returning null ends it (`'steer:cancel'` `{reason:'ended'}`); any user flight input or `PILOT.stop()` clears it and emits `'steer:cancel'`. `PILOT.steer(fn)` cancels a running flyTo. Returns true if set.
- `flyTo` default pitch = looks at the target (`-atan2(alt, dist)`, ~-0.28 at defaults); explicit `pitch` wins.
- Imagery: zoom z10-15 chosen by height; imagery loading pauses only during the FAST arc cruise; DEM loading pauses above 3 km AGL.
- `PILOT.setSpeed(mps)`, `PILOT.flyToPlace(i)`, `PILOT.places()`, `PILOT._tap(sx, sy)` (test hook), `PILOT._setOrigin(lat, lon)` (test hook), `PILOT._timeScale` (test hook, 0.1-50).
- Core panel dock: `#p-tabs` (44 px tabs) + `#p-sheet` (bottom sheet < 900 px, side sheet >= 900 px, z-index 8 above canvas). On phones the code card hides while a panel is open.
