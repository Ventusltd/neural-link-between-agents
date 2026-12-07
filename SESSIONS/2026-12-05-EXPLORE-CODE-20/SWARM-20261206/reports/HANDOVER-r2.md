# HANDOVER role (COORD-INT, was SS-7): state at hand-back 2, 12:05Z 7 Dec (machine clock)

- Kept current to 12:04Z:
  - HANDOVER.md sections 2 and 3 and its first line: b89fab1c. Sections 0, 1 and 4 onward are byte-identical on every put,
    and the history is linear.
  - SW/pkgs/INDEX.md: bbcc8240.
- MERGED lines, on the coordinator's 11:19Z instruction:
  - pkgs/V2-G: 4ac0a421;
  - pkgs/V2-S1: bd133ec5.
  - V2-L2 is left open; OWNER-Q holds it.
- Open gaps for the coordinator are in /tmp/vk/build/HANDOVER/FOR-COORD:
  - V2-S2 has no READY.md, and its newer head 869d8aa is held out of the train;
  - V2-INT's slices exist as local branches only;
  - two workflow patches do the same unpack job (DATA 8909996, V2-S2 8b068a0), so push one;
  - an uncommitted ops/QUEUE.tsv sits in the shared clone;
  - V2-L3's MERGE-ME should name drone-view #13.
- To resume (about 2 minutes a cycle, every 15 minutes; each wait under 10 minutes):
  1. `/tmp/vk/build/HANDOVER/scripts/loop.sh` prints only what changed in the ledger, packages and GitHub. It fetches
     under neural.py's lock with --no-write-fetch-head and reads a git archive of origin/main, so the shared working tree
     is never touched.
  2. Edit /tmp/vk/build/HANDOVER/sections-2-3.md and INDEX.md.
  3. `git show origin/main:<R>/HANDOVER.md > HANDOVER.base.md`, then
     `python3 -I scripts/splice.py HANDOVER.base.md sections-2-3.md HANDOVER.new.md "<first line with time>"`.
  4. `neural.py put --replace HANDOVER.new.md HANDOVER.md` and `neural.py put INDEX.md pkgs/INDEX.md`.
  5. Check that HANDOVER.md's commit before yours is the base you used.
