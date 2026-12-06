#!/usr/bin/env python3
"""PERF lane (GOVERNOR-47): apply the phone-budget hooks to a Drone View theme folder and copy pilot-budget.js in.
Idempotent; anchors must match exactly once. Usage: apply_perf.py <theme dir>
Edits (all small, all no-ops when pilot-budget.js is absent):
  pilot.js        resize() honours PILOT.dprCap (governor); labelCap() asks PILOT.budget when present
  pilot-grid.js   line layer takes its segments from the shared pool; node markers capped by caps().nodes
  pilot-ukpn.js   the autoload waits for the budget gate (no 2 MB archive while a jump flies)
  inject.py       'budget' loads first, right after pilot.js, so its fetch gate wraps every module's loads
"""
import shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

PILOT = [
    ("    var dpr = Math.min(W.devicePixelRatio || 1, 2);\n",
     "    var dpr = Math.min(W.devicePixelRatio || 1, PILOT.dprCap > 0 ? Math.min(2, PILOT.dprCap) : 2);   // PERF: governor sets PILOT.dprCap\n"),
    ("  function labelCap(v) {\n",
     "  function labelCap(v) {\n"
     "    if (PILOT.budget && PILOT.budget.labelCap) return PILOT.budget.labelCap(v);   // PERF: one phone budget (pilot-budget.js)\n"),
]
GRID = [
    ("      var lod = v.lod || 0, cap = SEG_CAP[Math.min(3, lod)], useCoarse = lod >= 2, self = this, total = 0;\n",
     "      var lod = v.lod || 0, cap = SEG_CAP[Math.min(3, lod)], useCoarse = lod >= 2, self = this, total = 0;\n"
     "      if (P.budget) cap = P.budget.take('grid', cap);   // PERF: one shared segment pool per frame\n"),
    ("      if (dr.length > 3000) { dr.sort(function (a, c) { return S.cls[c.i] - S.cls[a.i] || a.d - c.d; }); dr.length = 3000; }\n",
     "      var nMax = P.budget ? P.budget.caps(v).nodes : 3000;   // PERF: node markers by level of detail\n"
     "      if (dr.length > nMax) { dr.sort(function (a, c) { return S.cls[c.i] - S.cls[a.i] || a.d - c.d; }); dr.length = nMax; }\n"),
]
UKPN = [
    ("      if (c0 && layer.visible !== false && (c0.agl == null || c0.agl < 5000)",
     "      if (P.budget && !P.budget.allow('ukpn')) return;   // PERF: never start the archive during a jump or first paint\n"
     "      if (c0 && layer.visible !== false && (c0.agl == null || c0.agl < 5000)"),
]
INJECT = [
    ("PILOT_MODULE_ORDER = ('sheet', ", "PILOT_MODULE_ORDER = ('budget', 'sheet', "),
]
HTML = [   # pilot.html lists modules for the source page too; budget goes first
    ('<!--pilot-module-js-->\n<script src="pilot-sheet.js"></script>', '<!--pilot-module-js-->\n<script src="pilot-budget.js"></script>\n<script src="pilot-sheet.js"></script>'),
]


def edit(f: Path, pairs):
    s = f.read_text(encoding='utf-8')
    for old, new in pairs:
        if new in s:
            continue
        n = s.count(old)
        if n != 1:
            raise SystemExit(f'{f.name}: anchor found {n} times: {old[:70]!r}')
        s = s.replace(old, new)
    f.write_text(s, encoding='utf-8')


def main(theme: Path):
    edit(theme / 'pilot.js', PILOT)
    edit(theme / 'pilot-grid.js', GRID)
    edit(theme / 'pilot-ukpn.js', UKPN)
    edit(theme / 'inject.py', INJECT)
    if (theme / 'pilot.html').read_text(encoding='utf-8').count('<!--pilot-module-js-->\n<script src="pilot-sheet.js"></script>') == 1:
        edit(theme / 'pilot.html', HTML)
    src = HERE / 'pilot-budget.js'
    if src.resolve() != (theme / 'pilot-budget.js').resolve():
        shutil.copyfile(src, theme / 'pilot-budget.js')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
