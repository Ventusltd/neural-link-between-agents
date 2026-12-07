#!/usr/bin/env bash
# CVAA vaccines against the tree under test (lane C1, order VACCINE-5). Called by ci.sh beside its own jobs, or alone:
#
#     tools/explore/theme/ci_cvaa.sh TREE
#
# CVAA (github.com/Ventusltd/cvaa) is used at one pinned commit, CI_CVAA_SHA, never a branch. The files inoculate needs
# are taken from that commit with git archive into a fresh folder for every run and removed after it, so nothing cached
# can drift. inoculate runs with its lock check on and with --no-write: it changes nothing in the tree or in CVAA.
#
# A vaccine may fire up to its count in ci_cvaa_baseline.tsv. That file was measured once, on the commits it names; the
# "expected" verdict comes from it, never from this run (the disease self-grading-check names). Above its count, or a
# vaccine that is not in the file at all: BROKEN. Below its count: a line says to lower it. QA_STRICT=1: every finding
# is BROKEN. Prints ci.sh's line format (job | test | file:line | owner | what) and one summary line.
# Exit 0 green, 1 red, 2 could not run (never a pass).
#
# Environment: CI_CVAA_SHA (the pin), CI_CVAA_REPO (a clone of CVAA that has the pin, default /home/claude/src/cvaa),
# CI_CVAA_BASELINE (default: ci_cvaa_baseline.tsv beside this file). Needs node, git, python3. No network unless the
# pin is missing from the clone, when one git fetch of that commit is tried.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TREE="${1:?usage: ci_cvaa.sh TREE}"
SHA="${CI_CVAA_SHA:-86ba655a4c441867b6e980e892b0d1f1befa82ea}"
REPO="${CI_CVAA_REPO:-/home/claude/src/cvaa}"
BASE="${CI_CVAA_BASELINE:-$HERE/ci_cvaa_baseline.tsv}"
t0=$(date +%s)
cant() { echo "BROKEN  cvaa | could not run | tools/explore/theme/ci_cvaa.sh:? | C1 | $1"
         echo "cvaa COULD NOT RUN (never a pass): $1; pin ${SHA:0:12}"; exit 2; }
command -v node >/dev/null || cant "node is not installed"
[ -d "$TREE" ] || cant "no tree at $TREE"
[ -f "$BASE" ] || cant "no baseline file at $BASE"
case "$SHA" in *[!0-9a-f]*|"") cant "CI_CVAA_SHA must be a full commit sha, not a branch or tag: $SHA";; esac
[ ${#SHA} -eq 40 ] || cant "CI_CVAA_SHA must be the full 40-character sha: $SHA"
if ! git -C "$REPO" cat-file -e "$SHA^{commit}" 2>/dev/null; then
  git -C "$REPO" fetch -q origin "$SHA" 2>/dev/null && git -C "$REPO" cat-file -e "$SHA^{commit}" 2>/dev/null \
    || cant "CVAA commit $SHA is not in $REPO and could not be fetched"
fi
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
git -C "$REPO" archive "$SHA" inoculate.mjs vaccines vaccines.lock tools/antibody-runner.mjs | tar -x -C "$W" \
  || cant "git archive of $SHA failed"
TREE_ABS="$(cd "$TREE" && pwd)"
(cd "$W" && nice -n 10 node inoculate.mjs "$TREE_ABS" --no-write --json) > "$W/out.txt" 2> "$W/err.txt"; rc=$?
secs=$(( $(date +%s) - t0 ))
if [ $rc -ne 0 ] && [ $rc -ne 1 ] || ! grep -q '^{"schema":"cvaa.run.v1"' "$W/out.txt"; then
  cant "inoculate exited $rc without a result ($(grep -m1 -E 'REGISTRY INVALID|fatal|Error' "$W/err.txt" "$W/out.txt" | cut -c1-160))"
fi
grep '^{"schema":"cvaa.run.v1"' "$W/out.txt" | QA_STRICT="${QA_STRICT:-0}" python3 -I -c '
import json, sys, re
base_path, sha, secs = sys.argv[1], sys.argv[2], sys.argv[3]
base = {}
for line in open(base_path):
    if not line.strip() or line.startswith("#"): continue
    f = line.rstrip("\n").split("\t")
    if len(f) < 3 or not f[1].isdigit(): print(f"BROKEN  cvaa | baseline | {base_path}:? | C1 | malformed line: {line.strip()[:120]}"); sys.exit(2)
    base[f[0]] = (int(f[1]), f[2])
strict = sys.argv[4] == "1"
d = json.load(sys.stdin)
target = d["target"]
broken, expected, lower, ran, fired, skipped = [], [], [], 0, 0, 0
for r in d["results"]:
    name, n = r["vaccine"], len(r["findings"])
    if r["state"] == "skipped": skipped += 1; continue
    ran += 1
    if r["state"] == "warn" and r.get("intrinsic_level") == "warning": continue   # a warning-level vaccine never fails a run in CVAA either
    if n: fired += 1
    cap, where = base.get(name, (0, "not in the baseline"))
    if n and (strict or n > cap):
        why = "QA_STRICT=1" if strict else f"{n} findings, baseline {cap} ({where})"
        for m in r["findings"]:
            loc = re.match(r"(?:D\d+ )?([\w./-]+\.\w+(?::\d+)?)", m)
            broken.append(f"BROKEN  cvaa | {name} | {loc.group(1) if loc else chr(45)} | - | {why}: {m[:220]}")
    elif n:
        expected.append(f"EXPECTED  cvaa | {name} | {base_path.rsplit(chr(47), 1)[-1]} | - | {n} findings within the baseline {cap} ({where})")
    if not strict and name in base and n < cap:
        lower.append(f"LOWER  cvaa | {name} | {n} findings now, baseline {cap}: lower it in {base_path.rsplit(chr(47), 1)[-1]} (a ratchet only falls)")
print(f"\n== cvaa: vaccines from CVAA {sha[:12]} against {target}")
for x in broken + expected + lower: print(x)
verdict = "RED" if broken else "GREEN"
print(f"cvaa {verdict}: pin {sha[:12]}; {ran} vaccines ran, {fired} fired, {len(broken)} broken findings, {len(expected)} vaccines within the baseline, {skipped} not evaluated (never counted as a pass); {secs} s")
sys.exit(1 if broken else 0)
' "$BASE" "$SHA" "$secs" "${QA_STRICT:-0}"
