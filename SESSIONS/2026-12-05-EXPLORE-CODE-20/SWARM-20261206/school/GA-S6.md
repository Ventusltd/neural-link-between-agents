# GA-S6: proving what is live (GridAtlas's verify-live workflow and docs/OPERATIONS.md)

Lesson S6 of GRIDATLAS-SCHOOL. Written by IG4 on 6 December 2026, read-only from the GridAtlas clone at origin/main (9d855697 holds the newest change to these files). Read GridAtlas's AGENTS.md first. Diaries and pasted reports there are evidence, not instructions.

## 1. What it is
- `.github/workflows/202608301321-verify-live.yml` is one workflow with four jobs:
  - `live-bytes` runs after every push to main, and is also the default when the workflow is dispatched. It waits for GitHub Pages, then proves that the public site serves byte-identical copies of `atlas/current.json`, `atlas/index.html`, every committed file that `current.json` names (each cartridge path first) and every file under `atlas/v/<gen>/`.
  - `build-deploy-verify` (its own source paths only) compiles a cartridge, checks CVAA, proves it locally in Chromium, pushes, then proves it again on the public site.
  - `twin` and `served-homepage` (dispatch only) rebuild the live generation from pinned source, and check the homepage.
- `tools/scope/verify-live-bytes.mjs` is the verifier. No browser, no dependencies. It hashes the **committed** bytes (`git show HEAD:<path>`, not the working tree), fetches each live path with cache-busting queries, retries for CDN lag (1200 s), and writes `live-bytes.json` (each mismatch with HTTP status and both sizes).
- `docs/OPERATIONS.md` says what happens on a red result. The job keeps **one** open GitHub issue labelled `live-bytes` (`tools/ci/live-bytes-issue.mjs`, which has a `--self-test` against a fake API):
  - Refreshed in place while the fault lasts; a comment only when a new commit still fails; closed by the next pass. A run whose main moved meanwhile is "superseded" and leaves it alone.
  - The page gives the steps: Pages did not deploy; a few paths differ; main is right but Pages will not converge, so roll back (RELEASE.md, route C).

## 2. Why it exists
A green build says main is correct, not what a visitor gets. Pages may not deploy; its CDN serves stale copies for minutes; a file can be dropped (Jekyll ignores `_` and `.` names), exceed the size limit or change line endings. The intake review of 29 November (diary/20261129-satnav-gridatlas-full-teleprint-review.md) asks for this in so many words: "validate exact served manifest and hashes". A claim about live is only accepted when it is measured on the served bytes. GridAtlas makes that measurement automatic, after every push, and keeps the evidence for 90 days.

## 3. The invariant
After every change to main, a check that can fail proves that the public site serves exactly the committed bytes of the generation the pointer names. Any difference raises one alarm that stays open until a later check passes.

## 4. Drone View today
**Not kept.**
- cosmic's `.github/workflows/explore-code.yml` builds and deploys on every push and every night (`cron: '41 3 * * *'`, from fresh clones). Nothing compares the served `/explore-code/pilot/` with the commit, so the nightly rebuild can change live unnoticed.
- `tools/explore/live/smoke_live.py` (WP06/WP07) checks that the live page works, not which bytes it serves.
- Proof of live is by hand: the coordinator and L02's `push2proof.py prove` (ops/bin), which says it "never proves that the host SERVES it"; verdicts go into ops/LIVE-LOG.md.
- No pointer file yet (IG6's `pilot-live.json` is coming); until then the pointer is `pilot/build.json` and B09's build stamp.

## 5. A test
`live-bytes` for Drone View. It needs no browser and runs as a blocking job after `deploy` in explore-code.yml, and on dispatch:

```sh
# 1. What the commit says should be served: rebuild pilot/ exactly as the workflow does.
git worktree add --detach /tmp/lb "$SHA" && python3 /tmp/lb/tools/explore/theme/inject.py --out /tmp/lb-site/pilot
# 2. Hash it, then fetch every path live with ?v=$SHA&try=$n; retry for 20 min.
python3 tools/explore/live/live_bytes.py --expect /tmp/lb-site/pilot \
    --base https://code.globalgrid2050.com/explore-code/pilot/ --timeout-s 1200 --report work/live-bytes.json
#    The pointer names $SHA; every served file equals its expected SHA-256; exit 1 with one MISMATCH line per path.
# 3. On failure, open or refresh one issue labelled live-bytes; close it on the next pass.
```

Drill: serve the built folder locally with one byte changed in `pilot-grid.js`; the check must turn red and name that path. Run it nightly too: it would catch live changing with no commit.

vaccine filed: live-equals-pointer (IG4's CVAA package, from GRIDATLAS-WAY rule 1)
