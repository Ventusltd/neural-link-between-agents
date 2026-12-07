# SS-3 report (SEE-3 study lane): substation identity, Drone View against See Through

Study: school/SEE-3-SS-3.md. Work: school/SEE-3-SS-3-work/ (match.py, rule.py, jitter.py and their outputs). Study only: nothing built, nothing pushed outside Neural.

- Same source, same order: Drone View record i (GridAtlas atlas-v9 grid_substations.geojson, blob 242a6346) is See Through row i (kuiper-belt@55cd1ee see-through/202611020012 descent.js 5a81bceb) for all 5,800 rows. Within 50 / 200 / 1,000 m: 5,800 / 5,800 / 5,800 (largest offset 0.65 m). Names, voltages and operators are identical. 0 unmatched either way.
- Duplicates: 3 exact co-located pairs (675/3639, 756/3493, 1583/5467). 97 pairs within 50 m. 91 repeated names over 213 rows (Drax: 1182 at 400 kV and 1368 at 132 kV, 415 m apart). 268 sites with several compounds within 300 m. Thorpe Marsh: 530 (400 kV), 3138 (275), 3446 (66), plus unnamed 3458 (275 kV) and 3459 (400 kV), not 66 kV.
- Link: the dated edition, key=floor((i+0.5)*63340120796/20000)&space=63340120796, with a non-empty sub ('Substation (unnamed in OSM)' for the 1,340 unnamed rows, because d:925 flies only when sub is non-empty). 5,800 of 5,800 land right, under both skies.
- Rule: the aim point under the crosshair (class caps 300/300/200/150/100 m, on screen), else nearest within 1 km, else the button is hidden. Tie-breaks: whole metres, class, named, row. Right for 99.95% of 46,400 fly-here poses, against 85.1% for nearest-to-camera. At the owner's pose it picks 3446 Thorpe Marsh 66 kV; nearest-to-camera picks 3458.
- Table: none at run time. About 150 bytes of constants plus fingerprint 0x1920a6eb, proven at build time.
- Refused, word for word: curl: (56) CONNECT tunnel failed, response 403 (the live gridatlas.globalgrid2050.com file; not retried).
