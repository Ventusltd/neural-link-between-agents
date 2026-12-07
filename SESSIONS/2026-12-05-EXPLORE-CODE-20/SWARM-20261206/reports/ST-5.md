# ST-5 report (SEE-1 QA), 10:57Z 7 Dec

- **Live Drone View 5 baselines** on GitHub's runners, 390x844, both engines (build a6ce9a7):
  - Thorpe #at=53.57809,-1.08390,68,300 (run 47793676625): 43 Esri tiles, 0 failed, 0 page errors.
  - Eggborough #at=53.73018,-1.07702,320,242 (run 47794247385): 37 and 34 tiles, 0 errors.
  - The Eggborough position is reconstructed from the owner's screenshot (HDG 242, AGL 320) and the Drax to Eggborough
    line.
  - Both runs are red only from walk webkit, Grid Explorer's known fault.
- **Package** (workflow file; the coordinator pushes): pkgs/ST-5/ (READY.md, variants A and B, git am verified on 25f97a2).
  - New job `probe` on every run.
  - ST5 lines: WebGL, any in-scene model, frame time, page errors.
  - STV1 lines: the switch and near-substation button, the link row (3446/3458/3459), See Through's 3D view with WebGL and
    errors, and back to the same #at pose, saying back-forward cache or reload.
  - Checks: actionlint is clean and the flow tests pass. The STV1 part has not run in a real browser yet.
- **Local Chromium, 3 of 4 runs:**
  - Drone View 5 and 6 draw substations flat.
  - See Through builds its model.
  - ST-3's cartridge (since parked) drew at Thorpe with the build-up and its label, cost 2.5 times the frame time on
    software WebGL, and drew nothing at Eggborough (3.9 km is beyond its 2 km radius).
- **Finding:** See Through's #sub=Thorpe%20Marsh lands on the 66 kV site (row 3446), not the 400 kV compound (row 530).
- Pushed nothing to any project repo. Ledger writes went through neural.py, whose commit trailer still says "Claude
  Fable 5.2".
