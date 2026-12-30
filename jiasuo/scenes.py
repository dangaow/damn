"""python scenes.py 场景名 [宽 高 采样]  → $JS_WORK/st/场景名.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
PI = math.pi

def cuff(mat, mw, text=None, gap=0., R=.055, h=.036):
    """铐：两半圆、铰链、锁盒、链环。gap = 张开的角度"""
    root = link(bpy.data.objects.new('cuff', None)); root.matrix_world = mw; ob = []
    A = ring_band(R, h, .008, PI * 1.02, PI * 1.985, text or mat); B = ring_band(R, h, .008, PI * .015, PI * .98, mat)
    piv = Vector((R, 0, 0)); B.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(-gap, 4, 'Z') @ Matrix.Translation(-piv); ob += [A, B]
    ob.append(tube([(R + .004, 0, -h / 2 - .004), (R + .004, 0, h / 2 + .004)], .0065, mat)); 
    for z in (-h / 2 - .004, h / 2 + .004): ob.append(box((.017, .017, .004), (R + .004, 0, z), mat, .0015))
    ob.append(box((.030, .026, h * .92), (-R - .008, -.010, 0), mat, .003)); ob.append(box((.006, .002, .010), (-R - .010, -.0238, -.002), emit((0, 0, 0), 0)))
    ob.append(tube([(-R - .020 - .012 * math.sin(a), -.010, .012 * math.cos(a)) for a in [i * PI / 14 for i in range(15)]], .0042, mat))
    for o in ob: o.parent = root
    return root

def s_cuff():
    reset((.020, .026, .034), .45); t = text_img('cuff', ['困住我的手'], (4096, 410), 300, 'serif9', gap=46, blur=2)
    im = Image.open(t); q = Image.new('L', im.size, 0); q.paste(im, (int(4096 * (.5 - .5)), 0)); q.save(t)
    ir = iron(.22, 1.05); et = iron(.22, 1.05, 'et', t, .0016)
    mw = Matrix.Translation((0, 0, .30)) @ Matrix.Rotation(.10, 4, 'Y') @ Matrix.Rotation(-.30, 4, 'X') @ Matrix.Rotation(.05, 4, 'Z'); cuff(ir, mw, et)
    a = mw @ Vector((-.086, -.010, 0)); lk = link_mesh(.050, .034, .0056, ir); chain(catenary(a, (-.62, .42, .02), .012), lk, .050, .0056, .15)
    grid(6, 4, 2, 2, lambda x, y: (x, y + 1.2, 0), concrete(.20, wet=.7)); box((8, .1, 3), (0, 2.6, 1.5), concrete(.22, name='w'))
    area((-.55, -.10, .75), (0, 0, .30), .10, .9, 7, (1, .80, .58)); area((.60, .55, .50), (0, 0, .30), .05, .8, 9, (.62, .80, 1.)); area((.05, -.75, .16), (0, 0, .28), .5, .10, .9, (.8, .9, 1))
    box((.05, .02, 2.1), (.85, 2.5, 1.05), emit((1, .62, .30), 26)); cam((.03, -.62, .335), (-.045, 0, .292), 78, 2.4, (0, -.05, .30)); return dict(exposure=.35)

def door(x, y, w, h, mat, frame, open_=0., th=.045):
    box((.07, .20, h + .07), (x - w / 2 - .035, y, (h + .07) / 2), frame, .006); box((.07, .20, h + .07), (x + w / 2 + .035, y, (h + .07) / 2), frame, .006); box((w + .14, .20, .07), (x, y, h + .035), frame, .006)
    e = link(bpy.data.objects.new('d', None)); e.location = (x - w / 2, y, 0); L = [box((w - .012, th, h - .012), (w / 2, 0, h / 2), mat, .004)]
    for zc, hh in ((h * .27, h * .36), (h * .73, h * .36)):
        for q in (-1, 1): L.append(box((w * .68, .012, hh), (w / 2, q * (th / 2 + .001), zc), mat, .005))
    L.append(tube([(w - .07, -.03, h * .47), (w - .07, -.075, h * .47), (w - .17, -.075, h * .47)], .009, iron(.05, 1.3, 'kn')))
    for o in L: o.parent = e
    e.rotation_euler = (0, 0, open_); return e
def wall_y(y, x0, x1, H, holes, mat, th=.2):
    """平行 X 的墙，holes = [(x, 宽, 高)] 从地面开的门洞"""
    xs = x0
    for x, w, h in sorted(holes): box((x - w / 2 - xs, th, H), ((xs + x - w / 2) / 2, y, H / 2), mat); box((w, th, H - h), (x, y, (H + h) / 2), mat); xs = x + w / 2
    box((x1 - xs, th, H), ((xs + x1) / 2, y, H / 2), mat)

def s_room():
    reset((.020, .028, .040), .30); H = 2.9; wl = concrete(.42, (1, .97, .92)); fl = wood((.13, .075, .045), .38); X = 2.5; Y = 5.4
    grid(5, 9, 2, 2, lambda x, y: (x, y + 1.3, 0), fl); box((5, 9, .1), (0, 1.3, H + .05), wl); box((.1, 9, H), (-X - .05, 1.3, H / 2), wl); box((.1, 9, H), (X + .05, 1.3, H / 2), wl); wall_y(Y, -X, X, H, [(-.75, .92, 2.08)], wl)
    pd = paint((.20, .19, .17), .42); door(-.75, Y, .92, 2.08, pd, pd, -.10); box((3, .05, 3), (-.75, Y + 1.6, 1.5), emit((1, .60, .28), 14)); area((-.75, Y + 1.2, 1.1), (-.75, 0, .6), .9, 2, 210, (1, .62, .32))
    ir = iron(.40); lk = link_mesh(.115, .076, .0125, ir); a = Vector((.95, 2.0, .05)); b = Vector((-.30, 3.55, 1.28)); mw = Matrix.Translation(b) @ (b - a).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Scale(1.45, 4); cuff(ir, mw); chain(catenary(a, mw @ Vector((-.088, -.010, 0)), .025), lk, .115, .0125, .1)
    box((.24, .24, .018), (.95, 2.0, .009), ir, .004); tube([(.95 + .045 * math.cos(q), 2.0, .045 + .045 * math.sin(q)) for q in [i * PI / 12 for i in range(13)]], .012, ir)
    for q in (-1, 1):
        for w in (-1, 1): tube([(.95 + q * .085, 2 + w * .085, .015), (.95 + q * .085, 2 + w * .085, .030)], .014, ir)
    g = text_img('g_room', ['我的房间', '早已经关门'], (1400, 900), 215, 'serif9', gap=34, lead=1.45, blur=1); sp = (-2.25, -.2, 2.35); tg = Vector((2.35, 4.55, 1.52)); spot(sp, tg, 2600, 36, .15, .0045, (.72, .86, 1.)); d = (tg - Vector(sp)).normalized(); gobo(g, Vector(sp) + d * .62, tg, -.46, .296)
    area((-2.2, 1.2, 2.6), (.6, 3.2, .4), 1.2, .5, 16, (.55, .72, 1.)); area((0, -2.6, 2.7), (.2, 3, .8), 2.4, .3, 14, (.6, .75, 1.)); cam((.35, -1.05, 1.28), (.30, 5.4, 1.22), 25); return dict(exposure=1.05)

def s_nest():
    reset((0, 0, 0), 0); H = 2.75; N = 8; D = 2.3; wl = paint((.50, .52, .50), .55, .30); fl = wood((.10, .062, .042), .34); L = N * D + 3
    grid(3.6, L, 2, 2, lambda x, y: (x, y + L / 2 - 3, 0), fl); box((3.6, L, .1), (0, L / 2 - 3, H + .05), wl)
    for s in (-1, 1): box((.1, L, H), (s * 1.85, L / 2 - 3, H / 2), wl)
    fr = paint((.16, .15, .14), .4); s = '又坠入另一个梦'; ir = iron(.35)
    for i in range(N):
        y = i * D; wall_y(y, -1.8, 1.8, H, [(0, .96, 1.98)], wl, .12)
        for q in (-1, 1): box((.06, .18, 2.01), (q * .51, y, 1.0), fr, .005)
        box((1.08, .18, .06), (0, y, 2.01), fr, .005); k = i / N; col = (1, .60 + .10 * k, .30 + .55 * k); on = 1. if i < 7 else 0
        if i < 7: text3d(s[i], 'serif9', .33, emit((1, .84, .62) if i < 5 else (.72, .86, 1), 2.6), (0, y, 1.80), ext=.012, bevel=.001)
        if i < 7: area((0, y + D / 2 - .1, H - .03), (0, y + D / 2 - .1, 0), .10, .9, (46, 34, 30, 26, 24, 22, 20)[i], col, vis=True); box((.16, 1.0, .03), (0, y + D / 2 - .1, H - .012), fr)
        # 每间房里同一把椅子
        if i < 7:
            cx, cy = (-.78, y + 1.25); wd = wood((.20, .10, .05), .4, name='ch')
            box((.40, .40, .03), (cx, cy, .45), wd, .006)
            for a in (-1, 1):
                for b in (-1, 1): box((.035, .035, .45 if b < 0 else .92), (cx + a * .175, cy + b * .175, .225 if b < 0 else .46), wd, .004)
            for z in (.88, .72): box((.36, .018, .07), (cx, cy + .175, z), wd, .005)
    area((-1.2, -2.2, 2.6), (.3, 0, .8), .5, .3, 5, (.55, .70, 1.)); lk = link_mesh(.115, .076, .0125, ir); r = random.Random(4); chain([(.34 + .10 * math.sin(y * 1.9) + .05 * math.sin(y * 4.1), y, .020) for y in [-2.8 + .06 * i for i in range(int((L - 1) / .06))]], lk, .115, .0125, .5)
    cam((0, -1.95, 1.18), (0, 5, 1.22), 24); return dict(exposure=.35)

def s_pencil():
    reset((.03, .035, .045), .5); wd = wood((.15, .085, .045), .34, 5); grid(3, 3, 2, 2, lambda x, y: (x, y, 0), wd); rn = random.Random(7); r_ = .0037
    def pen(x, y, ang, L, col, tip, z=r_ * .87, txt=None):
        e = link(bpy.data.objects.new('p', None)); e.location = (x, y, z); e.rotation_euler = (0, 0, ang); lac = paint(col, .22, .06, 'lac'); raw = paint((.62, .40, .22), .75, .35, 'raw'); gr = M('g'); gr.bsdf((.03, .03, .033), .35, .4)
        def prism(x0, x1, r0, r1, mat, n=6, jag=0):
            v = [(x0, r0 * math.cos(q * 2 * PI / n + PI / 6), r0 * math.sin(q * 2 * PI / n + PI / 6)) for q in range(n)] + [(x1 + rn.uniform(-jag, jag), r1 * math.cos(q * 2 * PI / n + PI / 6), r1 * math.sin(q * 2 * PI / n + PI / 6)) for q in range(n)]; f = [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
            me = bpy.data.meshes.new('pr'); me.from_pydata(v, [], f); me.materials.append(mat); o = link(bpy.data.objects.new('pr', me)); o.parent = e
        prism(0, L, r_, r_, lac)
        if tip == 'sharp': prism(L, L + .017, r_ * .98, .0011, raw, 24); prism(L + .017, L + .0225, .0011, .0002, gr.m, 16)
        else:
            for k in range(26): a = rn.uniform(0, 2 * PI); q = rn.uniform(0, .75) * r_; g = rn.uniform(.002, .011); box((g, .0007, .0007), (L + g / 2 - .001, q * math.cos(a), q * math.sin(a)), raw, 0, (0, rn.uniform(-.14, .14), rn.uniform(-.14, .14))).parent = e
            prism(L - .001, L + .0035, .0011, .0010, gr.m, 12, .001)
        prism(-.004, 0, r_ * 1.02, r_ * 1.02, paint((.55, .42, .18), .25, 0, 'cap'), 24)
        if txt: t = text3d(txt, 'serif9', .0040, emit((1., .74, .30), .55, 'foil'), (L * .70, -r_ * .435, r_ * .755), (math.radians(60), 0, 0), .00004, 0); t.parent = e
    G, Rr, Y = (.012, .060, .038), (.22, .018, .016), (.50, .27, .02)
    pen(-.105, -.012, .10, .092, G, 'broken', txt='断了又断'); pen(.128, .010, PI + .22, .096, G, 'broken'); rows = [(-.13, .052, -.12, .10, Rr, 'broken'), (.02, .060, .18, .11, G, 'sharp'), (-.09, .098, .30, .07, Y, 'broken'), (.10, .115, 2.6, .12, G, 'broken'), (-.19, .150, .05, .15, Rr, 'sharp'), (.03, .165, -.2, .09, Y, 'broken'), (.12, .060, .9, .06, Rr, 'broken'), (-.04, -.062, .02, .05, Y, 'broken')]
    for q in rows: pen(*q)
    for k in range(260): a = rn.uniform(0, 6.3); d = abs(rn.gauss(0, .045)); box((rn.uniform(.0006, .006), .0006, .0004), (.01 + d * math.cos(a) * 1.5, .002 + d * math.sin(a), .0004), bpy.data.materials['raw'], 0, (0, 0, rn.uniform(0, 6)))
    ir = iron(.2); lk = link_mesh(.030, .020, .0033, ir); chain([(-.30 + .01 * i, .215 + .012 * math.sin(i * .32), .0036) for i in range(62)], lk, .030, .0033, .4)
    area((-.32, .30, .34), (0, .02, 0), .10, .10, 3.2, (1, .74, .46)); area((.5, -.1, .4), (0, 0, 0), .5, .3, .9, (.5, .68, 1)); cam((.015, -.215, .130), (.004, .018, .0), 62, 5.6, (0, -.004, .003)); return dict(exposure=.30)

def s_clinic():
    reset((.75, .86, .95), .10); H = 2.8; wp = paint((.74, .78, .78), .42, .10); X = 2.6; Y = 4.6
    m = M('lino'); c = m.co(); sp = m.noise(c, 180, 2); m.bsdf(m.ramp(sp, [(.35, (.34, .40, .39)), (.65, (.50, .56, .55))]), .16, 0, m.bump(m.noise(c, 3, 3), .05, .004)); grid(5.2, 8, 2, 2, lambda x, y: (x, y + .8, 0), m.m)
    # 天花板上有一滩积水：重力反了
    w = M('wet'); c = w.co(); a = w.noise(c, 1.25, 4, .5); k = w.ramp(a, [(.53, (0, 0, 0)), (.545, (1, 1, 1))]); r = w.math('SUBTRACT', .55, w.math('MULTIPLY', k, .53)); mx = w.ramp(a, [(.53, (.74, .78, .78)), (.545, (.30, .38, .40))]); w.bsdf(mx, r, 0, w.bump(k, .6, .02)); grid(5.2, 8, 2, 2, lambda x, y: (x, y + .8, H), w.m)
    for s in (-1, 1): box((.1, 8, H), (s * (X + .05), .8, H / 2), wp)
    box((5.2, .1, H), (0, Y + .05, H / 2), wp); gn = paint((.16, .36, .33), .35, .12, 'gn')
    for s in (-1, 1): box((.012, 8, 1.15), (s * (X - .006), .8, .575), gn)
    box((5.2, .012, 1.15), (0, Y - .006, .575), gn)
    t = text_img('clinic', ['医生说', '你没事'], (1500, 1000), 330, 'sans7', fg=18, bg=255, gap=50, lead=1.25); lb = M('lb'); ti = lb.n('ShaderNodeTexImage'); ti.image = bpy.data.images.load(t); lb.l(lb.co('UV'), ti.inputs[0]); e = lb.n('ShaderNodeEmission'); lb.l(ti.outputs[0], e.inputs[0]); e.inputs[1].default_value = 3.6; lb.l(e.outputs[0], lb.o.inputs[0])
    me = bpy.data.meshes.new('lb'); me.from_pydata([(-.66, 0, -.44), (.66, 0, -.44), (.66, 0, .44), (-.66, 0, .44)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]; me.materials.append(lb.m); o = link(bpy.data.objects.new('lb', me)); o.location = (.55, Y - .075, 1.72); mt = M('al'); mt.bsdf((.55, .57, .58), .28, 1.); box((1.42, .06, .97), (.55, Y - .038, 1.72), mt.m, .008)
    for y in (-.6, 1.6, 3.6): area((0, y, H - .06), (0, y, 0), .30, 1.25, 52, (.88, .97, 1.), vis=True); box((.40, 1.35, .04), (0, y, H - .02), mt.m, .005)
    # 病床、输液架
    sh = paint((.80, .83, .84), .85, .06, 'sheet'); box((.95, 2.0, .16), (-1.75, 3.35, .62), sh, .05); box((.6, .38, .13), (-1.75, 4.15, .76), sh, .05)
    for x in (-2.18, -1.32): tube([(x, 2.36, .08), (x, 2.36, .92), (x, 2.36, .92)], .016, mt.m); tube([(x, 4.32, .08), (x, 4.32, 1.05)], .016, mt.m); tube([(x, 2.36, .46), (x, 4.32, .46)], .016, mt.m)
    tube([(-2.18, 2.36, .92), (-1.32, 2.36, .92)], .016, mt.m); tube([(-.92, 3.0, .03), (-.92, 3.0, 2.12)], .011, mt.m); tube([(-1.04, 3.0, 2.12), (-.80, 3.0, 2.12)], .007, mt.m)
    for q in range(5): a = q * 2 * PI / 5; tube([(-.92, 3.0, .07), (-.92 + .27 * math.cos(a), 3 + .27 * math.sin(a), .04)], .012, mt.m)
    g = M('glass'); g.bsdf((.92, .97, .98), .04, 0, None, Transmission_Weight=1., IOR=1.33); bag = M('bag'); bag.bsdf((.85, .93, .95), .12, 0, None, Transmission_Weight=.85, IOR=1.15); box((.13, .045, .20), (-.81, 3.0, 1.98), bag.m, .02); tube(catenary((-.81, 3, 1.88), (-1.35, 3.2, .74), .25, 40), .0035, bag.m)
    # 倒着落的水滴
    rn = random.Random(3); me = bpy.data.meshes.new('dr'); bm = __import__('bmesh').new(); __import__('bmesh').ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1); bm.to_mesh(me); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(g.m)
    for k in range(230):
        x, y, z = rn.uniform(-2.3, 2.3), rn.uniform(.35, 4.3), rn.uniform(.02, 2.75); s = rn.uniform(.0045, .011) * (1 + .15 * y); v = .7 + z * .9; o = link(bpy.data.objects.new('dr', me)); o.location = (x, y, z); o.scale = (s, s, s * (1 + v * 1.1))
    ir = iron(.12, 1.3); lk = link_mesh(.100, .066, .0105, ir); a = Vector((2.55, 2.6, .72)); b = Vector((.62, 2.45, 1.10)); mw = Matrix.Translation(b) @ (b - a).to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Scale(1.35, 4); cuff(ir, mw); chain(catenary(a, mw @ Vector((-.088, -.010, 0)), .05), lk, .100, .0105, .1); box((.02, .16, .16), (2.58, 2.6, .72), ir, .004)
    cam((.10, -1.35, 1.36), (.05, 4.6, 1.36), 25); return dict(exposure=-.55, look='AgX - Base Contrast')

def fbm3(np, shape, base, octv, seed):
    """周期值噪声叠加，用来啃云的边"""
    rg = np.random.default_rng(seed); out = np.zeros(shape, 'f4'); amp = 1.; tot = 0
    for o in range(octv):
        n = base * 2 ** o; g = rg.random((n, n, n), 'f4'); ax = [np.linspace(0, n * q / max(shape), q, endpoint=False) for q in shape]; i0 = [a.astype(int) % n for a in ax]; i1 = [(a.astype(int) + 1) % n for a in ax]; f = [a % 1 for a in ax]; f = [(a * a * (3 - 2 * a)).astype('f4') for a in f]; F = [f[0][:, None, None], f[1][None, :, None], f[2][None, None, :]]
        G = lambda a, b, c: g[np.ix_(a, b, c)]
        x0 = G(i0[0], i0[1], i0[2]) * (1 - F[0]) + G(i1[0], i0[1], i0[2]) * F[0]; x1 = G(i0[0], i1[1], i0[2]) * (1 - F[0]) + G(i1[0], i1[1], i0[2]) * F[0]; y0 = x0 * (1 - F[1]) + x1 * F[1]
        x0 = G(i0[0], i0[1], i1[2]) * (1 - F[0]) + G(i1[0], i0[1], i1[2]) * F[0]; x1 = G(i0[0], i1[1], i1[2]) * (1 - F[0]) + G(i1[0], i1[1], i1[2]) * F[0]; y1 = x0 * (1 - F[1]) + x1 * F[1]
        out += amp * (y0 * (1 - F[2]) + y1 * F[2]); tot += amp; amp *= .55
    return out / tot
def cumulus(path, seed=5, shape=(260, 130, 190)):
    """一座积云：大球上长小球，再用噪声啃边，横切成片拼在一张图里"""
    import numpy as np
    rn = random.Random(seed); X, Y, Z = shape; B = [(.50, .5, .20, .20), (.30, .5, .15, .15), (.70, .5, .16, .16), (.52, .5, .42, .17), (.44, .48, .60, .125), (.57, .52, .66, .105), (.16, .5, .09, .09), (.86, .5, .09, .10)]; S_ = []
    for x, y, z, q in B:
        S_.append((x, y, z, q))
        for _ in range(34):
            a, b = rn.uniform(0, 2 * PI), rn.uniform(-.35, 1); c = math.sqrt(1 - min(1, b * b)); k = q * rn.uniform(.25, .52); d = q * .92; S_.append((x + d * c * math.cos(a), y + d * c * math.sin(a), z + d * b, k))
    sd = np.full(shape, 9., 'f4')
    for x, y, z, q in S_:
        cx, cy, cz, R = x * X, y * Y, z * X, q * X; lo = [max(0, int(c - R - 9)) for c in (cx, cy, cz)]; hi = [min(n, int(c + R + 10)) for c, n in zip((cx, cy, cz), shape)]
        if any(a >= b for a, b in zip(lo, hi)): continue
        g = np.ogrid[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]; d = np.sqrt((g[0] - cx) ** 2 + (g[1] - cy) ** 2 + (g[2] - cz) ** 2) - R; w = sd[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]; np.minimum(w, d, out=w)
    n = fbm3(np, shape, 14, 4, seed); den = np.clip((-sd + (n - .52) * 26) / 5., 0, 1); z = np.arange(Z)[None, None, :] / X; den *= np.clip((z - .035 - (n - .5) * .05) / .03, 0, 1); den[den < .02] = 0
    C = 14; R_ = -(-Z // C); at = np.zeros((R_ * Y, C * X), 'f4')
    for k in range(Z): i, j = k % C, k // C; at[j * Y:(j + 1) * Y, i * X:(i + 1) * X] = den[:, :, k].T
    Image.fromarray((at * 255).astype('u1')).save(path)      # 第 0 行 = y 0
def slices(m, path, shape=(260, 130, 190), C=14):
    X, Y, Z = shape; R_ = -(-Z // C); sp = m.n('ShaderNodeSeparateXYZ'); m.l(m.co('Generated'), sp.inputs[0]); x, y, z = sp.outputs; cl = lambda v, n: m.math('MINIMUM', m.math('MAXIMUM', v, .5 / n), 1 - .5 / n); x, y = cl(x, X), cl(y, Y)
    kz = m.math('MAXIMUM', m.math('SUBTRACT', m.math('MULTIPLY', z, Z), .5), 0.); k = m.math('FLOOR', kz); f = m.math('SUBTRACT', kz, k); img = bpy.data.images.load(path); img.colorspace_settings.name = 'Non-Color'; o = []
    for d in (0, 1):
        q = m.math('MINIMUM', m.math('ADD', k, float(d)), Z - 1.); row = m.math('FLOOR', m.math('DIVIDE', m.math('ADD', q, .01), C)); col = m.math('SUBTRACT', q, m.math('MULTIPLY', row, C)); u = m.math('DIVIDE', m.math('ADD', col, x), C); v = m.math('SUBTRACT', 1., m.math('DIVIDE', m.math('ADD', row, y), R_)); cb = m.n('ShaderNodeCombineXYZ'); m.l(u, cb.inputs[0]); m.l(v, cb.inputs[1]); t = m.n('ShaderNodeTexImage', extension='EXTEND'); t.image = img; m.l(cb.outputs[0], t.inputs[0]); o.append(t.outputs[0])
    return m.math('ADD', m.math('MULTIPLY', o[0], m.math('SUBTRACT', 1., f)), m.math('MULTIPLY', o[1], f))

def chair(cx, cy, cz, wd, ang=0, sc=1., tilt=0):
    e = link(bpy.data.objects.new('ch', None)); L = [box((.42, .42, .028), (0, 0, .45), wd, .006)]
    for a in (-1, 1):
        for b in (-1, 1): L.append(box((.034, .034, .45 if b < 0 else .94), (a * .185, b * .185, .225 if b < 0 else .47), wd, .004))
    for z in (.90, .76, .62): L.append(box((.37, .016, .055), (0, .185, z), wd, .005))
    for a in (-1, 1): L.append(box((.02, .36, .02), (a * .185, 0, .2), wd))
    for o in L: o.parent = e
    e.location = (cx, cy, cz); e.rotation_euler = (tilt, 0, ang); e.scale = (sc,) * 3; return e

def s_cloud():
    s = reset(); nt = s.world.node_tree; bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[2], rp.inputs[0]); nt.links.new(rp.outputs[0], bg.inputs[0]); e = rp.color_ramp.elements
    for x in (.5, .5, .5): e.new(x)
    for q, (p, c) in zip(e, [(0, (.30, .13, .055)), (.035, (.42, .19, .085)), (.13, (.12, .10, .115)), (.33, (.030, .048, .085)), (1, (.006, .012, .030))]): q.position = p; q.color = (*c, 1)
    bg.inputs[1].default_value = .85; f = W + '/cloud.png'
    if not os.path.exists(f): cumulus(f)
    SC = 150; m = M('cl'); pv = m.n('ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (.99, .985, .98, 1); pv.inputs['Anisotropy'].default_value = .25; m.l(m.math('MULTIPLY', slices(m, f), .55), pv.inputs['Density']); m.l(pv.outputs[0], m.o.inputs['Volume']); box((SC, SC * .5, SC * 190 / 260), (6, 165 + SC * .25, -3 + SC * 95 / 260), m.m); s.cycles.volume_biased = True; s.cycles.volume_step_rate = .35
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = 9; l.angle = .02; l.color = (1, .60, .34); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = (Vector((.62, .60, -.16))).to_track_quat('-Z', 'Y').to_euler()
    m = M('wtr'); c = m.co(); n = m.bump(m.noise(m.scale(c, (.35, 1., 1)), 3.2, 4, .5), .05, .05); n = m.bump(m.noise(m.scale(c, (.3, 1., 1)), .5, 3, .5), .06, .12, n); m.bsdf((.004, .007, .010), .015, 0, n, IOR=1.33); grid(1200, 1200, 2, 2, lambda x, y: (x, y + 500, 0), m.m)
    wd = wood((.07, .036, .02), .45, 9); chair(-1.25, 4.6, -.10, wd, PI / 2 + .18); chair(1.62, 5.6, -.16, wd, -PI / 2 - .30, 1, .07)
    ir = iron(.35); lk = link_mesh(.085, .056, .0092, ir); chain(catenary((-1.02, 4.62, .36), (-.35, 4.8, -.03), .16, 60), lk, .085, .0092, .2); chain(catenary((.75, 5.35, -.03), (1.40, 5.6, .30), .13, 60), lk, .085, .0092, .2, 3)
    # 字只在水里：正立的字放在水面上，镜头看不见它，只看见倒影
    t = text3d('没想过放手', 'serif5', .82, emit((1, .90, .78), 1.5), (.10, 9.5, 1.02), (PI / 2, 0, 0), .002, 0); t.scale = (1, -1, 1); t.data.space_character = 1.35; t.visible_camera = False; t.visible_diffuse = False
    cam((0, -1.6, 1.30), (0, 9, 1.72), 27); return dict(exposure=.45, volb=6)

def s_eye():
    import numpy as np; reset((.004, .008, .016), .4); n = 1400; yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; r = np.hypot(xx, yy); a = np.arctan2(yy, xx); rg = np.random.default_rng(2); hgt = np.zeros_like(r)
    for k in range(5):
        N = 90 * 2 ** k; t = rg.random((9, N)); u = (a / (2 * np.pi) % 1) * N; v = np.clip(r, 0, .999) * 8; i, j = u.astype(int) % N, v.astype(int); fu, fv = u % 1, v % 1; fu = fu * fu * (3 - 2 * fu); g = lambda jj, ii: t[np.clip(jj, 0, 8), ii % N]; hgt += (.62 ** k) * ((g(j, i) * (1 - fu) + g(j, i + 1) * fu) * (1 - fv) + (g(j + 1, i) * (1 - fu) + g(j + 1, i + 1) * fu) * fv)
    hgt = (hgt - hgt.min()) / np.ptp(hgt); P = .30; q = np.clip((r - P) / (1 - P), 0, 1); st = [(0, (.95, .98, 1.)), (.16, (.62, .90, 1.)), (.42, (.05, .42, .88)), (.74, (.10, .07, .50)), (.93, (.03, .01, .11)), (1, (.004, .003, .012))]; col = np.stack([np.interp(q, [s_[0] for s_ in st], [s_[1][c] for s_ in st]) for c in range(3)], -1); col *= (.18 + 1.5 * hgt ** 2.3)[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype('u1')); im.save(W + '/iris.png'); h = hgt * .055 * np.clip(q * 9, 0, 1) * np.clip((1 - q) * 6, 0, 1)
    NR, NA = 90, 1100; v = []; uv = []; f = []
    for i in range(NR + 1):
        R = P * .985 + (1.02 - P * .985) * i / NR; qq = (R - P) / (1 - P)
        for j in range(NA): A = 2 * PI * j / NA; x, y = R * math.cos(A), R * math.sin(A); z = float(h[min(n - 1, max(0, int((y * .98 + 1) / 2 * (n - 1)))), min(n - 1, max(0, int((x * .98 + 1) / 2 * (n - 1))))]); v.append((x * 2.1, -z * 2.1 + .42 * (1 - qq) ** 2 * 0 + .30 * qq ** 2, y * 2.1)); uv.append((x * .49 + .5, .5 - y * .49))
    f = [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for i in range(NR) for j in range(NA)]; me = bpy.data.meshes.new('iris'); me.from_pydata(v, [], f); ul = me.uv_layers.new(); idx = [0] * len(me.loops); me.loops.foreach_get('vertex_index', idx); ul.data.foreach_set('uv', [w for i in idx for w in uv[i]]); me.polygons.foreach_set('use_smooth', [True] * len(f))
    m = M('iris'); t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(W + '/iris.png'); m.l(m.co('UV'), t.inputs[0]); b = m.bsdf(None, .30); m.l(t.outputs[0], b.inputs['Base Color']); m.l(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55; me.materials.append(m.m); link(bpy.data.objects.new('iris', me))
    # 瞳孔是一口井，往里越来越黑
    dk = paint((.05, .07, .10), .28, .4, 'well'); v = []; NZ = 40
    for i in range(NZ + 1):
        for j in range(200): A = 2 * PI * j / 200; R = P * 2.1 * (.985 - .10 * i / NZ) * (1 + .012 * (i % 4 == 0)); v.append((R * math.cos(A), i * .22, R * math.sin(A)))
    me = bpy.data.meshes.new('well'); me.from_pydata(v, [], [(i * 200 + j, (i + 1) * 200 + j, (i + 1) * 200 + (j + 1) % 200, i * 200 + (j + 1) % 200) for i in range(NZ) for j in range(200)]); me.materials.append(dk); link(bpy.data.objects.new('well', me))
    ir = iron(.25, 1.2); lk = link_mesh(.17, .112, .0185, ir); chain(catenary((.62, -4.1, -.62), (.02, -.3, -.30), .10, 80) + catenary((.02, -.3, -.30), (-.05, 7.5, -.1), .20, 80)[1:], lk, .17, .0185, .12)
    s = '眼睛里面的空洞'; k = 0
    for ring, ph in ((s, .5),):
        for i, c in enumerate(ring): A = PI * (.93 - .86 * i / (len(ring) - 1)); R = P * 2.1 * 1.27; o = text3d(c, 'serif9', .235, emit((.004, .010, .03), 1), (R * math.cos(A), -.17, R * math.sin(A)), (PI / 2, 0, 0), .012, .001); o.rotation_euler = (PI / 2, 0, 0); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Quaternion((0, 1, 0), -(A - PI / 2)) @ Quaternion((1, 0, 0), PI / 2)
    area((-3.2, -4.2, 3.4), (0, 0, 0), 1.6, 1.0, 420, (.75, .88, 1)); area((3.4, -2.5, -2.2), (0, 0, 0), .6, .6, 90, (.55, .45, 1)); area((0, -2.4, .3), (0, 3, 0), .3, .3, 8, (.7, .85, 1))
    area((-1.2, 1.0, .5), (0, 6, -.2), .2, .2, 14, (.6, .8, 1)); cam((-.95, -4.45, .42), (.02, 0, .03), 37, 4.5, (0, -.1, .3)); return dict(exposure=.05)

if __name__ == '__main__':
    n = sys.argv[1]; w, h, spp = [int(x) for x in (sys.argv[2:5] or (960, 540, 48))]; kw = globals()['s_' + n]() or {}; os.makedirs(W + '/st', exist_ok=True); import time; t = time.time(); render(f'{W}/st/{n}.png', w, h, spp, **kw); print('TIME', n, round(time.time() - t, 1))
