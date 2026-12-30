"""锻铁链：每一环单独变形，有焊口、锻打坑、咬合处的磨痕。python forge.py 宽 高 采样"""
from style import *
from mathutils import noise as mn
def forged_link(L=.74, Wd=.47, r=.066, seed=0, mat=None, n=220, k=44):
    rn = random.Random(seed); so = Vector((rn.uniform(0, 90), rn.uniform(0, 90), rn.uniform(0, 90))); Wd *= rn.uniform(.975, 1.025); R = Wd / 2 - r; H = L / 2 - r - R; per = 4 * H + 2 * math.pi * R; weld = rn.uniform(-.25, .25) * H; V = []; wear = []; weldA = []
    for i in range(n):
        s = per * i / n
        if s < 2 * H: p = Vector((-H + s, R, 0)); t = Vector((1, 0, 0))
        elif s < 2 * H + math.pi * R: a = (s - 2 * H) / R; p = Vector((H + R * math.sin(a), R * math.cos(a), 0)); t = Vector((math.cos(a), -math.sin(a), 0))
        elif s < 4 * H + math.pi * R: p = Vector((H - (s - 2 * H - math.pi * R), -R, 0)); t = Vector((-1, 0, 0))
        else: a = (s - 4 * H - math.pi * R) / R; p = Vector((-H - R * math.sin(a), -R * math.cos(a), 0)); t = Vector((-math.cos(a), math.sin(a), 0))
        out = Vector((-t.y, t.x, 0)); p = p + Vector((0, 0, .010 * r / .066 * mn.noise(p * 5 + so))); end = max(0, (abs(p.x) - H) / R) if abs(p.x) > H else 0
        dw = (p.x - weld) if p.y > 0 and abs(p.x) < H + .02 else 9
        for j in range(k):
            th = 2 * math.pi * j / k; nn = out * math.cos(th) + Vector((0, 0, 1)) * math.sin(th); q = p + nn * r
            big = mn.noise(q * (1.1 / r * .30) + so); mid = mn.noise(q * (1.1 / r * .85) + so * 1.7); ham = mn.voronoi(q * (.62 / r) + so)[0]; f = min(ham[0], .55) / .55; tiny = mn.fractal(q * (2.6 / r) + so, .8, 2.1, 4)
            h = 1 + .055 * big + .030 * mid - .060 * (1 - f) ** 2 + .008 * tiny; pit = mn.noise(q * (2.0 / r) + so * 3); h -= .10 * max(0, pit - .30) * 2.2
            inner = max(0, -math.cos(th)); c = end ** 3 * inner ** 1.5; h -= .085 * c                      # 咬合处磨掉一点
            b = math.exp(-(dw / (.30 * r)) ** 2); lip = math.exp(-((abs(dw) - .42 * r) / (.09 * r)) ** 2); h += .10 * b * (1 + .5 * mid + .5 * math.sin(th * 9 + so.x) * .35) - .035 * lip
            V.append(p + nn * r * h); wear.append(min(1, 1.25 * c + .55 * max(0, big * .8 + mid * .5 + (f - .75) * .9) * (.35 + end * .5) + .25 * max(0, math.cos(th)) ** 6 * end)); weldA.append(max(b, lip))
    F = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]; me = bpy.data.meshes.new('fl'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F))
    for nm, d in (('wear', wear), ('weld', weldA)): a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', d)
    me.materials.append(mat); return me
def raw_iron():
    m = M('rawiron'); c = m.co(); ri = m.n('ShaderNodeObjectInfo').outputs['Random']; sh = m.n('ShaderNodeVectorMath', operation='ADD'); cb = m.n('ShaderNodeCombineXYZ'); m.l(m.math('MULTIPLY', ri, 37.), cb.inputs[0]); m.l(c, sh.inputs[0]); m.l(cb.outputs[0], sh.inputs[1]); c = sh.outputs[0]
    A = lambda n: m.n('ShaderNodeAttribute', attribute_name=n).outputs['Fac']; g = m.n('ShaderNodeNewGeometry').outputs['Pointiness']; a = m.noise(c, 7, 8, .68); b = m.noise(c, 46, 7, .72); f = m.noise(c, 190, 4, .7); sc = m.noise(m.scale(c, (4, 60, 60)), 4, 5, .7)
    edge = m.ramp(g, [(.505, (0, 0, 0)), (.56, (1, 1, 1))]); wr = m.math('ADD', m.math('MULTIPLY', A('wear'), 1.15), m.math('MULTIPLY', edge, .30)); wr = m.math('ADD', wr, m.math('MULTIPLY', m.math('SUBTRACT', b, .5), .95)); wr = m.math('ADD', wr, m.math('MULTIPLY', m.math('SUBTRACT', sc, .5), .55)); W_ = m.ramp(wr, [(.42, (0, 0, 0)), (.60, (.30,) * 3), (.95, (.85,) * 3)])
    low = m.ramp(g, [(.44, (1, 1, 1)), (.495, (0, 0, 0))]); rs = m.math('ADD', m.math('MULTIPLY', low, .35), m.math('ADD', m.math('MULTIPLY', a, .72), m.math('MULTIPLY', A('weld'), .07))); R_ = m.ramp(m.math('ADD', rs, m.math('MULTIPLY', m.math('SUBTRACT', b, .5), .5)), [(.50, (0, 0, 0)), (.66, (1, 1, 1))])
    ox = m.ramp(b, [(.32, (.055, .056, .062)), (.66, (.155, .156, .165))]); ru = m.ramp(f, [(.32, (.030, .013, .008)), (.68, (.135, .055, .024))]); br = m.ramp(sc, [(.3, (.42, .42, .43)), (.7, (.72, .71, .69))])
    def mix(fac, x, y): q = m.n('ShaderNodeMix', data_type='RGBA'); m.l(fac, q.inputs[0]); m.l(x, q.inputs[6]); m.l(y, q.inputs[7]); return q.outputs[2]
    inv = lambda x: m.math('SUBTRACT', 1., x); col = mix(W_, mix(m.math('MULTIPLY', R_, .75), ox, ru), br); met = m.math('MAXIMUM', W_, m.math('MULTIPLY', inv(R_), .96)); ro = m.math('ADD', m.math('MULTIPLY', inv(W_), m.math('ADD', m.math('ADD', .27, m.math('MULTIPLY', b, .38)), m.math('MULTIPLY', R_, .40))), m.math('MULTIPLY', W_, m.math('ADD', .16, m.math('MULTIPLY', sc, .26))))
    n = m.bump(f, .10, .0012); n = m.bump(b, .30, .0045, n); n = m.bump(sc, .08, .0015, n); n = m.bump(m.noise(c, 17, 4, .5), .35, .010, n); m.bsdf(col, ro, met, n); return m.m
def iron_chain(pts, L=.74, Wd=.47, r=.066, kinds=5, seed=1, mat=None, gap=.02):
    mat = mat or raw_iron(); ms = [forged_link(L, Wd, r, seed * 10 + i, mat) for i in range(kinds)]; o = chain(pts, ms[0], L, r, .14, seed, gap * r, .80); rn = random.Random(seed)
    for i, q in enumerate(o): q.data = ms[(i * 2 + rn.randrange(2)) % kinds]; q.matrix_world = q.matrix_world @ Matrix.Rotation(rn.choice((0, math.pi)), 4, 'X') @ Matrix.Rotation(rn.choice((0, math.pi)), 4, 'Z')
    return o
def check(obs, L, Wd, r):
    """相邻两环：铁不能插进铁里；中心线必须真的互相套住（环绕数 ±1）"""
    from mathutils.bvhtree import BVHTree
    H, R = L / 2 - Wd / 2, Wd / 2 - r; q = np.linspace(0, 1, 60, endpoint=False); a = math.pi * q; o = np.ones(60)
    ln = np.concatenate([np.stack([-H + 2 * H * q, R * o, 0 * o], 1), np.stack([H + R * np.sin(a), R * np.cos(a), 0 * o], 1), np.stack([H - 2 * H * q, -R * o, 0 * o], 1), np.stack([-H - R * np.sin(a), -R * np.cos(a), 0 * o], 1)]); C = []; T = []
    bpy.context.view_layer.update()
    for x in obs: M_ = np.array(x.matrix_world); C.append(ln @ M_[:3, :3].T + M_[:3, 3]); T.append(BVHTree.FromPolygons([x.matrix_world @ v.co for v in x.data.vertices], [tuple(p.vertices) for p in x.data.polygons]))
    hit = []; lk = []; dm = []
    for i in range(len(obs) - 1):
        A, B = C[i], C[i + 1]; dA, dB = np.roll(A, -1, 0) - A, np.roll(B, -1, 0) - B; r_ = (A + dA / 2)[:, None] - (B + dB / 2)[None]; n = np.linalg.norm(r_, axis=2); lk.append(round(float((np.einsum('ijk,ijk->ij', r_, np.cross(dA[:, None], dB[None])) / n ** 3).sum() / 4 / math.pi), 2)); hit.append(len(T[i].overlap(T[i + 1]))); dm.append(round(float(n.min()) / (2 * r), 2))
    print('CHECK 环绕数', lk, '| 相交面数', hit, '| 最近中心距/铁粗', dm)
if __name__ == '__main__':
    w, h, spp = map(int, sys.argv[1:4]); t = time.time(); reset(); studio((.0, .014, .70), (.006, .07, 1.), 'docklands_02', 60, .75, .4)
    ob = iron_chain(catenary((-2.6, .5, .95), (2.4, -.75, -.42), .22, 90)); check(ob, .74, .47, .066); area((-3.4, -.9, 2.6), (0, 0, 0), .22, .22, 430, (1, .95, .87)); area((2.6, 1.6, 2.0), (0, 0, 0), .22, 1.8, 330, (.80, .90, 1)); area((1.6, -3.4, -.6), (0, 0, 0), 1.6, .12, 60, (1, 1, 1)); area((-1.5, -3.6, .3), (0, 0, 0), .10, 2.2, 60, (1, 1, 1))
    if spp == 0: sys.exit()
    cam((.15, -3.1, .25), (-.02, 0, .06), 62, 5.6, (.1, -.12, .1)); render(W + '/st/link.png', w, h, spp, exposure=.35, look='AgX - Medium High Contrast'); print('TIME', round(time.time() - t, 1))
