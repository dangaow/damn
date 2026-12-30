"""光影图 → 黑墨覆盖率，字图 → 专色。python prep.py 目录 名字:亮:暗:伽马 …"""
import sys, numpy as np
from PIL import Image, ImageFilter
d = sys.argv[1]
for a in sys.argv[2:]:
    n, lo, hi, g = a.split(':'); lo, hi, g = float(lo), float(hi), float(g); b = Image.open(f'{d}/{n}_b.png').convert('RGBA'); L = np.asarray(b.convert('L'), 'f4') / 255; al = np.asarray(b.split()[3], 'f4') / 255; t = np.asarray(Image.open(f'{d}/{n}_t.png').convert('RGBA'), 'f4') / 255; c = np.clip((t[..., 0] * t[..., 3] - .25) * 2, 0, 1)
    k = np.clip((hi - L) / (hi - lo), 0, 1) ** g * al; k = np.where(L < lo * 1.02, al, k); k = k * (1 - c * .45 * (k < .93)); f = lambda x, m: Image.fromarray((np.clip(x, 0, 1) * 255).astype('u1')).resize((1920, 1080), Image.LANCZOS).save(f'{d}/{n}_{m}.png'); f(k, 'k'); f(c, 'c'); print(n, '亮度', np.percentile(L[al > .5], [2, 25, 50, 75, 98]).round(2))
