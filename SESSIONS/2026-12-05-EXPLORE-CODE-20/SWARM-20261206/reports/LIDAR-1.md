# LIDAR-1 report

- Study: school/LIDAR-1-STUDY.md. Hand-off: school/LIDAR-1-HANDOFF-ART-1.md.
- Draft PR: https://github.com/Ventusltd/data-grid-gb/pull/15 (branch lidar/substations-pilot, head a5d7dbd). The change only adds files, plus two lines in .gitattributes.
- Ran: 20 offline unittest tests on the synthetic fixture, all passing locally and in GitHub Actions on 533b71e (push and pull_request runs). Mutation check: raising the above-ground threshold turns 3 tests red. The fixture build is deterministic. pyflakes is clean.
- First CI run (b3982ae) failed: invalid YAML, because ':all:' was unquoted. Fixed in 533b71e.
- Network: environment.data.gov.uk was refused by the proxy (CONNECT 403), tried once and not retried. The real fetch is the manual build job in lidar-substations.yml. It uploads an artifact and commits nothing.
- Untested: the real endpoints (Overpass, EA catalogue, EA WCS), NRW/SRSP (not automated), the satellite check, and phone rendering (ENGINE-1).
- Adopted the ChatGPT review (provenance section, as-built wording, OGL/ODbL split, gzip size) and the owner's visitor's-eye clarification.

Findings:
1. Workflow YAML ': ' in an unquoted run line makes the file invalid, and GitHub shows a failed run with no jobs. not a vaccine: a one-off, caught by CI itself.
2. GridAtlas grid_substations holds points only, not polygons, so footprints have to come from OSM at build time. not a vaccine: a data fact, recorded in the study.
