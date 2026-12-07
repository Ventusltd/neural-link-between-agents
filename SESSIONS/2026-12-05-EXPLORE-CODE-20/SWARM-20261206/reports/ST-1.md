ST-1 (SEE-1 study) is done. Everything is in Neural:
- school/SEE-1-SEETHROUGH.md: the study, with file:line references.
- school/SEE-1-FOR-ST3.md (the same file as /tmp/vk/build/ST-1/FOR-ST3.md, delivered at 09:50Z): what see3d.js needs from its host to run unchanged.
- school/SEE-1-SEETHROUGH-work/: the scripts and their outputs.
Ledger notes for ST-3 are filed.

Findings:
1. See Through looks better mainly because of what it draws. model.js builds the whole compound by rule: a gantry for each arriving line, plus busbars, transformers, bays and droppers (m:269-413). Drone View 5 has BY_RULE=false (pilot-pylons.js:100-101), so it shows only a fence and a marker. See Through also uses hairline lines in one steel colour that fade with distance, and builds itself in engineering order over 5.6 to 9.6 s, then circles slowly.
2. Newer LiDAR would not change this: the model only takes ground heights from it. Drone View's LiDAR covers only TR06, not Thorpe Marsh.
3. See Through's Thorpe Marsh link opens the 66 kV compound (row 3446), 243 m dead ahead of the owner's pose. The 400 kV station (row 530) gets two gantries and no towers.
4. model.js and pf.js are self-contained classic scripts. see3d.js runs unchanged behind a shim that supplies a Mercator-to-clip matrix from Drone View's camera and heights from PILOT.ground, and ignores camera calls. see3d expects its data/ folder beside it, which breaks the photon rule; FOR-ST3 section 11 gives the fix.
5. Licence: CERN-OHL-S v2 plus the Ventus Apache-2.0 grant. LICENSE-MANIFEST.md:25 wrongly labels model.js as plain Apache-2.0.

Still to settle: who controls the camera, rule 12 against addendum 71, and towers drawn on cable routes.

No browser was run. Nothing was committed to a code repository and nothing was pushed (neural.py pushes the Neural repository by design).
