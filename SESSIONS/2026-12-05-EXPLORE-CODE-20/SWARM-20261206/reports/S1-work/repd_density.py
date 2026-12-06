#!/usr/bin/env python3
"""S1: megawatts per acre as REPD itself records it (capacity and "Solar Site Area (sqm)").
Read-only over globalgrid2050@9a12d0e2 repd-2026q3.csv (DESNZ REPD, OGL v3). No estimator: a division of two register fields.
Usage: python3 -I repd_density.py /path/to/repd-2026q3.csv"""
import csv, sys, statistics as st
ACRE = 4046.85642  # ventus-grid-engine@ad566356 engine/geo-area.js M2_PER_ACRE
fn = sys.argv[1]
rows = list(csv.DictReader(open(fn, newline='', encoding='utf-8', errors='replace')))
print('rows', len(rows))
def num(s):
    try: return float(str(s).replace(',', '').strip())
    except Exception: return None
sol = [r for r in rows if r.get('Technology Type', '').strip() == 'Solar Photovoltaics']
print('solar rows', len(sol))
have = []
for r in sol:
    mw, a = num(r.get('Installed Capacity (MWelec)')), num(r.get('Solar Site Area (sqm)'))
    if mw and a and mw > 0 and a > 0:
        have.append((mw, a, r))
print('solar rows with capacity and site area', len(have), 'without area', len(sol) - len(have))
def spread(label, sel):
    d = sorted(mw / (a / ACRE) for mw, a, r in sel)
    if len(d) < 5: print(label, 'n', len(d)); return
    q = lambda p: d[min(len(d) - 1, int(p * len(d)))]
    print(f"{label}: n {len(d)}  MW/acre p10 {q(.10):.3f}  p25 {q(.25):.3f}  median {st.median(d):.3f}  p75 {q(.75):.3f}  p90 {q(.90):.3f}   acres/MW median {1/st.median(d):.2f} (p25-p75 {1/q(.75):.2f} to {1/q(.25):.2f})")
ground = [(mw, a, r) for mw, a, r in have if (r.get('Mounting Type for Solar') or '').strip().lower().startswith('ground')]
print('mounting types:', sorted({(r.get('Mounting Type for Solar') or '').strip() for mw, a, r in have}))
spread('all solar with area', have)
spread('ground, any size', ground)
for lo, hi in [(5, 50), (50, 150), (150, 1e9), (50, 1e9)]:
    spread(f'ground {lo}-{hi if hi < 1e8 else "up"} MW', [(mw, a, r) for mw, a, r in ground if lo <= mw < hi])
spread('ground >=50 MW operational', [(mw, a, r) for mw, a, r in ground if mw >= 50 and (r.get('Development Status (short)') or '').strip() == 'Operational'])
for mw, a, r in have:
    if r.get('Ref ID', '').strip() == '6502' or 'cleve hill' in r.get('Site Name', '').lower():
        print('CLEVE HILL', r['Ref ID'], r['Site Name'], mw, 'MW', a, 'sqm =', round(a / ACRE), 'acres =', round(a / 1e4), 'ha ->', round(mw / (a / ACRE), 3), 'MW/acre', r.get('Development Status (short)'))
big = sorted([(mw, a, r) for mw, a, r in ground if mw >= 300], key=lambda t: -t[0])[:12]
for mw, a, r in big:
    print(f"  {r['Ref ID']:>6} {r['Site Name'][:38]:38s} {mw:7.1f} MW {a/ACRE:8.0f} ac  {mw/(a/ACRE):.3f} MW/ac  {(r.get('Development Status (short)') or '').strip()}")
# the owner's case: 4,000 MW
d = sorted(mw / (a / ACRE) for mw, a, r in ground if mw >= 50)
q = lambda p: d[min(len(d) - 1, int(p * len(d)))]
for name, dens in [('p25', q(.25)), ('median', st.median(d)), ('p75', q(.75))]:
    ac = 4000 / dens
    print(f"4,000 MW at the {name} density of ground sites >=50 MW ({dens:.3f} MW/acre): {ac:,.0f} acres = {ac*ACRE/1e6:.1f} km2 = a square {((ac*ACRE)**.5)/1000:.1f} km on a side")
print('10,000 acres =', round(10000 * ACRE / 1e6, 2), 'km2, a square', round((10000 * ACRE) ** .5 / 1000, 2), 'km on a side; 1,000 acres =', round(1000 * ACRE / 1e6, 2), 'km2, side', round((1000 * ACRE) ** .5 / 1000, 2), 'km')
