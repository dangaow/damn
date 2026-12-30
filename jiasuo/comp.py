"""把逐帧小块贴回底板，加字幕，配原声。python comp.py 宽 高 [帧,帧…]"""
import sys, os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.environ['JS_WORK']; d = W + '/anim'; T0, FPS, HIT, STL = 24.5, 60, 205, 246; w, h = int(sys.argv[1]), int(sys.argv[2]); B = np.load(W + '/box.npy'); OW, OH = 1920, 1080
PL = [np.asarray(Image.open(f'{d}/plate{c}.png').convert('RGB'), 'f4') for c in 'AB']; F = ImageFont.truetype(W + '/fonts/sans7.ttf', 58); L = [l for l in json.load(open(W + '/d.json'))['lyrics'] if 24 < l['words'][0]['t'] < 30.3]
LAST = {}
def moved(p, q, th=30):
    """哪里真的动了：和底板差得多的像素，往外扩一圈再羽化"""
    D = np.abs(p - q).max(-1); im = Image.fromarray(np.clip(D * 4, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.6)); im = im.point(lambda v: 255 if v > th else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(23)).filter(ImageFilter.GaussianBlur(5)); return (np.asarray(im, 'f4') / 255)[..., None]
def raw(f):
    x0, x1, y0, y1 = B[f]; p = np.asarray(Image.open(f'{d}/{f:04d}.png').convert('RGB'), 'f4'); ph, pw = p.shape[:2]; X = min(int(np.float32(x0) * w), w - pw); Y = min(h - int(np.float32(y1) * h), h - ph); k = 26
    ed = lambda n, lo, hi: np.ones(n) * np.clip(np.minimum((np.arange(n) + 1) / k if lo else 1., (n - np.arange(n)) / k if hi else 1.), 0, 1); m = ed(pw, X > 0, X + pw < w)[None] * ed(ph, Y > 0, Y + ph < h)[:, None]; m = (m * m * (3 - 2 * m))[..., None]
    if f >= STL and STL not in LAST: LAST[STL] = raw(STL - 1)
    im = (LAST[STL] if f >= STL else PL[0]).copy(); c = lambda i: PL[i][Y:Y + ph, X:X + pw]; r = p
    for i in (() if f >= STL else (1, 0) if f >= HIT else (0,)): a = moved(p, c(i)); r = c(i) * (1 - a) + r * a      # 停稳的用 B，没被碰过的用 A
    if HIT <= f < HIT + 9: a = moved(p, c(0), 90); q = (f - HIT + 1) / 10; r = r * a + (c(0) * (1 - q) + r * q) * (1 - a)      # 影子慢慢带进来，不突然变暗
    im[Y:Y + ph, X:X + pw] = im[Y:Y + ph, X:X + pw] * (1 - m) + r * m; return im
def frame(f): return Image.fromarray(raw(f).clip(0, 255).astype('u1')).resize((OW, OH), Image.LANCZOS)
def sub(im, t):
    """底部小字幕：没唱到的淡一点，唱到的变实；不发光，只有一层很淡的影子"""
    t = t + .03
    for i, l in enumerate(L):
        a, e = l['words'][0]['t'] - .16, (L[i + 1]['words'][0]['t'] - .16 if i + 1 < len(L) else 99)
        if not a <= t < e: continue
        fo = min(1, (t - a) / .10); ws = l['words']; txt = l['text']; xs = []; x = 0; k = 0
        for c in txt:
            if c == ' ': x += 26; continue
            xs.append((c, x, ws[k])); x += F.getlength(c) + 5; k += 1
        ox = (OW - x) / 2; oy = OH - 128; sh = Image.new('L', (OW, 200), 0); ds = ImageDraw.Draw(sh); ov = Image.new('RGBA', (OW, 200), (255, 255, 255, 0)); do = ImageDraw.Draw(ov)
        for c, cx, wd in xs: q = max(0, min(1, (t - wd['t']) / .09)); ds.text((ox + cx, 62), c, font=F, fill=int(170 * fo)); do.text((ox + cx, 60), c, font=F, fill=(255, 255, 255, int(255 * fo * (.50 + .50 * q))))
        s2 = sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.5))); im.paste((10, 14, 30), (0, oy - 60), s2); im.paste(ov, (0, oy - 60), ov)
    return im
if __name__ == '__main__':
    if len(sys.argv) > 3:
        for f in map(int, sys.argv[3].split(',')): sub(frame(f), T0 + f / FPS).save(f'{W}/c{f}.png')
        sys.exit()
    n = len([x for x in os.listdir(d) if x[:4].isdigit()]); out = W + '/抓娃娃机_小样.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-', '-ss', str(T0), '-t', str(n / FPS), '-i', W + '/song.wav', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(sub(frame(f), T0 + f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('OK', n, out)
