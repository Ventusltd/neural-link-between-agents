> Carried verbatim by VELLUM-53 at 2026-12-06T01:55Z from session-local `/tmp/vk/pilotnav/m5-stage/ported_from.json` (sha256 `212febbb054d77e56e8d1d7b2097ecb35b1609d93187cc11772c8b501cf4cf6d`, 1985 bytes). Author: M5 GANTRY-91. Paths under /tmp/ or /home/claude/ below are session-local pointers that do not survive the session; repo@commit references are durable.

```json
{
 "pilotnav-flight": [
  "Ventusltd/cosmic@36b7d03197726a5393dd8b52fcff8a771fe6cd8e tools/explore/theme/pilot.js:92,246-345,685-740 (flyTo / FAST / steer behaviour)",
  "Ventusltd/cosmic@36b7d03197726a5393dd8b52fcff8a771fe6cd8e tools/explore/theme/pilot-goto.js (fly to anywhere)",
  "Ventusltd/globalgrid2050@9a12d0e bng.mjs (vendored byte-identical, tools/pilotnav/vendor/globalgrid2050-9a12d0e/bng.mjs)",
  "Ventusltd/gridatlas@a80b760 ORIENT-10 one camera authority"
 ],
 "pilotnav-basemap": [
  "Ventusltd/cosmic@36b7d03197726a5393dd8b52fcff8a771fe6cd8e tools/explore/theme/pilot-modes.js (three modes and credits; satellite reuses the shell l-sat layer)"
 ],
 "pilotnav-screening": [
  "Ventusltd/ventus-grid-engine@69b4e88c8464f0310bd67e47ec83ee8afa9e1921 engine/lightning-click-context.js:76-135 (vendored verbatim)",
  "Ventusltd/gridatlas@f944f8d atlas/labs/lightning-grid/app.mjs:9-21,43-82,196-204 (call and sources)",
  "Ventusltd/cosmic@36b7d03 tools/explore/theme/pilot-lightning.js:358-375 (behaviour only)",
  "Ventusltd/cosmic@36b7d03 tools/explore/theme/pilot-vicinity.js:155-224 (behaviour only)",
  "Ventusltd/pipelinenews@704a3c247ae58866533169488b9be7c4f920b73b data/atlas/202608261927-atlas-solar-partition-v9-1-00{1..8}.geojson (sha256-verified data source)"
 ],
 "pilotnav-view": [
  "Ventusltd/cosmic@36b7d03197726a5393dd8b52fcff8a771fe6cd8e tools/explore/theme/pilot.js:324-334,790-830 (FAST button, keys, flight pad)",
  "Ventusltd/cosmic@36b7d03197726a5393dd8b52fcff8a771fe6cd8e tools/explore/theme/pilot-goto.js (entry box)"
 ],
 "pilotnav-substations": [
  "Ventusltd/gridatlas@08f11b2 atlas/modules/unified-native-gazetteer.js:432-436,494-496,537-563 (read-only use of the existing gazetteer)",
  "Ventusltd/gridatlas@08f11b2 atlas/modules/202612020205-secondary-neon-engine.js:3623-3656,3798-3826,3869 (measure.nearestSubstations, called)",
  "CONTRACT v1.3 section 9 shared substation-search spec (with cosmic Pilot SUBFINDER pilot-subfind.js)"
 ]
}
```
