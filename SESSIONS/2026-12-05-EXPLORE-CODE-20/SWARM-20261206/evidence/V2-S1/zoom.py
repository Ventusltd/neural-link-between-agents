"""Crop and enlarge regions of box pictures; count strong-fall pixels inside a pixel rectangle. Usage: python3 -I zoom.py ..."""
import json, sys
import numpy as np
from PIL import Image
cmd = sys.argv[1]
if cmd == 'crop':          # crop SRC x0 y0 x1 y1 scale OUT
    src, x0, y0, x1, y1, sc, out = sys.argv[2], *map(int, sys.argv[3:8]), sys.argv[8]
    im = Image.open(src).convert('RGBA').crop((x0, y0, x1, y1))
    im.resize((im.width * sc, im.height * sc), Image.NEAREST).save(out)
elif cmd == 'inside':      # inside CHANGE_PNG MANIFEST x0 y0 x1 y1
    a = np.asarray(Image.open(sys.argv[2]).convert('RGBA')).astype(int)
    m = json.load(open(sys.argv[3]))
    x0, y0, x1, y1 = map(float, sys.argv[4:8])
    n = m['sentinel2']['change']['valid_cells']
    orange = (a[..., 0] == 230) & (a[..., 1] == 97) & (a[..., 2] == 1) & (a[..., 3] >= 146)
    green = (a[..., 0] == 26) & (a[..., 1] == 152) & (a[..., 2] == 80) & (a[..., 3] >= 146)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    ins = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    print(json.dumps({'strong_fall_total_px': int(orange.sum()), 'inside_px': int((orange & ins).sum()), 'outside_px': int((orange & ~ins).sum()),
                      'inside_share_of_box_valid': round(int((orange & ins).sum()) / n, 4), 'outside_share_of_box_valid': round(int((orange & ~ins).sum()) / n, 4),
                      'rect_px': int(ins.sum()), 'strong_rise_inside_px': int((green & ins).sum()),
                      'strong_fall_share_of_rect': round(int((orange & ins).sum()) / int(ins.sum()), 4)}))
