# CC-001 road federation verification — 11 December 2026

Generation `a9e6816c7a20` is public. The independent Git readback matched 69,035 Parquet files, totaling 1,633,750,622 bytes, against the producer inventory across all ten payload repositories. The 69,032 geographic parts preserve 59,872 whole cells. The 383 browser index columns and the offline Parquet index cover the same inventory, and each geographic cell has a unique Kuiper key. [Independent readback](audit-2026-12-11T153302.324616+0000.json) · [Per-repository receipts](shards/) · [Original producer handoff](https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7537891268)

The 65,138-byte manifest is pinned to index commit `71025d235b72c3382b08753cff373a7007263dc1` and SHA-256 `f8f374d3c04bfa97b3b3f1c63522b36ea4579b08080da4ea920709d79c18b48e`. [Public manifest](https://github.com/Ventusltd/data-federation-map-for-globalgrid2050-all-repos/blob/71025d235b72c3382b08753cff373a7007263dc1/data/federation_map/datasets/cc001-roads/generation=a9e6816c7a20/manifest.json) · [Fetch descriptor](published-manifest.json) · [Index receipt](index-receipt.json)

Each browser engine verified anonymous commit-pinned transport from the GridAtlas origin for 23 representative objects across all ten shards, 554 objects in the Greater London window, and 338 in the Belfast window. Both engines rejected the deliberately incorrect SHA-256 in the transport control. [Browser transport](cc001-published-receipt-20261211.json) · [Negative test](negative-smoke-receipt.json)

GridAtlas candidate `bc958c725ff870f5e7e157040b8c3e7427de4f4f` produced walking routes on the first attempt in Node, Chromium and WebKit using the public data. The Oxford EPSG:27700 route was 63.888 m and the Belfast EPSG:2157 route was 64.589 m. The browser harness loaded code from the exact candidate commit and fetched the public dependencies and data over the network. [Live Node results](live-route-receipt-20261211.json) · [Exact-commit browser results](cc001-browser-route-receipt-bc958c725-20261211.json) · [GridAtlas draft PR #189](https://github.com/Ventusltd/gridatlas/pull/189)

The same Node and browser checks passed two additional walking routes with independently selected OSM endpoints on opposite sides of a cell boundary. The 52.111 m EPSG:27700 route uses way `1313543191` between cell `(215, 91)` in `roads-national` and cell `(215, 92)` in `pedestrian-walking-routes`. The 63.268 m EPSG:2157 route uses way `864748096` between `(359, 427)` and `(359, 426)` in `cc001-road-data-07`. The source audit matched the length and SHA-256 of each supporting Parquet with the published index and found the same ordered node pair in both source cells. [Seam sources and topology](seams/seam-route-topology-receipt.json) · [Seam browser results](seams/seam-route-browser-receipt.json) · [Seam Node results](seams/seam-route-node-receipt.json)

The opt-in GridAtlas preview passed native map, GPS, stop, boundary and outside-coverage tests in Chromium and WebKit at `543962309f981719804b62ac627e8902908eebb8`. Both engines reproduced a second-journey failure in the same page. The producer retains 4 quarantined source objects, 8 known affected cells and 193 unmapped member occurrences. Field validation, full geographic coverage, passage rights and production acceptance remain open. [Current checkpoint and execution scope](../CC001-EXECUTION-SCOPE-AND-CHECKPOINT-20261211.md) · [Native success receipt](native/native-compose-final-54396230-crossrepo.json) · [Native restart reproduction](native/native-compose-route-receipt-54396230-generated-20261211.json)

## Reproduce the seam inputs and source comparison

Run the seam scripts with PyArrow and PyProj installed from the producer environment. Supply the verified local producer result directory and a checkout of the pinned index generation directory containing `manifest.json` and `columns/`.

```sh
python seams/derive-seam-route.py "$RESULT" "$INDEX" /tmp/seam-route-input.json
python seams/verify-seam-topology.py "$RESULT" "$INDEX" seams
```
