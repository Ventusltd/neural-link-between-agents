"""V2-S3: how much of Cleve Hill's radar water estimate falls on the solar panel blocks. Panel blocks are taken from the
same box's Sentinel-2 true colour (23 Nov 2026): dark, grey-blue pixels (blue >= green, brightness low) inside the farm's
extent on the picture; ponds (wet in both radar and optical, near-black) are reported apart."""
import json, sys, os
import numpy as np
from PIL import Image
D, OUT = sys.argv[1], sys.argv[2]
s2 = np.array(Image.open(os.path.join(D, 'repd-6502', 's2', 's2-20261123.png')).convert('RGBA')).astype(int)
wet = np.array(Image.open(os.path.join(D, 'repd-6502', 's1', 'water-estimate-20261206.png')).convert('RGBA'))[:, :, 3] > 0
r, g, b = s2[:, :, 0], s2[:, :, 1], s2[:, :, 2]
br = (r + g + b) / 3.0
farm = np.zeros_like(wet); farm[185:335, 125:475] = True            # the farm's extent on the 500 px box picture (by eye, from the sheet)
panel = farm & (b >= g - 2) & (br < np.percentile(br[farm], 60)) & (np.abs(r - g) < 25)
out = {'farm_extent_cells': int(farm.sum()), 'panel_like_cells': int(panel.sum()), 'panel_like_ha': round(panel.sum() * 0.01, 1),
       'wet_in_farm_extent': int((wet & farm).sum()), 'wet_on_panel_like': int((wet & panel).sum()), 'wet_on_panel_like_ha': round((wet & panel).sum() * 0.01, 1),
       'wet_total': int(wet.sum()), 'wet_north_of_row_185': int(wet[:185].sum()), 'share_of_wet_north_of_row_185': round(float(wet[:185].sum()) / wet.sum(), 3)}
print(json.dumps(out, indent=1))
viz = np.zeros((500, 500, 3), 'uint8'); viz[panel] = (90, 90, 140); viz[wet] = (40, 140, 255); viz[wet & panel] = (255, 210, 0)
Image.fromarray(viz).save(os.path.join(OUT, 'repd-6502-panels-vs-water.png'))
