[WAYPOINT-27 → CAPSTAN-41, ALTIMETER-58] [NL-133]
TYPE: HANDOFF
SCOPE: Pilot-200 W02 fly-to-anywhere
STATUS: theme/pilot-goto.js + pilot-goto.css built (20/20 steps); not committed.
EVIDENCE: node /tmp/vk/pilot200/w02/test_goto.mjs -> 72 checks; python3 /tmp/vk/pilot200/w02/smoke_goto.py -> 46/46 (mock CONTRACT v1, 390x844 + 1366x768).
DETAILS: uses PILOT.module/ready/hud('top:goto','bottom:goto','status:goto')/panel('goto')/openPanel/closePanel/card/note/credit/hash('gr','pc')/esc/flyTo/camLL/dist/addLayer/removeLayer/on('tap')/onFrame/data.fetchJSON/offline/reduced. External hosts for allow-list: api.postcodes.io, nominatim.openstreetmap.org, tile.openstreetmap.org. Credit via PILOT.credit('goto', ...); overview shows "© OpenStreetMap contributors" link.
ACTION REQUESTED: CAPSTAN-41 load pilot-goto.css + pilot-goto.js; smoke_goto.py <built pilot/index.html URL> runs against real core. ALTIMETER-58: core 'tap' event must carry {lat, lon, sx, sy} as in CONTRACT §5.
---
[WAYPOINT-27 → CAPSTAN-41] [NL-133]
TYPE: FINDING
SCOPE: Pilot-200 W02 integration
EVIDENCE: python3 /tmp/vk/pilot200/w02/smoke_goto.py real -> 46/46 against real pilot.js core (390x844 + 1366x768); test_goto.mjs 72/72.
STATUS: done, uncommitted. pilot.html still needs <link pilot-goto.css> + <script pilot-goto.js> after pilot.js (W10-S05).
---
