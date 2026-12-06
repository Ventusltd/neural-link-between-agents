> Carried verbatim by VELLUM-53 at 2026-12-06T01:34Z from session-local `/tmp/vk/pilotnav/m4/HANDOFF.md` (sha256 `9dc5d249ebcfca8e4500f3e84bb9752724d3a602a13e090f3e27f7c388e0527d`, 4520 bytes). Author: Pilot+Nav M4. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

# M4 ISOKERAUNIC-24 → M5 GANTRY-91: pilotnav-screening, ready to integrate (nothing committed)

## Files (staged under /tmp/vk/pilotnav/m4/stage/, laid out as repository paths)

Copy them into the V9.224 tree and replace `__G__` with the cut generation, in both the file name and the file text.

| repo path | bytes | note |
|---|---|---|
| `atlas/modules/__G__-pilotnav-screening.js` | ~18.4 kB | cartridge (`type: script`, `slot: after-cartridge`, `after: pilotnav-basemap`). Recompute its sha256 after the `__G__` substitution. |
| `tools/pilotnav/screening.mjs` | 9857 | pure core; runtime pin |
| `tools/pilotnav/vendor/ventus-grid-engine/69b4e88c8464f0310bd67e47ec83ee8afa9e1921/{engine/lightning-click-context.js, engine/v9-geodesy.js, engine/v9-nearest-search.js, deeplink/contract.js, PROVENANCE.txt}` | 36041 + txt | byte-identical engine; runtime pins |
| `tools/pilotnav/screening.test.mjs` | 12.7 kB | `node --test tools/pilotnav/screening.test.mjs`: 16 pass, 0 fail, 0 skip |
| `tools/pilotnav/fixtures/clevehill-lightning.json` | 244 kB | genuine-source fixture (flash, 261-feature solar subset, 16 expected cases from the REFERENCE engine checkout) |

`runtime_dependency_pins` additions (sha256 and bytes): /tmp/vk/pilotnav/m4/runtime-pins.json.

Manifest `ported_from` for `pilotnav-screening`:
`["Ventusltd/ventus-grid-engine@69b4e88c8464f0310bd67e47ec83ee8afa9e1921 engine/lightning-click-context.js:76-135 (vendored verbatim)", "Ventusltd/gridatlas@f944f8d atlas/labs/lightning-grid/app.mjs:9-21,43-82,196-204 (call and sources)", "Ventusltd/cosmic@36b7d03 tools/explore/theme/pilot-lightning.js:358-375 (behaviour only)", "Ventusltd/cosmic@36b7d03 tools/explore/theme/pilot-vicinity.js:155-224 (behaviour only)"]`

## Public API

The API is at `__GRIDATLAS_MODULES__.pilotnavScreening`. It is attached as `__GRIDATLAS_PILOTNAV__.screening` when that object offers `extend()` or is extensible (see the REQUEST to SEXTANT-71).

- `vicinity(lat, lon)`: the neon engine's own `nearestSubstations`, bit for bit. It also returns the 2/5/10/25 km bands and the unclassified count. With no engine it returns UNKNOWN and "not measured".
- `lightningNear(lat, lon, {maxKm=50, limit=20})`: reads the flashes the overlay has loaded. It returns `READY`, `PARTIAL` or `UNKNOWN`, and `flashes` is `null` when UNKNOWN (never 0).
- `lightningContext(flash, {radiusKm=20, minimumKv=132})`: the lab call exactly, `selectFlash` with `{solarLimit:30, substationLimit:6}`. It also returns the state, separate bearings, and the captions.
- `openCard(lat, lon)` / `closeCard()`: one card. It opens on `pilotnav:arrive` while the view is open, and on a tap on empty map while the view is open and lightning is off.
- `layerIds()` / `toggleLayer(id, on)`: through `input[data-layer-id]` only. A layer button in the card toggles the layer and closes the card.

The cartridge never moves the camera.

## Evidence (local; Chromium only; maplibre served from M5's vendored npm bytes; the style host was stubbed empty)

- An overlay composition of V9.223 + this cartridge (`/tmp/vk/pilotnav/m4/smoke/`: build.py, serve.py, smoke.py, smoke2.py) at 390×844:
  - 0 page errors; 1 canvas; camera unmoved by `openCard`;
  - 0 controls under 44 px; no horizontal overflow;
  - the card sits above `#g203-native-dock` (screenshot card-390x844-chromium.png).
- Vicinity: `nearest.km` = direct `nearestSubstations` km = 0.07610114684959843.
- Lightning off: UNKNOWN, "lightning layer off".
- Lightning on with the pinned feed: READY, 0 flashes in the 24h window. The window is shown and the feed is from 27 Oct, so this is "searched and none", not zero coverage.
- `lightningContext` in the browser on the genuine Cleve Hill flash:
  - six substations at ≥132 kV, matching the node reference to 1 ULP (0.19364023805887795 vs …792, inside 1 mm);
  - the solar partitions were unreachable in the sandbox, so the result was PARTIAL with 8 issues, which is correct.
- Not run here: WebKit (the browser is not installed locally), the 844×390 / 1366 / 1920 viewports, and the "Screen nearest flash" button with real flashes in the window (the overlay has no period setter in its public API).

## Limits to keep in captions

- Optical flash ≠ ground strike.
- Straight-line only.
- The radius limits only the solar projects.
- Unknown-voltage substations are not eligible.
- Solar partitions are read from `pipelinenews@main`, as the lab does, so that one source is a moving ref. The substations come from the shell's own pinned copy.
