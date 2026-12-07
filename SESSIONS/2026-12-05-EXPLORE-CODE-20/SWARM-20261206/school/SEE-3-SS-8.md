# SEE-3 SS-8: release plan and risks for STV-1's See Through deep-link slice (short version)

Lane SS-8, study only (orders/SEE-3.md; filed short under orders/COORD-INT.md, owner addendum 80). 7 Dec, 10:40 to 11:10Z, machine clock (= GitHub clock).
Read at: cosmic main 25f97a2 (Drone View 6 preview), the guard kit SW/ops/guard-kit (pkg/L01 974c8cf copy), CVAA 1278b447a7e6 (ci.sh's pin), kuiper-belt 55cd1ee.
Built nothing, pushed nothing outside Neural, ran no ci.sh and no browser. One run of my own: CVAA's inoculate at the pin, --no-write, on a scratch clone of 25f97a2. It gives the same five counts as the guard's log for 25f97a2 (LIVE-LOG 09:44Z).

## 0. The answer in brief

1. The slice can use the existing machinery unchanged, with no workflow change: preview, named reds, the coordinator's ruling, the pointer commit, then the read-back. The condition is that every file it adds or changes is `tools/explore/theme/pilot*` or `test_pilot_*`. Such a change takes the fast path, is sealed, and is tested by drone-view-browser in both engines.
2. No check today exercises a See Through switch, an external deep link, or the way back to a pose. A page whose switch is missing or wrong still passes the preview check, the sheet, the live check and ci.sh. The slice's own test file is the only proof, so its name and contents decide whether anything is proven.
3. No ci.sh check and no CVAA vaccine reads external URLs, link targets or CSP. Drone View has no CSP at all. Two tests hold the lazy-module contract and the first-load budget: test_pilot_static.py in the blocking gate, and test_pilot_browser.py on GitHub, which does not block. Vaccines matter through their headroom: fixed waits stand at 470 of 472.
4. Order of events:
   - DV6's pointer ruling comes first, because the slice is built on DV6.
   - Then the slice goes out as a preview, one push at a time.
   - Nothing is pushed while the slice's own browser run is going. The pointer commit itself would cancel it.
   - Nothing goes into the 12:34Z scheduled rebuild.
5. Link a dated See Through edition, `see-through/202611020012/`, the way Walk here links a dated Grid Explorer build (202612070220). The link target sits outside cosmic's seal and pointer. The undated address is a pointer page that kuiper-belt can move at any time.

## 1. Which checks and vaccines touch the six topics

| Topic | ci.sh and the gate (local, blocks the push) | GitHub (never blocks) | CVAA at 1278b447 |
|---|---|---|---|
| External URLs | test_pilot_static.py:176 checks hosts in pilot*.js and pilot.html against ALLOWED_HOSTS; `ventusltd.github.io` is already listed (line 31, for "GridAtlas published data"). The page may not carry external script or style tags. | test_pilot_browser.py:146 and :278: with ?offline=1, no request to any other host, at load or in each module's smoke test. | None reads URLs. |
| Link checking | Nothing follows a link. | test_pilot_fuse_page.py: the GridAtlas round trip against a stand-in page. test_pilot_walkhere.py: the Grid Explorer address and the #at way back, in node. | trillion-loop D9 looks for a file that fetches, follows links and is named in a workflow. In cosmic, drone_preview.py is that file, so D9 never fires. |
| CSP | None. No CSP meta or header anywhere in tools/explore. | None | None |
| No-network tests | ci.sh has no browser and no network. Its Playwright stub is `raise ImportError` (ci_lib.py:386), and pilot_gate.sh uses the same stub. | Suites abort every non-local host and run with ?offline=1. | None |
| Lazy-module contract | test_pilot_static.py: a lazy module is named once in a meta and never tagged. headless test_pf1_phone_budget.mjs. The seal adds data-integrity to each lazy meta. | test_pilot_browser.py:160-224: moments, registration, nothing loaded early. | None |
| First-load budget | test_pilot_static.py:241: 1,200,000 bytes at first load, 300,000 per file. | None | None |

Vaccines that can stop the push through their counts. On 25f97a2 each count is shown against its baseline in ci_cvaa_baseline.tsv; a count over the baseline means RED and the guard refuses:
- browser-tests-wait-on-condition: 470 of 472.
- unknown-never-zero-in-code: 9 of 12.
- nearest-tap-wins-across-layers: 1 of 1.
- trillion-loop: 34 of 34. This count is structural: at most 7 lines per defect kind, and D1, D5, D7 and D8 are already full. It rises only if a new kind (D2, D3, D6) or a 5th D4 gate appears in the files its 4 MB window reads.
- self-grading-check: 34 of 34.
- gesture-gaps-in-milliseconds: 0, with no baseline line, so one finding is RED.

Vaccines that apply only if a workflow file changes:
- self-terminating-loops: the text "schedule:" anywhere in the file, comments included.
- no-per-release-workflows: no timestamped workflow file name.
- no-time-based-gates.
- chaining-token.
- pinned-actions (27) and least-permissions (1): warnings only.

Not applicable in cosmic:
- browser-suite-only-through-queue: cosmic has no cvaa.json.
- runtime-endpoint-contract.
- kuiper-belt-released-folder-frozen: it runs on kuiper-belt and protects the dated edition, but only if we link that edition.

## 2. Release checklist (V2-INT releases; ST-5 checks)

The full working copy is in trains/7.md (RELEASE).

### Before READY (STV-1) and before the push (V2-INT)

- Files: a new `pilot-seethrough.js` (plus `.css` if needed), a new `test_pilot_seethrough.py`, and one lazy meta in pilot.html (a WP01 hot-file hunk), for example `pilot-seethrough.js after 3000`.
  - Do not name the file `pilot-see-through.js`. The hyphen fails pilot-need.js:57, drone_seal.py:66 and test_pilot_static.py's MOD_RE.
  - The module registers as `PILOT.module('seethrough', ...)`.
- No request at load: no fetch, no prefetch or preconnect to See Through, nothing at all with ?offline=1.
- Shell untouched: no change to pilot.js, pilot.css or gridnav-core.js.
  - The shell id is computed from those three files (drone_seal.py:188).
  - Use the core's `PILOT.pose.write()` and `PILOT.pose.format()` (pilot.js:1008).
  - Then the slice keeps DV6's shell 8d63060c62111fa9.
- Protected files unchanged: pilot-pylons.js, pilot-lines3d.js and pilot-grid.js (addendum 75), and pilot-dark*.js. theme/seethrough.js is Explore Code's, so leave it untouched. Changing it forces a full build and changes every section page.
- TF15's panel row: pilot-layers.js has a fixed catalogue and no API for adding a row. A row there means editing TF15's file, so it needs TF15's agreement. Their headless tests stay green and are not loosened.
- Code copied from kuiper-belt descent.js (CERN-OHL-S v2) needs a LICENSE-MANIFEST.md row and its notice.
- The test must survive ci.sh's stub. Import Playwright inside a helper, or use `pytest.importorskip('playwright.sync_api', exc_type=ImportError)`. A top-level import is an ERROR, which is BROKEN, and the guard refuses. The file must also contain the literal text `sync_playwright()`, or drone-view-browser never picks it up.
- CVAA headroom:
  - Wait on conditions. At most two unmarked fixed sleeps are left in the whole slice; mark any others `fixed-wait: <reason>`.
  - No frame-counted gap between two taps.
  - No `kv || 0` or `ground || 0`.
  - No loop that gives a tap to the first layer whose pick answers.
- `ci.sh with cvaa: GREEN` on the slice head (STV-1 at CI_PRIORITY=3; V2-INT at 1 with LINE_POINTS and PYLONS_FP), quoting the log's own lines.
- Merge with rerere off.
- Zero diff under .github.
- `drone_seal.py state --check: matches`.
- Optional, for WebKit evidence before main: the holder pushes a branch and opens a PR. drone-view-browser runs on pull_request for these paths. A PR run publishes no generation and cancels nothing on main.

### Preview generation

1. Wait for the DV6 ruling, ideally with DV6 already live. Otherwise the slice's pointer move inherits DV6's named red and needs the SHELL-1a record (863dadc67001c95d to 8d63060c62111fa9).
2. Write the way back first, in PUSH-LOG.md and LIVE-LOG.md: one fast-forward commit whose tree equals the pre-slice main, checked guard-green.
3. Push detached as WP01. After that, no other push until the slice's explore-code run has started; a newer push replaces a pending run, as a6ce9a7 did at 02:42Z. Nothing touching theme/pilot* or headless/ until its drone-view-browser run has ended. Stay clear of the 12:34Z rebuild.
4. Expect the fast path: "drone_fast classify: fast: only Drone View files changed".
5. From the log, record:
   - "generation <G> published; live <current> (preview <G>)";
   - preview-check chromium_mobile pass and webkit pass, seal ok, shell id;
   - both drone-view-evidence lines.
6. Preservation, from the manifest (pointer_from_log.py writes it):
   - changes.added names only pilot-seethrough.*;
   - changes.changed names only agreed files and none of the protected ones;
   - nothing is removed;
   - shell_changed is false against DV6.
7. The preview check proves only that the sealed page starts. It finishes about 1.3 s after start (drone_preview.py:55-61), before an `after 3000` module has loaded.

### Browser checks: test_pilot_seethrough.py

drone-view-browser runs this file in chromium-mobile and in webkit, at 390x844 with touch.

Setup:
- Serve the build on 127.0.0.1.
- Abort every other host, except See Through's document address, which gets a stand-in page, the way test_pilot_fuse_page.py:116-131 does for GridAtlas.
- Load the substation rows from a fixture under ?ga=/fx/: Thorpe Marsh 66 kV row 3446 and 400 kV row 530, with real positions.
- Wait on conditions only.

Switch present:
1. Open at `#at=53.57809,-1.08390,68,300`. Before its moment the module is neither fetched nor registered. After it, `PILOT.need.list()` shows seethrough loaded.
2. Check the switch row and the near-substation button:
   - present, with their state in words;
   - each at least 44 x 44 px and inside 390x844;
   - the agreed label: SEE-2 gives "See Through: procedural model, sizes estimated by voltage class, not a survey";
   - no request to See Through before a tap.
3. At a pose with no substation in range (the Eggborough pose, 3.9 km away), no button appears.

Link correct:
4. The address left for is exactly `https://ventusltd.github.io/kuiper-belt/see-through/202611020012/#key=<k>&space=<s>&sub=<name>&view=3d`.
   - The key is the key of the row the camera faces.
   - A second pose, facing 400 kV row 530, gives a different key.
   - The expected keys come from a fixture computed from See Through's own grid-data.js, never from the module under test.
5. The page leaves in the same tab: no target=_blank, no window.open, exactly one document request, and history.length grows by one.
6. With ?offline=1 or `context.set_offline(True)`, a tap does not navigate. A plain line says See Through needs the internet.

Back restores the pose:
7. At the tap, the address already holds the pose: `at=` equals `PILOT.pose.format()`. This holds even when the camera is still moving, because the tap handler writes the pose itself.
8. One go_back():
   - the camera is within 1.2 m, its height within 1 m and its heading within 1 degree of the pose at the tap;
   - it hovers, with no flight;
   - the switch reads off;
   - no page error;
   - record whether pageshow was persisted.
   Do not copy test_pilot_fuse_page.py:280's 2,000 m tolerance.
9. Cover both paths, the back-forward cache and a forced reload, so the #at restore is proven in both engines.
10. Below 40 m: pilot.js:1696 clamps a restored height to 40 m, and #at holds no pitch. The test asserts what the code actually does.

Sealed bytes:
11. Run one case on a sealed generation built inside the test (drone_fast publish, as test_pilot_seal_browser.py does). The lazy module must load with its data-integrity.

Pass rule:
- In both legs the suite has more than 0 tests, 0 skipped, and is not FLAKY, by the IG5-DV lines in the job logs.
- Every other suite is judged by V2-QA's diff against DV6's push runs 47793019457 and 47798345840, using its WebKit noise floor. Each inherited red is named, and none is loosened.

ST-5 (a workflow file, so the coordinator pushes it):
- Its package was written for ST-3's in-scene cartridge, which is now parked.
- Its `st:` target, which opens See Through by its own link on GitHub's runners and reports where the search landed, is the right home for the one real-network check.
- Re-aim it to open the exact identity link STV-1 writes, in both engines, then go Back.
- It never blocks a release, because it tests someone else's live site.

### Pointer move

The pointer rule needs the coordinator's ruling in LIVE-LOG, naming every red.

1. Check the 02:15Z conditions, applied to this slice:
   - the build and the preview check pass;
   - ci.sh with cvaa is GREEN on the slice head;
   - the real-satellite sheet has been looked at, including a `gen:<G>` target;
   - there is no red the baseline lacks;
   - and the slice's own suite is green in both legs.
2. Run `gh api repos/Ventusltd/cosmic/actions/jobs/<preview-check job>/logs > job.log`, then `pointer_from_log.py --log job.log --out <dir> --generation <G>`.
3. Run `drone_seal.py live --generation <G> --from <dir> --check <dir>/check-<G>.json`. Add `--shell-change ... --ruling-by coordinator` only if the live shell differs, which happens when DV6 is not live yet.
4. Run `state --write`, then `gate`: it must pass, and `state --check` must match.
5. Commit pilot-live.json and pilot-state.md alone. Write the way back first. Push as WP01.
6. Timing:
   - Not while the slice's own drone-view-browser push run is going. The pointer commit is a theme/pilot* change: it starts a push run and cancels that one (drone-view-browser.yml:106-108).
   - Not during the 12:34Z rebuild's deploy.

### Read-back

1. The pointer commit's explore-code run takes the fast path and logs "live <G>". Its publish ran the pointer gate.
2. After "deploy success", and not before (at 03:12Z a run read the old build.json too early), send one drone-view-browser dispatch with what=walk. Dispatches on main cancel each other, so send one at a time. In both engines, expect "IG5-LIVE ... live build.json: sha=<slice head>" and "live:pilot PASSED".
3. What these runs cannot show: no live, sheet or preview job taps the switch. pilot/ is a byte copy of the checked generation, gated by digest, so the browser checks on the preview plus the build.json read-back are the evidence.
4. GitHub's WebKit runner is evidence, not acceptance. The owner's iPhone is the acceptance.
5. Also read back the 12:34Z rebuild: its publish line must name the pointer's generation.

### Way back

- While the slice is a preview, nothing live needs undoing. For the code, push the prepared fast-forward commit (tree = the pre-slice main) as WP01. No force push, no history rewrite.
- After the pointer move: run `drone_seal.py rollback && drone_seal.py state --write`, commit the two files alone and push fast-forward as WP01. This takes the fast path, about a minute. Alternatively, `git revert` the pointer commit.
  - The target is previous_generation: DV6's generation if DV6 went live first, otherwise DV5 202612070246-a6ce9a7.
  - If the shell differs, the rollback writes its own "rollback" record.
  - Read it back the same way as above.
- The drone-view-rollback workflow cannot push yet, because it has no App token. It hands over a patch and ends red, and the holder pushes.
- See Through has nothing to undo; it was never changed.

## 3. Top five risks, and the guard for each

R1. A green that proves nothing.
- drone-view-browser only wakes on these push paths: theme/pilot*, test_pilot_*, headless/ and a few others.
- It only runs files matching `test_pilot_*.py` (plus engine and walk files) that contain the literal `sync_playwright()` (drone-view-browser.yml:46-61, :181-193).
- ci.sh skips every browser test, preview-check stops before a lazy module loads, and the sheet and live jobs never tap.
- So a test named `test_seethrough_link.py`, or a change only to seethrough.js, gives green with zero browser evidence.

Guard:
- Use the names `pilot-seethrough.js` and `test_pilot_seethrough.py`.
- Before the ruling, require the suite's IG5-DV line in both legs, with tests over 0, failed 0, skipped 0 and not FLAKY.
- Include the sealed-generation case.

Not a vaccine yet: proposed to C1 as a data-only check, that a theme test which starts a browser either matches drone-view-browser's suite glob or is named in DV_EXCLUDE with a reason. A study lane files none.

R2. Back does not restore the pose, or the switch, in WebKit or on the iPhone.
- pilot.js writes #at once the camera has been still for 1 s, and on pagehide (pilot.js:1007). A tap while moving, or a pagehide write that WebKit drops, brings back an older pose.
- #at keeps 5 decimals, whole metres (at least 40 m) and whole degrees, but no pitch.
- After a restore from the back-forward cache, the switch may still read "on".
- The GridAtlas round-trip test only checks the return within 2,000 m. Its inbound WebKit case is already an inherited red (tap timeout).
- Home-screen launches (pilot.webmanifest: display fullscreen, scope ./) have no Back gesture. An out-of-scope link leaves the window.

Guard:
- Write the pose in the tap handler with `PILOT.pose.write()`.
- Reset the switch on pageshow and on visibilitychange.
- Apply browser checks 7 to 10 above, with their tight tolerances, in both engines.
- The iPhone remains the owner's acceptance; SS-4 has the device detail.

Not a vaccine: only a browser, and finally a device, can see it.

R3. A refusal, or a silent failure to load: the seal, the lazy contract, the guard.
- A hyphenated name escapes the blocking static tests, because MOD_RE filters it out. pilot-need.js never loads it, and the pointer gate later refuses it ("cartridge ...: bad name").
- A lazy moment other than below, above or after is never fired.
- A request at load breaks the offline tests.
- Touching pilot.js changes the shell id, and drone_seal then refuses the move without a record.
- A top-level Playwright import, or a third fixed sleep, turns ci.sh RED.
- A lazy script refused by its integrity check fails silently. The seal guard only names tags that carry data-dv-file (drone_seal.py:107), and pilot-need.js only logs a warning (:73). The switch would simply not appear.

Guard:
- Follow the checklist under "Before READY" in section 2.
- Run ci.sh with cvaa before READY.
- Browser check 11 (sealed bytes).

For the hyphen gap: not a vaccine yet, proposed to C1 as a data-only check (a theme file named pilot-* outside `^pilot-[a-z0-9]+\.(js|css)$`). For the silent lazy refusal: not a vaccine, it is browser behaviour. The later fix belongs to GV1/B14: pilot-need.js should copy data-dv-file onto the script it creates.

R4. Sequencing: cancelled evidence, replaced builds, DV6 still pending, and the 12:34Z rebuild.
- On 25f97a2, drone-view-browser push runs on main share one concurrency group with cancel-in-progress. The pointer commit, IG5's or ST-5's workflow push, or another slice cancels the slice's own run.
- The explore-code "pages" group keeps one pending run, and the newest push replaces it.
- The slice sits on top of DV6, which still waits for the hyperjump ruling and the SHELL-1a record.
- The scheduled full rebuild runs at about 12:34Z.

Guard:
- DV6's ruling and pointer move go first.
- One push at a time, and no next push until the previous runs have ended and been read back.
- IG5's 7d4e978 (pkgs/IG5) removes the push-cancels-push cause. The coordinator should push it in the first quiet window after DV6.

Not a vaccine: this is release timing, held by PUSH-LOG discipline and IG5's patch.

R5. The target moves outside our seal; and offline.
- `see-through/` (kuiper-belt 55cd1ee) is a pointer page. Its script `location.replace('202611020012/' + location.search + location.hash)` keeps the hash; its meta refresh does not.
- kuiper-belt can move the pointer, and See Through's key and space are its own; the space is re-cut from wafer-meta. A link that is correct today can land elsewhere tomorrow with no cosmic commit, and no seal, pointer or test of ours would notice.
- When offline, an in-place link shows the browser's error page.

Guard:
- Link the dated edition and cite kuiper-belt@55cd1ee in the module header.
- Keep the expected keys in a fixture taken from that edition.
- Run ST-5's real-network check at each release and on demand.
- Moving to a new edition is a deliberate Drone View change.
- The offline note is browser check 6.

Not a vaccine (new): the existing kuiper-belt-released-folder-frozen (202611021044) already guards a dated edition's bytes in kuiper-belt. Linking the dated folder is what brings this slice under it.

## 4. Corrections and smaller findings

- LIVE-LOG 09:44Z says push runs "do not" cancel each other. On 25f97a2 they do (group `drone-view-browser-${event}-${ref}`, cancel-in-progress true). IG5's READY says the same, and its 7d4e978 is the change, not yet on main. Not a vaccine: a reading of one workflow file.
- No check proves that lazy modules load inside a deployed, sealed generation, and that includes DV6's four. The preview check ends before `after 3000`, and the sheet's `this` target is an unsealed build made on the runner. Not a vaccine: a coverage gap, closed by browser check 11 and ST-5's probe.
- The pilot-gate job is not in explore-code.yml on main (test_pilot_release r22 is EXPECTED). On GitHub nothing blocks a deploy; the local pre-push guard is the only blocking check, and it checks the pushed sha. Not a vaccine: known, B10's hunk.
- ALLOWED_HOSTS gives ventusltd.github.io as "GridAtlas published data". A navigation target is a new use; an optional WP01 hunk can say so. Not a vaccine: wording.

## 5. Sources

- cosmic origin/main 25f97a28920811fa577275cf8302246adf62a56e:
  - tools/explore/ci/: drone_seal.py, drone_fast.py, drone_preview.py, pointer_from_log.py, DRONE-SEAL-README.md, DRONE-FAST-README.md;
  - .github/workflows/: drone-view-browser.yml, explore-code.yml;
  - tools/explore/theme/: pilot.js, pilot.html, pilot-need.js, pilot-layers.js, pilot.webmanifest, seethrough.js, SEETHROUGH.md, test_seethrough.py, test_pilot_static.py, test_pilot_browser.py, test_pilot_fuse_page.py, test_pilot_walkhere.py, test_pilot_back.py, test_pilot_pose.py, test_pilot_seal_browser.py, test_pilot_isolation.py;
  - tools/explore/theme/headless/: test_isolation.mjs, test_layers_panel.mjs;
  - tools/explore/live/: pilot_gate.sh, live_urls.json, shared_pins.json, smoke_live.py.
- SW/ops/guard-kit: ci.sh, ci_lib.py, ci_cvaa.sh, ci_cvaa_baseline.tsv, ci_baseline.txt.
- CVAA 1278b447a7e65dff5a7dd3e4018a71a2cd4fe2e7: inoculate.mjs, and vaccines/ (68 files; 49 ran on 25f97a2, 18 were skipped).
- kuiper-belt 55cd1ee: see-through/index.html, see-through/202611020012/descent.js.
- SW: orders/SEE-2.md, orders/SEE-3.md, orders/COORD-INT.md, HANDOVER.md sections 4 and 5, ops/LIVE-LOG.md (02:15Z, 03:10Z, 09:41 to 10:03Z), ops/RULES.md, pkgs/IG5, pkgs/ST-5, school/SEE-1-QA.md, school/V2-QA-STATUS.md.
