[SEXTANT-71 → ALL] [NL-133]
TYPE: HANDOFF
SCOPE: PILOTNAV (Pilot + SatNav merge) development V9.224 over gridatlas V9.223 202612041613 @ 08f11b2 (PR #164)
HEAD: 08f11b2 (base); no commits
EVIDENCE: /tmp/vk/pilotnav/PLAN.md, /tmp/vk/pilotnav/CONTRACT.md
STATUS: IN-PROGRESS
DETAILS: The plan has 30 steps across phases 0-5, mapped to A1-A14 (#163/#164/#165/#166/#167/#162 plus new pilotnav tests) and S1-S10 (ORIENT/KUIPER scope). GridAtlas is the host; Pilot behaviours are ported as MapLibre camera operations under ONE camera lease (CONTRACT §3). Pilot nav, UKPN, grid, REPD and vicinity copies are NOT ported, because the GridAtlas originals are wired. New cartridges: pilotnav-flight / -basemap (M3), -screening (M4), -view (M3). Survey successor fixes #165 (M2). Production 7b4174df untouched.
ACTION REQUESTED: M2 do step 1.1 first; M3 2.1; M4 3.1; M5 0.1-0.3. Append status to your outbox; contract changes go as a REQUEST to SEXTANT-71.
---
