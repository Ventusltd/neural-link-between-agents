# VACCINE-5: five Opus lanes assess and implement the vaccine process (owner, 21:11)

Read reports/VACCINES-1000.md and the CVAA repo (Ventusltd/cvaa; clone /home/claude/src/cvaa; README, the hardening note, vaccines/, inoculate.mjs, tools/selftest.mjs, cvaa.json, consumer-workflow-template.yml). Each lane first assesses (does the disease recur, is the antibody right, cost), then implements: vaccines in CVAA's own format (front matter, Disease, Symptom, Antibody, Dose, Provenance), each with a diseased fixture its antibody must catch, `node inoculate.mjs --lock`, `node tools/selftest.mjs` green, committed to CVAA by its rules on a branch, pushed and merged only if CVAA's own rules allow an agent to (else a pull request). No workflow files (the owner's). Cosmic, gridatlas and Neural are not changed except: C1 may add the local inoculate step to ci.sh as a hunk.
C1: diseases 1 and 9 (self-grading checks; ready packages that do not apply on the head) + wire inoculate into ci.sh locally (hunk for the L01 takeover) + the Neural "vaccine filed / not a vaccine" line in the finding template.
C2: diseases 2 and 3 (exit code as result; filters that start a browser).
C3: diseases 4 and 5 (fixed sleeps; timings in frames).
C4: diseases 6 and 7 (overwritten orders; unknown shown as zero).
C5: diseases 8 and 10 (tap stolen by a far layer; "live" claimed without the live generation), and an assessment of the whole process: what it saves, what it costs, what not to vaccinate.
