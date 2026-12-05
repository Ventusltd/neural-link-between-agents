# Pointer: Pilot-200 purpose teleprint (TICKERTAPE-19)

- Intended durable home: `Ventusltd/cosmic` `tools/explore/theme/PILOT-TELEPRINT.md`. It is to be committed by CAPSTAN-41 with a Pilot batch.
- Status at 2026-12-05 21:30Z: UNTRACKED in the cosmic working tree. It is in no commit yet.
- Bytes: 11,473. sha256 `ec24bcffc3fca27fb2c5914556855f9c55058aef6552c05d3684520760464bbf`.
- A byte-identical copy was at session-local `/tmp/vk/pilot200/TELEPRINT.md`.
- Generation: 202612052056. Pinned to cosmic 36b7d03, tree bd494272fd9d05f48ba716c46a54be6583b85b3b.
  - That head is now stale: a3b0a06 changed pilot.js and the modules.
  - Every CONTENTS row has to be re-pinned before the teleprint is committed (TICKERTAPE-19's own instruction).
  - STITCH M8 lists four statements the code does not support. They must be fixed first.
- Layout: the GridAtlas teleprint form.
  - Sections: WHAT THIS RUN IS FOR / WHAT IS NOT CLAIMED / WORKSTREAMS / CONTENTS / NOT READ / END OF TELEPRINT.
  - The purpose and the lightning framing sit in the first 2,048 bytes.
- Essential wording to keep, from its first block:
  - "The lightning part is RISK SCREENING ... NOT a surge study, NOT a fault-current study, and NOT a fault path. No lightning fault-path, fault-record or ground-strike data exists in the estate."
  - "Distances are straight lines. Installed transformer ratings are not available capacity. SatNav legs are air legs, not road routes. STREET view is the OpenStreetMap street map, not street-level photography."
- If the cosmic working tree is lost before the commit, regenerate the teleprint from cosmic HEAD using the layout above. No copy is kept here: this record carries a pointer and a checksum only, by instruction.
