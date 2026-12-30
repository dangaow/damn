"""抓娃娃机会动的小样。python clawanim.py sim | prev | plate 宽 高 采样 | go 宽 高 采样 起 止"""
from claw import *
T0, T1, FPS = 24.5, 30.0, 60; NF = int(round((T1 - T0) * FPS)); REL = 27.70; HIT, STL = 205, 246; G = 80.
KICK = [25.10, 25.513, 26.076, 26.639, 27.388]; DOWN = [28.514, 29.077, 29.640]; PIT = .74 - 4 * .066 + .02 * .066; RL = 1.36 + 1.61 - .055; NL = 17; Z0 = 4.55
def step(t, a=.13):
    """一下拽动：很快到位，带一点过冲"""
    u = max(0., min(1., t / (a * 1.35))); return u * u * (3 - 2 * u)
def motion():
    """链子和爪子当成一串节点来算：最上面的点由绞盘拽，下面靠重力和惯性摆"""
    dt = 1 / 960.; n = NL + 1; x0, y0 = .15, .75
    zw = lambda t: Z0 + .26 * step(t - KICK[0]) + sum(.56 * step(t - k) for k in KICK[1:]) - sum(.78 * step(t - k, .20) for k in DOWN) + (.10 * step(t - REL, .10) if t > REL else 0)
    rn = random.Random(4); ka = [(rn.choice((-1, 1)) * rn.uniform(.06, .13), rn.uniform(-.07, .07)) for _ in KICK + DOWN]
    def anc(t):
        ax = ay = 0.
        for k, (a, b) in zip(KICK + DOWN, ka):
            u = t - k
            if u > 0: e = math.exp(-u * 5) * math.sin(u * 26); ax += a * e; ay += b * e
        return np.array([x0 + ax, y0 + ay, zw(t) + RL + NL * PIT])
    # 节点 0 = 扭蛋中心，1 = 吊环，2.. = 链环接头，最后 = 绞盘
    P = np.array([[x0, y0, Z0]] + [[x0, y0, Z0 + RL + i * PIT] for i in range(n)]); Q = P.copy(); D = np.array([RL] + [PIT] * NL); w = np.array([1 / 9.] + [1 / 3.] + [1.] * (n - 2) + [0.]); out = []; t = T0 - .5
    for s in range(int(round((T1 - T0 + .5) / dt)) + 1):
        f = (t - T0) * FPS
        if f > -1e-6 and abs(f - round(f)) < dt * FPS / 2 and len(out) <= NF and round(f) == len(out): out.append(P.copy())
        if t > REL: w[0] = 1 / 5.
        V = (P - Q) * .9985; Q = P.copy(); P = P + V; P[:, 2] -= G * dt * dt * (w > 0); P[-1] = anc(t)
        for _ in range(14):
            for i in range(len(D)):
                d = P[i + 1] - P[i]; l = np.linalg.norm(d); 
                if l > D[i] or i == 0: c = (l - D[i]) / l * d / (w[i] + w[i + 1] + 1e-12); P[i] += c * w[i]; P[i + 1] -= c * w[i + 1]
        t += dt
    return np.array(out[:NF + 1])
def sim():
    """扭蛋堆：松手以后由刚体模拟接管"""
    M_ = motion(); reset(); p, q = pile(); s = bpy.context.scene; s.render.fps = FPS; s.gravity = (0, 0, -G); bpy.ops.rigidbody.world_add(); rw = s.rigidbody_world; rw.substeps_per_frame = 24; rw.solver_iterations = 40; rw.time_scale = 1.
    def add(o, kind, shape, **k):
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); b = o.rigid_body; b.collision_shape = shape; b.friction = .75; b.restitution = .32; b.use_margin = True; b.collision_margin = 0.; [setattr(b, a, v) for a, v in k.items()]; o.select_set(False); return o
    for z, l in (((40, 40, 1), (0, 0, -.5)), ((1, 40, 60), (BX + .5, 0, 30)), ((1, 40, 60), (-BX - .5, 0, 30)), ((40, 1, 60), (0, BY + .5, 30)), ((40, 1, 60), (0, -BY - .5, 30)), ((.2, 4.6, 7.4), (4.4, BY - 2.2, 3.7)), ((4.0, .2, 7.4), (6.4, BY - 4.5, 3.7))): add(box(z, l), 'PASSIVE', 'BOX')
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=16, ring_count=8); me = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); ob = []
    for a, b in zip(p, q): o = link(bpy.data.objects.new('b', me)); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = b; ob.append(add(o, 'ACTIVE', 'SPHERE', use_deactivation=True, use_start_deactivated=True, deactivate_linear_velocity=1.2, deactivate_angular_velocity=2., linear_damping=.45, angular_damping=.88))
    h = link(bpy.data.objects.new('h', me)); h.rotation_mode = 'QUATERNION'; add(h, 'ACTIVE', 'SPHERE', mass=6., linear_damping=.05, angular_damping=.985); h.rigid_body.friction = .12; fr = int(round((REL - T0) * FPS)); h.rigid_body.kinematic = True
    PR = 330      # 先空跑一会儿，让整堆站稳
    for f in range(fr + 1): h.location = M_[f][0]; h.keyframe_insert('location', frame=f + 1 + PR); wb = .10 * max(0, min(1, (T0 + f / FPS - 26.55) / .9)) * math.sin(f * .75); h.rotation_quaternion = Quaternion((0, 1, 0), wb) @ Quaternion((1, 0, 0), wb * .8); h.keyframe_insert('rotation_quaternion', frame=f + 1 + PR)
    h.rigid_body.keyframe_insert('kinematic', frame=fr + 1 + PR); h.rigid_body.kinematic = False; h.rigid_body.keyframe_insert('kinematic', frame=fr + 2 + PR)
    s.frame_start = 1; s.frame_end = NF + 1 + PR; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = NF + 1 + PR; PP = []; QQ = []
    for f in range(1, NF + 2 + PR):
        s.frame_set(f)
        if f <= PR: continue
        m = [o.matrix_world for o in ob + [h]]; PP.append([tuple(x.translation) for x in m]); QQ.append([tuple(x.to_quaternion()) for x in m])
    PP, QQ = np.array(PP), np.array(QQ); pre = np.abs(PP[:fr] - PP[0]).max((0, 2)); PP[:fr, :-1] = PP[fr, :-1]; QQ[:fr, :-1] = QQ[fr, :-1]; mv = np.abs(PP - PP[0]).max((0, 2)); print('自己动的', int((pre[:-1] > .05).sum()), round(float(pre[:-1].max()), 3)); print('SIM hero', [round(float(v), 2) for v in PP[[0, 60, 120, fr, fr + 10, fr + 20, fr + 40, -1], -1, 2]], 'x', PP[-1, -1].round(2), '| moved', int((mv[:-1] > .05).sum()), 'swing', np.abs(M_[:, 0, :2] - [.15, .75]).max(0).round(2)); np.savez(W + '/sim/anim.npz', M=M_, P=PP, Q=QQ)
def openang(t):
    """爪子张开的角度"""
    r_ = sum(.035 * math.exp(-(t - k) * 9) * abs(math.sin((t - k) * 40)) for k in KICK if t > k); sl = .07 * max(0, min(1, (t - 27.42) / .26)) ** 2
    if t < REL: return r_ + sl
    u = t - REL; return .07 + .42 * (1 - math.exp(-u / .045) * math.cos(u * 34)) * 1.
def build():
    scene(); d = np.load(W + '/sim/anim.npz'); M_, P, Q = d['M'], d['P'], d['Q']; s = bpy.context.scene; s.render.fps = FPS; R0 = [o.matrix_world.to_quaternion() for o in HD['chain']]; H0 = HD['hero'][0].rotation_quaternion.copy(); Hq0 = Quaternion(Q[0, -1]); cl = HD['claw']; cl.rotation_mode = 'QUATERNION'; mv = np.abs(P - P[0]).max((0, 2))
    for i, (e, tt) in HD['caps'].items(): e.location = tt.location = P[0, i]; e.rotation_quaternion = Quaternion(Q[0, i])
    act = [i for i in HD['caps'] if mv[i] > .10]; cu = HD['cuff']; c0 = cu.location.copy(); acc = np.gradient(np.gradient(P[:, -1], axis=0), axis=0) * FPS * FPS; sl = np.zeros(3); hE, hT = HD['hero']; hT.rotation_mode = 'QUATERNION'
    for o in HD['chain'][NL:]: bpy.data.objects.remove(o)
    ch = HD['chain'][:NL]; [setattr(o, 'rotation_mode', 'QUATERNION') for o in ch]
    for i in act: HD['caps'][i][1].rotation_mode = 'QUATERNION'
    key = lambda o, f, rot=True: (o.keyframe_insert('location', frame=f), rot and o.keyframe_insert('rotation_quaternion', frame=f))
    for f in range(NF + 1):
        t = T0 + f / FPS; N = M_[f]; a = Vector(N[1] - N[0]).normalized(); tl = Vector((0, 0, 1)).rotation_difference(a); cl.location = Vector(N[0]) + a * 1.36; cl.rotation_quaternion = tl @ Quaternion((0, 0, 1), math.pi / 2 + .05 * math.sin((t - 24.5) * 1.9)); key(cl, f + 1)
        for pv in HD['arms']: pv.rotation_euler = (0, -openang(t), 0); pv.keyframe_insert('rotation_euler', frame=f + 1)
        for i, o in enumerate(ch): u, v = Vector(N[1 + i]), Vector(N[2 + i]); o.location = (u + v) / 2; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((v - u).normalized()) @ R0[i]; key(o, f + 1)
        hq = Quaternion(Q[f, -1]) @ Hq0.inverted(); hE.location = hT.location = P[f, -1]; hE.rotation_quaternion = hq @ H0; hT.rotation_quaternion = hq; key(hE, f + 1); key(hT, f + 1); sl = sl * .80 + np.clip(-acc[f] / 400., -.09, .09) * .20; cu.location = c0 + Vector(sl); cu.keyframe_insert('location', frame=f + 1)
        for i in act:
            e, tt = HD['caps'][i]; dq = Quaternion(Q[f, i]) @ Quaternion(Q[0, i]).inverted(); e.location = tt.location = P[f, i]; e.rotation_quaternion = Quaternion(Q[f, i]); tt.rotation_quaternion = Quaternion().slerp(dq, .35); key(e, f + 1); key(tt, f + 1)
    return P, act
def region(P, act, w, h, pad):
    """每一帧要重算的范围：爪子、主角，加上已经被砸动过的扭蛋"""
    from bpy_extras.object_utils import world_to_camera_view as wc
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = w, h; c = s.camera; bpy.context.view_layer.update(); d = np.load(W + '/sim/anim.npz')['M']; B = []; hit = np.zeros((0, 3))
    pr = lambda q, r_: [(v.x, v.y) for a in (-r_, r_) for b in (-r_, r_) for v in [wc(s, c, Vector((q[0] + a, q[1], q[2] + b)))]]
    for f in range(NF + 1):
        pts = pr(d[f, 0] + [0, 0, .3], 1.62) + pr(d[f, 1], .9)
        if f < STL: pts += pr(P[f, -1], 1.05)
        if HIT <= f < STL:
            for i in act: pts += pr(P[f, i], 1.02) + pr(P[0, i], 1.02)
        a = np.array(pts); B.append((max(0, a[:, 0].min() - pad / w), min(1, a[:, 0].max() + pad / w), max(0, a[:, 1].min() - pad * 1.5 / h), 1.))
    return np.array(B)
if __name__ == '__main__':
    m = sys.argv[1]; t = time.time()
    if m == 'sim': sim(); print('TIME', round(time.time() - t, 1)); sys.exit()
    P, act = build(); s = bpy.context.scene; print('BUILD', round(time.time() - t, 1), 'moving', len(act))
    if m == 'prev':
        d = W + '/prev'; os.makedirs(d, exist_ok=True); s.render.use_persistent_data = True
        for f in range(0, NF + 1, 5): s.frame_set(f + 1); render(f'{d}/{f // 5:04d}.png', 352, 198, 5, exposure=.5, look='STD', bounces=8)
    if m in ('plate', 'go'):
        w, h, spp = map(int, sys.argv[2:5]); B = region(P, act, w, h, 38); print('REGION', [round(float(((b[1] - b[0]) * (b[3] - b[2]))), 2) for b in B[::40]]); np.save(W + '/box.npy', B)
        d = W + '/anim'; os.makedirs(d, exist_ok=True); s.render.use_motion_blur = True; nt_ = int(os.environ.get('JS_THREADS', 0)); s.render.threads_mode = 'FIXED' if nt_ else 'AUTO'; s.render.threads = nt_ or 4; s.render.motion_blur_shutter = .5; s.render.use_persistent_data = True
        if m == 'plate':      # 两张底板：砸之前（没有爪子和主角）、停稳之后（没有爪子）
            def hide(o, v): o.hide_render = v; [hide(c, v) for c in o.children]
            hide(HD['claw'], True); [hide(o, True) for o in HD['chain'][:NL]]; hE, hT = HD['hero']; hide(hE, True); hide(hT, True); s.frame_set(1); render(d + '/plateA.png', w, h, spp, exposure=.5, look='STD', bounces=14); hide(hE, False); hide(hT, False); s.frame_set(STL + 1); render(d + '/plateB.png', w, h, spp, exposure=.5, look='STD', bounces=14)
        else:
            for f in ([int(x) for x in sys.argv[5].split(',')] if ',' in sys.argv[5] else range(int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]) if len(sys.argv) > 7 else 1)):
                o = f'{d}/{f:04d}.png'
                if os.path.exists(o): continue
                b = B[f]; s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = [float(v) for v in b]; t1 = time.time(); s.frame_set(f + 1); tp = f'{d}/tmp{os.getpid()}.png'; render(tp, w, h, spp, exposure=.5, look='STD', bounces=14); os.replace(tp, o); print('F', f, round(time.time() - t1, 1), flush=True)
    print('TIME', round(time.time() - t, 1))
