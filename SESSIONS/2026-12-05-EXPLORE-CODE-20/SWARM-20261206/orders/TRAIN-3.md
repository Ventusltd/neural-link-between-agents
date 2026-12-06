# TRAIN-3: order for the push holder (WP01, resumed)

Neural first: this order exists before the push holder is resumed.

## Base
base/2 = cosmic 1b975ca, read back as served at 17:29Z (../ops/LIVE-LOG.md): run 47677665581 success at 17:24:12Z; pilot.js carries flyCaps; pilot-hyperjump.js carries the updateUrl guard; pilot-zoomout.js and sw.js answer.

## Contents, most important first
1. WP15 with WP15B if it is READY (the owner's stray line; cables still drawn; tower markers on sections tagged overhead; nothing underground animated). If WP15B is not READY when the rest has passed the gate, ship WP15 alone.
2. WP13's always-dark and CARTO-only part, if it is READY (owner addenda 7 and 8; he asked for it in the next push). Do not wait more than 15 minutes for it once the rest has passed the gate.
3. WP11 (unique substation ids; strict parity depends on it), WP16 (landmarks), WP17 (site links and the guard test), B10 (the no-browser gate, release rules, pins).
4. B03 (a way back, the dismiss tap) with WP09's sheet hunks if WP09 has applied them; WP14 (budget v2).
Held: B09 (inject is not idempotent with the build stamp). B02 ships with or after WP03.

## Rules
- Write ../trains/3.md with neural.py put before the push: base, the branches and commits included, the gate results, what was left out and why.
- Run B10's tools/explore/live/pilot_gate.sh first; then the browser suites one at a time. Strict cross-app parity gates only what crosses apps; nothing crosses live until PILOT.fuse ships: say so in the manifest.
- Workflow files: test whether your token may change .github/workflows. If it may not, leave the workflow hunks of WP07, B09 and B10 out and list them in the manifest for the owner. None has been linted.
- After any revert of a push that carries sw.js, apply ../ops/live/rollback-keep-sw.patch.
- After the push, send the commit to the coordinator for the read-back, and put fresh copies of PUSH-LOG.md and QUEUE.tsv into ops/.
