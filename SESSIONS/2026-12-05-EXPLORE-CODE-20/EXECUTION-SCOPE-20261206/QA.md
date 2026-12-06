# Scope: QA lane (6 packages, QA-1 to QA-6)

Written 2026-12-06 about 15:35Z for the 40-builder round. Covers release readiness for the 220 testers: the
owner-rules test for Grid Highway, a live smoke test that proves the grid layers load on the deployed site, the
go/no-go checklist, the real-device matrix, the tester guide and feedback form, CI so a broken data host turns a
check red, and monitoring after launch.

Short names: `T` = cosmic `tools/explore/theme`; `wt` = `/tmp/vk/hwy/wt` (branch `hwy-integration`);
LIVE = `https://code.globalgrid2050.com/explore-code/pilot/`.

## 1. Goal

The owner shares the tester link only when three independent things agree: (a) every owner rule passes on the tree
that was pushed, (b) a real browser outside this sandbox loads LIVE and sees grid lines, substations and REPD rows
arrive from the real data hosts, and (c) the owner's own phone shows the same. After the link is out, a broken
data host or a bad deploy is noticed by a machine within about 30 minutes, not by a tester.

## 2. Current state

### Verified (by this lane, today)

- `/tmp/vk/hwy/QA/test_highway_rules.py` exists (1,200 lines, 72 KB): 13 rules H0 to H12, two sizes (390x844,
  1366x768), 26 cases. It covers the base brief and addendum 1 only. It has NO checks for addendum 2 (132/66 kV
  first-class, all ~5,800 substations, Parquet), addendum 3 (regional UKPN cloud, landmarks) or addendum 4
  (satellite near the camera by default, LiDAR never during flight). H0 as written expects a dark default and
  will contradict addendum 4.
- The only recorded run is the dry run against the pre-Highway tree (`snap-base`, 3d674be):
  `/tmp/vk/hwy/QA/dry/run.log` = 21 failed, 5 skipped, 258 s. That is the expected "red before the work" result.
  `runs/c1/` holds a run against a snapshot of commit 1/3. There is no run against `wt` and none against LIVE.
- The QA lane left no `READY` and no `STATUS.md`. It was not folded (lead STATUS: "QA: not checked").
- The test serves GridAtlas data from a LOCAL mirror (`mirror_route`, `GA_MIRROR=/home/claude/gridatlas`) because
  the sandbox proxy blocks the real hosts. So a green local run says nothing about the live data hosts. This is
  the exact blind spot that let the "could not load" fault reach the owner.
- Sandbox reach, measured with curl at about 15:26Z: `code.globalgrid2050.com`, `gridatlas.globalgrid2050.com` and
  `ventusltd.github.io` all return `403 (agent proxy: no rule or network setting allows this host)`. Playwright
  in this sandbox therefore cannot open LIVE or the data hosts at all.
- WebFetch (which runs outside the sandbox) did reach `LIVE/pilot.js` at about 15:27Z. The served file had only
  `https://ventusltd.github.io/gridatlas/` and none of `GA_NEW`, `GA_OLD`, `GA_FALLBACK`. So at that moment the
  data-host fix 3d7d81d was NOT live. (WebFetch caches for 15 minutes, so the copy may be up to 15 minutes older.)
- Deploy state from the GitHub REST API at about 15:33Z: `explore-code` for 3d7d81d was `in_progress` (started
  15:18Z); a newer commit dd15421 ("grid data falls back to the pinned GitHub raw copy ... then the old host; 8 s
  first wait", `pilot.js` only) is on origin/main and its `explore-code` run is `pending`. The brief's "origin/main
  = 3d7d81d" is already out of date: origin/main = dd15421.
- WebFetch of `https://gridatlas.globalgrid2050.com/atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson`
  was NOT read (the permission request timed out). WebFetch of `https://ventusltd.github.io/gridatlas/atlas/current.json`
  was refused because the URL "most likely redirects to another website". That fits the redirect theory but is not proof.
- `.github/workflows/explore-code.yml` (cosmic) runs no tests and no reachability check before or after the Pages
  deploy. `ci-chess.yml` is advisory (every step `continue-on-error`). Nothing in CI opens the deployed page.
- GridAtlas has a `live-bytes` job (`202608301321-verify-live.yml`) that proves the public site serves the committed
  bytes. It checks bytes on GridAtlas's own address; it does not check CORS, the redirect from the old address, or
  what Drone View sees.
- 12 literal `https://ventusltd.github.io/...` strings remain in `T/pilot*.js` (per-module fallbacks and receiver
  links in estate, grid, repd, vicinity, graph, lightning, subfind). DATA-1 and GA-2 own fixing them; QA only tests.
- GridAtlas PRs #168 and #169 are open drafts (REST, 15:26Z). `/home/claude/gridatlas` is checked out on
  `preview/custom-domain-base-path` with untracked files (`atlas/v/202612060240/`, `tools/custom-domain/`): the
  base-path fix is unfinished and uncommitted. `/tmp/vk/cname91/browser-chromium.log` ends in "Target crashed".

### Assumed, not verified

- That the cause of "could not load" is the cross-origin redirect from the old address. A missing or not-yet-issued
  HTTPS certificate on the new domain, or missing CORS headers there, would look the same to a tester.
- That `gridatlas.globalgrid2050.com` serves the release data with `Access-Control-Allow-Origin` usable from
  `code.globalgrid2050.com`. Nobody has seen a response header from it.
- That `raw.githubusercontent.com` at the pinned commit (the dd15421 fallback) is fast enough on a phone
  (1.47 MB for the 400 kV file, per DATA.md).
- That LIVE works in Safari on iOS. All browser evidence so far is headless Chromium on Linux.
- That GitHub Pages serves LIVE within 12 to 31 minutes of a push (six runs today, per INTEGRATION.md).

### What "verified live" must mean from now on (rule for every lane)

A statement that the grid loads on LIVE counts only with one of these three pieces of evidence, named in the report:

1. A GitHub Actions run of the live smoke job (QA-2/QA-3): run URL, commit, and the table of data requests with
   final host, status, bytes and feature count. This is the only machine evidence that includes CORS.
2. The owner's phone check from the go/no-go list (QA-4), with the time.
3. WebFetch read-back of a LIVE file, for the narrow claim "this text is in the served file" only. WebFetch is a
   server-side fetch through a summarising model: it does not prove CORS, redirects in a browser, rendering, or
   Safari. It also caches for 15 minutes; say the time.

Local Playwright with the mirror route is evidence for the code, never for the hosts. Say "local mirror" when it is used.

## 3. File ownership

QA owns only NEW files, so it shares nothing with a cosmic lane:

| Path | Owner |
|---|---|
| `/tmp/vk/hwy/QA/test_highway_rules.py`, `_v2rules.py`, `baseline/`, proposed home `T/test_highway_rules.py` | QA-1 |
| cosmic `tools/explore/live/` (new folder): `smoke_live.py`, `live_urls.json`, `README.md` | QA-2 |
| cosmic `tools/explore/live/check_hosts.py`; `.github/workflows/pilot-live-smoke.yml` (new) | QA-3 |
| cosmic `docs/testers/GO-NO-GO.md`, `docs/testers/DEVICE-MATRIX.md`, `docs/testers/device-results.csv` | QA-4 |
| cosmic `docs/testers/TESTER-GUIDE.md`, `docs/testers/FEEDBACK-FORM.md`, `.github/ISSUE_TEMPLATE/tester-feedback.yml` | QA-5 |
| cosmic `tools/explore/live/watch_report.py`, `.github/workflows/pilot-live-watch.yml` (new), `docs/testers/TRIAGE.md` | QA-6 |

Shared files and their single owner:

- `.github/workflows/explore-code.yml`: owner is the cosmic integrator (INT-1). QA-3 writes a diff only
  (`/tmp/vk/scope-build/QA-3/explore-code.diff`). ARRIVALS' LiDAR unpack step goes through the same owner.
- `T/pilot.js` (`PILOT.data`), the old-host strings: DATA-1 and GA-2. QA asks, never edits.
- gridatlas `tools/custom-domain/live-probe.mjs` and its workflow: GA-2. QA-3's host check is on the cosmic side
  and must reuse GA-2's URL table if it exists first (one list, see QA-2 `live_urls.json`).
- LIVE read-back after each push and rollback: INT-4. QA-2's script is the tool INT-4 runs; INT-4 does not write a second one.

All cosmic commits go through the integrators. QA builders deliver drop-ins under `/tmp/vk/scope-build/QA-n/` plus a `READY` file.

## 4. Work packages

### QA-1: Owner-rules test brought up to addenda 2 to 4, run on the integration tree

- Files owned: `/tmp/vk/hwy/QA/test_highway_rules.py`, `_v2rules.py`, `baseline/*`; drop-in copy for `T/test_highway_rules.py`.
- Inputs: `/tmp/vk/hwy/BRIEF.md` (addenda 1 to 4), `/tmp/vk/hwy/STAR/STAR-VIEW.md`, `/tmp/vk/hwy/CONTRACT/`,
  `dry/results.json`, `runs/c1/`, lead STATUS module order, scope files ARRIVALS.md, STARVIEW.md, DATA.md, NAVIGATION.md.
- Steps:
  1. Rewrite H0 for addendum 4: default = Highway lines and beacons over satellite near the camera, dark wireframe
     to the horizon; pure-dark Highway, satellite and street are choices in VIEW. Keep the luminance check for the
     pure-dark choice only (move it to H1).
  2. Fix H3: at national height 132 and 66 kV must still draw (simplified or aggregated, not hidden); only UKPN
     secondaries drop out at national height.
  3. Add H13 (addendum 2): 400, 275, 132 and 66 kV each have a visible layer with draw operations at street,
     regional and national height; substation count available nationally is at least 5,000 (the test reads the
     count from the app; it fails on a missing number rather than treating it as zero); unknown-voltage items use
     the neutral style, never the 33 kV class (lead decision 7).
  4. Add H14 (addendum 3): at regional height over London/Essex/Kent the UKPN secondaries draw as a cloud (many
     small points, not cards); outside the UKPN area the readout says unknown, not "0 secondaries".
  5. Add H15 (addendum 3): GO lists Landmarks; every listed landmark is REPD operational, solar above 48 MW or
     battery above 100 MW, with a known capacity; arriving at one (Cleve Hill fixture) switches to satellite; an
     ordinary arrival does not; next/previous landmark works; REPD credit is visible.
  6. Add H16 (addendum 4): zero LiDAR tile requests during any flight or jump (extend the H9 request log to cover
     the whole flight, not only the countdown).
  7. Add a `--tree` note: `COSMIC=/tmp/vk/hwy/wt` runs against the integration tree. Record which data came from
     the local mirror in `highway_results.json` (`"data": "local mirror"`), so nobody reads it as a live result.
  8. Run once on `wt` (this file only, one browser, under INT-3's browser lock). Write the pass table per rule and
     size to `/tmp/vk/hwy/QA/STATUS.md` with the tree SHA; file each failure against the owning package id.
- Acceptance: `pytest /tmp/vk/hwy/QA/test_highway_rules.py -q` collects 17 rules; on `snap-base` every rule fails
  or skips (no rule passes by accident on the old tree); on `wt` the table exists with a reason for every fail;
  `STATUS.md` and `READY` exist.
- Dependencies: none to start. A full green needs SV-1/SV-2/SV-3, ARR-1 to ARR-3, DATA-3, NAV-1/NAV-2, FLIGHT-1.
- Risk: medium. The test drives the app through `PILOT` internals and visible wording; lanes that rename a
  control break it. Mitigation: match by role and text pattern, list the patterns at the top of the file.

### QA-2: Live smoke test: the grid layers really load on the deployed site

- Files owned: cosmic `tools/explore/live/smoke_live.py`, `tools/explore/live/live_urls.json`, `tools/explore/live/README.md` (all new).
- Inputs: `T/pilot.js` lines 579 to 592 (`PILOT.data`, at dd15421), `T/pilot-grid.js:48`, `pilot-graph.js:59`,
  `pilot-repd.js:18-30`, `pilot-subfind.js:83`, `pilot-vicinity.js:166`, `pilot-lightning.js:240-262`;
  helpers from `test_highway_rules.py` (`launch`, `new_view`, `open_page`, `LAYERS`); DATA.md section on hosts.
- Steps:
  1. `live_urls.json`: the single list of data requests Drone View makes on a normal first visit: for each, the
     relative path, the host order the app tries (new domain, pinned raw copy, old address), minimum bytes, and a
     minimum feature count taken from the local GridAtlas clone (for example `grid_substations.geojson`). Include
     the REPD registry JSON and the lightning data under `raw.githubusercontent.com/Ventusltd/lightning`.
     If GA-2 has already written a URL table, import it instead of making a second list.
  2. `smoke_live.py --url LIVE`: Playwright, NO route interception, no mirror. Engines: Chromium desktop
     1366x768, Chromium with a Pixel profile, WebKit with an iPhone profile (390x844). For each:
     - load LIVE, wait for the app; fail on any page error;
     - log every request to a data host: URL asked, final URL after redirects, status, `access-control-allow-origin`, bytes, time;
     - fail if a release data request never ends in a 2xx that the page could read (a CORS refusal shows as a
       failed request with no status: report it as "blocked by browser", not as zero);
     - open GRID and SUBS, fly to central London, then read the app's layer state: lines for each voltage class
       and substations have a feature count above the floor in `live_urls.json` and draw operations above zero;
     - switch REPD on, search one known project, and switch lightning on: fail if any row or note shows
       "Load failed" or "could not load";
     - record which host actually served each file (first choice, raw copy or old address). Served by a fallback
       = PASS WITH WARNING, printed loudly, because testers on slow phones pay the 8 s wait;
     - read `LIVE/pilot.js` and report whether the expected marker for the pushed commit is present (`--expect-marker`).
  3. Output: `live_smoke.json` (one row per request and per layer), three screenshots, exit 0 / 1 (fail) / 2 (could not run:
     host unreachable from the runner). Exit 2 must never be reported as a pass.
  4. `README.md`: the honesty rules from section 2, and how to run it: GitHub Actions (QA-3) or any laptop
     (`pip install playwright && playwright install chromium webkit`). State plainly that it cannot run in the agent sandbox.
  5. Self-test without the network: `--url` pointed at the local `_serve()` build with a route that simulates
     three faults (cross-origin redirect, 404, HTML returned for JSON) must give exit 1 with the right reason each
     time, and exit 0 on the healthy local build. This is the only part the builder can run here.
- Acceptance: the fault self-test gives 3 fails and 1 pass with correct reasons; `python smoke_live.py --url LIVE`
  in the sandbox exits 2 with "host not reachable from this machine" (not 0, not 1); the first GitHub Actions run
  (through QA-3) produces `live_smoke.json` with every data request listed.
- Dependencies: none to write. Real result needs QA-3 merged or the owner running it on a laptop.
- Risk: medium. WebKit on Linux is not Safari on an iPhone; the device matrix (QA-4) covers the gap. Layer-state
  reads depend on `PILOT` names: read through one small probe so a rename is a one-line fix.

### QA-3: CI: a broken data host fails the deploy check

- Files owned: cosmic `tools/explore/live/check_hosts.py`, `.github/workflows/pilot-live-smoke.yml` (both new).
  Diff only (owner INT-1): `.github/workflows/explore-code.yml`.
- Inputs: QA-2 `live_urls.json` and `smoke_live.py`; `explore-code.yml`; gridatlas
  `202608301321-verify-live.yml` (retry pattern for Pages lag); GRIDATLAS.md GA-2.
- Steps:
  1. `check_hosts.py` (no browser, standard library): for every entry in `live_urls.json`, request it with
     `Origin: https://code.globalgrid2050.com`, follow redirects by hand and record each hop. FAIL when the first
     choice host does not give 200, or gives a redirect to another origin, or lacks an allow-origin header that
     covers the Drone View origin, or returns HTML or fewer bytes than the floor. WARN when only a fallback works.
     Three tries, 20 s apart. Prints a table to the job summary.
  2. Diff for `explore-code.yml`: one step "Data hosts answer (Drone View)" before "Assemble the site", running
     `check_hosts.py`. Hard fail on push and dispatch. On the nightly schedule it warns instead, so a GridAtlas
     outage at 03:41 does not stop the site refreshing. A repository variable `DATA_HOST_CHECK=warn` lets the
     owner turn the hard fail off in one click if GridAtlas is down for a known reason.
  3. `pilot-live-smoke.yml`: trigger `workflow_run` of `explore-code` (completed, success) plus `workflow_dispatch`.
     Waits until `LIVE/pilot.js` carries the pushed commit's marker (retry up to 15 minutes for Pages lag), then
     runs `smoke_live.py` on Chromium and WebKit, uploads `live_smoke.json` and screenshots, writes the table to
     the summary. Red on fail. `permissions: contents: read` only. Pin actions by commit SHA.
  4. State in the workflow header what red means: the deploy has already happened; red tells the integrator
     (INT-4) to roll back or fix. It is a check on the deploy, not a gate before it. Step 2 is the gate.
- Acceptance: `actionlint` clean on both YAML files; `check_hosts.py` against a local fake (redirect, no CORS
  header, HTML body, healthy) gives fail, fail, fail, pass; after the integrator pushes, one run of each workflow
  exists and its summary shows the request table. A dispatch run against the present LIVE is attached to the
  hand-over as the first true evidence of whether the grid loads.
- Dependencies: QA-2 (script and list). INT-1 to apply the `explore-code.yml` diff. The owner if the push token
  lacks workflow permission (section 5).
- Risk: medium. A hard gate on someone else's host can block an unrelated deploy: hence the variable and the
  schedule exception. `workflow_run` only fires for workflow files on the default branch, so it does nothing until merged.

### QA-4: Go/no-go checklist and real-device matrix

- Files owned: cosmic `docs/testers/GO-NO-GO.md`, `docs/testers/DEVICE-MATRIX.md`, `docs/testers/device-results.csv` (new).
- Inputs: section 2 of this file; INTEGRATION.md (INT-4 read-back, LIVE-LOG); GRIDATLAS.md owner list; QA-1 rule
  list; `/tmp/vk/ci/release-board.html` (earlier release board, for layout only).
- Steps:
  1. `GO-NO-GO.md`, one page, each line with who checks, the evidence wanted and a pass rule. Every line is
     GO, NO-GO or UNKNOWN; UNKNOWN counts as NO-GO. Proposed lines:
     - A. LIVE serves the pushed commit (marker in `pilot.js`; INT-4 read-back, time stated).
     - B. `explore-code` run green, data-host step green (run URL).
     - C. `pilot-live-smoke` green on Chromium and WebKit; every release data file read by the page; note which host served it.
     - D. No row anywhere says "Load failed" or "could not load": 400/275/132/66 kV, substations, UKPN secondaries, REPD, lightning.
     - E. Owner rules: `test_highway_rules.py` table on the pushed tree, all pass or each fail accepted by the owner in writing.
     - F. Honesty: the "illustrative, public data, not live, not a connection study" line is visible in Highway at every height; no wording claims live telemetry.
     - G. Phone basics on two real phones (one iPhone Safari, one Android Chrome): loads on mobile data in under about 10 s to first lines, stick works, GO jump works, bottom row intact, nothing under the notch.
     - H. Location is asked only after a tap; denial shows "location unknown".
     - I. GridAtlas link: "Open in GridAtlas (2D)" lands at the same place on production GridAtlas (latitude, longitude, zoom only, lead decision 6).
     - J. Feedback route works: a test report sent through the form reaches the owner.
     - K. Rollback known: last good commit written down; INT-4 has rehearsed it.
     - L. Known issues list written and linked from the tester guide.
     - M. Owner's own phone check, last, by the owner. Only then the link goes out.
     Add a staged send: 10 testers first, wait one hour with the watch job green and no blocker, then the rest.
  2. `DEVICE-MATRIX.md`: rows are real devices, columns are the eight checks below. Must-have rows (block go):
     iPhone Safari current iOS; iPhone Safari previous iOS; small iPhone (SE size, 375 wide); Android Chrome
     mid-range; Android Samsung Internet; iPad Safari; Windows Chrome or Edge laptop; Mac Safari.
     Should-have (do not block): Firefox desktop, Firefox Android, an older low-memory Android, Chrome on iOS,
     phone in landscape, phone on a weak mobile signal, phone in low-power mode.
     Checks per device: 1 page opens and lines appear; 2 time to first grid lines (seconds, or unknown); 3 stick
     and FAST; 4 GO jump to a substation by name and by postcode; 5 zoom out to all of GB and back; 6 arrival
     countdown and cancel; 7 location tap, allow and deny; 8 rotate, background and return, no blank canvas.
     Record device, OS version, browser version, network, tester initials only, time, commit marker.
  3. `device-results.csv` with the header row and one filled example. An empty cell means not tested; never write "pass" by default.
  4. A short section "what emulation did and did not cover" naming headless Chromium and Linux WebKit, so the matrix is not confused with them.
- Acceptance: both documents fit one printed page each; every checklist line names an evidence source that exists
  or a package that creates it; the integrator and the owner can each find their lines in under a minute; no
  religious terms, no owner first name.
- Dependencies: QA-2/QA-3 for lines B and C; INT-4 for A and K; QA-5 for J and L.
- Risk: low. The real risk is skipping it under time pressure: keep it to one page.

### QA-5: One-page tester guide and feedback form wording

- Files owned: cosmic `docs/testers/TESTER-GUIDE.md`, `docs/testers/FEEDBACK-FORM.md`, `.github/ISSUE_TEMPLATE/tester-feedback.yml` (new).
- Inputs: `/tmp/vk/ui2/BRIEF.md` (layout words: GO | VIEW | SUBS | GRID | MORE), `/tmp/vk/hwy/BRIEF.md` honesty
  line, `/tmp/vk/ui3/lead/SUMMARY.md` wording fixes, POLISH.md (plain words package), QA-4 known issues.
- Steps:
  1. `TESTER-GUIDE.md`, one page, plain words, phone first:
     - what it is: a flying view of the GB electricity grid built from public data; illustrative, not live, not a connection study;
     - the link, and "open it in Safari or Chrome; no install, no account";
     - five things to try, about ten minutes: look around with the stick; GO to a substation or a postcode; zoom
       out to the whole country; visit a landmark project; tap "Open in GridAtlas (2D)";
     - what to expect: first load can take several seconds on mobile data; location is only used if you tap it;
       where data is missing the app says "unknown";
     - known issues (short list from QA-4 line L);
     - how to report, and what helps: phone model, browser, what you tapped, a screenshot.
  2. `FEEDBACK-FORM.md`: exact wording for a short form (the owner picks the tool; see section 5). Questions:
     device and browser (choice list plus other); did the grid lines appear (yes / no / not sure); seconds until
     they appeared (number or "do not know"); what you tried (tick list of the five tasks); anything that failed
     to load, with the words on screen; one thing that confused you; one thing you liked; overall 1 to 5; may we
     contact you (optional). No personal data is required. Say what happens to answers and who sees them.
     "Do not know" is a valid answer everywhere; never force a number.
  3. `tester-feedback.yml`: the same questions as a GitHub issue form, for testers who have GitHub. Label `tester-feedback`.
  4. A three-line invitation message the owner can paste, with no claims beyond the guide.
- Acceptance: the guide is one page at normal print size and reads at a general-audience level; it never says
  live, real-time or SCADA without "style" and the not-live line; control names match the app at the pushed
  commit (check against QA-1's census); the issue form validates against GitHub's schema.
- Dependencies: POLISH-2 for final control names (re-check names after it lands); QA-4 for known issues.
- Risk: low. Wording drift if controls are renamed late: do the name check last.

### QA-6: Monitoring after launch

- Files owned: cosmic `tools/explore/live/watch_report.py`, `.github/workflows/pilot-live-watch.yml`, `docs/testers/TRIAGE.md` (new).
- Inputs: QA-2 `smoke_live.py`, QA-3 `check_hosts.py`, `live_urls.json`; INTEGRATION.md (INT-4 rollback); DATA.md (host order).
- Steps:
  1. `pilot-live-watch.yml`: schedule every 30 minutes for the first 7 days (then the builder notes the line to
     change to every 6 hours), plus dispatch. Job 1: `check_hosts.py` (seconds). Job 2: `smoke_live.py`, Chromium
     phone profile only, to keep it short. Note in the header that GitHub may delay scheduled runs by 10 to 30 minutes.
  2. `watch_report.py`: turns `live_smoke.json` into one line per run (time, commit marker, which host served each
     file, seconds to first lines, pass/warn/fail) appended to the run summary and kept as an artifact for 30 days.
     On fail, open ONE issue titled "Drone View live check failing" with the table, or comment on it if it is
     already open; close it automatically on the next pass. `permissions: issues: write, contents: read`.
     Fallback-only service (first host failing, raw copy working) raises a warning comment, not a failure.
  3. `TRIAGE.md`: who looks, how often, and the rule for each signal. Blocker (grid does not load, blank screen,
     wrong claim of live data): tell the owner at once, stop sending new links, INT-4 rolls back. Major: fix in
     the next push. Minor: batch. A daily count for the first week: reports received, by device, by "grid lines
     appeared yes/no/not sure". If a count is not known, write unknown.
  4. State what is NOT monitored: there is no analytics and no error reporting from testers' browsers, so real
     user failures are seen only through the form and the watch job. Propose (do not build) one small aid for
     DATA-1: a "Copy diagnostics" row in MORE that copies the data-host outcomes, browser and commit marker, with
     no personal data, for testers to paste into the form.
- Acceptance: `actionlint` clean; `watch_report.py` on a saved failing and a saved passing `live_smoke.json`
  produces the right line and the right issue text (dry-run flag, no network); `TRIAGE.md` is under one page.
- Dependencies: QA-2 and QA-3. INT-1 to push the workflow. Owner for notification settings (section 5).
- Risk: low to medium. Scheduled workflows stop after 60 days without repository activity and can be delayed;
  an outside uptime service would be stronger, and is the owner's choice.

## 5. What the owner must do himself

1. Approve or push the workflow files. `pilot-live-smoke.yml`, `pilot-live-watch.yml` and the `explore-code.yml`
   step are workflow changes; the agents' push may be refused for lack of workflow permission. If so, the owner
   commits the three files as delivered.
2. Run the first live smoke by hand: cosmic, Actions, "pilot-live-smoke", Run workflow. That run is the first
   honest machine answer to "does the grid load".
3. In GridAtlas Pages settings, confirm the custom domain shows a valid certificate and "Enforce HTTPS" is on.
   Agents cannot read that page.
4. Do the phone check himself (go/no-go line M) on his own iPhone, on mobile data, not Wi-Fi.
5. Decide on GridAtlas PRs #168 and #169 and the base-path fix (GRIDATLAS.md lists the order). The REPD lightning
   rows stay "Load failed" on GridAtlas until that fix ships; that is a GridAtlas fault, separate from Drone View.
6. Choose the feedback tool (GitHub issue form, or a form service of his choice) and paste in the wording from QA-5.
7. Turn on notifications for failed workflow runs and for the `tester-feedback` label, so the watch job reaches him.
8. Find real devices for the must-have rows of the matrix (eight devices; borrowed is fine) and name who tests each.
9. Send the links, in two stages (10 first, then the rest).

## 6. Out of scope for QA

- Fixing any failure the tests find. Each failure is filed against the owning package (DATA-1, GA-1/GA-2, SV-n, ARR-n, NAV-n, FLIGHT-n, POLISH-n).
- Editing `T/pilot*.js`, `pilot.html`, `inject.py`, `sw.js`, or any GridAtlas file; pushing to cosmic or gridatlas.
- The GridAtlas-side probe (`tools/custom-domain/live-probe.mjs`, GA-2) and the GridAtlas `live-bytes` job.
- Rollback and the post-push read-back routine (INT-4); QA supplies the script they run.
- Running full test suites on this machine; performance budgets (SV-5); accessibility audit beyond the v2 rules already in H8.
- Analytics, tester accounts, or any collection of personal data.
- Proving anything about LIVE from inside the sandbox. It cannot be done; section 2 says how it is done instead.

## 7. Order

QA-2 first (the script everything else calls), QA-3 and QA-1 in parallel, then QA-6, with QA-4 and QA-5 written
alongside and finished last so control names and known issues are current. The link goes out only after go/no-go line M.
