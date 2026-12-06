# GA-S5: going back (rollback-composition.yml and docs/RELEASE.md)

Lane PO1, 6 December 2026. Read at GridAtlas origin/main 8a36eba8 (read-only; AGENTS.md read first).

## 1. What it is

- `.github/workflows/rollback-composition.yml`: a manual workflow (workflow_dispatch only). It takes three inputs: `to_generation` (12 digits), `reason`, and `confirm`, which must be exactly `ROLL BACK`. It runs `tools/rollback.mjs --to <G>`, regenerates `STATE.md`, then runs every gate before anything is pushed: `verify-compose.mjs` (the composition matches what is declared and hashed), `proofs/run-current.mjs` (the cartridge proof), and `scope/loop.mjs lint` (the ledger and the workflow budget). A final step refuses any change outside `atlas/current.json`, `atlas/state/live-set.json`, `atlas/manifests/*-composition.json` and `STATE.md`.
- `tools/rollback.mjs` ("route B"): cuts a new generation whose composition is an older shipped one. The target must be an ancestor through `parent_generation`. Every cartridge it names must still hash, from committed bytes, to the digest that generation recorded. The manifest records `restored_from`.
- `docs/RELEASE.md` and `tools/release/rollback-generation.mjs` ("route C"): a `git revert` of the last release commit. That commit changed only `atlas/current.json` and `STATE.md`, so the revert must give those files byte-identical to the commit before the release. The gates run again, and the revert goes on a `rollback/<G>-to-<P>` branch that is published like a release. The homepage goes back the same way: `releases.py promote gridatlas <previous id>`, then pin and served checks.

## 2. Why it exists

On 3 September 2026, ten generations were cut in three hours, each one repointing the live route. There was no way back except hand-editing the pointer at whatever hour someone noticed. The rollback tool was written as "the other half" of v9.83, which pinned products by commit and digest: a bad product cannot reach a release, and a bad release cannot stay on the pointer. It is manual on purpose ("nothing decides on its own that a release is bad"), and `confirm` is typed "because the one thing worse than no rollback is an accidental one". Releases are kept to two files so that each one can be reverted on its own, byte for byte.

## 3. The invariant

Going back changes only the pointer: it lands on bytes that already shipped and still hash to what they recorded, it passes the same gates as a release before it is pushed, and it never rebuilds or rewrites anything.

## 4. Drone View today

Drone View does not keep this rule.
- cosmic `.github/workflows/explore-code.yml` rebuilds the whole site on every push to main. It also rebuilds every night (`cron: '41 3 * * *'`), from `build.py` over fresh estate clones plus `tools/explore/theme/inject.py`, and deploys the result with `actions/deploy-pages`. Nothing that shipped is kept as an addressable artifact, and nothing points at one.
- The way back is a `git revert` and a push (Z1 holds the push; `/tmp/vk/build/bin/push-back.sh` only rehearses it on a scratch clone). That way back is a new build: different estate clones, a different cut time, and possibly different tool versions. "Back" is never byte-identical to what was live, and the nightly cron can change the live site with no commit at all.
- Releases are not small: a train squashes many packages, so reverting one train also reverts work that was fine.
- What is close to the rule: `pilot/build.json` (B09) names the sha being served, and `push2proof.py` reads the build log back. Both prove what was built, not that going back restores it.

## 5. A test

The check: build twice from the same commit and compare. Then revert the newest commit, build, and require the result to equal the build of its parent.

```bash
# rollback-bytes.sh <cosmic tree> <sha of the release to undo>
set -eu; T=$1; R=$2; P=$(git -C "$T" rev-parse "$R^")
build() { git -C "$T" worktree add -f --detach "/tmp/rb/$1" "$2" >/dev/null
  python3 "/tmp/rb/$1/tools/explore/build.py" --src "$SNAPSHOT" --out "/tmp/rb/$1.site/explore-code"
  python3 "/tmp/rb/$1/tools/explore/theme/inject.py" --site "/tmp/rb/$1.site/explore-code" --quiet
  (cd "/tmp/rb/$1.site" && find . -type f -print0 | sort -z | xargs -0 sha256sum) > "/tmp/rb/$1.sha"; }
build parent "$P"; build parent2 "$P"
cmp /tmp/rb/parent.sha /tmp/rb/parent2.sha        # a build is reproducible (fails today: cut time, clone drift)
git -C "$T" worktree add -f --detach /tmp/rb/rev "$R" && git -C /tmp/rb/rev revert --no-edit "$R"
build back "$(git -C /tmp/rb/rev rev-parse HEAD)"
cmp /tmp/rb/parent.sha /tmp/rb/back.sha           # going back restores the parent's bytes exactly
```

`SNAPSHOT` must be a pinned estate snapshot, not fresh clones. Today the first `cmp` would fail, and that failure is the finding: Drone View has nothing fixed to roll back to. The fix, in GridAtlas's shape: keep every deployed site under `releases/<sha>/`, serve through one small pointer file, and make going back a commit that changes only that pointer. The workflow that does it would be manual, need a typed confirmation, and gate on the pointer target's recorded hashes.

not a vaccine: a lesson, not a finding about one tree; the test above is offered for whoever builds the pointer.
