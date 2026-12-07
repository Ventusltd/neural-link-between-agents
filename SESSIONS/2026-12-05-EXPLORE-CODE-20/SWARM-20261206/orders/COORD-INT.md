# COORD-INT: ten agents diverted to coordination and integration (owner addendum 80)

Owner, 10:52 7 Dec, verbatim: "Divert a few agents to coordination and integration let's say 10 of them"

The ten are the SEE-3 lanes, SS-1 to SS-10. Each first files a short version of its study, within about 15 minutes, so the brief for STV-1 still happens, then takes the role below. A fresh liaison, LIA-1 (owner addendum 79, ops/HANDSHAKE.md), joins at the first free slot.

Fixed rules:
- **Pushing.** Only V2-INT, as WP01, pushes to cosmic, and the cell prepares for it. Workflow files are pushed only by the coordinator. PRs in other repos are opened by the named role, and the coordinator merges them.
- **One implementer per feature**: STV-1 for the See Through switch, FLY-1 for flight, VEH-1 for the national vehicle. The cell integrates and checks; it builds no features.
- **Protected**: the overhead lines (addendum 75) and the dark navigator look (IG4).
- **Neural** writes go through neural.py. A refusal is reported word for word and never worked around. Use claims (HANDSHAKE.md) before starting anything another chat might also start.
- **Reporting.** Report through ledger notes and /tmp/vk/build/<role>/FOR-COORD. Use SendMessage to the coordinator only for a decision; if messaging is capped, hand back with the item instead.
- **End.** Each role runs until about 16:00Z or until its queue is empty, whichever is first. Keep every wait well under 10 minutes.

Roles:
- SS-10 becomes **BOARD**. After the STV-1 brief, keep SW/ops/BOARD.md up to date every 15 minutes: every lane and package with its state (running, READY, PARKED, merged, preview, live), base, conflicts, next step and who acts. Also keep a plain-text digest the owner could read on a phone.
- SS-1 becomes **TRAIN**. Stack the READY packages after V2-INT's prepared slices (ptr/v2int-dv6 d507c6b, V2-G d952c3c, JOY-1 3de9f7f, V2-D 75b3be7): V2-S2 with V2-S3 (the resolved merge scratch/v2-s3-with-v2-s2 8183e20), then V2-L3, then STV-1. Resolve WP01's hot-file hunks (pilot.html lazy metas, LICENSE-MANIFEST, test_pilot_static.py). Give V2-INT each commit with its tests, as local branches train/dv7-* and patches in pkgs/TRAIN/.
- SS-2 becomes **CIQ**. Run ci.sh (CI_PRIORITY=2) on each TRAIN commit in order and on V2-INT's prepared slices, keep the CI queue moving, and post green or red per commit with the BROKEN lines.
- SS-3 becomes **DATA**. Work on the drone-view side with V2-S2: the imagery publish step (the imagery/current.json PR, and the explore-code unpack workflow patch for the coordinator); V2-L3's lidar-import PR; budget checks against docs/BUDGET.md.
- SS-4 becomes **QA-B**, V2-QA's partner. For every pushed preview, read the drone-view-browser runs, one dispatch at a time and never cancelling one. Diff reds against the baseline with IG5's dvb_diff.py, and draft each pointer ruling (the named reds) for the coordinator.
- SS-5 becomes **GE**. Work on globalgrid2050: check that 202612070939 (Glide) is served; run the WebKit walk check on 202612070220 and 202612070939 (dispatch drone-view-browser with walk_build); keep the #253 guard green. Promoting latest/ or changing the homepage is the owner's call, so only prepare it.
- SS-6 becomes **OWNER-Q**. Keep SW/ops/OWNER-QUEUE.md: every open owner decision as one plain-text question with a recommendation and its source, so either chat can ask one at a time. Start with TF2-4 (pending now), H23 linear stick, the Apache grant covering the 7 Dec Grid Explorer lines, Pages for drone-view, promoting Grid Explorer latest/, PF1's budget count, the governor stepping, the unknown-voltage colour, and V2-L2's unfinished ledger entry.
- SS-7 becomes **HANDOVER**. Keep HANDOVER.md sections 2 and 3 true, and keep SW/pkgs/INDEX.md (each package's state). Check that every READY package and report is in Neural.
- SS-8 becomes **RELEASE**. Prepare the CVAA PR 12 re-cut: one commit stamped with date -u, as a PR in cvaa, with the matching cosmic pin package. Keep IG5's workflow patch and V2-S2's workflow patch ready for the coordinator's push after the DV6 pointer move. Write the release checklist into trains/7.md.
- SS-9 becomes **LIAISON-2**, LIA-1's partner. Until LIA-1 starts, watch ops/RELAY-TO-OLD-CHAT.md every 5 minutes, write a "received" ACK for any N-message within 10 minutes, and pass it to the coordinator. Write the old chat's heartbeat line every 30 minutes.
