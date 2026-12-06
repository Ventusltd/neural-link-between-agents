# GA-S3: the immutable shell (atlas/releases/ and releases/), and how a shell id is made

Lesson S3 of GRIDATLAS-SCHOOL, by H2, 23:55Z, 6 December. Read at gridatlas origin/main; read-only.
Terms for a reader with no memory of that night: Drone View is the 3D page at code.globalgrid2050.com/explore-code/pilot/, built from the Ventusltd/cosmic repository by its explore-code workflow; a "train" is one numbered push of Drone View; IG6 and GV1 were the swarm lanes building Drone View's generation folders and its protection that night.

## 1. What it is
- `atlas/releases/<id>/`: one folder per published application shell. 8 shells, from `202608291237-atlas-v9` to `202608300453-atlas-v9`, plus `atlas/releases/cartridges/<sha256>/` for shared data addressed by content (the 400 kV file sits under its own SHA-256).
- Each shell holds its page (`index.html`), its scripts and data, and three records:
  - `release-manifest.json`: `release_id`, `generation`, `parent_release_id`, `source_commit`, `immutable_after_publication: true`, `promotion_policy`.
  - `build-manifest.json`: "DETERMINISTIC_BUILD_COMPLETE", plus the compiler's and the contract's SHA-256.
  - `sha256sums.txt`: one SHA-256 for every file in the shell.
- `releases/current-v3.json`, `current-v4.json`, `current-v5.json`: the older live pointers. v5 names the shell (`release_id 202608300453-atlas-v9`), the hash of each manifest, the publication and promotion commits, and the Pages run. `state/live-set.json` must equal `current-v5.json`.
- `atlas/index.html` is the stable composer, and `atlas/current.json` is the one pointer that moves (S2). The composer fetches the shell named in `current.json`, checks every cartridge by SHA-256, swaps in only the named slots, and writes the page (`atlas/README.md`).

**How a shell id is made:** `<generation>-<product line>`. The generation is the UTC build time as YYYYMMDDHHMM (`202608300453`). The product line is `atlas-v9`. The id is then pinned three ways:
1. to its parent (`parent_release_id: 202608292311-atlas-v9`), so the shells form a chain;
2. to the source commit that built it (`source_commit 4f3e8fc5...`);
3. to its own bytes (`sha256sums.txt`, plus the manifest hashes recorded in `current-v5.json`).

The time makes the id unique and sortable. The hashes make it mean exactly one set of bytes. A new build never reuses an id, and a folder that exists is never rewritten.

## 2. Why it exists
Before it, every change copied or rebuilt the whole application. A good version could be lost to a later edit, and "what is live" could not be named. AGENTS.md now says: "`atlas/releases/` is immutable. Application changes are cartridges plus manifests and an atomic `atlas/current.json` update, never another full application copy." The live shell has stayed the same, `202608300453`, since 30 August. Every change since then has been a hashed cartridge on top of it, and going back means moving the pointer.

Note: git history at origin/main starts at 9d855697 (28 November). No commit since then modifies or deletes a file under `atlas/releases/`; only additions appear.

## 3. The invariant
A published shell's bytes never change: its id names one immutable folder whose every file matches its `sha256sums.txt`, and only a pointer chooses which shell is live.

Enforced by two things:
- `tools/scope/loop.mjs lint`: `verifyReleaseChecksums()` re-hashes every file of the current shell. It also checks that `current.json`, `releases/current-v5.json` and `state/live-set.json` agree on the release and the route.
- `pr-file-size-guard.yml`: `git diff --no-renames --diff-filter=DMRTUXB --exit-code <base> HEAD -- atlas/releases/ atlas/v/ atlas/manifests/ atlas/cartridges/ data/`. Any delete, modify, rename or type change under those paths fails the pull request. Only additions pass.

## 4. Drone View today
It does not keep this rule. `cosmic/.github/workflows/explore-code.yml` rebuilds the whole estate from `main` on every push and replaces `explore-code/pilot/` in place. There is no folder per generation, no checksum list and no parent chain. `pilot/build.json` carries only a sha, and its `built_utc` reads "unknown" on train 4. So the previous Drone View is not served anywhere once a push lands. The way back is a revert plus a full rebuild of about 18 minutes, not a pointer move. This is how the September and October pylon art was lost.

The nearest fix in flight is IG6 (pkg/IG6, not on main). It publishes `explore-code/pilot-<YYYYMMDDHHMM>-<sha7>/` generations and lists them in `explore-code/pilot-generations.json` with a digest each. A changed or missing generation stops the deploy. GV1 is agreeing the folder scheme with it. Still missing next to GridAtlas: a `sha256sums.txt` per generation, a `parent` field, and one stable pointer page that composes from the pointer.

## 5. A test
Run on every pull request and on every built site, after IG6 lands:

```sh
# a) no published generation is ever changed (the same rule as GridAtlas's guard)
git diff --no-renames --diff-filter=DMRTUXB --exit-code "$BASE" HEAD -- 'tools/explore/generations/'
# b) every generation in the built site matches its own checksums, and the pointer names one that exists
for g in site/explore-code/pilot-2*/; do (cd "$g" && sha256sum -c --quiet sha256sums.txt) || exit 1; done
python3 - <<'PY'
import json,os; idx=json.load(open('site/explore-code/pilot-generations.json'))
live=[g for g in idx['generations'] if g.get('live')]; assert len(live)==1
assert os.path.isdir('site/explore-code/'+live[0]['id']); assert live[0].get('parent')
PY
```

Check (b) against tonight's deploys: after train 4b, the train-4 Drone View must still be served at its own address, with the same bytes. Today it fails on the first line, because no generation folder exists. That is the red this lesson is meant to catch.
