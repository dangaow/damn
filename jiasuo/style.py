"""《枷锁 pt.2》风格样张用的金属字：python style.py 宽 高 采样 [alpha]"""
from kit import *
import sys, time
def puff(npz, width, mat, fat=1.0, wob=.0):
    """高度图变成鼓起来的字，正反两面，X-Z 平面，朝 -Y"""
    d = np.load(npz); z, m = d['z'], d['m']; H, W_ = m.shape; k = width / W_; ix = -np.ones(m.shape, 'i8'); ix[m] = np.arange(m.sum()); yy, xx = np.nonzero(m); n = len(yy); hz = z[m] * k * fat
    X, Z = (xx - W_ / 2) * k, (H / 2 - yy) * k; f = np.stack([X, -hz, Z], 1); b = np.stack([X, hz, Z], 1); q = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]; F = np.stack([ix[:-1, :-1][q], ix[1:, :-1][q], ix[1:, 1:][q], ix[:-1, 1:][q]], 1); F2 = F[:, ::-1] + n; V = np.concatenate([f, b]); F = np.concatenate([F, F2])
    me = bpy.data.meshes.new('pf'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, 'i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mat); return link(bpy.data.objects.new('pf', me))
def studio(bg0, bg1, hdr='kloofendal_48d_partly_cloudy_puresky', rot=40, st=.9, sat=.6):
    """镜头看到的是渐变底色，金属反射到的是另一套灯"""
    s = bpy.context.scene; nt = s.world.node_tree; sky(hdr, rot, st, 9, sat); b = next(n for n in nt.nodes if n.type == 'BACKGROUND'); o = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); b2 = nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Window'], sx.inputs[0]); nt.links.new(sx.outputs[1], rp.inputs[0]); rp.color_ramp.elements[0].color = (*bg0, 1); rp.color_ramp.elements[1].color = (*bg1, 1); nt.links.new(rp.outputs[0], b2.inputs[0]); nt.links.new(lp.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
def steel_mat(name='steel', tone=(.30, .33, .39), brushed=True, edge=False):
    """切割钢：正面拉丝、有划痕；斜边抛光"""
    m = M(name); c = m.co(); br = m.noise(m.scale(c, (.9, 70, 70)), 3.2, 5, .7); sm = m.noise(c, 2.3, 6, .65); col = m.ramp(m.math('ADD', m.math('MULTIPLY', br, .45), m.math('MULTIPLY', sm, .55)), [(.32, tuple(x * .72 for x in tone)), (.68, tuple(min(1, x * 1.15) for x in tone))])
    if edge: m.bsdf((.93, .945, .97), .07, 1., m.bump(m.noise(c, 14, 4), .05, .004)); return m.m
    vo = m.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE', i_Scale=.6); w = m.n('ShaderNodeMapping'); w.inputs['Rotation'].default_value = (0, 0, .55); w.inputs['Scale'].default_value = (.10, 1.1, 1); m.l(c, w.inputs[0]); m.l(w.outputs[0], vo.inputs[0]); sc = m.ramp(vo.outputs[0], [(0, (0, 0, 0)), (.0035, (1, 1, 1))]); de = m.noise(c, 1.6, 3, .4)
    n = m.bump(br, .10, .006); n = m.bump(sc, .30, .004, n); n = m.bump(de, .12, .04, n); rg = m.math('ADD', .24, m.math('MULTIPLY', sm, .22)); m.bsdf(col, rg, 1., n, Anisotropic=.55); return m.m
def cut_type(txt, width, face='sans7', depth=.20, bev=.042):
    """像从整块钢板切出来的字：正面平，斜边利落"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = txt; c.font = bpy.data.fonts.load(f'{FD}/{face}.ttf'); c.size = 1; c.align_x = 'CENTER'; c.align_y = 'CENTER'; o = link(bpy.data.objects.new('t', c)); bpy.context.view_layer.update(); c.size = width / o.dimensions.x; c.extrude = depth - bev; c.bevel_depth = bev; c.bevel_resolution = 0; c.offset = -bev * .35; c.resolution_u = 24
    c.materials.append(steel_mat()); c.materials.append(steel_mat('edge', edge=True)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(bpy.data.materials['steel']); me.materials.append(bpy.data.materials['edge'])
    for p_ in me.polygons: p_.material_index = 0 if abs(p_.normal.z) > .95 or abs(p_.normal.z) < .2 else 1; p_.use_smooth = False
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; off = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, 0)); [setattr(v, 'co', v.co - off) for v in me.vertices]; o = link(bpy.data.objects.new('type', me)); return o
def main(w, h, spp, alpha):
    s = reset(); studio((.0, .012, .80), (.008, .075, 1.)); s.render.film_transparent = alpha
    c = type('o', (), {'m': iron(.10, 1.15, 'chainiron')}); t = cut_type('枷锁', 8.3); t.rotation_mode = 'QUATERNION'; t.rotation_quaternion = Quaternion((0, 0, 1), -.16) @ Quaternion((1, 0, 0), math.pi / 2 + .05)
    L = (.86, .55, .085); lk = link_mesh(*L, c.m)
    # 链子：从左上前面压过来，钻进字后面，再从右下前面出去
    P = [(-5.6, -1.1, 2.5), (-3.6, -.95, 1.35), (-2.1, -.55, .55), (-1.0, .75, .15), (.6, .95, -.15), (1.75, .10, -.45), (2.4, -.85, -.85), (3.9, -1.2, -1.75), (6.0, -1.6, -2.7)]; pts = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, d, e = [np.array(Q[i + j]) for j in (-1, 0, 1, 2)]; pts += [tuple(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3)) for u in np.linspace(0, 1, 24, endpoint=False)]
    chain(pts, lk, L[0], L[2], .15, 4)
    for loc, look, sx, sy, p in (((-4.2, -5, 3.8), (0, 0, 0), .7, 6, 420), ((5, -4.5, -.4), (0, 0, 0), .45, 5.5, 260), ((0, -4, -4.6), (0, 0, 0), 8, .7, 240)): area(loc, look, sx, sy, p)
    area((-4.5, -7, 7), (0, 0, 0), 1.2, 1.2, 1500); area((5.5, -3, 3.5), (0, 0, 0), .5, 5, 420, (.55, .72, 1))
    bk = paint((.002, .003, .012), .9, 0, 'blk')
    for loc, sz in (((-6.2, -4.6, .2), (1.6, .05, 8)), ((1.4, -7.6, 4.6), (9, .05, 1.3)), ((6.2, -3.4, 1.4), (1.2, .05, 7)), ((-1, -7.4, -3.9), (7, .05, .7))): q = box(sz, loc, bk); q.visible_camera = False
    cam((0, -9.4, -.5), (0, 0, .02), 47); render(f"{W}/st/chrome{'_a' if alpha else ''}.png", w, h, spp, exposure=.10, look='STD', bounces=8)
def poster(name, w, h, px, draw):
    im = Image.new('RGB', (w, h)); draw(ImageDraw.Draw(im), im); p = f'{W}/{name}.png'; im.save(p); return p
def card(w, h, loc, rot, img=None, col=(.8, .8, .8), uv=(0, 0, 1, 1), rough=.55, th=.05, name='card'):
    """一块有厚度的纸板，正面可以印图"""
    m = M(name)
    if img: t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); m.l(m.co('UV'), t.inputs[0]); m.bsdf(t.outputs[0], rough)
    else: m.bsdf(col, rough)
    side = paint((.92, .92, .90) if img else col, .6, 0, 'side'); me = bpy.data.meshes.new('cd'); a, b, c = w / 2, h / 2, th / 2; me.from_pydata([(-a, -c, -b), (a, -c, -b), (a, -c, b), (-a, -c, b), (-a, c, -b), (a, c, -b), (a, c, b), (-a, c, b)], [], [(0, 1, 2, 3), (5, 4, 7, 6), (1, 5, 6, 2), (4, 0, 3, 7), (3, 2, 6, 7), (4, 5, 1, 0)]); u = me.uv_layers.new(); [setattr(u.data[i], 'uv', q) for i, q in enumerate([(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])]; me.materials.append(m.m); me.materials.append(side); [setattr(p_, 'material_index', 0 if i == 0 else 1) for i, p_ in enumerate(me.polygons)]; o = link(bpy.data.objects.new('cd', me)); o.location = loc; o.rotation_euler = [math.radians(q) for q in rot]; return o
CB, AC, GR, BK = (18, 32, 255), (222, 255, 24), (216, 216, 212), (12, 12, 14)
def collage(w, h, spp):
    """钴蓝 / 荧光黄 / 浅灰。大字被切成几条，印在前后错开的纸板上，铁链从中间穿过去"""
    s = reset((.86, .87, .88), .85); c = type('o', (), {'m': iron(.10, 1.15, 'chainiron')}); lin = lambda q: tuple(((x / 255 + .055) / 1.055) ** 2.4 if x > 10 else x / 255 / 12.92 for x in q); rn = random.Random(5)
    Wd, Hd = 3200, 1800; F1 = font('sans7', 1640); F2 = font('sans4', 30); F3 = font('sans7', 60)
    def art(bg, fg, dots, seed):
        im = Image.new('RGB', (Wd, Hd), bg); d = ImageDraw.Draw(im); g = random.Random(seed)
        if dots:
            for y in range(0, Hd, 22):
                for x in range(0, Wd, 22): q = 9.5 * max(0, min(1, (x / Wd * 1.4 - y / Hd * .5 + .25 * math.sin(x * .004 + seed)))); d.ellipse([x - q, y - q, x + q, y + q], fill=dots)
        d.text((-20, -330), '枷锁', font=F1, fill=fg); d.text((2130, 1130), '困住我的手', font=font('sans7', 150), fill=fg if bg != CB else AC)
        for k in range(26): x, y = g.randrange(0, Wd, 80), g.randrange(0, Hd, 40); d.text((x, y), g.choice(['80 BPM', '00:25.1', 'pt.2', 'KEY A', '+', '+', '困住我的手', '[ 25.1 — 26.4 ]']), font=F2, fill=fg)
        p = f'{W}/art{seed}.png'; im.save(p); return p
    A = [art(GR, BK, None, 1), art(CB, GR, None, 2), art(AC, BK, None, 3), art(BK, AC, None, 4), art(GR, CB, (150, 165, 255), 5)]
    # 每条纸板：左右范围、上下范围、前后、用哪张、错开多少
    S_ = [(0, 1, .82, 1.0, .75, 0, .00), (0, .62, .60, .82, .15, 1, -.035), (.60, 1, .62, .84, -.55, 2, .03), (0, 1, .43, .61, .55, 4, .05), (.05, .45, .27, .45, -.75, 3, -.05), (.42, 1, .24, .44, -.05, 1, .02), (0, .74, .0, .27, .35, 2, .0), (.70, 1, .0, .25, .85, 0, -.03)]; T = 8.0; U = 4.5
    for i, (x0, x1, y0, y1, z, k, sh) in enumerate(S_): card((x1 - x0) * T, (y1 - y0) * U, (((x0 + x1) / 2 - .5) * T, z, ((y0 + y1) / 2 - .5) * U), (0, rn.uniform(-.8, .8), 0), A[k], uv=(x0 + sh, y0, x1 + sh, y1), name=f'c{i}')
    for (x, z, y, a, b, q) in ((-3.1, 1.55, -.9, .9, .22, CB), (2.6, -.55, -1.2, .55, .55, AC), (3.3, 1.9, -.6, .34, .9, BK), (-1.3, -1.75, -1.0, 1.3, .16, BK), (.35, 1.05, -1.1, .3, .3, CB)): card(a, b, (x, y, z), (0, 0, 0), None, lin(q), name='sq')
    L = (.70, .45, .072); lk = link_mesh(*L, c.m); P = [(-5.2, -1.6, -1.9), (-3.2, -1.35, -1.0), (-1.7, -1.15, -.35), (-.5, -1.05, .10), (.7, -1.2, .35), (2.1, -1.5, .75), (3.4, -1.7, 1.45), (5.2, -1.9, 2.5)]; pts = []; Q = [P[0]] + P + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, d, e = [np.array(Q[i + j]) for j in (-1, 0, 1, 2)]; pts += [tuple(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3)) for u in np.linspace(0, 1, 24, endpoint=False)]
    chain(pts, lk, L[0], L[2], .15, 4); card(14, 9, (0, 1.6, 0), (0, 0, 0), None, lin(GR), name='bg'); area((-4.5, -7, 5.5), (0, 0, 0), 1.4, 1.4, 900); area((5, -6, 0), (0, 0, 0), 2, 5, 130)
    bk = paint((.002, .003, .012), .9, 0, 'blk')
    for loc, sz in (((-6.5, -5, 0), (1.5, .05, 8)), ((2, -9, 5), (9, .05, 1.2))): q = box(sz, loc, bk); q.visible_camera = False; q.visible_shadow = False
    cam((.9, -9.6, .5), (.05, 0, 0), 46); render(f'{W}/st/collage.png', w, h, spp, exposure=-.12, look='STD', bounces=6)

def photo(w, h, spp):
    """真实城市照片做底，链子用同一片天打光，单独出一层"""
    for lay in ('base', 'chain'):
        s = reset(); sky('docklands_02', 0, 1.0, 30, 1.25); d = Vector((-math.cos(math.radians(74)), math.sin(math.radians(74)), .20)); q = lambda x, y, z: Vector((0, 0, 0)) + d.normalized() * y + d.cross(Vector((0, 0, 1))).normalized() * x + Vector((0, 0, z)); cam((0, 0, 0), d, 21); s.render.film_transparent = lay == 'chain'
        if lay == 'chain': L = (.62, .40, .062); chain(catenary(q(-4.6, 5.4, 3.6), q(5.0, 4.2, .3), 1.5, 120), link_mesh(*L, iron(.10, 1.25, 'ci')), L[0], L[2], .15, 4)
        render(f'{W}/st/ph_{lay}.png', w, h, 1 if lay == 'base' else spp, exposure=.1, look='AgX - Punchy')

if __name__ == '__main__': a = sys.argv[1:]; t = time.time(); (globals()[a[0]](int(a[1]), int(a[2]), int(a[3])) if a[0] in ('collage', 'photo') else main(int(a[1]), int(a[2]), int(a[3]), len(a) > 4)); print('TIME', a[0], round(time.time() - t, 1))
