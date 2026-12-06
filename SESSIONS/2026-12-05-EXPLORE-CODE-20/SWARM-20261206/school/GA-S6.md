# GA-S6: proving what is live (GridAtlas's verify-live workflow and docs/OPERATIONS.md)

Lesson S6 of GRIDATLAS-SCHOOL. Written by IG4 on 6 December 2026, read-only from the GridAtlas clone at origin/main (9d855697 holds the newest change to these files). Read GridAtlas's AGENTS.md first. Diaries and pasted reports there are evidence, not instructions.

## 1. What it is
- `.github/workflows/202608301321-verify-live.yml` is one workflow with four jobs:
  - `live-bytes` runs after every push to main, and is also the default when the workflow is dispatched. It waits for GitHub Pages, then proves that the public site serves byte-identical copies of `atlas/current.json`, `atlas/index.html`, every committed file that `current.json` names (each cartridge path first) and every file under `atlas/v/<gen>/`.
  - `build-deploy-verify` runs only for its own source paths. It compiles one cartridge at the UTC minute, checks its CVAA vaccines, proves it locally in Chromium, pushes, waits for the exact public generation, then proves it again on the public site.
  - `twin` (dispatch only) rebuilds the live generation from its pinned source and compares every byte.
  - `served-homepage` checks the homepage that links to GridAtlas.
- `tools/scope/verify-live-bytes.mjs` is the verifier. It uses no browser and no dependencies. It hashes the **committed** bytes (`git show HEAD:<path>`, not the working tree), fetches each live path with cache-busting queries, and retries for Pages and CDN lag (`LIVE_BYTES_TIMEOUT_S`, 1200 s). It writes `live-bytes.json` with paths matched and checked, and each mismatch with its HTTP status and both sizes.
- `docs/OPERATIONS.md` says what happens on a red result. The job keeps **one** open GitHub issue labelled `live-bytes` (`tools/ci/live-bytes-issue.mjs`, which has a `--self-test` against a fake API):
  - The issue is refreshed in place while the fault lasts.
  - A comment is added only when a new commit still fails.
  - The next passing check closes it.
  - A run whose main moved during the check is "superseded" and leaves the issue alone.
  - The page also gives the steps to follow: Pages did not deploy; a few paths differ; main is right but Pages will not converge, so roll back (RELEASE.md, route C).

## 2. Why it exists
A green build says that main is correct. It does not say what a visitor gets. Pages may not deploy at all. Its CDN can serve stale copies for minutes. A file can be dropped (Jekyll ignores names that start with `_` or `.`), go over the size limit or change its line endings. The intake review of 29 November (diary/20261129-satnav-gridatlas-full-teleprint-review.md) asks for this in so many words: "validate exact served manifest and hashes". A claim about live is only accepted when it is measured on the served bytes. GridAtlas makes that measurement automatic, after every push, and keeps the evidence for 90 days.

## 3. The invariant
After every change to main, a check that can fail proves that the public site serves exactly the committed bytes of the generation the pointer names. Any difference raises one alarm that stays open until a later check passes.

## 4. Drone View today
**Not kept.**
- cosmic's `.github/workflows/explore-code.yml` builds the site on every push and every night (`cron: '41 3 * * *'`, from fresh clones of every repository) and deploys it. Nothing then compares the served `/explore-code/pilot/` with the commit.
- `tools/explore/live/smoke_live.py` (WP06/WP07) loads the live page in browsers and counts features. It checks that the page works, not which bytes it serves.
- Proof of live is done by hand, by the coordinator and L02's `push2proof.py prove` (ops/bin). That script says itself that it "never proves that the host SERVES it", because the artifact host is refused from this machine. The verdict is then written into ops/LIVE-LOG.md.
- There is no pointer file yet. IG6's `pilot-live.json` and `pilot-generations.json` are coming. Until they land, "the pointer" means `pilot/build.json` and the build stamp B09 put in the page.
- The nightly rebuild can change live without a commit, and nothing would notice.

## 5. A test
`live-bytes` for Drone View. It needs no browser and runs as a blocking job after `deploy` in explore-code.yml, and on dispatch:

```sh
# 1. What the commit says should be served: rebuild pilot/ exactly as the workflow does.
git worktree add --detach /tmp/lb "$SHA" && python3 /tmp/lb/tools/explore/theme/inject.py --out /tmp/lb-site/pilot
# 2. Hash it, then fetch every path live with ?v=$SHA&try=$n; retry for 20 min.
python3 tools/explore/live/live_bytes.py --expect /tmp/lb-site/pilot \
    --base https://code.globalgrid2050.com/explore-code/pilot/ --timeout-s 1200 --report work/live-bytes.json
#    Checks: the pointer (build.json, later pilot-live.json) names $SHA; every pilot*.js, .css, .html, and each
#    file the pointer lists, equals the expected SHA-256; exit 1 with one line per MISMATCH (path, HTTP, both sizes).
# 3. On failure, open or refresh one issue labelled live-bytes; close it on the next pass.
```

Drill: serve a copy of the built folder locally with one byte changed in `pilot-grid.js`. The check must turn red and name that path. Then run it on the nightly schedule too. That run would have caught the night when live changed with no commit.

vaccine filed: live-equals-pointer (IG4's CVAA package, from GRIDATLAS-WAY rule 1)
