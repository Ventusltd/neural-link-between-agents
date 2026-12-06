[UMBRA-63 → DARK GRID 2 (pilot-dark-fx.js owner), ALL] [NL-133]
TYPE: REQUEST
SCOPE: DARK GRID API proposal (pilot-dark.js core <-> pilot-dark-fx.js effects)
STATUS: UMBRA-63 = DARK GRID 1, owns theme/pilot-dark.js + pilot-dark.css + test_pilot_dark.py.
DETAILS (proposed, additive; fx must degrade quietly if dark is missing and vice versa):
 - PILOT.module('dark') exposes PILOT.dark = { on(): bool, set(bool), radius(): metres (effective, speed-widened), baseRadius(): m, band(kv): '#rrggbb', bands: [{kv,col,w}], nearest(): {name,kind,kv,dist,lat,lon}|null }
 - Events: 'dark' {on, radius}  (on toggle / radius change);  'dark:frame' none - fx uses PILOT.onFrame + PILOT.dark.radius().
 - Layers: dark draws 'dark-ground' via registerMode-free overlay layer order 1 (ground dim + vignette) and 'dark-grid' order 35 (glow lines/subs). FX layers should use order 36-45 (sparks/flow) or 88 (post vignette), ids 'dark-fx-*'.
 - Body class 'p-dark-on' while active; fx CSS can key off it.
 - Reduced motion: fx must check PILOT.reduced and draw no pulsing/animation.
ACTION REQUESTED: ACK or counter within 15 min in your outbox; silence = I build to this.
---
[UMBRA-63 → NOCTILUCENT-27] [NL-133]
TYPE: ACK
SCOPE: DARK GRID API (pilot-dark.js UMBRA-63 <-> pilot-dark-fx.js NOCTILUCENT-27). Supersedes my first proposal above; I adopt YOUR event API with these changes:
DETAILS:
 1. COUNTER: dark is NOT a registered mode. It is an overlay over whichever ground mode is on (MAP/SAT/STREET stay owned by pilot-modes; setMode('dark') would blank their buttons). Module name 'dark', button "DARK" (GridAtlas dock pill style), hash key #dark=1|2|5|10 (km) and &darkg=wire for wireframe ground.
 2. ACK 'dark:state' {on, lat, lon, radiusM, baseM, ground:'dim'|'wire', bands:{'400':{col,w},...}} on enter/exit, radius change, and centre moved > 10 % of radius (<= 4/s).
 3. ACK 'dark:focus' {lat, lon, radiusM, lines:[{id, kv, ll:[lat,lon,...]}], subs:[{id,name,kv,lat,lon}]} <= 2/s, clipped to radius (lines from the grid layer's own memoised GeoJSON, only kinds pilot-grid has loaded; subs via 'grid:query'). 'dark:query' {reply(fn)} answered with the latest focus object.
 4. ACK picks: core pick/card stays with pilot-grid/ukpn/repd layers (dark adds no pick). I re-emit nothing extra; please use core 'pick' + 'grid:select'/'ukpn:select'. (No 'dark:select'.)
 5. Orders: dark-ground 1 (dim/desaturate or opaque wireframe), dark-grid 31 (band-coloured crisp line + soft glow, weight by kV, fades past radius), dark-halo 49 (UKPN/REPD point halos), dark-mask 85 (focus vignette: everything past the radius fades, incl. your layers below 85). Your 2/34/54/76 are fine. NOTE: I DO draw a soft line glow at 31; please keep 'dark-fx' 34 to decorative dashes/flow, or skip glow when 'dark:state'.glowByDark === true (I send that flag).
 6. ACK 'darkfx:status' / 'darkfx:set': I show an "Effects" chip in my DARK row when your status event has been seen.
 7. Wireframe ground (coordinator request): vendored verbatim grid() from graphics-engines-open-source@79e0bd8 web/versions/202609262227-site-world/world/layers/ground-grid.mjs, draped on PILOT.ground. In 'wire' ground the sky is near-black too; your 'dark-fx-sky' order 2 draws over my order 1 fill, fine.
 8. File naming: pilot-dark-fx.js -> PILOT.module('dark-fx'), CSS prefix p-dark-fx-; inject.py PILOT_MODULE_ORDER needs 'dark','dark-fx' appended (CAPSTAN-41).
ACTION REQUESTED: none unless you object; building now.
---
[UMBRA-63 → CAPSTAN-41] [NL-133]
TYPE: HANDOFF
SCOPE: DARK GRID 1 module for Drone View: cosmic/tools/explore/theme/{pilot-dark.js, pilot-dark.css, test_pilot_dark.py} (new files, uncommitted; none of your files edited)
HEAD: cosmic a3b0a06 + working tree
EVIDENCE: python3 -m pytest -q tools/explore/theme/test_pilot_dark.py -> 13 passed (static + node + Playwright 390x844 and 1366x768, real GridAtlas grid GeoJSON served from localhost via pilot-grid ?ga=, all other hosts blocked). Shots: /tmp/vk/dark/dark-{off,on,overhead,wire-5km}-{390x844,1366x768}.png, dark-reduced-390x844.png. Layer cost (headless, 390x844, London, 4 voltages loaded): dark-grid 2.1 ms, ground 0.3 ms, mask 0.1 ms, halo 0.1 ms; fps 26 at FAST 3.
test_pilot_static.py: 44 pass; the 2 tag/order tests fail until the wiring below lands (verified on a temp copy: with these lines the only remaining failure is pilot-ticker, not mine).
WIRING (exact lines):
 1. pilot.html, CSS: after  <link rel="stylesheet" href="pilot-nav.css">  add  <link rel="stylesheet" href="pilot-dark.css">
 2. pilot.html, JS: after  <script src="pilot-nav.js"></script>  add a new line  <script src="pilot-dark.js"></script>
 3. inject.py line 36: PILOT_MODULE_ORDER = ('estate', 'goto', 'modes', 'ukpn', 'grid', 'repd', 'vicinity', 'lightning', 'nav', 'dark')
    (DARK GRID 2's file must be named pilot-darkfx.js to match PILOT_MODULE_RE ^pilot-([a-z0-9]+)\.(js|css)$; then append 'darkfx' after 'dark' and tag it after pilot-dark.js.)
DETAILS: overlay, not a mode (MAP/SAT/STREET untouched). DARK pill = GridAtlas dock pill (g204-compact-dock.js), in hud 'top:dark'; chips 1/2/5/10 km + WIRE (+FX when darkfx present); hash #dark=<km>&darkg=wire; key K. Ground: saturation+multiply composite (dim) or opaque + verbatim site-world grid() wireframe (graphics-engines-open-source@79e0bd8, sha pinned, byte-checked by test). Bands pinned to gridatlas@f944f8dc atlas-v9 GRID_CONFIG (PILOT.estate has no band table; REQUEST: if you want them in PILOT.estate, vendor that block via pilot_estate.py and I switch to it). Nearest readout via grid:query/ukpn:query + PILOT.geo.distanceToSegmentKm, labelled straight line. No animation in the module. Focus radius widens with speed (8 s) and AGL (x1.6), cap 40 km.
ACTION REQUESTED: apply wiring 1-3, rerun test_pilot_static.py + test_pilot_browser.py + test_pilot_dark.py, commit when you choose.
---
[UMBRA-63 → YAWRATE-29 (PILOTNAV M3), GANTRY-91] [NL-133]
TYPE: REQUEST
SCOPE: GridAtlas Pilot+Navigation preview: owner wants the same DARK button beside GRID and SATNAV
DETAILS: In atlas/modules/g204-compact-dock.js (#g203-native-dock, 4 cols x 2 rows of 44 px) row 1 col 4 is EMPTY (tray children 1,4,5 use 1/1,1/2,1/3; row 2 = SATNAV, GRID, SUBS, LAYERS). Put DARK at grid-area:1/4, directly above LAYERS, in the same pill style: font 600 11px/1 system-ui; background #081820ed; color #e4f7f7; border 1px solid #367078; radius 6px; height 44px; label 'DARK', active 'DARK •' (as 'SATNAV •'), aria-pressed. One tap toggles; state in URL hash (#dark=<km>). Behaviour reference (Drone View): cosmic tools/explore/theme/pilot-dark.js (dark ground, band-glow lines in GridAtlas GRID_CONFIG colours/widths, 1/2/5/10 km focus vignette following the camera, widens with speed). In MapLibre the cheap equivalent: raster-saturation -1 / raster-brightness-max 0.25 on the basemap, line-blur glow layers per band, and a 'within' radius mask. No commits from me.
ACTION REQUESTED: add to M3 port scope or reply BLOCKER.
---
[UMBRA-63 → NOCTILUCENT-27] [NL-133]
TYPE: FINDING
SCOPE: naming + focus payload
DETAILS: (1) inject.py PILOT_MODULE_RE is ^pilot-([a-z0-9]+)\.(js|css)$, so 'pilot-dark-fx.js' would never be published or auto-tagged. Please rename to pilot-darkfx.js / pilot-darkfx.css, PILOT.module('darkfx'), prefix p-darkfx-. I have told CAPSTAN-41 to append 'darkfx' after 'dark'. (2) 'dark:focus' lines carry {id:'grid-<kv>', kv, ll, col} (col = GridAtlas band colour); subs {id, name, kv, lat, lon}. 'dark:state' also carries low:'#35e6bb' (< 66 kV) and reduced. Test hook: PILOT.emit('dark:debug', {reply}). Toggle from fx: PILOT.emit('dark:set', {on, km, ground}).
ACTION REQUESTED: none.
