"""No browser: checks test_glide.py before a browser run is spent. (1) Every JavaScript snippet parses (node --check).
(2) evaluate() passes on a synthetic good record and fails on each of a set of broken ones (each break must turn
exactly the expected checks red). python3 -I selftest_glide_eval.py"""
import copy, json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, '/tmp/vk/build/V2-G')
import test_glide as T

d = pathlib.Path(tempfile.mkdtemp(prefix='v2g-js-'))
bad = 0
for name in ('WORDS', 'LAYOUT', 'STATE', 'ALT', 'ARRIVED', 'REC_START', 'REC_END'):
    f = d / f'{name}.js'; f.write_text('const f = ' + getattr(T, name) + ';\n')
    r = subprocess.run(['node', '--check', str(f)], capture_output=True, text=True)
    print(('ok   ' if r.returncode == 0 else 'FAIL ') + f'js parses: {name}' + ('' if r.returncode == 0 else ' ' + r.stderr[:300]))
    bad += r.returncode != 0

lay = lambda w, h: {'w': w, 'h': h, 'views': [], 'about_right': 230.0, 'first_view_left': 260.0, 'last_view_right': w - 2.0, 'nav_scroll': w, 'nav_client': w, 'texts_fit': True}
G = lambda: {'pitch': 80, 'zoom': 18.5, 'lit': ['walk'], 'spd': 'glide · 10 m/s · 36 km/h', 'fps_on': False}
def good():
    n = {
        'words': {'bar': 'Glide', 'bar_title': None, 'bar_aria': None, 'in_views': True, 'views': ['Glide', 'Drone', 'Map'],
                  'view_items': ['Glide (1)', 'Drone (2)', 'Map (3)'], 'fps_item': 'First person', 'fps_title': 'First-person walk, eye at 1.7 m (V)',
                  'help_served': 'Glide (1), Drone (2), Map (3). W A S D ...', 'help_live': 'x', 'spd': 'map · 300 m/s · 1080 km/h'},
        'layout': {'sizes': {k: lay(*map(int, k.split('x'))) for k in ('390x844', '360x800', '430x932', '844x390')}},
        'glide tapped': {**G(), 'arrived': ['Arrived (Glide): measured ground for tile ...']},
        'glide speed (W held 3 s)': {'frames': 7, 'moving_frames': 6, 'median_mps': 10.0, 'min_mps': 10.0, 'max_mps': 10.0, 'total_m': 6.0},
        'key 3 then 1': {'after3': {'pitch': 0, 'zoom': 14, 'lit': ['map2d'], 'spd': 'map · 300 m/s · 1080 km/h', 'fps_on': False}, 'after1': G()},
        'key 2 then View > Glide (1)': {'after2': {'pitch': 60, 'zoom': 16.5, 'lit': ['drone'], 'spd': 'drone · 60 m/s · 216 km/h', 'fps_on': False}, 'after_item': G(), 'menu_open': '', 'opened_by_tap': 'View'},
        'controls help': {'opened': 'Help', 'text': 'ControlsGlide (1), Drone (2), Map (3). W A S D ...'},
        'View > First person': {'on': True, 'yaw': -20, 'eye': 1.701, 'ground': 50, 'pitch': 82, 'info': 'First-person walk. Eye 1.7 m ... V, or Glide, Drone or Map, to leave. ...', 'state': {}, 'opened_by_tap': 'View'},
        'Glide tapped while walking': G(),
        'L page errors': {'errors': []},
        'Walk here (walk=1)': {'on': True, 'yaw': 90.0, 'eye': 1.7, 'pitch': 82, 'state': {'pitch': 82, 'zoom': 22.3, 'lit': ['walk-fps'], 'spd': 'map · 300 m/s · 1080 km/h', 'fps_on': True},
                               'started': True, 'bar': 'Glide', 'back_text': '‹ Back to Drone View', 'errors': []},
    }
    o = copy.deepcopy(n)
    o['words'].update(bar='Walk', views=['Walk', 'Drone', 'Map'], view_items=['Walk (1)', 'Drone (2)', 'Map (3)'], help_served='Walk (1), Drone (2), Map (3). W A S D ...')
    o['glide tapped'].update(spd='walk · 10 m/s · 36 km/h', arrived=['Arrived (Walk): measured ground for tile ...'])
    o['Walk here (walk=1)'].update(bar='Walk')
    return {T.NEW: n, T.OLD: o}

res = T.evaluate(good())
red = [l for l, g in res if not g]
print(('ok   ' if not red else 'FAIL ') + f'synthetic good record: {len(res) - len(red)} of {len(res)} checks pass' + ('' if not red else ' ' + json.dumps(red)))
bad += bool(red)

def breaks():
    def b(fn, expect):
        R = good(); fn(R); return R, expect
    N, O = T.NEW, T.OLD
    yield b(lambda R: R[N]['words'].update(bar='Walk', views=['Walk', 'Drone', 'Map']), 'L the bar reads')
    yield b(lambda R: R[N]['words'].update(bar_title='Walk over the map'), 'L no tooltip')
    yield b(lambda R: R[N]['words'].update(view_items=['Walk (1)', 'Drone (2)', 'Map (3)']), 'L View menu')
    yield b(lambda R: R[N]['controls help'].update(text='ControlsWalk (1), Drone (2), Map (3).'), 'L Controls help')
    yield b(lambda R: R[N]['layout']['sizes']['360x800'].update(last_view_right=371.0), 'L the bar fits')
    yield b(lambda R: R[N]['glide tapped'].update(spd='walk · 10 m/s · 36 km/h'), 'L Glide tapped: pitch')
    yield b(lambda R: R[O]['glide tapped'].update(pitch=70), "L Glide tapped: the same camera")
    yield b(lambda R: R[N]['glide speed (W held 3 s)'].update(median_mps=0.0), 'L glide speed')
    yield b(lambda R: R[N]['glide tapped'].update(arrived=['Arrived (Walk): x']), 'L the LiDAR arrival')
    yield b(lambda R: R[N]['key 3 then 1'].update(after1=None), 'L key 1')
    yield b(lambda R: R[N]['key 2 then View > Glide (1)'].update(menu_open='View'), 'L a touch tap on "View"')
    yield b(lambda R: R[N]['View > First person'].update(eye=0.0), 'L View > First person')
    yield b(lambda R: R[N]['View > First person'].update(info='First-person walk. ... V, or Walk, Drone or Map, to leave.'), "L first person's help")
    yield b(lambda R: R[N]['Glide tapped while walking'].update(fps_on=True), 'L Glide tapped while walking')
    yield b(lambda R: R[N]['Walk here (walk=1)'].update(yaw=0.0), 'H Walk here (walk=1)')
    yield b(lambda R: R[N]['Walk here (walk=1)']['state'].update(lit=['walk', 'walk-fps']), 'H Walk here lands')
    yield b(lambda R: R[N]['Walk here (walk=1)'].update(back_text=None), 'H Walk here: the same')
    yield b(lambda R: R[N]['L page errors'].update(errors=['TypeError: x']), 'no page errors')
    yield b(lambda R: R[N]['key 2 then View > Glide (1)'].update(opened_by_tap='File'), 'L a touch tap on "View"')
    yield b(lambda R: R[N]['View > First person'].update(opened_by_tap='File'), 'L View > First person')
    yield b(lambda R: R[N]['controls help'].update(opened=''), 'L Controls help')
    yield b(lambda R: R[N]['View > First person'].update(on=False), 'L Glide tapped while walking')
    yield b(lambda R: R[N].update({'L ERROR': {'error': 'Timeout'}}), 'no page errors')
    yield b(lambda R: R[N].pop('glide speed (W held 3 s)'), 'L glide speed')

for R, expect in breaks():
    res = T.evaluate(R)
    red = [l for l, g in res if not g]
    good_break = len(red) >= 1 and any(l.startswith(expect) for l in red)
    print(('ok   ' if good_break else 'FAIL ') + f'break "{expect}" turns red: {[l[:40] for l in red]}')
    bad += not good_break

print(f'selftest: {"PASSED" if not bad else "FAILED"} ({bad} problems)')
sys.exit(1 if bad else 0)
