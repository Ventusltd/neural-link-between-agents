# SHELL-1: a bulletproof shell and heavy modularisation (owner addendum 65)

Owner, 01:33, verbatim: "Yes make the shell bullet proof and heavily modularise so we can build it"

Aim: Drone View becomes like GridAtlas, a small shell that never changes casually, plus many cartridges that can be added, swapped or rolled back one at a time, so building never breaks what works.

Bulletproof shell:
1. Isolation. Every cartridge's start-up and per-frame work runs inside a boundary. A cartridge that throws is switched off by itself, with a plain line on screen naming it ("Pylons module stopped; the rest is running"), and everything else carries on. Test: inject a throwing cartridge; the HUD, flight and other layers still work.
2. Integrity everywhere. Every script, including lazily loaded ones, carries its SHA-256 (B14's pilot-need.js lines), and a mismatch is refused visibly (GV1).
3. Boots with nothing. The shell alone (page, loader, core) starts, flies and shows the dark navigator grid with zero cartridges. Test it.
4. One door. Cartridges talk only through the PILOT API (register, hooks, events); a lint fails on reaching into another cartridge's state.
5. A shell change is an event. The gate refuses a generation whose shell id changed unless a "shell change" record names the reason and the ruling (the coordinator's or the owner's). Cartridge changes stay routine.

Heavy modularisation (after the freeze, in steps):
6. Map pilot.js (the hot file every lane has had to send hunks for) into cartridges, using IG13's DRONE-VIEW-MANIFEST.json boundary. Move one section at a time; each move keeps the pictures identical on TF8's and ART-1's sheets (including the dark navigator column) and keeps every test green. No rewrite.
7. ENGINE-1 (grid-engine.mjs) is itself a cartridge behind the same API, and the views and layers panel lists cartridges as views and layers.

Tonight: the design note (school/SHELL-1-DESIGN.md) and the isolation boundary, the zero-cartridge boot test and the shell-change gate as packages, not in the 03:00Z freeze unless trivially safe. Lead: IG6. Rules: GRIDATLAS-WAY.md, preservation, nothing removed, previews first.

## Addition 01:45Z (addendum 66): build it in Ventusltd/drone-view
The modular shell and cartridges are built in the new repository Ventusltd/drone-view (contract: its AGENTS.md; budget: docs/BUDGET.md, below 1 GB), not by rewriting cosmic. Start from the current Drone View files vendored verbatim with cosmic@sha as the first cartridge set (photon rule), wrap them in the shell, then expand individual functions as separate cartridges. Cosmic's Drone View and its generations stay exactly as they are. Pull requests only in drone-view; the coordinator merges.

## Correction 01:50Z (owner 01:39: "Cosmic is also fine use your judgment / I just didn't want to fill up globalgrid2050 repo")
Coordinator's judgement: the modular shell and cartridges stay in cosmic, where the live pointer, sealed generations and gate already are (one deploy path, the GridAtlas way). Ventusltd/drone-view holds the heavy data: the Parquet and DuckDB search plane (DATA-1) and LiDAR products (LIDAR-1), within its 1 GB budget. The 01:45Z addition is superseded for code.
