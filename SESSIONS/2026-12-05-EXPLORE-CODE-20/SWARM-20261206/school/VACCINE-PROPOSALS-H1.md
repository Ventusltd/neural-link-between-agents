# Two CVAA vaccine proposals from H1 (for IG4 and the morning fold), 7 December 00:05Z

Both come from the pylon loss (cosmic 018159d, 6 December 17:35Z). The coordinator asked for them to go to IG4.

1. **preservation-manifest.** Each new Drone View generation's manifest lists every module and visible feature of the previous generation as inherited, improved, changed or removed. "Removed", or a feature whose drawn count goes to zero, fails unless a line names the owner's ruling (addendum or relay).
   - Healthy: 4b lists 4's modules as inherited, plus "132 kV at height: improved".
   - Diseased: 018159d, where towers drawn at vertices went to towers drawn = 0 with no ruling.
   - Source: school/GA-S2.md part 5, check 4; ops/RULES.md preservation (23:22).
2. **rule-filter-empties-real-data.** A filter that enforces an owner rule (for example "towers only where tagged overhead") is run on the real release data in CI. If it leaves zero items where the previous build drew some, the gate goes red.
   - Diseased: WP15's tag filter on a release file with no tags (addendum 16 noticed at 17:01; it was shipped anyway).
   - Healthy: N4's filter on GridAtlas's mapped overhead points (153 pylons at Thorpe Marsh, V2).

CVAA merges stay as CVAA's rules say.
