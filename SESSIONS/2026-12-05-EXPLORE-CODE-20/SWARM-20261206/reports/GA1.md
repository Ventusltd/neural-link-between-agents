# GA1: preview of the owner's preferred V9.216 composition with base-path (and Drone View), plus its promotion

## What was built
- **Preview generation 202612062305**, PR #175 (draft), branch `preview/v9-202612040127-base-path`. It is preview 202612040127 (V9.216: all 19 cartridges and 53 runtime pins byte for byte), plus two modules:
  - the base-path module (202612060240), straight after streaming-parquet-bridge, as in live 202612061623;
  - the Drone View hand-off module from #174 (202612061920), placed last, after g203-compact-panel. The coordinator asked for it.

  Production files are untouched. Preview link once merged and published: https://gridatlas.globalgrid2050.com/atlas/v/202612062305/
- **Promotion**, PR #176 (draft), branch `preview/v9216-base-path-drone-view-promote`, stacked on #175. It has two commits:
  1. Gate and proofs:
     - 13 generation-matched proofs for V9.216 cartridges that never had one (shared body `tools/proofs/carried-cartridge.mjs`);
     - 5 older proofs now accept the new live state;
     - verify-compose accepts `Promise.allSettled([` for the gazetteer.
  2. The release commit: only atlas/current.json and STATE.md change. The pointer is written from the manifest by deriveCurrent.

  Way back: `git revert` of the release commit returns live to 202612061623.
- **How #174 fits:** #175 contains #174's two commits unchanged, so the PRs merge in either order.

## Checks
- `node tools/ci/pr-gate.mjs --base origin/main` exits 0 on both branches.
- The proof of 202612062305 runs the base-path unit suite (23 pass) and the hand-off unit suite (10 pass).
- Phone-size browser check (390x844, Chromium, local; the live hosts and CDN are blocked here):
  - The composition loads at both addresses.
  - The base-path rewrites happen.
  - The Drone View View-menu item passes.
  - **The card "3D" control FAILS on V9.216: the compact dock covers the minimised card bar.** Fixing it needs a new module and a new generation cut.
  - Offtakers timed out at 15 s in this sandbox, on the preview and on live main alike. REPD DuckDB could not run here.

## Pylon question
Neither GridAtlas generation draws pylons. The pylon animation belongs to Drone View (cosmic pilot-grid.js and pilot-lines3d.js). Drone View reads its grid data from ventusltd.github.io/gridatlas/, which has redirected since the CNAME commit (98b5004c). 172 did not cause it.

## Not done
- #175 is not marked ready: REST cannot change draft status, and the card defect above stands.
- Not checked on a physical iPhone.
- No owner acceptance is recorded.
