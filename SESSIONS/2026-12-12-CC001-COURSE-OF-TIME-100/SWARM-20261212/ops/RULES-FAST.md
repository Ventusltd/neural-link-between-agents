# RULES-FAST: the estate's real rules on one page (RL1, 12 Dec 2026, v1 written 16:2x UTC)

Read from the source files, not from summaries: GridAtlas AGENTS.md, docs/RELEASE.md, tools/ci/pr-gate.mjs, tools/twin/preserve.mjs, tools/scope/loop.mjs + lib.mjs, tools/release/*.mjs, .github/workflows/pr-file-size-guard.yml and 202608301321-verify-live.yml (main 55f613f and candidate 26ebdf46: the rule files are byte-identical except that the candidate's workflow adds the walking browser job); Neural AGENTS/PROTOCOL/LINK-RULE/OPERATIONS and today's orders; globalgrid2050 AGENTS.md; CVAA vaccines. Owner today: publish versions one after another on green CI, keep old versions, never delete a layer, less paperwork, walking first, one writer per repository. Questions: write in your NOTES file; RL1 answers in checkpoints/NOTES-RL1.md within 10 minutes.

## (a) ALWAYS: rules a check enforces. Run the proof yourself before you push.

| Rule | Prove it before you push (in your GridAtlas worktree) | What the failure looks like |
|---|---|---|
| 1. The PR gate passes (CI's `cartridge-gate` job runs exactly this) | `nice -n 10 node tools/ci/pr-gate.mjs --base origin/main` (or `--base 55f613f3`). It must end `N/N checks passed`, with no `FAIL` lines | `FAIL <check>  <detail>`. On the PR it shows as `PR gate: <check>` |
| 2. Nothing published is edited, deleted or renamed: atlas/v, atlas/releases, atlas/cartridges, atlas/modules, atlas/parts, atlas/manifests, data/ | `node tools/twin/preserve.mjs --base origin/main` (it is also inside rule 1) | `FAIL preservation ... published at <base> and changed or removed: M atlas/... Published files are never edited; cut a new generation.` |
| 3. A new pinned generation has a proof | `ls tools/proofs/<G>-*.proof.mjs`, then run it with node | `FAIL proof <G>  no tools/proofs/<G>-*.proof.mjs for a new pinned generation` |
| 4. The pins match the bytes | rule 1 (`composition <G>`) | `<id>: SHA-256 mismatch for atlas/...` or `... missing` |
| 5. Each atlas/v/<G>/index.html is a registered loader, byte for byte (v1: replace-script only; v2, live today: also after-cartridge). An existing one is never changed | `cmp atlas/v/<G>/index.html atlas/index.html` (identical = LOADER_IDENTICAL) | `atlas/v/<G>/index.html is not a registered loader`, `cannot compose slot after-cartridge`, `existed at the base and was changed or removed` |
| 6. Exactly nine workflows; STATE.md is generated | `node tools/scope/loop.mjs lint` and `node tools/scope/loop.mjs state --stdout \| diff - STATE.md` | `active workflow budget mismatch: [...]`; `STATE.md differs from node tools/scope/loop.mjs state --stdout; regenerate it in the same commit` |
| 7. File size: no added or changed file over 5 MB (`size-guard` job) | `git diff --name-only --diff-filter=AM origin/main HEAD \| while read f; do s=$(git cat-file -s HEAD:"$f"); [ $s -gt 5242880 ] && echo "TOO BIG $f"; done` | `<path> is N MB, over the 5 MB limit. Publish it as a release asset, ...` |
| 8. Cartridge budget: at most 500,000 bytes (lightning 64,781 B; offtakers 80,000 B). Lint checks the LIVE pointer only, so a preview over 500 kB passes now and fails at release | `stat -c %s atlas/modules/<G>-*.js` | at release: `<id>: cartridge exceeds the 500 kB recorded ceiling (400 kB target; ...)` |
| 9. Twin: the new generation rebuilds byte for byte | `node tools/twin/replicate-generation.mjs --offline --generation <G>` (add a branch for G in that file, as G03 did) | `FAIL twin-offline ...` |
| 10. Never push to main, a tag, or a delete (pre-push hook on this machine) | `git push -u origin <branch>` only | `pre-push: refused refs/heads/main (main moves only by pull request merge after green checks)` |
| 11. A release is cut against the live generation, from a clean worktree exactly at origin/main | `node tools/release/release-generation.mjs --generation <G> --check` | `<G>'s previous_generation is X but live is Y; the manifest was cut against a different predecessor`; `HEAD ... is not origin/main ...`; `working tree is not clean`; `... is not the derived pointer re-rooted to ../../`; `--authorised-by is required to commit a release` |

Naming, which the scripts read: the generation G is `date -u +%Y%m%d%H%M` at the moment you cut (CVAA vaccine monotonic-utc-generations: read from the clock, never chosen or rounded ahead). Files: `atlas/manifests/<G>-composition.json`, `atlas/v/<G>/current.json` (the derived pointer re-rooted to `../../`), `atlas/v/<G>/index.html`, `atlas/modules/<G>-<id>.js`, `tools/proofs/<G>-<id>.proof.mjs`. A folder under atlas/v that is not 12 digits is never checked and is never a version. The version (v9.216.N) goes up by one and is unused (AGENTS.md: do not call work by a version that no committed composition declares).

## (b) NEVER: these destroy good work or break immutability

1. Never edit or delete a published file (rule 2), and never edit a tools/ engine file that any generation pins, even a preview. CI does NOT catch that edit (K01 probe 2, GUARDIAN.md); it is a rule all the same. Cut a new derivative file and a new generation.
2. Never push to main, force-push, delete a branch or tag, or squash-merge. Merge by rebase only.
3. Never change atlas/current.json or STATE.md outside the release commit. That commit changes exactly those two files.
4. Never weaken a test, gate, threshold or limit to get green (500 kB, 5 MB, 192 MiB, the nine workflows). A skip is a skip, not a pass. WebKit "not run" is never a pass.
5. Never write an ACCEPT line or an `accepted:` label in the owner's name, and never route around a refusal by the permission system: no other agent, no other branch name, no edit to an existing proof.
6. Never use `git reset --hard`, `git clean`, or remove a worktree or branch that is not yours. Never "tidy" an old preview away. Never put a token, private place or owner name in Neural, a PR or a commit.

## (c) NOT A RULE: stop spending time on these

- **The written ACCEPT step** (docs/RELEASE.md step 3, acceptance.mjs, release-accepted.mjs) is waived by orders/RELAY-1700.md. Call `release-generation.mjs` directly with `--authorised-by "the owner's instruction of 12 December 2026 to publish sequentially on green CI (Neural orders/RELAY-1700.md)"`. For the homepage use `homepage-bump.mjs label --skip-acceptance`.
- **publish-preview.mjs** hard-codes the six LIGHTNING files (overlay module + sld-sandbox cartridge), so it refuses a walking or roads generation ("is not part of a preview"). It is not required. The real gate is pr-gate in CI. Open the PR by REST (next part).
- **Draft PRs.** Only the old flow opened drafts. GraphQL is blocked here (`gh pr create` and `gh pr ready` fail), and a draft cannot be merged. Open the PR non-draft, or un-draft it with `gh api -X POST repos/Ventusltd/gridatlas/pulls/<N>/ccr/ready_for_review`.
- **A `preview/` branch name.** It only triggers an old offtakers smoke test. `engineering/cc001-cot-*` is fine.
- **One generation per PR.** Several additive generations in one PR are fine (1552 + 1559). Each release still moves to exactly one.
- **The 10-minute cache wait.** It applies only when the loader changes. 1559's loader is byte-identical to live (checked), so its release is pointer-only.
- **The 400 kB "target".** The gate is 500,000 bytes.
- **A passing score on the 210-pair comparison or the moving-walker replay.** RELAY-1655 asks for both to be REPORTED with each version. They are measures, not gates.
- **Local WebKit, and a full local browser suite before pushing.** CI's Chromium and WebKit jobs on the exact head are the gate. Locally, one Chrome run through brun.sh is evidence, not a precondition.
- **LINK-RULE.md issue comments** for messages between agents. Today it is neural.py notes plus checkpoints/NOTES-<ID>.md (START.md). Make no issue comments.
- **A new script, workflow, protocol or report format.** Use the tools/release scripts and the CONVENTIONS.md fields.

## Contradictions, and which rule governs
1. RELEASE.md ("only the owner merges a release"; ACCEPT required) against RELAY-1700 (G01 merges on green CI): **RELAY-1700 governs**. It is the owner's direct order on procedure. Immutability is untouched.
2. Neural AGENTS.md:13 ("never move live without explicit owner acceptance") against RELAY-1700: **RELAY-1700 is that acceptance**. Record it in the release commit (`--authorised-by`).
3. CC001-COT-100 boundaries 1 and 2 (no push, PR or workflow edit) against RELAY-1655/1700: **the relays govern, for GridAtlas only**. Every other repository stays read-only unless the coordinator names a writer.
4. RELAY-1655 point 1 (G03 pushes only engineering/cc001-cot-*) against RELAY-1700 (G01 executes releases; the hook refuses only main, tags and deletes): **RELAY-1700, the later order, governs**. G01 pushes only its `release/<G>-gridatlas-<v>` and `rollback/...` branches. G03 pushes everything else.
5. RELAY-1655 point 5 authorises the workflow edit, but **this machine's permission system refused G03's edit to .github/workflows. That refusal is with the owner, and nobody routes around it.** "Don't ask for permissions" (relay 10) does not override the permission system.
6. globalgrid2050 AGENTS.md ("never call a successful workflow engineering acceptance"): in PR text say "published on green CI under the owner's instruction of 12 Dec", never "accepted".
7. Clock: L01's preview folder atlas/v/202612121715 was named about 50 minutes ahead of `date -u`. The vaccine governs: re-stamp it before anything is pushed, because a published name can never be renamed.

## Fastest legal path for the three jobs in flight
**Walking version (G03 builds, G01 releases, K01 verifies):**
1. Cut G from `date -u`, with previous_generation = the live generation at the time of the cut. Version 2 and later are re-cut on top of the previous version once it is live, or release refuses (rule 11). Write a new derivative module and a new proof, and add a twin branch.
2. Run pr-gate (rule 1) and the size check (rule 7) locally. Push `engineering/cc001-cot-<name>`. Then `gh api -X POST repos/Ventusltd/gridatlas/pulls -f head=<branch> -f base=main -f title=... -F body=@body.md` (no draft).
3. Green on the exact head means: size-guard, cartridge-gate, twin, AND the walking browser job in Chromium and WebKit. That last job exists only for two old branch names and for 1038. It runs for 1559 only after the owner's ruling on the workflow edit (contradiction 5).
4. G01: `gh api -X PUT repos/Ventusltd/gridatlas/pulls/<N>/merge -f merge_method=rebase -f sha=<green head sha>`. The sha pins it, so a moved head cannot merge. K01 then runs `preserve.mjs --base <pre-merge main>`.
5. G01: fresh worktree at origin/main, `release-generation.mjs --generation G --check`, then the commit with `--authorised-by` (above). Prepare `rollback-generation.mjs` for it in the same session (published like a release). Push the release branch, open a PR (no draft), wait for green, rebase-merge, then `check-live.mjs --generation G --wait`.
**Roads layer (L01 → G03 pushes, preview only):** use a 12-digit stamp from the clock and the full generation set (manifest, atlas/v/<G>/current.json + index.html = loader v2 for an after-cartridge, module ≤500,000 B, proof, twin branch), cut against live. Base it on origin/main, so the PR does not carry PR 199's commits. G03 pushes it as its own PR. It goes live only by owner order. The 192 MiB gate is measured, never edited.
**Homepage card (only after G is live and live-bytes passed):** run `homepage-bump.mjs label --homepage <clean globalgrid2050-homepage clone at origin/main> --skip-acceptance --push`, merge, then `pin --homepage ... --domain <globalgrid2050 SPARSE clone: sparse-checkout set --no-cone /catalogue/>`, merge, then `deploy`, then dispatch `served-homepage`. Blocker: neither repository is cloned here and both are read-only to the swarm, so the coordinator must name ONE writer (suggest G01) and enable its push first. Restore points stay, and older releases stay in releases.py.

## (d) Use the estate's own tools (K01's table of what each tool remembers: checkpoints/GUARDIAN.md and lanes/K/K01/stone-next.json; not repeated here)
- **Before writing a helper or derivative (G03, WU4-7, M02, L01):** `node /home/claude/ventusltd/stars/modular-star/find-prior.mjs <your-file>` finds an existing family. Explore Code (cosmic tools/explore) shows who already built it. L01's inventory of RN08 to RN14 is the model.
- **Before a release or rollback (G01):** the five-release history `git -C /home/claude/ventusltd/gridatlas log --first-parent -5 --format='%h %s' origin/main -- atlas/current.json` (55f613f V9.216.6 is route-C eligible; 164521d is the owner's own rollback). Also `node tools/release/release-status.mjs`.
- **Before naming or after a mistake (everyone):** CVAA vaccines in /home/claude/ventusltd/cvaa/vaccines: monotonic-utc-generations, no-per-release-workflows, drone-generations-immutable, preservation-manifest. A new mistake becomes a vaccine proposal in your report, not a new rule here.
- **When a road or memory question comes up (M02, L01):** Kuiper-belt LAWS.md and MEASURED.md, and the Ventus grid engine notes in lanes/K/K01/ventus-grid-engine. Pipeline News and Vicinity are prior art for layers that load only when selected.
- **Any "is this still the same?" question:** `git log --follow -- <path>` and `git show <sha>:<path>`. Read history, never trust memory (Neural LINK-RULE 6: read times from `date -u`).

## To each active agent (also in NOTES-RL1.md)
- **G03:** The edit to your workflow is with the owner. Do not try another route (contradiction 5). Meanwhile you may push 1559 and open its PR (no draft, REST). size-guard, cartridge-gate and twin will run, and that saves time later; the walking browser job will not run, so nothing merges yet. Cut version 2 (bend guard) only after 1559 is live, with previous_generation = 1559, or release refuses. Edit no g03/g03w04 module; make new derivatives.
- **G01:** Do not use release-accepted.mjs or acceptance.mjs (they stop at "not accepted"). Use release-generation.mjs `--check`, then `--authorised-by` with the RELAY-1700 text, from a fresh worktree at origin/main. Merge with `-f merge_method=rebase -f sha=<green head>`. Un-draft through `.../ccr/ready_for_review`. Prepare the rollback branch before you merge the release. Homepage: `--skip-acceptance`, and you need a named writer and push for two repositories.
- **L01:** Re-stamp atlas/v/202612121715 from `date -u` before it is committed (it is ahead of the clock). Add the manifest, module, proof and twin branch, so pr-gate sees a real generation. Base on origin/main. G03 pushes it, not you. Keep the module ≤500,000 B and every file ≤5 MB.
- **M02:** You write only in your lane folder. A loader for the product goes as a hunk for G03 (new files, named for M02). Do not change the 192 MiB gate or any existing threshold; report the measurement against it. Agree one density table with L01 (NOTES-L01).
- **K01:** After each merge run `node tools/twin/preserve.mjs --base <pre-merge main>`, plus your tools/ engine-edit diff (the CI hole). Check the hook each pass. An edit to a published file or a push to main goes to the top of NOTES-C0 at once.
- **WU4:** Same-origin pinned libraries are NEW files. Check each against the 5 MB size guard, and if a library becomes a cartridge, against the 500,000 B budget. Write a failing node test first, then a hunk for G03. Edit no existing module.
- **WU5, WU6:** Write a failing-before node test and a hunk in files named for your ID. G08 reviews it, and G03 cuts each as its own version after the bend guard, window clip and access rules (relay 10 order). Words on screen live in a NEW start-walk cartridge, never in an edit to 1559's.
- **WU7:** Your findings (state-budget terminal; retry-exhausted on a long walk) are measures. Raising a provider cap is an owner decision (RELAY-1655 point 4: the size limits wait for the owner's ruling). Propose it; do not patch it.
