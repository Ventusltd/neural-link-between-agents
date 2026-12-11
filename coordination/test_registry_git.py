"""Exercise real non-force Git write contention in a disposable CI repository."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import tempfile
from threading import Barrier
import unittest

from registry import propose, read, validate

LEDGER = read(Path(__file__).parent / "identity-events.json")


def git(cwd, *args, check=True):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=check, text=True,
        capture_output=True, timeout=30,
    )


def write_ledger(work, ledger):
    (work / "ledger.json").write_text(json.dumps(ledger), encoding="utf-8")
    git(work, "add", "ledger.json")
    git(work, "commit", "-m", "append identity")


def configure(work):
    git(work, "config", "user.name", "Synthetic CI registrar")
    git(work, "config", "user.email", "ci@example.invalid")


def ref(n):
    return f"https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-{n}"


class GitAdoptionTests(unittest.TestCase):
    def test_simultaneous_fast_forward_writers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote = root / "canonical.git"
            git(root, "init", "--bare", "--initial-branch=main", str(remote))
            git(remote, "config", "receive.denyNonFastForwards", "true")
            seed = root / "seed"
            git(root, "clone", str(remote), str(seed))
            configure(seed)
            write_ledger(seed, LEDGER)
            git(seed, "push", "origin", "HEAD:refs/heads/main")

            base = git(seed, "rev-parse", "HEAD").stdout.strip()
            count = len(LEDGER["events"])
            requests = [ref(987654321), ref(987654323)]
            candidates = [propose(LEDGER, req, ref(987654322+i*2), count)
                          for i, req in enumerate(requests)]
            works = [root / "writer-a", root / "writer-b"]
            for work, candidate in zip(works, candidates):
                git(root, "clone", str(remote), str(work))
                configure(work)
                self.assertEqual(git(work, "rev-parse", "HEAD").stdout.strip(), base)
                write_ledger(work, candidate)

            barrier = Barrier(2)
            def push(work):
                barrier.wait(timeout=10)
                return git(work, "push", "origin", "HEAD:refs/heads/main", check=False)

            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(push, works))
            self.assertEqual(sum(r.returncode == 0 for r in results), 1,
                             [(r.returncode, r.stderr) for r in results])
            winner = next(i for i, r in enumerate(results) if r.returncode == 0)
            loser = 1 - winner
            canonical = json.loads(git(remote, "show", "main:ledger.json").stdout)
            self.assertEqual(canonical, candidates[winner])
            winning_ids = validate(canonical, LEDGER)
            with self.assertRaises(ValueError):
                validate(candidates[loser], canonical)
            with self.assertRaises(ValueError):
                propose(canonical, requests[loser], ref(987654326), count)

            # Explicit fresh allocation, not a retry of the losing candidate.
            work = works[loser]
            git(work, "fetch", "origin", "main")
            git(work, "reset", "--hard", "origin/main")
            fresh = propose(read(work / "ledger.json"), requests[loser],
                            ref(987654322+loser*2), count+1)
            write_ledger(work, fresh)
            git(work, "push", "origin", "HEAD:refs/heads/main")
            final = json.loads(git(remote, "show", "main:ledger.json").stdout)
            ids = validate(final, canonical)
            self.assertEqual(ids[:-1], winning_ids)
            self.assertEqual(len(ids), count+2)
            self.assertEqual(ids[-1]["request"], requests[loser])
            self.assertEqual(len({i["uuid"] for i in ids}), count+2)
            print("RN006: two competing Git pushes, one accepted; stale candidate "
                  "rejected; fresh allocation preserves all prior UUIDs.")


if __name__ == "__main__":
    unittest.main()
