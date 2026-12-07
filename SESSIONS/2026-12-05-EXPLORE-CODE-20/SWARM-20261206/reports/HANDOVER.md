# HANDOVER role (COORD-INT, was SS-7): state at hand-back, 11:20Z 7 Dec (machine clock)

- HANDOVER.md sections 2 and 3 and its first line are current to 11:17Z. The latest put is 634c0532; the others were
  1ac84525 and 7d7199f1. Every put left sections 0, 1 and 4 onward byte-identical.
- SW/pkgs/INDEX.md is created and current to 11:17Z (7462eee8): 21 lines, one per package, each with state, base, head,
  source lane and the next step.
- The gaps for the coordinator are in /tmp/vk/build/HANDOVER/FOR-COORD:
  - V2-L2's ledger record is unfinished;
  - V2-L1's READY.md is missing;
  - V2-L3's cosmic package is not in Neural, and V2-S2 has no folder of its own (its head is only inside TRAIN's diff);
  - V2-INT's slices and the DV6 pointer commit exist only as local branches;
  - pkgs/V2-G and pkgs/V2-S1 lack MERGED lines.
- To resume the role, pull under the lock, run the change-only checker, then edit the two local copies and splice:
  - `flock /tmp/vk/fly/locks/git.lock git -C /home/claude/neural-link-between-agents pull -q --rebase --autostash`
  - `python3 -I /tmp/vk/build/HANDOVER/scripts/check.py <SW> /tmp/vk/build/HANDOVER/snapshot.json` prints only the
    ledger, package and GitHub changes since the last snapshot.
  - Edit /tmp/vk/build/HANDOVER/sections-2-3.md and INDEX.md.
  - `python3 -I /tmp/vk/build/HANDOVER/scripts/splice.py <SW>/HANDOVER.md sections-2-3.md HANDOVER.new.md "<first line>"`
  - Then `neural.py put --replace`.
