import json, hashlib, os, shutil, sys
os.chdir('/tmp/vk/hwy/GATLAS/wt')
GEN, PREV = '202612061500', '202612040127'
VER = 'v9.216-gridnav.1'
def h(p): b = open(p, 'rb').read(); return hashlib.sha256(b).hexdigest(), len(b)
cur = json.load(open(f'atlas/v/{PREV}/current.json'))
man = json.load(open(f'atlas/manifests/{PREV}-composition.json'))
new = [
  ('gridnav-core', 'g203-compact-panel', 'atlas/modules/gridnav-core.js',
   'Grid Highway contract v1 shared core GRIDNAV 1.0.0, vendored verbatim from lane CONTRACT (GAUGEWAY-58) gridnav-core.js'),
  ('gridnav-navigate', 'gridnav-core', f'atlas/modules/{GEN}-gridnav-navigate.js',
   'window.gridatlas.navigate (Grid Highway contract v1) + HWY sheet + Open in Drone View (3D) hand-off; development preview only'),
]
note = ('V9.216 composition byte-identical plus two appended cartridges: gridnav-core (vendored GRIDNAV 1.0.0) and gridnav-navigate '
        '(window.gridatlas.navigate, Grid Highway contract v1, hand-off to Drone View). Development preview only; production unchanged.')
pin_path = 'tools/gridnav/pilot-graph.json'
ps, pb = h(pin_path)
pin = {'path': pin_path, 'sha256': ps, 'bytes': pb}
for doc, prefix in ((cur, '../../'), (man, './')):
    doc['cartridges'] = [c for c in doc['cartridges'] if c['id'] not in ('gridnav-core', 'gridnav-navigate')]
    doc['cartridge_order'] = [c for c in doc['cartridge_order'] if c not in ('gridnav-core', 'gridnav-navigate')]
    for cid, after, path, src in new:
        s, b = h(path)
        doc['cartridges'].append({'id': cid, 'type': 'script', 'slot': 'after-cartridge', 'after': after, 'generation': GEN,
            'version': VER, 'path': prefix + path[len('atlas/'):], 'sha256': s, 'bytes': b, 'immutable_shell_modified': False, 'source': src})
        doc['cartridge_order'].append(cid)
    doc['runtime_dependency_pins'] = [p for p in doc['runtime_dependency_pins'] if p['path'] != pin_path] + [pin]
    doc['generation'] = GEN; doc['previous_generation'] = PREV; doc['superseded_generation'] = PREV; doc['candidate_predecessor'] = PREV
    doc['composition_version'] = VER; doc['composition_id'] = f'{GEN}-gridatlas-{VER}'; doc['composition_note'] = note
    doc['composition_manifest'] = prefix + f'manifests/{GEN}-composition.json'
man['parent_generation'] = PREV; man['version'] = VER; man['note'] = note
man['acceptance'] = 'UNVERIFIED'; man['candidate_status'] = 'DEVELOPMENT_ONLY'; man['cut_at_utc'] = '2026-12-06T15:00:00Z'
os.makedirs(f'atlas/v/{GEN}', exist_ok=True)
shutil.copyfile(f'atlas/v/{PREV}/index.html', f'atlas/v/{GEN}/index.html')
json.dump(cur, open(f'atlas/v/{GEN}/current.json', 'w'), indent=2); open(f'atlas/v/{GEN}/current.json', 'a').write('\n')
json.dump(man, open(f'atlas/manifests/{GEN}-composition.json', 'w'), indent=2); open(f'atlas/manifests/{GEN}-composition.json', 'a').write('\n')
print('ok', len(cur['cartridges']))
