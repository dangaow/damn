"""把字算成鼓起来的高度图：python glyph.py 字 字体 输出.npz"""
import sys, os, numpy as np
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, zoom
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import subprocess
txt, face, out = sys.argv[1:4]; FD = os.environ['JS_WORK'] + '/fonts'; PX = 620
r = subprocess.run(['convert', '-background', 'black', '-fill', 'white', '-font', f'{FD}/{face}.ttf', '-pointsize', str(PX), '-kerning', '10', 'label:' + txt, '-bordercolor', 'black', '-border', '30', '-depth', '8', 'gray:-'], capture_output=True).stdout
wh = subprocess.run(['convert', '-font', f'{FD}/{face}.ttf', '-pointsize', str(PX), '-kerning', '10', 'label:' + txt, '-border', '30', '-format', '%w %h', 'info:'], capture_output=True, text=True).stdout.split(); w, h = map(int, wh)
a = np.frombuffer(r, 'u1').reshape(h, w) / 255.; m = gf(a, 2.2) > .47; d = edt(m); R = 34.; q = np.clip(d / R, 0, 1); z = np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1)); z = gf(z, 3.0) * (m > 0); z = np.where(m, np.maximum(z, .0), 0)
ys, xs = np.where(m); y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3; np.savez_compressed(out, z=z[y0:y1, x0:x1].astype('f4') * R, m=m[y0:y1, x0:x1]); print(txt, w, h, m.sum())
