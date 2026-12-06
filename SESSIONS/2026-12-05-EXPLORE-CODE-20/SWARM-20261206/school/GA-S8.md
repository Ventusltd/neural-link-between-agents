# GA-S8: the bounded scope loop and the pull-request gate

Lane D7, 6 December 2026. Read at GridAtlas origin/main 8a36eba8, read-only, AGENTS.md first.

## 1. What it is

- `.github/workflows/202608301321-scope-loop.yml` does one scope per run. It rebuilds its context (`tools/scope/loop.mjs lint` and `state`, `tools/proofs/run-current.mjs`) and reads the one active scope (`loop.mjs next`). It makes one deterministic change (`tools/scope/advance.mjs`), checks again (`verify-compose.mjs`, `run-current.mjs`, `lint`), then commits and pushes once. It starts its own next run at least 65 s later, so each scope gets its own minute stamp. After the last one it starts `202608301321-verify-live.yml`. The loop is now retired: the file is marked `# scope-loop-mode: retired` and runs only by hand. `loop.mjs lint` enforces this: a closed ledger with a `schedule:` fails.
- `.github/workflows/pr-file-size-guard.yml` runs on every pull request:
  - `size-guard` sizes each added or modified file with `git cat-file -s`, using a sparse checkout without file contents. It fails any file over 5 MB unless `.github/large-files-allowlist.txt` lists it with a reason.
  - `cartridge-gate` runs `node tools/ci/pr-gate.mjs --base <sha>` on Node 22.23.4, pinned exactly. It runs every check that was once run by hand before a cut: lint, `STATE.md` parity, the proofs of every touched and live generation, `verify-compose` and the loader registry. All of them run, so one run reports everything that is wrong.
- `tools/scope/lib.mjs` `ACTIVE_WORKFLOWS` is an exact list of nine workflow files. Lint fails if any other file is present, and it expects exactly 21 retired workflows in the archive.

## 2. Why it exists

The comments in `lib.mjs` give the history. The repository "once accumulated one-off workflows faster than it retired them": 21 now sit in the archive. Automation pushed to main without checking each step. The loop allowed one scope, one proof and one commit per run, and switched itself off when the work closed.

Two gaps were left. With the loop retired, a cartridge "could be composed, hashed, pushed and served with nobody having run its proof". And bulk data kept arriving through pull requests. The size guard came on 29 September 2026. On 28 October the hand-run cut checks moved into the same file rather than a tenth one, so "the budget stays at nine".

Twice a workflow was added without being registered. Lint then failed on every run until the list was updated, and `STATE.md` could not be regenerated. Adding to the budget "is a decision that gets written down rather than a number that gets nudged".

## 3. The invariant

Nothing reaches main unless a registered gate has run on that exact commit first. That means one scope per run, every pull request through the same checks, a fixed list of workflows, and no file over the size budget without a written reason.

## 4. Drone View today

Drone View does not keep this rule.
- None of cosmic's three workflows runs on `pull_request`. `.github/workflows/explore-code.yml` rebuilds and deploys on every push to main and every night (`cron: '41 3 * * *'`). No gate runs before publishing.
- The checks live only on the build machine (`tools/explore/theme/ci.sh`, `gate.sh`, the browser queue). A push that skips them still deploys.
- The first-load budget (`tools/explore/theme/test_pilot_static.py:196-197`) was raised to 1,250,000 bytes, "temporary, owner addendum 37". The reason is written down, but it is a nudged number that only a local test enforces. There is no per-file size guard. Drone View streams GridAtlas data rather than copying it, so the risk is code size, not data.
- Nothing registers workflows. Trains are squashed by hand (WP09), the opposite of one scope per commit.

## 5. A test

Add `tools/explore/theme/ci/test_pr_gate.py`, with no browser, run by `ci.sh` and by a new `pull_request` workflow:

```
wf = sorted(Path('.github/workflows').glob('*.y*ml'))
assert [p.name for p in wf] == REGISTERED        # listed in the repo; changed only with a reason
assert any('pull_request' in p.read_text() and 'ci.sh' in p.read_text() for p in wf), 'no PR gate'
assert 'needs:' in Path('.github/workflows/explore-code.yml').read_text(), 'deploy does not wait for the gate'
for p in changed(base):                           # git diff --name-only --diff-filter=AM base HEAD
    assert size(p) <= 512_000 or p in allowlist(), p
assert first_load_bytes() <= BUDGET               # one budget file, never edited inside a test
```

At cosmic origin/main this fails on its second line, because no pull-request gate exists. That is the gap that let a push to main rebuild over the owner's work.
