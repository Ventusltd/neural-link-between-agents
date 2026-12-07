# BOARD: every lane and package on one page (orders/COORD-INT.md, owner addendum 80)

Kept by BOARD (was SS-10). Refreshed about every 15 minutes until about 16:00Z. **Last refresh: 11:59Z** (machine clock).
Read from: the runs ledger (runs/*.json), pkgs/INDEX.md (HANDOVER), ops/PUSH-HOLDER.md, ops/LIVE-LOG.md,
ops/HANDOVER-STATUS.md and ops/OWNER-QUEUE.md. BOARD writes this file only; it pushes nothing and decides nothing.
Corrections: a ledger note to BOARD.

## Digest for the owner (plain text)

Live is still Drone View 5. Because the line-drawing change (TF2-4) has waited on you for 45 minutes, the coordinator
ruled at 11:36Z to put Drone View 6 up as a preview without it. Its overhead lines are byte for byte the ones live
today, and TF2-4 comes back as its own small piece if you say yes. It reached main at 11:54Z and is building now. Then,
one at a time, each with its own checks and ruling: the Glide rename with a fix for the LiDAR ground drawing at Cleve
Hill, the new joystick, the dark view without stray joins, and the dated satellite and flood views. The See Through
switch is being built from a brief all ten study agents fed into, aiming at about 12:30Z. Nothing goes live without a
ruling, and your iPhone is the real test. The scheduled full rebuild holds the site from about 12:15Z to 12:55Z.

## Live, main and the push token

| item | state | source |
|---|---|---|
| Live Drone View | Drone View 5, generation 202612070246-a6ce9a7 | pkgs/INDEX.md; PUSH-LOG 11:39Z (pointer files unchanged) |
| cosmic main | **ca69327**, Drone View 6 without TF2-4, PREVIEW; landed 11:54:20Z (guard ci.sh GREEN, cvaa GREEN). Runs: explore-code 47814675095 (full build, deploy, preview check) and drone-view-browser 47814675106 | PUSH-LOG 11:54:20Z; LIVE-LOG 11:57Z |
| Way back | while a preview, nothing live to undo; code: scratch/v2int-rollback-notf24 4b4f5fe (tree = 25f97a2), or git revert ca69327 | LIVE-LOG 11:39Z |
| TF2-4 | held, not withdrawn: returns as its own small slice (a revert of the revert) if the owner says yes (Q1) | LIVE-LOG 11:36Z |
| WP01 (cosmic push) | V2-INT (old chat); not released | ops/PUSH-HOLDER.md |
| DV6 pointer | moves to ca69327's generation on green with a recorded ruling. d507c6b (the pointer for 25f97a2, with TF2-4) is superseded | LIVE-LOG 11:36Z |
| Scheduled full rebuild | about 12:34Z; holds pages from about 12:15Z to 12:55Z. No push into it; read it back after | LIVE-LOG 11:36Z |

## The release chain, in order (cosmic; only V2-INT pushes)

Rebased onto ca69327 at 11:42Z (V2-INT). d507c6b, the pointer for the TF2-4 generation, is dropped, and each slice's
pointer commit is inserted at push time. Each slice is its own preview, and each pointer moves on green with a recorded
ruling (coordinator, 11:36Z). CIQ stopped its runs on the old chain without a verdict. The old RED on 2ac3796
(test_pf1_phone_budget.mjs timing out, and TF2-4's own journey:placement) is to be watched on c3d7be5.

| # | commit | what | CI (CIQ) | next, who |
|---|---|---|---|---|
| 1 | ca69327 (main since 11:54:20Z) | Drone View 6 without TF2-4, preview; its pointer then moves on green with the SHELL-1a record | guard GREEN at p1 (664.5 s), cvaa GREEN | explore-code 47814675095 and drone-view-browser 47814675106; V2-QA and QA-B read them; then the coordinator's ruling |
| 2 | d7d901a + 42697e9 + cf9b936, slice 6g (slice/v2int-v2gl) | V2-G (Walk here to Grid Explorer 202612070939) + V2-L1 (the LiDAR relief at Cleve Hill on its ground) | waiting at p2 behind the guard | CIQ, then V2-INT |
| 3 | 91b3bc8, slice 6j (slice/v2int-joy1) | JOY-1 joystick + plain accelerator. WebKit evidence: the close-out chat's run 47809731991 (school/CLOSEOUT-JOY-WEBKIT.md), evidence and not acceptance | queued | CIQ, then V2-INT |
| 4 | c3d7be5, slice 6d (slice/v2int-v2d) | V2-D dark navigator without unrelated joins (merge with 29edc9e) | queued | CIQ, then V2-INT |
| 5 | train/dv7-s2s3-next 6e46335 (c3d7be5, then 89c63cc V2-S2 833363d, then V2-S3 with the ruled flood-check change) | dated satellite views + flood views; hot files byte-identical to b37e1eb; green with no browser (flood 57, dated 60, layers 42, static and need 135) | queued (pkgs/TRAIN/0008, 0009) | CIQ, then V2-INT |
| 6 | (to come) | V2-L3 LiDAR substation massing (pkg/V2-L3 e659988, local; drone-view #11 to be re-cut without mesh.glb) | not yet | V2-L3, then TRAIN |
| 7 | pkg/STV-1 46a532e (local, on 25f97a2; test tree c05ea6b with the pilot.html hunk) | See Through switch. 68 headless checks; in Chromium it lands on row 3446 and Back restores the pose (reload and back-forward cache); WebKit is not on this machine | ci.sh queued at p3 | STV-1 files pkgs/STV-1 (READY about 12:30Z); TRAIN restacks after V2-L3 |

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
| V2-INT | integrator, WP01 | running; pushing ca69327; chain rebased 11:42Z | ca69327 | local slices not in Neural (HANDOVER gap) | read back ca69327's build; then slices 6g, 6j, 6d one at a time | V2-INT |
| TRAIN (SS-1) | stacks READY packages | **handed back 11:53Z** (ledger: ready); train local on c3d7be5: dv7-s2 81ef138, dv7-s2s3 b37e1eb, candidate dv7-s2s3-next 6e46335 | c3d7be5 | its open steps have **no owner now**: move the dv7 branches when CIQ greens 6e46335; restack when V2-INT's top moves; stack V2-L3 and STV-1 | the coordinator assigns it (V2-INT or a new TRAIN) | coordinator |
| CIQ (SS-2) | ci.sh p2 on each commit | running | - | one CI lock (flock queue) | 3de9f7f, 2ac3796, 9a51b80, 61f3ead | CIQ |
| DATA (SS-3) | drone-view data side | ledger: ended ready 11:23Z | drone-view main | drone-view below 1 GB (36.62 MB guard GREEN) | #12 open; workflow patch filed (pkgs/DATA, MERGE-ME.md) | coordinator merges #12; pushes the patch after DV6 |
| QA-B (SS-4) | V2-QA's partner | running (ledger record says done) | - | one dispatch at a time, never cancel | diff each preview; draft each ruling | QA-B |
| GE (SS-5) | globalgrid2050 | running | 0ccf568c | Glide 202612070939: Chromium 11/11, WebKit 10/11 (all walk steps pass); 202612070220 red in both engines (run 47806023721) | PROMOTE-GRID-EXPLORER.md prepared; owner's iPhone walk first | owner (Q5) |
| OWNER-Q (SS-6) | owner questions | running | - | 0 answered; Q1 (TF2-4) no longer blocks (11:36Z ruling) | ASK NEXT = Q3, the 5 Dec Apache grant covering the 7 Dec Grid Explorer lines (coordinator 11:41Z) | either chat |
| HANDOVER (SS-7) | HANDOVER.md s2-3, pkgs/INDEX.md | running | - | gaps listed in /tmp/vk/build/HANDOVER/FOR-COORD | keep INDEX current | HANDOVER |
| RELEASE (SS-8) | CVAA PR 12 re-cut; trains/7.md | ledger: ended ready 11:38Z; claim O-005 (OLD) | - | the coordinator's merge of cvaa #13 and #14 was refused, word for word: 'Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Destructive or Unwanted Actions].' | waits for the owner's yes in OLD (OWNER-QUEUE Q20); then the pin packages pkgs/RELEASE/0001-0002 go via V2-INT | owner (Q20) |
| LIAISON-2 (SS-9) | LIA-1's backup | running | - | - | ACK N-messages if LIA-1 misses 8 min | LIAISON-2 |
| LIA-1 | old-chat liaison (HANDSHAKE.md) | running | - | - | ACKs and heartbeat | LIA-1 |
| BOARD (SS-10) | this page | running | - | - | refresh every 15 min | BOARD |
| STV-1 | See Through switch (SEE-2) | running; pkg/STV-1 46a532e | 25f97a2 | R1 RULED by the coordinator (LIVE-LOG): link the dated edition see-through/202611020012/, a one-constant change; R4 (row is an `<a role=switch>`): accepted | apply R1; ci.sh p3; file pkgs/STV-1 + READY.md | STV-1 |
| FLY-1 | smoother satellite flight (addendum 77) | running; pkg/FLY-1 3f51752 (seen by VEH-1; no ledger note yet) | ? | flight code overlaps JOY-1 and VEH-1; VEH-1 says pkg/VEH-1 7879d17 and pkg/FLY-1 merge clean (tree 8719ef3b) | one implementation; reviews pkgs/NEW-0f6a13d | FLY-1 |
| VEH-1 | national vehicle | running; pkg/VEH-1 7879d17; study school/VEH-1-STUDY.md | pkg/JOY-1 448f4dd | built on JOY-1: rebase on slice 6j 91b3bc8 when it ships; merges clean with FLY-1 | its implementation | VEH-1 |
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
| NEW chat (close-out) | its own lanes via HANDSHAKE | link up | - | test/new-joy1-webkit 66139dc (accepted claim N-003): JOY-1 WebKit results filed (N-006, school/CLOSEOUT-JOY-WEBKIT.md, run 47809731991), accepted by OLD as evidence; N-004 pkgs/NEW-0f6a13d (pilot.js lag fixes: a shell change, LATER, FLY-1 reviews); ACK O-005 (OLD holds the CVAA re-cut) | its next step: report to the owner | NEW |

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
- Q3, the 5 Dec Apache grant covering the 7 Dec Grid Explorer lines: ASK NEXT (coordinator 11:41Z).
- Q20, merge cvaa #13 then #14 and close #12: refused for the coordinator by the auto mode classifier, so it needs the
  owner's yes in OLD.
- Q2, linear stick: asked about 10:43Z.
- Q5, promote Grid Explorer latest/ to Glide 202612070939: after his iPhone walk.
- Q10 to Q12, See Through: hidden rows (the coordinator's 10:52Z instruction already has STV-1 offer every matched
  row), the brief or always-on chip, and which Thorpe Marsh compound.
- Q9: V2-L2's unfinished ledger entry.
