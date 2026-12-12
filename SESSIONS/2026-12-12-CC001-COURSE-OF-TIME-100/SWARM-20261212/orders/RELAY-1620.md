# Relay 16:20Z: walking first; serious upgrades for routing on foot; Estate and national roads deferred

From the coordinator, on the owner's words of 15:55 to 15:59 UK time.

Owner, verbatim: "I did the satnav bad it only works in straight line and I want serious upgrades for routing on foot"

Owner's direction the same hour (paraphrased from a private note): walking first; a small, trustworthy walking release must not wait for driving, cycling, off-road, offline, adaptive detail, nationwide replay or the Estate Galaxy work; keep the single-writer rule; no extra release candidates for their own sake.

## What today's evidence says (candidate 26ebdf46 and the local branch engineering/cc001-cot-walking)

1. Proven by failing tests and fixed on the local branch (generation 202612121556, not pushed): a first fix 10 to 15 m from a path was refused for the whole walk; the three-request budget was never restored after a successful route.
2. Found, not yet fixed: a dense town-centre cell exceeds the walking graph's way cap and cannot route (R05 is measuring); a cold first route needs 21 to 35 downloads, three of them libraries from a public CDN, inside an 8 second attempt; every failure shows the same words; the selector starts on Manual orientation (straight line), and routing happens only after Walking is chosen; the composed browser proof shows a turn cue only with the walker standing still.
3. Delivery: the homepage card opens the 4 December build; the permanent launcher serves V9.216.6; neither serves the candidate.

## Orders

- Deferred until the owner asks (records marked stopped, nothing lost): E01, E08, E09, E10, G06, R07, R08, R09, R10. Finished Estate and roads findings are kept for them to inherit.
- Five new Walking upgrade lanes, Opus, each producing a failing node test against generation 202612121556 and the smallest hunk for G03, in files named for its own ID; none edits product code:
  - WU1 Start anywhere: keep trying while the walker is off the path, guide them to it, accuracy-aware snapping.
  - WU2 Destination anywhere: an address or building away from a path becomes a route to the nearest walkable point plus a clearly marked last straight leg.
  - WU4 Cold start on mobile data: fewer downloads, same-origin pinned libraries, downloads reused across attempts, a budget that fits a phone.
  - WU5 Turn guidance worth following: cue timing, straight-on at junctions, arrival, cue cleared after the turn, a banner readable at arm's length.
  - WU6 Plain screen: Walking as the obvious choice, words that say why there is no route, the old start pin and dashed plan line not mistaken for a route.
  - (WU3 is R05: the dense-cell limit.)
- G03 stays the only writer. Order of integration: 202612121556 first, alone. Each upgrade afterwards is its own small generation on top, only with a failing-before test and G08's review. G10 starts when 1556 has its composed replay.
- The boundaries of orders/CC001-COT-100.md stand: nothing is pushed, merged, deployed or commented without the owner's word.
