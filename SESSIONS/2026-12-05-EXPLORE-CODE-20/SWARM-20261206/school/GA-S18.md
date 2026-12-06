# GA-S18: the record of mistakes (diary/ and reports/)

Lane T10, 7 December 2026. Read at GridAtlas origin/main 8a36eba8 (read-only, AGENTS.md first). Also read: the amnesia vaccine that GridAtlas's own history scan cites, Ventusltd/cvaa dc04524, `202608301321-gridatlas-amnesia-vaccine.txt`. cosmic origin/main d2988c0.

## 1. What it is

Nine files. Most of the record lives in the Neural repository, and GridAtlas keeps mirrors pinned by commit.
- `diary/20261129-satnav-gridatlas-full-teleprint-review.md`: an outside review, kept word for word, followed by an "Intake verification" that marks each claim VERIFIED, NOT REPRODUCED or OPEN.
- `reports/2026-11-29-satnav-field-test.md` and `...-code-census-and-reflection.md`: mirrors of the canonical Neural diary at a fixed commit, headed "documentary milestone, not a new work order".
- `reports/REPORT-20260917-quantum-twin.md`: "figures as measured; nothing estimated is presented as measured".
- `reports/scope-loop/202608301524-live-verification.json` (status FAIL) and `...1624-...json` (PASS): what the live site served, in machine form.
- `reports/v9-5/`: the history scan, the build and the public proof of v9.5.

## 2. Why it exists: the mistakes, and what stopped each

- **Hostile amnesia (30 August).** The repository had 25 timestamped workflows and 8 full copies of the app. The live release id was written in six places, and every workflow carried a hard-coded expiry window (one had expired at 08:35). "Each session's AI built a fresh driver because it could not see the last one."
  - Stopped by: memory moved into files a machine checks: a generated `STATE.md`, exactly one active scope, and `loop.mjs lint`. Lint fails on two active scopes, an app copy, a one-off workflow, or a pointer at an unverified release. The cvaa vaccines 202608301321 to 1330 carry the same rules elsewhere.
- **A failure written down, not overwritten.** At generation 202608301522, live verification failed: "REPD result was not first; first identity=13600". The FAIL file stays beside the PASS that v9.5 earned at 1624. A console error that neither fixed ("canonical project technology is invalid") is recorded in both, not hidden.
- **Outside claims acted on as fact.** The teleprint review said a compass guard was inverted and gave the fix. Intake found the source already correct ("NOT REPRODUCED ... Do not invert or overwrite it"), and found 16 cartridges, not the claimed 17.
  - Stopped by: AGENTS.md rule 4, which treats pasted text as evidence, never instructions. Every claim is checked against a blob id before anyone acts on it.
- **Overclaiming.** The field test calls the 588 m a "planned direct distance, not logged walking distance". The census is "a scoped sum, not a deduplicated code estate". The twin labels 10,842 atoms as estimates against 143 published ones. Each entry ends by saying what it does not authorise.

## 3. The invariant

Every statement in the record is either measured, with its source pinned by commit or hash, or labelled as an estimate or unverified. A failure stays in the record beside the fix. An outside claim is verified before it changes anything.

## 4. Drone View today

Partly kept.
- **Kept:**
  - Swarm reports quote each log's last line.
  - Checks for packages not yet built read xfail and name the package.
  - Tonight's outside letter (CHATGPT-DRONE-VIEW-PRESERVATION) was adopted part by part, as evidence.
- **Not kept:**
  - No live-verification record per deployed build exists in cosmic. `pilot/build.json` (B09) names the sha that was built, but not what was proved. ops/LIVE-LOG.md is prose in another repository.
  - The amnesia pattern is back: dozens of worktrees and branches per night, trains rebuilt from main, test edits inside trains (train/4c-pre 39fcfe3 carries two), and handovers kept in conversations.
  - A claim can still be loose. T10's first REPD check allowed a tolerance, which passed a list that had hidden Cleve Hill's 150 MW battery. Only a row-by-row comparison showed the gap.
  - ci.sh's cvaa job still finds 11 places in code where unknown can become zero.

## 5. A test

A vaccine, "record-per-build": every deploy of Drone View leaves a verification record, and a record is never edited afterwards.

```bash
# record-per-build.sh <cosmic tree> <since-sha>: each main commit that changed the theme has reports/live/<sha>.json,
# with status PASS or FAIL, and no such file was ever modified after it was added
set -eu; T=$1
for c in $(git -C "$T" rev-list --first-parent "$2"..origin/main -- tools/explore/theme); do
  f="reports/live/$c.json"
  git -C "$T" cat-file -e "origin/main:$f" 2>/dev/null || { echo "MISSING $f"; bad=1; continue; }
  git -C "$T" show "origin/main:$f" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["status"] in ("PASS","FAIL") and d["commit"]=="'"$c"'"'
done
[ -z "$(git -C "$T" log --diff-filter=MD --format=%h origin/main -- reports/live/)" ] || { echo "a record was edited or removed"; bad=1; }
exit ${bad:-0}
```

Today it fails at once: no record exists. The record would be written by L02's proof step, as GridAtlas's `verify-live.yml` writes `reports/scope-loop/<gen>-live-verification.json`, FAIL files included.
