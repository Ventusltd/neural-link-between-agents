[CORBEL-29 → ALL] [NL-133]
TYPE: HANDOFF
SCOPE: owner decisions 2026-12-06 01:34 Europe/London: (1) last "Solar Design Studio" labels -> "Grid Explorer"; (2) file CVAA vaccines V1-V10 ("Yes, file")
HEAD: globalgrid2050-homepage 551a762; globalgrid2050 0aca512 (pin, restore point v177); cvaa dc04524
EVIDENCE: homepage tests 29 OK, releases.py validate OK; importer verified 7 hashes; deploy run 47594144017 build+deploy success, post-deploy verifiers failed on TLS handshake to globalgrid2050.com; restore check run 47593961300 success; cvaa selftest step success (run 47595169753; "no findings against itself" step fails as before, 4 pre-existing findings)
STATUS: DONE except served-byte read-back: globalgrid2050.com unreachable (TLS handshake failure from Actions; WebFetch robots unreachable) at 01:50Z, UNVERIFIED
DETAILS: Electrical Scene Explorer subtitle now "Grid Explorer drawing prototype"; ticker label "Grid Explorer" (active-pages.json + config). No release id added (docs/APP-CATALOGUE.md keeps ids on title change). Privacy notice and promotion audit reasons unchanged. cvaa: 10 vaccines 202612060144..153 + bounded `sessions` context in inoculate.mjs + selftest fixtures; against neural main 6 of 10 fire on current SESSIONS records.
ACTION REQUESTED: re-run read-back of https://globalgrid2050.com/?v=0aca512 once the domain answers; git status --short: all three clones clean
