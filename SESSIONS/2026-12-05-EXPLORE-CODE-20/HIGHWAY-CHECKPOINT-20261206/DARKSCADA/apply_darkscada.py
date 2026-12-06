#!/usr/bin/env python3
"""Apply the DARKSCADA (Grid Highway visual mode) lane to a cosmic theme folder. Idempotent string edits, so it
works on origin/main and on the moving HWY-LEAD integration tree alike.
Usage: python3 apply_darkscada.py /tmp/vk/hwy/wt/tools/explore/theme
"""
import re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
T = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/vk/hwy/wt/tools/explore/theme')


def edit(name, pairs):
    p = T / name; s = p.read_text(); orig = s
    for done, a, b in pairs:
        if done in s:
            continue
        assert s.count(a) == 1, f'{name}: anchor not found once: {a[:70]!r}'
        s = s.replace(a, b)
    if s != orig:
        p.write_text(s); print('edited', name)


for f in ('pilot-highway.js', 'pilot-highway.css', 'test_pilot_highway.py'):
    shutil.copyfile(HERE / f, T / f); print('copied', f)

edit('pilot-dark.js', [
    ('mask: true, quiet: false', "    on: false, km: 2, ground: 'dim', fx: null,\n",
     "    on: false, km: 2, ground: 'dim', fx: null, mask: true, quiet: false,   // mask/quiet: set by Grid Highway (pilot-highway.js)\n"),
    ('if (!S.on || S.quiet)', "  function renderStatus() {\n    if (!S.on) {", "  function renderStatus() {\n    if (!S.on || S.quiet) {"),
    ('maskLayer.visible = on && S.mask', "    LAYERS.forEach(function (l) { l.visible = on; });\n",
     "    LAYERS.forEach(function (l) { l.visible = on; });\n    maskLayer.visible = on && S.mask;   // Grid Highway turns the focus vignette off: never a tiny square\n"),
    ('if (d.mask != null)', "    if (d.ground) setGround(d.ground);\n",
     "    if (d.ground) setGround(d.ground);\n    if (d.mask != null) { S.mask = !!d.mask; maskLayer.visible = S.on && S.mask; }\n"
     "    if (d.quiet != null) { S.quiet = !!d.quiet; renderStatus(); }\n"),
    ('mask: S.mask, quiet: S.quiet', "q.reply({ on: S.on, km: S.km, R: S.R, ground: S.ground, c: S.c,",
     "q.reply({ on: S.on, km: S.km, R: S.R, ground: S.ground, mask: S.mask, quiet: S.quiet, c: S.c,"),
])

edit('pilot-sheet.js', [
    ('p-sheet-h-hwy',
     """    '<section class="p-sheet-grp" data-p-sheet-cat="view" aria-labelledby="p-sheet-h-view">""",
     """    // HWY lane DARKSCADA (PYLON-52): VIEW > Grid Highway (the default view), switch row from pilot-highway.js via hudRoute
    '<section class="p-sheet-grp" data-p-sheet-cat="view" aria-labelledby="p-sheet-h-hwy"><h3 class="p-sheet-h" id="p-sheet-h-hwy">Grid Highway</h3>' +
      '<div class="p-sheet-host" data-p-sheet-host="highway"></div></section>' +
    '<section class="p-sheet-grp" data-p-sheet-cat="view" aria-labelledby="p-sheet-h-view">"""),
    ("hostOf('highway')", "  P.hudRoute('top:dark', hostOf('dark'));",
     "  P.hudRoute('top:dark', hostOf('dark'));\n  P.hudRoute('top:highway', hostOf('highway'));   // Grid Highway switch (pilot-highway.js)"),
    ('Grid Highway, base map', "['view', 'VIEW', 'Base map and dark grid']", "['view', 'VIEW', 'Grid Highway, base map and dark grid']"),
])

p = T / 'inject.py'; s = p.read_text()
if "'highway'" not in s.split('PILOT_MODULE_ORDER', 1)[1].split('\n', 1)[0]:
    s = re.sub(r"('darkfx', )", r"\1'highway', ", s, count=1); p.write_text(s); print('edited inject.py')

edit('pilot.html', [
    ('pilot-highway.css', '<link rel="stylesheet" href="pilot-darkfx.css">', '<link rel="stylesheet" href="pilot-darkfx.css"><link rel="stylesheet" href="pilot-highway.css">'),
    ('pilot-highway.js', '<script src="pilot-darkfx.js"></script>\n', '<script src="pilot-darkfx.js"></script>\n<script src="pilot-highway.js"></script>\n'),
])
print('DARKSCADA applied to', T)
