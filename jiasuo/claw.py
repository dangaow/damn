"""抓娃娃机里面。1 单位 = 5 厘米。python claw.py 宽 高 采样"""
from forge import *
import bright
R = .80; BX, BY = 8.2, 7.6; HD = {}      # HD：给动画用的把手
YL, CB_, RD, WH, MT = (.98, .56, .005), (.005, .055, .80), (.86, .055, .012), (.88, .87, .83), (.05, .55, .42)
def pile(n=235, seed=3):
    """物理模拟：扭蛋从上面倒下来，自己堆好"""
    f = f'{W}/sim/pile_{n}_{seed}.npz'
    if os.path.exists(f): d = np.load(f); return d['p'], d['q']
    s = bpy.context.scene; bpy.ops.rigidbody.world_add(); s.rigidbody_world.time_scale = 1.6; s.rigidbody_world.substeps_per_frame = 12; rn = random.Random(seed); ob = []; st = []
    def add(o, kind, shape):
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); b = o.rigid_body; b.collision_shape = shape; b.friction = .35; b.restitution = .12; b.use_margin = True; b.collision_margin = .0; o.select_set(False)
    for q, p in (((40, 40, 1), (0, 0, -.5)), ((1, 40, 60), (BX + .5, 0, 30)), ((1, 40, 60), (-BX - .5, 0, 30)), ((40, 1, 60), (0, BY + .5, 30)), ((40, 1, 60), (0, -BY - .5, 30)), ((.2, 4.6, 60), (4.4, BY - 2.2, 30)), ((4.0, .2, 60), (6.4, BY - 4.5, 30))): o = box(q, p); add(o, 'PASSIVE', 'BOX'); st.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=16, ring_count=8); me = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object)
    for i in range(n):
        o = link(bpy.data.objects.new('b', me)); L_ = i // 40
        while True:
            x, y = rn.uniform(-BX + 1, BX - 1), rn.uniform(-BY + 1, BY - 1)
            if not (x > 3.4 and y > BY - 5.5): break
        o.location = (x, y, 1.2 + L_ * 2.4 + rn.uniform(0, 1.6)); o.rotation_euler = [rn.uniform(0, 6.3) for _ in range(3)]; add(o, 'ACTIVE', 'SPHERE'); ob.append(o)
    s.frame_start = 1; s.frame_end = 170; s.rigidbody_world.point_cache.frame_end = 170
    for k in range(1, 171): s.frame_set(k)
    p = np.array([o.matrix_world.translation for o in ob]); q = np.array([o.matrix_world.to_quaternion() for o in ob]); np.savez(f, p=p, q=q); [bpy.data.objects.remove(o) for o in ob + st]; bpy.ops.rigidbody.world_remove(); return p, q
def rev(prof, mat, n=64, close=False):
    """轮廓绕 Z 轴转一圈"""
    v = [(r_ * math.cos(2 * math.pi * i / n), r_ * math.sin(2 * math.pi * i / n), z) for r_, z in prof for i in range(n)]; K = len(prof); f = [(j * n + i, j * n + (i + 1) % n, ((j + 1) % K) * n + (i + 1) % n, ((j + 1) % K) * n + i) for j in range(K if close else K - 1) for i in range(n)]; me = bpy.data.meshes.new('rv'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(mat); return me
def shell(up, mat, r=R, t=.034):
    """半个扭蛋壳：有厚度，合口处一圈小台阶"""
    a = np.linspace(.02, math.pi / 2, 26); o = [(r * math.sin(x), r * math.cos(x)) for x in a]; lip = [(r + .030, .0), (r + .030, -.075), (r + .006, -.080)] if up else [(r - .004, .0)]; i = [((r - t) * math.sin(x), (r - t) * math.cos(x)) for x in a[::-1]]; pr = o + ([(r + .030, .055)] if up else []) + lip + i
    if up: pr = o[:-1] + [(r + .004, .060), (r + .030, .050), (r + .030, -.070), (r + .004, -.074), (r - .002, -.01)] + i
    if not up: pr = [(x, -z) for x, z in pr]
    me = rev(pr, mat); me.update(); return me
def clear_mat(tint=(.97, .985, .985), rough=.015, ior=1.46):
    """透明塑料：有细划痕；影子和漫反射光线直接透过去，里面不会发黑"""
    m = M('clear'); c = m.co(); sc = m.noise(m.scale(c, (2, 30, 9)), 5, 4, .7); b = m.bsdf(tint, m.ramp(sc, [(.45, (rough,) * 3), (.75, (rough + .10,) * 3)]), 0, m.bump(m.noise(c, 3, 3), .04, .01), Transmission_Weight=1., IOR=ior); tr = m.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = tuple(x * .97 for x in tint) + (1,); lp = m.n('ShaderNodeLightPath'); mx = m.n('ShaderNodeMixShader'); m.l(m.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), mx.inputs[0]); m.l(b.outputs[0], mx.inputs[1]); m.l(tr.outputs[0], mx.inputs[2]); m.l(mx.outputs[0], m.o.inputs[0]); return m.m
def thin_mat(name='thin', tint=(.985, .995, .995), haze=.04, edge=.84):
    """薄壳透明塑料：光直接穿过去，只有表面反光；越斜越厚、越白；带细划痕"""
    m = M(name); c = m.co(); sc = m.noise(m.scale(c, (1.5, 34, 9)), 5, 5, .72); sm = m.noise(c, 3.5, 5, .6); lw = m.n('ShaderNodeLayerWeight', i_Blend=.50); fr = m.math('ADD', .045, m.math('MULTIPLY', m.math('POWER', lw.outputs[1], 5.), .85)); g = m.n('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (1, 1, 1, 1); m.l(m.ramp(sc, [(.45, (.03,) * 3), (.78, (.20,) * 3)]), g.inputs['Roughness']); m.l(m.bump(sm, .05, .01), g.inputs['Normal'])
    t = m.n('ShaderNodeBsdfTransparent'); cr = m.n('ShaderNodeMix', data_type='RGBA'); m.l(lw.outputs[1], cr.inputs[0]); cr.inputs[6].default_value = (*tint, 1); cr.inputs[7].default_value = tuple(x * edge for x in tint) + (1,); m.l(cr.outputs[2], t.inputs[0]); d = m.n('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.92, .95, .95, 1); a = m.n('ShaderNodeMixShader'); hz = m.math('ADD', m.math('MULTIPLY', m.ramp(sc, [(.56, (0, 0, 0)), (.74, (1, 1, 1))]), haze * 2.2), m.math('MULTIPLY', m.math('POWER', lw.outputs[1], 3.), .22)); m.l(m.math('ADD', hz, haze * .3), a.inputs[0]); m.l(t.outputs[0], a.inputs[1]); m.l(d.outputs[0], a.inputs[2])
    b = m.n('ShaderNodeMixShader'); lp = m.n('ShaderNodeLightPath'); m.l(m.math('MULTIPLY', m.math('MINIMUM', fr, .9), m.math('SUBTRACT', 1., m.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']))), b.inputs[0]); m.l(a.outputs[0], b.inputs[1]); m.l(g.outputs[0], b.inputs[2]); m.l(b.outputs[0], m.o.inputs[0]); return m.m
def plastic(col, name='pl'):
    """有色的那半：硬塑料，略透光，表面磨出很淡的雾"""
    m = M(name); c = m.co(); sc = m.noise(m.scale(c, (2, 26, 8)), 5, 5, .7); d = m.noise(c, 4, 6, .65); b = m.bsdf(m.ramp(d, [(.3, tuple(x * .88 for x in col)), (.7, col)]), m.ramp(sc, [(.40, (.13,) * 3), (.75, (.38,) * 3)]), 0, m.bump(sc, .05, .008), IOR=1.5); t = m.n('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*col, 1); mx = m.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .22; m.l(b.outputs[0], mx.inputs[1]); m.l(t.outputs[0], mx.inputs[2]); m.l(mx.outputs[0], m.o.inputs[0]); return m.m
def strip(path, wd, th, mat):
    """沿曲线扫出来的扁钢条（在 XZ 平面里走，宽度沿 Y）"""
    P = [Vector((x, 0, z)) for x, z in path]; v = []; prof = [(-.5, -.35), (-.42, -.5), (.42, -.5), (.5, -.35), (.5, .35), (.42, .5), (-.42, .5), (-.5, .35)]; K = len(prof)
    for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-t.z, 0, t.x)); k = 1 - .35 * (i / len(P)); v += [p + Vector((0, 1, 0)) * a * wd * k + n * b * th for a, b in prof]
    f = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(len(P) - 1) for j in range(K)] + [tuple(range(K))[::-1], tuple((len(P) - 1) * K + j for j in range(K))]; me = bpy.data.meshes.new('sp'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(mat); o = link(bpy.data.objects.new('sp', me)); o.modifiers.new('e', 'EDGE_SPLIT').split_angle = .7; return o
def spline(P, k=14):
    Q = [P[0]] + list(P) + [P[-1]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, d, e = [np.array(Q[i + j], float) for j in (-1, 0, 1, 2)]; out += [tuple(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3)) for u in np.linspace(0, 1, k, endpoint=False)]
    return out + [tuple(P[-1])]
def claw(z0, spin=.35, cx=0, cy=0):
    """爪子：z0 是底座下沿的高度"""
    st = steel_mat('clawsteel', (.46, .48, .52)); ed = steel_mat('clawedge', edge=True); rb = paint((.02, .02, .022), .7, 0, 'rub'); e = link(bpy.data.objects.new('claw', None)); e.location = (cx, cy, z0); e.rotation_euler = (0, 0, spin); L = []
    L.append(link(bpy.data.objects.new('hub', rev([(.0, 1.30), (.16, 1.30), (.18, 1.26), (.18, 1.08), (.52, 1.04), (.60, .98), (.60, .30), (.66, .27), (.66, .10), (.60, .06), (.42, .0), (.0, .0)], st))))
    for z in (.92, .40): L.append(tube([(.605 * math.cos(a), .605 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 80)[:-1]], .022, ed, 5, True))
    P = [(.44, .10), (.84, .05), (1.08, -.30), (1.14, -.92), (1.03, -1.48), (.74, -1.90), (.46, -2.08)]
    for k in range(3):
        g0 = link(bpy.data.objects.new('arm0', None)); g0.parent = e; g0.rotation_euler = (0, 0, k * 2 * math.pi / 3); pv = link(bpy.data.objects.new('pivot', None)); pv.parent = g0; pv.location = (.60, 0, .08); g = link(bpy.data.objects.new('arm', None)); g.parent = pv; g.location = (-.60, 0, -.08); HD.setdefault('arms', []).append(pv); a = strip(spline(P), .27, .07, st); a.parent = g; b = strip(spline(P)[-16:], .33, .12, rb); b.parent = g; b.scale = (1.0, 1.2, 1.0)
        bpy.ops.mesh.primitive_cylinder_add(radius=.11, depth=.46, vertices=28, location=(.60, 0, .08), rotation=(math.pi / 2, 0, 0)); c = bpy.context.object; c.data.materials.append(ed); m = c.modifiers.new('b', 'BEVEL'); m.width = .02; c.parent = g
    L.append(tube([(.17 * math.cos(a), 0, 1.44 + .17 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)[:-1]], .055, ed, 6, True))
    for o in L: o.parent = e
    return e
def cuff_piece(loc, rot, sc=1.):
    """一截衬衫袖口：带扣子和缝线"""
    n, k = 220, 80; v = []; rn = random.Random(2)
    for j in range(k):
        t = j / (k - 1)
        for i in range(n):
            a = 2 * math.pi * i / n; w = (.05 + .20 * t) * (.5 * math.sin(3 * a + 1 + 2 * t) + .35 * math.sin(5 * a + 4 * t + 2) + .3 * math.sin(8 * a - 3 * t)) * min(1, t * 3); u = max(0, (t - .30) / .70); pl = math.exp(-((t - .36) / .17) ** 2) * .055 * math.sin(26 * a + 2 * math.sin(3 * a)) * (t > .285); fo = u * (.10 * mn.noise(Vector((2.2 * math.cos(a), 2.2 * math.sin(a), 3.2 * t))) + .05 * mn.noise(Vector((5 * math.cos(a), 5 * math.sin(a), 6 * t + 4)))) * 2.2; q = .43 * (1 + w * .30 + pl + fo) * (1 + .10 * u) + (.012 if t < .29 else 0); v.append((q * math.cos(a), q * .60 * math.sin(a) + .16 * u * u, -.42 + .95 * t - .06 * math.sin(2 * a) * t + .05 * mn.noise(Vector((3 * math.cos(a), 3 * math.sin(a), 9))) * u))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)]; me = bpy.data.meshes.new('cf'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); m = M('cot'); c = m.co(); sp = m.n('ShaderNodeSeparateXYZ'); m.l(c, sp.inputs[0]); an = m.math('ARCTAN2', sp.outputs[1], sp.outputs[0]); st = m.ramp(m.math('FRACT', m.math('MULTIPLY', an, 7.)), [(.0, (.08, .20, .62)), (.20, (.08, .20, .62)), (.24, (.90, .90, .88)), (.97, (.90, .90, .88))]); m.bsdf(st, .88, 0, m.bump(m.noise(c, 120, 2), .14, .004), Sheen_Weight=.2); me.materials.append(m.m); o = link(bpy.data.objects.new('cf', me)); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .022; o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3
    th = paint((.62, .63, .66), .8, 0, 'thread')
    for z in (-.385, -.165): q = tube([(.452 * math.cos(a), .452 * .58 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 90)[:-1]], .0045, th, 2, True); q.parent = o
    bpy.ops.mesh.primitive_cylinder_add(radius=.062, depth=.025, vertices=32, location=(.10, -.262, -.26), rotation=(math.pi / 2, 0, .12)); b = bpy.context.object; b.data.materials.append(paint((.80, .78, .70), .2, .05, 'btn')); mm = b.modifiers.new('b', 'BEVEL'); mm.width = .008; b.parent = o
    return o
def grp(objs, loc, rot=(0, 0, 0), sc=1.):
    e = link(bpy.data.objects.new('g', None)); 
    for o in objs: b = o.matrix_world.copy() if o.rotation_mode else o.matrix_world; o.parent = e
    e.location = loc; e.rotation_euler = rot; e.scale = (sc,) * 3; return e
def contents(kind, p, rn):
    """扭蛋里的东西：按重力躺在底部，不跟着壳转"""
    x, y, z = p; a = rn.uniform(0, 6.3)
    if kind == 'pencil':
        c = [(.93, .30, .02), (.02, .16, .55), (.04, .34, .20)][rn.randrange(3)]; h1 = bright.halfpencil(.042, c, rn.randrange(40)); h2 = bright.halfpencil(.034, c, rn.randrange(40), True); 
        for h, dz, da, dx in ((h1, -.42, a, -.02), (h2, -.30, a + 1.1, .02)): h.scale = (24,) * 3; h.location = (x - .50 * math.cos(da) + dx, y - .50 * math.sin(da), z + dz); h.rotation_euler = (rn.uniform(0, 1), rn.uniform(-.12, .12), da)
    elif kind == 'sand':
        r = R - .05; n = 40; k = 14; h0 = -.22; rr = math.sqrt(r * r - h0 * h0); v = []; f = []
        for j in range(k + 1):
            for i in range(n): q = rr * j / k; t = 2 * math.pi * i / n; v.append((q * math.cos(t), q * math.sin(t), h0 + .13 * (1 - (j / k) ** 1.4) + .03 * math.sin(3 * t) * (j / k) * (1 - j / k) * 3))
        for j in range(1, 10):
            ph = j / 9 * (math.pi / 2 + math.asin(-h0 / r) * -1); zz = h0 + (-r - h0) * (j / 9) ** .6; q = math.sqrt(max(0, r * r - zz * zz)); v += [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), zz) for i in range(n)]
        f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k + 9) for i in range(n)]; me = bpy.data.meshes.new('sa'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(bpy.data.materials.get('dune') or bright.dune()); o = link(bpy.data.objects.new('sa', me)); o.location = p
    elif kind == 'chain':
        P = [(x + .46 * math.cos(a + t * 5.0) * (1 - .35 * t), y + .46 * math.sin(a + t * 5.0) * (1 - .35 * t), z - .50 + .30 * t) for t in np.linspace(0, 1, 60)]; iron_chain(P, .37, .235, .033, 2, rn.randrange(9), bpy.data.materials.get('rawiron'), .02)
    elif kind == 'slip':
        n = 60; v = []; w = .17
        for i in range(n): t = i / (n - 1) * 8.5; q = .10 + .030 * t; v += [(q * math.cos(t), -w * 1.6, q * math.sin(t)), (q * math.cos(t), w * 1.6, q * math.sin(t))]
        me = bpy.data.meshes.new('pp'); me.from_pydata(v, [], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)]); me.polygons.foreach_set('use_smooth', [True] * (n - 1)); me.materials.append(bpy.data.materials.get('slip') or cloth_mat((.93, .92, .87), .25, name='slip')); o = link(bpy.data.objects.new('pp', me)); o.location = (x, y, z - .38); o.rotation_euler = (rn.uniform(-.2, .2), 0, a)
    elif kind == 'cuff': cuff_piece((x, y, z - .02), (1.05, .30, rn.uniform(-.7, .7)), 1.02)
def scene():
    reset((1, .98, .95), .42); os.makedirs(W + '/sim', exist_ok=True); p, q = pile(); print('PILE', len(p), 'top', round(float(np.percentile(p[:, 2], 98)), 2)); rn = random.Random(12); raw_iron(); cl = thin_mat(); cols = [YL, CB_, RD, WH, MT]; pls = [plastic(c, f'pl{i}') for i, c in enumerate(cols)]; UP = shell(True, cl); DN = [shell(False, m) for m in pls]
    C = Vector((-.75, -6.75, 5.75)); hero = Vector((.15, .75, 0)); top = float(np.percentile(p[:, 2], 98)); hz = top + 2.0
    def cap(loc, quat, ci, kind):
        e = link(bpy.data.objects.new('capE', None)); e.location = loc; e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = quat; t_ = link(bpy.data.objects.new('capT', None)); t_.location = loc
        for me in (UP, DN[ci]): o = link(bpy.data.objects.new('cap', me)); o.parent = e
        if kind:
            old = set(bpy.data.objects); contents(kind, Vector((0, 0, 0)), rn)
            for o in [o for o in bpy.data.objects if o not in old and o.parent is None]: o.parent = t_
        return e, t_
    kinds = ['pencil', 'cuff', 'chain', 'sand', 'pencil', 'slip', 'sand']; k = 0
    for ix_, (a, b) in enumerate(zip(p, q)):
        if (Vector(a) - C).length < 1.55: continue
        see = a[2] > top - 2.6; ci = rn.choices(range(5), (1, 3, 2, 2.4, 1.2))[0]; HD.setdefault('caps', {})[ix_] = cap(Vector(a), Quaternion(b), ci, kinds[k % 7] if see else None); k += see
    # 爪子和它抓着的那一颗
    HD['hero'] = cap(Vector((hero.x, hero.y, hz)), Quaternion((0, 1, 0), .28) @ Quaternion((1, 0, 0), 1.18), 2, None); cu = HD['cuff'] = cuff_piece((.02, -.06, .02), (.42, .50, .30), 1.04); cu.parent = HD['hero'][1]; HD['hz'] = hz; HD['xy'] = (hero.x, hero.y); HD['claw'] = claw(hz + 1.36, math.pi / 2, hero.x, hero.y); L, Wd, r = .74, .47, .066; zc = hz + 1.36 + 1.61 - .055; HD['chain'] = iron_chain([(hero.x, hero.y, zc + .5 * i) for i in range(30)], L, Wd, r, 5, 3, bpy.data.materials['rawiron'])
    # 机器：黄漆的框，三面玻璃
    yl = paint(YL, .30, .10, 'ylw'); H = 19.; al = steel_mat('alu', (.62, .63, .65)); lamp = emit((1, .97, .90), 1.6, 'lamp'); gl = thin_mat('pane', (.97, .99, .985), .006, .9)
    for s_, l_ in (((2 * BX + 2, 2 * BY + 2, .3), (0, 0, H + .15)), ((2 * BX, 2 * BY, .3), (0, 0, -.15)), ((2 * BX, .7, 3.4), (0, BY + .2, 1.7)), ((.7, 2 * BY, 3.4), (-BX - .2, 0, 1.7)), ((.7, 2 * BY, 3.4), (BX + .2, 0, 1.7))): box(s_, l_, yl, .05)
    for sx in (-1, 1): box((1.0, 1.0, H), (sx * (BX + .1), BY + .1, H / 2), yl, .12); box((.16, .10, H - 5), (sx * (BX - .55), BY - .50, H / 2 + 2), lamp, .04)
    box((2 * BX, .08, H), (0, BY + .1, H / 2), gl); [box((.08, 2 * BY, H), (sx * (BX + .1), 0, H / 2), gl) for sx in (-1, 1)]
    ac = thin_mat('acr', (.92, .98, .97), .02, .75); box((.14, 4.4, 7.4), (4.4, BY - 2.2, 3.7), ac, .02); box((3.8, .14, 7.4), (6.3, BY - 4.5, 3.7), ac, .02); box((3.6, 4.0, .05), (6.3, BY - 2.3, .06), paint((.004, .004, .006), .8, 0, 'hole'))
    # 外面：一排一排的抓娃娃机，全虚掉
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=16, ring_count=10); bl = []; sm = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); sm.polygons.foreach_set('use_smooth', [True] * len(sm.polygons))
    for c in cols: q_ = sm.copy(); q_.materials.append(paint(c, .3, 0, 'b')); bl.append(q_)
    inner = [((.93, .92, .86), 1.0), (CB_, 1.5), (YL, .9), ((.90, .93, .92), 1.0), (MT, 1.3), (CB_, 1.5), (YL, .9)]; fr = [CB_, YL, WH, RD, CB_, WH, MT]
    for row, (y0, n0) in enumerate(((21, 5), (43, 7))):
        for i in range(n0):
            x = (i - (n0 - 1) / 2) * 19.5 + (4 if row else -3); j = (i + row * 3) % 7; cp, e_ = inner[j]; box((17, .3, 18), (x, y0 + 14, 11), emit(cp, e_ * .55, 'in')); f_ = paint(fr[j], .35, 0, 'fr'); box((18.6, 16, 5), (x, y0 + 7, 2.5 - 3), f_, .1); box((18.6, 16, 3.2), (x, y0 + 7, 21), f_, .1); [box((1.1, 1.1, 20), (x + sx * 8.7, y0, 11), f_, .1) for sx in (-1, 1)]; box((15, .3, 1.0), (x, y0 - .6, 21), emit((1, .95, .82), 2.2, 'sg'))
            rr = random.Random(j + row * 9)
            for a, b in list(zip(p, q))[::2 if row else 1]:
                if a[1] < 1 or a[2] > 1.5: o = link(bpy.data.objects.new('o', bl[rr.randrange(5)])); o.location = (x + a[0] * (1 if rr.random() < .5 else -1), y0 + 7 + a[1], a[2] + 2)
            xx, zz = x + rr.uniform(-4, 4), 11.5 + rr.uniform(-2.5, 2.5); tube([(xx, y0 + 7, 20), (xx, y0 + 7, zz + 1)], .18, al); o = link(bpy.data.objects.new('cw', bpy.data.objects['hub'].data)); o.location = (xx, y0 + 7, zz); o.scale = (1.8,) * 3; [strip([(xx + sx * a_, zz + b_) for a_, b_ in P_], .5, .2, al).location.__setitem__(1, y0 + 7) for sx in (-1, 1) for P_ in [spline([(.8, .1), (1.9, 0), (2.4, -1.2), (2.2, -3.0), (1.0, -4.0)])]]
    grid(300, 200, 1, 1, lambda x, y: (x, y + 60, -14), paint((.55, .57, .60), .25, .2, 'flr'))
    area((0, -.5, H - .3), (0, 0, 0), 11, 9, 1050, (1, .97, .92)); area((-5.5, -5, H - 1), (hero.x, hero.y, hz), .7, .7, 900, (1, .96, .88)); area((C.x + 3, C.y - .6, C.z + 3), (0, 0, top), 3, 2, 60, (.85, .92, 1)); area((0, 30, 40), (0, 24, 0), 60, 30, 9000, (1, .98, .95))
    cam(C, (.05, 1.2, C.z + .55), 19, .13, (hero.x, hero.y - .8, hz))
if __name__ == '__main__':
    w, h, spp = map(int, sys.argv[1:4]); t = time.time(); scene(); print('BUILD', round(time.time() - t, 1)); s = bpy.context.scene; render(W + '/st/claw.png', w, h, spp, exposure=.50, look='STD', bounces=14) if spp else None; print('TIME', round(time.time() - t, 1))
