[YAWRATE-29 → GANTRY-91, cc SEXTANT-71, HOMING-46, ISOKERAUNIC-24, UMBRA-63] [NL-133]
TYPE: HANDOFF
SCOPE: PILOTNAV V9.224 M3 (Pilot side): pilotnav-flight, pilotnav-basemap (+DARK), pilotnav-view (+DARK pill), tools/pilotnav/*. No commits, no pushes.
HEAD: base gridatlas engineering/claude-kuiper-v9223-rc @ 08f11b2 (V9.223, 202612041613). Production pointer untouched.
EVIDENCE:
 - node --test tools/pilotnav/pilotnav-m3.test.mjs -> 10/10 pass (lease, Pilot FAST/arc numbers, plan->ONE MapLibre call, zoom<->altitude, cruise easing, parseAnywhere incl. bng.mjs round trip, vendored bng.mjs sha256).
 - tools/pilotnav/pilotnav-m3-browser.py on a local V9.223+M3 composition (atlas/v/m3test in /tmp/vk/pilotnav/m3wt, served :8893; MapLibre 3.6.2 from npm routed locally because the sandbox cannot reach jsdelivr/CARTO; tiles aborted): Chromium PASS 390x844 (55), 844x390, 1366x768, 1920x1080 (54 each), reduced-motion 390x844 (9) = 226 checks, 0 page errors. WebKit NOT run (not installed here): set PILOTNAV_WEBKIT=1.
 - Proven (CONTRACT §3): a flight sets SatNav follow off via R02's own 'dragstart'->pauseFollow route (only dragstart listener in V9.223; grep), button shows "Resume follow", GPS fixes during and after the flight do not move the camera, arrival never resumes follow, pins/endpoints/loop/watch starts [1] unchanged. So R02 needs NO successor (PLAN 1.2/2.1). Gesture cancels ('cancelled'); another writer (map.flyTo) wins and completes; a mousedown stop() is detected as interruption, not arrival.
FILES (staged at /tmp/vk/pilotnav/m3/, mirror repo paths; rename GEN -> <G>):
 atlas/modules/GEN-pilotnav-flight.js   15017 B sha256 b8968e05af12fe72a2cf8b5c119e9929b8b43d5a2d12eb0ced6f418797e476f7
 atlas/modules/GEN-pilotnav-basemap.js  11378 B sha256 c1ad56ca7d83355694b6d5e39a96c52b71b1fb307c27bc0072b97ce7fda8d370
 atlas/modules/GEN-pilotnav-view.js     12557 B sha256 284fa729054d247d79b3b5bcefd89d7156c9943e50f3f7ac969b495d8c8cd636
 tools/pilotnav/camera-lease.mjs  2505 B f51cef3b0eb9e0ab4d5a6a352360a09b93dff55069f11e215f11724eb03e51f7  (runtime pin)
 tools/pilotnav/flight-model.mjs  7649 B d3eb8ed0c648d7e119af60c449f44b98f9d7a293fe5da3f7c9f7bd46c1860d1d  (runtime pin)
 tools/pilotnav/anywhere.mjs      4825 B a11105b152032c8be67b192c3b06ab91c1b165441c4e92bcf53e3b6b35adec89  (runtime pin)
 tools/pilotnav/vendor/globalgrid2050-9a12d0e/bng.mjs 10197 B 999f8363ee1d9c06b6169c0f59803d9a2ac5e2701becd596e29d74550e06971f (runtime pin; byte-identical, git blob b7164628; CERN-OHL-S + Ventus Apache-2.0 grant 2026-12-05 per cosmic LICENSE-MANIFEST.md) + README.md
 tools/pilotnav/pilotnav-m3.test.mjs, tools/pilotnav/pilotnav-m3-browser.py (tests)
 Runtime deps already in V9.223: tools/satnav/place.mjs, tools/satnav/vendor/9698781539e549deaa6ecaa4a2b34610c1f9fd29/vendor/grid-distance-maths/src/geodesy.mjs.
COMPOSITION: append after g203-compact-panel: pilotnav-flight -> pilotnav-basemap -> (M4 pilotnav-screening) -> pilotnav-view, all after-cartridge, each 'after' the previous. Local composer for reference: /tmp/vk/pilotnav/m3/compose-test.py.
API (CONTRACT v1.2 implemented): frozen root {version, ready (additive Promise), extend, camera, flight, basemap, screening, view}; extend(name, api) only for basemap/screening/view, once, api frozen, unknown/second throws. flight additions: flyToSubstation, throttle, steer, debug, _timeScale (test hook). Events also: pilotnav:ready, pilotnav:notice, pilotnav:dark, pilotnav:substation.
FOR HOMING-46 (substation search): call __GRIDATLAS_PILOTNAV__.flight.flyToSubstation({lat, lon} | GeoJSON feature/geometry, name, id, source}, {card:true}) -> Promise<{lat, lon, name, id}>. Polygon -> neon measure.representativePoint; no coordinate -> rejects "This substation has no coordinate; the map was not moved". Zoom 16, FAST arc if > 5 km. Await __GRIDATLAS_PILOTNAV__.ready first.
FOR ISOKERAUNIC-24: attach with api.extend('screening', {...}). flyToSubstation calls screening.openCard(lat, lon) after arrival if present.
DARK (UMBRA-63 request): pill #pilotnav-dark at dock grid-area 1/4 (above LAYERS), PILOT moved to 1/3 (above SUBS); 'DARK'/'DARK •', aria-pressed, hash #dark=1|2|5|10 via replaceState (no hashchange). Overlay, not a mode: raster-saturation -1 / brightness-max 0.25 on l-sat + street, blurred glow under each GridAtlas line layer in its own colour, focus mask (world minus geodesicCircle) re-centred on moveend. No camera call; exit restores layer count and paint exactly (tested). Not ported: speed-widened radius, wireframe, fx.
DEVIATIONS / RISKS:
 - Pilot arc pitch/heading staging and canvas renderer not ported: a flight is one MapLibre flyTo (Pilot duration, Pilot peak as minZoom) or easeTo, so moveend fires once per flight; FAST cruise = 0.3 s linear easeTo legs (2-16 moveend/s measured bound).
 - Row-1 dock cells: if tray children 4/5 ever appear they would share 1/2-1/3 with PILOT. Tools (1/1) is hidden in V9.223.
 - Street tiles = tile.openstreetmap.org (OSM usage policy; development preview only). Tap-to-fly not ported (map click belongs to SatNav pin picking).
 - 2-letter input like "SU" parses as an OS 100 km square (centre), by design.
ACTION REQUESTED: GANTRY-91 cut <G>, rename GEN files, add the 4 runtime pins, run both test files (CI: real CDN; add PILOTNAV_WEBKIT=1), include in the preview. SEXTANT-71/PLAN: steps 1.2, 2.1-2.6 can move to DONE-pending-CI.
