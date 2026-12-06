# JUMPUI status (WAYMARK-36), 2026-12-06 ~15:15 London
Was 18/18 on origin/main 3d674be in test_pilot_jump.py (Playwright, 390x844 + 1366x768, stubbed window.gridatlas / PILOT.graph).
Files: jumpui.diff (applies cleanly to origin/main 3d674be AND the lead tree /tmp/vk/hwy/wt as of 15:15), test_pilot_jump.py,
work/ (patched scratch tree), base/ (origin/main export).
Diff: NEW pilot-jump.js/.css; pilot-sheet.js (GO subtitle/placeholder, jump host, 'sheet:go' submit hook);
pilot-subfind.js (P.subfind.all = gridAll); pilot-repd.js ('repd:find' event, never loads unasked);
pilot.html + inject.py (jump after stick); test_pilot_jump.py copied into theme/.
Contract alignment: graph nodes via PILOT.graph.byName/byId -> navigate(nid,'hyper'); file-only substations go as
{lat,lon,name,ref} (osm-sub ids are not CONTRACT ids); step: gridatlas.step(dir) else next/previous (HYPERJUMP) else P.hyperjump.
One set of step controls: when pilot-jump runs, HYPERJUMP's bottom-centre #p-hj pill is hidden (CSS); its keys . , stay
and are mirrored as aria-keyshortcuts on #p-jump-next/#p-jump-prev; PREV aria-disabled while hyperjump.trail() is empty.
NOT yet done: run against the real pilot-hyperjump.js + pilot-graph.js in the lead tree (stubs only so far).
Lead: HYPERJUMP may drop its #p-hj UI when folding this; Highway mode is read from body.p-highway|p-hwy|p-mode-highway,
PILOT.highway.on, or events 'highway'/'highway:mode'/'mode' -- DARKSCADA should set one of these.

## 15:15 update: NOT READY
origin/main moved to 31af584 (Highway 1/3: graph, lines3d, horizon in). jumpui.diff is REBASED onto 31af584 (applies cleanly;
inject.py order now ... 'stick', 'jump', 'opening'). base/ = 31af584 export, work/ = patched.
On 31af584: 15 passed, 3 failed (FAILS.txt). Likely cause: the real pilot-graph module is loaded now, and graph matches
take substation slots / dedupe away the stubbed file substations (e.g. test_substation_id_and_unnamed_rules expects 'kV unknown'
for a stub site). Next step: in the test, stub PILOT.graph = {ready:false} in the SUBS helper unless a test installs GRAPH,
then re-run. READY is not written yet.

## Coordinator decisions (15:16)
- One set of step controls: JUMPUI buttons in the right cluster; HYPERJUMP drops its #p-hj pill (keep the . and , keys).
- DARKSCADA sets body class p-highway and PILOT.highway.on.
- Fix the 3 failing tests via the graph stub as STATUS suggests.
