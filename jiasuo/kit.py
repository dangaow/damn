"""明亮版场景的公用件：实拍天空、实拍材质、布料模拟（床单、衬衫）。素材来自 Poly Haven (CC0)，放在 $JS_PH。"""
from lib import *
import numpy as np, hashlib
from mathutils.geometry import delaunay_2d_cdt
PH = os.environ.get('JS_PH', W + '/ph')

def sky(name, rot=0, st=1.0, clamp=6., sat=1.25, tint=(1, 1, 1), el=0):
    """实拍天空当光源。rot 是绕 Z 转的角度"""
    s = bpy.context.scene; nt = s.world.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); b = nt.nodes.new('ShaderNodeBackground'); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{PH}/h/{name}.hdr'); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); mn = nt.nodes.new('ShaderNodeVectorMath'); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = (clamp,) * 3; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; ml = nt.nodes.new('ShaderNodeVectorMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = tint; mp.inputs['Rotation'].default_value[0] = math.radians(el); nt.links.new(e.outputs[0], mn.inputs[0]); nt.links.new(mn.outputs[0], hs.inputs['Color']); nt.links.new(hs.outputs[0], ml.inputs[0]); nt.links.new(ml.outputs[0], b.inputs[0]); b.inputs[1].default_value = st; nt.links.new(b.outputs[0], o.inputs[0]); return b
def sun(az, el, power=4, col=(1, .95, .86), size=.6):
    """az：太阳在哪个方位（度，0 = +Y，顺时针），el：高度角"""
    a, e = math.radians(az), math.radians(el); d = -Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = col; l.angle = math.radians(size); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o

def pbr(name, size=2.0, tint=(1, 1, 1), bump=1., rough=1., sat=1., val=1., axis='XY', over=None, wet=0, coat=0):
    """实拍材质，按米铺；over=(图, 颜色, 坐标节点函数) 把字印在表面"""
    m = M(name); g = m.n('ShaderNodeNewGeometry').outputs['Position']; sp = m.n('ShaderNodeSeparateXYZ'); m.l(g, sp.inputs[0]); cb = m.n('ShaderNodeCombineXYZ'); m.l(sp.outputs['XYZ'.index(axis[0])], cb.inputs[0]); m.l(sp.outputs['XYZ'.index(axis[1])], cb.inputs[1]); uv = m.scale(cb.outputs[0], (1 / size,) * 3)
    def tex(s, data=True):
        t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{PH}/t/{name}_{s}.jpg', check_existing=True); m.l(uv, t.inputs[0])
        if data: t.image.colorspace_settings.name = 'Non-Color'
        return t.outputs[0]
    hs = m.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val; m.l(tex('d', False), hs.inputs['Color']); mx = m.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; m.l(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); col = mx.outputs[2]
    if over:
        img, ink, k = over; t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(img); m.l(k(m, sp.outputs), t.inputs[0]); wr = m.math('MULTIPLY', t.outputs[0], m.ramp(m.noise(g, 26, 6, .7), [(.30, (.45,) * 3), (.46, (1, 1, 1))])); q = m.n('ShaderNodeMix', data_type='RGBA'); m.l(wr, q.inputs[0]); m.l(col, q.inputs[6]); q.inputs[7].default_value = (*ink, 1); col = q.outputs[2]
    nm = m.n('ShaderNodeBump', i_Strength=.6 * bump, i_Distance=.01 * size); m.l(tex('h'), nm.inputs['Height']); b = m.bsdf(col, m.math('MULTIPLY', tex('r'), rough), 0, nm.outputs[0])
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .05
    return m.m
def plane_uv(cx, cy, w, h, a='X', b='Y', fx=1):
    """表面印字用的坐标：以 (cx,cy) 为中心，w×h 米"""
    def k(m, xyz):
        u = m.math('ADD', m.math('MULTIPLY', m.math('SUBTRACT', xyz['XYZ'.index(a)], cx), fx / w), .5); v = m.math('ADD', m.math('DIVIDE', m.math('SUBTRACT', xyz['XYZ'.index(b)], cy), h), .5); c = m.n('ShaderNodeCombineXYZ'); m.l(u, c.inputs[0]); m.l(v, c.inputs[1]); return c.outputs[0]
    return k
def model(name, loc=(0, 0, 0), rz=0, sc=1., pick=None):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/g/{name}/{name}.gltf'); new = [o for o in bpy.data.objects if o not in before]; e = link(bpy.data.objects.new(name, None))
    for o in new:
        if pick and o.type == 'MESH' and pick not in o.name: bpy.data.objects.remove(o); continue
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (sc,) * 3; return e

# ---------- 布 ----------
def cloth_mat(col=(.86, .86, .84), trans=.42, img=None, ink=(.10, .16, .34), weave=900, name='cloth', seams=None):
    """布：漫反射 + 透光，背着太阳会亮；字是印上去的墨，不发光"""
    m = M(name); uv = m.co('UV'); nr = m.bump(m.noise(uv, 7, 6, .65, .8), .22, .010); c = None
    if img:
        t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(img); m.l(uv, t.inputs[0]); q = m.n('ShaderNodeMix', data_type='RGBA'); m.l(m.math('MULTIPLY', t.outputs[0], .92), q.inputs[0]); q.inputs[6].default_value = (*col, 1); q.inputs[7].default_value = (*ink, 1); c = q.outputs[2]
    if seams:
        t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(seams); t.image.colorspace_settings.name = 'Non-Color'; m.l(uv, t.inputs[0]); nr = m.bump(t.outputs[0], .9, .0018, nr)
    b = m.bsdf(c or col, .85, 0, nr, Sheen_Weight=.25); tr = m.n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*col, 1); m.l(nr, tr.inputs['Normal'])
    if c: m.l(c, tr.inputs[0])
    mx = m.n('ShaderNodeMixShader'); mx.inputs[0].default_value = trans; m.l(b.outputs[0], mx.inputs[1]); m.l(tr.outputs[0], mx.inputs[2]); m.l(mx.outputs[0], m.o.inputs[0]); return m.m
def simulate(o, pins, frames, wind=(0, 1, 0), ws=0, mass=.18, stiff=12, bend=.4, damp=3, turb=.6, seed=1, rest=None, quality=8, air=1., selfcol=False, dist=.006, grav=1.):
    """跑布料，取最后一帧固定成网格"""
    s = bpy.context.scene; s.gravity = (0, 0, -9.81 * grav); s.frame_start = 1; s.frame_end = frames; g = o.vertex_groups.new(name='pin')
    for i, w in pins: g.add([i], w, 'REPLACE')
    if rest is not None:
        o.shape_key_add(name='Basis'); k = o.shape_key_add(name='rest'); k.data.foreach_set('co', np.asarray(rest, 'f4').ravel()); k.value = 0
    c = o.modifiers.new('cl', 'CLOTH'); t = c.settings; t.quality = quality; t.mass = mass; t.tension_stiffness = t.compression_stiffness = stiff; t.shear_stiffness = stiff * .5; t.bending_stiffness = bend; t.tension_damping = t.compression_damping = t.shear_damping = damp; t.bending_damping = .4; t.air_damping = air; t.vertex_group_mass = 'pin'; t.pin_stiffness = 1
    if rest is not None: t.rest_shape_key = o.data.shape_keys.key_blocks['rest']
    c.point_cache.frame_start = 1; c.point_cache.frame_end = frames; c.collision_settings.use_self_collision = selfcol; c.collision_settings.use_collision = False
    if selfcol: c.collision_settings.self_distance_min = dist; c.collision_settings.collision_quality = 3
    tmp = []
    if ws:
        bpy.ops.object.effector_add(type='WIND', location=(0, 0, 0)); e = bpy.context.object; e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Vector(wind).to_track_quat('Z', 'Y'); e.field.strength = ws; e.field.noise = 1.5; e.field.seed = seed; tmp.append(e); bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 0)); e = bpy.context.object; e.field.strength = ws * turb; e.field.size = .7; e.field.seed = seed; tmp.append(e)
    for f in range(1, frames + 1): s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); s.frame_set(1); o.modifiers.clear()
    if o.data.shape_keys: o.shape_key_clear()
    o.data = me
    for e in tmp: bpy.data.objects.remove(e)
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return o
def cached(key, build, mat, W_=W):
    """模拟很慢，按参数存盘，重复渲染时直接用"""
    p = f'{W_}/sim'; os.makedirs(p, exist_ok=True); f = f'{p}/{hashlib.md5(repr(key).encode()).hexdigest()[:12]}.npz'
    if not os.path.exists(f):
        o = build(); me = o.data; v = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); ls = np.array([p_.loop_total for p_ in me.polygons]); li = np.zeros(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', li); uv = np.zeros(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', uv); np.savez(f, v=v.reshape(-1, 3), ls=ls, li=li, uv=uv); bpy.data.objects.remove(o)
    d = np.load(f); fs = []; k = 0; li = d['li'].tolist()
    for n in d['ls']: fs.append(li[k:k + n]); k += n
    me = bpy.data.meshes.new('cl'); me.from_pydata(d['v'].tolist(), [], fs); u = me.uv_layers.new(); u.data.foreach_set('uv', d['uv']); me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.materials.append(mat); o = link(bpy.data.objects.new('cl', me)); m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.render_levels = 1; return o
def sheet(w, h, mat, clips=(0, .33, .67, 1), sag=.05, seed=1, ws=60, wind=(0, 1, .1), frames=45, n=64, bend=.12, full=1.16):
    """挂在链子上的床单，局部坐标：上边在 z=0，往下垂"""
    def b():
        nx = n; ny = int(n * h / w); v = [((i / nx - .5) * w, 0.012 * math.sin(i * .37 + seed) * math.sin(j * .11 + 1), -j / ny * h) for j in range(ny + 1) for i in range(nx + 1)]; f = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ny) for i in range(nx)]
        for i in range(nx + 1):       # 夹子之间上边微微下坠
            t = i / nx; a = max([c for c in clips if c <= t] or [0]); z = min([c for c in clips if c >= t] or [1]); q = 0 if z == a else (t - a) / (z - a); v[i] = (v[i][0], 0, -sag * 4 * q * (1 - q))
        me = bpy.data.meshes.new('sh'); me.from_pydata(v, [], f); u = me.uv_layers.new()
        for l in me.loops: i, j = l.vertex_index % (nx + 1), l.vertex_index // (nx + 1); u.data[l.index].uv = (i / nx, 1 - j / ny)
        o = link(bpy.data.objects.new('sh', me)); return simulate(o, [(int(round(c * nx)) + d, 1.) for c in clips for d in (-1, 0, 1) if 0 <= int(round(c * nx)) + d <= nx], frames, wind, ws, seed=seed, bend=bend, turb=1.2, mass=.02, damp=1, rest=[(x * full, y, z) for x, y, z in v])
    return cached(('sheet3', w, h, tuple(clips), sag, seed, ws, wind, frames, n, bend, full), b, mat)

# 衬衫裁片（米，胸口中线为 x=0，肩线 z≈0）：右半边轮廓，从领口到下摆
SH = dict(neck=(.075, .012), sh=(.235, -.045), cuff_t=(.785, -.255), cuff_b=(.745, -.355), arm=(.245, -.265), hem=(.262, -.74))
def shirt(mat, arms=62, seed=1, ws=25, wind=(.3, 1, 0), frames=45, spread=None, body=1., pins='cuffs', step=.0125, grav=1.):
    """两片缝在一起的长袖衬衫；arms：袖子往上抬多少度；pins：夹哪里"""
    def b():
        s = SH; rt = [s['neck'], s['sh'], s['cuff_t'], s['cuff_b'], s['arm'], s['hem']]
        def neck(x, back): q = 1 - (x / .075) ** 2; return .012 - (.018 if back else .085) * max(0, q) ** .6
        def outline(back):
            P = []; seg = lambda a, b_, k: [(a[0] + (b_[0] - a[0]) * i / k, a[1] + (b_[1] - a[1]) * i / k) for i in range(k)]
            L = lambda a, b_: max(2, int(math.dist(a, b_) / step))
            R = []; tags = []
            for (a, b_), t in zip(zip(rt, rt[1:]), ('S', 'S', 'C', 'S', 'S')): q = seg(a, b_, L(a, b_)); R += q; tags += [t] * len(q)
            R.append(s['hem']); tags.append('S')
            K = 2 * int(.262 / step); hem = [(.262 - .524 * i / K, -.74 - .035 * (1 - (1 - 2 * i / K) ** 2) ** .8) for i in range(1, K)]
            Lf = [(-x, z) for x, z in R[::-1]]; N = 12; nk = [(-.075 + .15 * i / N, neck(-.075 + .15 * i / N, back)) for i in range(1, N)]
            return R + hem + Lf + nk, tags + ['H'] * len(hem) + tags[::-1] + ['N'] * len(nk)
        verts = []; key = {}; faces = []; info = []
        for back in (0, 1):
            P, tg = outline(back); poly = np.array(P); xs = np.arange(-.80, .80, step); zs = np.arange(-.80, .03, step); inn = []
            A, B = poly, np.roll(poly, -1, 0); rn = np.random.default_rng(seed)
            for a, z in enumerate(zs):
                for x in xs + (step / 2 if a % 2 else 0):
                    p = np.array([x, z]) + rn.uniform(-.0015, .0015, 2); d = B - A; t = np.clip(((p - A) * d).sum(1) / (d * d).sum(1), 0, 1); 
                    if np.hypot(*(A + d * t[:, None] - p).T).min() < step * .55: continue
                    c = ((A[:, 1] > p[1]) != (B[:, 1] > p[1])) & (p[0] < (B[:, 0] - A[:, 0]) * (p[1] - A[:, 1]) / (B[:, 1] - A[:, 1] + 1e-12) + A[:, 0])
                    if c.sum() % 2: inn.append(tuple(p))
            n = len(P); r = delaunay_2d_cdt([Vector(p) for p in P + inn], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-5); idx = []
            for i, p in enumerate(r[0]):
                o_ = r[3][i]; e = o_[0] if o_ else -1; seam = 0 <= e < n and tg[e] == 'S'; k = (round(p.x, 4), round(p.y, 4))
                if seam and k in key: idx.append(key[k]); continue
                j = len(verts); dd = 0 if 0 <= e < n and tg[e] in 'S' else 1; verts.append((p.x, p.y, (1 if back else -1) * dd)); info.append((back, tg[e] if 0 <= e < n else 'I')); idx.append(j)
                if seam: key[k] = j
            for f in r[2]: q = [idx[i] for i in f]; faces.append(q[::-1] if back else q)
        V = np.array(verts); rest = np.stack([V[:, 0], V[:, 2] * .012, V[:, 1]], 1)
        # 领子：沿领口立起来再翻下来，正面中间开口
        nb = [i for i, (bk, t) in enumerate(info) if t == 'N' and bk]; nf = [i for i, (bk, t) in enumerate(info) if t == 'N' and not bk]; cor = [i for i, v in enumerate(verts) if abs(abs(v[0]) - .075) < 1e-3 and abs(v[1] - .012) < 1e-3]; fr = sorted(nf, key=lambda i: verts[i][0]); mid = [i for i in fr if abs(verts[i][0]) < 1e-3][0]
        lc, rc = sorted(cor, key=lambda i: verts[i][0])[0], sorted(cor, key=lambda i: verts[i][0])[-1]; loop = [mid] + [i for i in fr if verts[i][0] > 1e-3] + [rc] + sorted(nb, key=lambda i: -verts[i][0]) + [lc] + [i for i in fr if verts[i][0] < -1e-3]; loop.append(-1); rows = [loop]; extra = []; base = len(rest); m0 = len(loop)
        prof = [(.004, .016), (.007, .031), (.014, .034), (.020, .020), (.025, .002), (.029, -.014)]; cen = np.array([0, 0.0]); nr = []
        for q, (out, up) in enumerate(prof):
            row = []
            for a, i in enumerate(loop):
                p = rest[mid if i == -1 else i].copy(); d = np.array([p[0], p[1] * 5 + (.03 if info[mid if i == -1 else i][0] else -.03)]); d /= np.hypot(*d) + 1e-9; e = 1 if a == 0 else -1 if a == m0 - 1 else 0; tip = max(0, 1 - min(a, m0 - 1 - a) / 4); front = max(0, 1 - min(a, m0 - 1 - a) / 9)
                p[0] += d[0] * out + e * .004 + (1 if a < m0 / 2 else -1) * tip * (.012 if q > 2 else 0); p[1] += d[1] * out * 1.0; p[2] += up - tip * (.022 if q > 3 else 0); row.append(base + len(nr)); nr.append(p); info.append((2, 'K'))
            rows.append(row)
        rest = np.vstack([rest, np.array(nr)]); uvx = [(v[0], v[1]) for v in verts] + [(-.78, -.70 - .01 * (i % 7)) for i in range(len(nr))]
        for a, b_ in zip(rows, rows[1:]):
            for i in range(m0 - 1):
                g = lambda r_, k_: mid if r_[k_] == -1 else r_[k_]; faces.append([g(a, i), g(a, i + 1), g(b_, i + 1), g(b_, i)])
        # 摆姿势：袖子绕肩抬起来
        pos = rest.copy(); al = math.radians(arms)
        for sgn in (1, -1):
            x = rest[:, 0] * sgn; q = x - 4 * np.maximum(0, -.235 - rest[:, 2] - np.maximum(0, x - .245) * .18); t = np.clip((q - .20) / .11, 0, 1); t = t * t * (3 - 2 * t); th = t * al * sgn; px, pz = .215 * sgn, -.12; dx, dz = rest[:, 0] - px, rest[:, 2] - pz; k = t > 0; pos[k, 0] = (px + dx * np.cos(th) - dz * np.sin(th))[k]; pos[k, 2] = (pz + dx * np.sin(th) + dz * np.cos(th))[k]
        me = bpy.data.meshes.new('shirt'); me.from_pydata(pos.tolist(), [], faces); u = me.uv_layers.new()
        for l in me.loops: x, z = uvx[l.vertex_index]; u.data[l.index].uv = (x / 1.7 + .5, (z + .85) / 1.0)
        o = link(bpy.data.objects.new('shirt', me)); pn = []
        if pins == 'cuffs':     # 夹子夹住袖口上沿一小截
            for i, v in enumerate(verts):
                if math.dist((abs(v[0]), v[1]), (.782, -.262)) < .028: pn.append((i, 1.))
        elif pins == 'hem':
            for i, v in enumerate(verts):
                if min(abs(abs(v[0]) - .20), 9) < .02 and v[1] < -.735: pn.append((i, 1.))
        elif pins: pn = [(i, 1.) for i, v in enumerate(verts) if any(math.dist((v[0], v[1]), q) < .035 for q in pins)]
        r = simulate(o, pn, frames, wind, ws, mass=.02, damp=1.5, stiff=15, bend=.03, seed=seed, rest=rest, turb=1.2, quality=10, grav=grav); return r
    return cached(('shirt9', arms, seed, ws, wind, frames, pins, step) + ((grav,) if grav != 1 else ()), b, mat)
def buttons(o, mat, zs=(-.12, -.22, -.32, -.42, -.52, -.62)):
    me = o.data; n = len(me.vertices); uv = np.zeros((n, 2)); nm = np.zeros(n * 3); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', nm); co = co.reshape(-1, 3); nm = nm.reshape(-1, 3); cen = {}
    ul = me.uv_layers[0].data
    front = nm[:, 1] < .3
    for l in me.loops: uv[l.vertex_index] = ul[l.index].uv
    for z in zs:
        d = np.hypot((uv[:, 0] - .5) * 1.7, uv[:, 1] - .85 - z); d[co[:, 1] > np.median(co[d < .05][:, 1])] += 1; i = int(d.argmin()); N = Vector(nm[i]); N = N if N.y < 0 else -N
        bpy.ops.mesh.primitive_cylinder_add(radius=.0055, depth=.0022, vertices=20); b = bpy.context.object; b.data.materials.append(mat); b.parent = o; b.location = Vector(co[i]) + N * .0015; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = N.to_track_quat('Z', 'Y'); m = b.modifiers.new('b', 'BEVEL'); m.width = .0006
def cuff_points(arms):
    al = math.radians(arms); out = []
    for s in (-1, 1): dx, dz = .782 - .215, -.262 + .12; out.append(Vector((s * (.215 + dx * math.cos(al) - dz * math.sin(al)), 0, -.12 + dx * math.sin(al) + dz * math.cos(al))))
    return out
def seams_img():
    """缝线、门襟、口袋、袖口的凹凸图，按裁片坐标画"""
    p = W + '/seams.png'
    k = 2000; im = Image.new('L', (int(1.7 * k), k), 128); d = ImageDraw.Draw(im); P = lambda x, z: ((x / 1.7 + .5) * 1.7 * k, (1 - (z + .85)) * k)
    def ln(a, b, w=3, v=60): d.line([P(*a), P(*b)], fill=v, width=w)
    x0, z0 = P(-.018, -.05); x1, z1 = P(.018, -.80); d.rectangle([x0, z0, x1, z1], fill=165); ln((-.014, -.06), (-.014, -.80), 2); ln((.014, -.06), (.014, -.80), 2)
    for s in (1, -1):
        ln((s * .237, -.045), (s * .245, -.265), 5, 45); ln((s * .245, -.045), (s * .253, -.265), 2, 80); a, b = Vector((.785, -.255)), Vector((.745, -.355)); u = (Vector(SH['sh']) - a).normalized() * .06; ln((s * (a + u).x, (a + u).y), (s * (b + u).x, (b + u).y), 4, 45)
    x0, z0 = P(.075, -.20); x1, z1 = P(.185, -.33); d.rounded_rectangle([x0, z0, x1, z1], 14, fill=150, outline=60, width=3); im = im.filter(ImageFilter.GaussianBlur(1.2)); im.save(p); return p
def peg(loc, mat, spring, rz=0, h=.075, tilt=0):
    """木夹子：两片木头加一圈弹簧"""
    e = link(bpy.data.objects.new('peg', None))
    for s in (-1, 1): q = box((.010, .0065, h), (0, s * .0052, 0), mat, .0012, (s * -.045, 0, 0)); q.parent = e
    for k in range(3): c = tube([(-.0065 + .0045 * k, .0078 * math.cos(a), .006 + .0078 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18)[:-1]], .0008, spring, 2, True); c.parent = e
    e.location = loc; e.rotation_euler = (0, tilt, rz); return e
