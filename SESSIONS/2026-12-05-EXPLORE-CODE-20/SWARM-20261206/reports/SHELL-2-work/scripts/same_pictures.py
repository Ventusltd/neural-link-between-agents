#!/usr/bin/env python3
"""SHELL-2: are the after pictures the same as the before pictures? Reads TF8 vr_sheet shots (no browser).
usage: same_pictures.py <before label> <after label>     (TF8_ROOT as for vr_sheet; default /tmp/vk/build/SHELL-2/vr)
For each cell taken on both sides: byte-identical PNG, else the mean and largest-block change (vr_sheet's own measure).
Also lists any warning or error that names the isolation boundary ("PILOT cartridge", "module stopped") on either side,
and each side's page errors and warnings, so a false stop of a real cartridge cannot hide in a picture that looks alike."""
import hashlib, json, os, sys
from pathlib import Path

ROOT = Path(os.environ.get('TF8_ROOT', '/tmp/vk/build/SHELL-2/vr'))


def rows(lb):
    out, extra = {}, []
    for line in open(ROOT / 'shots' / lb / 'results.jsonl'):
        r = json.loads(line)
        (out.__setitem__(r['name'], r) if 'site' in r else extra.append(r))
    return out, extra


def main(a, b):
    from PIL import Image, ImageChops, ImageStat
    A, xa = rows(a); B, xb = rows(b)
    names = sorted(set(A) | set(B)); same = diff = missing = 0; worst = []
    flags = []
    for n in names:
        ra, rb = A.get(n), B.get(n)
        pa, pb = ROOT / 'shots' / a / f'{n}.png', ROOT / 'shots' / b / f'{n}.png'
        if not ra or not rb or ra.get('error') or rb.get('error') or not pa.is_file() or not pb.is_file():
            missing += 1; flags.append(f'{n}: not on both sides ({(ra or {}).get("error") or (rb or {}).get("error") or "missing"})'); continue
        for side, r in (('before', ra), ('after', rb)):
            for m in (r.get('errors') or []) + (r.get('warnings') or []):
                if 'cartridge' in m or 'module stopped' in m: flags.append(f'{n} {side}: {m}')
        if hashlib.sha256(pa.read_bytes()).digest() == hashlib.sha256(pb.read_bytes()).digest():
            same += 1; continue
        diff += 1
        ia = Image.open(pa).convert('RGB').resize((195, 422)); ib = Image.open(pb).convert('RGB').resize((195, 422))
        d = ImageChops.difference(ia, ib)
        blk = [v / 255 for v in d.convert('L').resize((13, 28), Image.BOX).tobytes()]
        worst.append((sum(ImageStat.Stat(d).mean) / 3 / 255, max(blk), n,
                      (ra.get('state') or {}).get('pylons', {}).get('towers') if isinstance((ra.get('state') or {}).get('pylons'), dict) else None,
                      (rb.get('state') or {}).get('pylons', {}).get('towers') if isinstance((rb.get('state') or {}).get('pylons'), dict) else None))
    print(f'same_pictures {a} -> {b}: {len(names)} cells: {same} byte-identical, {diff} differ, {missing} not on both sides')
    for ch, mb, n, ta, tb in sorted(worst, reverse=True)[:12]:
        print(f'  differs {n}: mean {ch:.4f}, largest block {mb:.3f}, pylon towers {ta} -> {tb}')
    for side, x in (('before', xa), ('after', xb)):
        for r in x:
            if r.get('name') in ('page-errors', 'page-warnings', 'time-guard', 'open'):
                print(f'  {side} {r["name"]}: {json.dumps(r.get("errors") or r.get("warnings") or r.get("error"))[:400]}')
    for f in flags: print('  FLAG ' + f)
    print('same_pictures: ' + ('IDENTICAL' if diff == 0 and missing == 0 else 'DIFFERENT (see above)') +
          ('; boundary messages: ' + str(sum(1 for f in flags if 'cartridge' in f or 'stopped' in f)) if flags else '; no boundary message on either side'))
    return 0 if diff == 0 and missing == 0 and not flags else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2]))
