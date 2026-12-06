# NEXT: the next ten moves (kept by H2, WHAT and HOW)

Pass 3, 00:10Z, 7 December (the machine clock reads about 12 minutes behind the coordinator's). Evidence: branch heads,
the ledger, the lock files, gh, school/. STATUS.md wins on facts.

## Finish list (NIGHT.md)
| # | item | state | evidence |
|---|---|---|---|
| 1 | Train 4 | DONE | ac0be44 live 23:00Z |
| 2 | Train 4b | DONE | d2988c0 live 23:41:10Z (run 47715907708; served pilot-grid.js has takeEvenN; read back by Z1 and I4) |
| 3 | Workflow files | BLOCKED (owner) | Z1's workflow push was refused by the session's permission check. IG5 (cbdcedb), IG6 + IG6b (40d1654) and the generation pointer all wait for the owner to allow workflow changes. Product pushes (no workflow file) are not blocked |
| 4 | Train 5 | NEXT PUSH = train 4c | I3 train/4c-pre 39fcfe3 on d2988c0 (B14, A2, B06-recut, A6, N4-recut); train/5-pre 42d85f6 holds the rest (A4 in; FX1 39fe662, PO1 not yet). B08, D2 re-cut unowned |
| 5 | Train 6 | IN PROGRESS | N6 READY, D7 READY (new), SN3 in 5-pre, FX1 active; IG7 not started |
| 6 | STATUS hourly | OK | I4 |
| 7 | GridAtlas 3D button live | ORDERED | Coordinator: gridatlas #175 (after GA1's dock fix and recheck), then #176; globalgrid2050 PR 253 (guard), then GE1's 254 |
| 8 | A4, N2, FX1 first | A4, N2 in 5-pre; FX1 not READY |

## At risk
- **No push holder.** Z1's record is `done` (23:41Z: "Next: homepage listing, then IG5"). Only Z1 (WP01) may push cosmic, so train 4c has nobody to push it. Start a Z2 takeover from Z1's record, or confirm Z1 continues.
- **The 03:41Z scheduled rebuild.** cosmic explore-code.yml has `schedule: cron '41 3 * * *'`. Inside the 03:30-05:30 window it rebuilds live from main with fresh clones and no commit, so live can change by itself. Changing the workflow is blocked tonight, so: nothing unproven on main by 03:30Z, and I4 reads live back after 04:00Z.
- **No WebKit on this machine** (/opt/pw-browsers holds chromium only) and IG5 is blocked, so rule 6 of GRIDATLAS-WAY (WebKit proof) cannot run tonight. Say so in STATUS. Do not claim it.

## School (addenda 53, 54): lessons committed through neural.py
Committed: S1 I4, S2 H1, S3 H2, S5 PO1, S6 IG4, S7 FX1, S8 D7, S9 N6, S10 T10, S11 TF3, S12 TF1, S13 T06, S14 GE1,
S18 (spare), S19 GV1/IG6. Missing: S4 ART-1 (due after its bench), S15 GA1 (due after #175's fix).
GRIDATLAS-WAY.md first cut (6d83aec) checked by H2: only rules 4 and 9 have a runnable command tonight. Fixes went to I4,
including a missing rule (no scheduled deploy changes live).

## The next ten moves, in order
1. Coordinator: name the cosmic push holder now (Z2 takeover from runs/Z1.json, or Z1 resumed).
2. I3: train 4c to green (ci.sh, then the browser gate on 4c-pre), picture sheet, hand to the push holder; push and read back well before 03:30Z.
3. Owner (via STATUS): allow workflow changes. Then IG5, then IG6 + IG6b, each alone.
4. GA1: the dock fix, then #175 recheck at 390x844, then the coordinator merges #175, then #176. GA1 files S15 after.
5. GE1: 254 on top of 253's guard; the coordinator merges in that order.
6. PO1: READY (Explore Code badges and streaks out); ride 4c if ready in time, else train 5.
7. FX1: READY, then train/5-pre (item 8 complete).
8. Train 5 after 4c: the train/5-pre remainder plus D7, N6, PO1, FX1, rebased on 4c; ci.sh on the head first.
9. B08 + D2 re-cut: next free builder, or I3.
10. I4: revise GRIDATLAS-WAY with a command per rule; mark 6 to 8 "cannot run tonight" where true.

## Lanes to start as slots free (in order)
1. Z2: push-holder takeover, if Z1 does not continue.
2. B08 + D2 re-cut.
3. TF8 (find, with FX1), TF15 (GridAtlas and 3D), TF20 (honesty sweep).
4. IG7 (pilot.js split step 1 on IG13's map).
5. TF2, TF4, TF5, TF6, TF7, TF9 to TF14, TF16 to TF19; then SN2, SN4, SN5.
Free or freeing: Z1, GE1 (done), GA1 (ready), N6, D7, T06, T10, IG6, B14, SN3, IG13, IG3, IG9.
