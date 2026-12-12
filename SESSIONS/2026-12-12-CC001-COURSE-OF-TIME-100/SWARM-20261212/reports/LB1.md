# LB1: library shelf (CC-001 / Course of Time, 12 Dec 2026)

**Goal.** Keep the estate's own pinned, fingerprinted copies of open-source map, geometry, tile, image and text-recognition libraries, so that the walking satnav can work offline and does not depend on a public CDN.

**Where it was built.** `Ventusltd/satnav` is one of the ten repositories that hold road data under the CC-001 road federation manifest, so it was left alone. The shelf was built on a local branch, `engineering/cc001-cot-library-shelf`, of `Ventusltd/satnav-training-`. That repository is not in the manifest; its main branch held only a licence and a README. Nothing was pushed. The coordinator chooses the repository and pushes.

**Contents.**
- 23 libraries, 97 files, 41.5 MB. The largest file is 14.8 MB.
- Every tarball's sha512 matched the npm registry before it was unpacked.
- No package scripts were run.
- Licences are MIT, ISC, BSD-3-Clause and Apache-2.0, each with its licence file.
- `vendor/SHELF.json` records each file's sha256.
- `vendor/verify.py` passes, and it fails when a byte changes.

**Left out, with reasons.** Copyleft packages (owner to decide), unclear model licences, and bundles whose dependency notices were missing.

**First use.** A change for the GridAtlas integrator loads proj4, hyparquet and fzstd from GridAtlas's own origin, checking each file's sha256 before it runs. Today these three come from a public CDN with no pin. It adds new files only, about 400 kB. Results:
- Node test: 5 pass / 0 fail / 2 skip as CI would run it.
- With the shelf and real public road cells: 7 / 0 / 0. The walking route result was identical to the current build's.
- In Chrome, with the CDN blocked, the three libraries load.
- Not run: a full route in a browser, WebKit, or any handset.

**Finding.** The same proj4 bytes give eastings that differ by about 6e-11 m between Chrome 158 and Node 22. Coordinates should be rounded before they are hashed or compared across devices.

**Also delivered.** An assessment of open routing code to use as a reference and as a second opinion in tests:
- the Valhalla WebAssembly build: MIT;
- omt-router: AGPL, not taken;
- osm2streets: Apache-2.0.

Evidence links: public GitHub only once the branch is pushed.
