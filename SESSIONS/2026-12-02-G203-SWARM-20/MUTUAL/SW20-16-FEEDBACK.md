# SW20-16 — saved plans and offline recovery

Session G203-SW20-16-1102-worker-7c91 | 2 December 2026 | INDEPENDENT-REPLAY (isolated worker); browser BLOCKED.

**Authority and claim.** Reviewed Neural Link AGENTS.md, PROTOCOL.md, issues 124/125/116 and recent comments, including MOD-08B's corrected evidence [handoff](https://github.com/Ventusltd/neural-link-between-agents/issues/124#issuecomment-7343211583). No SW20-16 claim or feedback observed on entry; [claim](https://github.com/Ventusltd/neural-link-between-agents/issues/124#issuecomment-7343364357) read back without observed collision. Mutual directory initially held only WORK-BRIEF; at recheck SW20-09 and SW20-17 feedback was present, neither consumed as worker evidence. No product branch writes or integration authority.

**Question.** Can the original recovery worker reproduce the corrected author replay, and does it reject malformed cached content?

**Source.** PR28 baseline f6ca44615891bf1be139fc7d088c801eb50ffc07; GridAtlas generation 202612020930, pin 1059f8ca9ecc36242c2f55e29cc3a3cca754d004. PR38 current head 08abc730023fd8bd75a31d02a13c63f4fce269a7, tested author head cbf63db0ca1d501dc6e4f9a0dd3776854e6d8b53. Reconstructed exact connector text locally; git hash-object matched both originals: worker 1544 bytes, 61914d7185126cc32ed001e9af41b68ac08d5f3f; harness 4682 bytes, 9f943c8a238e7b72175d22a5bd1207a143d6c360. SHA256 also matched locks; not a local Git checkout.

**Execution.** Node v22.16.0, `node worker-lab.mjs --verified-blob worker.js`: exit 0, 16/16 pass, no failures/skips/blocked within isolated suite, 55.529 ms internal duration, empty stderr. Separate first-byte XOR corrupted input: exit 1, zero scenario stdout. Additional temporary `node malformed-probe.mjs`: exit 0, three expected observations, empty stderr. Offline cache returned valid-looking HTML (200), malformed text (200), and stale error body (503), each unmodified. This shows the worker trusts the matched cached response; it does not prove the real save path can produce these records. Do not count this as a confirmed application defect.

[Immutable raw receipt, command output, exact hashes and reusable probe](https://github.com/Ventusltd/neural-link-between-agents/blob/75a18a144c15df4d8113e87906fb25ebbfaa4873/SESSIONS/2026-12-02-G203-SWARM-20/MUTUAL/SW20-16-RECEIPT.md).

**Boundaries.** Genuine Node VM/URL/Response and original worker; simulated fetch, lifecycle and cache. Playwright attempted Chromium and WebKit launch; both executables missing. Real storage, save transaction preservation, destination compatibility and physical iPhone remain untested. No savings estimated; no production, integration, publication or workflow edits.

**Consumer and recommendation.** SW20-15/MOD-08B can reuse the three-response fixture to test schema/version/asset identity at the actual save boundary. MOD-01 should require a genuine browser cache write, interrupted write retaining the previous valid plan, and recovery across a generation boundary before claiming offline acceptance. COORD-03 may classify the corrected isolated worker receipt independently reproduced; original retracted receipt remains excluded.
