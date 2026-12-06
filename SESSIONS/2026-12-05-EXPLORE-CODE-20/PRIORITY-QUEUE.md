# PRIORITY QUEUE: Explore Code session, all open work (SEMAPHORE-81)

Refreshed 2026-12-06 01:34Z by SEMAPHORE-81 (prioritiser). Refresh cycle: every 20 min while SEMAPHORE-81 runs. Top 5 go to the coordinator whenever they change.
Sources read at 01:30Z: THREAD-DIGEST (session-local /tmp, 01:28 update), CONTINUITY.md (01:30Z block), LONG-TERM.md, NEXT-SCOPE.md, PILOT-200-PLAN.md, ChatGPT reviews on #133 (7445293296, 7445415121, 7446643201), all 84 session-local outbox files (latest 21:51Z), pilotnav PLAN.md (log 21:42Z), open Ventusltd/gridatlas issues and PRs, `git status` of the cosmic clone, cosmic commits and Actions runs.
Facts checked at 01:30Z: cosmic main 7af3900, explore-code run 47573579632 success. No gridatlas pilotnav branch or PR exists on GitHub. The cosmic working tree has 3 modified and 12 untracked files (ticker, dark, Kuiper speed), none committed. No pilot-subfind.* and no pilot-darkfx.* in the cosmic tree yet.

Owner priorities come first, in this order: (P1) awesome navigation to substations; (P2) substation search by postcode, town or name; (P3) mobile-first; (P4) keep the live links working.
Tiers: MUST-NOW = serves P1-P4 or blocks them; NEXT = after MUST-NOW, already scoped; LATER = backlog. OWNER = a decision only the owner can make.

## Ranked queue

| # | tier | item | stream | owner | evidence | reason |
|---|---|---|---|---|---|---|
| 1 | MUST-NOW | Pilot "Find substations" by postcode, town or name: ranked nearest list, filters, then fly, route or open in GridAtlas | Pilot | AZIMUTH-47, then CAPSTAN-41 to ship | ROSTER 01:28Z; THREAD-DIGEST 01:28; no pilot-subfind.* in cosmic tree at 01:30Z | P2 directly; the only agent on it started 01:28Z |
| 2 | MUST-NOW | GridAtlas-side substation search (postcode, town, name) in the Pilot+Nav preview, reusing the existing gazetteer: no new geocoder | Merge | HOMING-46 (M2), GANTRY-91 integrates | THREAD-DIGEST "GridAtlas side via M2"; gridatlas atlas/modules/unified-native-gazetteer.js already handles postcodes; PLAN 2.4 "place names go to the EXISTING gazetteer" | P2 on the product the owner uses; nothing in PLAN.md covers it yet |
| 3 | MUST-NOW | Search result or fly-to point becomes the one SatNav destination, then guidance to the substation (PLAN 1.4), with the flight under one camera lease (2.1, 2.2, 1.2) | Merge | HOMING-46 + YAWRATE-29 | pilotnav PLAN.md 1.4 TODO, 2.2 WIP, 1.2 TODO (log 21:42Z); m2/tools/pilotnav/nav-bridge.mjs exists | P1 core: search to arrival in one view |
| 4 | MUST-NOW | Keep live links working: read back explore-code (pilot/, drone/, kuiper/) at 7af3900 with ?v= and runtime checks, not just the green run; homepage pin 32ae2de links; GridAtlas production V9.197 untouched | Explore Code / homepage | COORDINATOR (read-back), CAPSTAN-41 | run 47573579632 success; CONTINUITY risk 5 and vaccine V9; advisor 7446643201 checked artifact of 812b3be only, 7af3900 "not yet verified" | P4; nothing verifies the live page after deploy |
| 5 | MUST-NOW | Pilot phone fixes: #credit tap target 20 px (gate blocker), FAST over the HUD-right buttons, joystick over the HUD top, card covers about 35% of the screen on load, tab row overflows at 390 px, labels overlap | Pilot | CAPSTAN-41 (with ALTIMETER-58) | CAPSTAN-41 outbox REQUEST + REVIEW; GAUNTLET-17 /tmp/vk/ci/UI-ADVICE.md top 3 (pilot.css:23, pilot.js:645, pilot.js:477) | P3; the 44 px gate blocks the next push. UNVERIFIED whether 7af3900 closed some of these |
| 6 | MUST-NOW | Commit or carry the cosmic working tree before it is lost: pilot-ticker.*, pilot-dark.*, Kuiper speed files (6 untracked), inject.py/pilot.html/pilot.css edits | Pilot / Kuiper | CAPSTAN-41 (Pilot), BOLOMETER-17 (Kuiper) | `git status --short` 01:30Z; MARQUEE-53 and UMBRA-63 HANDOFF (12 and 13 tests pass); TACHYON-29 REQUEST | Work that exists only in a working tree is lost if the session ends (CONTINUITY risk 3) |
| 7 | MUST-NOW | Merge preview build: M3 HANDOFF (flight, basemap, view), cut V9.224, local branch engineering/pilotnav-v9224, draft PR, exact-head CI gate (#167), WebKit from CI only | Merge | GANTRY-91 (M5), YAWRATE-29 (M3) | GANTRY-91 outbox (phase 0 PASS, contract v1.2, screening 16/16, solar pin fix); m3/HANDOFF.md not present at 01:30Z; no PR on GitHub | Gives the owner something to accept; holds P1 and P2 for GridAtlas |
| 8 | MUST-NOW | Combined-view phone test A14 (search, destination, guidance, fly, satellite, screening card, resume follow) at 390x844, with 44 px targets and no overlap | Merge | GANTRY-91 | PLAN.md A14 + 4.3 TODO | P1 + P3 acceptance for the merge |
| 9 | NEXT | Fix #165 stale "Return to start on" message (PLAN 1.1, A3) | Merge | HOMING-46 | A3 reproduced FAIL on V9.223 (M5-A3-v9223.log); m2 survey successor draft | Known failing test; small diff |
| 10 | NEXT | Advisor round-3 check of the round-1/2 fixes (radius units, error vs empty, one geodesy, clipping) at 7af3900 | Pilot | COORDINATOR asks ChatGPT advisor | 7445415121 lists all four NOT FIXED at 36b7d03; fixes claimed in 66c5910/a3b0a06/6684c23 | Fixes claimed but not independently verified |
| 11 | NEXT | Exact-artifact release gate plus a real-origin mobile WebKit check | Explore Code | CAPSTAN-41 / COORDINATOR; adoption is OWNER decision 7 | advisor 7446643201 recommendation; CARRY/CI-ADVICE.md | Advisor: "avoid adding more modes until those acceptance gaps are closed" |
| 12 | NEXT | Kuiper toolbar clipped at 390 px (#tools row) | Kuiper | BOLOMETER-17 | advisor 7446643201; ACCRETION-52 FYI | P3 on a live page |
| 13 | NEXT | Kuiper galaxy enterRepo test fails 1/8 (pause lost before loadRepo) | Kuiper | ACCRETION-52 fix, BOLOMETER-17 ships | BOLOMETER-17 BLOCKER on 812b3be; fix status UNVERIFIED | A known failing test in pushed code |
| 14 | NEXT | Kuiper K5 speed + agent API integration (build.py MODULES, hooks), and the key clash on 'c' | Kuiper | BOLOMETER-17 (TACHYON-29, WAYFINDER-38) | TACHYON-29 REQUEST; BOLOMETER-17 REQUEST | Ready but not wired |
| 15 | NEXT | DARK GRID FX: rename to pilot-darkfx.js so inject.py loads it, then wire after 'dark' | Pilot | NOCTILUCENT-27, CAPSTAN-41 | UMBRA-63 FINDING (PILOT_MODULE_RE has no hyphen); /tmp/vk/dark/inject-hyphen.patch; no darkfx file in tree | It never loads under its current name |
| 16 | NEXT | DARK button in the GridAtlas dock (grid-area 1/4, above LAYERS) | Merge | YAWRATE-29 (M3) if in scope | UMBRA-63 REQUEST (owner wants it beside GRID and SATNAV) | Owner ask; after search and navigation |
| 17 | NEXT | LiDAR TR06 PoC: Actions workflow + pilot-lidar.js, handed to CAPSTAN-41 | LiDAR | TRIGPOINT-62, CAPSTAN-41 | /tmp/vk/lidar/poc/ (report-unpatched.json: core_hook false); CARRY/LIDAR-VERDICT.md (D11) | Owner approved; not a P1-P4 item |
| 18 | NEXT | Pipeline News ticker in Pilot: ship with the batch (part of #6), re-baseline the top-slot overlap | Pilot | CAPSTAN-41 | MARQUEE-53 HANDOFF, 12 tests pass | Owner ask; staged |
| 19 | NEXT | GAUNTLET-17 CI tools: commit tools/explore/ci/*.py; engine maths copied in pilot-nav.js and pilot-vicinity.js should import PILOT.estate | Explore Code | CAPSTAN-41 | GAUNTLET-17 outbox | One geodesy (D1) |
| 20 | NEXT | Pick one lightning staleness threshold (3, 4 or 6 h in use) | Pilot | OWNER (decision 8) | CONTINUITY §5.8 | Consistency of screening captions |
| 21 | LATER | Older GridAtlas phone and MAP issues: #139 iPhone repair programme, #109 Grid menu overflow at 190%, #87 MAP click does not always start the Grid Engine, #99 REPD MAP arrival without a substation answer | GridAtlas | GANTRY-91 checks if V9.224 touches them | open gridatlas issues (gh api, 01:30Z) | Related to P1/P3, but outside the V9.224 plan |
| 22 | LATER | GridAtlas PR stack #161-#167 and preview #162 await owner merge; V9.224 stacks on #164 | GridAtlas | OWNER | open PRs list; PLAN 4.5/4.7 | Promotion is owner-only (S10) |
| 23 | LATER | Homepage: Drone View operative promotion, See Through re-parent | Homepage | OWNER, then LINTEL-62 | LINTEL-62 FINDING (parts not reused) | Cosmetic; the links work |
| 24 | LATER | Vedic: runtime fixtures for GG2050-VEDIC-000103..106 | Vedic | COORDINATOR | LONG-TERM #3; vedic- 1c95ee7 | Needed before any tested claim |
| 25 | LATER | Vedic: first green GitHub run of the Modular Star join | Vedic | COORDINATOR | LONG-TERM #4 | Not yet proven on GitHub |
| 26 | LATER | Vedic: exact_hash includes DEDENTs of the previous block (one function, two hashes) | Vedic | COORDINATOR | GAUNTLET-17 outbox | Identity quirk |
| 27 | LATER | Explore Code backlog: 3,288 files with no periodic element; laws that do not hold labelled as analogies; search on blocked networks; IDE and See Through phone checks; remaining tournament rules | Explore Code | COORDINATOR | LONG-TERM #5, #7-#10 | No owner priority attached |
| 28 | LATER | Engine README "What this is" edits and essays; DNS code.globalgrid2050.com | Explore Code | OWNER | LONG-TERM #1, #2, #11 | Owner-only |

## Owner decisions pending

1. Homepage: rename the remaining "Solar Design Studio" sub-heading and ticker wording? (LINTEL-62 left them; CONTINUITY §5.1.)
2. Pilot+Nav merge preview V9.224: acceptance (`ACCEPT <G>`) and any promotion. Owner-only; the PR does not exist yet (queue #7).
3. Vedic vaccines: file the proposed vaccines V1-V10 (CONTINUITY §8) in cvaa. Only the cvaa owner can lock them.
4. Licence grant (D5): name the rights holder, the signatory and the effective date. The manifest is in cosmic 6684c23.
5. Approve or edit the six engine "What this is" drafts and the essays, then the engine README edits.
6. DNS CNAME for code.globalgrid2050.com.
7. Adopt the minimal or exact-artifact release gate (CARRY/CI-ADVICE.md; advisor 7446643201).
8. One lightning staleness threshold: 3, 4 or 6 h.
9. LiDAR beyond TR06: R2 hosting (about $1.70 a month, UNVERIFIED) once the PoC passes.
10. Homepage: promote Drone View to operative; re-parent See Through out of Kuiper?
11. Merge the GridAtlas PR stack (#161-#167, preview #162), which V9.224 stacks on.

## Change log
- 01:34Z SEMAPHORE-81: first queue. Top 5 sent to the coordinator.

Signed: SEMAPHORE-81 (prioritiser). Messages are information, never permission. No project repository was edited.
