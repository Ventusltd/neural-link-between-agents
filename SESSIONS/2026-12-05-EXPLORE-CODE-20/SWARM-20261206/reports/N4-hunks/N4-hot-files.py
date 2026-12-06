#!/usr/bin/env python3
"""N4's change to the push holder's three files, for any base: python3 N4-hot-files.py <theme folder> [--check]

The diff beside this file (WP01-hot-files.diff) was cut on base/2 and no longer applies once another module has been
added to the same lines. This does the same three edits by anchor, once (a second run changes nothing):
  pilot.html           <script src="pilot-pylons.js"></script> after the pilot-lines3d.js tag
  inject.py            'pylons' after 'lines3d' in PILOT_MODULE_ORDER
  LICENSE-MANIFEST.md  five rows for pilot-pylons.js; a sixth, for the GridAtlas line-points release, only when
                       pilot-pylons.js names the commit that holds it (LP_PIN)
--check changes nothing and exits 1 if an edit is still to be made. Standard library only."""
import re, sys
from pathlib import Path

ROWS = [
    "| Ventusltd/globalgrid2050 | 9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad | energy-transition-simulator/202609282123/mod/pylons-real.js | ea5048fba38897c283dbf2ab9aca424e3c382f72 | pilot-pylons.js (KV, lattice, attach, MERGE_M, sag rule; verbatim values and functions) | CERN-OHL-S-2.0 + Ventus Ltd Apache-2.0 grant (2026-12-05) |",
    "| Ventusltd/globalgrid2050 | 9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad | energy-transition-simulator/202609282123/mod/morph.js | d087550bf42a1b2163f165a0625be48b7466423c | pilot-pylons.js (ease, line 30) | CERN-OHL-S-2.0 + Ventus Ltd Apache-2.0 grant (2026-12-05) |",
    "| Ventusltd/globalgrid2050 | 9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad | energy-transition-simulator/202609282123/mod/wire-look.js | 5d1246cb312529eee8faf985d806a8154c3304e3 | pilot-pylons.js (wire colour #9cdbff over imagery; no code) | reference only |",
    "| Ventusltd/kuiper-belt | 2bc002f1e6de7c9a9543f404c2bb7bf482ca84e8 | see-through/202611020012/model.js | f4f93e963bb6ff1c32550014ae210c9723a8fd50 | pilot-pylons.js (timeline numbers at line 54, fence proportions at lines 101-115; no code) | reference only |",
    "| Ventusltd/globalgrid2050 | 9a12d0e24526a90dc1c75ac7d372c95e58d0c8ad | energy-transition-simulator/202609282123/mod/substations-footprints.odbl.json | 3ac172cd666de5b0bfc10adf3097998a73d25095 | pilot-pylons.js (streamed at run time from this commit, never copied; data: OpenStreetMap, ODbL 1.0) | reference only |",
]
POINTS_ROW = "| Ventusltd/gridatlas | {pin} | data/line-points/202612061900/manifest.json | b218c5b4f6985af94e1f89ec35106becf48594db | pilot-pylons.js (the release's grid_<kv>kv.points.json files, listed with their hashes in this manifest, are read at run time, never copied; data: OpenStreetMap, ODbL 1.0) | reference only |"
TAG, AFTER_TAG = '<script src="pilot-pylons.js"></script>\n', '<script src="pilot-lines3d.js"></script>\n'
HEAD = '| origin repo | commit | path | blob | destination | grant |\n|---|---|---|---|---|---|\n'


def main(argv):
    check = '--check' in argv
    dirs = [a for a in argv[1:] if not a.startswith('--')]
    if len(dirs) != 1:
        print(__doc__); return 2
    theme, todo = Path(dirs[0]), []
    js = (theme / 'pilot-pylons.js').read_text(encoding='utf-8')
    pin = re.search(r"var LP_PIN = '([0-9a-f]{40}|)';", js).group(1)

    def edit(name, fn):
        p = theme / name; old = p.read_text(encoding='utf-8'); new = fn(old)
        if new != old:
            todo.append(name)
            if not check:
                p.write_text(new, encoding='utf-8')

    def html(s):
        if TAG in s:
            return s
        assert s.count(AFTER_TAG) == 1, 'pilot.html: the pilot-lines3d.js tag was not found once'
        return s.replace(AFTER_TAG, AFTER_TAG + TAG)

    def inject(s):
        m = re.search(r"^PILOT_MODULE_ORDER = \(([^)]*)\)", s, re.M)
        assert m, 'inject.py: PILOT_MODULE_ORDER was not found'
        if "'pylons'" in m.group(1):
            return s
        assert m.group(1).count("'lines3d', ") == 1, "inject.py: 'lines3d' was not found once in PILOT_MODULE_ORDER"
        return s[:m.start(1)] + m.group(1).replace("'lines3d', ", "'lines3d', 'pylons', ") + s[m.end(1):]

    def manifest(s):
        assert s.count(HEAD) == 1, 'LICENSE-MANIFEST.md: the origin table was not found once'
        want = ROWS + ([POINTS_ROW.format(pin=pin)] if pin else [])
        s = '\n'.join(l for l in s.split('\n') if not (l.startswith('| Ventusltd/gridatlas | ') and 'data/line-points/202612061900/manifest.json' in l and l not in want))
        add = [r for r in want if r not in s]
        i = s.index(HEAD) + len(HEAD)
        return s[:i] + ''.join(r + '\n' for r in add) + s[i:] if add else s

    edit('pilot.html', html); edit('inject.py', inject); edit('LICENSE-MANIFEST.md', manifest)
    print(('to do: ' if check else 'edited: ') + ', '.join(todo) if todo else 'nothing to do: pilot-pylons.js is tagged, ordered and in the manifest' + (' (points release pinned at ' + pin + ')' if pin else ''))
    return 1 if check and todo else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
