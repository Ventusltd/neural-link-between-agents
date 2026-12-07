"""SHELL-2: byte identity and vr_sheet's change measures for the cells two shot labels have in common (no browser).
usage: pair_stats.py <label A> <label B> [...more pairs as A:B]"""
import hashlib, json, os, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
R = Path(os.environ.get('TF8_ROOT', '/tmp/vk/build/SHELL-2/vr')) / 'shots'
def rows(lb): return {r['name']: r for r in map(json.loads, open(R / lb / 'results.jsonl')) if 'site' in r and not r.get('error')}
for pair in sys.argv[1:]:
    a, b = pair.split(':'); A, B = rows(a), rows(b); common = sorted(set(A) & set(B)); ident = 0; worst = (0, 0, ''); steel = []; tw = 0
    for n in common:
        pa, pb = R / a / f'{n}.png', R / b / f'{n}.png'
        if hashlib.sha256(pa.read_bytes()).digest() == hashlib.sha256(pb.read_bytes()).digest(): ident += 1; continue
        ia = Image.open(pa).convert('RGB').resize((195, 422)); ib = Image.open(pb).convert('RGB').resize((195, 422)); d = ImageChops.difference(ia, ib)
        m = sum(ImageStat.Stat(d).mean) / 3 / 255; blk = max(v / 255 for v in d.convert('L').resize((13, 28), Image.BOX).tobytes())
        if (m, blk) > worst[:2]: worst = (m, blk, n)
        sa, sb = A[n].get('steel') or 0, B[n].get('steel') or 0
        if sa >= 200 and sb < 0.7 * sa or sb >= 200 and sa < 0.7 * sb: steel.append(f'{n} {sa}->{sb}')
        pa_, pb_ = ((A[n].get('state') or {}).get('pylons') or {}), ((B[n].get('state') or {}).get('pylons') or {})
        if pa_.get('towers') != pb_.get('towers'): tw += 1
    print(f'{a} vs {b}: {len(common)} common cells, {ident} byte-identical, {len(common) - ident} differ; largest: mean {worst[0]:.4f}, block {worst[1]:.3f} ({worst[2]}); steel shifts over 30%: {steel or "none"}; tower counts differ in {tw}')
