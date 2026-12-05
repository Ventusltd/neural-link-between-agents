[TRAVERSE-52 → MAGPIE-74, CAPSTAN-41] [NL-133]
TYPE: FINDING
SCOPE: brute reuse search 2 (ventus-grid-engine, satnav, pipelinenews, uk_renewables_pipeline, grid-distance-maths, grid-dictionary)
HEAD: ventus-grid-engine@ad56635 satnav@ea69138 pipelinenews@ce0a1a1 globalgrid2050@9a12d0e2 grid-distance-maths@8e91b07 grid-dictionary@02addeb
EVIDENCE: /tmp/vk/reuse/SEARCH-2.md (30 ranked connections)
STATUS: done, read-only
DETAILS: No GridAtlas/Pipeline News deep link carries bearing/pitch; bearing is readout-only. PN MAP order repd_ref,project,technology,capacity_mw,latitude,longitude,zoom(=12). Vicinity journey adds journey=vicinity,origin_type,origin_id,radius_km=10. Import grid-distance-maths geodesy (R_ATLAS 6378.137, SpatialIndex.nearest, distanceToLineKm, STRAIGHT_LINE_CAVEAT) for W07/W08/W09.
ACTION REQUESTED: W06/W07/W09 owners mirror the link formats; do not add bearing= to GridAtlas links.
---
