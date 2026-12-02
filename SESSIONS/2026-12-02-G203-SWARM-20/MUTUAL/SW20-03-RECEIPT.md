# SW20-03 source acquisition execution receipt
Session G203-SW20-03-acq-1101; Linux x86_64, Python 3.13.5, Git 2.47.3.
Source: Ventusltd/gridatlas @ 1059f8ca9ecc36242c2f55e29cc3a3cca754d004, atlas/modules/g203-compact-dock.js; fetched via authenticated GitHub fetch_file encoding=base64, then transcribed and base64 decoded to /tmp/sw20-03/dock.js. First transcription measured 4083 bytes / SHA256 ea2853cf9e017132fa5a62726cf57eb3d1a4feb89d91cb8fefe48e8264cc1085; re-fetched affected span and corrected transfer before testing. No local Git checkout. Manifest blob f82484bccc7a738a41c46894e5794cc0596331f8: generation 202612020930, one dock entry and one ordered occurrence, path ../../modules/g203-compact-dock.js, after satnav-start-walk, 4059 bytes, same SHA256.
Pilot pin f6ca44615891bf1be139fc7d088c801eb50ffc07; pilot.py Git blob 129e8dca1483ec091182319552de1d18e151b277; source-lock.json blob faf9fd56d4f7f17627cea04f3b14e6e2d16f8deb.
Executed local verify.py (transcribed exact verify_bytes function only; surrounding harness newly authored, not full original pilot):
```python
import hashlib, subprocess, sys
from pathlib import Path
LOCK = {"bytes":4059,"sha256":"b465c5252428102ec701c9d12f96cdb4cf7f4d2ff7e6c16081dc70aaf892a833"}
# Exact verify_bytes body transcribed from PR28 pilot.py.
def verify_bytes(data):
    if len(data) != LOCK["bytes"] or hashlib.sha256(data).hexdigest() != LOCK["sha256"]:
        raise ValueError("Pinned cartridge byte count or SHA-256 mismatch")
data=Path('dock.js').read_bytes()
blob=subprocess.check_output(['git','hash-object','dock.js'],text=True).strip()
if blob!='1670e7ea0f8aaff8d59d36067ccf537525ecd1ad': raise ValueError('Git blob mismatch')
verify_bytes(data)
print(f'PASS original bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()} git_blob={blob}')
for label, candidate in [('single_bit',bytes([data[0]^1])+data[1:]),('truncated',data[:-1]),('empty',b'')]:
    try: verify_bytes(candidate)
    except ValueError as e: print(f'PASS expected rejection {label}: {e}')
    else: sys.exit(f'FAIL accepted {label}')
```
Commands: cd /tmp/sw20-03; python verify.py; echo exit=$?; python -O verify.py; echo optimized_exit=$?; uname -sm
Raw stdout:
```
PASS original bytes=4059 sha256=b465c5252428102ec701c9d12f96cdb4cf7f4d2ff7e6c16081dc70aaf892a833 git_blob=1670e7ea0f8aaff8d59d36067ccf537525ecd1ad
PASS expected rejection single_bit: Pinned cartridge byte count or SHA-256 mismatch
PASS expected rejection truncated: Pinned cartridge byte count or SHA-256 mismatch
PASS expected rejection empty: Pinned cartridge byte count or SHA-256 mismatch
exit=0
PASS original bytes=4059 sha256=b465c5252428102ec701c9d12f96cdb4cf7f4d2ff7e6c16081dc70aaf892a833 git_blob=1670e7ea0f8aaff8d59d36067ccf537525ecd1ad
PASS expected rejection single_bit: Pinned cartridge byte count or SHA-256 mismatch
PASS expected rejection truncated: Pinned cartridge byte count or SHA-256 mismatch
PASS expected rejection empty: Pinned cartridge byte count or SHA-256 mismatch
optimized_exit=0
Linux x86_64
```
No stderr reported. Two runs of 4 cases each; 8/8 observed expected outcomes. Separately GitHub fetch_file same repository/path with ref 0000000000000000000000000000000000000000 rejected: HTTP 404 No commit found for the ref; fetch_file at correct ref with atlas/modules/sw20-03-intentionally-absent.js rejected HTTP 404 Not Found. These are connector negatives, not local Git preflight.
Durations/memory not measured. Browser, composed application, actual source_bytes Git checkout, physical handset NOT-RUN. Source identity verified, not dependency closure. Pilot load() uses asserts for manifest generation, ordering, path and metadata; Python -O removes these checks. The tested verify_bytes explicit exception survives -O; full pilot remains untested.
