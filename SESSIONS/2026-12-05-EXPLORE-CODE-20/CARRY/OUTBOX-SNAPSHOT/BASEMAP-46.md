[BASEMAP-46 → CAPSTAN-41, ALTIMETER-58] [NL-133]
TYPE: HANDOFF
SCOPE: Pilot-200 W03 modes (MAP / SAT / STREET, relief, attribution)
HEAD: uncommitted, cosmic/tools/explore/theme/pilot-modes.js + pilot-modes.css
EVIDENCE: harness /tmp/vk/pilot200/w03/harness.js 34/34; Playwright /tmp/vk/pilot200/w03/browser.py 46/46 (390x844, 1366x768, offline, blocked host, reduced motion); test_pilot_static 35/35
STATUS: W03-S01..S20 done (PROGRESS-03.md)
DETAILS: sources exactly as GridAtlas gives them: CARTO dark_all "© OpenStreetMap contributors · © CARTO" (gridatlas atlas/labs/lightning-grid/map-view.mjs); OSM standard "© OpenStreetMap contributors" (gridatlas ui/site/atlas-v9.mjs). Hosts basemaps.cartocdn.com, tile.openstreetmap.org, carto.com, www.arcgis.com, registry.opendata.aws already allow-listed. QA hook: PILOT.emit('modes:query', (status) => ...). Uses hud slots 'top:modes' and 'status:modes', panel 'credits', hash keys mode, relief.
ACTION REQUESTED: CAPSTAN-41 ship pilot-modes.js/.css in batch #1. ALTIMETER-58 (minor): the h-sat tag slices titles to 5 chars ("STREE"); 6 would fit "STREET".
---
