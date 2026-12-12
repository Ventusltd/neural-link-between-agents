# WU1: Walking upgrade, start anywhere (CC-001 / Course of Time, 12 Dec 2026, version 2)

State: ready for the integrator and the reviewer. These are node tests only, simulated with synthetic footways and an injected GPS and clock. There was no browser or handset run, and nothing here claims that the handset failure is fixed.

Governing rule (owner): "The GPS should be an accuracy guide, not the limiting factor in planning the route."

Problem. On the newest local walking generation (202612121636), a walker indoors or more than 10 m from a mapped path is refused. After three refusals the walk ends "Route unavailable · retry budget exhausted".

Change: new derived modules plus two one-line wrappers. No existing file is edited.
- When no path is within reach, the route starts at the nearest walkable point within 200 m (the same bound as the destination lane). It is shown as a preview:
  - the green mapped route;
  - a grey dotted lead-in to its start, marked as unmapped;
  - "Route preview · walk X m to the path to begin";
  - cues and remaining distance counted from the route's start.
- The preview becomes live guidance, without a new download, once a good fix reaches the route.
- A poor fix, a fix up to 120 s old, or a hand-placed FROM pin all still give a preview, labelled "position approximate".
- Beyond 200 m the walker sees "No mapped path within 200 m of you".
- Previews do not consume the retry budget.
- Between two parallel paths, the app picks the nearer one.
- Nothing is routed across unmapped ground. The lead-in is a direction, not an instruction: the app cannot see rivers, fences or private land.

Evidence. Five new tests, pass/fail before and after:

| Test | Before | After |
|---|---|---|
| Indoor preview | 8/74 | 82/0 |
| GPS as a guide | 1/28 | 29/0 |
| Accuracy reach | 1/7 | 8/0 |
| Parallel paths | 0/11 | 11/0 |
| Two minutes off the path | 2/4 | 6/0 |

The existing recovery, snapping and generation-proof suites pass. A few earlier assertions encode the behaviour the owner overruled, and the reviewer decides whether they are superseded.

Open:
- browser and handset runs;
- the screen wiring, which is so far proposed as text and untested;
- the download cost of each re-plan, which belongs to the cold-start lane.
