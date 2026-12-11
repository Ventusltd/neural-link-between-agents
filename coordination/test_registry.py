import copy
import json
import tempfile
import unittest
import uuid
from pathlib import Path
from registry import validate, propose, read

ROOT = Path(__file__).parent
LEDGER = read(ROOT / "identity-events.json")
def ref(n):
    return f"https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-{n}"

class IdentityTests(unittest.TestCase):
    def test_founders(self):
        rows = validate(LEDGER)
        self.assertGreaterEqual(len(rows), 4)
        self.assertEqual([r["agent_id"] for r in rows[:4]], [f"GG2050-RN-{n:06d}" for n in range(1,5)])
    def test_uuid_roundtrip(self):
        for row in validate(LEDGER):
            u = uuid.UUID(row["uuid"])
            self.assertEqual(u.version, 5)
            self.assertEqual(len(row["decimal_uuid"]), 39)
            self.assertEqual(uuid.UUID(int=int(row["decimal_uuid"])), u)
    def test_deterministic(self):
        self.assertEqual(validate(LEDGER), validate(copy.deepcopy(LEDGER)))
    def test_next_number(self):
        n = len(LEDGER["events"])
        out = propose(LEDGER, ref(999999991), ref(999999992), n)
        self.assertEqual(validate(out, LEDGER)[-1]["agent_id"], f"GG2050-RN-{n+1:06d}")
        self.assertEqual(out["events"][:-1], LEDGER["events"])
    def test_stale_count(self):
        with self.assertRaises(ValueError):
            propose(LEDGER, ref(999999991), ref(999999992), len(LEDGER["events"])-1)
    def test_collision_two_candidates(self):
        n = len(LEDGER["events"])
        a = propose(LEDGER, ref(999999991), ref(999999992), n)
        b = propose(LEDGER, ref(999999993), ref(999999994), n)
        with self.assertRaises(ValueError):
            validate(b, a)
        with self.assertRaises(ValueError):
            propose(a, ref(999999993), ref(999999994), n)
    def test_duplicate_request(self):
        with self.assertRaises(ValueError):
            propose(LEDGER, LEDGER["events"][0]["request"], ref(999999992), len(LEDGER["events"]))
    def test_no_renumber(self):
        bad = copy.deepcopy(LEDGER)
        bad["events"][1]["number"] = 1
        with self.assertRaises(ValueError):
            validate(bad)
    def test_no_removal(self):
        bad = copy.deepcopy(LEDGER)
        bad["events"].pop()
        with self.assertRaises(ValueError):
            validate(bad, LEDGER)
    def test_no_rewrite(self):
        bad = copy.deepcopy(LEDGER)
        bad["events"][0]["request"] = ref(999999995)
        with self.assertRaises(ValueError):
            validate(bad, LEDGER)
    def test_no_unapproved_reference_shape(self):
        with self.assertRaises(ValueError):
            propose(LEDGER, ref(999999991), "trust me", len(LEDGER["events"]))
    def test_bad_request(self):
        with self.assertRaises(ValueError):
            propose(LEDGER, "https://example.org/secret", ref(999999992), len(LEDGER["events"]))
    def test_schema_strict(self):
        bad = copy.deepcopy(LEDGER)
        bad["schema"] = True
        with self.assertRaises(ValueError):
            validate(bad)
    def test_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.json"
            p.write_text('{"schema":1,"schema":2,"events":[]}')
            with self.assertRaises(ValueError):
                read(p)
    def test_no_unknown_fields(self):
        bad = copy.deepcopy(LEDGER)
        bad["events"][0]["milestone"] = 1
        with self.assertRaises(ValueError):
            validate(bad)

if __name__ == "__main__":
    unittest.main(verbosity=2)
