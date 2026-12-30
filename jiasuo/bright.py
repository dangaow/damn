"""《枷锁 pt.2》明亮版场景：python bright.py 场景名 宽 高 采样"""
from kit import *
import sys, time
def steel(): return iron(.0, 1.35, 'steel')
def lk(ir, L=.052, Wd=.034, r=.0050): return link_mesh(L, Wd, r, ir), L, r
R1 = (.55, 1, .15)
SIM = dict(a=(shirt, dict(arms=58, seed=1, ws=500, wind=(.5, 1, .1))), b=(shirt, dict(arms=50, seed=4, ws=1100, wind=(.9, .7, .3))), c=(shirt, dict(arms=58, seed=2, ws=900, wind=(.3, 1, .3))),
    fall=(shirt, dict(arms=35, seed=8, ws=700, wind=(.3, .1, 1), frames=34, pins=None, grav=.35)), swim=(shirt, dict(arms=20, seed=11, ws=260, wind=(.2, .5, 1), frames=40, pins=None, grav=.05)), swing=(shirt, dict(arms=72, seed=12, ws=900, wind=(.8, .5, .3), frames=45)),
    s1=(sheet, dict(w=1.95, h=1.42, seed=3, ws=230, wind=R1)), s2=(sheet, dict(w=1.7, h=1.5, seed=5, ws=900, wind=R1)), s3=(sheet, dict(w=1.9, h=1.5, seed=6, ws=600, wind=R1)), s4=(sheet, dict(w=1.6, h=1.5, seed=7, ws=1500, wind=R1)))
def get(k, mat): f, a = SIM[k]; return f(mat=mat, **a)
def pegs(): return wood((.62, .42, .22), .6, 9, 'peg'), paint((.55, .56, .58), .3, 0, 'spr')

def s_t_cloth():
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 0, 1.); sun(252, 38, 5); w = cloth_mat(seams=seams_img()); m = cloth_mat(name='q')
    for i, k in enumerate('abc'): get(k, w).location = (-1.7 + 1.7 * i, 0, 2.6)
    for i, k in enumerate(('s1', 's2', 's3', 's4')): get(k, m).location = (-3 + 2 * i, 0, .9)
    cam((0, -7, .9), (0, 0, .9), 36); return dict(exposure=.2, look='AgX - Medium High Contrast')

def ink(*c): return paint(c, .6, .1, 'ink')
def s_roof():
    """0:24 屋顶。铁链当晾衣绳，两件衬衫的袖口被夹住"""
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 0, .95); sun(248, 36, 6.5, (1, .92, .80)); ir = steel(); me, L, r = lk(ir); wd, sp = pegs(); H = 2.42
    grid(16, 14, 1, 1, lambda x, y: (x, y + 3, 0), pbr('concrete_floor_worn_001', 3.2, val=1.5, sat=.7)); ws = pbr('white_stucco', 2.2, (.98, .98, 1.), axis='XZ'); box((16, .16, .62), (0, 4.6, .31), ws, .01); box((16, .26, .07), (0, 4.6, .65), pbr('concrete_floor_worn_001', 2, val=1.5), .01)
    pl = paint((.80, .82, .83), .35, .2, 'pole'); ch = lambda x: H - .05 * 4 * (x / 7 + .5) * (.5 - x / 7)
    for y in (0, 2.1): [tube([(x, y, 0), (x, y, H + .12)], .024, pl) for x in (-3.5, 3.5)]; chain(catenary((-3.5, y, H), (3.5, y, H), .05, 60), me, L, r, .1)
    w = cloth_mat(seams=seams_img()); bt = paint((.72, .71, .67), .25, 0, 'btn')
    for x, k in ((.42, 'a'), (1.86, 'b')):
        o = get(k, w); cp = cuff_points(SIM[k][1]['arms']); z = ch(x) - cp[0].z - .012; o.location = (x, 0, z); buttons(o, bt)
        for c in cp: peg((x + c.x, 0, z + c.z + .012), wd, sp, random.Random(c.x).uniform(-.3, .3))
    t = text_img('roof', ['枷锁', '困住我的手'], (2100, 1500), 285, 'serif9', gap=26, lead=1.3); q = get('s1', cloth_mat((.88, .88, .87), .40, t, (.05, .09, .24), name='sh1')); q.location = (-1.50, 0, ch(-1.5) - .01)
    for k in (0, .33, .67, 1): x = -1.50 + (k - .5) * 1.95; peg((x, 0, ch(x) - .004), wd, sp, random.Random(k).uniform(-.3, .3))
    for x, k, col in ((-2.1, 's2', (.50, .68, .84)), (.1, 's3', (.90, .90, .89)), (2.2, 's4', (.92, .84, .62))): get(k, cloth_mat(col, .45, name=k)).location = (x, 2.1, H - .05)
    model('plastic_monobloc_chair_01', (2.6, 3.5, 0), 205); model('wicker_basket_01', (-.15, .45, 0), 20, 1.2); model('exterior_aircon_unit', (-3.4, 4.1, 0), 0)
    cam((0, -3.75, 1.22), (0, 0, 1.62), 26); return dict(exposure=.35, look='AgX - Medium High Contrast')

def s_dusk():
    """2:48 尾奏。同一个屋顶，链子空了，只剩两个夹子"""
    reset(); sky('qwantani_sunset_puresky', 72, .62, 8, 1.55, (1.30, .90, .82)); ir = steel(); me, L, r = lk(ir); wd, sp = pegs(); H = 2.1
    grid(16, 14, 1, 1, lambda x, y: (x, y + 3, 0), pbr('concrete_floor_worn_001', 3.2, val=1.4, sat=.7, rough=.6)); ws = pbr('white_stucco', 2.2, axis='XZ'); box((16, .16, .62), (0, 4.6, .31), ws, .01); box((16, .26, .07), (0, 4.6, .65), pbr('concrete_floor_worn_001', 2, val=1.5), .01)
    for x in (-3.2, 3.2): tube([(x, 0, 0), (x, 0, H + .12)], .024, paint((.80, .82, .83), .35, .2, 'pole'))
    chain(catenary((-3.2, 0, H), (3.2, 0, H), .34, 80), me, L, r, .1); ch = lambda x: H - .34 * 4 * (x / 6.4 + .5) * (.5 - x / 6.4)
    for x in (-.52, .44): peg((x, 0, ch(x) - .004), wd, sp, .2, .075, x * .16)
    model('plastic_monobloc_chair_01', (1.9, 2.6, 0), 160); cam((0, -3.2, 1.25), (0, 0, 1.55), 28); return dict(exposure=.12, look='AgX - Medium High Contrast')

def s_room():
    """0:44 房间没有地板，下面是天。衬衫掉进去"""
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 60, 1.15, 5, 1.3, el=180); X, Y, H = 1.75, 3.6, 2.75; T = (.72, .92, .78)
    t = text_img('room', ['又坠入', '另一个梦'], (2000, 1400), 330, 'serif9', gap=40, lead=1.35); wl = pbr('painted_plaster_wall', 2.6, T, axis='XZ', val=1.7, sat=.12, bump=.35, over=(t, (.05, .24, .16), plane_uv(-.55, 1.62, 1.9, 1.33, 'X', 'Z'))); ws = pbr('painted_plaster_wall', 2.6, T, axis='YZ', val=1.7, sat=.12, bump=.35, ); wt = paint((.86, .88, .84), .4, .08, 'trim')
    # 后墙留门洞；左墙留窗洞
    for (a, b, c, d) in ((-X, .55, 0, H), (1.42, X, 0, H), (.55, 1.42, 2.08, H)): box((b - a, .12, d - c), ((a + b) / 2, Y + .06, (c + d) / 2), wl)
    for (a, b, c, d) in ((-1.5, .9, 0, H), (2.3, Y, 0, H), (.9, 2.3, 0, .95), (.9, 2.3, 2.15, H)): box((.14, b - a, d - c), (-X - .07, (a + b) / 2, (c + d) / 2), ws)
    box((.14, Y + 1.5, H), (X + .07, (Y - 1.5) / 2, H / 2), ws); box((2 * X + .3, Y + 1.6, .1), (0, (Y - 1.5) / 2, H + .05), pbr('white_plaster_02', 2.4, (1, 1, .98)))
    for y in (.93, 1.6, 2.27): box((.062, .045, 1.28), (-X - .05, y, 1.55), wt, .004)
    for z in (.97, 1.55, 2.13): box((.05, 1.4, .045), (-X - .05, 1.6, z), wt, .004)
    box((.86, .045, 2.07), (.985, Y + .02, 1.035), wt, .006); [box((.60, .012, .72), (.985, Y - .008, z), wt, .006) for z in (.56, 1.50)]; [box(q, p, wt, .006) for q, p in (((.08, .05, 2.16), (.51, Y - .01, 1.08)), ((.08, .05, 2.16), (1.46, Y - .01, 1.08)), ((1.06, .062, .085), (.985, Y - .014, 2.145)))]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.028, location=(.64, Y - .06, 1.0)); k = M('br'); k.bsdf((.75, .60, .32), .25, 1.); bpy.context.object.data.materials.append(k.m)
    [box(q, p, wt, .004) for q, p in (((X + .55, .02, .11), (-(X - .55) / 2, Y - .01, .055)), ((.02, Y + 1.5, .11), (X - .01, (Y - 1.5) / 2, .055)), ((.02, Y + 1.5, .11), (-X + .01, (Y - 1.5) / 2, .055)))]
    # 剩下的地板：一条条长短不一，还有几条正在往下掉
    fl = pbr('laminate_floor_02', 1.6, val=1.25); rn = random.Random(4); wdt = .118
    for i in range(int(2 * X / wdt) + 1):
        x = -X + wdt * (i + .5); far = 1.05 - .5 * abs(x) + rn.uniform(-.22, .3); box((wdt - .003, far, .022), (x, Y - far / 2, -.011), fl, .0015); e = max(0, abs(x) - 1.02) * 5.2
        if e > .1: L = e + rn.uniform(-.2, .2); box((wdt - .003, L, .022), (x, Y - far - L / 2 + .002, -.011), fl, .0015)
    for k in range(7): box((wdt, rn.uniform(.5, 1.0), .022), (rn.uniform(-1, 1), rn.uniform(.8, 2.4), -rn.uniform(.8, 4.5)), fl, .0015, (rn.uniform(-1.1, 1.1), rn.uniform(-1, 1), rn.uniform(-.8, .8)))
    model('painted_wooden_chair_01', (-1.25, 3.15, 0), 150)
    w = cloth_mat(seams=seams_img()); o = get('fall', w); o.rotation_euler = (-.75, .35, .5); o.location = (.12, 1.95, .98)
    area((-3.2, 1.6, 2.7), (.6, 2.2, .3), 1.6, 1.6, 300, (1, .95, .86)); area((0, .2, 2.68), (0, 1.6, 0), 3.0, 3.0, 95, (.97, 1, .97)); sun(285, 38, 4, (1, .94, .84)); cam((.0, -1.75, 2.12), (.03, 3.1, .72), 24); return dict(exposure=.55, look='AgX - Medium High Contrast')

def s_mirror():
    """0:50 一片浅水映着天。两件衬衫的袖子夹在同一个夹子上，像牵着手。字只在倒影里"""
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 155, 1.05, 6, 1.25); sun(250, 34, 5, (1, .92, .80)); ir = steel(); me, L, r = lk(ir); wd, sp = pegs(); H = 1.52
    m = M('w'); c = m.co(); n = m.bump(m.noise(m.scale(c, (.5, 1, 1)), 2.2, 4, .5), .05, .02); m.bsdf((.03, .06, .09), .012, 0, n, IOR=1.6, Specular_IOR_Level=1.); grid(4000, 4000, 1, 1, lambda x, y: (x, y + 1900, 0), m.m)
    pl = paint((.80, .82, .83), .35, .2, 'pole'); [tube([(x, 0, -.3), (x, 0, H + .1)], .017, pl) for x in (-2.7, 2.7)]; ch = lambda x: H - .06 * 4 * (x / 5.4 + .5) * (.5 - x / 5.4); chain(catenary((-2.7, 0, H), (2.7, 0, H), .06, 60), me, L, r, .1)
    w = cloth_mat(seams=seams_img()); bt = paint((.72, .71, .67), .25, 0, 'btn')
    for k, sg in (('a', -1), ('c', 1)):
        o = get(k, w); cp = cuff_points(58); x = .95 + sg * abs(cp[0].x); z = ch(x) - cp[0].z - .012; o.location = (x, 0, z); buttons(o, bt)
        for c in cp:
            if abs(x + c.x - .95) > .1 or sg == 1: peg((x + c.x, -.004, z + c.z + .012), wd, sp, .1)
    t = text3d('没想过放手', 'serif9', .52, emit((.02, .05, .15), 1), (-1.40, .5, .55), (math.pi / 2, 0, 0), .001, 0); t.data.space_character = 1.25; t.scale = (1, -1, 1); t.visible_camera = False; t.visible_shadow = False; t.visible_diffuse = False
    cam((0, -4.4, .78), (0, 0, .22), 25); return dict(exposure=.3, look='AgX - Medium High Contrast')

def washer(x, mats, open_=False, main=False, z0=.10, W0=.70, H0=1.02, D=.66):
    wh, gy, chm, blk, rub = mats; R = .205; cx, cz = x, z0 + .50; yf = 0
    # 前面板挖圆孔：外框是方的，内圈是圆的
    n = 96; v = []; f = []
    for i in range(n):
        a = 2 * math.pi * i / n; dx, dz = math.cos(a), math.sin(a); lim = min(W0 / 2 / max(1e-6, abs(dx)), ((H0 - .50 - .16) if dz > 0 else .50) / max(1e-6, abs(dz))); v += [(cx + R * dx, yf, cz + R * dz), (cx + lim * dx, yf, cz + lim * dz)]
    for i in range(n): j = (i + 1) % n; f.append((2 * i, 2 * i + 1, 2 * j + 1, 2 * j))
    me = bpy.data.meshes.new('fp'); me.from_pydata(v, [], f); me.materials.append(wh); link(bpy.data.objects.new('fp', me))
    for q, p in (((.012, D, H0), (x - W0 / 2 + .006, D / 2, z0 + H0 / 2)), ((.012, D, H0), (x + W0 / 2 - .006, D / 2, z0 + H0 / 2)), ((W0, D, .02), (x, D / 2, z0 + H0)), ((W0 - .004, .05, .155), (x, .022, z0 + H0 - .083))): box(q, p, wh, .004)
    box((W0 - .06, .01, .012), (x, -.002, z0 + H0 - .165), gy); box((.17, .012, .055), (x - .21, -.006, z0 + H0 - .085), blk, .003)
    for k, dx in enumerate((.04, .11, .18)): bpy.ops.mesh.primitive_cylinder_add(radius=.017 if k < 2 else .028, depth=.03, vertices=40, location=(x + dx + (.03 if k == 2 else 0), -.012, z0 + H0 - .085), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(chm if k == 2 else gy); b = bpy.context.object.modifiers.new('b', 'BEVEL'); b.width = .003; b.segments = 3
    ring = lambda R_, r_, y, mt: tube([(cx + R_ * math.cos(a), y, cz + R_ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 129)[:-1]], r_, mt, 8, True)
    ring(R + .018, .030, -.014, chm); ring(R - .012, .014, -.006, rub); ring(R - .02, .016, .05, rub); box((.03, .035, .085), (cx + R + .036, -.045, cz), chm, .008)
    # 内筒：带孔的不锈钢
    m = M('drum'); uv = m.co('UV'); vo = m.n('ShaderNodeTexVoronoi', i_Randomness=0.); sc = m.scale(uv, (64, 12, 1)); m.l(sc, vo.inputs[0]); h = m.ramp(vo.outputs[0], [(.24, (0, 0, 0)), (.30, (1, 1, 1))]); m.bsdf(m.ramp(h, [(0, (.02, .03, .03)), (1, (.62, .66, .67))]), .28, m.math('MULTIPLY', h, .95)); v = []; f = []; uvs = []
    for j in range(2):
        for i in range(n + 1): a = 2 * math.pi * i / n; v.append((cx + (R + .03) * math.cos(a), .05 + j * .42, cz + (R + .03) * math.sin(a))); uvs.append((i / n, j))
    f = [(i, n + 1 + i, n + 2 + i, i + 1) for i in range(n)]; me = bpy.data.meshes.new('dr'); me.from_pydata(v, [], f); u = me.uv_layers.new(); [setattr(u.data[l.index], 'uv', uvs[l.vertex_index]) for l in me.loops]; me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(m.m); link(bpy.data.objects.new('dr', me))
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=R + .03, fill_type='NGON', location=(cx, .47, cz), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(blk)
    # 门玻璃：往外鼓的碗
    g = M('gl'); g.bsdf((.86, .98, .95), .01, 0, None, Transmission_Weight=1., IOR=1.12); v = []; K = 14
    for j in range(K + 1): q = j / K * (R - .014); [v.append((cx + q * math.cos(2 * math.pi * i / n), -.012 - .035 * (1 - (j / K) ** 2), cz + q * math.sin(2 * math.pi * i / n))) for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(K) for i in range(n)]; me = bpy.data.meshes.new('gl'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(g.m); o = link(bpy.data.objects.new('gl', me)); o.visible_shadow = False
    return cx, cz, R
def tumble(cx, cz, R, mat, seed=0, full=.36):
    """筒里的布：绕成一圈一圈的褶，像虹膜，中间留一个洞"""
    rn = np.random.default_rng(seed); NA, NR = 700, 60; a = np.linspace(0, 2 * np.pi, NA, endpoint=False); q = np.linspace(0, 1, NR); A, Q = np.meshgrid(a, q); y = np.zeros_like(A); dr = np.zeros_like(A)
    for k in range(26): m = int(rn.integers(3, 34)); ph, tw = rn.uniform(0, 6.3), rn.normal(0, 2.2); am = 1 / (m + 4) ** .75; y += am * np.sin(m * A + ph + tw * Q); dr += am * np.sin(m * .5 // 1 * A + ph * 2 + 1.5 * Q)
    r_ = R * (full + (1.10 - full) * Q ** .9) * (1 + .10 * dr * (1 - Q)); y = .10 + .22 * (1 - Q) ** 1.6 + .055 * y * (.4 + Q); aa = A + .55 * (1 - Q) + .05 * dr; v = np.stack([cx + r_ * np.cos(aa), np.clip(y, .02, .43), cz + r_ * np.sin(aa)], -1).reshape(-1, 3); f = [(j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i) for j in range(NR - 1) for i in range(NA)]
    me = bpy.data.meshes.new('tb'); me.from_pydata(v.tolist(), [], f); u = me.uv_layers.new(); lv = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', lv); u.data.foreach_set('uv', np.stack([(lv % NA) / NA * 3, (lv // NA) / NR], -1).astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(mat); return link(bpy.data.objects.new('tb', me))
def s_wash():
    """1:08 薄荷绿洗衣店。滚筒像一只眼睛，衣服转成虹膜，中间是洞"""
    reset((.80, .95, .90), .55); mt = (paint((.86, .88, .86), .22, .06, 'ww'), paint((.55, .62, .60), .4, 0, 'gg'), None, paint((.02, .03, .03), .3, 0, 'bk'), paint((.10, .11, .11), .6, 0, 'rb')); c = M('ch'); c.bsdf((.80, .82, .82), .12, 1.); mt = (*mt[:2], c.m, *mt[3:])
    t = text_img('wash', ['眼睛里面的空洞'], (2400, 420), 250, 'sans7', gap=60); ti = pbr('long_white_tiles', 1.3, (.62, .92, .80), axis='XZ', val=1.5, sat=.2, coat=.5, over=(t, (.015, .20, .15), plane_uv(0, 1.50, 2.3, .40, 'X', 'Z'))); box((9, .1, 3), (0, .75, 1.5), ti); grid(9, 6, 1, 1, lambda x, y: (x, y - 2.2, 0), pbr('terrazzo_tiles', 2.2, (.95, 1, .97), rough=.5, coat=.5)); box((9, .72, .10), (0, .34, .05), paint((.40, .74, .62), .4, .1, 'pl'), .006); box((9, .70, .035), (0, .35, 1.145), paint((.90, .92, .90), .25, .04, 'top'), .005)
    cw = cloth_mat((.90, .90, .88), .2, name='c1'); cb = cloth_mat((.30, .62, .80), .2, name='c2'); cy = cloth_mat((.95, .72, .30), .2, name='c3')
    for i, x in enumerate((-1.44, -.72, 0, .72, 1.44)):
        q = washer(x, mt)
        tumble(*q, (cw, cy, cb, cw, cy)[i], i + 3); l = bpy.data.lights.new('p', 'POINT'); l.energy = 1.1; l.shadow_soft_size = .04; o = link(bpy.data.objects.new('p', l)); o.location = (q[0] - .05, .012, q[1] + .15)
    for x in (-1.2, 1.2): area((x, -1.6, 2.7), (x, -.6, .4), .5, 1.8, 42, (.96, 1, .97))
    area((0, -.9, 1.0), (0, .4, .62), .3, .3, 2.2, (1, 1, 1)); model('wicker_basket_01', (1.15, -.55, 0), 40, 1.1)
    cam((0, -2.05, 1.10), (0, 0, .95), 28); return dict(exposure=.35, look='AgX - Medium High Contrast')

def halfpencil(L, col, seed, flip=False, sharp=False, img=None):
    """六棱铅笔，一根芯。断口是一整个面：木头参差，正中一个小圆是芯"""
    rn = np.random.default_rng(seed); R0 = .0037; n = 72; pr = lambda a: R0 * math.cos(math.pi / 6) / math.cos((a % (math.pi / 3)) - math.pi / 6); ph = rn.uniform(0, 6, 8); fr = lambda x, y: (.0021 * math.sin(x * 620 + ph[0]) * math.cos(y * 520 + ph[1]) + .0005 * math.sin(x * 2100 + ph[2]) * math.sin(y * 1900 + ph[3]) + .00018 * math.sin(x * 5200 + y * 4700 + ph[4])) * (-1 if flip else 1) + .0020 * (x / R0) * (-1 if flip else 1)
    v = []; f = []; mi = []; rings = [(0, 1), (L * .5, 1), (L - .008, 1), (L - .006, 1)]
    for z, k in rings: v += [(z, pr(a) * math.cos(a), pr(a) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
    J = len(rings)
    def con(j, m): [f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)) or mi.append(m) for i in range(n)]
    for j in range(J - 1): con(j, 0)
    lead = .00108
    if sharp:
        for z, q in ((L, None), (L + .019, .0011), (L + .0245, .00018)): v += [(z if q else L + .0012 * math.cos(6 * a), (q or pr(a) * .995) * math.cos(a), (q or pr(a) * .995) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        con(J - 1, 0); con(J, 1); con(J + 1, 2); f.append(tuple((J + 2) * n + i for i in range(n))); mi.append(2)
    else:
        ks = [1, .93, .85, .76, .67, .58, .49, .40, lead / R0 * 1.02, lead / R0, .15, .03]
        for h, k in enumerate(ks):
            for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]:
                q = pr(a) * k if k > .35 else R0 * k; x, y = q * math.cos(a), q * math.sin(a); z = L + (fr(x, y) if k > lead / R0 else (.0034 if not flip else -.0010) + .0002 * math.sin(x * 9000)); v.append((z, x, y))
            con(J - 1 + h, 0 if h == 0 else 1 if h <= 8 else 2)
        f.append(tuple((J - 1 + len(ks)) * n + i for i in range(n))); mi.append(2)
    f.append(tuple(range(n))[::-1]); mi.append(3); me = bpy.data.meshes.new('pc'); me.from_pydata(v, [], f); m = M('rw'); c = m.co(); g = m.noise(m.scale(c, (60, 900, 900)), 1, 5, .6); m.bsdf(m.ramp(g, [(.3, (.62, .38, .20)), (.7, (.86, .62, .38))]), .75, 0, m.bump(g, .6, .0004)); ld = M('ld'); ld.bsdf((.035, .036, .04), .32, .35)
    for q in (paint(col, .20, .03, 'lac'), m.m, ld.m, paint((.92, .90, .84), .3, 0, 'end')): me.materials.append(q)
    me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [x in (0,) and False or x == 2 for x in mi]); return link(bpy.data.objects.new('pc', me))
def s_pencil():
    """1:17 阳光下的书桌。一支铅笔断成两截，断一次换一支"""
    reset(); sky('qwantani_afternoon_puresky', 0, .55, 4, .6, (1.05, 1, .92)); sun(292, 34, 7.5, (1, .88, .70), 1.2); grid(1.6, 1.6, 1, 1, lambda x, y: (x, y, 0), pbr('oak_veneer_01', .55, (1., .92, .80), val=1.1, bump=.4)); Z = .0037 * .87
    im = Image.new('L', (3000, 2100), 0); d = ImageDraw.Draw(im); F = font('long', 520); rn = random.Random(2)
    for j, (ln, x0) in enumerate((('铅笔 你折断', 260), ('后换了又换', 420))):
        x = x0
        for c in ln: d.text((x, 330 + j * 640 + rn.randint(-14, 14)), c, font=F, fill=255); x += F.getlength(c) * (.5 if c == ' ' else 1.0)
    p = W + '/pen.png'; g = np.asarray(im).astype('f4') * (.80 + .20 * np.random.default_rng(1).random((2100, 3000))); Image.fromarray(g.clip(0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(.8)).save(p); w, h = .210, .147
    m = M('pp'); u = m.co('UV'); t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(p); m.l(u, t.inputs[0]); q = m.n('ShaderNodeMix', data_type='RGBA'); m.l(m.math('MULTIPLY', t.outputs[0], .97), q.inputs[0]); q.inputs[6].default_value = (.90, .885, .84, 1); q.inputs[7].default_value = (.07, .07, .08, 1); m.bsdf(q.outputs[2], .8, 0, m.bump(m.noise(u, 260, 4), .06, .0004))
    o = grid(w, h, 40, 30, lambda x, y: (x, y, .0006 + .010 * max(0, x / w + y / h - .62) ** 2 * 3), m.m); ul = o.data.uv_layers.new(); [setattr(ul.data[l.index], 'uv', (o.data.vertices[l.vertex_index].co.x / w + .5, o.data.vertices[l.vertex_index].co.y / h + .5)) for l in o.data.loops]; o.rotation_euler = (0, 0, .10); o.location = (-.012, .030, 0)
    OR, GN = (.95, .36, .04), (.05, .32, .24)
    def put(o_, x, y, a, z=Z): o_.location = (x, y, z + .0007); o_.rotation_euler = (math.pi / 6 * 0, 0, a)
    put(halfpencil(.082, OR, 3), -.086, -.047, .06); put(halfpencil(.078, OR, 3, True), .092, -.012, math.pi + .36); put(halfpencil(.105, OR, 5, sharp=True), .035, .118, -.12)
    for k, (x, y, a, c, sh) in enumerate(((-.155, .075, .35, GN, 0), (-.172, .020, -1.25, OR, 0), (.142, .062, 1.95, GN, 0), (.165, .125, 2.7, OR, 0))): put(halfpencil(.07, c, 20 + k, k % 2 > 0), x, y, a)
    rw = bpy.data.materials['rw']; ld = bpy.data.materials['ld']
    for k in range(9): a = rn.uniform(0, 6.3); q = abs(rn.gauss(0, .010)); box((rn.uniform(.0008, .0035), rn.uniform(.0003, .0007), .0003), (.008 + q * math.cos(a), -.034 + q * math.sin(a), .0011), rw if k % 5 else ld, 0, (0, 0, a))
    cam((.012, -.205, .150), (.004, .006, 0), 48, 16, (.004, -.012, .003)); return dict(exposure=.25, look='AgX - Medium High Contrast')

def s_stair():
    """1:28 水顺着台阶往上走。一张纸条被带上去"""
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 200, 1.0, 6, 1.2); sun(262, 40, 5.5, (1, .95, .88)); n = 17; rs, tr = .165, .34; W_ = 2.5; st = pbr('white_stucco', 1.8, (.93, .96, 1.), val=1.15, axis='XY'); sr = pbr('white_stucco', 1.8, (.93, .96, 1.), val=1.15, axis='XZ'); sd = pbr('white_stucco', 1.8, (.93, .96, 1.), val=1.15, axis='YZ')
    for i in range(n): box((W_, tr + .02, .03), (0, i * tr + tr / 2, (i + 1) * rs - .015), st, .006); box((W_, .03, rs), (0, i * tr + .017, (i + .5) * rs), sr)
    top = n * rs
    for sg in (-1, 1): L = math.hypot(n * tr, top); box((.30, L + .4, 1.5), (sg * (W_ / 2 + .15), n * tr / 2, top / 2 - .28), sd, .02, (math.atan2(top, n * tr), 0, 0))
    grid(120, 120, 1, 1, lambda x, y: (x, y + 40, 0), pbr('white_stucco', 1.8, (.80, .90, 1.), val=1.1))
    # 水：贴着台阶的一层，立面上是往上爬的水帘
    m = M('wat'); c = m.co('UV'); a = m.noise(m.scale(c, (26, 2.2, 1)), 1, 6, .62, .6); b_ = m.noise(m.scale(c, (7, 9, 1)), 1, 5, .6); h = m.math('ADD', a, m.math('MULTIPLY', b_, .5)); foam = m.ramp(m.math('MULTIPLY', a, m.math('ADD', b_, .5)), [(.50, (0, 0, 0)), (.74, (1, 1, 1))]); nr = m.bump(h, .9, .020); tp = m.n('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value = (.62, .86, .96, 1); gs = m.n('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value = .04; m.l(nr, gs.inputs['Normal']); lw = m.n('ShaderNodeLayerWeight', i_Blend=.42); m.l(nr, lw.inputs['Normal']); g = m.n('ShaderNodeMixShader'); m.l(m.math('MINIMUM', m.math('ADD', m.math('MULTIPLY', lw.outputs[0], 1.1), .10), .8), g.inputs[0]); m.l(tp.outputs[0], g.inputs[1]); m.l(gs.outputs[0], g.inputs[2]); w = m.n('ShaderNodeBsdfDiffuse'); w.inputs[0].default_value = (.93, .97, 1, 1); mx = m.n('ShaderNodeMixShader'); m.l(m.math('MULTIPLY', foam, .80), mx.inputs[0]); m.l(g.outputs[0], mx.inputs[1]); m.l(w.outputs[0], mx.inputs[2]); m.l(mx.outputs[0], m.o.inputs[0])
    pts = [(-3.0, .014), (-.02, .014)]
    for i in range(n): y0, z1 = i * tr, (i + 1) * rs; pts += [(y0 - .035, z1 - rs * .62), (y0 - .040, z1 - .02), (y0 - .012, z1 + .034), (y0 + .06, z1 + .020), (y0 + tr - .05, z1 + .014)]
    P = [Vector((0, *p)) for p in pts]; d = [0]; [d.append(d[-1] + (q - p).length) for p, q in zip(P, P[1:])]; NX, NY = 150, 1500; rn = np.random.default_rng(4); ys = np.interp(np.linspace(0, d[-1], NY), d, [p.y for p in P]); zs = np.interp(np.linspace(0, d[-1], NY), d, [p.z for p in P]); xs = np.linspace(-.86, .86, NX); f1 = np.cumsum(rn.normal(0, 1, NY)); f1 = np.convolve(f1, np.ones(90) / 90, 'same'); f1 = (f1 - f1.mean()) / (np.ptp(f1) + 1e-6); v = []; uv = []
    for j in range(NY):
        for x in xs: e = 1 - (abs(x) / .86) ** 8; v.append((x * (1 + .10 * f1[j]) * (.98 if ys[j] > -.1 else 1.2), ys[j] - .012 * math.sin(x * 21 + zs[j] * 9) * e, zs[j] + .010 * e * (1 + math.sin(x * 34 + j * .05)) - .02 * (1 - e))); uv.append((x, d[-1] * j / NY))
    f = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)]; me = bpy.data.meshes.new('wt'); me.from_pydata(v, [], f); u = me.uv_layers.new(); lv = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', lv); u.data.foreach_set('uv', np.asarray(uv, 'f4')[lv].ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(m.m); o = link(bpy.data.objects.new('wt', me)); o.visible_shadow = False
    # 往上飞的水珠
    gl = M('dp'); gl.bsdf((.95, .98, 1), .0, 0, None, Transmission_Weight=1., IOR=1.33); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); dr = bpy.context.object; dm = dr.data; dm.materials.append(gl.m); dm.polygons.foreach_set('use_smooth', [True] * len(dm.polygons)); bpy.data.objects.remove(dr); rr = random.Random(6)
    for k in range(420): i = rr.randrange(n); q = rr.uniform(.0018, .0075) * (1 if rr.random() < .8 else 1.6); o = link(bpy.data.objects.new('d', dm)); o.location = (rr.gauss(0, .45), i * tr + rr.uniform(-.10, .05), (i + 1) * rs + abs(rr.gauss(0, .13))); o.scale = (q, q, q * rr.uniform(1, 2))
    # 纸条
    t = text_img('note', ['医生说', '你没事'], (1200, 900), 270, 'sans7', gap=26, lead=1.35); mp = cloth_mat((.96, .95, .91), .15, t, (.01, .015, .03), name='note'); o = grid(.64, .48, 30, 24, lambda x, y: (x, y, .035 * math.sin(x * 6 + .5) + .03 * math.cos(y * 9)), mp); ul = o.data.uv_layers.new(); [setattr(ul.data[l.index], 'uv', (o.data.vertices[l.vertex_index].co.x / .64 + .5, o.data.vertices[l.vertex_index].co.y / .48 + .5)) for l in o.data.loops]; o.location = (-.10, tr * 3.2, rs * 4.2 + .10); o.rotation_euler = (.72, .05, .10)
    cam((.0, -2.15, 1.18), (0, 2.2, 1.50), 30); return dict(exposure=.2, look='AgX - Medium High Contrast', bounces=8)

def s_swing():
    """1:47 在原地绕几圈。铁链吊着的旋转秋千，衬衫两只袖子抓着链子"""
    reset(); sky('qwantani_dusk_2_puresky', 100, 1.55, 6, 1.5, (1.20, .86, 1.10)); sun(250, 16, 3.2, (1, .66, .56)); ir = steel(); me, L, r = lk(ir, .085, .055, .0082); wd, sp = pegs(); RT, Z = 3.0, 5.1; cr = paint((.93, .86, .80), .35, .10, 'cr'); pk = paint((.90, .26, .42), .32, .10, 'pk'); go = M('go'); go.bsdf((.85, .60, .32), .25, .9); bpy.ops.mesh.primitive_cylinder_add(radius=.34, depth=9, vertices=64, location=(0, 0, 2)); bpy.context.object.data.materials.append(pk); [setattr(p_, 'use_smooth', True) for p_ in bpy.context.object.data.polygons if len(p_.vertices) == 4]
    n = 14
    for k in range(n):       # 顶棚：一瓣红一瓣白的伞面
        a0, a1 = [2 * math.pi * (k + q) / n for q in (0, 1)]; v = []; K = 8
        for j in range(13): q = j / 12; R_ = .3 + (RT - .3) * q; z = Z + .95 * (1 - q) ** 1.5; v += [((R_ * (1 - .02 * math.sin(math.pi * i / K) * q)) * math.cos(a0 + (a1 - a0) * i / K), (R_ * (1 - .02 * math.sin(math.pi * i / K) * q)) * math.sin(a0 + (a1 - a0) * i / K), z - .06 * math.sin(math.pi * i / K) * q) for i in range(K + 1)]
        f = [(j * (K + 1) + i, j * (K + 1) + i + 1, (j + 1) * (K + 1) + i + 1, (j + 1) * (K + 1) + i) for j in range(12) for i in range(K)]; me_ = bpy.data.meshes.new('cn'); me_.from_pydata(v, [], f); me_.polygons.foreach_set('use_smooth', [True] * len(f)); me_.materials.append((cr, pk)[k % 2]); link(bpy.data.objects.new('cn', me_))
    ln = '在原地绕几圈什么都没改变·'; t = text_img('rim', [ln * 2], (12000, 420), 250, 'serif9', gap=150); m = M('rim'); ti = m.n('ShaderNodeTexImage'); ti.image = bpy.data.images.load(t); m.l(m.co('UV'), ti.inputs[0]); q = m.n('ShaderNodeMix', data_type='RGBA'); m.l(ti.outputs[0], q.inputs[0]); q.inputs[6].default_value = (.93, .87, .80, 1); q.inputs[7].default_value = (.42, .02, .08, 1); m.bsdf(q.outputs[2], .35)
    N = 256; v = []; f = []; hh = .46
    for i in range(N): a = 2 * math.pi * i / N; v += [(RT * 1.01 * math.cos(a), RT * 1.01 * math.sin(a), Z - hh), (RT * 1.01 * math.cos(a), RT * 1.01 * math.sin(a), Z + .04)]
    f = [(2 * i, 2 * ((i + 1) % N), 2 * ((i + 1) % N) + 1, 2 * i + 1) for i in range(N)]; mm = bpy.data.meshes.new('rm'); mm.from_pydata(v, [], f); u = mm.uv_layers.new()
    for i, p_ in enumerate(mm.polygons): [setattr(u.data[l], 'uv', q_) for l, q_ in zip(p_.loop_indices, ((i / N, 0), ((i + 1) / N, 0), ((i + 1) / N, 1), (i / N, 1)))]
    mm.polygons.foreach_set('use_smooth', [True] * N); mm.materials.append(m.m); rm = link(bpy.data.objects.new('rm', mm)); rm.rotation_euler = (0, 0, math.radians(-172))
    for z in (Z + .05, Z - hh): tube([(RT * 1.012 * math.cos(a), RT * 1.012 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 200)[:-1]], .028, go.m, 6, True)
    for k in range(n): a = 2 * math.pi * k / n; tube([(.3 * math.cos(a), .3 * math.sin(a), Z - .50), (RT * .98 * math.cos(a), RT * .98 * math.sin(a), Z - .10)], .022, cr)
    bs = paint((.95, .93, .90), .3, .05, 'seat'); CL = 2.75; th = math.radians(33); w = cloth_mat(seams=seams_img())
    for k in range(n):
        a = 2 * math.pi * (k + .5) / n - .20; e = Matrix.Rotation(a, 4, 'Z'); d = Vector((math.sin(th), 0, -math.cos(th)))
        me2, L2, r2 = me, L, r
        for s_ in (-.42, .42): p0 = e @ Vector((RT * .93, s_, Z - .40)); p1 = p0 + (e.to_3x3() @ d) * CL; chain([p0, p1], me2, L2, r2, .1, k)
        M4 = e @ Matrix.Translation(Vector((RT * .93, 0, Z - .40)) + d * CL) @ Matrix.Rotation(-th, 4, 'Y')
        for size, loc in (((.26, .90, .035), (0, 0, -.02)),): o = box(size, (0, 0, 0), bs, .008); o.matrix_world = M4 @ Matrix.Translation(loc)
        if k == 10:
            cp = cuff_points(72); o = get('swing', w); o.matrix_world = M4 @ Matrix.Translation((.02, 0, 1.42 - cp[0].z * .82)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Diagonal((.82, .82, .82, 1))
    cam((0, -9.0, 3.05), (.1, 0, 3.72), 35); return dict(exposure=-.35, look='AgX - Medium High Contrast')

def dune():
    m = M('dune'); g = m.n('ShaderNodeNewGeometry').outputs['Position']; a = m.noise(g, 1.4, 5, .55); b = m.noise(g, 420, 2, .7); c = m.noise(g, 22, 5, .6); m.bsdf(m.ramp(m.math('ADD', m.math('MULTIPLY', a, .55), m.math('MULTIPLY', b, .45)), [(.30, (.62, .43, .20)), (.70, (.84, .64, .36))]), .92, 0, m.bump(b, .55, .0016, m.bump(c, .22, .010))); return m.m
def s_sand():
    """2:10 正午沙滩。立着的字一个比一个埋得深"""
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 250, 1.1, 5, 1.25); sun(262, 24, 7.0, (1, .90, .74)); tx = '讨厌最后被掩埋'; rn = np.random.default_rng(3); NX, NY = 520, 420; X = np.linspace(-7, 7, NX); Y = np.linspace(-4.5, 26, NY) ; Y = -4.5 + 30.5 * np.linspace(0, 1, NY) ** 1.9; gx, gy = np.meshgrid(X, Y); gx = gx * (1 + np.maximum(0, gy) * .22)
    base = lambda x, y: .16 * np.sin(x * .42 + .5 * np.sin(y * .22) + 1) + .22 * np.sin(y * .30 + x * .10) * (y > 2) * np.clip((y - 2) / 6, 0, 1) + .06 * np.sin(x * 1.1 - y * .7)
    px = [-2.62 + .80 * i for i in range(7)]; dep = [.0, .05, .11, .20, .32, .46, .62]; Z = base(gx, gy)
    for x, q in zip(px, dep): Z += (.05 + .10 * q) * np.exp(-((gx - x + .12) / .55) ** 2 - ((gy - .16) / .42) ** 2) - .05 * np.exp(-((gx - x - .42) / .20) ** 2 - ((gy + .15) / .30) ** 2)
    Z += .0100 * np.sin(gy * 44 + 3.0 * np.sin(gx * 1.7) + 1.4 * np.sin(gx * 4.1 + gy * 2)) * np.exp(-np.maximum(0, gy) / 5)
    v = np.stack([gx, gy, Z], -1).reshape(-1, 3); f = [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)]; me = bpy.data.meshes.new('sd'); me.from_pydata(v.tolist(), [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(dune()); link(bpy.data.objects.new('sd', me))
    wt = paint((.03, .12, .42), .45, .10, 'let')
    for i, (c, x, q) in enumerate(zip(tx, px, dep)): z = float(base(np.array(x), np.array(0.))); o = text3d(c, 'serif9', 1.0, wt, (x, 0, z + .50 - q * 1.0), (math.pi / 2 - .04, 0, 0), .055, .004); o.rotation_euler = (math.pi / 2 - .05 - .05 * (i % 3), .03 * (-1) ** i * (i % 3), .04 * (-1) ** i)
    ir = steel(); mk, L, r = lk(ir); wd, sp = pegs(); P = [(1.0 + .055 * i, -.95 + .12 * math.sin(i * .21) + .004 * i, 0) for i in range(46)]; chain([(x, y, float(base(np.array(x), np.array(y))) + .012 - .05 * max(0, (i - 34) / 12)) for i, (x, y, _) in enumerate(P)], mk, L, r, .3); x, y = .93, -.96; peg((x, y, float(base(np.array(x), np.array(y))) + .015), wd, sp, .6, .075, 1.45)
    cam((-.22, -3.95, .98), (-.22, 0, .62), 25); return dict(exposure=-.45, look='AgX - Medium High Contrast')

def s_pool():
    """2:17 水底。阳光把水纹照在瓷砖上，衬衫慢慢往上浮"""
    reset((.20, .72, .82), 1.7); Z = 2.7; t = text_img('pool', ['我等着你', '回过头'], (2400, 1500), 420, 'serif9', gap=60, lead=1.25); ti = lambda ax, ov=None: pbr('long_white_tiles' if 0 else 'square_tiles_03', 1.2, (.62, .98, 1.), axis=ax, val=1.5, sat=.35, rough=.6, over=ov)
    grid(16, 26, 1, 1, lambda x, y: (x, y + 9, 0), ti('XY', (t, (.0, .06, .20), plane_uv(-.75, 2.35, 3.6, 2.25)))); box((16, .1, 4), (0, 15, 2), ti('XZ')); [box((.1, 26, 4), (sg * 4.4, 9, 2), ti('YZ')) for sg in (-1, 1)]
    for x in (-2.9, 2.9): grid(.26, 24, 1, 1, lambda a, y, x=x: (x + a, y + 9, .003), paint((.0, .08, .26), .4, .1, 'line'))
    # 水面：从下往上看
    m = M('sf'); c = m.co(); h = m.math('ADD', m.noise(c, 1.1, 4, .5, .6), m.math('MULTIPLY', m.noise(c, 4.2, 4, .5, .8), .30)); m.bsdf((.93, 1, 1), .02, 0, m.bump(h, 1., .22), Transmission_Weight=1., IOR=1.33); o = grid(16, 26, 1, 1, lambda x, y: (x, y + 9, Z), m.m); o.visible_shadow = False
    # 水纹光：太阳灯的颜色随位置变
    o = sun(196, 68, 15, (1, .97, .86), .12); m = M('cau'); c = m.co(); w = m.n('ShaderNodeTexNoise', i_Scale=1.1, i_Detail=2.); m.l(c, w.inputs['Vector']); ad = m.n('ShaderNodeVectorMath', operation='MULTIPLY_ADD'); m.l(w.outputs[1], ad.inputs[0]); ad.inputs[1].default_value = (.7,) * 3; m.l(c, ad.inputs[2]); S0 = None
    for sc, k in ((1.7, .06), (2.9, .05)):
        vo = m.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=sc); m.l(ad.outputs[0], vo.inputs['Vector']); q = m.math('DIVIDE', k, m.math('ADD', vo.outputs[0], k)); S0 = q if S0 is None else m.math('ADD', S0, q)
    tr = m.n('ShaderNodeBsdfTransparent'); m.l(m.ramp(S0, [(.30, (.20, .22, .22)), (1., (1, 1, 1))]), tr.inputs[0]); m.l(tr.outputs[0], m.o.inputs[0]); o = grid(16, 26, 1, 1, lambda x, y: (x, y + 9, Z + .02), m.m); [setattr(o, 'visible_' + q, False) for q in ('camera', 'diffuse', 'glossy', 'transmission')]
    m = M('vol'); v = m.n('ShaderNodeVolumeAbsorption'); v.inputs[0].default_value = (.30, .86, .93, 1); v.inputs[1].default_value = .13; m.l(v.outputs[0], m.o.inputs['Volume']); box((15.8, 25.8, Z - .03), (0, 9, Z / 2 + .005), m.m)
    w = cloth_mat((.93, .93, .91), seams=seams_img()); o = get('swim', w); o.rotation_euler = (.65, .30, -.35); o.location = (.85, 2.0, 1.62); ir = steel(); mk, L, r = lk(ir); chain(catenary((1.9, 1.2, .012), (1.55, 1.9, 1.35), .32, 60, .012), mk, L, r, .3); chain([(1.9 + .05 * i, 1.2 - .02 * i + .1 * math.sin(i * .3), .012) for i in range(40)], mk, L, r, .3)
    cam((-.1, -2.2, 1.72), (.06, 2.6, .92), 24); return dict(exposure=.55, look='AgX - Medium High Contrast', bounces=8)

def s_road():
    """1:39 钴蓝色的双向公路。一边什么事都没有，另一边整片海卷过来"""
    reset(); sky('kloofendal_48d_partly_cloudy_puresky', 20, .85, 5, 1.5, (.50, .74, 1.22)); sun(238, 34, 5.0, (1, .95, .88)); grid(26, 260, 1, 1, lambda x, y: (x, y + 120, 0), pbr('asphalt_02', 3.0, (.75, .85, 1.05), val=.9, rough=.75))
    wh, yl = paint((.80, .81, .80), .55, .25, 'lw'), paint((.90, .58, .06), .55, .22, 'ly'); q = lambda x, w, y0, y1, mt: grid(w, y1 - y0, 1, 1, lambda a, b_, x=x, y=(y0 + y1) / 2: (x + a, y + b_, .004), mt)
    for x in (-.14, .14): q(x, .12, -6, 220, yl)
    for x in (-7.2, 7.2): q(x, .15, -6, 220, wh)
    for x in (-3.65, 3.65): [q(x, .13, k * 9 - 3, k * 9 + 1.6, wh) for k in range(20)]
    gz = paint((.70, .73, .75), .35, .15, 'gz')
    for k in range(40): box((.10, .10, .8), (-8.0, k * 4 - 4, .4), gz)
    for z in (.50, .68): box((.05, 200, .11), (-7.93, 95, z), gz, .02)
    grid(80, 260, 1, 1, lambda x, y: (x - 53, y + 120, -.02), dune())
    # 门架和路牌
    Y0 = 17; Hs = 6.6
    for x in (-8.6, 1.4): tube([(x, Y0, 0), (x, Y0, Hs + 1.1)], .13, gz)
    for z in (Hs - .55, Hs + 1.0): tube([(-8.6, Y0, z), (1.4, Y0, z)], .07, gz)
    for k in range(10): tube([(-8.6 + k, Y0, Hs - .55 + 1.55 * (k % 2)), (-7.6 + k, Y0, Hs + 1.0 - 1.55 * (k % 2))], .035, gz)
    for x, w_, ls, px in ((-5.7, 4.5, ['我独自', '在状况外'], 300), (-1.0, 3.7, ['自顾自的', '相爱'], 270)):
        W0, H0 = int(w_ * 420), 1090; im = Image.new('L', (W0, H0), 0); d = ImageDraw.Draw(im); d.rounded_rectangle([26, 26, W0 - 26, H0 - 26], 50, outline=255, width=16); F = font('sans7', px)
        for j, c in enumerate(ls): d.text(((W0 - F.getlength(c)) / 2, 165 + j * (px + 90) - px * .16), c, font=F, fill=255)
        pth = f'{W}/sg{x}.png'; im.save(pth); m = M('sg'); t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(pth); m.l(m.co('UV'), t.inputs[0]); mx = m.n('ShaderNodeMix', data_type='RGBA'); m.l(t.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.012, .10, .50, 1); mx.inputs[7].default_value = (.90, .92, .92, 1); m.bsdf(mx.outputs[2], .35); hh = w_ * H0 / W0
        me = bpy.data.meshes.new('sg'); me.from_pydata([(-w_ / 2, 0, 0), (w_ / 2, 0, 0), (w_ / 2, 0, hh), (-w_ / 2, 0, hh)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', a) for i, a in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m.m); o = link(bpy.data.objects.new('sg', me)); o.location = (x, Y0 - .2, Hs - 1.0); box((w_, .08, hh), (x, Y0 - .14, Hs - 1.0 + hh / 2), gz)
    # 浪：截面是一条往左卷的曲线，沿着路往远处拉
    cp = [(3.2, -.15), (4.6, .12), (6.3, .75), (7.9, 2.0), (8.7, 3.8), (8.4, 5.7), (7.0, 7.1), (5.2, 7.6), (3.5, 7.1), (2.5, 6.1), (2.25, 5.3), (2.35, 5.9), (3.0, 7.2), (4.8, 8.5), (7.4, 8.9), (10.5, 8.2), (15, 6.0), (22, 3.8), (40, 2.5)]; cp = [cp[0]] + cp + [cp[-1]]; pr = []
    for i in range(1, len(cp) - 2):
        a, b_, c, d = [np.array(cp[i + k]) for k in (-1, 0, 1, 2)]
        for t in np.linspace(0, 1, 34, endpoint=False): pr.append(.5 * ((2 * b_) + (-a + c) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (-a + 3 * b_ - 3 * c + d) * t ** 3))
    pr = np.array(pr); NT = len(pr); ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]); NY = 620; ys = -9 + 160 * np.linspace(0, 1, NY) ** 1.7; tg = np.gradient(pr, axis=0); nm = np.stack([tg[:, 1], -tg[:, 0]], 1); nm /= np.linalg.norm(nm, axis=1)[:, None] + 1e-9
    rn = np.random.default_rng(8); T, Yg = np.meshgrid(ln, ys); D = np.zeros_like(T); ti = ln[int(NT * 10 / 18)]
    for k in range(60): fr = 10 ** rn.uniform(-.75, .75); an = rn.normal(0, .55); ph = rn.uniform(0, 6.3); D += .16 / fr ** .85 * np.sin(fr * (T * math.sin(an) + Yg * math.cos(an)) + ph + .6 * np.sin(fr * .4 * T + ph)) / 3.2
    D *= np.clip(T / 3, .15, 1); lip = np.exp(-((T - ti) / 1.3) ** 2); sc = .80 + .26 * np.sin(Yg * .045 + 1.1) + .05 * np.sin(Yg * .21); reach = 1 + .16 * np.sin(Yg * .13 + 2) ; rag = np.zeros_like(T)
    for k in range(70): fr = 10 ** rn.uniform(-.1, 1.35); fy, ft = fr * rn.uniform(.5, 1), fr * rn.normal(0, .7); rag += fr ** -.62 * np.sin(fy * Yg + ft * T + rn.uniform(0, 6.3) + 1.1 * np.sin(.31 * fy * Yg + rn.uniform(0, 6.3)))
    rag = lip * rag * .17
    Xg = 8 - (8 - pr[:, 0][None]) * reach * (.55 + .45 * sc) + nm[:, 0][None] * D; Zg = pr[:, 1][None] * sc + nm[:, 1][None] * D - .5 * rag * .8; Xg = Xg + .25 * rag; v = np.stack([Xg, Yg + .3 * D, Zg], -1).reshape(-1, 3); f = [(j * NT + i, j * NT + i + 1, (j + 1) * NT + i + 1, (j + 1) * NT + i) for j in range(NY - 1) for i in range(NT - 1)]
    me = bpy.data.meshes.new('wv'); me.from_pydata(v.tolist(), [], f); u = me.uv_layers.new(); lv = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', lv); u.data.foreach_set('uv', np.stack([ln[lv % NT], ys[lv // NT]], -1).astype('f4').ravel()); at = me.attributes.new('lip', 'FLOAT', 'POINT'); base = np.exp(-(T / 2.4) ** 2); at.data.foreach_set('value', np.clip(np.exp(-((T - ti) / 1.0) ** 2) * 1.0 + base * .9, 0, 1).astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True] * len(f))
    m = M('sea'); uv = m.co('UV'); lp = m.n('ShaderNodeAttribute', attribute_name='lip').outputs['Fac']; st = m.noise(m.scale(uv, (.16, 1.5, 1)), 1, 8, .68, 1.2); fi = m.noise(m.scale(uv, (.9, 2.6, 1)), 1.3, 8, .72, .8); vo = m.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=1.); m.l(m.scale(uv, (.8, 1.6, 1)), vo.inputs[0]); web = m.math('SUBTRACT', 1., m.math('MINIMUM', m.math('MULTIPLY', vo.outputs[0], 6.), 1.)); mk = m.math('ADD', m.math('ADD', m.math('MULTIPLY', st, .95), m.math('MULTIPLY', m.math('MULTIPLY', web, fi), .22)), m.math('MULTIPLY', lp, .42)); foam = m.ramp(mk, [(.585, (0, 0, 0)), (.70, (.55,) * 3), (.86, (1, 1, 1))])
    nr = m.bump(fi, .55, .10); nr = m.bump(m.noise(uv, 7, 6, .65), .35, .03, nr); w = m.n('ShaderNodeBsdfPrincipled'); w.inputs['Base Color'].default_value = (.004, .075, .36, 1); w.inputs['Roughness'].default_value = .09; w.inputs['IOR'].default_value = 1.4; m.l(nr, w.inputs['Normal']); tl = m.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.02, .34, .80, 1); m.l(nr, tl.inputs['Normal']); wt = m.n('ShaderNodeMixShader'); wt.inputs[0].default_value = .30; m.l(w.outputs[0], wt.inputs[1]); m.l(tl.outputs[0], wt.inputs[2]); fo = m.n('ShaderNodeBsdfPrincipled'); fo.inputs['Base Color'].default_value = (.90, .94, .98, 1); fo.inputs['Roughness'].default_value = .8; m.l(m.bump(fi, .9, .12), fo.inputs['Normal']); mx = m.n('ShaderNodeMixShader'); m.l(foam, mx.inputs[0]); m.l(wt.outputs[0], mx.inputs[1]); m.l(fo.outputs[0], mx.inputs[2]); 
    # 越靠近浪尖越碎：用噪声把面溶掉，剩下的交给水珠
    lt = m.n('ShaderNodeAttribute', attribute_name='tip').outputs['Fac']; br = m.math('ADD', m.math('MULTIPLY', m.noise(m.scale(uv, (1.6, 2.2, 1)), 1, 9, .78, 1.), .75), m.math('MULTIPLY', m.noise(uv, 9, 4, .7), .25)); k_ = m.ramp(m.math('SUBTRACT', m.math('MULTIPLY', lt, .62), m.math('MULTIPLY', br, .95)), [(0, (0, 0, 0)), (.05, (1, 1, 1))]); tr = m.n('ShaderNodeBsdfTransparent'); fx = m.n('ShaderNodeMixShader'); m.l(k_, fx.inputs[0]); m.l(mx.outputs[0], fx.inputs[1]); m.l(tr.outputs[0], fx.inputs[2]); m.l(fx.outputs[0], m.o.inputs[0]); a2 = me.attributes.new('tip', 'FLOAT', 'POINT'); a2.data.foreach_set('value', np.exp(-((T - ti) / .62) ** 2).astype('f4').ravel()); me.materials.append(m.m); link(bpy.data.objects.new('wv', me))
    # 浪尖甩出来的水沫
    it = int(NT * 10 / 18); g = np.random.default_rng(9); vv = v.reshape(NY, NT, 3)
    def emitv(n, i0, i1, sp, dx, dz, r0, r1):
        j = (NY * g.random(n) ** .8).astype(int).clip(0, NY - 1); i = (it + g.integers(i0, i1, n)) % NT; cl = .5 + .5 * np.sin(ys[j] * 2.3 + 2 * np.sin(ys[j] * .9)) ; a = np.abs(g.normal(0, 1, n)) * sp * (.35 + cl); P = vv[j, i] + g.normal(0, .09, (n, 3)); P[:, 0] -= a * dx * g.random(n); P[:, 2] += a * dz * g.uniform(-1, .45, n); return P, 10 ** g.uniform(math.log10(r0), math.log10(r1), n)
    L_ = [emitv(170000, -34, 20, .10, 1, .8, .0025, .011), emitv(60000, -20, 12, .75, 1, 1.5, .002, .008), emitv(1500, -20, 12, .9, 1, 1.5, .008, .017)]
    q_ = vv[(NY * g.random(40000) ** .8).astype(int).clip(0, NY - 1), g.integers(0, 60, 40000)] + np.abs(g.normal(0, .28, (40000, 3))) * (-1, .3, 1); L_.append((q_, 10 ** g.uniform(-2.7, -2.05, 40000))); P = np.concatenate([x for x, _ in L_]); R_ = np.concatenate([x for _, x in L_]); k = P[:, 2] > .005; P, R_ = P[k], R_[k]; n = len(P)
    ov = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], 'f4'); of = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]); VV = (P[:, None] + ov[None] * R_[:, None, None]).reshape(-1, 3); FF = (of[None] + 6 * np.arange(n)[:, None, None]).reshape(-1, 3)
    pm = bpy.data.meshes.new('sp'); pm.vertices.add(len(VV)); pm.vertices.foreach_set('co', VV.astype('f4').ravel()); pm.loops.add(FF.size); pm.loops.foreach_set('vertex_index', FF.astype('i4').ravel()); pm.polygons.add(len(FF)); pm.polygons.foreach_set('loop_start', np.arange(0, FF.size, 3, 'i4')); pm.update(calc_edges=True); pm.polygons.foreach_set('use_smooth', [True] * len(FF)); m = M('spray'); m.bsdf((.92, .95, .98), .6, 0, None, Emission_Strength=0); pm.materials.append(m.m); link(bpy.data.objects.new('sp', pm))
    cam((-1.7, -5.2, 1.75), (-.25, 14, 4.05), 21); return dict(exposure=.25, look='AgX - Medium High Contrast')

if __name__ == '__main__':
    n = sys.argv[1]
    if n == 'sim': reset(); t = time.time(); [get(k, None) for k in sys.argv[2:]]; print('SIM', *sys.argv[2:], round(time.time() - t, 1)); sys.exit()
    w, h, spp = [int(x) for x in (sys.argv[2:5] or (960, 540, 48))]; t = time.time(); kw = globals()['s_' + n]() or {}; os.makedirs(W + '/st', exist_ok=True); b = time.time() - t; render(f'{W}/st/{n}.png', w, h, spp, **{'look': 'AgX - Base Contrast', **kw}); print('TIME', n, 'build', round(b, 1), 'total', round(time.time() - t, 1))
