# GA-S15: the GridAtlas preview PR flow (PRs 171 to 176): base-path, generation cut, phone check, promotion

Lane GA1. Read at GridAtlas origin/main 8a36eba8, after its AGENTS.md. I ran the flow tonight as #175 (preview) and #176 (promotion).

## 1. What it is

A change reaches users in two pull requests. The first is a preview; the second, after the preview has been checked, makes it live.

1. **Preview PR (additive).**
   - It adds `atlas/manifests/<G>-composition.json`, `atlas/v/<G>/current.json`, `atlas/v/<G>/index.html` (the live loader, byte for byte), any new module under `atlas/modules/`, and `tools/proofs/<G>-<name>.proof.mjs`.
   - G is read from the clock: `date -u +%Y%m%d%H%M`.
   - The pinned pointer is the manifest put through `deriveCurrent` and `rerootForPreview` (`tools/release/lib.mjs`). That is the check `tools/release/release-generation.mjs` makes.
   - Production (`atlas/current.json`, `STATE.md`, `atlas/index.html`) is not touched.
   - Examples: #171 = 202612060240, V9.197 plus `atlas/modules/202612060240-base-path.js`. #175 = 202612062335, V9.216 (202612040127) plus base-path, the Drone View hand-off and `sheet-above-dock`.
2. **Gate.** Run `node tools/ci/pr-gate.mjs --base origin/main`, the same script CI runs. It covers:
   - lint and STATE parity;
   - the proofs of every touched generation;
   - `run-current`, which needs `tools/proofs/<generation>-<id>.proof.mjs` for every live cartridge;
   - `verify-compose`, the loader registry, the overlay suites, `twin/preserve.mjs` and `replicate-generation --offline`, and keys.
3. **Phone check.** `tools/custom-domain/base-path-browser.py` and `tools/drone-view-handoff/preview-browser.py` run at 390x844 with touch, and serve the checkout at both addresses through Playwright routing.
4. **Promotion PR (#172, #176)**, stacked on the preview branch, with two commits:
   - (a) the promotion generation `<G'>`, which is the preview manifest plus `promoted_from_preview`, its pinned copy, a promotion proof, and edits to older proofs so they accept the new live state;
   - (b) the **release commit**: only `atlas/current.json` (= `deriveCurrent(manifest G')`) and `STATE.md` (`node tools/scope/loop.mjs state`).
5. **Way back:** `git revert <release commit>`. Rehearse it: after the revert the pointer and STATE must be byte-identical to main, and the gate must exit 0.

## 2. Why it exists

- Hand-cut generations kept defects alive: stale manifests, and proofs asserting the generation before the one they ran against (see the header of `tools/recompose.mjs`).
- A bad release had no way back until `rollback.mjs` and the revertable release commit existed.
- Tonight, three times, the gate refused things the eye would have passed:
  - V9.216 cartridges with no generation-matched proof;
  - a gazetteer marker check (`Promise.all` against `allSettled`);
  - a cartridge cut at the live generation with no source builder (twin), which is why the promotion is its own generation, exactly as #172 did.
- The phone check caught what no gate could: the compact dock covered the card's "3D".

## 3. The invariant

Users get only what was previewed: a hash-pinned composition that passed the full gate and a phone check. It goes live by a separate commit that moves one pointer and can be reverted.

## 4. Drone View today

- Drone View has a pointer (`pilot-live.json`) and dated releases, but changes have been built from main and published directly.
- It has no preview-then-promote pair of PRs, no proof per cartridge named by its generation, and no rehearsed revert.
- See cosmic `tools/explore/theme/` and the GA-S2, S5 and S7 lessons.

## 5. A test

```
# On the promotion branch:
node tools/ci/pr-gate.mjs --base origin/main                  # must exit 0
git diff --name-only HEAD^ HEAD | sort                        # must be exactly: STATE.md atlas/current.json
git worktree add --detach /tmp/rev HEAD && cd /tmp/rev
git revert --no-edit HEAD
git diff --quiet origin/main -- atlas/current.json STATE.md   # the way back restores main byte for byte
node tools/ci/pr-gate.mjs --base origin/main                  # and stays green
```

## Mistakes to avoid (from tonight)

- Hold the cartridge bytes exactly. You may move an `after` anchor only when you write the move down; #175 moved the hand-off to sit after the last V9.216 cartridge.
- A browser control must fail. Count a sandbox timeout that also hits live main as environmental, never as a pass.
- Tap each control at its own coordinates. Being visible is not enough: in V9.216 the dock covered "3D".
- Never force-push. Make fixes as new commits (a revert plus a merge in #176).
