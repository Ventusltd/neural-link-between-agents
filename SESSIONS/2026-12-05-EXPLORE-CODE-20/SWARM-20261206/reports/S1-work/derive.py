#!/usr/bin/env python3
"""S1: derived figures (arithmetic only). Seconds are bytes divided by an ASSUMED link speed, never timings.
Link: the swarm's 4G test profile (K04, K08): 1.6 Mbit/s = 200 kB/s, 150 ms a round trip."""
import math
RAD = math.pi / 180; R = 6378137.0; VIEW_H = 844; FOV = 60      # cosmic theme/gridnav-core.js:91-95
def alt_to_zoom(alt, lat):
    mpp = alt * math.tan(FOV / 2 * RAD) / (VIEW_H / 2)
    return math.log2(2 * math.pi * R * math.cos(lat * RAD) / (512 * mpp))
def zoom_to_alt(z, lat):
    mpp = 2 * math.pi * R * math.cos(lat * RAD) / (512 * 2 ** z)
    return mpp * (VIEW_H / 2) / math.tan(FOV / 2 * RAD)
print('== D1 one address, two spellings: height against zoom (shared core, 53 N)')
for alt in (178, 300, 1000, 6000, 19200, 25000, 150000, 654680, 1000000):
    print(f"  {alt:>9,} m  = zoom {alt_to_zoom(alt, 53):5.2f}")
for z in (4.2, 10, 12, 14, 16, 17, 18):
    print(f"  zoom {z:4.1f} = {zoom_to_alt(z, 53):>11,.0f} m")
BPS = 200e3
print('== D2 cold arrival by bytes at 1.6 Mbit/s (gz bytes from g1_bytes.py)')
for name, mb in [('GridAtlas to first grid lines: code 0.384 + library 0.212 + 400 kV 0.318 (CARTO base not counted)', 0.914),
                 ('GridAtlas everything it preloads, with the query engine', 9.75),
                 ('Drone View with its default layers', 1.17), ('Drone View with every voltage', 2.05),
                 ('the map library alone', 0.212), ('six grid files for the far map', 1.576)]:
    print(f"  {name:100s} {mb:6.2f} MB = {mb*1e6/BPS:5.1f} s")
print('== D3 imagery tiles a journey can ask for (upper bounds from the code; 20 kB a tile ASSUMED)')
dv = 9 + 10 * 25
print(f"  Drone View, rail from 247 m to 1,000 km: z15 (9 tiles on a phone) then z14 down to z5 (25 each): at most {dv} tiles = {dv*20e3/1e6:.1f} MB (cosmic theme/pilot.js:708-711)")
for per in (12, 20):
    n = 13 * per
    print(f"  GridAtlas, pinch from zoom 4.2 to 16.5 on 390 x 700: 13 tile levels x {per} tiles = at most {n} tiles = {n*20e3/1e6:.1f} MB (levels the pinch does not rest on are not all fetched)")
print('== D4 megawatts on the owner\'s land at REPD\'s own densities (repd_density.py: ground-mounted, 50 MW and over, n 78)')
for acres in (1000, 10000):
    print(f"  {acres:>6,} acres: {acres*0.172:,.0f} to {acres*0.273:,.0f} MW between the quartiles, {acres*0.217:,.0f} MW at the median; at Cleve Hill's own 0.307: {acres*0.307:,.0f} MW")
print(f"  4,000 MW on 10,000 acres would be {4000/10000:.2f} MW an acre; REPD's 90th centile for such sites is 0.345")
print('== D5 sliding the window: K04 steps windows by two tiles of five')
print(f"  a step of 2 tiles keeps {3*5} of 25 tiles ({3*5/25:.0%}); a diagonal step keeps {3*3} of 25")
