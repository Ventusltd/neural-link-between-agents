#!/usr/bin/env python3
"""S1: what journey G1 needs in each app, counted from files (no browser, no network).
Bytes are the files' own sizes; "gz" is gzip -9 computed here (the hosts' real transfer encoding was not observed).
Usage: python3 -I g1_bytes.py GRIDATLAS_ATLAS_DIR PILOT_THEME_DIR MAPLIBRE_DIST_DIR DUCKDB_DIR"""
import gzip, json, os, re, sys
ga, theme, mld, ddb = sys.argv[1:5]
def sz(p):
    b = open(p, 'rb').read(); return len(b), len(gzip.compress(b, 9))
def row(label, raw, gz, note=''):
    print(f"  {label:58s} {raw/1e6:8.3f} MB raw {gz/1e6:8.3f} MB gz  {note}")
tot = {}
def add(group, raw, gz):
    t = tot.setdefault(group, [0, 0]); t[0] += raw; t[1] += gz

print('== GridAtlas, live generation (atlas/current.json), cold arrival, from files')
cur = json.load(open(os.path.join(ga, 'current.json')))
print('  generation', cur['generation'], cur['composition_version'], 'shell', cur['shell']['index'])
shell = os.path.join(ga, os.path.normpath(cur['shell']['base']))
html = open(os.path.join(shell, 'index.html'), encoding='utf-8').read()
print('  shell library tags:', re.findall(r'maplibre-gl@[0-9.]+/dist/maplibre-gl\.(?:js|css)', html))
for label, p in [('atlas/index.html (composer)', os.path.join(ga, 'index.html')), ('atlas/current.json (no-store)', os.path.join(ga, 'current.json')),
                 ('shell index.html (no-store)', os.path.join(shell, 'index.html')), ('shell ventusv8.css', os.path.join(shell, 'ventusv8.css'))]:
    r, g = sz(p); row(label, r, g); add('ga_code', r, g)
cr = cg = 0
for c in cur['cartridges']:
    r, g = sz(os.path.join(ga, os.path.normpath(c['path']))); cr += r; cg += g
row(f"{len(cur['cartridges'])} cartridges (each fetched no-store, sha256 checked)", cr, cg); add('ga_code', cr, cg)
for f in ['maplibre-gl.js', 'maplibre-gl.css']:
    r, g = sz(os.path.join(mld, f)); row('MapLibre GL JS 3.6.2 ' + f + ' (jsdelivr)', r, g); add('ga_lib', r, g)
pre = re.findall(r'url: "(data/[a-z0-9_]+\.geojson)"[^}]*preload: true', html)
pre = sorted(set(pre))
pr = pg = 0; grid_r = grid_g = 0
for u in pre:
    r, g = sz(os.path.join(shell, u)); pr += r; pg += g
    if 'grid_' in u: grid_r += r; grid_g += g
    row('preload ' + u, r, g)
add('ga_data', pr, pg)
row(f'{len(pre)} preload GeoJSON files, total', pr, pg)
row('  of which the six grid files (5 voltages + substations)', grid_r, grid_g)
for f in ['duckdb-eh.wasm', 'duckdb-browser-eh.worker.js', 'duckdb-esm.mjs']:
    p = os.path.join(ddb, f)
    if os.path.exists(p):
        r, g = sz(p); row('DuckDB-wasm 1.29.0 ' + f + ' (prewarmed after 400 kV)', r, g, 'the cartridge records 5.92 MB on the wire for the wasm (iPhone 13 profile, 202609041500)'); add('ga_engine', r, g)
print('  not in any file here: CARTO dark-matter style, sprite, glyphs and vector tiles; Esri imagery tiles')
for k, (r, g) in tot.items(): print(f"  SUM {k:10s} {r/1e6:8.3f} MB raw {g/1e6:8.3f} MB gz")
ga_cold = sum(g for r, g in tot.values())
print(f"  GridAtlas cold arrival, counted: {sum(r for r,g in tot.values())/1e6:.2f} MB raw, {ga_cold/1e6:.2f} MB gz (+ CARTO, + imagery)")

print('== Drone View, train 3 tree, cold arrival, from files')
ph = open(os.path.join(theme, 'pilot.html'), encoding='utf-8').read()
files = ['pilot.html'] + re.findall(r'(?:href|src)="(pilot[a-z0-9-]*\.(?:css|js)|gridnav-core\.js)"', ph)
r0 = g0 = 0
for f in dict.fromkeys(files):
    r, g = sz(os.path.join(theme, f)); r0 += r; g0 += g
row(f'page, {len(set(files))-1} scripts and stylesheets named in pilot.html', r0, g0)
for f in ['pilot-places.json', 'pilot-graph.json']:
    r, g = sz(os.path.join(theme, f)); row(f, r, g); r0 += r; g0 += g
dv = {}
for kv, f in [('400', 'grid_400kv.geojson'), ('275', 'grid_275kv.geojson'), ('132', 'grid_132kv.geojson'), ('66', 'grid_66kv.geojson'), ('subs', 'grid_substations.geojson')]:
    dv[kv] = sz(os.path.join(shell, 'data', f)); row('GridAtlas release ' + f + ' (linked, not copied)', *dv[kv])
d_def = [sum(dv[k][i] for k in ('400', '275', 'subs')) for i in (0, 1)]
d_all = [sum(v[i] for v in dv.values()) for i in (0, 1)]
row('default layers on arrival (400, 275, substations)', *d_def)
row('all four voltages and substations (what G1 asks for)', *d_all)
print(f"  Drone View cold arrival, counted: {(r0+d_def[0])/1e6:.2f} MB raw, {(g0+d_def[1])/1e6:.2f} MB gz; with 132 and 66 kV on: {(r0+d_all[0])/1e6:.2f} MB raw, {(g0+d_all[1])/1e6:.2f} MB gz (+ imagery, + terrain)")
zo = os.path.join(theme, 'pilot-zoomout.js')
print('  pilot-zoomout.js', os.path.getsize(zo), 'bytes,', sum(1 for _ in open(zo, encoding='utf-8')), 'lines; KINDS line:', [l.strip() for l in open(zo, encoding='utf-8') if l.strip().startswith('var KINDS')])

print('== the map library, if Drone View loaded it for its far view')
r, g = sz(os.path.join(mld, 'maplibre-gl.js')); rc, gc = sz(os.path.join(mld, 'maplibre-gl.css'))
for mbit in (1.6, 10.0):
    print(f"  maplibre-gl 3.6.2 js+css {(r+rc)/1e3:.0f} kB raw, {(g+gc)/1e3:.0f} kB gz -> {(g+gc)*8/(mbit*1e6):.2f} s at {mbit} Mbit/s (computed from bytes; parse and compile time on a phone not measured)")
lib = open(os.path.join(mld, 'maplibre-gl.js'), encoding='utf-8', errors='replace').read()
for pat in [r'maxPitch must be less than or equal to \d+', r'defaultMaxPitch\s*=\s*\d+|maxPitch:\s*\d+', r'setTerrain', r'queryTerrainElevation', r'"sky"', r'fill-extrusion', r'hillshade', r'setRoll|\broll\b', r'renderingMode']:
    m = re.findall(pat, lib)
    print(f"  3.6.2 contains /{pat}/: {len(m)} time(s){' e.g. ' + m[0] if m else ''}")
