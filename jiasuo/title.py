"""歌名：白漆刷在钴蓝墙上，旧铁链从「枷」的口里穿出来。python title.py 宽 高 采样"""
from forge import *
def layout(px=2.2e2, W_=9.8, H_=5.5):
    """返回歌名图、口字洞的范围（米）"""
    w, h = int(W_ * px * 1.25), int(H_ * px * 1.25); im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); F = font('sans4', int(3.95 * px)); x = int(1.00 * px); y = int(-.02 * px)
    for c in '枷锁': g = Image.new('L', (int(4.3 * px), h), 0); ImageDraw.Draw(g).text((int(.1 * px), y), c, font=F, fill=255); k = 1.13 if c == '枷' else 1.06; g = g.resize((int(g.width * k), h), Image.LANCZOS); im.paste(255, (x, 0), g); x += int(4.34 * px)
    im = im.filter(ImageFilter.MaxFilter(int(.034 * px) * 2 + 1)); d = ImageDraw.Draw(im)      # 方角加粗
    f = font('sans7', int(.60 * px)); s = '（pt.2）'; d.text((int(1.38 * px), int(4.98 * px)), s, font=f, fill=255)
    # 口：四周封闭的一块底色
    t = im.point(lambda v: 255 if v > 127 else 0); q = t.copy(); ImageDraw.floodfill(q, (2, 2), 128); a = np.asarray(q); ys, xs = np.nonzero(a == 0); k = (xs < 5.0 * px) & (ys < 4.3 * px); hs, he = np.histogram(xs[k], bins=60); c0 = he[hs.argmax()]; k &= np.abs(xs - c0) < .8 * px; box_ = [np.percentile(xs[k], .3), np.percentile(xs[k], 99.7), np.percentile(ys[k], .3), np.percentile(ys[k], 99.7)]
    im.save(W + '/title.png'); m = lambda u, v: (u / px - w / px / 2, h / px / 2 - v / px); x0, z1 = m(box_[0], box_[2]); x1, z0 = m(box_[1], box_[3]); return w / px, h / px, (x0, x1, z0, z1)
def wall_mat(white_=False):
    m = M('white' if white_ else 'wall'); uv = m.co('UV'); g = m.n('ShaderNodeNewGeometry').outputs['Position']; sp = m.n('ShaderNodeSeparateXYZ'); m.l(g, sp.inputs[0]); cb = m.n('ShaderNodeCombineXYZ'); m.l(sp.outputs[0], cb.inputs[0]); m.l(sp.outputs[2], cb.inputs[1])
    def tex(n, s, nc=True): t = m.n('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{PH}/t/{n}.jpg', check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; m.l(m.scale(cb.outputs[0], (1 / s,) * 3), t.inputs[0]); return t.outputs[0]
    t = m.n('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(W + '/title.png'); m.l(uv, t.inputs[0]); h = tex('painted_plaster_wall_h', 4.2); h2 = tex('white_plaster_02_h', 2.2); a = m.noise(g, 1.1, 7, .62); b = m.noise(g, 30, 6, .7)
    chip = m.ramp(m.math('ADD', m.math('MULTIPLY', h, .5), m.math('MULTIPLY', b, .5)), [(.365, (0, 0, 0)), (.40, (1, 1, 1))]); fac = chip if white_ else m.math('MULTIPLY', chip, 0.)
    blue = m.ramp(a, [(.30, (.001, .022, .52)), (.70, (.004, .052, .86))]); white = m.ramp(a, [(.3, (.70, .70, .67)), (.7, (.86, .86, .83))]); mx = m.n('ShaderNodeMix', data_type='RGBA'); m.l(fac, mx.inputs[0]); m.l(blue, mx.inputs[6]); m.l(white, mx.inputs[7]); n = m.bump(h2, .45, .030); n = m.bump(h, .30, .020, n); n = m.bump(fac, .35, .006, n); m.bsdf(mx.outputs[2], m.math('ADD', .48, m.math('MULTIPLY', b, .25)), 0, n); return m.m
def relief(w, h, mat, dep=.085, soft=1.6):
    """字从墙里凸出来 dep 米：平顶、陡边，边口只有一点点倒角"""
    im = Image.open(W + '/title.png').convert('L'); a = np.asarray(im.filter(ImageFilter.GaussianBlur(soft)), 'f4') / 255; t = np.clip((a - .12) / .50, 0, 1); z = dep * (1 - (1 - t) ** 2.6); H_, W_ = z.shape; m = a > .02; ix = -np.ones(m.shape, 'i8'); ix[m] = np.arange(m.sum()); yy, xx = np.nonzero(m); X = (xx + .5) / W_ * w - w / 2; Z = h / 2 - (yy + .5) / H_ * h; V = np.stack([X, .004 - z[m], Z], 1); q = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]; F = np.stack([ix[:-1, :-1][q], ix[1:, :-1][q], ix[1:, 1:][q], ix[:-1, 1:][q]], 1)
    me = bpy.data.meshes.new('rl'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, 'i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.materials.append(mat); return link(bpy.data.objects.new('rl', me))
def scene():
    reset((.52, .62, .80), .55); w, h, (x0, x1, z0, z1) = layout(); X, Z = w / 2, h / 2; mt = wall_mat(); relief(w, h, wall_mat(True)); xs, zs = [-X, x0, x1, X], [-Z, z0, z1, Z]
    for i in range(3):          # 墙：中间留出口字那块洞
        for j in range(3):
            if i == j == 1: continue
            me = bpy.data.meshes.new('w'); v = [(xs[i], 0, zs[j]), (xs[i + 1], 0, zs[j]), (xs[i + 1], 0, zs[j + 1]), (xs[i], 0, zs[j + 1])]; me.from_pydata(v, [], [(0, 1, 2, 3)]); u = me.uv_layers.new(); [setattr(u.data[k], 'uv', (p[0] / w + .5, p[2] / h + .5)) for k, p in enumerate(v)]; me.materials.append(mt); link(bpy.data.objects.new('w', me))
    ins = paint((.004, .035, .42), .7, .3, 'ins'); T = .10; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; fr = []
    for q, p in (((.5, T, z1 - z0 + 1), (x0 - .25, T / 2 + .001, cz)), ((.5, T, z1 - z0 + 1), (x1 + .25, T / 2 + .001, cz)), ((x1 - x0, T, .5), (cx, T / 2 + .001, z0 - .25)), ((x1 - x0, T, .5), (cx, T / 2 + .001, z1 + .25))): fr.append(box(q, p, ins))
    bk = paint((.0, .0003, .003), 1., 0, 'bk'); box((9, .02, 9), (cx, 2.2, cz), bk); [box(q, p, bk) for q, p in (((9, 2, .02), (cx, 1.2, 3.6)), ((9, 2, .02), (cx, 1.2, -3.6)), ((.02, 2, 9), (cx - 3, 1.2, 0)), ((.02, 2, 9), (cx + 4, 1.2, 0)))]      # 墙后面是空的
    # 链子：从洞里出来，向右下绷过去，出画
    L, Wd, r = .47, .30, .043; zz = z1 - (z1 - z0) * .30; P = [(cx - .46, 1.05, zz + .126), (cx - .22, .50, zz + .06), (cx, 0., zz), (cx + .84, -1.45, zz - .28), (cx + 2.3, -3.2, zz - .78), (cx + 3.75, -5.2, zz - 1.32), (cx + 5.2, -7.3, zz - 1.84), (cx + 6.6, -9.3, zz - 2.3)]; Q = [P[0]] + P + [P[-1]]; pts = []
    for i in range(1, len(Q) - 2):
        a, b, d, e = [np.array(Q[i + j]) for j in (-1, 0, 1, 2)]; pts += [tuple(.5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3)) for u in np.linspace(0, 1, 30, endpoint=False)]
    ob = iron_chain(pts, L, Wd, r, 5, 2); check(ob, L, Wd, r); from mathutils.bvhtree import BVHTree; tr = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); px_ = [box((.5, .24, z1 - z0 + 1), (x_, -.01, cz)) for x_ in (x0 - .25, x1 + .25)]; bpy.context.view_layer.update(); fb = [tr(o) for o in fr + px_]; [setattr(o, 'hide_render', True) for o in px_]; print('CHECK 碰到洞边', sum(len(tr(o).overlap(f)) for o in ob for f in fb)); print('HOLE', round(x1 - x0, 2), round(z1 - z0, 2), 'chain', Wd)
    sun(318, 0, 0) if 0 else None; l = bpy.data.lights.new('s', 'SUN'); l.energy = 5.2; l.angle = .012; l.color = (1, .95, .87); o = link(bpy.data.objects.new('s', l)); o.rotation_euler = Vector((.80, .62, -.72)).to_track_quat('-Z', 'Y').to_euler()
    cam((1.15, -11.2, -.30), (.02, 0, .02), 41, 5.6, (0, 0, 0))
if __name__ == '__main__':
    w, h, spp = map(int, sys.argv[1:4]); t = time.time(); scene(); render(W + '/st/title.png', w, h, spp, exposure=.0, look='STD'); print('TIME', round(time.time() - t, 1))
