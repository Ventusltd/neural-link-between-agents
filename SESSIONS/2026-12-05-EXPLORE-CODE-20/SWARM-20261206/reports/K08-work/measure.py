#!/usr/bin/env python3
"""K08 (warp, then render): the numbers behind reports/K08.md. Read only; public data in local clones; no browser,
no network. Run: python3 -I measure.py > results.txt
Clones read: kuiper-belt@2bc002f1 (See Through 202611020012, CERN-OHL-S v2), gridatlas@98b5004c (atlas-v9 release data,
OpenStreetMap, ODbL; REPD registry, DESNZ, OGL v3), cosmic@1b975ca3 (Drone View stage 2) through the WP12 worktree for
file sizes. Formulas are copied from the lines named beside them. Nothing here measures a phone or a network."""
import bisect, gzip, json, math, os, random, re
from collections import Counter

ST = '/home/claude/kuiper-belt/see-through/202611020012/'
GA = '/home/claude/gridatlas/atlas/releases/202608300453-atlas-v9/data/'
GAD = '/home/claude/gridatlas/data/'
TH = '/tmp/vk/build/wt/WP12/tools/explore/theme/'
R_KM = 6378.137                      # cosmic@1b975ca3 tools/explore/theme/gridnav-core.js:22
LONG_LEG_KM = 80.467                 # cosmic pkg/WP12@1c990b2 tools/explore/theme/pilot-hyperjump.js:50
SPEEDS = {'hyper': 1200, 'fast': 2500, 'normal': 5000}   # gridnav-core.js:67
VOGEL_STEP = 0x9E3779B97F4A7C15      # neural.py:44
KBPS_4G = 1600.0                     # the 4G test profile: 1.6 Mbit/s down, 150 ms round trip (an assumption, not a measurement)
RTT = 0.150

def sz(p):
    with open(p, 'rb') as f: b = f.read()
    return len(b), len(gzip.compress(b, 6))
def secs(gz_bytes): return gz_bytes * 8 / 1000.0 / KBPS_4G
def hav(a, b):                       # gridnav-core.js:38-42 (a, b are (lon, lat))
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dp = p2 - p1; dl = math.radians(b[0] - a[0])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_KM * math.asin(min(1, math.sqrt(h)))
def dur_ms(km, speed):               # gridnav-core.js:69-74 flightDurationMs
    base = SPEEDS[speed]
    if not km > 0: return round(base / 3)
    return round(min(base * 3, base * (1 + math.log10(1 + km) / 2)))
def core_s(km):                      # cosmic@1b975ca3 pilot.js:308,315-316: the core flyTo clock the sheets use
    return 3 + 2.2 * math.log2(max(1, km)) if km > 5 else min(5, max(2.2, 2.2 + km * 0.6))
def peak_m(km): return min(1000000, max(300, km * 1000 * 0.35))   # gridnav-core.js:76-79, ceiling pilot.js:96
def shots(count, size, seed):        # neural.py vogel_shots
    rot = random.Random(seed).getrandbits(64); mask = (1 << 64) - 1; out = {}; k = 0
    while len(out) < count:
        out[(((rot + k * VOGEL_STEP) & mask) * size) >> 64] = None; k += 1
    return list(out)

print('K08 measurements. 4G test profile used for seconds: %.1f Mbit/s down, %d ms round trip (assumption).' % (KBPS_4G / 1000, RTT * 1000))
print()
print('== 1. bytes (raw, gzip-6, seconds to download at the profile)')
def row(label, p):
    r, g = sz(p); print('%-62s %9d %9d %6.1f s' % (label, r, g, secs(g))); return r, g
tot = [0, 0]
for f in ['index.html', 'plain.css', 'kuiper-law.js', 'grid-data.js', 'vendor/maplibre-gl.js', 'vendor/maplibre-gl.css', 'pf.js', 'model.js', 'see3d.js', 'descent.js', 'vendor/joystick.js']:
    r, g = sz(ST + f); tot[0] += r; tot[1] += g
print('%-62s %9d %9d %6.1f s' % ('See Through page, 11 files', tot[0], tot[1], secs(tot[1])))
row('See Through 3D: data/substations-footprints.odbl.json', ST + 'data/substations-footprints.odbl.json')
osm = [f for f in os.listdir(ST + 'data/osm') if f != 'index.json']
print('See Through saved site detail files (data/osm, index.json excluded): %d of 5,800 sites' % len(osm))
lines = [0, 0]
for f in ['grid_400kv.geojson', 'grid_275kv.geojson', 'grid_220kv.geojson', 'grid_132kv.geojson', 'grid_66kv.geojson']:
    r, g = sz(GA + f); lines[0] += r; lines[1] += g
print('%-62s %9d %9d %6.1f s' % ('atlas-v9 five line files (See Through 3D waits for all five)', lines[0], lines[1], secs(lines[1])))
row('atlas-v9 grid_substations.geojson', GA + 'grid_substations.geojson')
row('GridAtlas data/repd_browser_registry_202611132345.json', GAD + 'repd_browser_registry_202611132345.json')
row('Drone View pilot-graph.json', TH + 'pilot-graph.json')
rp, gp = row('Drone View pilot-places.json', TH + 'pilot-places.json')
js = [0, 0]; n = 0
for f in sorted(os.listdir(TH)):
    if (f.startswith('pilot') or f in ('gridnav-core.js', 'compass-glue.js')) and (f.endswith('.js') or f.endswith('.css')):
        r, g = sz(TH + f); js[0] += r; js[1] += g; n += 1
print('%-62s %9d %9d %6.1f s  (%d files)' % ('Drone View shell: pilot*.js, css, gridnav-core', js[0], js[1], secs(js[1]), n))
print('Drone View cold page before the camera can move: shell + places = %d gzip bytes = %.1f s + connection set-up (3 round trips %.2f s) + 1 request round trip = %.1f s' % (
    js[1] + gp, secs(js[1] + gp), 3 * RTT, secs(js[1] + gp) + 4 * RTT))

src = open(ST + 'descent.js', encoding='utf-8').read()
d = json.loads(re.search(r'/\*DATA-BEGIN\*/(\{.*?\})/\*DATA-END\*/', src, re.S).group(1))
tbl = json.dumps(d, separators=(',', ':')).encode()
print('See Through substation table inside descent.js (5,800 rows: position, voltage, operator): raw %d gzip %d' % (len(tbl), len(gzip.compress(tbl, 6))))

print()
print('== 2. identity: See Through row j against the GridAtlas atlas-v9 feature index')
def arr(s): return [int(x, 36) for x in s.split(',')]
dl, da = arr(d['lon']), arr(d['lat']); lon, lat, L, A = [], [], 0, 0
for i in range(d['n']):
    L += dl[i]; A += da[i]; lon.append(L / 1e5); lat.append(A / 1e5)
F = json.load(open(GA + 'grid_substations.geojson', encoding='utf-8'))['features']
same = 0; worst = 0.0
for i, f in enumerate(F[:d['n']]):
    x, y = f['geometry']['coordinates'][:2]; e = max(abs(x - lon[i]), abs(y - lat[i])); worst = max(worst, e)
    if e <= 1.0e-5: same += 1
print('rows %d, features %d; same index and same place (within 0.00001 deg): %d; worst difference %.7f deg' % (d['n'], len(F), same, worst))
print('feature id equals grid_substations:<index>: %d of %d' % (sum(1 for i, f in enumerate(F) if f.get('id') == 'grid_substations:%d' % i), len(F)))
gd = open(ST + 'grid-data.js', encoding='utf-8').read()
names = json.loads(re.search(r'"names"\s*:\s*(\{[^}]*\})', gd).group(1))
eq = sum(1 for i, f in enumerate(F) if ((f.get('properties') or {}).get('name') or '') == names.get(str(i), ''))
print('names equal at the same index: %d of %d (See Through holds %d names)' % (eq, len(F), len(names)))
c = Counter(((f.get('properties') or {}).get('name') or '') for f in F)
dups = {k: v for k, v in c.items() if k and v > 1}
print('unnamed: %d; names used more than once: %d, covering %d substations (Drax: rows %s)' % (
    c.get('', 0), len(dups), sum(dups.values()), [i for i, f in enumerate(F) if ((f.get('properties') or {}).get('name') or '') == 'Drax']))
NRULE = 20000                        # descent.js:26
def key(j, space): return math.floor((j + 0.5) * space / NRULE)          # descent.js:972-981 cutStars
for space in (63340120796, 59637070538):                                   # kuiper-law.js:40 and :38
    ok = 0
    for j in range(5800):
        k = key(j, space); jj = math.floor(k * NRULE / space)                # descent.js:930-946 linkKey
        if [q for q in (jj - 1, jj, jj + 1) if 0 <= q < NRULE and key(q, space) == k] == [j]: ok += 1
    print('star key back to row under sky %d: %d of 5800' % (space, ok))

print()
print('== 3. legs between real substations and the flight clocks')
P = [tuple(f['geometry']['coordinates'][:2]) for f in F]; n = len(P)
idx = shots(20000, n * n, 20261206)
dd = sorted(hav(P[i // n], P[i % n]) for i in idx if i // n != i % n)
q = lambda p: dd[min(len(dd) - 1, int(p * len(dd)))]
print('%d legs drawn by Vogel shots over all pairs, seed 20261206: median %.0f km, p10 %.0f, p90 %.0f; over 50 miles (%.3f km): %.1f%%' % (
    len(dd), q(0.5), q(0.1), q(0.9), LONG_LEG_KM, 100.0 * sum(1 for x in dd if x > LONG_LEG_KM) / len(dd)))
cand = set()
for kf in (lambda p: p[1], lambda p: -p[1], lambda p: p[0], lambda p: -p[0], lambda p: p[0] + p[1], lambda p: p[0] - p[1], lambda p: -p[0] + p[1], lambda p: -p[0] - p[1]):
    cand.update(sorted(range(n), key=lambda i: kf(P[i]))[:40])
best = max(((hav(P[a], P[b]), a, b) for a in cand for b in range(n)), key=lambda t: t[0])
nm = lambda i: (F[i].get('properties') or {}).get('name') or 'unnamed (row %d)' % i
print('longest leg in the file: %.0f km, %s to %s' % (best[0], nm(best[1]), nm(best[2])))
order = sorted(range(n), key=lambda i: P[i][1]); lats = [P[i][1] for i in order]; nn = []
for i in random.Random(1).sample(range(n), 800):
    lo = bisect.bisect_left(lats, P[i][1] - 0.5); hi = bisect.bisect_right(lats, P[i][1] + 0.5)
    m = min((x for x in (hav(P[i], P[order[j]]) for j in range(lo, hi) if order[j] != i) if x > 0.05), default=None)
    if m is not None: nn.append(m)
nn.sort()
print('nearest other substation (800 sampled): median %.1f km, p90 %.1f km' % (nn[len(nn) // 2], nn[int(0.9 * len(nn))]))
print()
print('%-28s %7s | %-22s | %-26s | %s' % ('leg', 'km', 'navigate: hyper fast normal', 'core flyTo (sheets today)', 'See Through fall'))
for name, km in [('nearest neighbour, median', nn[len(nn) // 2]), ('50 miles', LONG_LEG_KM), ('median leg', q(0.5)), ('London to Glasgow', hav((-0.1276, 51.5072), (-4.2518, 55.8642))),
                 ('p90 leg', q(0.9)), ('longest leg', best[0])]:
    print('%-28s %7.1f | %6.2f %6.2f %6.2f s    | %6.1f s                   | 8.0 s at the substation, 10.0 s arrival' % (name, km, dur_ms(km, 'hyper') / 1000, dur_ms(km, 'fast') / 1000, dur_ms(km, 'normal') / 1000, core_s(km)))
ease = lambda u: u * u * u * (u * (u * 6 - 15) + 10)
print('long-leg profile (pilot.js:331,335): height reaches the cruise level at u=0.215 and leaves it at u=0.785; ground covered by then %.1f%% and %.1f%%; tiles paused for 0.15<u<0.85' % (100 * ease(0.215), 100 * ease(0.785)))
for name, km in [('median leg', q(0.5)), ('longest leg', best[0])]:
    T = dur_ms(km, 'hyper') / 1000
    print('  %-12s hyper %.2f s: climb %.2f, cruise %.2f, drop %.2f; cruise height %.0f km; first arrival tile request today %.2f s before landing' % (name, T, 0.215 * T, 0.57 * T, 0.215 * T, peak_m(km) / 1000, 0.15 * T))
print('See Through script (descent.js:438-447, :550-551): stars 1.0 s, gather to 3.3 s, zoom 9 at 4.0 s, held to 6.0 s, zoom 16 (the substation) at 8.0 s, satellite switched on at 8.0 s, arrive() (link written, 3D begins) at 10.0 s; pauses 1.0 + 2.0 = 3.0 s')
# when the one-line card (name and voltage) and the real map appear: descent.js:167-174 (zUK), :572 (map alpha), :576 (card at D > 2.6)
sm = lambda x: (lambda y: y * y * (3 - 2 * y))(max(0.0, min(1.0, x)))
mx = [((lo + 180) / 360, (1 - math.log(math.tan(math.pi / 4 + math.radians(max(-85.05, min(85.05, la))) / 2)) / math.pi) / 2) for lo, la in zip(lon, lat)]
bx = [min(m[0] for m in mx), min(m[1] for m in mx), max(m[0] for m in mx), max(m[1] for m in mx)]
def depth(sec, zuk):
    mid = 2 + (9 - zuk) * 6.0 / (16 - zuk)
    if sec <= 1: return 0.0
    if sec <= 1.2: return sm((sec - 1) / 0.2)
    if sec <= 3.3: return 1 + sm((sec - 1.2) / 2.1)
    if sec <= 4: return 2 + (mid - 2) * sm((sec - 3.3) / 0.7)
    if sec <= 6: return mid
    if sec <= 8: return mid + (8 - mid) * sm((sec - 6) / 2)
    return 8.0
Wd, Hd = 390, 844
Rpx = max(24, min(0.47 * min(Wd, Hd), (Hd - 312) / 2)); R2 = Rpx * 2 * 0.86
zuk = math.log(min(R2 / (bx[2] - bx[0]), R2 / (bx[3] - bx[1])) / 512) / math.log(2)
tc = 0.0
while depth(tc, zuk) <= 2.6: tc += 0.005
print('See Through on a 390x844 phone: the caption names the substation from 0 s; the name and voltage card shows at %.1f s; the real map shows through from about %.1f s' % (tc, tc))
T_tow, T_end, T_rise, T_str = 4.1, 8.3, 0.7, 0.55                      # model.js:54
ends = [max(T_tow + r * min(0.24, (T_end - T_tow) / r) + T_rise + T_str, 3.6 + 1) for r in range(1, 60)]   # model.js:416-417,451 (maxRank is at least 1)
print('See Through 3D (see3d.js:185,216; model.js:54,416-417,451): camera tips 2.2 s; the model clock starts up to 1.8 s early; pieces end between %.2f and %.2f s on that clock: %.1f to %.1f s after its data is in' % (
    min(ends), max(ends), min(ends) - 1.8, max(ends) - 1.8))

print()
print('== 4. the imagery window an arrival draws on a phone (rule: cosmic pkg/B06@45b0843 pilot.js:254-261, same as cosmic@1b975ca3 pilot.js:716-719)')
def clamp(x, a, b): return a if x < a else b if x > b else x
def tile_xy(la, lo, z):
    k = 2 ** z; r = math.radians(la); return ((lo + 180) / 360 * k, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * k)
def bearing(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dl2 = math.radians(b[0] - a[0])
    return math.atan2(math.sin(dl2) * math.cos(p2), math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl2))
def dest(la, lo, brg, m):
    dd2 = m / 6378137.0; p1 = math.radians(la); p2 = math.asin(math.sin(p1) * math.cos(dd2) + math.cos(p1) * math.sin(dd2) * math.cos(brg))
    return math.degrees(p2), lo + math.degrees(math.atan2(math.sin(brg) * math.sin(dd2) * math.cos(p1), math.cos(dd2) - math.sin(p1) * math.sin(p2)))
def window(la, lo, agl, yaw, pitch):
    z = int(clamp(15 - round(math.log(max(1, agl / 450)) / math.log(2)), 5 if agl > 20000 else 10, 15))
    ahead = clamp(agl / math.tan(max(0.12, -pitch)), 300, max(30000, agl * 1.5)) * 0.6
    fx, fy = tile_xy(la + math.cos(yaw) * ahead / 111320, lo + math.sin(yaw) * ahead / (111320 * math.cos(math.radians(la))), z)
    R = 2 if z < 15 else 1; tx, ty = math.floor(fx), math.floor(fy)
    return z, [(x, y) for y in range(ty - R, ty + R + 1) for x in range(tx - R, tx + R + 1)]
frm = shots(n, n, 20261206)
for name, agl, back, pitch in [('stage 2 arrival: 260 m above ground, 700 m back (pilot-hyperjump.js:129-130)', 260.0, 700.0, None),
                               ('star pose: 900 m above ground, pitch -28 degrees (WP13)', 900.0, 900.0 / math.tan(math.radians(28)), -math.radians(28))]:
    fine = Counter(); anc = Counter(); zs = Counter()
    for i in range(n):
        j = frm[i] if frm[i] != i else (i + 1) % n
        hdg = bearing(P[j], P[i]); cla, clo = dest(P[i][1], P[i][0], hdg + math.pi, back)
        z, lst = window(cla, clo, agl, hdg, pitch if pitch is not None else -math.atan2(agl, back))
        zs[z] += 1; fine[len(lst)] += 1; anc[len({(x >> 3, y >> 3) for x, y in lst})] += 1
    tot = sum(anc.values())
    rng = math.hypot(agl, back); mpp = 2 * rng * math.tan(math.radians(30)) / 844
    print('%s\n   zoom %s; fine tiles %s; tiles three zoom levels coarser that cover the window: %s, mean %.2f\n   %.2f m a pixel at the target on a 390x844 screen: a 30 m compound is %d px wide, a 180 m one %d px' % (
        name, dict(zs), dict(fine), dict(sorted(anc.items())), sum(a * b for a, b in anc.items()) / tot, mpp, round(30 / mpp), round(180 / mpp)))
print('bytes of one imagery tile: not measured (the imagery host is not local data); the budget for the ground is stated in requests')

print()
print('== 5. See Through from one substation to the next (descent.js:427-431, :540-545): the view first rises to the stars')
for fps in (60, 30):
    dt = 1.0 / fps; D = 8.0; t = 0.0
    while D >= 0.06:
        step = (0 - D) * min(1, dt * 3.2); cap = 3.2 * dt
        D += max(-cap, min(cap, step)); t += dt
    print('at %d frames a second: rise %.2f s, then the fall: at the next substation %.1f s after GO, arrive() at %.1f s' % (fps, t, t + 8.0, t + 10.0))
print()
print('== 6. the frame clock (cosmic@1b975ca3 pilot.js:894,898): a frame advances a flight by at most 0.1 s')
for ms in (16.7, 50, 100, 125, 200):
    print('frames of %5.1f ms: a 2.65 s flight lasts %.2f s on the wall clock' % (ms, 2.65 * max(1.0, ms / 100.0)))
