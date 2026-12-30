"""场景 + 字，给印刷用。每个场景出两张：灰度光影 b、字的位置 t。python scenes3.py 场景 宽 高 采样"""
from forge import *
from kit import *
import bright
TX = []      # 所有带字的材质
def gray(v=.8, rough=.7, name='g'):
    m = M(name); c = m.co(); a = m.noise(c, 3, 6, .6); m.bsdf(m.ramp(a, [(.3, (v * .9,) * 3), (.7, (v,) * 3)]), rough, 0, m.bump(m.noise(c, 40, 4), .06, .003)); return m.m
def tmat(img, base=.86, name='tx', rough=.7, ext='CLIP', glow=0):
    """表面本身是白的，字只记在另一张图里"""
    m = M(name); t = m.n('ShaderNodeTexImage', extension=ext); t.image = bpy.data.images.load(img); m.l(m.co('UV'), t.inputs[0]); b_ = m.bsdf((base,) * 3, rough); b_.inputs['Emission Color'].default_value = (1, 1, 1, 1); b_.inputs['Emission Strength'].default_value = glow; m.m['tx'] = 1; TX.append((m, t)); return m.m
def word(name, w, h, items, bg=0, fg=255):
    """items: (字, 字体, x, y, 宽, 高) 把每个字撑满给定的框，单位像素"""
    im = Image.new('L', (w, h), bg)
    for c, f, x, y, cw, ch in items:
        F = font(f, 700); b = F.getbbox(c); g = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(g).text((-b[0], -b[1]), c, font=F, fill=255); g = g.resize((max(1, int(cw)), max(1, int(ch))), Image.LANCZOS); im.paste(fg, (int(x), int(y)), g)
    p = f'{W}/w_{name}.png'; im.save(p); return p
def quad(v, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    me = bpy.data.meshes.new('q'); me.from_pydata(v, [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate(uv)]; me.materials.append(mat); return link(bpy.data.objects.new('q', me))
def passes(n, w, h, spp, exposure=0., keep=()):
    s = bpy.context.scene; os.makedirs(W + '/s3', exist_ok=True); render(f'{W}/s3/{n}_b.png', w, h, spp, exposure=exposure, look='AgX - Medium High Contrast', bounces=6)
    for m in bpy.data.materials:           # 第二遍：只有字是白的
        if not m.use_nodes: continue
        nt = m.node_tree; o = next((q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'), None)
        if not o: continue
        e = nt.nodes.new('ShaderNodeEmission'); tx = next((t for k, t in TX if k.m == m), None); e.inputs[0].default_value = (0, 0, 0, 1)
        if tx: nt.links.new(tx.outputs[0], e.inputs[0])
        elif m.name.startswith('solid'): e.inputs[0].default_value = (1, 1, 1, 1)
        nt.links.new(e.outputs[0], o.inputs['Surface']); [nt.links.remove(l) for l in list(o.inputs['Volume'].links)]
    s.world.node_tree.nodes.clear(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'LIGHT']; s.cycles.use_denoising = False; render(f'{W}/s3/{n}_t.png', w, h, 8, look='STD', bounces=2)

def door(w, h, spp):
    """正对着一扇快关上的门。门缝整条是专色，字被夹在里面"""
    reset((.80, .82, .88), .30); wl = gray(.84, .85, 'wl'); dr = gray(.10, .42, 'dr'); fr = gray(.50, .5, 'fr'); fl = gray(.62, .30, 'fl'); X0, X1, HT = -.95, .95, 2.9; wd = X1 - X0; GAP = .50
    for z, l in (((5, .16, 5), (X0 - 2.5, .08, 2.5)), ((5, .16, 5), (X1 + 2.5, .08, 2.5)), ((wd, .16, 2.1), (0, .08, HT + 1.05))): box(z, l, wl)
    for z, l in (((.13, .26, HT + .13), (X0 - .06, 0, HT / 2 + .06)), ((.13, .26, HT + .13), (X1 + .06, 0, HT / 2 + .06)), ((wd + .27, .28, .14), (0, 0, HT + .075))): box(z, l, fr, .008)
    grid(14, 9, 1, 1, lambda x, y: (x, y - 4.4, 0), fl); box((14, .03, .16), (0, -.02, .08), fr, .004) if 0 else None
    th = math.radians(47); e = link(bpy.data.objects.new('hinge', None)); e.location = (X0 + .01, -.06, 0); e.rotation_euler = (0, 0, -th); L = [box((wd - .02, .06, HT - .03), (wd / 2, 0, HT / 2), dr, .005)]      # 门朝我们这边开着，正在合上
    for z, hh in ((.72, .95), (2.02, 1.35)):
        for q in (.27, .73): L.append(box((.62, .014, hh), (q * wd, -.034, z), dr, .012))
    k = M('kn'); k.bsdf((.85, .85, .85), .18, 1.); bpy.ops.mesh.primitive_uv_sphere_add(radius=.052, location=(wd - .14, -.13, 1.32)); kb = bpy.context.object; kb.data.materials.append(k.m); kb.data.polygons.foreach_set('use_smooth', [True] * len(kb.data.polygons)); L += [kb, box((.022, .10, .022), (wd - .14, -.07, 1.32), k.m)]
    for o in L: o.parent = e
    # 从镜头看过去，门板挡住左边，右边剩一条缝
    C = Vector((1.55, -6.6, 1.72)); tip = Vector((X0 + (wd - .02) * math.cos(th), -.06 - (wd - .02) * math.sin(th), 0)); s_ = (0.02 - C.y) / (tip.y - C.y); gx = C.x + (tip.x - C.x) * s_; print('缝', round(gx, 2), round(X1, 2))
    LN = '我的房间早已经关门'; n = len(LN); ww, hh = 700, int(700 * HT / (X1 - gx)); m_ = 26; ch = (hh - 60) / n; t = word('door', ww, hh, [(c, 'sans7', m_, 30 + i * ch + 8, ww - 2 * m_, ch - 16) for i, c in enumerate(LN)], bg=255, fg=0); quad([(gx, .10, 0), (X1, .10, 0), (X1, .10, HT), (gx, .10, HT)], tmat(t, .95, glow=2.2)); quad([(X0, .11, 0), (gx + .02, .11, 0), (gx + .02, .11, HT), (X0, .11, HT)], gray(.95, .8, 'solidx'))
    # 地上那道光：从缝里漏出来，越远越宽
    quad([(gx + .02, -.02, .004), (X1, -.02, .004), (X1 + 1.25, -4.6, .004), (gx - .75, -4.6, .004)], gray(.95, .8, 'solidf'))
    # 门链
    P0 = e.matrix_world if 0 else None; a = Vector((X0 + (wd - .30) * math.cos(th), -.06 - (wd - .30) * math.sin(th) - .05, 1.86)); b = Vector((X1 + .06, -.16, 1.90)); box((.05, .05, .22), b + Vector((0, .02, 0)), k.m, .006); box((.05, .05, .16), a, k.m, .006); iron_chain(catenary(a, b, .015, 40), .20, .128, .0185, 4, 2, None, .02)
    area((-3.5, -4.5, 5), (0, 0, 1.2), .5, .5, 420); area((3.6, -5, 3.2), (0, 0, 1.4), 1.6, 1.6, 60); cam(C, (.20, 0, 1.44), 38); passes('door', w, h, spp, .3)

def sleeve(w, h, spp):
    """袖子：一截布筒，两头拉住、轴向压短，褶是布料模拟自己起的；字印在布上，跟着褶子一起皱"""
    reset((.85, .87, .92), .26); n, k = 120, 190; Lx = 11.0; sq = 1.62; a = np.linspace(0, 2 * np.pi, n, endpoint=False); t = np.linspace(0, 1, k); A, TT = np.meshgrid(a, t); up = np.clip((TT - .085) / .04, 0, 1); rn = np.random.default_rng(4)
    R0 = (1.10 + .55 * t ** 1.2)[:, None] + .20 * up * np.exp(-((TT - .16) / .10) ** 2); wob = sum(rn.normal(0, .05) * np.sin(m_ * A + q * TT * 6.3 + rn.uniform(0, 6.3)) for m_ in (1, 2, 3, 4) for q in (1, 2, 3, 5)) * up; r = R0 * (1 + wob); X = -4.5 + Lx * TT; Zc = .34 * TT ** 2
    pos = np.stack([X, -r * np.sin(A) * .55, Zc + r * np.cos(A)], -1).reshape(-1, 3); sc = np.where(TT < .10, 1., 1.)[..., None]; rest = np.stack([(TT * Lx) * np.where(TT < .1, 1, 1) * 1.0 + (sq - 1) * Lx * np.clip(TT - .1, 0, 1), -r * 1.26 * np.sin(A) * .55, r * 1.20 * np.cos(A)], -1).reshape(-1, 3); f = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k - 1) for i in range(n)]
    def b():
        me = bpy.data.meshes.new('sl'); me.from_pydata(pos.tolist(), [], f); u = me.uv_layers.new(); lv = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', lv); u.data.foreach_set('uv', np.stack([(lv // n) / (k - 1), .5 + (np.pi / 2 - a[lv % n]) / (np.pi * .96)], -1).astype('f4').ravel()); o = link(bpy.data.objects.new('sl', me)); pn = [(j * n + i, 1.) for j in range(k) for i in range(n) if j < k * .092 or j >= k - 2]; return simulate(o, pn, 30, (0, 0, 1), 0, mass=.03, stiff=16, bend=.16, damp=2, rest=rest.tolist(), grav=.25, quality=5)
    LN = '抓不住你的衣袖'; ww, hh = 4600, 1500; x = 520; cw = (ww - x - 420) / 7; mt = tmat(word('sleeve', ww, hh, [(c, 'sans7', x + i * cw + 14, 210, cw - 30, hh - 420) for i, c in enumerate(LN)]), .90, 'slv', .9); o = cached(('sleeve2', n, k, sq), b, mt); print('SIM ok'); st = gray(.30, .8, 'st'); me = o.data; V = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', V); V = V.reshape(k, n, 3)
    for q in (.012, .080): j = int(q * (k - 1)); c0 = V[j].mean(0); tube([tuple(c0 + (p - c0) * 1.012) for p in V[j][::2]], .010, st, 2, True)
    dk = gray(.05, .9, 'dk'); bpy.ops.mesh.primitive_circle_add(vertices=64, radius=1, fill_type='NGON', location=(-4.40, 0, 0), rotation=(0, math.pi / 2, 0)); c = bpy.context.object; c.scale = (1.06, .56, 1); c.data.materials.append(dk)
    bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=.05, vertices=48, location=(-3.98, -.60, -.42), rotation=(math.pi / 2, 0, 0)); b_ = bpy.context.object; b_.data.materials.append(gray(.80, .3, 'bt')); bm = b_.modifiers.new('b', 'BEVEL'); bm.width = .018; bm.segments = 3
    for dx, dz in ((-.032, .032), (.032, .032), (-.032, -.032), (.032, -.032)): bpy.ops.mesh.primitive_cylinder_add(radius=.015, depth=.06, location=(-3.98 + dx, -.612, -.42 + dz), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(dk)
    area((-6.5, -2.4, 4.6), (0, 0, 0), .30, .30, 1500); area((5, -4, -3.5), (0, 0, 0), 2, 2, 40); s = bpy.context.scene; s.render.film_transparent = True; cam((-.25, -11, .15), (-.25, 0, .16), 40); passes('sleeve', w, h, spp, .3)

def stairs(w, h, spp):
    """楼梯：字漆在竖着的面上，从镜头看是完整的，被踏面一级级切开"""
    reset((.86, .88, .92), .45); n = 20; rs, tr, Wd = .17, .28, 5.0; st = gray(.90, .8, 'st'); tdk = gray(.16, .9, 'tdk'); C = Vector((0, -3.7, .62)); top = n * rs
    la, lb = '水向下流', '往高处走'; ww, hh = 4200, 2360; it = []; cw = (ww - 420) / 4
    for r_, L in ((0, la), (1, lb)):
        for i, c in enumerate(L): it.append((c, 'sans7', 210 + i * cw + 40, r_ * hh / 2 + 40, cw - 80, hh / 2 - 90))
    t = tmat(word('stairs', ww, hh, it), .92, 'rt'); z0 = lambda i: i * rs; pr = lambda y, z: (z - C.z) / (y - C.y); lo, hi = pr(0, rs * .25), pr((n - 1) * tr, top + .02)
    for i in range(n):
        y = i * tr; quad([(-Wd / 2, y + tr, (i + 1) * rs), (Wd / 2, y + tr, (i + 1) * rs), (Wd / 2, y, (i + 1) * rs), (-Wd / 2, y, (i + 1) * rs)][::-1], tdk); d0 = (y - C.y); X = lambda x: x / Wd + .5; V = lambda z: (pr(y, z) - lo) / (hi - lo); a, b = i * rs, (i + 1) * rs; quad([(-Wd / 2, y, a), (Wd / 2, y, a), (Wd / 2, y, b), (-Wd / 2, y, b)], t, ((X(-Wd / 2), V(a)), (X(Wd / 2), V(a)), (X(Wd / 2), V(b)), (X(-Wd / 2), V(b)))); box((Wd, .022, .02), (0, y - .008, (i + 1) * rs - .010), st, .004)
    grid(40, 8, 1, 1, lambda x, y: (x, y - 4, 0), tdk)
    for sg in (-1, 1): L_ = math.hypot(n * tr, top); box((.42, L_ + 1.2, 1.1), (sg * (Wd / 2 + .21), n * tr / 2 - .15, top / 2 + .02), gray(.5, .8, 'sd'), .01, (math.atan2(top, n * tr), 0, 0))
    area((-6.5, -4.5, 7.5), (0, 2, 1), .5, .5, 1700); s = bpy.context.scene; s.render.film_transparent = True; cam(C, (0, 2.4, 1.70), 25); passes('stairs', w, h, spp, .25)

def station(w, h, spp):
    """真实的车站照片（Poly Haven, CC0），站牌换成我们的"""
    reset(); sky('hamburg_hbf', float(os.environ.get('ROT', 0)), 1.0, 30, 1.0); s = bpy.context.scene; az = math.radians(float(os.environ.get('AZ', 226))); d = Vector((math.sin(az), math.cos(az), 0)); r = Vector((d.y, -d.x, 0)); up = Vector((0, 0, 1)); C = Vector((0, 0, 0)); P = lambda x, y, z: C + d * y + r * x + up * z
    if os.environ.get('RAW'): cam(C, P(0, 5, float(os.environ.get('UP', .3))), 22); render(W + '/s3/raw.png', w, h, 4, look='AgX - Medium High Contrast'); return
    ww, hh = 2600, 900; t = word('station', ww, hh, [(c, 'sans7', 130 + i * 800, 300, 740, hh - 390) for i, c in enumerate('状况外')] + [(c, 'sans7', 136 + i * 190, 96, 140, 140) for i, c in enumerate('我独自在')], bg=255, fg=0); m = tmat(t, .9, 'sgn', .4); W2, H2 = 4.4, 4.4 * hh / ww; y, zc, x0 = 5.2, 1.50, 1.05; sl = -.42; q = [P(x0 - W2 / 2, y - sl, zc - H2 / 2), P(x0 + W2 / 2, y + sl, zc - H2 / 2), P(x0 + W2 / 2, y + sl, zc + H2 / 2), P(x0 - W2 / 2, y - sl, zc + H2 / 2)]; quad([tuple(v) for v in q], m); fr = gray(.75, .4, 'fr')
    for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])): tube([tuple(a), tuple(b)], .035, fr)
    for x in (-1.55, 1.55): L_ = [tuple(P(x0 + x, y + sl * x / 2.2, zc + H2 / 2 + .03)), tuple(P(x0 + x, y + sl * x / 2.2, 5))]; iron_chain([Vector(L_[0]).lerp(Vector(L_[1]), i / 60) for i in range(61)], .26, .165, .024, 4, 3, None, .02)
    area(P(-2, 1, 4), P(0, 5, 1), 1, 1, 120); cam(C, P(0, 5, .55), 20); passes('station', w, h, spp, .1)
if __name__ == '__main__': n, w, h, spp = sys.argv[1], *map(int, sys.argv[2:5]); t = time.time(); globals()[n](w, h, spp); print('TIME', n, round(time.time() - t, 1))
