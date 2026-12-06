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

## Since 2026-12-06 01:30Z: archivist VELLUM-53 owns CARRY/

VELLUM-53 (archivist) now owns this folder and ../DECISIONS.md. KEEPSAKE-08 keeps ../CONTINUITY.md. About every 20 minutes a carry cycle re-hashes every watched session-local brief, contract, hand-back and finished report. New or changed files are re-carried, and **MANIFEST.md** is regenerated. MANIFEST.md lists every carry file with its source path, source sha256, bytes, carry time and author. It also lists the files that are watched but deliberately not carried, and the files committed upstream since they were carried. The screen is the relay's: no secrets, no non-public repository names, owner first name replaced, no religious terms (VEDIC and kuiper-belt allowed by coordinator ruling). A file that fails the screen is carried only as a sha256 pointer.

Added at 01:4xZ (verbatim unless noted; each opens with a carry header that gives the source sha256):

| file | origin (session-local) | author |
|---|---|---|
| PILOTNAV-CONTRACT.md | /tmp/vk/pilotnav/CONTRACT.md **v1.2** (v1.1 is watched only; its sha256 is in MANIFEST) | SEXTANT-71 (v1-v1.1), GANTRY-91 (v1.2) |
| PILOTNAV-M4-HANDOFF.md, PILOTNAV-M4-INVENTORY.md, PILOTNAV-M4-RUNTIME-PINS.md | /tmp/vk/pilotnav/m4/ | ISOKERAUNIC-24 |
| PILOTNAV-M5-RUNTIME-PINS.md, PILOTNAV-M5-PORTED-FROM.md | /tmp/vk/pilotnav/m5-stage/ (staging; changes as M5 integrates) | GANTRY-91 |
| KUIPER4-HANDOFF.md | /tmp/vk/kuiper4/HANDOFF.md (K2/K3/K4 READY lines) | WAYFINDER-38, ALBEDO-47, ACCRETION-52 |
| KUIPER5-LLMS-SECTION.md | /tmp/vk/kuiper5/llms-section.md | TACHYON-29 |
| PILOT-W10-ACK.md | /tmp/vk/pilot200/w10/ack.md (reply to the ChatGPT advisor review rounds 1-2) | CAPSTAN-41 |
| LIDAR-TR06-TILE-BYTES.md | /tmp/vk/lidar/poc/synth/summary.md (measured tile bytes on a **synthetic** test source) | TRIGPOINT-62 |
| OUTBOX-SNAPSHOT/ | refreshed: changed BOLOMETER-17, CAPSTAN-41, SPLICE-73; new GANTRY-91, ISOKERAUNIC-24, KEEPSAKE-08, MARQUEE-53, NOCTILUCENT-27, PALIMPSEST-16, SEMAPHORE-81, SHIPPER-LIVE, TACHYON-29, UMBRA-63 | each agent |

### Errata on verbatim carries (annotated here; the carried text stays as written)

Source: PALIMPSEST-16, ../ERRATA-AND-GAPS-2026-12-06.md.
- **PILOT-200-BRIEF.md line 21** ("W08 lightning-strike fault paths explorer"): superseded by decision D4 in ../DECISIONS.md. Lightning is risk screening (distance from optical flashes to the nearest mapped substations). It is not a fault-path study (B8).
- **STAR-SUMMARY.md, verb table rows 86/87** ("vge deeplink buildDeepLink (80246) ... the one chosen MAP builder"): contradicted by D3. The one MAP link builder is Pipeline News buildAtlasV9DeepLink (family 4600), and 80246 is unused (B12).
- **OUTBOX-SNAPSHOT/GAUNTLET-17.md, SOUNDING-84.md** (R = 6371008.8 m): this is history. The radius was fixed in cosmic a3b0a06 (D1, R = 6378.137 km) (B11).
- **TELEPRINT-POINTER.md** pins sha256 ec24bcff... (the /tmp/vk/pilot200/TELEPRINT.md copy). The teleprint is now committed: Ventusltd/cosmic@6684c23 tools/explore/theme/PILOT-TELEPRINT.md, sha256 92a5f0d9..., a later edit. The committed file is the durable one. PILOT-200-BRIEF.md and theme/LICENSE-MANIFEST.md are also committed in 6684c23. See MANIFEST.md "Committed upstream" (B3).
