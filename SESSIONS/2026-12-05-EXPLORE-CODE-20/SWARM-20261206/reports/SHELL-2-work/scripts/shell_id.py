"""SHELL-2: the Drone View shell id of a built pilot/ folder, computed exactly as drone_seal.py seal does
(CORE = pilot.js, pilot.css, gridnav-core.js; id = sha256 over sorted 'name\\0sha256\\n' lines, first 16 hex).
usage: python3 shell_id.py <pilot folder> [...]"""
import hashlib, sys
from pathlib import Path
CORE = ('pilot.js', 'pilot.css', 'gridnav-core.js')
for d in map(Path, sys.argv[1:]):
    core = {n: hashlib.sha256((d / n).read_bytes()).hexdigest() for n in CORE if (d / n).is_file()}
    sid = hashlib.sha256(''.join(f'{n}\0{h}\n' for n, h in sorted(core.items())).encode()).hexdigest()[:16]
    print(sid, d, ' '.join(f'{n}={h[:12]}' for n, h in sorted(core.items())))
