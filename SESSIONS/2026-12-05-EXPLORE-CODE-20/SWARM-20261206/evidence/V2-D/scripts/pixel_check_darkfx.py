"""V2-D pixel check, light version: only the dark effects' calls are rendered (every other call is identical in A and B,
proven call for call by dark_joins_20.mjs), at 2x, each edge rasterised on its own (no joins: a split path loses only a join within half a line width of the split, inside the round ends), and every pixel where A and B differ must lie within the stroke of an
edge A drew and B does not, or B drew and A did not, with round ends (radius half the line width + pad).
Run: python3 -I pixel_check_darkfx.py <dir> <setting> [pad px]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
DIR, SETTING = sys.argv[1], sys.argv[2]; PAD = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
W, H, S = 390, 844, 2
def strokes(calls):
    return [c for c in calls if c.get('layer') == 'darkfx' and c['op'] == 'stroke' and c.get('canvas') == 'pv' and not c.get('covered')]
def render(calls):
    img = np.zeros((H * S, W * S, 3), float)
    for c in strokes(calls):
        m = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(m); w = max(1, int(round(c.get('lw', 1) * S)))
        for sub in c.get('pts') or []:   # each edge on its own: the same edge rasterises the same in A and B
            pts = [(sub[i] * S, sub[i + 1] * S) for i in range(0, len(sub), 2)]
            for i in range(1, len(pts)): d.line(sorted([pts[i - 1], pts[i]]), fill=255, width=w)   # one direction: PIL's wide lines are not symmetric, a canvas stroke is
        k = (np.asarray(m, float) / 255 * float(c.get('a', 1)))[..., None]
        img = np.minimum(255, img + np.array(c['rgb'][:3], float) * k)   # the dark effects draw with 'lighter'
    return np.clip(img, 0, 255).astype(np.uint8)
def edges(calls):
    out = {}
    for c in strokes(calls):
        for sub in c.get('pts') or []:
            for i in range(2, len(sub), 2):
                p, q = (sub[i - 2], sub[i - 1]), (sub[i], sub[i + 1]); out[(min(p, q), max(p, q), c.get('lw', 1))] = (p, q, c.get('lw', 1))
    return out
res, bad = {}, []
for f in sorted(x for x in os.listdir(DIR) if x.startswith(SETTING + '-') and x.endswith('.json')):
    d = json.load(open(os.path.join(DIR, f))); site = d['site']
    A, B = render(d['a']), render(d['b']); diff = np.any(A != B, axis=2)
    ea, eb = edges(d['a']), edges(d['b'])
    m = Image.new('L', (W * S, H * S), 0); dr = ImageDraw.Draw(m)
    for k in [k for k in ea if k not in eb] + [k for k in eb if k not in ea]:
        p, q, lw = ea.get(k) or eb.get(k); r = (lw / 2 + PAD) * S
        dr.line([(p[0] * S, p[1] * S), (q[0] * S, q[1] * S)], fill=255, width=max(1, int(round(2 * r))))
        for x, y in (p, q): dr.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=255)
    un = int((diff & ~(np.asarray(m) > 0)).sum()); res[site] = {'differ': int(diff.sum()), 'unexplained': un}
    if un: bad.append(site)
    print(f'{SETTING} {site}: {int(diff.sum())} px differ (2x); outside the strokes of the edges gone or new: {un}')
json.dump(res, open(os.path.join(DIR, f'pixel-check-{SETTING}.json'), 'w'), indent=1)
print(f'== {SETTING}: every differing pixel lies on an edge gone or new at {len(res) - len(bad)} of {len(res)} sites' + (f'; not at {bad}' if bad else ''))
