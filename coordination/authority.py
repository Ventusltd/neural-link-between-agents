"""Candidate approval-evidence gate; does not allocate or publish identities.

The caller must fetch comment metadata from GitHub's API, not from agent
supplied JSON, and provision an independently authorised reviewer ID via
trusted configuration. A shared account is never a human approval credential.
"""
import hashlib
from registry import REQUEST, require

API = "https://api.github.com/repos/Ventusltd/neural-link-between-agents/issues"
ISSUE = 135


def digest(body):
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def approval_body(agent_id, request, request_body):
    return f"GG2050 APPROVE {agent_id}\nREQUEST {request}\nSHA256 {digest(request_body)}"


def metadata(reference, fetch):
    require(type(reference) is str and REQUEST.fullmatch(reference), "invalid reference")
    issue, comment = reference.split("/issues/")[1].split("#issuecomment-")
    require(int(issue) == ISSUE, "wrong issue")
    row = fetch(f"{API}/comments/{comment}")
    require(type(row) is dict and row.get("id") == int(comment), "wrong comment")
    require(row.get("issue_url") == f"{API}/{ISSUE}", "wrong issue metadata")
    user = row.get("user")
    require(type(user) is dict and type(user.get("id")) is int and user["id"] > 0,
            "missing author identity")
    require(type(row.get("body")) is str, "missing body")
    require(type(row.get("created_at")) is str and row.get("created_at") == row.get("updated_at"),
            "edited or missing timestamps; new explicit receipt required")
    return row


def verify_approval(agent_id, request, authority, fetch, trusted_reviewer_ids):
    """Fail closed unless separate pre-authorised GitHub principal explicitly approves."""
    require(type(agent_id) is str and agent_id.startswith("GG2050-RN-") and
            len(agent_id) == 16 and agent_id[10:].isascii() and agent_id[10:].isdigit()
            and int(agent_id[10:]) > 0, "invalid agent ID")
    require(request != authority, "self-reference")
    require(type(trusted_reviewer_ids) in (set, frozenset) and trusted_reviewer_ids and
            all(type(i) is int and i > 0 for i in trusted_reviewer_ids),
            "no independently authorised reviewer configured")
    req, auth = metadata(request, fetch), metadata(authority, fetch)
    require(req["body"] == f"GG2050 REQUEST {agent_id}", "not an explicit registration request")
    require(auth["user"]["id"] != req["user"]["id"], "shared principal cannot approve itself")
    require(auth["user"]["id"] in trusted_reviewer_ids, "untrusted reviewer")
    require(auth["body"] == approval_body(agent_id, request, req["body"]),
            "approval does not bind exact registration request")
    require(auth["created_at"] > req["created_at"], "approval must follow request")
    return {"agent_id": agent_id, "request": request, "authority": authority,
            "request_sha256": digest(req["body"]), "reviewer_id": auth["user"]["id"],
            "status": "evidence-verified", "allocation": False}
