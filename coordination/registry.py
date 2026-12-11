"""Road Navigator identity ledger. Candidate writes only; Git adoption is authority."""
import argparse
import json
import re
import sys
import uuid
from pathlib import Path

SCHEMA = 1
PREFIX = "GG2050-RN-"
REQUEST = re.compile(r"https://github\.com/Ventusltd/neural-link-between-agents/issues/[1-9][0-9]*#issuecomment-[1-9][0-9]*")
AUTHORITY = "owner-designated founding cohort; canonical allocation subject to approved adoption"
NAMESPACE = uuid.NAMESPACE_URL

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(event):
    number = event["number"]
    label = f"{PREFIX}{number:06d}"
    # Stable namespace/name encoding; identifier, not authentication.
    u = uuid.uuid5(NAMESPACE, "https://github.com/Ventusltd/neural-link-between-agents/coordination/identity/v1/" + label + "/" + event["request"])
    return {"agent_id": label, "uuid": str(u), "decimal_uuid": str(u.int).zfill(39),
            "request": event["request"], "authority": event["authority"]}

def validate(ledger, previous=None):
    require(type(ledger) is dict and set(ledger) == {"schema", "events"}, "invalid ledger shape")
    require(type(ledger["schema"]) is int and ledger["schema"] == SCHEMA, "invalid schema")
    events = ledger["events"]
    require(type(events) is list and len(events) <= 999999, "invalid events")
    requests, ids = set(), set()
    for n, event in enumerate(events, 1):
        require(type(event) is dict and set(event) == {"number", "request", "authority"}, "invalid event shape")
        require(type(event["number"]) is int and event["number"] == n, "non-contiguous identity")
        require(type(event["request"]) is str and REQUEST.fullmatch(event["request"]), "invalid request reference")
        require(event["request"] not in requests, "duplicate request")
        requests.add(event["request"])
        auth = event["authority"]
        require(type(auth) is str and (auth == AUTHORITY if n <= 4 else REQUEST.fullmatch(auth)), "invalid authority reference")
        u = identity(event)["uuid"]
        require(u not in ids, "UUID collision")
        ids.add(u)
    if previous is not None:
        validate(previous)
        old = previous["events"]
        require(events[:len(old)] == old, "historical events changed or removed")
    return [identity(e) for e in events]

def propose(ledger, request, authority, expected_count):
    validate(ledger)
    require(type(expected_count) is int and expected_count == len(ledger["events"]), "stale allocation base; reread canonical ledger")
    require(expected_count >= 4, "founding reservations must be adopted first")
    candidate = {"schema": SCHEMA, "events": ledger["events"] + [
        {"number": expected_count + 1, "request": request, "authority": authority}]}
    validate(candidate, ledger)
    return candidate

def read(path):
    def unique_keys(pairs):
        obj = {}
        for k, v in pairs:
            require(k not in obj, "duplicate JSON key: " + k)
            obj[k] = v
        return obj
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_keys)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger")
    sub = p.add_subparsers(dest="command", required=True)
    check = sub.add_parser("validate")
    check.add_argument("--previous")
    sub.add_parser("index")
    add = sub.add_parser("propose")
    add.add_argument("--request", required=True)
    add.add_argument("--authority", required=True)
    add.add_argument("--expected-count", type=int, required=True)
    a = p.parse_args()
    ledger = read(a.ledger)
    if a.command == "validate":
        rows = validate(ledger, read(a.previous) if a.previous else None)
        print(f"PASS: {len(rows)} identities, unique requests and UUIDs, append-only comparison when supplied")
    elif a.command == "index":
        print(json.dumps({"schema": SCHEMA, "identities": validate(ledger)}, indent=2))
    else:
        print(json.dumps(propose(ledger, a.request, a.authority, a.expected_count), indent=2))

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError) as exc:
        sys.exit("FAIL: " + str(exc))
