# The "shell change" record for SHELL-1a's pointer move (prepared by SHELL-2; SHELL-1c's format)

SHELL-1a changes pilot.js, so it changes the shell id. Once SHELL-1c is in the tree that makes the pointer, the move that
takes SHELL-1a live is refused without this record. drone_seal.py writes the record itself, with from and to read from the
old pointer and the new manifest. A person supplies only the reason and the ruling. **The ruling is the coordinator's to
give.** Nobody has ruled yet. Before the move, the coordinator records the ruling in ops/LIVE-LOG.md (pointer rule, 01:30Z).

## The record, as drone_seal.py will write it into pilot-live.json
```json
"previous_shell": "863dadc67001c95d",
"shell_change": {
  "from": "863dadc67001c95d",
  "to": "8d63060c62111fa9",
  "kind": "change",
  "reason": "cartridge isolation boundary (SHELL-1 a): a cartridge that throws while it starts, or 3 times in 10 s, is switched off by itself with one plain line on screen and the rest runs; a cartridge may name itself (PILOT.module title)",
  "ruling": {"by": "coordinator", "note": "<the coordinator's ruling, e.g. the LIVE-LOG line>"}
}
```
- **from** = 863dadc67001c95d is the shell live now: Drone View 5, generation 202612070246-a6ce9a7, live since pointer commit 5e6c11a. The pointer names that id, and it equals my measurement. If 4b were brought back first, from would be 8dd0c581b38fc0d7.
- **to** = 8d63060c62111fa9 is the shell of 6a0a960 with SHELL-1a, as on pkg/SHELL-1a-dv5 ccb6bf8 and pkg/SHELL-2 51db00f; pilot.js has not changed since 7329b35. If the next slice also changes pilot.js, pilot.css or gridnav-core.js (TF15's panel, A6, a pilot.js split step), **to** will be that slice's shell. drone_seal.py computes it, so nothing here needs editing; the reason should then name every shell change in the slice.
- **How these ids were measured.**
  - Each was computed exactly as drone_seal.py seal does: SHA-256 over the served core files. The script is /tmp/vk/build/SHELL-2/scripts/shell_id.py.
  - The method reproduces live 4b's id 8dd0c581b38fc0d7 from 05bac4e.
  - Other shells: 4c a3a7650 = 947ede2229da5ebe; Drone View 5 6a0a960 = 863dadc67001c95d. The 1c test fixture built from the DV5 theme found 863dadc67001c95d on its own.

## The command (run by whoever makes the pointer, after the ruling)
```
python3 tools/explore/ci/drone_seal.py live --generation <the next slice's generation id> --check <its check record> \
    --shell-change "cartridge isolation boundary (SHELL-1 a): a cartridge that throws while it starts, or 3 times in 10 s, is switched off by itself with one plain line on screen and the rest runs; a cartridge may name itself (PILOT.module title)" \
    --ruling-by coordinator --ruling-note "<the ruling>"
python3 tools/explore/ci/drone_seal.py state --write
# commit tools/explore/theme/pilot-live.json and tools/explore/theme/pilot-state.md, nothing else
```
- The check record comes from the preview-check job log, through pointer_from_log.py (3573627, IG6-log), or from drone_preview.py.
- **The way back** is `drone_seal.py rollback` (or the drone-view-rollback workflow). It writes its own record (kind "rollback") and needs no ruling. This was proven in the dry run.

## If SHELL-1c had landed before Drone View 5's pointer was made (it did not: 5e6c11a is live)
Then Drone View 5's own move is a shell change too (8dd0c581b38fc0d7 -> 863dadc67001c95d, because DV5 changes pilot.js and pilot.css), and it needs a record:
`--shell-change "Drone View 5 slice (owner addendum 59, VR-1): pylons row, ground views, GridAtlas hand-off, walk here, honesty labels, LiDAR relief; see SW/trains or I3/5.md" --ruling-by coordinator`.
If DV5's pointer is made first, with main's drone_seal.py, take SHELL-1c with 7b1798c: the first cut would stop the next deploy and refuse the rollback (see TO-COORD.md).

## Dry run (real trees, real tools; no network, no browser; synthetic check records; nothing committed)
Script /tmp/vk/build/SHELL-2/scripts/dryrun_record.py. Its output is in /tmp/vk/build/SHELL-2/dryrun/dryrun.json and pilot-live.with-record.json.
1. 05bac4e deployed and made live by main's drone_seal: shell 8dd0c581b38fc0d7.
2. 6a0a960 deployed: preview 202612070300-6a0a960.
3. Drone View 5 made live by main's drone_seal: shell 863dadc67001c95d. No previous_shell or shell_change key.
4. d3e9f6f (DV5 + SHELL-1a/b/c) deployed by SHELL-1c's drone_fast: **published**.
   - On the same pointer and site, IG6's first-cut gate says "the shell changed (8dd0c581b38fc0d7 -> 863dadc67001c95d) and no shell change record".
   - The first cut's rollback is REFUSED.
5. SHELL-1a live:
   - without the record: REFUSED, "changes the shell (863dadc67001c95d -> 8d63060c62111fa9)";
   - with it: the record above is written, gate --site passes, and pilot-state.md shows "- Shell change: `863dadc67001c95d` → `8d63060c62111fa9` (change): ...; ruling by coordinator".
6. Rollback: back to 202612070300-6a0a960. It writes kind "rollback" and gate --site passes. Rollback from DV5's pre-rule pointer also works (kind "rollback").
