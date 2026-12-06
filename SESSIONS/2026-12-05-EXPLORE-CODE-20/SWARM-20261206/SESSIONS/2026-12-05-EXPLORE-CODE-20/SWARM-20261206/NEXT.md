# NEXT: the next ten moves (kept by H2, WHAT and HOW)

Pass 1, 23:15Z (queue revised 23:35Z on the coordinator's order), 6 December. Evidence is from live reads of branch heads, the ledger (runs/*.json), the lock files in
/tmp/vk/build/locks, I3/T5.md, IG1-PLAN.md, IG4/RETEST.md and IG3's board (rebuilt 23:11Z). STATUS.md wins on facts.

## Finish list (NIGHT.md), item by item
| # | item | state | evidence |
|---|---|---|---|
| 1 | Train 4 live | DONE | origin/main ac0be44 (ls-remote 23:10Z); LIVE-LOG 23:03Z verdict; I4 23:06Z |
| 2 | Train 4b live | IN PROGRESS, Z1 | train/4b 7699566 not pushed; Z1 gate4b running since about 23:03Z (brun --gate + ci.sh on Z1/t4b); browser-runs.tsv 23:09Z: Z1 zoomout/lines3d/wide_kind exit 1 (299 s), hwy_perf exit 0. Earliest live about 23:50Z if the red is load (gate + 18 min deploy) |
| 3 | Workflow files one by one | WAITING ON 4b | IG5 READY pkg/IG5 4554d11 (browser suites workflow); IG6 READY pkg/IG6 8a724df (fast deploy); L01 ci.sh with CVAA pinned at 1278b447 installed locally 22:45Z, not on GitHub; LiDAR publishing: no package seen. All need Z1 after 4b |
| 4 | Train 5 live | IN PROGRESS, I3; AT RISK on gaps | train/5-pre d5377e0 (23:08Z), 126 commits over ac0be44: B14 (old cut 141a6a2), B06, N2, N5, D5, D1, D6+A8, G1, R1-R5, SN1, A5, A6, V1-V3, T01, T02 in. No ci.sh or browser gate on the head yet. B14 READY now 306c8ea (newer than the merged cut). **Badges and streaks are not gone everywhere**: play.js (32 badge/streak lines) is still injected on every Explore Code page by inject.py on main and on train/5-pre; only Drone View dropped it. Nobody owns that (addendum 38: "Explore Code's pages drop its badges ... in the push straight after") |
| 5 | Train 6 | IN PROGRESS, early | N6 fe96319 (23:04Z), SN3 fa5146b (ci.sh on SN3h waiting 18 min for the lock), D7 06f1b42 (ci.sh waiting), A6 in head; pilot.js split IG7/IG8 not launched (IG13 map first: 6fc30cc, ci --drone-view trial running) |
| 6 | STATUS true hourly; owner summary at end | OK so far | I4 updated STATUS 23:16Z. End-of-night plain summary: no owner named |
| 7 | GridAtlas live with the 3D button | IN PROGRESS, GA1 | GA1 built generation 202612062305; gate-preview 27/27 passed 23:08Z; no ledger note yet. Left: phone-size check, promote, revert written first |
| 8 | Train 5: A4, N2, FX1 first after B14 | AT RISK | N2 in. A4 has a report but no READY file; its ci.sh run (22:54Z) waited on the lock and no A4 process runs now; ledger silent 50 min. FX1 active, ci.sh on FX1 running (69cd981, 23:08Z), no READY |

## Stuck or unowned
- ci.lock is the bottleneck: at 23:12Z seven ci.sh runs queued or running (T06, FX1, SN3h, D7, T10, IG4 retest, Z1 t4b) plus IG13's --drone-view trial; a run is about 4 min, so the tail waits about 30 min.
- A4: report done, READY not written; the lane looks stopped (no process, ledger 22:22Z).
- B08 and D2: conflict on train/5-pre (IG4 22:44Z, IG1 23:08Z); both owning lanes finished; re-cut has no owner.
- A7: hunk does not apply (IG1 marker); D3: drift, clean in IG1 group 1.
- Badges and streaks on Explore Code pages (above): no owner.
- I3/T5.md last written 22:14Z, so IG3's board shows the candidate as df335f7 and lists B14, SN1, R2, T01, T02 as not merged.
- D7: running since 22:09Z with no ledger note at all (commits do land).
- GA1 and IG9: no ledger notes (work is visible on disk and branches).

## The next ten moves, in order
1. Z1: read the 23:09Z gate red (zoomout/lines3d/wide_kind); one rerun if load, else name the owner; push 4b.
2. A4: coordinator sends A4b one line: write READY from A4-report.md and rerun ci.sh (or start A4c from the record if A4b is gone). It is item 8's first package.
3. Open a lane PLAY-OUT (builder, Opus): play.js loses badges, streaks, praise toasts and visit rewards on every Explore Code page; chess untouched (addendum 40); test that no page carries them; ride train 5 or alone straight after 4b.
4. I3: ci.sh on the train/5-pre head now (before more merges), take B14 306c8ea, then A4 and FX1 as soon as READY; update T5.md so the board is true.
5. Z1 after 4b live: IG5 workflow (no site change, no deploy wait), then the L01 ci.sh-on-GitHub step, then IG6 alone with the full build as fallback; each logged in LIVE-LOG.
6. GA1: phone-size proof of 202612062305 (390x844), revert line in STATUS, promote; I4 reads it back.
7. B08 and D2 re-cut on train/5-pre: give both to one takeover (or I3) now; B08 is last in train 5.
8. ci.lock: coordinator rules a priority order (Z1 gate > I3 head > READY-path packages > testers) or lets testers use CI_LOCK_WAIT short and retry.
9. FX1: READY after its ci.sh; I3 takes it right after A4.
10. Name who writes the owner's plain-words summary at the end of the night (suggest I4, from STATUS).

## Lanes to start as slots free (in order; coordinator launches from the top)
1. B08 + D2 re-cut on train/5-pre: next free builder slot, or I3 if small (both conflict: IG4 22:44Z, IG1 23:08Z; owning lanes done). B08 is last in train 5.
2. TF3 (study any spot), TF8 (find, with FX1), TF15 (GridAtlas and 3D), TF20 (honesty sweep): context helpers, addendum 49.
3. TF2, TF4, TF5, TF6, TF7, TF9 to TF14, TF16 to TF19.
4. IG7 (pilot.js split step 1) once IG13 READY (IG13/READY written about 23:20Z): train 6 item.
5. SN2, SN4, SN5 (SATNAV-5): SN3 is READY and in train/5-pre.
Started since pass 1: PO1 23:16Z (badges and streaks out of Explore Code), TF1 23:17Z, ART-1 23:20Z, GE1 23:23Z.
Nearly free: IG1 (done), IG3, IG5, IG6, IG9, IG13, SN3 (READY files written), A4b (READY 23:40Z).
