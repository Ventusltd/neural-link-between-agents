# CARRY: facts that lived only in /tmp or in chat (2026-12-05, KEEPSAKE-08)

Every file below was session-local before this commit. "Verbatim" files open with a one-line carry header that gives the source sha256. Summaries name the sha256 of their original.

| file | kind | origin (session-local) | author |
|---|---|---|---|
| PILOT-200-BRIEF.md | verbatim | cosmic working tree theme/PILOT-200-BRIEF.md (untracked) | COORDINATOR (owner brief 20:17) |
| PILOTNAV-BRIEF.md | verbatim | /tmp/vk/pilotnav/BRIEF.md | COORDINATOR (owner brief 21:26) |
| PILOTNAV-PLAN.md | verbatim | /tmp/vk/pilotnav/PLAN.md (Pilot+Nav M1 plan) | Pilot+Nav M1 |
| PILOT-CONTRACT.md | verbatim | /tmp/vk/pilot200/CONTRACT.md (window.PILOT API) | ALTIMETER-58 |
| KUIPER4-CONTRACT.md | verbatim | /tmp/vk/kuiper4/CONTRACT.md v1.1 (window.KUIPER API) | BOLOMETER-17 |
| LIDAR-VERDICT.md | verbatim | /tmp/vk/lidar/VERDICT.md | PLUMBLINE-58 |
| STAR-SUMMARY.md | verbatim | /tmp/vk/reuse/STAR-SUMMARY.md | FULGURITE-35 |
| REUSE-SUMMARY.md | summary + status | /tmp/vk/reuse/REUSE.md | MAGPIE-74 |
| GIT-PATTERNS-SUMMARY.md | summary | /tmp/vk/reuse/GIT-PATTERNS.md | STRATUM-28 |
| STITCH-SUMMARY.md | summary + status | /tmp/vk/pilot200/STITCH.md | SPLICE-73 |
| CI-ADVICE.md | summary | /tmp/vk/ci/*.md | GAUNTLET-17 |
| TELEPRINT-POINTER.md | pointer + sha256 | cosmic working tree theme/PILOT-TELEPRINT.md (untracked) | TICKERTAPE-19 |
| OUTBOX-SNAPSHOT/*.md | verbatim | /tmp/vk/neural/outbox/<CODE>.md changed after the last relay (16:00Z) | each agent |

What was not carried:
- The per-workstream PLAN-NN and PROGRESS-NN files. The merged plan is ../PILOT-200-PLAN.md.
- SEARCH-1..4 and STAR-1..5. They are superseded by STAR-SUMMARY and REUSE-SUMMARY.
- LiDAR REPORT-1..4. They are synthesised in LIDAR-VERDICT.
- The WWVD player RECOMMENDATIONS. They were relayed on #133 before 16:00Z.
- Binaries, screenshots, parquet and JSON datasets (photon rule: link, do not copy).
- Anything machine-local presented as durable.
