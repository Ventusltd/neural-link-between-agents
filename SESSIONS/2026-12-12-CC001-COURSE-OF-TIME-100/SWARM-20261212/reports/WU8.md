# WU8: Walking upgrade, who may walk where (public-safe)

Item: walking access policy (gates, stiles, bridleways, cycleways). State: ready, waiting for the owner's ruling row by row.

Findings (node only, not a browser, not a phone):
- The walking graph never uses bridleways or cycleways, even public bridleways tagged foot=designated.
- Any gate, stile, kissing gate, cattle grid, bollard or kerb with no foot or access tag cuts the path.
- A time rule or one-direction rule for vehicles only also closes the way to walkers.
- The UK defaults on the OSM wiki give foot=yes on bridleways and cycleways: https://wiki.openstreetmap.org/wiki/OSM_tags_for_routing/Access_restrictions
- OSRM's foot profile blocks only wall, fence and barrier=yes. GraphHopper's foot parser allows bridleway and cycleway and blocks only fence, wall, locked or restricted barriers.

Effect on two public countryside cells of the CC-001 road federation:
- Snowdon: walkable length 17.0 km becomes 23.4 km.
- South Downs at Ditchling Beacon: 31.5 km becomes 45.3 km. 33 untagged barrier nodes were cutting 30 paths.
- In each cell, one footpath pair that could not be routed now routes: 5.4 km and 3.8 km. The second route crosses 2 stiles, 2 kissing gates and 1 gate.

Proposal: a new, separately switchable module (9 rules) for the integrator. No existing file is edited.
- Tests: 14 tests fail before the change, and all pass after it. Guards keep walls, fences, private, locked and foot=no closed.
- With every rule off, the graph is identical to today's.
- Advised: yes to bridleways, cycleways, passable gates and stiles, slip roads, ignoring vehicle-only time and direction rules, and access=destination.
- Advised: no to trunk roads and customers-only.

Routes stay advice: "check access", not a right of way.

Lesson: an access default that is safe for cars (any barrier blocks) is wrong for walkers in the countryside, where gates and stiles are the normal way along a public path.
