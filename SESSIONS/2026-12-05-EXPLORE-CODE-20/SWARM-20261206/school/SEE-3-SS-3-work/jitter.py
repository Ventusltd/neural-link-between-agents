#!/usr/bin/env python3
"""SS-3 part 3: aim distance raw against class-normalised, with the aim 0-50, 0-100, 0-150 m off the target.
Runs rule.py (same args) for its functions, then tests both forms on 5,800 rows x 8 approach bearings."""
import contextlib, io, math, random, runpy, sys
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    sys.argv = sys.argv[1:]
    g = runpy.run_path(sys.argv[0])
n, cls, lat, lon, dest, hover = g['n'], g['cls'], g['lat'], g['lon'], g['dest'], g['hover']
rule_aim, rule_nearest = g['rule_aim'], g['rule_nearest']
for norm in (True, False):
    rng = random.Random(20261207)
    tot = {50: [0, 0], 100: [0, 0], 150: [0, 0]}
    for j in range(n):
        agl, sd = hover(cls[j])
        for b in range(0, 360, 45):
            pitch = -math.atan2(agl, sd)
            for e in (50, 100, 150):
                ang, dist = rng.uniform(0, 360), e * math.sqrt(rng.uniform(0, 1))
                tla, tlo = dest(lat[j], lon[j], ang, dist)
                cla, clo = dest(tla, tlo, b + 180, sd)
                a = rule_aim(cla, clo, agl, b, pitch, norm=norm)
                r = a if a >= 0 else rule_nearest(cla, clo)
                tot[e][0] += 1; tot[e][1] += (r == j)
    print('norm' if norm else 'raw ', {k: (v[1], v[0], round(100 * v[1] / v[0], 2)) for k, v in tot.items()})
print('owner raw aim pick', rule_aim(53.57809, -1.08390, 68, 300, -0.32, norm=False), 'norm', rule_aim(53.57809, -1.08390, 68, 300, -0.32, norm=True))
