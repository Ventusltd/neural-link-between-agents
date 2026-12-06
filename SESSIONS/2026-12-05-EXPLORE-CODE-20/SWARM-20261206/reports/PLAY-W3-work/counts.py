#!/usr/bin/env python3
"""PLAY-W3 (order PLAY-20000, writer W3): every number the chapter marks "counted here", and the drawn sample.
Read-only; no network. Usage:
  python3 -I counts.py <globalgrid2050 clone> <gridatlas clone> '<shots json>'
The shots come from: python3 neural.py shots 8 2245 --seed 20261206
They index, from 0, Pipeline News's operational records that have a map point, sorted by REPD reference as a number.
Sources: globalgrid2050@9a12d0e2 uk_renewables_pipeline/202611280922/ (DESNZ REPD Q3 2026, OGL v3);
gridatlas@98b5004c data/ and atlas/releases/202608300453-atlas-v9/data/ (OpenStreetMap, ODbL; NAEI, OGL v3; GPPD, CC BY 4.0)."""
import json, glob, sys, math, csv, collections, statistics as st
GG, GA, SHOTS = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
PN = GG + '/uk_renewables_pipeline/202611280922/'
C = collections.Counter
def quart(v): v = sorted(v); return v[len(v) // 4], st.median(v), v[3 * len(v) // 4]

print('== A. Pipeline News project rows (data/v9.1/projects)')
recs = []
for f in sorted(glob.glob(PN + 'data/v9.1/projects/part-*.json')): recs += json.load(open(f))['projects']
print('rows', len(recs))
for s, n in C(r['status'] for r in recs).most_common(): print('  %-28s %5d' % (s, n))
ACT = ['Application Submitted', 'Awaiting Construction', 'Under Construction', 'Operational']
act = [r for r in recs if r['status'] in ACT]
print('four active statuses', len(act), '| other statuses', len(recs) - len(act), '| rows without a map point', sum(1 for r in recs if r['geometry_status'] != 'valid'))
live = C(r['gg_development_id'] for r in recs if r['status'] in ACT[:3])
print('rows not yet operating that share a development with another such row', sum(n for n in live.values() if n > 1))
op = [r for r in recs if r['status'] == 'Operational']
q1, med, q3 = quart([r['capacity_mw'] for r in op])
print('operational rows', len(op), '| median MW', med, '| quartiles', q1, q3, '| 50 MW and over', sum(1 for r in op if r['capacity_mw'] >= 50), '| with an operational date', sum(1 for r in recs if r['operational']))
for r in recs:
    if r['repd_ref'] in ('6502', '7856'):
        print('  REPD', r['repd_ref'], r['name'], r['technology'], r['capacity_mw'], 'MW | applied', r['planning_application_submitted'], '| permission', r['planning_permission_granted'], '| construction', r['under_construction'], '| operational', r['operational'])

print('== B. The drawn sample (PLAY/pattern/vogel-shots)')
lst = sorted([r for r in op if r['geometry_status'] == 'valid'], key=lambda r: int(r['repd_ref']))
print('list: operational with a map point, numeric order of REPD reference:', len(lst), '| shots', SHOTS)
R = 6378.137
def km(a, b, c, d):
    p1, p2 = math.radians(a), math.radians(c); h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(d - b) / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(h), math.sqrt(1 - h))
subs = [f['geometry']['coordinates'] for f in json.load(open(GA + '/atlas/releases/202608300453-atlas-v9/data/grid_substations.geojson'))['features'] if f.get('geometry') and f['geometry']['type'] == 'Point']
near = []
for k in SHOTS:
    r = lst[k]; d = min(km(r['latitude'], r['longitude'], c[1], c[0]) for c in subs); near.append(d)
    print('  %4d | REPD %5s | %-36s | %-13s | %6.1f MW | %-16s | operational %s | nearest mapped substation %.2f km, straight line' % (k, r['repd_ref'], r['name'], r['technology'], r['capacity_mw'], r['county'], r['operational'], d))
print('substations in the file', len(subs), '| nearest, least and most: %.2f to %.2f km' % (min(near), max(near)), '| under 20 MW:', sum(1 for k in SHOTS if lst[k]['capacity_mw'] < 20), 'of', len(SHOTS))

print('== C. Register changes carried by Pipeline News (events/register_changes.json)')
ev = json.load(open(PN + 'events/register_changes.json'))
print(ev['label'], '| events found', ev['source_events'], '| carried', ev['events_in_this_version'], '| projects', ev['projects_with_an_event'], '| without a date', sum(1 for e in ev['events'] if not e['date']))
print(' ', dict(C(e['type'] for e in ev['events']).most_common()))

print('== D. The two REPD registry editions GridAtlas holds (data/repd_browser_registry_*.json)')
a = json.load(open(GA + '/data/repd_browser_registry_202608290716.json')); b = json.load(open(GA + '/data/repd_browser_registry_202611132345.json'))
for d in (a, b): print(' ', d['generation'], d['source']['dataset'], '| published', d['source']['published'], '| records', len(d['records']), dict(C(r['status'] for r in d['records'])))
A = {str(r['repd_ref']): r for r in a['records']}; B = {str(r['repd_ref']): r for r in b['records']}; both = set(A) & set(B)
mv = C((A[k]['status'], B[k]['status']) for k in both if A[k]['status'] != B[k]['status'])
print('references new', len(set(B) - set(A)), '| no longer held', len(set(A) - set(B)), '| in both', len(both), '| changed status', sum(mv.values()))
for (x, y), n in mv.most_common(): print('   %s -> %s: %d' % (x, y, n))
print('fields of a registry record (no milestone dates):', sorted({k for r in b['records'] for k in r}))
print('reached operational', sum(n for (x, y), n in mv.items() if y == 'operational'), '| capacity differs', sum(1 for k in both if A[k].get('capacity_mw') != B[k].get('capacity_mw')), '| published point differs', sum(1 for k in both if (A[k]['latitude'], A[k]['longitude']) != (B[k]['latitude'], B[k]['longitude'])))

print('== E. Demand sites (data/offtakers_filtered_202610292000.geojson)')
o = json.load(open(GA + '/data/offtakers_filtered_202610292000.geojson'))
F = [f['properties'] for f in o['features']]
print('sites', len(F), dict(C(p['class_label'] for p in F).most_common()))
print('  status "listed site (status not tracked)":', sum(1 for p in F if p['status'] == 'listed site (status not tracked)'), '| size metric units', dict(C(str(p['size_metric'].get('unit')) for p in F).most_common()))
print('  caveat:', o['caveat'])

print('== F. Data centres (data/uk_datacentre_pipeline_*.geojson)')
d1 = json.load(open(GA + '/data/uk_datacentre_pipeline_202610292136.geojson')); d2 = json.load(open(GA + '/data/uk_datacentre_pipeline_202610312133.geojson'))
P2 = [f['properties'] for f in d2['features']]
print('sites', len(P2), dict(C(p['status'] for p in P2)), '| place precision', dict(C(p['location'].get('precision') for p in P2)))
print('  IT load known', sum(1 for p in P2 if p['it_load_mw']['value'] is not None), '| grid connection MW known', sum(1 for p in P2 if p['grid_connection_mw']['value'] is not None), '| source licence status', dict(C(s.get('licence_status') for p in P2 for s in p['sources'])))
I1 = {f['id']: f['properties']['status'] for f in d1['features']}; I2 = {f['id']: f['properties']['status'] for f in d2['features']}
print('  editions 202610292136 ->', len(I1), 'and 202610312133 ->', len(I2), '| added', len(set(I2) - set(I1)), '| removed', len(set(I1) - set(I2)), '| status moved', sum(1 for k in set(I1) & set(I2) if I1[k] != I2[k]))
print('  caveats:', ' | '.join(d2['metadata']['caveats'][:3]))

print('== G. A blank capacity written as zero (the registry Drone View reads against the register file itself)')
src = {r['Ref ID'].strip(): r for r in csv.DictReader(open(GG + '/repd-2026q3.csv', newline='', encoding='utf-8', errors='replace'))}
zero = [r for r in b['records'] if r.get('capacity_mw') == 0]
blank = sum(1 for r in zero if (src.get(str(r['repd_ref']), {}).get('Installed Capacity (MWelec)') or '').strip() == '')
print('registry rows', len(b['records']), '| capacity 0.0:', len(zero), '| capacity null:', sum(1 for r in b['records'] if r.get('capacity_mw') is None), '| of the zeros, blank in repd-2026q3.csv:', blank, '| not found there:', sum(1 for r in zero if str(r['repd_ref']) not in src))
print('  zeros by status', dict(C(r['status'] for r in zero).most_common()), '| by technology', dict(C(r['technology'] for r in zero).most_common(4)))
print('  what the card prints for 0.0 (pilot-repd.js:100, :193, :198 at cosmic@d60192d): "0 MW"; its "not stated" needs a null, which this file never gives')

