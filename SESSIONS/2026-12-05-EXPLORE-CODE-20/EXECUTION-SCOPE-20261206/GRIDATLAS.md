# GRIDATLAS lane scope (4 packages)

Written 2026-12-06, about 15:35 Europe/London. Read-only: no repo edits, no commits, no pushes.
Repos: gridatlas `/home/claude/gridatlas` (AGENTS.md binding), homepage `/home/claude/globalgrid2050-homepage`, cosmic `/home/claude/cosmic` (diffs only, via integrators).

## Goal

GridAtlas loads fully at https://gridatlas.globalgrid2050.com (lightning REPD rows and offtakers included), Drone View reads GridAtlas data from that host without redirect or CORS failures, the two waiting draft PRs (#168, #169) are ready in a stated order, the homepage deploy is green again, and a future data release carries line/cable tags. Everything lands as draft PRs the owner merges.

## Current state

### Verified (checked in this session)

- gridatlas origin/main = `98b5004c` "Create CNAME"; `CNAME` = `gridatlas.globalgrid2050.com`. Live composition is still generation 202611222343 (V9.197), 9 cartridges; `STATE.md` matches.
- The base-path work is NOT committed, NOT pushed, and has NO PR. It sits as untracked files in `/home/claude/gridatlas` on local branch `preview/custom-domain-base-path` (same commit as main):
  - `atlas/modules/202612060240-base-path.js` (7,159 bytes)
  - `atlas/manifests/202612060240-composition.json`
  - `atlas/v/202612060240/{current.json,index.html}`
  - `tools/custom-domain/{base-path.test.mjs,base-path-browser.py,inventory.mjs}` plus a stray `__pycache__/` that must not be committed
  - `tools/proofs/202612060240-base-path.proof.mjs`
- `node --test tools/custom-domain/base-path.test.mjs`: 23 pass, 0 fail. `node tools/proofs/202612060240-base-path.proof.mjs`: passes (10 cartridges hash-verified, production blobs unchanged).
- The browser test is NOT passing: `/tmp/vk/cname91/browser-chromium.log` ends in `Locator.count: Target crashed`, exit 1 (`base-path-browser.py` line 161). `/tmp/vk/cname91/duckdbg.py` is the earlier agent's unfinished probe of DuckDB `read_parquet` on the domain URL. Vendored browser assets for offline runs are in `/tmp/vk/cname91/vendordir/` (DuckDB wasm/workers, MapLibre).
- Cause of "Load failed", from the earlier agent's notes (`/tmp/vk/neural/outbox/CNAME-91.md`, relayed to neural issue 133): `atlas/modules/202610291043-uk-lightning-overlay.js:216-229` fetches `https://ventusltd.github.io/gridatlas/data/repd_v9_manifest_202608290716.json` and throws on any redirected response, then runs DuckDB `read_parquet` on the same old address; the offtakers overlay does the same through XMLHttpRequest with a `responseURL.startsWith` check. Both cartridges are hash-pinned and immutable, hence the separate rewrite module.
- PR #169 (`preview/gridnav-navigate-gatlas` @ `2544b594`, base `main`, draft): mergeable, state `clean`; twin, cartridge-gate, size-guard, dc-browser-smoke all success. 8 files, all additive (`atlas/v/202612061500/`, `atlas/modules/202612061500-gridnav-navigate.js`, `atlas/modules/gridnav-core.js`, manifest, `tools/gridnav/`, proof). It branches from main at the CNAME commit and does not contain the base-path module.
- PR #168 (`engineering/pilotnav-v9224` @ `c7c463a2`, draft): base is `engineering/claude-kuiper-v9223-rc`, NOT main. Mergeable, state `unstable`. One failing check: `pilotnav-v9224-browser (webkit)` (run 47597861481, job 145918982477). Log lines: `KUIPER mobile matrix FAIL webkit 202612060150 [... "page errors"]` at all four viewports, and `FAIL: message still claims return to start is on after it was turned off`. Chromium job and both kuiper-r05 pairs pass. The branch is 90 commits ahead of main and does not contain the CNAME commit. Merging #168 as it stands changes nothing on the public site.
- Precedent for publishing an engineering build: PR #162 (non-draft, base main, "Publish immutable V9.222 development preview, additive only") is still open.
- cosmic origin/main `3d7d81d`: `tools/explore/theme/pilot.js:579-592` rewrites the old host to `https://gridatlas.globalgrid2050.com/` and falls back to the old host once. Old-host strings that do not pass through that rewrite remain in `pilot-estate.js:793`, `pilot-subfind.js:31`, `pilot-lightning.js:59` and `:681` (links and receiver addresses), and `gridnav-core.js:329` already uses the new host.
- Homepage: "Deploy static homepage to GitHub Pages" has failed on every push since 2026-12-05 00:08Z (6 runs, latest `cba43d2`, run 47642999286). The failing step is "Validate version catalogue"; all later steps including the deploy are skipped. Reproduced in a scratch copy: `python3 scripts/build_homepage_fallback.py` changes 3 lines of `index.html` (the GridAtlas catalogue row still links `atlas/v/202612021205/`; `data/homepage.json` says operative release `202612040127`), so `git diff --exit-code -- index.html` fails. `releases.py validate` passes and the 30 unit tests pass. Both preview directories exist on gridatlas main.
- Line/cable tags: the atlas-v9 release files `atlas/releases/202608300453-atlas-v9/data/grid_{66,132,275,400}kv.geojson` have the source tags stripped (LINES3D finding, `/tmp/vk/hwy/LINES3D/READY` lines 9-24). The v7 source files keep them; overhead or cable is decided by `power=line` or `power=cable`. Cable counts recorded there: 66 kV 414, 132 kV 1,445, 275 kV 365, 400 kV 415.

### Assumed or unknown (not checkable from this sandbox)

- Both `gridatlas.globalgrid2050.com` and `ventusltd.github.io` are blocked by the sandbox proxy (403), and the GitHub Pages settings API is blocked. So these are unknown: whether HTTPS is issued and enforced on the custom domain, what the old address answers with (status, `Location`, `Access-Control-Allow-Origin`), and whether cosmic `3d7d81d` actually fixed Drone View live.
- The Pages build log quoted by the earlier agent showed `http://gridatlas.globalgrid2050.com/` (plain HTTP). If HTTPS is not enforced, a redirect from the old HTTPS address to an HTTP address would be blocked by browsers as mixed content. Likely, unproven.
- The homepage step `scripts/fetch_active_pages.py --check` runs after the failing line and needs the network; its result is unknown. `config/active-pages.yaml:34` and `scripts/release_gridatlas.py:41` still name the old GridAtlas address.
- The exact cause of the #168 WebKit page errors is not diagnosed. WebKit runs only in CI.
- Because the homepage deploy has been skipped since 5 December, homepage changes since then (including the Drone View section 14) are presumably not live.

## Work packages

### GA-1: Finish and ship the custom-domain base-path fix

- Files owned: `atlas/modules/202612060240-base-path.js`, `atlas/manifests/202612060240-composition.json`, `atlas/v/202612060240/**`, `tools/custom-domain/base-path.test.mjs`, `tools/custom-domain/base-path-browser.py`, `tools/custom-domain/inventory.mjs`, `tools/proofs/202612060240-base-path.proof.mjs`. For the promotion PR only: `atlas/current.json`, `STATE.md`, one new promotion manifest under `atlas/manifests/`. Single owner of `atlas/current.json` and `STATE.md` across all lanes.
- Inputs: untracked files listed above; `/tmp/vk/cname91/` (crash log, `duckdbg.py`, `vendordir/`); `/tmp/vk/neural/outbox/CNAME-91.md`.
- Steps:
  1. Read `STATE.md`, `atlas/current.json`, `git status`. Delete `tools/custom-domain/__pycache__/`.
  2. Fix the browser test. Find why Chromium crashes during the DuckDB step in `domain` mode (start from `duckdbg.py`: `SELECT 42`, registered buffer, then `read_parquet` on the domain URL; check that the route handler answers range requests with correct `Content-Range`, `Accept-Ranges` and length). Decide whether the crash is a harness fault or a module fault and fix the right one. If WebAssembly cannot run in the sandbox, say so and move the browser run to CI.
  3. The test must cover, at both bases (`/gridatlas/` and domain root): lightning REPD rows load, offtakers load, the `/uk_renewables_pipeline/` deep link goes to globalgrid2050.com, and a control run of the unmodified live composition at the domain root still shows the failure.
  4. Add a CI job that runs unit test, proof and browser test (Chromium and WebKit).
  5. PR A (draft, base main): the additive preview only. Production pointer untouched.
  6. PR B (draft, base = PR A branch): promotion. Update `atlas/current.json` to add the `base-path` cartridge after `streaming-parquet-bridge`, regenerate `STATE.md` with `node tools/scope/loop.mjs state` in the same commit, run `loop.mjs lint`, prove `state --stdout` equals `STATE.md`.
- Acceptance: unit 23+ pass; proof passes; browser test passes in Chromium and WebKit in CI at both bases; control run reproduces the failure; lint clean; PR bodies list files changed and state that nothing was merged or deployed.
- Dependencies: none. Blocks GA-3.
- Risk: the fetch/XHR/SQL rewrite sits in front of every data request, so a fault breaks the whole map; the module is the identity on the old address, which limits the blast radius. Promotion is the first live composition change since 22 November and needs owner acceptance.

### GA-2: Live address probe (CORS, redirect, HTTPS), Drone View host hand-off, homepage check

- Files owned: gridatlas `tools/custom-domain/live-probe.mjs` and `.github/workflows/custom-domain-live-probe.yml` (new); homepage `index.html` (regenerated), `config/active-pages.yaml`, `scripts/release_gridatlas.py`, `tests/test_release_gridatlas.py`; hand-off file `/tmp/vk/scope/out/GRIDATLAS/cosmic-ga-host.diff` (not applied by this builder).
- Inputs: cosmic `tools/explore/theme/pilot.js:579-592` and the URL lists in `pilot-grid.js`, `pilot-graph.js`, `pilot-repd.js`, `pilot-vicinity.js`, `pilot-lightning.js`, `pilot-subfind.js`; the PARQUET lane status for DuckDB range needs.
- Steps:
  1. Probe script, run by GitHub Actions (manual trigger plus on push to main) because the sandbox cannot reach either host. For each data file Drone View and GridAtlas read (grid line files, substations, REPD manifest and Parquet, UKPN secondaries Parquet, lightning, offtakers), on both hosts, with `Origin: https://code.globalgrid2050.com`: record status, each redirect hop and its scheme, `Access-Control-Allow-Origin` on every hop, `Accept-Ranges`, a 1 KB range request result, and content type. Print a table; fail if the new host is not HTTPS 200 with CORS and ranges. Anything not measured is printed as "unknown".
  2. Draft PR on gridatlas (tools and workflow only; no `atlas/` files).
  3. Write the cosmic diff for the integrator: route the remaining old-host receiver and link strings (`pilot-estate.js:793`, `pilot-subfind.js:31`, `pilot-lightning.js:59,681`, and the per-module `|| 'https://ventusltd.github.io/gridatlas/'` defaults) through `PILOT.data.GA`. Decide from the probe table whether the one-shot fallback to the old host can ever succeed; if not, recommend removing it and say why.
  4. Homepage: run `python3 scripts/build_homepage_fallback.py`, commit the 3-line `index.html` change, run the full "Validate version catalogue" command list locally, run `fetch_active_pages.py --check` in CI. Update the GridAtlas live address to the custom domain in `config/active-pages.yaml` and `scripts/release_gridatlas.py` only if the probe shows HTTPS is good; otherwise leave it and note it. Do not rewrite historical release URLs in `data/homepage.json`. Draft PR on the homepage repo.
- Acceptance: probe workflow run attached to the PR with the full table; homepage PR shows "Validate version catalogue" green; cosmic diff applies cleanly to `/tmp/vk/hwy/wt` and to origin/main.
- Dependencies: none for the probe and homepage; the cosmic diff is handed to the cosmic integrator.
- Risk: the homepage deploy, once green, publishes six commits of backlog at once; the builder lists them in the PR body so the owner knows what goes live.

### GA-3: PR #169 and PR #168 readiness, and their order

- Files owned: branch `preview/gridnav-navigate-gatlas` (the 8 files of #169) and branch `engineering/pilotnav-v9224` (the #168 delta over V9.223: `atlas/v/202612060150/**`, its modules, manifest and tests), plus a new publish branch `preview/v9224-<generation>`.
- Inputs: `/tmp/vk/hwy/GATLAS/` (`pr-body.md`, `wt`), `/home/claude/ga-pilotnav`, CI run 47597861481, GA-1's module, lead decision 6 in `/tmp/vk/hwy/LEAD-DECISIONS.md`.
- Steps:
  1. #169: check whether the preview at `atlas/v/202612061500/` works at the domain root. It is built on the live composition, so without the base-path module its lightning and offtakers rows fail the same way. Cut a follow-up generation that adds the base-path cartridge (do not edit the published 202612061500 files), re-run its proof and `tools/gridnav/gridnav-browser.py`, update the PR.
  2. #168: reproduce the WebKit failure from the CI log, fix it in a new commit, or record it as a known open defect with the exact test name. Do not weaken the test.
  3. #168 is stacked on #164, which is stacked on eleven more draft PRs back to #147. Prepare a separate additive publish PR to main in the style of #162, containing only the frozen `atlas/v/<generation>/` preview with the base-path cartridge included, with the production pointer untouched.
  4. Write the merge order and the reason for it into both PR bodies.
- Acceptance: #169 green and loading lightning and offtakers at both bases in its browser test; #168 WebKit job green or the defect stated in the PR; the publish PR passes cartridge-gate, size-guard and twin; no change to `atlas/current.json` in any of them.
- Dependencies: GA-1 PR A (needs the module's final bytes and hash).
- Risk: WebKit only runs in CI, so each attempt costs a CI round; the V9.224 stack is large (244 files against main), so only the frozen preview goes to main.

### GA-4: Export line and cable tags in a future data release

- Files owned: new `tools/release-data/line-tags/**` (build script, test, schema note), a new dated data directory for the tagged line files (not under the existing `atlas/releases/202608300453-atlas-v9/`, which is immutable), one new manifest. No change to `atlas/current.json`.
- Inputs: `/tmp/vk/hwy/LINES3D/READY` (source repo, path, blob ids, the `power=line` or `power=cable` rule, edge cases, counts), the four atlas-v9 line files.
- Steps:
  1. Fix the schema: per feature keep `power`, `location`, `voltage`, `cables`, `circuits`, `operator`, `name`, `ref`, and a derived `placement` of `overhead`, `cable` or `not recorded`. Missing values stay absent, never zero or a default.
  2. Build script that joins v7 tags onto v9 geometry by feature order with the count and voltage-plus-name check LINES3D used; stop on any mismatch.
  3. Measure size and load time against the search/drawing rule in AGENTS.md; report the numbers.
  4. Record source, licence (OpenStreetMap, ODbL) and date in the manifest. Draft PR, data and tools only.
- Acceptance: cable counts equal 414, 1,445, 365 and 415; the 16 and 63 edge cases follow the `power` tag; every feature has a `placement`; test and proof pass; size budget stated.
- Dependencies: none. Consumers (Drone View LINES3D, GridAtlas styling) are later work.
- Risk: the v7 source is a historical snapshot, so the PR must say "public data snapshot, not live". Feature order must match exactly or the build stops.

## Recommended order

1. GA-1 PR A, then PR B (this is what makes the grid load for testers).
2. GA-2 probe PR (can merge any time; it only adds a check), homepage PR.
3. #169 (after it carries the base-path cartridge).
4. V9.224 publish PR from GA-3. #168 itself stays draft in its stack.
5. GA-4 whenever convenient.

## What the owner must tap, in order

1. GitHub, gridatlas repo, Settings, Pages: confirm the custom domain shows the DNS check as passed, then tick "Enforce HTTPS". If the box is greyed out, wait for the certificate and return. Nobody else can do this.
2. Merge GA-2's probe PR, open Actions, run "custom-domain-live-probe", and read the table (or send it back to the agents).
3. Open the base-path preview on a phone at `https://gridatlas.globalgrid2050.com/atlas/v/202612060240/` after merging GA-1 PR A. Switch on Lightning, tap a REPD row, switch on Offtakers. Both should load.
4. If step 3 is good, merge GA-1 PR B (promotion). Reload `https://gridatlas.globalgrid2050.com/atlas/` and repeat the same two checks on the live page.
5. Open Drone View at `https://code.globalgrid2050.com/explore-code/pilot/` and confirm the grid lines and substations appear.
6. Merge the homepage PR; check that the "Deploy static homepage" run is green and the homepage shows the Drone View section.
7. Merge #169 once GA-3 marks it ready; open its preview and try a jump.
8. Merge the V9.224 publish PR once GA-3 marks it ready; open its preview on a phone.
9. Share links with the testers.
10. Later: merge the GA-4 data PR.

Fallback if step 1 or 3 cannot be completed today: in the same Pages settings screen, remove the custom domain (and merge a one-line PR deleting `CNAME`). GridAtlas then serves from the old address as before; Drone View's fallback to the old host covers that case. This is the owner's choice, not a recommendation.

## Out of scope

- Any direct push to cosmic; the Drone View host diff goes to the cosmic integrator.
- Merging, un-drafting, or closing any PR, and the older stack #146 to #167.
- Editing anything under `atlas/releases/` or any published `atlas/v/` directory.
- New GridAtlas features (dark button, Highway styling in 2D, new search).
- DNS changes and Pages settings.
- Rewriting historical GridAtlas URLs in the homepage catalogue.
