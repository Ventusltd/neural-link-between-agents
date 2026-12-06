#!/usr/bin/env python3
"""pilot_api: a static, agent-readable Drone View API, so agents navigate the grid network as fast as people.

Technique lifted from Explore Code's Kuiper agent API (tools/explore/repokuiper/kuiper_api.py: api/index.json +
api/lookup.json + llms-kuiper.txt with worked examples from the same build). Called by theme/inject.py sync_pilot
after the Pilot files are copied, or alone:

    python3 pilot_api.py --site SITE [--base https://code.globalgrid2050.com/explore-code/]

Writes, beside the Drone View page (SITE/pilot/):

    api/index.json    schema pilot-api-v1: counts, sources (GridAtlas commit + release + sha256), URL templates (deep
                      link, GridAtlas hand-off, provenance key), the JS API contract, honesty caveat
    api/lookup.json   navigate id -> row index in graph.json, lowercase name -> navigate ids, place name -> place index:
                      the one-fetch answer to "where is X" (then one fetch of graph.json for the coordinates)
    llms-pilot.txt    plain agent guide, worked examples taken from this very build (every example is checkable)

and links llms-pilot.txt from SITE/llms.txt (idempotent, marked block) when that file exists.

First law (Kuiper's, applied to the grid): every node an agent can name carries a key
gridatlas@<commit> <release path>/grid_substations.geojson#<feature> (sha256 of the file in index.json), and every code
place carries its own repo@commit path:line keys in places.json. A fact without a key is left out (null), never
guessed. Photon rule: no data is copied. Coordinates stay in graph.json / places.json (already served); this API holds
only ids, row numbers, names and URL templates. Navigate ids follow pilot-graph.js nidOf (CONTRACT 3.3) exactly.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SCHEMA = 'pilot-api-v1'
LLMS_MARK_A, LLMS_MARK_B = '<!-- pilot-api -->', '<!-- /pilot-api -->'
GRIDATLAS = 'https://gridatlas.globalgrid2050.com/'
CAVEAT = ('Illustrative network model from public map data (OpenStreetMap via GridAtlas). Not live, not operational '
          'telemetry, not a connection study. A missing link is unknown, never zero.')


def slug(s) -> str:
    """= GRIDNAV.slug (gridnav-core.js) = pilot-graph.js slug."""
    s = str(s or '').lower().replace('&', ' and ')
    return re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', s))[:120]


def nid_of(row, clash) -> str:
    """= pilot-graph.js nidOf: junction pt:lat,lon (5 dp); sub:<slug>-<kv>[~N]; sub:ga-N when unnamed."""
    gid, lat, lon, kv, name = row[0], row[1], row[2], row[3], row[4]
    if gid.startswith('j'):
        return 'pt:%.5f,%.5f' % (lat, lon)
    n = gid[1:]
    sl = slug(name)
    if not sl:
        return 'sub:ga-' + n
    return 'sub:' + sl + ('-%s' % kv if kv else '') + ('~' + n if n in clash else '')


def key_of(row, src) -> str | None:
    """Provenance key of one graph node, or None (junctions are inferred, so they have no source feature)."""
    if not row[0].startswith('s') or not src.get('gridatlas_commit') or not src.get('release'):
        return None
    return 'gridatlas@%s atlas/releases/%s/data/grid_substations.geojson#%s' % (src['gridatlas_commit'], src['release'], row[0][1:])


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _dump(p: Path, obj) -> int:
    b = json.dumps(obj, ensure_ascii=False, separators=(',', ':'), sort_keys=False).encode('utf-8')
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_bytes() != b:
        p.write_bytes(b)
    return len(b)


def build(graph: dict, places: dict | None, graph_sha: str, places_sha: str | None, base: str = '') -> tuple[dict, dict, str]:
    """(index, lookup, guide text). Pure: no file access."""
    if graph.get('schema') != 'gridhighway.graph.v1':
        raise ValueError('pilot_api: unexpected graph schema %r' % graph.get('schema'))
    src = graph.get('src') or {}
    clash = {str(n) for n in graph.get('id_clash') or []}
    ids, names = {}, {}
    for i, row in enumerate(graph['nodes']):
        nid = nid_of(row, clash)
        if nid not in ids:                      # first wins, as pilot-graph.js byId
            ids[nid] = i
        if row[4]:
            names.setdefault(row[4].lower(), []).append(nid)
    pl = (places or {}).get('places') or []
    pnames = {}
    for p in pl:
        for nm in [p.get('name')] + list(p.get('other_names') or []):
            if nm:
                pnames.setdefault(nm.lower(), p['i'])
    adj = {}
    for e in graph['edges']:
        adj.setdefault(e[0], []).append(e)
        adj.setdefault(e[1], []).append(e)
    pbase = base.rstrip('/') + '/pilot/' if base else ''
    key_tpl = None
    if src.get('gridatlas_commit') and src.get('release'):
        key_tpl = 'gridatlas@%s atlas/releases/%s/data/grid_substations.geojson#{feature}' % (src['gridatlas_commit'], src['release'])
    index = {
        'schema': SCHEMA,
        'what': 'Drone View (Grid Highway) for agents: resolve a grid node, place or coordinate to a navigate id, its '
                'coordinates, its inferred neighbours and a deep link, in one or two fetches.',
        'caveat': graph.get('caveat') or CAVEAT,
        'credit': graph.get('credit'),
        'law': 'First law: every substation node carries a key gridatlas@commit release-path#feature (template in '
               'templates.key; the file sha256 is in sources.gridatlas.sha256); code places carry repo@commit path:line '
               'keys in places.json. A fact without a key is null (unknown), never guessed or zero.',
        'counts': {'nodes': len(graph['nodes']), 'substations': sum(1 for r in graph['nodes'] if r[0].startswith('s')),
                   'junctions': sum(1 for r in graph['nodes'] if r[0].startswith('j')), 'edges': len(graph['edges']),
                   'named': sum(1 for r in graph['nodes'] if r[4]), 'places': len(pl)},
        'sources': {'graph': {'file': 'graph.json', 'schema': graph.get('schema'), 'sha256': graph_sha},
                    'places': ({'file': 'places.json', 'schema': (places or {}).get('schema'), 'sha256': places_sha,
                                'cut': (places or {}).get('cut')} if places else None),
                    'gridatlas': src},
        'files': {'lookup': 'api/lookup.json', 'graph': 'graph.json', 'places': 'places.json', 'guide': 'llms-pilot.txt'},
        'rows': {'graph.nodes': graph.get('fields', {}).get('nodes'), 'graph.edges': graph.get('fields', {}).get('edges'),
                 'note': 'lookup.ids[nid] is the row number in graph.json nodes; edges a/b are node row numbers too. '
                         'kv null = unknown class (never 33). Substations with no inferred link are not in graph.json '
                         '(the app joins them from the GridAtlas release as connection unknown).'},
        'templates': {'view': 'index.html?node={nid}', 'view_ll': 'index.html?latitude={lat}&longitude={lon}&zoom={zoom}',
                      'highway': 'index.html?node={nid}&mode=highway&layers=all',
                      'gridatlas': GRIDATLAS + '?latitude={lat}&longitude={lon}&zoom={zoom}', 'key': key_tpl},
        'base': pbase or None,
        'js_api': {'call': 'await window.gridatlas.navigate(target, {speed: "hyper"|"fast"|"normal", via: "arc"|"network"})',
                   'targets': 'node id | name | {lat, lon} | OS grid ref | postcode',
                   'returns': 'Promise of the node record on arrival; errors use the NAVIGATE-CONTRACT codes',
                   'ready_event': 'gridatlas:ready', 'contract': 'NAVIGATE-CONTRACT.md'},
    }
    lookup = {'schema': SCHEMA + '-lookup', 'ids': ids, 'names': names, 'places': pnames}
    return index, lookup, guide(index, lookup, graph, adj, places, base)


def guide(index, lookup, graph, adj, places, base) -> str:
    nodes, src = graph['nodes'], graph.get('src') or {}
    clash = {str(n) for n in graph.get('id_clash') or []}
    b = (base.rstrip('/') + '/pilot/') if base else ''
    # worked example: the best-connected named 400 kV substation of this build (falls back to any named node)
    cand = [i for i, r in enumerate(nodes) if r[4] and r[0].startswith('s')]
    cand.sort(key=lambda i: (-(nodes[i][3] or 0), -len(adj.get(i, [])), nodes[i][4]))
    ex = cand[0] if cand else None
    L = []
    w = L.append
    w('# Drone View for agents: find and fly to any grid node in one or two fetches')
    w('')
    w('Generated by tools/explore/theme/pilot_api.py from the same files the page loads (graph.json sha256 %s). '
      'Nothing here is hand-written data.' % index['sources']['graph']['sha256'][:12])
    w('')
    w('Honesty: ' + index['caveat'])
    w('')
    w(index['law'])
    w('')
    w('## The files')
    w('')
    w('- %sapi/index.json  counts, sources (GridAtlas commit, release, sha256), URL templates, JS API' % b)
    w('- %sapi/lookup.json  ids: navigate id -> graph.json node row; names: lowercase name -> navigate ids; '
      'places: code place name -> places.json index' % b)
    w('- %sgraph.json  nodes [%s], edges [%s] (edge a/b = node rows)' % (
        b, ', '.join(graph.get('fields', {}).get('nodes') or []), ', '.join(graph.get('fields', {}).get('edges') or [])))
    w('- %splaces.json  code places, each file with its repo@commit path:line key' % b)
    w('')
    w('## Recipes')
    w('')
    w('1. Where is X? lookup.names[x.lower()] -> navigate ids; lookup.ids[id] -> row; graph.json nodes[row] -> lat, lon, kv.')
    w('2. What is it connected to? edges whose a or b is the row (inferred from mapped lines; no edge = unknown, never "none").')
    w('3. Show a person: %s (templates.view), or hand off to GridAtlas 2D with templates.gridatlas.' % (b + 'index.html?node=<id>'))
    w('4. In the page: await window.gridatlas.navigate(id, {speed: "hyper"}) after the gridatlas:ready event.')
    if ex is not None:
        r = nodes[ex]
        nid = next(k for k, v in lookup['ids'].items() if v == ex)
        nb = []
        for e in sorted(adj.get(ex, []), key=lambda e: e[3])[:4]:
            o = e[1] if e[0] == ex else e[0]
            nb.append('%s (%s kV, %.1f km)' % (nid_of(nodes[o], clash), e[2], e[3] / 1000))
        w('')
        w('## Worked example (this build)')
        w('')
        w('- lookup.names["%s"] -> "%s"; lookup.ids["%s"] -> %d' % (r[4].lower(), nid, nid, ex))
        w('- graph.json nodes[%d] = %s' % (ex, json.dumps(r)))
        w('- key: %s' % (key_of(r, src) or 'unknown'))
        w('- inferred neighbours: %s' % ('; '.join(nb) if nb else 'unknown (no link inferred)'))
        w('- view: %sindex.html?node=%s' % (b, nid))
    w('')
    return '\n'.join(L)


def link_llms(site: Path, base: str = '') -> bool:
    """Add (or refresh) one marked block in SITE/llms.txt pointing at pilot/llms-pilot.txt. False when no llms.txt."""
    p = site / 'llms.txt'
    if not p.is_file():
        return False
    b = base.rstrip('/') + '/' if base else ''
    block = ('%s\n## Drone View (Grid Highway) for agents\n\n- %spilot/llms-pilot.txt  find any grid node, its inferred '
             'neighbours and a deep link in one or two fetches (static JSON: %spilot/api/index.json). Illustrative public '
             'data; not live.\n%s\n' % (LLMS_MARK_A, b, b, LLMS_MARK_B))
    t = p.read_text(encoding='utf-8')
    if LLMS_MARK_A in t and LLMS_MARK_B in t:
        new = re.sub(re.escape(LLMS_MARK_A) + r'.*?' + re.escape(LLMS_MARK_B) + r'\n?', lambda m: block, t, count=1, flags=re.S)
    else:
        new = t.rstrip('\n') + '\n\n' + block
    if new != t:
        p.write_text(new, encoding='utf-8')
    return True


def write(site: Path, base: str = '') -> dict | None:
    """Write SITE/pilot/api/*.json + SITE/pilot/llms-pilot.txt from SITE/pilot/graph.json (+ places.json). None when
    the graph is absent (the page then has no Highway graph, so there is nothing to describe)."""
    pd = site / 'pilot'
    gp, pp = pd / 'graph.json', pd / 'places.json'
    if not gp.is_file():
        return None
    graph = json.loads(gp.read_text(encoding='utf-8'))
    places = json.loads(pp.read_text(encoding='utf-8')) if pp.is_file() else None
    index, lookup, text = build(graph, places, _sha(gp), _sha(pp) if places else None, base)
    sizes = {'api/index.json': _dump(pd / 'api' / 'index.json', index),
             'api/lookup.json': _dump(pd / 'api' / 'lookup.json', lookup)}
    lp = pd / 'llms-pilot.txt'
    if not lp.exists() or lp.read_text(encoding='utf-8') != text:
        lp.write_text(text, encoding='utf-8')
    sizes['llms-pilot.txt'] = len(text.encode('utf-8'))
    sizes['linked'] = link_llms(site, base)
    return sizes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--site', required=True, type=Path)
    ap.add_argument('--base', default='', help='absolute explore-code base for llms text, e.g. https://code.globalgrid2050.com/explore-code/')
    a = ap.parse_args(argv)
    r = write(a.site, a.base)
    print(json.dumps(r) if r else 'pilot_api: no pilot/graph.json, nothing written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
