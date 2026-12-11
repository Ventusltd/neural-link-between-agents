import copy
import unittest

from authority import API, approval_body, verify_approval

AGENT = "GG2050-RN-000005"
REQ = "https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-11"
AUTH = "https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-12"


def row(n, author, body, date):
    return {"id": n, "issue_url": f"{API}/135", "user": {"id": author},
            "body": body, "created_at": date, "updated_at": date}


class AuthorityTests(unittest.TestCase):
    def setUp(self):
        request = f"GG2050 REQUEST {AGENT}"
        self.rows = {
            f"{API}/comments/11": row(11, 100, request, "2026-12-11T10:00:00Z"),
            f"{API}/comments/12": row(12, 200, approval_body(AGENT, REQ, request),
                                      "2026-12-11T10:01:00Z"),
        }
        self.req = self.rows[f"{API}/comments/11"]
        self.auth = self.rows[f"{API}/comments/12"]

    def verify(self, **kwargs):
        args = dict(agent_id=AGENT, request=REQ, authority=AUTH,
                    fetch=lambda url: copy.deepcopy(self.rows.get(url)),
                    trusted_reviewer_ids={200})
        args.update(kwargs)
        return verify_approval(**args)

    def test_positive_no_allocation(self):
        receipt = self.verify()
        self.assertEqual(receipt["status"], "evidence-verified")
        self.assertFalse(receipt["allocation"])
        self.assertEqual(receipt["reviewer_id"], 200)

    def test_untrusted_author(self):
        self.auth["user"]["id"] = 999
        self.auth["author_association"] = "OWNER"
        with self.assertRaises(ValueError):
            self.verify()

    def test_shared_owner_account(self):
        self.auth["user"]["id"] = 100
        self.auth["author_association"] = "OWNER"
        with self.assertRaises(ValueError):
            self.verify(trusted_reviewer_ids={100})

    def test_no_trusted_config(self):
        with self.assertRaises(ValueError):
            self.verify(trusted_reviewer_ids=set())

    def test_missing_comment(self):
        del self.rows[f"{API}/comments/12"]
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_issue(self):
        self.auth["issue_url"] = f"{API}/136"
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_comment_id(self):
        self.auth["id"] = 99
        with self.assertRaises(ValueError):
            self.verify()

    def test_edited_approval(self):
        self.auth["updated_at"] = "2026-12-11T10:02:00Z"
        with self.assertRaises(ValueError):
            self.verify()

    def test_edited_request(self):
        self.req["updated_at"] = "2026-12-11T10:02:00Z"
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_request_binding(self):
        self.auth["body"] = self.auth["body"].replace("issuecomment-11", "issuecomment-13")
        with self.assertRaises(ValueError):
            self.verify()

    def test_wrong_digest(self):
        self.auth["body"] = self.auth["body"].split("SHA256 ")[0] + "SHA256 " + "0"*64
        with self.assertRaises(ValueError):
            self.verify()

    def test_handover_not_request(self):
        self.req["body"] = "Dear Agent 5, your assignment is milestone 10"
        self.auth["body"] = approval_body(AGENT, REQ, self.req["body"])
        with self.assertRaises(ValueError):
            self.verify()

    def test_approval_before_request(self):
        self.auth["created_at"] = self.auth["updated_at"] = "2026-12-11T09:00:00Z"
        with self.assertRaises(ValueError):
            self.verify()

    def test_self_reference(self):
        with self.assertRaises(ValueError):
            self.verify(authority=REQ)

    def test_malformed_agent(self):
        for agent in ("GG2050-RN-000000", "GG2050-RN-5", "GG2050-RN-abcdef"):
            with self.subTest(agent=agent), self.assertRaises(ValueError):
                self.verify(agent_id=agent)

    def test_transport_failure_propagates(self):
        def unavailable(url):
            raise OSError("API unavailable")
        with self.assertRaises(OSError):
            self.verify(fetch=unavailable)


if __name__ == "__main__":
    unittest.main()
