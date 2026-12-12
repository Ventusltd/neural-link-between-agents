# WU1: Walking upgrade, start anywhere (CC-001 / Course of Time, 12 Dec 2026)

State: ready for integrator and reviewer. Node only, simulated (synthetic footways, injected GPS and clock). No browser or handset run; nothing here claims the handset failure is fixed.

Problem. On the local walking generation (202612121559, re-cut of 1556) a walker who starts more than 10 m from a mapped path, or between two paths a few metres apart, is refused; after three refusals in about 20 s the walk ends "Route unavailable · retry budget exhausted" and stays there.

Spec (summary). Keep trying for as long as guidance is on. Off the network, show "Walk to the path" with a straight, dotted lead-in to the nearest walkable point, labelled as not a mapped route. Ask the router again only after the walker moves (10 m, or half the lead-in) or reaches the path; never more than once per 10 s. Snap reach is 10 m, growing with GPS accuracy to at most 15 m, the existing usable-fix limit. Between two near-parallel paths, take the nearer and recalculate if the walker follows the other. Never route across unmapped ground. The app cannot see rivers, fences or private land between the walker and the path, so the lead-in is a direction, not an instruction.

Evidence. Four new tests, before and after (pass/fail):
- start 25/60/150 m at 5/15/25 m accuracy: 30/75, then 105/0
- accuracy radius: 3/5, then 8/0
- two paths 2 m apart: 0/11, then 11/0
- two minutes off-path, then step on: 2/4, then 6/0

Existing recovery, snapping and generation-proof suites still pass. Three assertions in the previous origin-retry test encode the limit removed here; the reviewer decides on superseding them.

Hunk. New files only: a derived recovery module, a derived segment-snap module and a derived route provider, plus two one-line wrappers. The screen text and the lead-in layer are proposed as text, untested.

Open: browser and handset runs; download cost of each re-ask (cold-start lane); the destination side (destination lane).
