"""MOD-1: strict picture identity, cell by cell, between two vr_sheet shot folders (beside TF8's compare, which judges
'worse'; this says 'identical or not'). Prints one row per cell and one verdict line; exit 0 only if every common cell
has identical pixels and no cell is missing on either side."""
import hashlib, json, sys
from pathlib import Path
from PIL import Image, ImageChops
a, b = Path(sys.argv[1]), Path(sys.argv[2])
only = set(sys.argv[3].split(',')) if len(sys.argv) > 3 and sys.argv[3] else None
def cells(d): return {p.stem: p for p in d.glob('*.png') if not only or any(p.stem.endswith(s) or p.stem.startswith(s) for s in only)}
A, B = cells(a), cells(b)
names = sorted(set(A) | set(B)); same_bytes = same_px = 0; diff = []; missing = []
for n in names:
    if n not in A or n not in B: missing.append(n); continue
    ba, bb = A[n].read_bytes(), B[n].read_bytes()
    if ba == bb: same_bytes += 1; same_px += 1; continue
    ia, ib = Image.open(A[n]).convert('RGBA'), Image.open(B[n]).convert('RGBA')
    if ia.size != ib.size: diff.append((n, 'size', ia.size, ib.size)); continue
    if ia.tobytes() == ib.tobytes(): same_px += 1; continue   # every channel of every pixel (getbbox() on RGBA looks at alpha only)
    d = ImageChops.difference(ia, ib)
    px = sum(1 for q in d.getdata() if any(q))
    diff.append((n, px, max(hi for lo, hi in d.getextrema()), d.getbbox(alpha_only=False)))
for row in diff: print('DIFF', *row)
for n in missing: print('MISSING', n)
common = len(names) - len(missing)
print(f'identity {a.name} vs {b.name}: {common} common cells, {same_bytes} byte-identical PNGs, {same_px} pixel-identical, '
      f'{len(diff)} differ, {len(missing)} missing on one side -> {"IDENTICAL" if not diff and not missing and common else "NOT IDENTICAL"}')
sys.exit(0 if not diff and not missing and common else 1)
