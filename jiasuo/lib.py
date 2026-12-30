"""《枷锁 pt.2》场景公用件：材质、链子、铐、投影字。坐标单位米，Z 向上。"""
import bpy, math, os, random
from mathutils import Vector, Matrix, Quaternion
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.environ.get('JS_WORK', '/tmp/jiasuo'); os.makedirs(W, exist_ok=True)
FD = os.environ.get('JS_FONTS', W + '/fonts')

def reset(world=(0, 0, 0), ws=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    o = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(b.outputs[0], o.inputs[0]); b.inputs[0].default_value = (*world, 1); b.inputs[1].default_value = ws
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def cam(loc, look, lens=35, f=0, focus=None, roll=0):
    c = bpy.data.cameras.new('c'); c.lens = lens; o = link(bpy.data.objects.new('c', c)); o.location = loc
    q = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f; c.dof.focus_distance = (Vector(focus if focus else look) - Vector(loc)).length
    bpy.context.scene.camera = o; return o
def render(path, w=960, h=540, spp=64, exposure=0, look='AgX - Medium High Contrast', bounces=6, clamp=6, volb=1):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
    c.use_denoising = True; c.max_bounces = bounces; c.diffuse_bounces = 4; c.glossy_bounces = 4; c.transmission_bounces = max(6, bounces); c.transparent_max_bounces = 24; c.volume_bounces = volb; c.sample_clamp_indirect = clamp; c.caustics_reflective = c.caustics_refractive = False
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'AgX'
    if look == 'STD': s.view_settings.view_transform = 'Standard'; look = 'None'
    try: s.view_settings.look = look
    except Exception as e: print(e)
    s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True)

# ---------- 材质 ----------
class M:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.o = s.n('ShaderNodeOutputMaterial')
    def n(s, ty, **k):
        n = s.t.nodes.new(ty)
        for a, v in k.items():
            if a.startswith('i_'): n.inputs[a[2:].replace('_', ' ')].default_value = v
            else: setattr(n, a, v)
        return n
    def l(s, a, b): s.t.links.new(a, b)
    def co(s, kind='Object'): return s.n('ShaderNodeTexCoord').outputs[kind]
    def noise(s, co, scale, detail=6, rough=.6, dist=0):
        n = s.n('ShaderNodeTexNoise', i_Scale=scale, i_Detail=detail, i_Roughness=rough, i_Distortion=dist); s.l(co, n.inputs['Vector']); return n.outputs[0]
    def scale(s, co, v): m = s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value = v; s.l(co, m.inputs[0]); return m.outputs[0]
    def ramp(s, f, stops):
        r = s.n('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1) if len(c) == 3 else c
        s.l(f, r.inputs[0]); return r.outputs[0]
    def math(s, op, a, b=0.):
        n = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: s.l(v, n.inputs[i])
        return n.outputs[0]
    def bump(s, h, st=.3, d=.01, nrm=None):
        n = s.n('ShaderNodeBump', i_Strength=st, i_Distance=d); s.l(h, n.inputs['Height'])
        if nrm: s.l(nrm, n.inputs['Normal'])
        return n.outputs[0]
    def bsdf(s, color=None, rough=None, metal=0, normal=None, **k):
        b = s.n('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value = metal if isinstance(metal, (int, float)) else 0
        if not isinstance(metal, (int, float)): s.l(metal, b.inputs['Metallic'])
        for nm, v in (('Base Color', color), ('Roughness', rough), ('Normal', normal)):
            if v is None: continue
            if isinstance(v, (int, float)): b.inputs[nm].default_value = v
            elif isinstance(v, tuple): b.inputs[nm].default_value = (*v, 1)
            else: s.l(v, b.inputs[nm])
        for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
        s.l(b.outputs[0], s.o.inputs[0]); return b
def concrete(tone=.32, tint=(1, .98, .94), wet=0., name='concrete'):
    m = M(name); c = m.co(); a = m.noise(c, .9, 8, .65); b = m.noise(c, 14, 8, .7); st = m.noise(m.scale(c, (3.2, 3.2, .35)), 2.2, 6, .6)
    v = m.math('ADD', m.math('MULTIPLY', a, .55), m.math('ADD', m.math('MULTIPLY', b, .18), m.math('MULTIPLY', st, .27)))
    lo, hi = [tuple(tone * k * x for x in tint) for k in (.30, 1.35)]; col = m.ramp(v, [(.33, lo), (.66, hi)])
    vo = m.n('ShaderNodeTexVoronoi', i_Scale=9.); m.l(c, vo.inputs[0]); pits = m.ramp(vo.outputs[0], [(.03, (0, 0, 0)), (.07, (1, 1, 1))])
    n1 = m.bump(b, .35, .006); n2 = m.bump(pits, .25, .006, n1); r = m.ramp(a, [(.38, (.86 - .75 * wet,) * 3), (.62, (.92 - .35 * wet,) * 3)]); m.bsdf(col, r, 0, n2); return m.m
def iron(rust=.45, dark=1., name='iron', img=None, depth=.0025):
    m = M(name); c = m.co(); a = m.noise(c, 9, 9, .7); b = m.noise(c, 70, 6, .7); g = m.noise(m.scale(c, (1, 1, 9)), 30, 4)
    f = m.ramp(m.math('ADD', m.math('MULTIPLY', a, .75), m.math('MULTIPLY', b, .25)), [(.52 - .2 * rust, (0, 0, 0)), (.66 - .2 * rust, (1, 1, 1))])
    st = m.ramp(g, [(.3, (.16 * dark, .165 * dark, .175 * dark)), (.7, (.42 * dark, .43 * dark, .45 * dark))]); ru = m.ramp(b, [(.35, (.045, .016, .008)), (.65, (.22, .075, .025))])
    mx = m.n('ShaderNodeMix', data_type='RGBA'); m.l(f, mx.inputs[0]); m.l(st, mx.inputs[6]); m.l(ru, mx.inputs[7])
    mt = m.math('SUBTRACT', 1., m.math('MULTIPLY', f, .92)); r = m.math('ADD', m.math('MULTIPLY', f, .5), m.math('ADD', .20, m.math('MULTIPLY', b, .22))); n = m.bump(b, .30, .0012); n = m.bump(a, .25, .003, n)
    col = mx.outputs[2]
    if img:
        t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(img); m.l(m.co('UV'), t.inputs[0]); n = m.bump(t.outputs[0], 1., depth, n); n.node.invert = True
        k = m.n('ShaderNodeMix', data_type='RGBA'); m.l(t.outputs[0], k.inputs[0]); m.l(col, k.inputs[6]); k.inputs[7].default_value = (.012, .008, .006, 1); col = k.outputs[2]
    m.bsdf(col, r, mt, n); return m.m
def wood(tone=(.16, .085, .045), rough=.45, plank=.14, name='wood'):
    m = M(name); c = m.co(); br = m.n('ShaderNodeTexBrick', offset=.37, squash=1.); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = 1.9; br.inputs['Row Height'].default_value = plank; br.inputs['Mortar Size'].default_value = .0022; br.inputs['Color1'].default_value = (.55, .55, .55, 1); br.inputs['Color2'].default_value = (1.2, 1.2, 1.2, 1); br.inputs['Mortar'].default_value = (.03, .03, .03, 1); m.l(c, br.inputs[0])
    g = m.noise(m.scale(c, (.9, 14, 1)), 4, 9, .65, .6); col = m.ramp(g, [(.3, tuple(x * .35 for x in tone)), (.7, tuple(x * 1.6 for x in tone))]); mx = m.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; m.l(col, mx.inputs[6]); m.l(br.outputs[0], mx.inputs[7])
    d = m.noise(c, 2.5, 6); r = m.ramp(d, [(.35, (rough - .15,) * 3), (.65, (rough + .22,) * 3)]); n = m.bump(br.outputs[0], .5, .003); n = m.bump(g, .18, .002, n); m.bsdf(mx.outputs[2], r, 0, n); return m.m
def paint(col, rough=.5, dirt=.35, name='paint'):
    m = M(name); c = m.co(); a = m.noise(c, 1.7, 8, .65); b = m.noise(m.scale(c, (5, 5, .5)), 2.5, 6); v = m.math('ADD', m.math('MULTIPLY', a, .6), m.math('MULTIPLY', b, .4)); r = m.ramp(v, [(.3, tuple(x * (1 - dirt) for x in col)), (.62, col)]); m.bsdf(r, rough, 0, m.bump(m.noise(c, 45, 4), .10, .002)); return m.m
def emit(col, st, name='emit'):
    m = M(name); e = m.n('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = st; m.l(e.outputs[0], m.o.inputs[0]); return m.m

# ---------- 几何 ----------
def box(size, loc, mat=None, bevel=0, rot=(0, 0, 0)):
    x, y, z = [s / 2 for s in size]; me = bpy.data.meshes.new('b'); me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = link(bpy.data.objects.new('b', me)); o.location = loc; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    return o
def grid(sx, sy, nx, ny, fn, mat, smooth=True):
    v = [fn((i / nx - .5) * sx, (j / ny - .5) * sy) for j in range(ny + 1) for i in range(nx + 1)]; f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('g'); me.from_pydata(v, [], f); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [smooth] * len(f)); return link(bpy.data.objects.new('g', me))
def tube(pts, r, mat, res=8, closed=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_cyclic_u = closed; s.use_smooth = True; o = link(bpy.data.objects.new('t', c)); c.materials.append(mat); return o
def link_mesh(L=.10, Wd=.066, r=.0105, mat=None):
    """一环：两个半圆加两段直杆，焊缝稍微鼓一点"""
    R = (Wd - 2 * r) / 2 + r / 1.0; R = Wd / 2 - r; H = L / 2 - r - R; pts = []
    for i in range(17): a = math.pi * i / 16; pts.append((H + R * math.sin(a), R * math.cos(a), 0))
    for i in range(17): a = math.pi * i / 16; pts.append((-H - R * math.sin(a), -R * math.cos(a), 0))
    nseg = 14; v = []; n = len(pts)
    for i, p in enumerate(pts):
        a, b = Vector(pts[i - 1]), Vector(pts[(i + 1) % n]); t = (b - a).normalized(); s = t.cross(Vector((0, 0, 1))); rr = r * (1.13 if i in (0, 16 + 17) else 1)
        for k in range(nseg): th = 2 * math.pi * k / nseg; v.append(Vector(p) + s * math.cos(th) * rr + Vector((0, 0, 1)) * math.sin(th) * rr)
    f = [(i * nseg + k, ((i + 1) % n) * nseg + k, ((i + 1) % n) * nseg + (k + 1) % nseg, i * nseg + (k + 1) % nseg) for i in range(n) for k in range(nseg)]
    me = bpy.data.meshes.new('link'); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.materials.append(mat); return me
def catenary(a, b, slack, n=200, floor=None):
    a, b = Vector(a), Vector(b); out = []
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t); p.z -= slack * 4 * t * (1 - t)
        if floor is not None: p.z = max(p.z, floor)
        out.append(p)
    return out
def chain(pts, me, L=.10, r=.0105, twist=.25, seed=1, gap=.0, phase=.5):
    pts = [Vector(p) for p in pts]; step = L - 4 * r + gap  # 两环内侧勾着：节距 = 内长 = 外长 - 两倍铁粗
    d = [0]
    for a, b in zip(pts, pts[1:]): d.append(d[-1] + (b - a).length)
    def at(s):
        s = max(0, min(d[-1], s)); lo = 0
        for i in range(len(d) - 1):
            if d[i + 1] >= s: lo = i; break
        return pts[lo].lerp(pts[lo + 1], (s - d[lo]) / max(1e-9, d[lo + 1] - d[lo]))
    rnd = random.Random(seed); obs = []; n = int(d[-1] / step); up = Vector((0, 0, 1))
    for i in range(n):
        a, b = at(i * step), at((i + 1) * step); t = (b - a).normalized(); s = t.cross(up); s = s.normalized() if s.length > .05 else Vector((0, 1, 0)); u = s.cross(t)
        m = Matrix((t, s, u)).transposed(); o = link(bpy.data.objects.new('k', me)); o.matrix_world = Matrix.Translation((a + b) / 2) @ m.to_4x4() @ Matrix.Rotation(math.pi / 2 * (i % 2) + rnd.uniform(-1, 1) * twist + phase, 4, 'X'); obs.append(o)
    return obs
def ring_band(R=.052, h=.034, th=.007, a0=0, a1=2 * math.pi, mat=None, n=96):
    """铐圈：一条厚铁带弯成圈；UV 沿圈展开，外侧可以刻字"""
    prof = [(th / 2, -h / 2 + .003), (th / 2, h / 2 - .003), (th / 2 - .003, h / 2), (-th / 2 + .003, h / 2), (-th / 2, h / 2 - .003), (-th / 2, -h / 2 + .003), (-th / 2 + .003, -h / 2), (th / 2 - .003, -h / 2)]; k = len(prof); v = []; uvs = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for (x, z) in prof: v.append(((R + x) * math.cos(a), (R + x) * math.sin(a), z)); uvs.append((i / n, (z + h / 2) / h))
    f = []; fu = []
    for i in range(n):
        for j in range(k):
            q = (i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k); f.append(q); fu.append(j == 0)
    f += [tuple(range(k))[::-1], tuple(n * k + j for j in range(k))]; fu += [False] * 2
    me = bpy.data.meshes.new('band'); me.from_pydata(v, [], f); ul = me.uv_layers.new()
    for p, out in zip(me.polygons, fu):
        for li, vi in zip(p.loop_indices, p.vertices): ul.data[li].uv = uvs[vi] if out else (-1, -1)
        p.use_smooth = False
    me.materials.append(mat); o = link(bpy.data.objects.new('band', me)); o.modifiers.new('e', 'EDGE_SPLIT').split_angle = .6; return o

# ---------- 字 ----------
def font(name, size): return ImageFont.truetype(f'{FD}/{name}.ttf', size)
def text_img(name, lines, size=(2048, 512), px=220, face='serif9', fg=255, bg=0, gap=10, lead=1.25, blur=0, alpha=None, vertical=False):
    im = Image.new('L', size, bg); d = ImageDraw.Draw(im); f = font(face, px); H = len(lines) * px * lead; y = (size[1] - H) / 2 + px * (lead - 1) / 2
    for ln in lines:
        wd = [px * .5 if c == ' ' else f.getlength(c) for c in ln]; x = (size[0] - sum(wd) - gap * (len(ln) - 1)) / 2
        for i, (c, w) in enumerate(zip(ln, wd)):
            v = fg if alpha is None else int(bg + (fg - bg) * alpha[i]); d.text((x, y - px * .16), c, font=f, fill=v); x += w + gap
        y += px * lead
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    p = f'{W}/{name}.png'; im.save(p); return p
def text3d(s, face, size, mat, loc, rot=(math.pi / 2, 0, 0), ext=.02, bevel=.0015, align='CENTER'):
    c = bpy.data.curves.new('tx', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(f'{FD}/{face}.ttf', check_existing=True); c.size = size; c.extrude = ext; c.bevel_depth = bevel; c.align_x = align; c.align_y = 'CENTER'; o = link(bpy.data.objects.new('tx', c)); o.location = loc; o.rotation_euler = rot; c.materials.append(mat); return o
def area(loc, look, sx, sy, power, col=(1, 1, 1), spread=math.pi, vis=False):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = col; l.spread = spread; o = link(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = vis; return o
def spot(loc, look, power, ang=40, blend=.3, r=.02, col=(1, 1, 1)):
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = power; l.spot_size = math.radians(ang); l.spot_blend = blend; l.shadow_soft_size = r; l.color = col; o = link(bpy.data.objects.new('s', l)); o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def gobo(img, loc, look, w, h, roll=0):
    """挡光板：图上白的地方透光。放在灯前面，字就是真的光投出去的"""
    m = M('gobo'); t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(img); m.l(m.co('UV'), t.inputs[0]); tr = m.n('ShaderNodeBsdfTransparent'); df = m.n('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (0, 0, 0, 1); mx = m.n('ShaderNodeMixShader'); m.l(t.outputs[0], mx.inputs[0]); m.l(df.outputs[0], mx.inputs[1]); m.l(tr.outputs[0], mx.inputs[2]); m.l(mx.outputs[0], m.o.inputs[0])
    me = bpy.data.meshes.new('go'); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
    for i, q in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): u.data[i].uv = q
    me.materials.append(m.m); o = link(bpy.data.objects.new('go', me)); o.location = loc; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(look) - Vector(loc)).to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), roll); o.visible_camera = False; return o
def fog(dens, size, loc, col=(1, 1, 1), aniso=.3):
    m = M('fog'); v = m.n('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = dens; v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = aniso; m.l(v.outputs[0], m.o.inputs['Volume']); o = box(size, loc, m.m); return o
