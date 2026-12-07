"""V2-D: pictures drawn from A2's harness records (no browser): for each site, tree A (d027a44) | tree B (pkg/V2-D) | the
difference (B dimmed, every pixel that differs in magenta), and a pixel check: every differing pixel must lie within the
stroke of an edge A drew and B does not (or B drew and A did not). These are renderings of the recorded canvas calls,
not screenshots: no antialiasing, sprites drawn as soft discs, compositing approximated (source-over, 'lighter' additive).
Run: python3 render_records.py <dir with <setting>-<site>.json> <setting> <out dir>
"""
import json, os, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DIR, SETTING, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
W, H, S = 390, 844, 2
try:
    FONT = {}
    def font(px):
        px = max(6, int(round(px * S)))
        if px not in FONT: FONT[px] = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', px)
        return FONT[px]
    font(10)
except Exception:
    def font(px): return ImageFont.load_default()

def colour(c):
    if c.get('rgb'): return np.array(c['rgb'][:3], float), float(c.get('a', 1))
    stops = c.get('stops') or []
    if stops:
        s = stops[len(stops) // 2]
        m = re.match(r'#([0-9a-f]{6})', s)
        if m: return np.array([int(m.group(1)[i:i + 2], 16) for i in (0, 2, 4)], float), float(c.get('a', 1))
        m = re.match(r'rgba?\(([^)]*)\)', s)
        if m:
            p = [float(x) for x in re.split(r'[\s,/]+', m.group(1).strip()) if x]
            return np.array(p[:3], float), float(c.get('a', 1)) * (p[3] if len(p) > 3 else 1)
    return np.array([128, 128, 128], float), 0.3

def mask_of(c):
    m = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(m); op = c['op']
    if op == 'stroke':
        w = max(1, int(round(c.get('lw', 1) * S)))
        for sub in c.get('pts') or []:
            pts = [(sub[i] * S, sub[i + 1] * S) for i in range(0, len(sub), 2)]
            if len(pts) >= 2: d.line(pts, fill=255, width=w, joint='curve')
    elif op == 'fill':
        for sub in c.get('pts') or []:
            pts = [(sub[i] * S, sub[i + 1] * S) for i in range(0, len(sub), 2)]
            if len(pts) >= 3: d.polygon(pts, fill=255)
    elif op in ('fillRect', 'clearRect', 'strokeRect'):
        b = c.get('box')
        if b:
            if op == 'strokeRect': d.rectangle([b[0] * S, b[1] * S, b[2] * S, b[3] * S], outline=255, width=max(1, int(round(c.get('lw', 1) * S))))
            else: d.rectangle([b[0] * S, b[1] * S, b[2] * S, b[3] * S], fill=255)
    elif op == 'drawImage':
        x, y, w, h = c.get('x', 0), c.get('y', 0), c.get('w', 0), c.get('h', 0)
        r = max(1.0, min(w, h) / 2) * S; cx, cy = (x + w / 2) * S, (y + h / 2) * S
        if w * h < 0.5 * W * H: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=110)
    elif op == 'fillText':
        f = font(float((re.search(r'(\d+(?:\.\d+)?)px', c.get('font', '')) or [None, '11'])[1]))
        x, y = c.get('x', 0) * S, c.get('y', 0) * S
        tw = d.textlength(c.get('text', ''), font=f)
        if c.get('align') in ('center',): x -= tw / 2
        elif c.get('align') in ('right', 'end'): x -= tw
        d.text((x, y), c.get('text', ''), font=f, fill=255, anchor='ls' if c.get('baseline', 'alphabetic') == 'alphabetic' else 'lm' if c.get('baseline') == 'middle' else 'lt')
    return np.asarray(m, float) / 255.0

def render(calls):
    img = np.zeros((H * S, W * S, 3), float)
    for c in calls:
        if c.get('canvas') != 'pv' or c.get('covered') or c['op'] in ('clip', 'strokeText'): continue
        m = mask_of(c)
        if not m.any(): continue
        if c['op'] == 'clearRect': img *= (1 - m[..., None]); continue
        col, a = colour(c)
        if c['op'] == 'drawImage': col, a = np.array([235, 245, 255], float), 0.35 * float(c.get('a', 1))
        k = (a * m)[..., None]
        if c.get('comp') == 'lighter': img = np.minimum(255, img + col * k)
        else: img = img * (1 - k) + col * k
    return np.clip(img, 0, 255).astype(np.uint8)

def edges_mask(edges, pad):
    m = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(m)
    for p, q, lw, *_ in edges:
        (x1, y1), (x2, y2) = [tuple(float(v) * S for v in s.split(',')) for s in (p, q)]
        d.line([(x1, y1), (x2, y2)], fill=255, width=max(1, int(round((lw + 2 * pad) * S))))
    return np.asarray(m) > 0

def edge_set(calls):
    out = {}
    for c in calls:
        if c.get('layer') != 'darkfx' or c['op'] != 'stroke': continue
        for sub in c.get('pts') or []:
            for i in range(2, len(sub), 2):
                p, q = f'{sub[i - 2]},{sub[i - 1]}', f'{sub[i]},{sub[i + 1]}'
                out[(min(p, q), max(p, q), c.get('lw', 1))] = (p, q, c.get('lw', 1))
    return out

rows, verdicts = [], {}
files = sorted(f for f in os.listdir(DIR) if f.startswith(SETTING + '-') and f.endswith('.json'))
for f in files:
    d = json.load(open(os.path.join(DIR, f))); site = d['site']
    A, B = render(d['a']), render(d['b'])
    diff = np.any(A != B, axis=2)
    ea, eb = edge_set(d['a']), edge_set(d['b'])
    gone = [ea[k] for k in ea if k not in eb]; new = [eb[k] for k in eb if k not in ea]
    explained = edges_mask(gone + new, 2.0)
    unexplained = int((diff & ~explained).sum())
    verdicts[site] = {'pixels_differ': int(diff.sum()), 'unexplained': unexplained, 'edges_gone': len(gone), 'edges_new': len(new)}
    D = (B.astype(float) * 0.45).astype(np.uint8); D[diff] = [255, 40, 220]
    panel = Image.new('RGB', (W * 3 + 8, H + 26), (20, 20, 24))
    for i, im in enumerate([A, B, D]): panel.paste(Image.fromarray(im).resize((W, H), Image.LANCZOS), (i * (W + 4), 26))
    dr = ImageDraw.Draw(panel)
    dr.text((6, 6), f'{site} {SETTING}: before d027a44 | after pkg/V2-D | difference (magenta: {int(diff.sum())} px at 2x; unexplained {unexplained})', fill=(230, 230, 230), font=font(5.5))
    panel.save(os.path.join(OUT, f'{SETTING}-{site}.png'))
    rows.append(panel)
    print(f'{SETTING} {site}: {int(diff.sum())} px differ at 2x; {len(gone)} edges gone, {len(new)} new; unexplained {unexplained}')
# contact sheets: 5 sites each, half size
for n in range(0, len(rows), 5):
    part = rows[n:n + 5]; w, h = part[0].size
    sheet = Image.new('RGB', (w // 2, (h // 2) * len(part) + 40), (12, 12, 14)); dr = ImageDraw.Draw(sheet)
    dr.text((6, 6), "V2-D owner addendum 68 item 5: drawn from A2's harness records, not screenshots (no browser).", fill=(255, 200, 60), font=font(6))
    dr.text((6, 22), 'Grid Highway, the owner\'s pose 233 m tilt 12, TF8\'s sites; magenta = pixels that differ (the joining lines).', fill=(255, 200, 60), font=font(6))
    for i, p in enumerate(part): sheet.paste(p.resize((w // 2, h // 2), Image.LANCZOS), (0, 40 + i * (h // 2)))
    sheet.save(os.path.join(OUT, f'sheet-{SETTING}-{n // 5 + 1}.png'))
json.dump(verdicts, open(os.path.join(OUT, f'pixels-{SETTING}.json'), 'w'), indent=1)
bad = [s for s, v in verdicts.items() if v['unexplained']]
print(f'== {SETTING}: {len(verdicts)} sites; pixels differ at {sum(1 for v in verdicts.values() if v["pixels_differ"])}; every differing pixel on an edge gone or new: {len(verdicts) - len(bad)} of {len(verdicts)}' + (f'; NOT at {bad}' if bad else ''))
