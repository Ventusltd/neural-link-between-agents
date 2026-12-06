<!-- CVAA:CONTINUITY:START -->
# CONTINUITY 2026-12-06 02:57Z (KEEPSAKE-08, ~15 min)
Start here, then CARRY/README.md. SHAs read back with gh at 02:57Z.
OWNER PRIORITY (new): find substations by postcode or town, in Pilot (AZIMUTH-47) AND the GridAtlas merge (GANTRY-91 team).
LIVE:
- cosmic main 51bebf8, live 82adfca (explore-code run 47597515136 green): https://ventusltd.github.io/cosmic/explore-code/ (pilot/, drone/)
- globalgrid2050.com: homepage 551a762, pin 0aca512, SDS labels renamed (owner)
- vedic- 1c95ee7. GridAtlas production V9.197, main f944f8d; Pilot+Nav V9.224 = PR #168 (dev only)
- last relay: see RELAY-LOG.md tail
COMMITS: CAPSTAN-41 Pilot; BOLOMETER-17 Kuiper (cosmic); GANTRY-91 gridatlas preview PR only; COORDINATOR else; neural: COORDINATOR; KEEPSAKE-08 relay+block; VELLUM-53 CARRY/.
RULES: radius 6378.137 km, one geodesy (PILOT.estate); vendor VERBATIM (drop `export` only); one MAP link builder (4600); lightning = risk screening, not surge/fault study; CERN-OHL-S keeps licence + Apache-2.0 grant "to the extent it holds the rights" (theme/LICENSE-MANIFEST.md, in 6684c23), never "Apache-only"; photon rule; unknown, never zero; mobile first 390 px/44 px; no religious terms in generated wording.
OWNER DECISIONS OPEN: 2 licence signatory; 3 engine README/essay drafts; 4 DNS code.globalgrid2050.com; 5 Pilot+Nav promotion; 6 LiDAR R2 after PoC; 7 release gate; 8 one lightning stale threshold.
IN FLIGHT (briefs in CARRY/):
- CAPSTAN-41, AZIMUTH-47, MARQUEE-53, UMBRA-63, NOCTILUCENT-27: PILOT-200-BRIEF
- BOLOMETER-17, TACHYON-29: KUIPER4-CONTRACT
- TRIGPOINT-62: LIDAR-VERDICT
- GANTRY-91, YAWRATE-29, HOMING-46, ISOKERAUNIC-24: PILOTNAV-BRIEF/PLAN
- ChatGPT advisor: ../CHATGPT-ADVISOR-ROUND-2.md
- cvaa: 10 multi-agent vaccines 202612060144..153 (CORBEL-29); 6 fire on SESSIONS
- Oversight: VELLUM-53 (CARRY archivist), PALIMPSEST-16 (neural reader), MANOMETER-36 (tests), PARALLAX-77 (audit), SEMAPHORE-81 (queue), CORBEL-29 (homepage decisions)
<!-- CVAA:CONTINUITY:END -->

## 1. Why this file exists

The owner asked for protection against context loss. The coordinator's digest, at 21:30Z, records these risks:
- many facts live only in /tmp;
- compaction of the chat context loses detail;
- agent code names are the only keys that link records across files.

This file follows CVAA's own memory doctrine, from cvaa 202608301321-gridatlas-amnesia-vaccine.txt: "Memory lives in files a machine checks, never in a person or a model". It does two things:
- It puts the state a cold reader needs into the first 2,048 bytes. This copies the README marker-block rule in cvaa vaccines/202609250037-gpu-reuse-before-new-infrastructure.md.
- It keeps the full ledger below that block.

Everything here was read from git, from GitHub Actions or from files on disk between 21:30Z and 21:40Z. Anything that could not be read is marked UNVERIFIED.

## 2. Live and pinned state (ledger)

| surface | identity | evidence | note |
|---|---|---|---|
| Explore Code (cosmic) | main a3b0a06e0cc4348a1965c9785bd2065dc8064622 | explore-code run 47571559265 queued at 21:30Z; 75b7615 run 47570654664 in progress; 66c5910 run 47569676760 success; 36b7d03 run 47567354980 success | a3b0a06 = PILOT.estate shared geodesy, engine voltagesKv, screening captions, SPLICE-73 header fixes, CI chess. Live content at a3b0a06 is UNVERIFIED until a run succeeds and the page is read back (cvaa observed-before-asserted) |
| cosmic ci-chess | a3b0a06 | run 47571559273 success | advisory workflow, continue-on-error |
| Drone View / Pilot | https://ventusltd.github.io/cosmic/explore-code/pilot/index.html (alias /explore-code/drone/) | cosmic theme/pilot*.js | ChatGPT round-1 findings: radius fixed in 66c5910; error vs empty fixed in 66c5910; geodesy, voltage and clipping fixed in a3b0a06. All of these still need advisor round-2 verification |
| Kuiper (per repo + galaxy) | cosmic 75b7615 | BOLOMETER-17 ACK 21:20Z | K2 nav, K3 overlays, K4 galaxy. The galaxy edits after 21:19Z are uncommitted |
| globalgrid2050.com | homepage 003136b82c605cc7db13a0ff4c4a0e35d3b64932, globalgrid2050 32ae2ded87b626ab573efa6887547f2128c55304 | restore point homepage_v176 (run 47569379938), Pages deploy 47569885500 success, live ?v=32ae2de checked by LINTEL-62 | Section 01 "Grid Explorer" (Drone View + See Through); section 13 Kuiper universes |
| VEDIC dictionary | vedic- 1c95ee78c2dd3f1f72c0fd5a5f6e247aaf1624e0 | owner approval receipt: neural issue #87 comment 7442136389 | GG2050-VEDIC-000103..000106, STATIC_SOURCE_REVIEW only. No runtime fixtures yet |
| GridAtlas | main f944f8dc (V9.216 development preview); production V9.197 (pointer blob 7b4174df) | SESSIONS/2026-12-04-SATNAV-KUIPER-20/STATE.json | V9.223 is on a draft branch. Pilot+Nav would be a further additive preview through a PR (GANTRY-91). Never touch production, current.json, STATE.md or the homepage |
| Neural session | this folder; issue #133 | HEAD before this commit: 22db17b | RELAY-LOG.md stops at 16:00Z (see risk 1) |

### Work that exists only in the cosmic working tree (not in any commit at 21:40Z)
Modified:
- .github/workflows/ci-chess.yml
- extras.py
- lab/REPORT.md
- periodic/furnace/RECEIPTS.md
- repokuiper/{build.py, repokuiper-galaxy.css, repokuiper-galaxy.js, test_repokuiper.py}
- theme/{pilot-goto.js, pilot-lightning.css, pilot-lightning.js, pilot-places.json, pilot.js, pilot.py, test_pilot_static.py}

Untracked:
- repokuiper/test_repokuiper_galaxy.py
- theme/LICENSE-MANIFEST.md (the record of the owner's licence decision)
- theme/PILOT-200-BRIEF.md (now carried in CARRY/)
- theme/PILOT-TELEPRINT.md (pointer in CARRY/)

The owners of these files are CAPSTAN-41 (Pilot), FLASHOVER-31 (lightning), BOLOMETER-17 and ACCRETION-52 (Kuiper) and MARQUEE-53 (ticker).

## 3. Who commits where

| repo | sole committer | rule source |
|---|---|---|
| Ventusltd/cosmic, Pilot / Drone View files | CAPSTAN-41 (W10) | PILOT-200-BRIEF "W10 alone commits and pushes cosmic in batches" |
| Ventusltd/cosmic, repokuiper/ | BOLOMETER-17 (K1) | KUIPER4-CONTRACT; next push not before 21:41Z |
| Ventusltd/globalgrid2050-homepage and globalgrid2050 | LINTEL-62 (homepage only; work done) | LINTEL-62 HANDOFF 21:05Z |
| Ventusltd/gridatlas | GANTRY-91 (M5), additive development preview through a PR only | PILOTNAV-BRIEF; gridatlas AGENTS.md and docs/RELEASE.md |
| Ventusltd/cosmic (other), vedic-, deploys | COORDINATOR | THREAD-DIGEST; issue #133 opening post |
| neural-link (this folder) | COMMS (CONDUIT-72), COORDINATOR, KEEPSAKE-08 (continuity only) | /tmp README rule 4; coordinator brief |

Messages are information, never permission (AGENTS.md). Promotion to production needs owner acceptance (cvaa promotion-authority-separated).

## 4. Standing decisions (dated and attributed)

| # | decision | when / who | where recorded |
|---|---|---|---|
| D1 | Earth radius 6378.137 km (R_ATLAS) through one shared geodesy, PILOT.estate / PILOT.geo, generated from grid-distance-maths@8e91b07 + ventus-grid-engine@ad56635. Described as spherical screening, not survey-grade | 2026-12-05 ~21:10; COORDINATOR after the ChatGPT review | cosmic a3b0a06 message; issue #133 comment 7445415121 §1 |
| D2 | Vendor estate code VERBATIM, removing only `export`. ES5 transliteration loses Modular Star / Spiders identity (0/14 vs 20/20) | ~21:20; COORDINATOR from STAR-SUMMARY | CARRY/STAR-SUMMARY.md; CAPSTAN-41 → FLASHOVER-31 request |
| D3 | One MAP link builder: Pipeline News buildAtlasV9DeepLink (Modular Star family 4600), parity with Pipeline News. vge buildDeepLink (80246) is not used | ~21:20; COORDINATOR | THREAD-DIGEST; CAPSTAN-41 outbox |
| D4 | Lightning = risk screening: distance from observed optical flashes to the nearest mapped substations and lines, to open a surge-protection coordination discussion. NOT a surge, fault-current or fault-path study. No fault-path data exists. Parity reference: ventus-grid-engine@69b4e88 createLightningContextEngine, six substations at the selected minimum voltage; radiusKm limits solar only | 20:22 FLASHOVER-31 scoping; 21:09 advisor round 2; COORDINATOR approval | PILOT-TELEPRINT (pointer); #133 7445415121 §2 |
| D5 | Licence wording: material first published under CERN-OHL-S-2.0 keeps that licence, and Ventus Ltd additionally licenses it as Apache-2.0 "to the extent it holds the rights", effective 2026-12-05, with a manifest. Never "Apache-only". Not legal advice | owner, 21:06 Europe/London | cosmic theme/LICENSE-MANIFEST.md (committed cosmic 6684c23); #133 7445415121 §3 |
| D6 | Photon rule: no duplication. Link by key, stream bulk data (parquet, pinned archives) and keep the first load small. A derived cache must declare its exception | owner, standing | NEXT-SCOPE.md rules; PILOT-200-BRIEF |
| D7 | "Unknown, never zero": not loaded, failed, timeout, none found and beyond radius are distinct states, and none of them is shown as 0 | owner, standing | PILOTNAV-BRIEF; GIT-PATTERNS-SUMMARY #7 |
| D8 | Mobile first: 390x844 primary, 44 px taps, no sideways scroll, reduced motion respected | owner, standing | PILOT-200-BRIEF |
| D9 | No religious terms in generated wording. VEDIC is the project's dictionary name only | owner, standing | NEXT-SCOPE.md; verify/vaccines.py V2 |
| D10 | Kuiper K1 privacy check is never weakened | owner, standing | NEXT-SCOPE.md |
| D11 | LiDAR: GO on step 0 (AWS terrain z14-15) and a one-square proof of concept, TR06 Faversham/Cleve Hill, as a z16 block grid (~382 m). NO-GO on national point clouds, live WCS and 25 m patches | owner approval, evening | CARRY/LIDAR-VERDICT.md |
| D12 | The "Solar Design Studio" section is renamed "Grid Explorer" (Drone View + See Through). No separate solar sections; 3D CAD is paused | owner, 20:17 | PILOT-200-BRIEF; homepage 6b08ce1 |
| D13 | Pages Source = GitHub Actions (after the 17:29Z Jekyll overwrite outage) | owner, ~17:30 | THREAD-DIGEST |

## 5. Open owner decisions

1. Homepage: rename the remaining "Solar Design Studio" sub-heading and ticker? (LINTEL-62 left them.) Promote Drone View to operative, or re-parent See Through? LINTEL-62 did not reuse those parts of the CAPSTAN-41 draft.
2. Licence grant (D5): identify the legal rights holder, the signatory and the effective date, as the advisor proposed. Commit LICENSE-MANIFEST.md.
3. Approve or edit the six core engine "What this is" drafts and the essay drafts. Then decide the README edits in the engine repos (LONG-TERM #2, #11).
4. DNS CNAME for code.globalgrid2050.com (LONG-TERM #1).
5. GridAtlas Pilot+Nav preview: acceptance or promotion is owner-only.
6. LiDAR beyond TR06: R2 hosting (~$1.70 a month for England as height tiles, UNVERIFIED) once the pass criteria are met.
7. Adopt the advisor's minimal release gate (CARRY/CI-ADVICE.md)?
8. Pick one lightning staleness threshold (3 h, 4 h or 6 h are in use).

## 6. In-flight agents at 21:40Z

| code name | job | brief (durable) | hand-back expected |
|---|---|---|---|
| CAPSTAN-41 | Pilot W10 integrator, sole Pilot committer | CARRY/PILOT-200-BRIEF.md, ../PILOT-200-PLAN.md | next cosmic batch, including LICENSE-MANIFEST and the teleprint |
| FLASHOVER-31 | lightning rework: vendor createLightningContextEngine@69b4e88 verbatim, parity test | CARRY/PILOT-200-BRIEF.md + CAPSTAN-41 request (CARRY/OUTBOX-SNAPSHOT/CAPSTAN-41.md) | HANDOFF to CAPSTAN-41 |
| MARQUEE-53 | Pilot ticker (Pipeline News feeds), no commits | CARRY/PILOT-200-BRIEF.md (module contract) | HANDOFF to CAPSTAN-41 |
| BOLOMETER-17 / ACCRETION-52 | Kuiper K1 integrator / K4 galaxy | CARRY/KUIPER4-CONTRACT.md | K1 push after 21:41Z |
| TRIGPOINT-62 | LiDAR TR06 Actions workflow + pilot-lidar.js, no commits | CARRY/LIDAR-VERDICT.md | HANDOFF to CAPSTAN-41. Its staging folder did not exist at 21:40Z |
| GANTRY-91 (M5) | Pilot+Nav QA, integrator, gridatlas preview committer | CARRY/PILOTNAV-BRIEF.md | gridatlas PR + #133 |
| YAWRATE-29 (M3), HOMING-46 (M2), ISOKERAUNIC-24 (M4) | Pilot+Nav port pieces | CARRY/PILOTNAV-BRIEF.md | outbox → GANTRY-91 |
| M1 (unregistered) | Pilot+Nav scope, plan and contract (/tmp/vk/pilotnav/PLAN.md) | CARRY/PILOTNAV-BRIEF.md | PLAN.md did not exist at 21:40Z |
| ChatGPT advisor | round 2 once fixes land | ../CHATGPT-ADVISOR-ROUND-2.md | #133 comment |

Done today with hand-backs in CARRY/OUTBOX-SNAPSHOT or on #133: the reuse hunters (MAGPIE-74, TROWEL-63, TRAVERSE-52, GIMBAL-63, SOUNDING-84), STAR passes 1-5, STRATUM-28, LiDAR 1-5, SPLICE-73, TICKERTAPE-19, GAUNTLET-17, LINTEL-62, W01-W09, K2 and K3. The full roster is in ROSTER.md (refreshed in this commit).

## 7. Top context-loss risks (ranked)

1. **The relay stopped at 16:00Z.** RELAY-LOG.md and #133 have no agent traffic after 16:00Z: 36 outbox files and about 66 KB of hand-backs existed only in /tmp. This commit puts a snapshot in CARRY/OUTBOX-SNAPSHOT/, KEEPSAKE-08 resumed relaying at 21:38Z (#133 comment 7445855883, 63 messages; 10 withheld by the relay screen, listed in the session-local withheld.md). CARRY copies keep original wording except the owner first name (coordinator ruling: kuiper-belt is public, "Vedic" allowed).
2. **Owner decisions live in uncommitted files or in chat.** The licence decision (D5, 21:06) is recorded only in an UNTRACKED cosmic file. The LiDAR and lightning approvals are recorded only in chat and in the digest. This file is now their dated record; the owner's own words should still be quoted on #133.
3. **The cosmic working tree holds about 19 changed files from 5 agents.** They are unpushed, and some are untracked (teleprint, licence manifest, galaxy test). If the session ends, they are gone.
4. **Briefs and contracts were in /tmp.** These were the PILOTNAV-BRIEF, the window.PILOT and window.KUIPER contracts and the LiDAR verdict, and in-flight agents build against them. They are now carried, but later edits to the /tmp originals will drift unless they are re-carried.
5. **"Live" is asserted from a commit or a green run, not from a runtime read-back.** The advisor flagged this twice. a3b0a06 was not deployed at 21:40Z.

Next tier:
- Pilot+Nav M1 is unregistered and its PLAN.md was missing.
- TRIGPOINT-62's staging folder was missing.
- The gridatlas draft-branch identity (V9.223) is recorded only in digest prose.

## 8. Vaccines for multi-agent work (proposed; each one is derived from a cvaa rule)

Each vaccine is written in cvaa's form: Disease, Symptom, Antibody (checkable), Dose. They are proposals. Filing one means `vaccines/<now>-<slug>.md` plus `node inoculate.mjs --lock` in Ventusltd/cvaa, and only the cvaa owner can do that.

| # | vaccine | disease → antibody | derives from (cvaa) | dose |
|---|---|---|---|---|
| V1 | brief-in-repo-before-spawn | Agents start from a /tmp brief that vanishes, so successors cannot see their mandate. → Every agent's roster line names a brief path that exists in a repo at a commit before the agent's registration time. | memory-store-complete (a store with holes still answers); context-diet (a brief names files, it does not inline them) | every spawn |
| V2 | handback-has-two-anchors | A hand-back sits in a local outbox that nobody relays (the 16:00Z stall). → Every outbox message has a matching #133 comment id and a RELAY-LOG line within N relay rounds; otherwise the relay is reported as stale, never as clean. | neural-link-post-reads-the-file (a post must carry the file); observed-before-asserted | every relay round |
| V3 | decision-is-a-dated-signed-record | An owner decision exists only in chat or in an untracked file. → Every D-row in a CONTINUITY file has a timestamp, a decider and a committed path or comment id; an "UNTRACKED" path fails. | on-ledger-commits (work without a scope file breaks the ledger); promotion-authority-separated (a named principal) | every commit to SESSIONS |
| V4 | continuity-first-2048 | A cold reader cannot find the live state, the committers and the rules without reading everything. → CONTINUITY.md has a marker block that closes within its first 2,048 UTF-8 bytes and names live SHAs, committers, rules, open decisions and in-flight briefs. | gpu-reuse-before-new-infrastructure (README marker block within 2,048 bytes); context-diet | every commit to SESSIONS |
| V5 | one-committer-per-tree | Two agents push the same repo or folder with different intentions. → The roster's "owns" scopes for commit rights do not overlap; each repo or folder has exactly one committer at a time. | one-active-scope | every spawn |
| V6 | no-tmp-as-evidence | Durable records cite /tmp paths as evidence. → In committed SESSIONS files, a /tmp path must sit beside a repo@commit, a sha256 or a "session-local" label. | kuiper-belt-record-paths-not-prose (literal, checkable references); derived-state-not-authored | every commit to SESSIONS |
| V7 | working-tree-is-not-memory | A session ends with unpushed, untracked work in project clones. → Before any hand-back the integrator lists `git status --short` per clone in its outbox, and the continuity record carries that list. | memory-store-complete; rollback-exists | every hand-back |
| V8 | grid-first-for-agents | Critical-path work waits on optional enrichment, as with a feature agent blocking a correctness fix. → Advisor or review findings on correctness (radius, unknown vs zero) are fixed before new modules ship, and the plan records the order. | grid-first-critical-path (draw essential geometry first, enrich asynchronously; never invent results) | every plan |
| V9 | live-means-read-back | "Live" or "fixed" is claimed from a commit or a green run. → A live claim carries the run id, the URL with ?v=<sha> and an observed identity. | observed-before-asserted | every deploy |
| V10 | unknown-never-zero-in-records | Records show a missing measurement as 0 or as "none". → Every count in a continuity or relay record is a number with a source, or the word UNVERIFIED. | dead-ends-explained (say what is unknown); grid-first-critical-path (no authoritative empty result) | every commit to SESSIONS |

## 9. How to resume cold

1. Read the marker block above, then CARRY/README.md.
2. Run `git -C <clone> status --short` in cosmic, gridatlas and the homepage clones. Compare the result with §2: anything listed there and now missing was lost.
3. Run `gh api 'repos/Ventusltd/neural-link-between-agents/issues/133/comments?per_page=100' --paginate`. Compare it with RELAY-LOG.md and CARRY/OUTBOX-SNAPSHOT/.
4. Before claiming anything is live, re-read the Actions runs and the live URLs (V9).

Signed: KEEPSAKE-08 (continuity guardian), 2026-12-05. No project repository was edited.
