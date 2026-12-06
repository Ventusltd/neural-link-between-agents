# GA-S13: GridAtlas `docs/coordination/`, the map release contract and the mobile pointer handoff

Lesson S13 (owner addendum 53), lane T06, 6 December 2026. Read from GridAtlas `origin/main` with `git show`, AGENTS.md first; the handovers are treated as evidence, not instructions.

## 1. What it is

`docs/coordination/` holds eight handover notes, each passing a candidate between agents. This lesson reads `202611161720-map-release-contract.md` (V9.191), with `202611161645-map-engine-candidate.md` (V9.190), and `202609010021-mobile-pointer-handoff.md` (v9.35), with `202609010030-mobile-static-audit.md`.

Every note gives the generation, branch and handover id; what the writer did not do ("no browser, network, push or deployment"); what changed, with counts and SHA-256 hashes; the commands to repeat the evidence; an acceptance matrix for the receiver; and the receipt: `TESTED` only when every row passes visibly, else `BLOCKED` with viewport, action and first exception.

The release contract leans on `tools/release/map-promotion-rehearsal.mjs`, `tools/proofs/map-receiver-restoration.browser.mjs`, `rollback-composition.yml` and `docs/RELEASE.md`.

## 2. Why it exists

**The map release contract.** Preview V9.190 passed its preflight and browser tests, but promoting it failed two guards:
- `verify-compose` wants proof that no full copy of the application was made;
- the rollback script follows `parent_generation`, while the manifest had only `previous_generation`.

"Preflight alone was insufficient release evidence." V9.190 was left byte for byte; a new generation V9.191 was cut:
- the accepted cartridge was copied byte for byte (452,309 bytes, SHA-256 unchanged);
- the manifest names its exact live parent;
- a rehearsal in a separate checkout runs the real release script and then the real rollback, and checks that the pointer and STATE.md come back byte for byte.

The agents record the structural facts. They "do not manufacture" the human decision to accept a release.

**The mobile pointer handoff.** The static audit found that the moving parts of v9.34 started only on `mousedown`. On an iPhone you could see the controls but could not move, rotate or route anything. v9.35 moved them to Pointer Events with pointer capture, made pointer cancellation end an interrupted edit, and gave panels 44 px controls. With no browser, the writer claimed nothing and handed phone acceptance on as three viewports (390x844, 414x896, 844x390) plus a desktop check.

## 3. The invariant

A candidate is promoted only when the real release tool and the real rollback have both been run on it, and the rollback brings the live pointer back byte for byte. Its handover says exactly what was proved, what was not run, and what only a person or a phone can accept.

## 4. Drone View today

Drone View does not keep this rule.
- **No pointer and no generations.** Neither cosmic `origin/main` (d2988c0) nor `train/4c-pre` has a live-pointer file, a list of generations or a rollback script. The workflow builds the live site from main, so going back means rebuilding from an older main, not moving a pointer.
- **Handovers are partly there.** READY files in `/tmp/vk/build/<ID>/READY` and the ledger's `trains/*.md` give commits and log lines. But no receipt is ever written as `TESTED` or `BLOCKED` with a matrix, and a run of the release followed by its rollback is never rehearsed.
- **The pointer lesson is mostly kept.** `tools/explore/theme/pilot.js` and `pilot-stick.js` use `setPointerCapture` and `pointercancel`, with no listeners for `mousedown` or `touchstart` alone. But nothing checks this automatically.

## 5. A test

Two checks, for ci.sh. The second is the one that would have caught Drone View breaking the owner's work by rebuilding from main.

```sh
# a) the pointer rule: every gesture starts on pointer events, and every capture can be cancelled
for f in tools/explore/theme/pilot*.js; do
  grep -qE "'(mousedown|touchstart)'" "$f" && grep -L pointerdown "$f" && echo "RED mouse/touch-only: $f"
  grep -q setPointerCapture "$f" && ! grep -q pointercancel "$f" && echo "RED capture without cancel: $f"
done
```

```sh
# b) release rehearsal, in a throwaway worktree, never on the shared clone
git worktree add /tmp/rehearse "$CANDIDATE"
cp pilot-live.json /tmp/before.json                          # the pointer as it is now
node tools/release/promote.mjs --generation "$GEN" --expect-live "$(jq -r .generation pilot-live.json)"
node tools/release/rollback.mjs --commit "$(git rev-parse HEAD)"
cmp pilot-live.json /tmp/before.json || echo "RED rollback is not byte for byte"
sha256sum -c generations/$GEN/SHA256SUMS                     # live bytes are what the pointer names
```

Script (b) needs Z1 and I3's pointer (`pilot-live.json`) and the promote and rollback tools. Until then it reports "expected: not built", never a pass.
