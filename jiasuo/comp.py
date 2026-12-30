"""把逐帧小块贴回底板，加字幕，配原声。python comp.py 宽 高 [帧,帧…]"""
import sys, os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.environ['JS_WORK']; d = W + '/anim'; T0, FPS, STL = 24.5, 60, 246; w, h = int(sys.argv[1]), int(sys.argv[2]); B = np.load(W + '/box.npy'); OW, OH = 1920, 1080
PL = [np.asarray(Image.open(f'{d}/plate{c}.png').convert('RGB'), 'f4') for c in 'AB']; F = ImageFont.truetype(W + '/fonts/sans7.ttf', 58); L = [l for l in json.load(open(W + '/d.json'))['lyrics'] if 24 < l['words'][0]['t'] < 30.3]
def frame(f):
    x0, x1, y0, y1 = B[f]; p = np.asarray(Image.open(f'{d}/{f:04d}.png').convert('RGB'), 'f4'); ph, pw = p.shape[:2]; X = int(round(x0 * w)); Y = int(round((1 - y1) * h)); X = min(X, w - pw); Y = min(Y, h - ph); im = PL[f >= STL].copy(); k = 26; r = np.arange(pw); mx = np.ones(pw) * np.clip(np.minimum((r + 1) / k if X > 0 else 1., (pw - r) / k if X + pw < w else 1.), 0, 1); r = np.arange(ph); my = np.ones(ph) * np.clip(np.minimum((r + 1) / k if Y > 0 else 1., (ph - r) / k if Y + ph < h else 1.), 0, 1); m = (mx[None] * my[:, None]); m = (m * m * (3 - 2 * m))[..., None]; im[Y:Y + ph, X:X + pw] = im[Y:Y + ph, X:X + pw] * (1 - m) + p * m; return Image.fromarray(im.clip(0, 255).astype('u1')).resize((OW, OH), Image.LANCZOS)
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
