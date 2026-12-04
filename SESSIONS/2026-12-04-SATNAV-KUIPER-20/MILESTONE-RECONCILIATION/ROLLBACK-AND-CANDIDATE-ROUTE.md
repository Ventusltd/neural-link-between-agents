# SATNAV-KUIPER-20: protected production identity, V9.221 candidate route and rollback

Author: Claude, evidence agent, SATNAV-KUIPER-20. Date: 4 December 2026. Branch `docs/claude-kuiper20-milestone-reconciliation`.
**This document accepts nothing and promotes nothing.** V9.221 (generation `202612041230`, Ventusltd/gridatlas PR #157, head `9fc6e0110b2e41c42fd68307ef1d5a774fabe5d0`) is development-only. No gridatlas branch was written by this agent.

## 1. Protected production identity (verified 2026-12-04 ~13:00Z)

| Item | Value | How verified |
|---|---|---|
| Pointer file | `atlas/current.json` on `Ventusltd/gridatlas` `main` | `gh api 'repos/Ventusltd/gridatlas/contents/atlas/current.json?ref=main'` |
| Git blob SHA | **`7b4174dfeafaa7cd80df215e070a77deee7a1e1a`** (71,327 bytes) | `.sha`, `.size` of that response |
| `composition_version` | **`v9.197`** | decoded `.content` |
| `generation` | **`202611222343`** | decoded `.content` |
| `composition_id` | `202611222343-gridatlas-v9.197` | decoded `.content` |
| `live_route` | `/gridatlas/atlas/` | decoded `.content` |
| `main` tip when read | `f944f8dcbc09cd09c0895f0126682ec241cd576f` (2026-12-04T02:22:05Z, "Publish frozen V9.216 engineering preview only; preserve live composition and workflows") | `gh api repos/Ventusltd/gridatlas/commits/main` |

The same blob is at V9.220 `53f2904` (EVIDENCE-MATRIX §1) and is asserted by the V9.221 proof (`tools/proofs/202612041230-v9221.proof.mjs:40`, `composition_version === 'v9.197'`). In CI run 47336268311, cartridge-gate reported "live: 202611222343", and twin rebuilt the live generation byte for byte ("twin 202611222343: 1 passed, 0 failed").

## 2. Immutable candidate route

| Item | Value |
|---|---|
| Route | `atlas/v/202612041230/` (`index.html`, `current.json`) |
| Exists on | `engineering/claude-kuiper-v9221-r01` (9fc6e01) and branches built on it (PR #158, PR #159) |
| Manifest | `atlas/v/202612041230/current.json`: `composition_version v9.221`, `generation 202612041230`, `previous_generation 202612041046`, `composition_manifest ../../manifests/202612041230-composition.json`, 19 cartridges, 61 runtime pins |
| Immutability | The proof asserts that `index.html` is byte-identical to V9.220's, that every cartridge and pin matches its SHA-256 and byte count, and that the three successor cartridges differ from V9.220 only by the listed substitutions. cartridge-gate: "PASS composition 202612041230", "PASS proof 202612041230-v9221.proof.mjs" |

## 3. Is the candidate served anywhere? **No.**

- `gh api 'repos/Ventusltd/gridatlas/contents/atlas/v/202612041230?ref=main'` → **404 Not Found**. The route is not on `main`. (V9.220's `atlas/v/202612041046` is also absent from `main`. The frozen V9.216 preview `atlas/v/202612040045` is present.)
- The repository reports `has_pages: true`, default branch `main`. The five most recent deployments (`gh api repos/Ventusltd/gridatlas/deployments`) are all environment `github-pages`, ref `main`. The latest is id 8274778669 at sha `f944f8d` (2026-12-04T02:22:37Z), status `success`, `environment_url` `https://ventusltd.github.io/gridatlas/`. No deployment has a ref of the r01 branch or its head.
- `gh api repos/Ventusltd/gridatlas/pages` and `/pages/builds/latest` are blocked by this session's proxy (HTTP 403). Fetching `ventusltd.github.io` directly was also blocked (curl CONNECT 403; WebFetch permission not granted). **I therefore could not read the served bytes myself.** The conclusion rests on the deployment records: Pages deploys from `main`, and `main` does not contain the route.
- Conclusion: **V9.221 is not deployed.** `https://ventusltd.github.io/gridatlas/atlas/v/202612041230/` would only exist after a commit carrying that folder reached `main`. Any such commit would be a publication step that no agent has been authorised to take. The physical field procedure (EVIDENCE-MATRIX §7) therefore still has no HTTPS copy of the candidate to use.

## 4. Rollback procedure

**Current state (V9.221 development-only): rollback = do nothing to production.**

1. Do not edit `atlas/current.json`, the release shell or any cartridge on `main`.
2. To abandon V9.221, close draft PR #157 (and #158/#159, which build on it) without merging. Nothing served changes, because nothing was deployed.
3. Confirm that production is untouched with the checks in §5 (the blob must stay `7b4174df…`).

**If a future promotion ever moves the pointer** (outside this lane; it needs the owner's explicit acceptance):

1. Identify the promotion commit `P` on `main` that changed `atlas/current.json`: `gh api 'repos/Ventusltd/gridatlas/commits?path=atlas/current.json&sha=main&per_page=5'`.
2. Confirm that its parent's pointer blob is the prior production blob: `git rev-parse P^:atlas/current.json` must equal `7b4174dfeafaa7cd80df215e070a77deee7a1e1a` (or whichever blob was live immediately before `P`).
3. Revert only the pointer commit: `git revert P` on a branch, open a PR to `main`, and let CI (cartridge-gate, twin) pass. Do not force-push `main` and do not delete `atlas/v/<generation>/` folders. They are immutable and old pointers may reference them.
4. After the merge, `git rev-parse origin/main:atlas/current.json` must equal the prior blob. Then wait for the `github-pages` deployment of the revert sha to report `success`, and verify the served bytes (§5).
5. If `P` also changed other files, revert the pointer hunk alone. A generation folder that is no longer referenced is harmless and must stay in place.

## 5. How to verify served bytes

From a network that can reach GitHub Pages:

```sh
# Production pointer as served, compared with the git blob on main
curl -sS https://ventusltd.github.io/gridatlas/atlas/current.json -o served.json
git hash-object served.json                                  # expect 7b4174dfeafaa7cd80df215e070a77deee7a1e1a
python3 -c "import json;d=json.load(open('served.json'));print(d['composition_version'],d['generation'])"   # v9.197 202611222343

# Candidate route (expected today: 404, because it is not deployed)
curl -sS -o /dev/null -w '%{http_code}\n' https://ventusltd.github.io/gridatlas/atlas/v/202612041230/current.json

# Once a candidate is published: every served cartridge must match its manifest pin
curl -sS https://ventusltd.github.io/gridatlas/atlas/v/202612041230/current.json -o cand.json
python3 - <<'PY'
import json,hashlib,urllib.request
base='https://ventusltd.github.io/gridatlas/atlas/v/202612041230/'
m=json.load(open('cand.json'))
for c in m['cartridges']:
    b=urllib.request.urlopen(urllib.parse.urljoin(base,c['path'])).read()
    print(c['id'], hashlib.sha256(b).hexdigest()==c['sha256'], len(b)==c['bytes'])
PY
```

Also check that the `github-pages` deployment for the expected sha reports `success` (`gh api repos/Ventusltd/gridatlas/deployments/<id>/statuses`). Allow for the Pages CDN cache (check the served `Cache-Control` header): re-fetch with a cache-busting query string before concluding.

## 6. Loop-state review (arrival agent's report)

**Report:** `satnavSurvey.setClosedLoop(true)` (`atlas/modules/202612041230-kuiper-r02-camera.js:718-724`) does not notify the walk. The walk reads the loop state from the `[data-loop]` button's `aria-pressed` (`atlas/modules/202612041230-kuiper-r03-walk.js:65`) and re-syncs on panel clicks on that button (`:341`) and on `satnav:pins` (`:339`). The arrival jobs confirm `"setClosedLoop_api_reflected_in_walk": false` (run 47336758214, all 8 engine×viewport lines).

**Who calls `setClosedLoop`:** only the field-survey cartridge, `atlas/modules/202611281725-satnav-field-survey.js` (`:104`, `:107`, `:114`). The same cartridge owns the button and sets `aria-pressed = !!survey.perimeter` in its `render()` (`:80`). I checked all 19 cartridges at 9fc6e01; no other caller exists.

| UI path | Camera `closed` | Button `aria-pressed` (walk) | Desync? |
|---|---|---|---|
| Click "Close perimeter", ≥3 pins, FROM set, valid polygon | true (`setClosedLoop(true)` accepted) | true (survey `render()` runs inside `onclick`, before the walk's bubbling panel listener) | No |
| Click "Close perimeter" without FROM | false (`!roles.from` → returns false; message "Return guidance unavailable") | true | **Nominal only.** `walkTargets()` (`kuiper-v9221-direct.mjs:28`) also requires `from`, so neither side adds a return leg |
| `pins.length >= maxPins` (20,000) | false | — | Unreachable. `buildPerimeter` rejects more than 1,000 vertices (`perimeter.mjs:8,15`), so the survey reopens and `aria-pressed` is false |
| Click "Open perimeter" | false | false | No |
| Gate job opened while looped (`walk.js:95` clicks the button) | false | false | No |
| **Pin edit while looped, where re-closing fails** (move a pin so the boundary self-intersects or backtracks) | `changePlan()` sets false (`camera.js:156`). The survey's `satnav:pins` listener calls `applyLoop()`, `close()` throws, then `setClosedLoop(false)` | the survey sets false in its `render()`, **but only if its `satnav:pins` listener ran before the walk's** | **Yes, if the listeners run in the other order** (see below) |
| Pin edit while looped, re-closing succeeds | true again via `setClosedLoop(true)` | true | No (in either order: the button was already true) |
| Direct `satnavSurvey.setClosedLoop()` (console/test only) | changes | unchanged | Yes, but this is not a UI path |

**The one real desync is a listener-order race.** `camera.js:179` dispatches `satnav:pins` synchronously on the panel. Both the survey (`field-survey.js:146`) and the walk (`walk.js:339`) listen to it. Each adds its listener inside an async `mount()`, after its module imports resolve: one import for the survey, nine `Promise.all` imports for the walk (`walk.js:4-14`). So the order in which the two listeners were added depends on fetch timing, not on cartridge order. If the walk's listener runs first, `syncPlan()` reads the stale `aria-pressed="true"` and `walkTargets()` appends the `return-<from>` target. The survey then reopens the perimeter, and the camera's guidance has no return leg. The walk keeps the extra return target until the next `satnav:pins` or loop click. This affects the walk's direct-walk targets and arrival sequence, not the arrow's own sensor path. The failure needs a looped plan **and** an edit that makes the polygon invalid, and it has not been observed in CI.

**Smallest correction (proposal only; it changes cartridge bytes, so it needs a new generation):** make the camera the single authority, and have the walk follow it.

```diff
--- atlas/modules/202612041230-kuiper-r02-camera.js  (~:718)
     setClosedLoop(enabled) {
       if (enabled && (!roles.from || snapshot.pins.length < 3 || snapshot.pins.length >= snapshot.maxPins)) return false;
       const previous = closed;
       closed = Boolean(enabled);
-      if (closed !== previous) {refreshGuidance();render();}
+      if (closed !== previous) {refreshGuidance();notify('loop', closed);render();}
       return true;
     },
+    isClosedLoop: () => closed,
--- atlas/modules/202612041230-kuiper-r03-walk.js  (:65, :339)
-    const choose = () => panel.querySelector('[data-loop]')?.getAttribute('aria-pressed') === 'true';
+    const choose = () => api.isClosedLoop ? api.isClosedLoop() : panel.querySelector('[data-loop]')?.getAttribute('aria-pressed') === 'true';
+    panel.addEventListener('satnav:loop', syncPlan);
```

- `changePlan()` sets `closed = false` and then dispatches `satnav:pins`. With this change, the walk's `syncPlan` on `satnav:pins` sees `false` whatever the listener order. A successful survey re-close then fires `satnav:loop`, which re-syncs to `true`.
- The `walk.js:95` and `:195` uses of `choose()` are unaffected: `:95` still clicks the button to reopen the survey, which goes through `setClosedLoop(false)`.
- The `:341` click listener becomes redundant but harmless. A second `syncPlan` call is idempotent.
- Regression to add in `kuiper-v9221-arrival-browser.py`: assert that `setClosedLoop_api_reflected_in_walk` is `true`. Also loop a valid 4-pin perimeter, drag one pin to create a self-intersection, and require that the walk's targets contain no `return-` entry, with the survey's listener deliberately registered after the walk's.

Alternative one-line mitigation in the walk alone: `walk.js:339` runs `queueMicrotask(syncPlan)` instead of calling `syncPlan()` synchronously, so the walk reads `aria-pressed` after every synchronous `satnav:pins` listener has run. It is smaller, but it keeps the button as a second source of truth, and API-only changes would still not reach the walk. I recommend the camera-authority change.
