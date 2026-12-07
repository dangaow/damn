"""
视觉系短片 demo —— 用纯 Python(numpy + PIL) 逐帧生成，ffmpeg 合成。
把素材包里反复出现的 5 种核心手法各做一段，全部卡在 120 BPM 的节拍上：

  S1 0-3s   HUD 追踪 + 3D 点云发光 + 节拍反色闪 + ASCII 化   (参考 --target_iris / coin.flip())
  S2 3-6s   高速剪辑海报帧：每 4 帧一切，限定色板 + 像素块 + 代码字 (参考 decon / VOLTA / shapetest)
  S3 6-9s   半调网点溶解的 UI 状态切换                         (参考 pixel waves / halftone 卡片)
  S4 9-11s  数据撕裂拼贴：假热成像 + 像素排序 + 块位移 + 终端字 (参考 Phase Shift / reality tear)
  S5 11-12s LED 点阵 loader 收尾                               (参考 8 种 Thinking / pixel-ui-code)

用法:  python3 make_demo.py out.mp4
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS, DUR = 720, 900, 30, 12
N = FPS * DUR
BEAT = 15  # 120 BPM @ 30fps -> 15 帧一拍
OUT = sys.argv[1] if len(sys.argv) > 1 else "demo.mp4"
TMP_WAV = OUT + ".wav"

# ---------- 色板：一个高饱和主色 + 纸白/墨黑 + 1-2 个点缀 ----------
IKB = (18, 32, 255)
LIME = (212, 255, 24)
PINK = (255, 46, 136)
MINT = (70, 245, 190)
PAPER = (222, 222, 218)
INK = (12, 12, 14)
WHITE = (245, 245, 245)
SCHEMES = [(IKB, WHITE, LIME), (PAPER, INK, PINK), (LIME, INK, IKB),
           (INK, WHITE, PINK), (MINT, INK, IKB), (PINK, WHITE, INK), (PAPER, IKB, LIME)]

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key in _fonts:
        return _fonts[key]
    cands = (["/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"] if bold else
             ["/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"])
    f = next((ImageFont.truetype(p, size) for p in cands if os.path.exists(p)), None) or ImageFont.load_default()
    _fonts[key] = f
    return f


def mix(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3))


# ---------- 通用后期 ----------
def bloom(img, r=10, k=1.0):
    a = np.asarray(img, np.float32)
    b = np.asarray(img.filter(ImageFilter.GaussianBlur(r)), np.float32)
    return Image.fromarray(np.clip(a + b * k, 0, 255).astype(np.uint8))


def rgb_split(img, dx):
    a = np.asarray(img).copy()
    a[..., 0] = np.roll(a[..., 0], dx, axis=1)
    a[..., 2] = np.roll(a[..., 2], -dx, axis=1)
    return Image.fromarray(a)


def grain(img, amt=8):
    a = np.asarray(img, np.int16)
    n = np.random.default_rng().integers(-amt, amt + 1, size=(H, W, 1), dtype=np.int16)
    return Image.fromarray(np.clip(a + n, 0, 255).astype(np.uint8))


def brackets(d, x0, y0, x1, y1, l=10, col=WHITE):
    for (x, y, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(x, y), (x + sx * l, y)], fill=col)
        d.line([(x, y), (x, y + sy * l)], fill=col)


def hud_label(d, px, py, tx, ty, name, col=(230, 230, 230)):
    """数据美学的核心元件：锚点方块 + 引线 + 标签框 + 坐标。"""
    d.rectangle([px - 3, py - 3, px + 3, py + 3], outline=col)
    d.line([(px, py), (tx, ty + 8)], fill=mix(col, INK, 0.4))
    f, fs = font(13), font(10)
    tw = d.textlength(name, font=f)
    d.rectangle([tx - 3, ty - 2, tx + tw + 3, ty + 15], outline=col)
    d.text((tx, ty), name, font=f, fill=col)
    d.text((tx, ty + 18), f"X0 {px:04d}  Y0 {py:04d}", font=fs, fill=mix(col, INK, 0.45))


# =====================================================================
# S1  点云圆环 + HUD
# =====================================================================
_r = np.random.default_rng(7)
M = 6000
u, v = _r.uniform(0, 2 * np.pi, M), _r.uniform(0, 2 * np.pi, M)
rr = 0.13 + _r.normal(0, 0.025, M)  # 细管 + 抖动 -> 发光环
TORUS = np.stack([(1 + rr * np.cos(v)) * np.cos(u), (1 + rr * np.cos(v)) * np.sin(u), rr * np.sin(v)], 1)
ANCHORS = [(int(np.argmin(np.abs(u - a))), n) for a, n in
           [(0.3, "NODE-0412"), (1.9, "PORT-1180"), (3.5, "KERNEL-07"), (5.1, "TRACE-3305")]]
ASCII = " .:-=+*#%@"


def rot(P, ax, ay, az):
    cx, sx, cy, sy, cz, sz = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return P @ (Rx @ Ry @ Rz).T


def s1(lf):
    t = lf / FPS
    b, ph = lf // BEAT, lf % BEAT
    pulse = 1 + 0.07 * math.exp(-ph / 3)  # 每拍一次缩放脉冲
    P = rot(TORUS * pulse, 0.75 + 0.25 * math.sin(t * 0.9), 0.35 * math.sin(t * 0.7), t * 0.9)
    z = P[:, 2] + 3.4
    xs = (W / 2 + P[:, 0] * 2.6 / z * 300).astype(int)
    ys = (H / 2 + P[:, 1] * 2.6 / z * 300).astype(int)
    wgt = np.clip(1.6 - (z - 2.6) / 1.2, 0.25, 1.0)  # 近亮远暗
    ok = (xs >= 0) & (xs < W - 1) & (ys >= 0) & (ys < H - 1)

    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    if b == 3:  # 第 4 拍整拍切成 ASCII 渲染
        cw, ch = 12, 20
        dens = np.zeros((H // ch + 1, W // cw + 1))
        np.add.at(dens, (ys[ok] // ch, xs[ok] // cw), wgt[ok])
        dens = np.clip(dens / (dens.max() * 0.55 + 1e-6), 0, 1)
        f = font(16)
        for j in range(dens.shape[0]):
            row = "".join(ASCII[int(x * (len(ASCII) - 1))] for x in dens[j])
            d.text((0, j * ch), row, font=f, fill=(215, 222, 235))
    else:
        cnv = np.zeros((H, W), np.float32)
        for oy in (0, 1):
            for ox in (0, 1):
                np.add.at(cnv, (ys[ok] + oy, xs[ok] + ox), wgt[ok] * 0.8)
        g = (np.clip(cnv, 0, 1) * 255).astype(np.uint8)
        a = np.stack([g * 0.92, g * 0.95, g], -1).astype(np.uint8)
        img = bloom(bloom(Image.fromarray(a), 4, 0.8), 22, 1.4)
        d = ImageDraw.Draw(img)

    for k, (idx, name) in enumerate(ANCHORS):
        px, py = int(xs[idx]), int(ys[idx])
        tx = px + 70 if px > W / 2 else px - 190
        hud_label(d, px, py, int(np.clip(tx, 10, W - 150)), py - 60 + k * 8, name)
    brackets(d, 120, 230, W - 120, H - 230, 14, (200, 200, 200))
    f = font(13)
    d.text((24, 22), "> scan --target ring --mode trace", font=f, fill=(190, 190, 190))
    d.text((24, 40), f"frame {lf:04d}/{N:04d}   bpm 120   beat {b + 1}", font=f, fill=(120, 120, 120))
    d.text((W - 150, H - 36), "STUDY / 01", font=f, fill=(160, 160, 160))

    if ph == 0 and b > 0:  # 拍头反色闪白
        img = ImageOps.invert(img)
    elif ph in (1, 2):
        img = rgb_split(img, 6 - 2 * ph)
    if b == 5:  # 最后一拍冷色偏
        a = np.asarray(img, np.float32) * np.array([0.55, 1.0, 1.08])
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img


# =====================================================================
# S2  高速剪辑海报帧
# =====================================================================
WORDS = ["SIGNAL", "PHASE", "DRIFT", "0x2F", "NOISE", "FIELD", "LOOP"]
CODE = ["import time", "for t in range(8):", "    phase += 0.25", "map --letters --scale 90",
        "bits = '0110 1110'", "> render frame 0047"]
CUT = 4  # 4 帧 = 0.133s / 切


def s2(lf):
    c, k = lf // CUT, lf % CUT
    rng = np.random.default_rng(500 + c)
    bg, fg, ac = SCHEMES[rng.integers(len(SCHEMES))]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    gcol = mix(bg, fg, 0.18)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=gcol)
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=gcol)
    if rng.random() < 0.6:  # 出血的大圆
        cx, cy, r = int(rng.integers(0, W)), int(rng.choice([0, H])), int(rng.integers(90, 220))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ac)
    # 渐变条
    by, bh = int(rng.integers(60, H - 120)), int(rng.integers(30, 90))
    bx, bw = int(rng.integers(-100, 300)), int(rng.integers(300, 700))
    gr = np.linspace(0, 1, bw)[None, :, None]
    bar = (np.array(ac) * (1 - gr) + np.array(mix(ac, (255, 196, 150), 0.8)) * gr) * np.ones((bh, 1, 1))
    img.paste(Image.fromarray(bar.astype(np.uint8)), (bx + k * 14, by))
    # 像素块随机游走
    s = int(rng.choice([18, 24, 32]))
    x, y = int(rng.integers(0, W // s)), int(rng.integers(0, H // s))
    for _ in range(int(rng.integers(20, 70))):
        d.rectangle([x * s, y * s, x * s + s - 2, y * s + s - 2], fill=fg)
        x += int(rng.integers(-1, 2))
        y += int(rng.integers(-1, 2))
    # 巨字（允许出画）
    word = WORDS[rng.integers(len(WORDS))]
    d.text((int(rng.integers(-60, 160)) + k * 10, int(rng.integers(80, H - 300))), word,
           font=font(int(rng.integers(120, 210)), True), fill=fg)
    # 代码注释字
    fm, y0, x0 = font(18), int(rng.integers(40, H - 200)), int(rng.integers(20, 300))
    for i in range(int(rng.integers(2, 5))):
        d.text((x0, y0 + i * 24), CODE[(c + i) % len(CODE)], font=fm, fill=ac if i == 0 else fg)
    if rng.random() < 0.3:  # 镜像对称
        a = np.asarray(img).copy()
        a[:, W // 2:] = a[:, : W // 2][:, ::-1]
        img = Image.fromarray(a)
    if k == int(rng.integers(0, CUT)):
        img = rgb_split(img, 8)
    return img


# =====================================================================
# S3  半调网点溶解
# =====================================================================
def card(state):
    img = Image.new("RGB", (W, H), (246, 246, 244))
    d = ImageDraw.Draw(img)
    d.text((110, 150), "// state transition - halftone dissolve", font=font(15), fill=(150, 150, 150))
    d.rounded_rectangle([110, 230, 610, 670], 36, fill=(234, 234, 232))
    if state == 0:
        d.text((150, 268), "DEPLOY", font=font(30, True), fill=INK)
        d.text((150, 320), "2.5.0", font=font(92, True), fill=INK)
        rows = [("changes", "12 commits"), ("checks", "24 / 24")]
        d.rounded_rectangle([150, 572, 570, 632], 30, fill=INK)
        d.text((265, 586), "Deploy 2.5.0", font=font(24, True), fill=WHITE)
    else:
        d.ellipse([152, 280, 168, 296], fill=(40, 200, 110))
        d.text((180, 268), "LIVE", font=font(30, True), fill=INK)
        d.text((150, 320), "2.5.0", font=font(92, True), fill=INK)
        rows = [("users on it", "100%"), ("rollback", "2.4.3")]
        d.rounded_rectangle([150, 572, 570, 632], 30, fill=(214, 214, 212))
        d.text((290, 586), "Open site", font=font(24, True), fill=INK)
    for i, (a, b) in enumerate(rows):
        d.text((150, 462 + i * 40), a, font=font(20), fill=(110, 110, 110))
        d.text((420, 462 + i * 40), b, font=font(20, True), fill=INK)
    return np.asarray(img, np.float32)


CARD_A, CARD_B = card(0), card(1)
CELL = 12
GX, GY = W // CELL, H // CELL
_cy, _cx = np.mgrid[0:GY, 0:GX]
ARRIVE = (_cx * CELL * 0.7 + _cy * CELL * 0.3) / (W * 0.7 + H * 0.3) + np.random.default_rng(3).uniform(-0.06, 0.06, (GY, GX))
IN_CARD = (_cx * CELL >= 100) & (_cx * CELL < 620) & (_cy * CELL >= 220) & (_cy * CELL < 680)
_yy, _xx = np.mgrid[0:H, 0:W]
DIST = np.hypot(_xx % CELL - CELL / 2 + 0.5, _yy % CELL - CELL / 2 + 0.5)
STOPS = np.array([(255, 70, 110), (255, 150, 60), (170, 90, 255), (255, 46, 136)], np.float32)


def up(a):
    return np.repeat(np.repeat(a, CELL, 0), CELL, 1)


def s3(lf):
    t = lf / 89
    e = t * t * (3 - 2 * t)
    p = e * 1.7 - 0.25
    s = (p - ARRIVE) / 0.38
    env = np.where((s > 0) & (s < 1) & IN_CARD, np.sin(np.pi * np.clip(s, 0, 1)), 0.0)
    base = np.where(up(s >= 0.5)[..., None], CARD_B, CARD_A)
    fld = (np.sin(_cx * 0.15 + t * 4) + np.sin(_cy * 0.12 - t * 3) + np.sin((_cx + _cy) * 0.08 + t * 2)) / 3
    fi = (fld * 0.5 + 0.5) * (len(STOPS) - 1)
    i0 = np.clip(fi.astype(int), 0, len(STOPS) - 2)
    col = STOPS[i0] * (1 - (fi - i0))[..., None] + STOPS[i0 + 1] * (fi - i0)[..., None]
    rad = env * CELL * 0.62 * (0.55 + 0.45 * (fld * 0.5 + 0.5))
    envp = up(env)[..., None]
    out = base * (1 - np.clip(envp * 2.2, 0, 1)) + 250 * np.clip(envp * 2.2, 0, 1)
    dot = (DIST < up(rad))[..., None]
    out = np.where(dot, np.stack([up(col[..., c]) for c in range(3)], -1), out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# =====================================================================
# S4  数据撕裂拼贴
# =====================================================================
def make_photo():
    rng = np.random.default_rng(11)
    a = np.zeros((H, W, 3), np.float32)
    hz = (H * 0.30 + 18 * np.sin(np.arange(W) * 0.013) + 9 * np.sin(np.arange(W) * 0.051)).astype(int)
    y = np.arange(H)[:, None]
    sky = np.array([40, 62, 125]) + (np.array([160, 150, 180]) - np.array([40, 62, 125])) * (y / (H * 0.32))[..., None]
    a[:] = sky
    hill = (y >= hz[None, :]) & (y < H * 0.5)
    a[hill] = np.array([18, 24, 20]) + rng.normal(0, 6, (hill.sum(), 1))
    wy = y >= H * 0.5
    warp = 3 * np.sin(_yy * 0.035 + _xx * 0.011) + 1.5 * np.sin(_xx * 0.07 - _yy * 0.02)
    streak = np.clip(np.sin(_xx * 0.02 + warp + rng.normal(0, 1.1, (H, W))) * 0.7 + 0.4, 0, 1)
    water = np.array([185, 45, 45]) * (1 - streak[..., None]) + np.array([235, 225, 225]) * streak[..., None]
    a = np.where(wy[..., None], water, a)
    return np.clip(a, 0, 255)


PHOTO = make_photo()
HEAT_LUT = np.array([(8, 8, 8), (8, 8, 8), (120, 22, 20), (196, 52, 40), (226, 186, 70), (8, 8, 8), (8, 8, 8)], np.float32)
TERM = [f"{i:02d} {w:<6} r{i % 9} {c}" for i, (w, c) in enumerate(zip(
    ["ABORT", "TRACK", "UPDATE", "SYNC", "W", "ACK", "PITCH", "DROP", "HOLD", "MAP"] * 3, "SWNPRAKTXBQ" * 3))]


def s4(lf):
    t = lf / FPS
    b, ph = lf // BEAT, lf % BEAT
    rng_b = np.random.default_rng(900 + b)
    a = PHOTO.copy()
    # 假热成像：低分辨率场 -> 色阶量化 -> 等高线 -> 网点
    hy, hx = np.mgrid[0:H // 4, 0:W // 4]
    f = (np.sin(hx * 0.12 + t * 1.3) + np.sin(hy * 0.10 - t) + np.sin((hx - hy) * 0.08 + t * 0.7)
         + 0.8 * np.sin(np.hypot(hx - 120, hy - 90) * 0.32 - t * 2.4))
    lvl = np.clip(((f + 3.8) / 7.6 * 7).astype(int), 0, 6)
    edge = (lvl != np.roll(lvl, 1, 0)) | (lvl != np.roll(lvl, 1, 1))
    heat = HEAT_LUT[lvl]
    heat[edge] = (240, 238, 120)
    heat = np.repeat(np.repeat(heat, 4, 0), 4, 1)[:H, :W]
    heat *= (0.72 + 0.28 * (((_xx % 4) < 3) & ((_yy % 4) < 3)))[..., None]
    # 阶梯形遮罩：热成像只占右侧，边缘一格一格跳
    x0 = int(W * 0.42)
    mask = np.zeros((H, W), bool)
    for bx in range(x0, W, 36):
        top = int(rng_b.integers(60, 380))
        mask[top: H - int(rng_b.integers(0, 260)), bx: bx + 36] = True
    a = np.where(mask[..., None], heat, a)
    # 像素排序竖条
    for _ in range(8):
        sx, sw = int(rng_b.integers(0, W - 30)), int(rng_b.integers(4, 28))
        y0 = int(rng_b.integers(0, H // 2))
        y1 = min(H, y0 + int(rng_b.integers(200, 520)))
        sub = a[y0:y1, sx: sx + sw]
        idx = np.argsort(sub.mean(-1), axis=0)
        a[y0:y1, sx: sx + sw] = np.take_along_axis(sub, idx[..., None], axis=0)
    # 块位移（2 帧一变 = 卡顿感；拍头加量）
    rng_f = np.random.default_rng(1200 + lf // 2)
    for _ in range(4 + (12 if ph < 3 else 0)):
        bw, bh = int(rng_f.integers(40, 300)), int(rng_f.integers(8, 60))
        x, y = int(rng_f.integers(0, W - bw)), int(rng_f.integers(0, H - bh))
        a[y: y + bh, x: x + bw] = np.roll(a[y: y + bh, x: x + bw], int(rng_f.integers(-60, 60)), axis=1)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.line([(x0 - 2, 0), (x0 - 2, H)], fill=(235, 235, 235), width=2)
    d.rectangle([int(W * 0.47), 0, W, 104], fill=(238, 236, 232))
    for i in range(6):
        d.text((int(W * 0.47) + 10, 8 + i * 15), ("├─ " if i else "") + ["tear.py", "field.glsl", "sort.py",
               "mask.png", "out/", "frame_%04d.exr" % (lf + 270)][i], font=font(11), fill=(40, 40, 40))
    fs = font(12)
    for i in range(14):
        d.text((14, 600 + i * 19), TERM[(i + lf // 3) % len(TERM)], font=fs, fill=(240, 228, 228))
    for i, line in enumerate(["def tear(frame):", "  m = mask(frame)", "  s = sort(px, key=luma)", "  return shift(s, 60)"]):
        d.text((x0 + 16, H - 100 + i * 19), line, font=fs, fill=(225, 225, 225))
    if ph < 2:
        img = rgb_split(img, 10)
    return img


# =====================================================================
# S5  LED 点阵 loader
# =====================================================================
_glyph = Image.new("L", (80, 14))
ImageDraw.Draw(_glyph).text((0, 0), "THINKING", font=font(12, True), fill=255)
GLYPH = np.asarray(_glyph) > 110
GLYPH = GLYPH[:, : np.where(GLYPH.any(0))[0].max() + 1]


def s5(lf):
    img = Image.new("RGB", (W, H), (14, 14, 16))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([60, 380, 660, 520], 70, fill=(6, 6, 8), outline=(32, 32, 36))
    ang = lf * 0.45
    for i in range(7):
        for j in range(7):
            x, y = 150 + (i - 3) * 11, 450 + (j - 3) * 11
            r = math.hypot(i - 3, j - 3)
            da = abs((math.atan2(j - 3, i - 3) - ang + math.pi) % (2 * math.pi) - math.pi)
            lit = max(0.0, 1 - abs(r - 2.6) / 0.9) * max(0.0, 1 - da / 1.6)
            d.ellipse([x - 3.4, y - 3.4, x + 3.4, y + 3.4], fill=mix((45, 30, 20), (255, 150, 40), lit))
    sp = 5.2
    sweep = (lf / 29 * 1.6 - 0.3) * GLYPH.shape[1]
    for j in range(GLYPH.shape[0]):
        for i in range(GLYPH.shape[1]):
            x, y = 222 + i * sp, 414 + j * sp
            if GLYPH[j, i]:
                k = 0.5 + 0.5 * math.exp(-((i - sweep) / 7) ** 2)
                c = mix((34, 30, 28), (255, 236, 210), k)
            else:
                c = (30, 27, 26)
            d.ellipse([x - 1.9, y - 1.9, x + 1.9, y + 1.9], fill=c)
    d.text((60, H - 60), "visual study - demo 01", font=font(14), fill=(110, 110, 110))
    img = bloom(img, 6, 0.9)
    if lf > 21:  # 收尾淡出
        img = Image.fromarray((np.asarray(img, np.float32) * (1 - (lf - 21) / 8)).astype(np.uint8))
    return img


def frame(f):
    if f < 90:
        img = s1(f)
    elif f < 180:
        img = s2(f - 90)
    elif f < 270:
        img = s3(f - 180)
    elif f < 330:
        img = s4(f - 270)
    else:
        img = s5(f - 330)
    return grain(img, 7)


# =====================================================================
# 音频：同一个 120BPM 网格，画面切点 = 声音瞬态
# =====================================================================
def make_audio(path):
    SR = 44100
    out = np.zeros(SR * DUR)
    rng = np.random.default_rng(5)

    def add(sig, t0, g=1.0):
        i = int(t0 * SR)
        n = min(len(sig), len(out) - i)
        if n > 0:
            out[i: i + n] += sig[:n] * g

    tk = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * np.cumsum(45 + 95 * np.exp(-tk * 28)) / SR) * np.exp(-tk * 9)
    th = np.arange(int(0.05 * SR)) / SR
    hat = np.diff(rng.normal(0, 1, len(th) + 1)) * np.exp(-th * 90) * 0.35
    tc = np.arange(int(0.006 * SR)) / SR
    click = rng.normal(0, 1, len(tc)) * np.exp(-tc * 600) * 0.6
    tb = np.arange(int(0.08 * SR)) / SR
    beep = np.sin(2 * np.pi * 880 * tb) * np.exp(-tb * 35) * 0.3
    for bt in np.arange(0, 3, 0.5):
        add(kick, bt)
        add(hat, bt + 0.25)
    for bt in np.arange(3, 6, 0.5):
        add(kick, bt)
    for st in np.arange(3, 6, 0.125):
        add(hat, st, 0.7)
    for ct in np.arange(3, 6, CUT / FPS):
        add(click, ct)
    tp = np.arange(3 * SR) / SR
    pad = sum(np.sin(2 * np.pi * fr * tp + 0.3 * np.sin(2 * np.pi * 0.5 * tp)) for fr in (220, 261.63, 329.63, 392))
    add(pad * np.sin(np.pi * tp / 3) ** 2 * 0.09, 6)
    for bt in (6, 8):
        add(kick, bt, 0.6)
    for bt in np.arange(9, 11, 0.5):
        add(kick, bt)
        add(np.round(rng.normal(0, 1, int(0.07 * SR)) * 3) / 3 * 0.18, bt)
    for bt in np.arange(11, 11.9, 0.25):
        add(beep, bt)
    out = out / (np.abs(out).max() + 1e-9) * 0.9
    pcm = (np.repeat(out[:, None], 2, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    make_audio(TMP_WAV)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", TMP_WAV, "-c:v", "libx264", "-pix_fmt", "yuv420p",
                           "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT],
                          stdin=subprocess.PIPE)
    for f in range(N):
        ff.stdin.write(frame(f).tobytes())
        if f % 60 == 0:
            print(f"frame {f}/{N}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(TMP_WAV)
    print("done ->", OUT)
