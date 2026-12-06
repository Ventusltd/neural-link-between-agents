# GA-S2: the pointer. `atlas/current.json`, `atlas/modules.json`, and why the live composition is the only truth

Lesson by H1 for GRIDATLAS-SCHOOL. Read at gridatlas origin/main 8a36eba8 (6 December 2026) and cosmic origin/main d2988c0. Read-only.

## 1. What it is
- **`atlas/current.json`** is the one file that says what GridAtlas is right now. Its schema is `gridatlas.current.v2` and its architecture is `IMMUTABLE_SHELL_PLUS_HASHED_CARTRIDGES`. It names:
  - the **generation** live now (202612061623) and the one before it (`previous_generation` 202611222343);
  - one frozen **shell** (`releases/202608300453-atlas-v9/index.html`), the whole application as it was published in August, never edited since;
  - the **cartridges**, in an explicit `cartridge_order` (10 tonight). Each cartridge is one small module with its path, its slot (what it replaces or adds), its **SHA-256**, its contract and what it can do;
  - **`last_known_green`**, a published release known to work;
  - the **contracts** it promises: `new_full_application_folders: 0`, `cartridge_sha256_required: true`, `cartridge_order_explicit: true`, `shell_mutation_forbidden: true`;
  - the provenance (which repository and commit each borrowed thing came from), the composition manifest, and a plain-words `composition_note` that says what changed and that no owner acceptance is recorded.
- **`atlas/index.html`** is the composer, a stable page that almost never changes (last changed 28 November). On every visit it fetches `current.json` with `no-store`, refuses an unknown schema or architecture, fetches the shell, fetches each cartridge, **computes its SHA-256 in the browser and refuses to run it if it does not match** (`SHA-256 mismatch`), puts each one in its slot, and writes `window.__GRIDATLAS_ATLAS__` with the generation and each loaded hash, so anyone can see what actually ran.
- **`atlas/modules.json`** (`gridatlas.modules.v1`) is the map of folders: composer, cartridges, manifests, state, immutable releases, UI source. Its rule: timestamps go on scopes, manifests and outputs, never on stable module names.
- `atlas/README.md` says it in three lines: the only changeable application pointer is `atlas/current.json`; new features must be bounded cartridges; never copy the whole application.

## 2. Why it exists
The CVAA vaccine of 30 August (`202608301321-gridatlas-amnesia-vaccine.txt`) describes the problem. By then the repository had 8 full copies of the app and 25 timestamped workflows, and the live release id was written in five or more places (index.html four times, two manifests, a state file). Each AI session could not see what the last one had built, so it built a fresh copy and a fresh driver. The vaccine called this "hostile amnesia". The cure: memory lives in files a machine checks, not in a model. There is one pointer, a published thing is never edited, and a change is a small hashed part added to a known base. The AI "has no memory but cannot break structure". Since then the pointer has changed only 8 times on main, each change one reviewable commit with its way back named (tonight's: revert 8a36eba8, or point back to 202611222343).

## 3. The invariant
**What is live is exactly what `current.json` names, byte for byte by SHA-256; nothing published is ever edited, and going live or going back is one change to that one file.**

## 4. Drone View today: no
Drone View has no pointer. The workflow `.github/workflows/explore-code.yml` rebuilds the whole Explore Code site from cosmic main on every push. `tools/explore/theme/inject.py` copies whatever `theme/pilot*.js` and `.css` files exist on main into `explore-code/pilot/` (lines 8 and 32 to 45), overwriting the last release in place. So:
- what is live is "whatever main was when the last build ran", not a named generation;
- nothing checks the bytes a phone receives against a list of hashes;
- a file deleted or emptied on main disappears from live without anyone deciding it. That is how WP15 (cosmic 018159d, 17:35Z) took the pylons away: a rule matched nothing in the data, and the next build shipped the empty result;
- going back means a new commit and another 17-minute build, and STATUS.md records "verified rollback time: none yet".
PROTECT-1 (lane GV1) is building the missing pieces: dated folders `explore-code/pilot/v/<generation>/`, a pointer, and a preview link first.

## 5. A test that would have caught it
A gate that runs on every push to cosmic and every deploy (outline):
```
# 1. Pointer exists and names a generation folder that exists
jq -e '.generation and .modules' explore-code/pilot/current.json
test -d explore-code/pilot/v/$(jq -r .generation explore-code/pilot/current.json)
# 2. Every module listed has the bytes its hash says (same check GridAtlas's composer runs in the browser)
jq -r '.modules[] | "\(.sha256)  v/\(gen)/\(.path)"' current.json | sha256sum -c
# 3. No published generation folder changed: for every v/<gen>/ already on the live site,
#    git diff --name-only <last-deploy>..HEAD -- explore-code/pilot/v/ must list only NEW folders
# 4. Preservation: the new generation's manifest lists every module of the previous one
#    as inherited, improved, changed or removed; "removed" needs a line naming the owner's say-so
# 5. Live read-back: fetch https://code.globalgrid2050.com/explore-code/pilot/current.json and
#    each module; hashes equal the pointer's, else roll the pointer back
```
Check 4 alone would have stopped 018159d's silent loss: pylon drawing changed from "towers at vertices" to "zero towers", and nobody had authorised a removal.

Toward the acid test: when the owner opens Drone View on his phone, he gets a release someone chose and can name, and a bad one is undone in one line instead of one build.
