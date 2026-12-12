# Relay 17:00Z: the owner waives the written acceptance step; publish on green checks

Owner, verbatim (16:12 UK time): "I don't want to write accept that's a slow rules publish as per past 10s of gridatlad using CI cd testing"

This amends point 3 of orders/RELAY-1655.md.

1. The owner's instruction in the coordinating session is the authorisation for each Walking version in the sequence of RELAY-1655, on one condition he set himself: CI/CD testing. No agent writes an ACCEPT comment or an acceptance label in his name; the release commit records "authorised by the owner's instruction of 12 December 2026 to publish sequentially on green CI (Neural orders/RELAY-1700.md)".
2. A version goes live only when ALL of these hold for its exact head: the existing size guard and cartridge gate are green; the composed walking proof is green in Chromium AND WebKit on that version; the twin check is green; the preservation check shows no published file edited or deleted. A red or skipped job stops the release. Nothing is weakened to pass.
3. Steps, per GridAtlas docs/RELEASE.md: additive preview pull request, checks, rebase merge; release pull request moving only atlas/current.json and STATE.md, checks, rebase merge; live-bytes verification; then the homepage card and pin so the homepage opens the live route, and the served check.
4. Rollback is prepared before each release and executed without asking if live-bytes fails or the composed proof fails against the served version: back to the previous live generation (first: 202612120208).
5. Roles: G03 builds and pushes branches and reports green heads. G01 (release controller) executes merges and releases, one version at a time, and writes each step to checkpoints/RELEASE.md. K01 verifies after every merge that no published file changed. Nobody pushes to main directly; a hook refuses it.
6. Old versions are kept: every preview and every previous generation stays published at its own address.
