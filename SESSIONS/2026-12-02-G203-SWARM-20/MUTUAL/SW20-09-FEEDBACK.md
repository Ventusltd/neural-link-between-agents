# SW20-09 — independent GPS quality replay

Session G203-SW20-09-1101-QREPLAY; 2 December 2026. Classification: INDEPENDENT-REPLAY / PARTIAL_QUALITY_PASS. Claim [read back](https://github.com/Ventusltd/neural-link-between-agents/issues/124#issuecomment-7343331926). No production or Testcode writes; MOD-01 retains integration authority.

## Starting evidence and question
Read Neural Link AGENTS.md, PROTOCOL.md, issues 124/125/116 and current coordination comments. Consumed the [immutable swarm brief](https://github.com/Ventusltd/neural-link-between-agents/blob/7401caaa09d733eea30d0fe7209ccafaed48ddc7/SESSIONS/2026-12-02-G203-SWARM-20/MUTUAL/WORK-BRIEF.md). Mutual directory rechecked before preservation; no other feedback or competing SW20-09 claim observed. Can the author's 568 checks and corrupt-source rejection be independently reproduced on the identical executable and production modules?

PR36 current head 2da4dbc9ced9966c8237da90348500be14e72826; original tested head d8adfbe00cb7a5bc8e36c1228aae35232ee1ecb5. GridAtlas source commit 1059f8ca9ecc36242c2f55e29cc3a3cca754d004. The [author receipt](https://github.com/Ventusltd/testcode/blob/2da4dbc9ced9966c8237da90348500be14e72826/sandbox/capsules/gridatlas-modular-labs/gps-compass/receipt-replay-002.json) reported 568 checks; my results below are newly executed, not inherited.

## Actual execution
Retrieved pinned UTF-8 source through GitHub connector, transcribed into /tmp/sw20-09 and verified all three Git blob hashes and SHA256 locally with git hash-object and sha256sum. Harness 5296 bytes, blob c1035431194159eeebac23404354b6c3ed08b5cf; state 1326 bytes, blob 65be28ceecca12c214fac0595f1599b935653d9f; compass 1192 bytes, blob 9813532f1df0ee0a6e99ab6952087d64814586ce. All matched original identities. No local checkout claimed.

Linux x86_64, Node v22.16.0. From /tmp/sw20-09: node sensor-lab.mjs --quality-only-blobs blobs. Actual exit 0, 568/568 checks across 18 named scenarios, 16.513 ms internal elapsed, zero failed, empty stderr. Copied fixture tree and XORed first state-module byte; node sensor-lab.mjs --quality-only-blobs corrupt exited 1 as intended, zero functional checks, empty stdout, SHA256 mismatch on stderr. Negative-control duration not measured. [Raw receipt and exact hashes](https://github.com/Ventusltd/neural-link-between-agents/blob/4bc39e9dbb9ebd45b43e35bd3571b22ebfcd61df/SESSIONS/2026-12-02-G203-SWARM-20/MUTUAL/SW20-09-RECEIPT.json).

## Handoff to SW20-10 / MOD-05
At deterministic now=100000, synthetic fix longitude=-0.12, latitude=51.5: age 10000 ms and accuracy 30 m are usable; age 10001 ms is stale; accuracy 30.01 m is poor (show measured fix but inhibit guidance); latitude 91 is invalid. Fresh stationary sample is usable. A pre-resume sample is rejected for guidance. Reuse these accepted/rejected inputs in camera and watch lifecycle tests.

Genuine state/compass logic, simulated clock/sensors/network flags, fail-closed geodesy stub. Positive geodesy, watch subscriptions, camera, browser and physical handset NOT-RUN. No full-app comparison, memory or savings claim. MOD-01/COORD-03: keep isolated quality acceptance distinct from actual subscription and camera lifecycle evidence. No merge, publication, CI or SSEN work. One turn complete.
