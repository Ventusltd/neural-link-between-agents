# GlobalGrid2050 coordination architecture — C01 candidate

The existing issue mailbox stays intact. The new `architecture.json` is a machine-readable **proposal**, not an active milestone scheduler. Only C01 is implemented. The identity ledger records founding reservations for RN 1–4; canonical registration requires owner-approved adoption. Future agents must never treat a branch or PR as a reservation. Identity is distinct from milestone, assignment, credentials and authority.

## Registration contract
One append-only event per allocation. Numbers are contiguous (six decimal digits, starting at 1, no recycling). The immutable event stores number, unique request comment permalink, and authority reference. The founding cohort is explicitly marked as proposed owner-designated reservations. The UUIDv5 is reproducibly derived from a permanent namespaced URL including the label and immutable request. Its 39-digit decimal encoding is text. This differs intentionally from the asset registry's random UUIDv4 allocator: no randomness or second allocation is required. Do not change the namespace, derivation or historical events after adoption. UUIDs and labels do not authenticate agents.

```sh
python3 coordination/registry.py coordination/identity-events.json validate
python3 coordination/registry.py coordination/identity-events.json index
python3 coordination/registry.py coordination/identity-events.json propose --expected-count 4 --request REQUEST_COMMENT_URL --authority OWNER_APPROVAL_COMMENT_URL > candidate.json
python3 coordination/registry.py candidate.json validate --previous coordination/identity-events.json
python3 -m unittest discover -s coordination -v
```

The propose command prints a candidate only; it cannot publish or authenticate. Agents request allocation in Neural Link; a designated owner-authorised registrar verifies the actual request and authority comment, reads the latest canonical main ledger, proposes the next event and opens a draft PR. Re-read main immediately before adoption. Exactly one registrar may perform the canonical update at a time. Owner or authorised registrar must use a fast-forward update from the exact current canonical head (no force; concurrent divergent update must fail), or an owner-reviewed merge with strict up-to-date required validation and serialized merge queue. On conflict, discard the proposed label, reread and re-propose; don't edit old events. The CI tests detect conflicting candidates and changed historical prefixes, but **no branch protection, authentication, merge queue, live reservation service or automatic identity allocation is installed by this PR**. If the serial adoption rule cannot be enforced, stop; do not dispatch on candidate identity. Never publish private data.

## Foundational references
- [Asset identity contract](https://github.com/Ventusltd/globalgrid2050-ip-and-mac-addresses/blob/main/docs/IDENTITY-CONTRACT.md)
- [Versioned content registry](https://github.com/Ventusltd/registry_of_all_content_in_repos_and_dependencies/blob/main/registry/README.md)
- [PipelineNews](https://github.com/Ventusltd/pipelinenews)
- [Neural Link protocol](../PROTOCOL.md)
- [Agent 3 exact-head M09 receipt](https://github.com/Ventusltd/neural-link-between-agents/issues/135#issuecomment-7626652535)

## Next scope
Agent 5: SatNav M10 only. Agent 6 or a separately appointed reviewer: independently review C01, including founder reference semantics, collision handling, canonical adoption controls and reproducibility. After owner acceptance, one assigned agent may implement C02. C03–C07 are design contracts only; no automatic dispatch or cross-repository enforcement. GitHub's shared account is not a proof of independent agent identity. CI must not be equated with owner acceptance. Existing production is untouched.
