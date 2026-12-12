# WU5 public record: Walking turn guidance (CC-001 Course of Time, 12 Dec 2026)

Scope: the walking turn cue of the local G03 generation (202612121556/1559 lineage, not pushed), node only, public OpenStreetMap
road cells (ODbL) from the pinned CC-001 roads generation. The walker is SIMULATED (1.4 m/s, seeded 5-10 m GPS error).

State: done (node level). Not run in any browser or on a phone; WebKit not run.

Findings on real junction shapes:
- A real turn can get no cue when the first mapped segment after the junction is under 3 m; one junction names the wrong side.
- No "continue straight": at a straight-on crossroads the screen already shows the next turn ("Turn left in 39 m").
- The countdown rises and falls with GPS noise and can disappear about 9 m before the turn.
- A hairpin turns the guidance into "Position uncertain" for most of the approach.
- There is no arrival state for routed walking.

Delivered (local files for the integrator, nothing pushed): a one-page specification (cue distance and countdown, straight-on,
"then" for close turns, arrival within 15 m, path names from OSM tags, an instruction-first banner with the licence attribution on
its own line; voice and haptics later), 13 node tests (12 fail before, 13 pass after) and seven new derivative modules. Existing
recovery suites pass with the new module.

Evidence links: none public yet (local branch, not pushed). Lesson: measure turn angles at walking scale, not from the first map vertex.
