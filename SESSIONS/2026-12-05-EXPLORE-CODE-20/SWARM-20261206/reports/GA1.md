# GA1: the owner's preferred V9.216 composition with base-path, the Drone View hand-off, and the promotion

## Result (00:00Z, 7 Dec)
- **PR #175 (preview, draft): generation 202612062335.** It is preview 202612040127 (V9.216: 19 cartridges and 53 runtime pins byte for byte), plus three modules:
  - base-path (202612060240), straight after streaming-parquet-bridge, as in live 202612061623;
  - the Drone View hand-off (202612061920, from #174), after the last V9.216 cartridge;
  - sheet-above-dock (202612062335, new).

  Link once published: https://gridatlas.globalgrid2050.com/atlas/v/202612062335/

  202612062305, the same composition without sheet-above-dock, stays in the branch as an earlier preview.
- **PR #176 (promotion, draft, stacked on #175): generation 202612062355,** which is 202612062335 promoted unchanged as its own generation, as #172 did. Release commit `1127f012` changes only atlas/current.json and STATE.md.
- **Way back:** `git revert 1127f012` (or its merged sha). Live returns to 202612061623. I rehearsed it: afterwards the pointer and STATE are byte-identical to main, and the gate exits 0.
- **How the PRs combine:** #175 contains #174's commits unchanged, so they merge in either order.

## Why sheet-above-dock
On a phone a card arrives minimised as a bottom sheet. V9.216's compact dock was drawn over that sheet, so the "3D" could be seen but not tapped. The module reserves the dock's height as a bottom inset for the sheet. The dock is not moved, hidden or shrunk.

## Checks
- **PR gate:** exit 0 on both branches, and after the rehearsed revert.
- **Proofs:**
  - every one of the 22 cartridges is SHA-256 verified;
  - every record is carried exactly from its source;
  - the new module is tested in node:vm;
  - the base-path suite gives 23 pass and the hand-off suite 10 pass;
  - run-current: 22 proofs pass.
- **Browser at 390x844, Chromium with touch, local:**
  - Drone View: 9 of 9 PASS. The substation and arrival cards each show "3D", and each was tapped at its own coordinates and reached the Drone View address. Back works.
  - View menu: PASS.
  - Base-path: active at the domain (3 fetches and 2 XHRs rewritten).
  - Offtakers timed out at 15 s on this machine, on live main as well. That is the environment, not the preview.
  - REPD DuckDB could not run here.

## To make the promotion pass the gate
- I added 13 generation-matched proofs for V9.216 cartridges that never had one (`tools/proofs/carried-cartridge.mjs`).
- Five older proofs now accept the new live state. Three of them pinned the V9.197 pointer blob, which had already stopped holding on main since #172.
- verify-compose now accepts `Promise.allSettled([` for the gazetteer's parallel lanes.

## Pylons
Neither GridAtlas generation draws pylons. The pylon animation is Drone View's: it reads ventusltd.github.io/gridatlas/, which has redirected since the CNAME commit. 172 did not cause it.

## Not done
- No owner acceptance is recorded.
- Not checked on a physical iPhone.
- I cannot change draft status with REST; the coordinator runs `gh pr ready` and merges.
- Lesson S15 is committed at school/GA-S15.md.
