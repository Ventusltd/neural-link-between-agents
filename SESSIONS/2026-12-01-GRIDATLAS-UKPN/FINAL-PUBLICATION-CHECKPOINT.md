# GridAtlas V9.198 — publication checkpoint, 1 December 2026

Ownership: Neural Link #110, comment 7309254715. PR #131 remains draft. Main manifest V9.197 generation 202611222343, base 745196e9ba29fd7e81161e6fa8e95ee16cd070ee. No GridAtlas production pointer or shell changed.

## Independently inspected predecessor evidence
Exact head 655be27d607612b3a767e1408c80e87002f8f2b1, run https://github.com/Ventusltd/gridatlas/actions/runs/46626498629. Actual jobs 142569505174 (WebKit), 142569505711 (Chromium), 142569505741 (cartridge), 142570632491 (network twin) read back. 27/27 cartridge gates, 7/7 preservation, 17 UKPN assertions, 2/2 UKPN network twin and 11/11 REPD twin. Chromium startup/hydration 755/5236 ms portrait, 620/5088 landscape; WebKit 1832/3879 and 893/3868. One archive request of 2,068,796 bytes per viewport. Below threshold no acquisition; legacy OSM disabled. Browser evidence is hosted emulation, not physical iPhone.

Pinned archive source revision 2502549fed826106c70865047a540a170dd68919, SHA256 c75933d86f4872a5f54712c0a945c283bb9038323a2ae9567df51ba3ce1b75c5. 74,719 source rows, 74,712 distinct transformer FLOCs, 56,309 sites, 54,558 located, 1,751 unplaced, seven duplicate FLOC groups no cross-site conflicts. No location inferred. Historical OSM has zero exact identity matches. Twin independently reproduced five bytes-identical outputs; compilation 64.391/64.435 s. Source as at 27 Nov 2025, CC BY 4.0.

| Artifact | Bytes | SHA256 |
|---|---:|---|
| GeoJSON (audit only) | 20793192 | b653eb5575903de1499d8d4baaa72f4947114bdcc9d98e62887804bfaba62f1e |
| Map-ready Parquet | 870439 | 32cb071845049e6955421baa31d59799f5e4c8a24d07271cca01f3833f644991 |
| All transformer rows Parquet | 3930813 | 3c55aeebd0a92cee6fc53d4a13a99de3faf431565832c4dce1e513599fcf0c7e |
| Canonical sites Parquet | 770997 | 725fb0c1ab078360b1b09326ab0d91bc00d7f03e4bec8c2a467debc537f7978e |

## New changes
PR head cf8ca53fd2550965f7bd742d4d62302a8b984c8e, https://github.com/Ventusltd/gridatlas/commit/cf8ca53fd2550965f7bd742d4d62302a8b984c8e. Seven files updated atomically: native-layer source, identical built module, static and browser proofs, current pointer in candidate branch, composition manifest and dated candidate pointer. New module 13,003 bytes SHA256 182bdd4ea1b014317cb656bac573ec09db3b42ae7da3a538e0690c5f5084c4ce. Adds native popup augmentation with grouped transformer FLOC/windings/ONAN/operating voltage source values, attribution and zoom-16 detail gate. No name guessed; FLOC retained. Source variants retained, no available-capacity inference. Tests add all-site transformer identity check, real browser click, summary/detail transitions and repeated zoom 6/11/13/14/15/16/18. New CI https://github.com/Ventusltd/gridatlas/actions/runs/46634264820 size guard passed, other jobs in progress at readback. No new card or browser pass claimed.

Data Grid GB commit f143cc2596fdfee153de6c9d94502ed9a1e4ab7c introduces .github/workflows/ukpn-secondary-columnar.yml, pinned compiler and DuckDB 1.3.2, twice-built products compared to audited hashes, immutable generation ukpn-secondary/202612010912 with three Parquet files and provenance only. No GeoJSON duplication. Workflow https://github.com/Ventusltd/data-grid-gb/actions/runs/46634451612 in progress at readback. No partition publication claimed until actual remote files and hashes confirmed. Workflow's push does not force or overwrite existing generation.

## Release blockers / next action
1. Inspect exact latest hosted jobs, resolve browser click or layout failures, validate detail units from source metadata before assigning units. Card currently stores detail values in map payload as a provisional approach; quantify the added memory and decode cost. The actual browser still uses archive, not newly published Parquet. Preserve native engine, prefer separately queried detail rows and bounded map-native delivery if necessary.
2. Verify data workflow result, resulting commit and served file hashes, pin data generation; implement and measure browser Parquet vs archive (including transferred bytes, decode, render, memory, restricted bandwidth, rapid pan, interrupted requests, orientation and actual viewport clicks). Existing native source is intentionally cached; render suppression is proved but memory/resource reclamation is not.
3. Run CVAA/predecessor acceptance including skipped browser suites as relevant; confirm exact-head state parity, source, preservation and release sequencing. Local Git DNS unavailable and DuckDB not installed; local clone/build not performed. 
4. GlobalGrid2050 homepage accessible from web snapshot, but served current.json could not be retrieved; homepage version label may lag. Verify live pointer and release route using real served requests before promotion. No public V9.198 URL claimed. Current established entry https://ventusltd.github.io/gridatlas/atlas/ is not a new-candidate acceptance link.
5. Only after all gates pass, re-read main, mark ready, merge with expected head, verify Pages build and served assets. Preserve V9.197 generation https://ventusltd.github.io/gridatlas/atlas/v/202611222343/ as rollback: restore exact prior current.json and regenerate STATE.md together using scope tool, no historical mutation. Physical iPhone test remains owner acceptance, not hosted WebKit.

Store once. Load selectively. Render selectively. Reuse universally.
