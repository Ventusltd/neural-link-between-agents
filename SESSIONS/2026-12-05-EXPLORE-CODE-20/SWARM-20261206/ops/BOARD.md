# BOARD: every lane and package on one page (orders/COORD-INT.md, owner addendum 80)

Kept by BOARD (was SS-10). Refreshed about every 15 minutes until about 16:00Z. **Last refresh: 11:42Z** (machine clock).
Read from: the runs ledger (runs/*.json), pkgs/INDEX.md (HANDOVER), ops/PUSH-HOLDER.md, ops/LIVE-LOG.md,
ops/HANDOVER-STATUS.md and ops/OWNER-QUEUE.md. BOARD writes this file only; it pushes nothing and decides nothing.
Corrections: a ledger note to BOARD.

## Digest for the owner (plain text)

Live is still Drone View 5. Because the line-drawing change (TF2-4) has waited on you for 45 minutes, the coordinator
ruled at 11:36Z to put Drone View 6 up as a preview without it. Its overhead lines are byte for byte the ones live
today, and TF2-4 comes back as its own small piece if you say yes. That preview has been building since 11:39Z. Then,
one at a time, each with its own checks and ruling: the Glide rename with a fix for the LiDAR ground drawing at Cleve
Hill, the new joystick, the dark view without stray joins, and the dated satellite and flood views. The See Through
switch is being built from a brief all ten study agents fed into, aiming at about 12:30Z. Nothing goes live without a
ruling, and your iPhone is the real test. The scheduled full rebuild holds the site from about 12:15Z to 12:55Z.

## Live, main and the push token

| item | state | source |
|---|---|---|
| Live Drone View | Drone View 5, generation 202612070246-a6ce9a7 | pkgs/INDEX.md; PUSH-LOG 11:39Z (pointer files unchanged) |
| cosmic main | **push started 11:39Z: 25f97a2..ca69327**, Drone View 6 without TF2-4, as a PREVIEW (coordinator's ruling 11:36Z). A full explore-code build is expected, then the preview check and drone-view-browser on the push | PUSH-LOG 11:39Z; LIVE-LOG 11:36Z, 11:39Z |
| Way back | while a preview, nothing live to undo; code: scratch/v2int-rollback-notf24 4b4f5fe (tree = 25f97a2), or git revert ca69327 | LIVE-LOG 11:39Z |
| TF2-4 | held, not withdrawn: returns as its own small slice (a revert of the revert) if the owner says yes (Q1) | LIVE-LOG 11:36Z |
| WP01 (cosmic push) | V2-INT (old chat); not released | ops/PUSH-HOLDER.md |
| DV6 pointer | moves to ca69327's generation on green with a recorded ruling. d507c6b (the pointer for 25f97a2, with TF2-4) is superseded | LIVE-LOG 11:36Z |
| Scheduled full rebuild | about 12:34Z; holds pages from about 12:15Z to 12:55Z. No push into it; read it back after | LIVE-LOG 11:36Z |

## The release chain, in order (cosmic; only V2-INT pushes)

After ca69327 the chain rebases onto it (coordinator, 11:36Z): V2-G with V2-L1, then JOY-1, then V2-D, each its own
preview, each pointer moving on green with a recorded ruling. The SHAs below are the pre-rebase ones (on 25f97a2).
CIQ was RED on the superseded 2ac3796: test_pf1_phone_budget.mjs timed out (exit 124), and journey:placement, which
is TF2-4's own test and leaves with the revert. The rebased commits are re-run.

| # | commit | what | CI (CIQ) | next, who |
|---|---|---|---|---|
| 1 | ca69327 (main, pushing) | Drone View 6 without TF2-4, preview; its pointer then moves on green with the SHELL-1a record | GREEN at p2 (V2-INT 10:58Z); the guard re-runs at p1 | build and preview check; V2-QA and QA-B; the coordinator's ruling |
| 2 | d952c3c slice/v2int-v2g | V2-G: Walk here to Grid Explorer 202612070939 | **GREEN** 11:07Z (cvaa GREEN) | V2-INT, after 1 |
| 3 | 49aa11e + 13a5640 slice/v2int-v2gl | V2-L1: LiDAR relief at Cleve Hill on its ground (46a2c48 + 2705a9a cherry-picked -x; 20.5 px off before, 1.6 px after) | asked of CIQ | CIQ, then V2-INT |
| 4 | a98da67 slice/v2int-joy1 | JOY-1 joystick + plain accelerator (new merge; was 3de9f7f, GREEN 11:17Z) | asked of CIQ | CIQ, then V2-INT |
| 5 | 77ec239 slice/v2int-v2d | V2-D dark navigator without unrelated joins (new merge; was 2ac3796) | asked of CIQ | CIQ, then V2-INT |
| 6 | train/dv7-s2, train/dv7-s2s3 | V2-S2 dated views (9c6089b), then V2-S3 flood views; were on 2ac3796 (9a51b80, 61f3ead). V2-S2's newer head 869d8aa waits on its ruled commit (LIVE-LOG) | restack needed | TRAIN restacks on 77ec239, then CIQ |
| 7 | (to come) | V2-L3 LiDAR substation massing (pkg/V2-L3 e659988, local) | not yet | V2-L3 files its package; TRAIN stacks it |
| 8 | (to come) | STV-1 See Through switch | not yet | STV-1 READY about 12:30Z; TRAIN stacks after V2-L3 |

TRAIN's own placement of V2-L1, train/dv7-l1 05981fb (on d507c6b, pkgs/TRAIN/0003), matches V2-INT's slice 3 in
content: no hot file, and it merges cleanly up to 61f3ead.

Workflow files (the coordinator pushes, after the DV6 pointer move, one quiet window at a time): IG5 7d4e978 (also inside
V2-QA's 0001); V2-QA 25c888b and ced8f5b; ST-5's probe (re-aimed at STV-1's shift); DATA's explore-code imagery unpack
patch (pkgs/DATA/0001-..., applies clean on 25f97a2; the same patch is in pkgs/V2-S2/WORKFLOW-0001).
Ruling on DATA's patch (LIVE-LOG): pushed after the DV6 pointer move, once RELEASE and CIQ confirm CVAA stays green
(the 4 MiB scan window question).
Other repos (the coordinator merges): cvaa #13 (RELEASE: #12 re-cut as one commit c9ca48d, stamped 202612071111), then
the cosmic pin package pkgs/RELEASE/0001; drone-view #12 (imagery/current.json; after the phone check); drone-view #11
(V2-L3 data) is to be **re-cut without mesh.glb** (ruling: meshes stay in data-grid-gb; drone-view history is never
rewritten).

## Every lane

States: running, READY, PARKED, merged, preview, live, done, stopped. "Who" is who acts next.

| lane | job | state | base | conflicts / risks | next step | who |
|---|---|---|---|---|---|---|
| V2-INT | integrator, WP01 | running; pushing ca69327 | 25f97a2 | local slices not in Neural (HANDOVER gap) | read back the build; rebase the chain onto ca69327 | V2-INT |
| TRAIN (SS-1) | stacks READY packages | running; step 1 READY (keeps V2-S2 9c6089b) | 2ac3796 | V2-S2 869d8aa vs V2-S3's flood test: ruled (LIVE-LOG); hot files as below | restack on V2-S2's new head once green; then V2-L3, then STV-1 | TRAIN |
| CIQ (SS-2) | ci.sh p2 on each commit | running | - | one CI lock (flock queue) | 3de9f7f, 2ac3796, 9a51b80, 61f3ead | CIQ |
| DATA (SS-3) | drone-view data side | ledger: ended ready 11:23Z | drone-view main | drone-view below 1 GB (36.62 MB guard GREEN) | #12 open; workflow patch filed (pkgs/DATA, MERGE-ME.md) | coordinator merges #12; pushes the patch after DV6 |
| QA-B (SS-4) | V2-QA's partner | running (ledger record says done) | - | one dispatch at a time, never cancel | diff each preview; draft each ruling | QA-B |
| GE (SS-5) | globalgrid2050 | running | 0ccf568c | Glide 202612070939: Chromium 11/11, WebKit 10/11 (all walk steps pass); 202612070220 red in both engines (run 47806023721) | PROMOTE-GRID-EXPLORER.md prepared; owner's iPhone walk first | owner (Q5) |
| OWNER-Q (SS-6) | owner questions | running | - | 0 answered; Q1 (TF2-4) pinned as the one question with the owner (11:15Z); Q19 added (See Through's fly-in, recommended as it is) | next after Q1: Q11 (chip), Q5 (Grid Explorer latest/) | either chat |
| HANDOVER (SS-7) | HANDOVER.md s2-3, pkgs/INDEX.md | running | - | gaps listed in /tmp/vk/build/HANDOVER/FOR-COORD | keep INDEX current | HANDOVER |
| RELEASE (SS-8) | CVAA PR 12 re-cut; trains/7.md | ledger: ended ready 11:38Z; claim O-005 (OLD) | - | the close-out chat must not start a second copy | coordinator merges cvaa #13, then #14 (scan budget 4 to 16 MiB); pin packages pkgs/RELEASE/0001-0002 go via V2-INT; CIQ trials pin 86ba655 first | coordinator, CIQ |
| LIAISON-2 (SS-9) | LIA-1's backup | running | - | - | ACK N-messages if LIA-1 misses 8 min | LIAISON-2 |
| LIA-1 | old-chat liaison (HANDSHAKE.md) | running | - | - | ACKs and heartbeat | LIA-1 |
| BOARD (SS-10) | this page | running | - | - | refresh every 15 min | BOARD |
| STV-1 | See Through switch (SEE-2) | running | 25f97a2 | lazy meta in pilot.html (TRAIN hunk); no edit to pilot-layers.js (brief R5) | READY about 12:30Z per school/SEE-3-BRIEF-FOR-STV1.md | STV-1 |
| FLY-1 | smoother satellite flight (addendum 77) | running, no note yet | ? | flight code overlaps JOY-1 and VEH-1 | .mjs study, then one implementation; also reviews the close-out chat's 0f6a13d lag fixes | FLY-1 |
| VEH-1 | national vehicle | running | pkg/JOY-1 448f4dd | built on JOY-1: rebase on slice 3de9f7f if JOY-1 changes | new cartridge (plan in its note) | VEH-1 |
| V2-L1 | Cleve Hill LiDAR ground | READY (11:23Z) | 5e6c11a | caveats: pre-construction ground at the solar park; a 1.9 m survey-block step | TRAIN stacks pkg/V2-L1 2705a9a | TRAIN |
| V2-L2 | LiDAR model verdicts | work complete; ledger open | - | its Write tool refused the report file; finishing it for the lane needs the owner (Q9) | owner or close-out chat decides | owner (Q9) |
| V2-L3 | LiDAR substation massing | running | d027a44 | cosmic package not in Neural; drone-view #11 to be re-cut without mesh.glb (ruling) | re-cut #11 (importer option or filter, size guard green); file cosmic patches + READY.md | V2-L3 |
| V2-S1 | site imagery | merged (drone-view #9, #10; data-grid-gb #24) | - | - | DATA carries the pointer PR #12 | DATA |
| V2-S2 | dated satellite views | running; in TRAIN step 1 | d027a44 | package not in Neural (local 81272c6 / 9c6089b) | file patches + READY.md | V2-S2 |
| V2-S3 | flood views | READY; in TRAIN step 1 | d027a44 | pilot-layers.js merge with V2-S2 resolved (8183e20) | CIQ on 61f3ead | CIQ |
| V2-G | Glide rename | merged (globalgrid2050 #261, 202612070939) | - | - | slice d952c3c GREEN | V2-INT |
| V2-D | dark navigator joins | READY; slice 2ac3796 | d027a44 | IG4 reference re-recorded once (owner-approved change) | CIQ, then V2-INT; V2-QA reruns baselines on its preview | CIQ |
| V2-QA | GitHub-runner checks | running | - | one dispatch at a time | DV6 ruling evidence; V2-D baselines (runs 47804348883, 47804971201) | V2-QA |
| ST-1, ST-2, ST-4 | See Through studies | done | - | - | - | - |
| ST-3 | in-scene See Through model | PARKED (addendum 74) | d027a44 | - | ships only if the owner asks | owner |
| ST-5 | browser probe (workflow) | READY | 25f97a2 | workflow file: coordinator pushes | push in a quiet window | coordinator |
| JOY-1 | Grid Explorer joystick | READY; slice 3de9f7f | d027a44 | close-out chat's 0f6a13d pilot.js lag fixes need a SHELL-1c record: LATER (ACK N-002) | CIQ, then V2-INT | CIQ |
| SS-1 to SS-9 | SEE-3 study lanes | done (now COORD-INT roles above) | - | - | - | - |
| NEW chat (close-out) | its own lanes via HANDSHAKE | link up | - | N-003 accepted: pushed cosmic test/new-joy1-webkit 66139dc at 11:24Z (tree = pkgs/JOY-1 on d027a44), run drone-view-browser 47809731991; N-004 pkgs/NEW-0f6a13d (pilot.js lag fixes: a shell change, LATER, FLY-1 reviews) | QA-B and V2-QA read run 47809731991 (JOY-1 in WebKit) | QA-B, V2-QA |

## Conflicts and hot files to watch

1. **pilot.html lazy metas:** V2-S2 (dated), V2-S3 (flood), V2-L3, STV-1 (seethrough). TRAIN merges them side by side;
   S2 and S3 are done in 61f3ead.
2. **pilot-layers.js (TF15):** V2-S2 and V2-S3 both add a group, resolved as 8183e20. V2-L3 also wires the panel.
   STV-1 appends its row from its own cartridge, with no edit (brief R5).
3. **test_pilot_static.py:** V2-S3 adds the host environment.data.gov.uk. TRAIN takes each such hunk.
4. **The shell (pilot.js, pilot.css, gridnav-core.js):** DV6's pointer carries the SHELL-1a record. Any further shell
   change needs a ruling: the close-out chat's 0f6a13d (now pkgs/NEW-0f6a13d; LATER, FLY-1 reviews), and SS-4's
   pitch-in-`#at` fix (not scheduled).
5. **drone-view-browser on main:** one concurrency group with cancel-in-progress. Only one dispatch at a time (GE,
   QA-B and V2-QA post slots), and a pointer commit cancels a slice's own run until IG5's 7d4e978 lands.
6. **Local-only work:** V2-INT's slices, V2-S2, V2-L3 and STV-1 (until READY) exist only in the old workspace.
   HANDOVER asks each to file patches in pkgs/.
7. **Flight code:** JOY-1 (stick), VEH-1 (vehicle, built on JOY-1), FLY-1 (flight smoothness) and NEW-0f6a13d (lag
   fixes in pilot.js) all touch flight. One implementer each; TRAIN orders them JOY-1 first.
8. **Opt-in rule for site imagery:** V2-S2's head 869d8aa reads a small same-origin index before opt-in, which turned
   V2-S3's check red. Ruled in LIVE-LOG: the index read is allowed; EA hosts and every heavy file stay behind opt-in.

## Owner decisions holding things up (full list: ops/OWNER-QUEUE.md)

- Q1, TF2-4 line geometry from 2.5 km up: asked 10:50Z. No longer blocks anything (ruling 11:36Z); TF2-4 waits as
  its own slice.
- Q2, linear stick: asked about 10:43Z.
- Q5, promote Grid Explorer latest/ to Glide 202612070939: after his iPhone walk.
- Q10 to Q12, See Through: hidden rows (the coordinator's 10:52Z instruction already has STV-1 offer every matched
  row), the brief or always-on chip, and which Thorpe Marsh compound.
- Q9: V2-L2's unfinished ledger entry.
