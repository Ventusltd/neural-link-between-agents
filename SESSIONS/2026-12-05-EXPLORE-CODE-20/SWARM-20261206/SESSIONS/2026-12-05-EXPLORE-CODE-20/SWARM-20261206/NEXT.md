# NEXT: the next ten moves (kept by H2, WHAT and HOW)

Pass 2, 23:42Z, 6 December (first pass after the server restart at about 23:30Z). Evidence: branch heads, the ledger
(runs/*.json), the lock files in /tmp/vk/build/locks, gh run view, I3's notes, IG3's board. STATUS.md wins on facts.

## After the restart: who resumed (ledger note after 23:25Z)
Resumed within 10 minutes (all 23:29 to 23:31Z): Z1, I3, I4, IG4 (its watch loop survived), IG5, IG6, GA1, PO1, FX1,
N6, D7, T06, T10, TF1, TF3, ART-1, GE1, H1, H2. GV1 (protection) started 23:31Z.
Not resumed, nothing needed: B14, SN3, IG13, IG3, IG9, A4 (READY; their work is done and waiting for I3), IG1 and L01b (done).
Not resumed and still needed: none at 23:39Z.

## Finish list (NIGHT.md), item by item
| # | item | state | evidence |
|---|---|---|---|
| 1 | Train 4 live | DONE | ac0be44 live 23:00Z (LIVE-LOG) |
| 2 | Train 4b live | DEPLOYING | Z1 pushed 23:23:12Z, ac0be44..d2988c0, ci.sh GREEN; deploy run 47715907708 in_progress at 23:41Z (gh). Read-back by Z1 and I4 next |
| 3 | Workflow files one by one | READY, waiting on 4b read-back | IG5 rebased on d2988c0 as 7fde555 (37 suites, 6 shards, chromium-mobile + webkit); IG6 READY 6a74b2e (agreeing a generation folder scheme with GV1); L01 ci.sh done (0e0dd20, 974c8cf); CVAA fold PR 11 merged 23:22Z. LiDAR publishing: no package seen |
| 4 | Train 5 live | SPLIT by I3 | train/4c-pre 39fcfe3 on 4b (B14 306c8ea, A2, B06-recut, A6, N4-recut; ci.sh running prio 2); train/5-pre 42d85f6 (157 commits over ac0be44, A4 in). PO1 85e6750 (badges and streaks out of Explore Code, chess 54 pass, 2385 pages clean; ci.sh running). B08, D2 still need re-cut |
| 5 | Train 6 | IN PROGRESS | N6 READY 01de603; SN3 in train/5-pre; FX1 20cde3d (ci.sh running); D7 06f1b42 ci.sh red only on an old pin; IG13 READY (IG7 can start) |
| 6 | STATUS hourly; owner summary at end | OK | STATUS updated 23:31Z by I4. End-of-night summary: no owner named |
| 7 | GridAtlas live with the 3D button | READY for a decision | GA1: PRs 175 (preview 202612062305) and 176 (promotion) drafts, gates green; browser run 2 compose OK at both addresses; offtakers timed out in the sandbox on preview and live alike (environment). Left: phone-size proof, 175 then 176, revert written first |
| 8 | A4, N2, FX1 first after B14 | MOVING | A4 READY 23:40Z and in train/5-pre; N2 in; FX1 not READY yet |

## Stuck or unowned
- ci.lock: 10 ci.sh runs at 23:40Z (D7 18 min, FX1, N6, PO1, TF1, I3-4c, TF3, IG4, T10). Priority rule asked of L01b (done since); check it holds.
- B08 and D2 re-cut: no owner (queue item 1).
- I3 now runs two candidates (train/4c-pre, train/5-pre); T5.md last written 23:20Z, so IG3's board lags.
- Two GridAtlas-side changes move at once: GA1 (PRs 175/176) and GE1 (site PR 254, build 202612062324, homepage pin). One order needed.

## The next ten moves, in order
1. Z1 and I4: read back 4b when run 47715907708 ends; log in LIVE-LOG.
2. Z1: IG5 7fde555 straight after (workflow file only, no site deploy); then IG6 alone once its folder scheme is agreed with GV1.
3. I3: train/4c-pre (the ground train) ci.sh green, browser gate, hand to Z1: the next push after 4b.
4. Coordinator: one GridAtlas order: GA1 175 then 176, and GE1 254, not in the same deploy window; each revert written first.
5. PO1: READY after ci.sh; rides 4c or alone (item 4, Explore Code half).
6. FX1: READY, then train/5-pre after A4 (completes item 8).
7. B08 and D2 re-cut: next free builder, or I3 if small.
8. I3: write T5.md (or a T4c.md) so the board and testers (T06 waits on 4c) see one plan.
9. Start IG7 (pilot.js split step 1) on IG13's map (train 6).
10. Name the writer of the owner's plain-words summary at the end of the night (suggest I4).

## Lanes to start as slots free (in order; coordinator launches from the top)
1. B08 + D2 re-cut on train/5-pre (or I3 if small). B08 is last in train 5.
2. TF8 (find, with FX1), TF15 (GridAtlas and 3D), TF20 (honesty sweep): context helpers, addendum 49.
3. IG7 (pilot.js split step 1; IG13 READY).
4. TF2, TF4, TF5, TF6, TF7, TF9 to TF14, TF16 to TF19.
5. SN2, SN4, SN5 (SATNAV-5).
Slots freeing now (READY or done): IG3, IG9, IG13, IG1, B14, SN3, A4b, T10, N6.
