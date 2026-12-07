"""Split strong-fall pixels by connected component and region; split radar-dark pixels by region. Usage: python3 -I split.py SITE_DIR CHANGE WATER"""
import json, sys
from collections import deque
import numpy as np
from PIL import Image
sd, cp, wp = sys.argv[1:4]
L = lambda p: np.asarray(Image.open(sd + '/' + p).convert('RGBA')).astype(int)
c, w = L(cp), L(wp)
m = json.load(open(sd + '/manifest.json'))
n = m['sentinel2']['change']['valid_cells']
fall = (c[..., 0] == 230) & (c[..., 1] == 97) & (c[..., 2] == 1) & (c[..., 3] >= 146)
lab = np.zeros(fall.shape, int); sizes = {}; k = 0
H, W = fall.shape
for y0 in range(H):
    for x0 in range(W):
        if fall[y0, x0] and not lab[y0, x0]:
            k += 1; q = deque([(y0, x0)]); lab[y0, x0] = k; s = 0
            while q:
                y, x = q.popleft(); s += 1
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        yy, xx = y + dy, x + dx
                        if 0 <= yy < H and 0 <= xx < W and fall[yy, xx] and not lab[yy, xx]:
                            lab[yy, xx] = k; q.append((yy, xx))
            sizes[k] = s
big = sorted(sizes.items(), key=lambda t: -t[1])[:3]
out = {'strong_fall_px': int(fall.sum()), 'valid_cells': n, 'largest_components_share_of_valid': [round(s / n, 4) for _, s in big]}
for kk, s in big[:1]:
    ys, xs = np.nonzero(lab == kk)
    out['largest_bbox_px'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
regions = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
yy, xx = np.mgrid[0:H, 0:W]
blue = (w[..., 3] > 0)
for name, (x0, y0, x1, y1) in regions.items():
    r = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    out[name] = {'strong_fall_share_of_box_valid': round(int((fall & r).sum()) / n, 4), 'strong_fall_share_of_region': round(int((fall & r).sum()) / int(r.sum()), 4),
                 'radar_dark_px': int((blue & r).sum()), 'radar_dark_share_of_region': round(int((blue & r).sum()) / int(r.sum()), 4)}
out['radar_dark_total_px'] = int(blue.sum())
print(json.dumps(out, indent=1))
