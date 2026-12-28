# The fig that takes the house: si01 (droppings on the third-floor ledge) · si02 (a seed in the crack, macro) · si03 (it sprouts) · si04 (roots lever the bricks) · si05 (the neighbour's concrete column) · si06 (rust bursts the concrete)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32); R = random.Random(5); N_ = lambda x, y, z=0.0, s=1.0: noise.noise(Vector((x * s, y * s, z)))
smooth = lambda x: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, x)))

if SHOT == 'si01':
    light('day', SUNNY, rot=130, elev=17, azim=214, sun=9.5, k=3700, sky=.55, fill=.42, fog=.010, exposure=.18, falloff=9, g=.65); TOP, YB, YF = 7.45, -.74, -.96
    # one dense skin around the parapet rail: up the inside, over the top, down the outside
    r_ = .014; LEN = [.24, 1.5708 * r_, (YB - YF) - 2 * r_, 1.5708 * r_, .10]
    def prof(s):
        if s < LEN[0]: return YB, TOP - r_ - LEN[0] + s, 1, 0
        s -= LEN[0]
        if s < LEN[1]: a = s / r_; return YB - r_ + r_ * math.cos(a), TOP - r_ + r_ * math.sin(a), math.cos(a), math.sin(a)
        s -= LEN[1]
        if s < LEN[2]: return YB - r_ - s, TOP, 0, 1
        s -= LEN[2]
        if s < LEN[3]: a = s / r_; return YF + r_ - r_ * math.sin(a), TOP - r_ + r_ * math.cos(a), -math.sin(a), math.cos(a)
        return YF, TOP - r_ - (s - LEN[3]), -1, 0
    S0 = sum(LEN); SC = LEN[0] + LEN[1]; W_ = .75; nx, ns = 900, 380; V, white, dark, moss, wet = [], [], [], [], []
    yc = lambda x: SC + .085 + .030 * N_(x, 3, 0, 3.1) + .010 * N_(x, 5, 0, 17) + .003 * N_(x, 9, 0, 70)                         # the crack runs along the rail
    drops = [(.035, SC + .062, .024), (.010, SC + .040, .013), (.066, SC + .080, .009), (.055, SC + .030, .006), (-.012, SC + .072, .005), (.082, SC + .050, .004), (.028, SC + .006, .008), (.040, SC + .108, .010)]
    for j in range(ns + 1):
        s = S0 * j / ns; y, z, ny_, nz_ = prof(s)
        for i in range(nx + 1):
            x = -W_ + 2 * W_ * i / nx; h = .0016 * N_(x, s, 1, 21) + .0009 * N_(x, s, 4, 80) + .0022 * N_(x, s, 7, 6); c = 0
            cw = .0012 + .0062 * math.exp(-((x - .02) / .20) ** 2) * (1 + .5 * N_(x, 0, 2, 40)); d = abs(s - yc(x))
            if d < cw * 2.2: c = smooth(1.35 - d / cw); h -= .017 * c
            bx = .16 + .05 * N_(s, 2, 0, 30) + (s - SC) * .35; d2 = abs(x - bx)                                                    # a branch crack down the inner face
            if s < yc(x) and d2 < .004: q = smooth(1.3 - d2 / .0014); c = max(c, q * .8); h -= .008 * q
            w = 0; p = 0; wob = 1 + .55 * N_(x, s, 11, 95) + .35 * N_(x, s, 12, 40)
            for a, b, rr in drops: k = math.hypot(x - a, (s - b) * 1.05) / (rr * wob); w = max(w, smooth((1.10 - k) / .22)); p = max(p, smooth((.58 - k) / .3) if rr > .012 else 0)
            if .012 < x < .058 and s < SC + .05: k = abs(x - .036 - .004 * N_(s, 1, 0, 25)) / (.0055 * (1 + .4 * N_(s, 8, 0, 60))); w = max(w, smooth((1.1 - k) / .3) * smooth((s - SC + .16) / .03))   # and runs over the edge
            w *= 1 - c * .9; h += .0021 * w * (1 + .5 * N_(x, s, 13, 120)) + .0022 * p * (1 + N_(x, s, 14, 160)); m = smooth((.55 * c + .35 * N_(x, s, 20, 9) + .25 * N_(x, s, 21, 50) - .10) / .22) * (1 - w) * (.4 + .6 * nz_)
            V.append((x, y + ny_ * h, z + nz_ * h + .0015 * m * (1 + N_(x, s, 22, 300)))); white.append(w); dark.append(p); moss.append(m); wet.append(c)
    F = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(ns) for i in range(nx)]
    con = pbr('painted_concrete_02', .55, (.78, .74, .66), bump=.7, grime=.30, sat=.5, wet=.28, rough=(.0, .9)); mt = stain(con, 'reu', (.040, .060, .014), .9, noise_=.5); mt = stain(mt, 'khe', (.018, .014, .010), .8, new=False); mt = stain(mt, 'phan', (.78, .77, .70), .55, new=False, noise_=.12); mt = stain(mt, 'thit', (.085, .018, .045), .22, new=False, noise_=.6)
    o = mesh('GoLanCan', V, F, mt, True)
    for k, v in (('reu', moss), ('khe', wet), ('phan', white), ('thit', dark)): paintv(o, k, v)
    for x0, x1 in ((-2.4, -W_), (W_, 2.4)): box('GoXa', (x1 - x0, YB - YF, .34), ((x0 + x1) / 2, (YB + YF) / 2, TOP - .172), con, .012)
    seedm = plain('HatSi', (.50, .33, .15), .35, coat=.3); K = [ico('HS%d' % i, .00085, 1, .3, i, None, (1, .8, .72)) for i in range(3)]
    pts = []
    for _ in range(170): a = R.uniform(0, 6.283); q = .017 * R.random() ** .6; pts.append((.035 + q * math.cos(a), YB - r_ - .062 - q * math.sin(a) + 0, TOP + .0052))
    for i, p in enumerate(pts): o = put(K[i % 3].data, 'hat'); o.location = p; o.rotation_euler = (R.uniform(0, 6), R.uniform(0, 6), 0)
    for k in K: k.data.materials.append(seedm); k.hide_render = True
    wd = plain('Nuoc', (1, 1, 1), .02, transmission=1.0, ior=1.33, smudge=0)
    for i in range(90): x = R.uniform(-.5, .5); y = R.uniform(YF + .02, YB - .02); q = R.uniform(.0012, .0038); o = ico('Giot', q, 2, .1, i, wd, (1, 1, .55)); o.location = (x, y, TOP + .0012); o.visible_shadow = False
    # rain still falling from the roof edge, lit from behind
    for i in range(16):
        o = ico('Roi', R.uniform(.0018, .0032), 1, 0, 0, wd, (1, 1, 1.25)); o.visible_shadow = False; x, y, t0, per = R.uniform(-.7, .7), R.uniform(-1.02, -1.0) - R.random() * .3, R.uniform(-.8, 0), R.uniform(.8, 1.3)
        for f in range(int(SEC * 30) + 2): t = (f / 30 - t0) % per; o.location = (x, y, 9.6 - 4.9 * t * t); o.keyframe_insert('location', frame=1 + f * 2)
    # the lane beyond: wet roofs, trees, houses fading into gold
    A_ = .22
    def side(objs, x, y, rot):
        bpy.context.view_layer.update(); M_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
        for o in objs: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = None; c.matrix_world = M_ @ o.matrix_world
    old = set(bpy.data.objects); kinds = []
    for a in (dict(floors=2, H0=2.9, w=3.9, seed=8, paint=(.62, .78, .74), tank=False), dict(floors=2, H0=3.2, H=2.9, w=4.1, seed=12, paint=(.95, .66, .52), tank=False), dict(floors=3, H0=3.1, w=4.0, seed=19, paint=(.72, .80, .84)), dict(floors=4, w=3.8, seed=15, paint=(1, .93, .80))):
        o0 = set(bpy.data.objects); tube_house(age=A_, number=False, **a); kinds.append([o for o in bpy.data.objects if o not in o0])
    for x, k in ((-8.4, 2), (-4.2, 1), (-.1, 0), (4.0, 1), (8.1, 0), (12.2, 3)): side(kinds[k], x, -4.1, 180)
    for y0 in (-17.5, -34, -52):
        for i in range(9): k_ = R.choice((0, 1, 2, 3) if y0 < -20 else (0, 1, 2)); side(kinds[0 if (y0, i) == (-17.5, 3) else k_], -17 + i * 4.15 + R.uniform(-.2, .2), y0, R.choice((0, 180)))      # house 3 kept low: open sky and sun on the terrace
    for k in kinds:
        for o in k: o.hide_render = True
    for i in range(7): model('island_tree_02', (-14 + i * 4.8 + R.uniform(-1, 1), R.uniform(-27, -23), 0), R.uniform(0, 360), R.uniform(1.3, 1.9))
    model('island_tree_02', (-3.2, -13.8, 0), 70, 1.25); model('island_tree_02', (2.6, -14.6, 0), 200, 1.4)
    for x, y, s in ((-1.55, -5.0, 1.0), (-1.1, -5.3, .7), (.95, -4.9, .8), (1.5, -5.2, 1.1), (3.3, -5.4, .9)): model('potted_plant_01', (x, y, 6.06), R.uniform(0, 360), s)
    # the neighbour's roof terrace a year on: rain on the slab, weeds in the corners, the washing nobody took in
    DZ = 6.05; q_ = random.Random(4); san = pbr('concrete_moss', 3.0, (.50, .50, .48), bump=.22, grime=.45, wet=.75, puddle=.66, moss=.45, sat=.6, rag=1.4); box('SanUot', (3.40, 7.6, .012), (-.1, -8.0, DZ + .006), san, 0)
    sat_ = plain('OngKem', (.42, .43, .42), .42, metal=.8, smudge=.5); YL, ZL = -6.9, DZ + 1.86; tubes('CotPhoi', [([(x, YL, DZ), (x, YL, ZL + .05)], None) for x in (-1.72, 1.52)], .019, sat_, 12)
    tubes('DayPhoi', [([(-1.72 + 3.24 * i / 16, YL, ZL - .045 * math.sin(math.pi * i / 16)) for i in range(17)], None)], .0032, plain('DayDu', (.10, .22, .32), .6), 6)
    kz = lambda x: ZL - .045 * math.sin(math.pi * (x + 1.72) / 3.24)
    def vai(name, col):                                                                                                            # cotton after a rainy season: bleached on top, mould and splashed mud at the hem
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); g = t('ShaderNodeTexCoord').outputs['Object']; z = t('ShaderNodeSeparateXYZ', Vector=g).outputs['Z']
        n1 = t('ShaderNodeTexNoise', Vector=g, Scale=7.0, Detail=5.0).outputs[0]; n2 = t('ShaderNodeTexNoise', Vector=g, Scale=34.0, Detail=4.0).outputs[0]
        c = t.mix(t.math('MULTIPLY', t.ramp(z, -.42, -.02), t.ramp(n1, .30, .70, .25, .75)), col, tuple(x * .55 + .26 for x in col)); c = t.mix(t.math('MULTIPLY', t.ramp(z, -.25, -.85, 0, 1), t.ramp(n1, .46, .62, 0, .75)), c, (.085, .070, .045)); c = t.mix(t.ramp(n2, .63, .70, 0, .55), c, (.030, .032, .024))
        b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.92, Specular_IOR_Level=.15); tr = t('ShaderNodeBsdfTranslucent', Color=c); mx = t('ShaderNodeMixShader', Factor=.30)
        nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); out = t('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs['Surface']); return m
    def treo(k, cx, parts, col, yaw, roll=0.0, amp=5.0, moc=None):                                                                 # parts = tubes of rings in metres from the line; swings and turns in the wind
        V, F = [], []
        for rings in parts:
            b, n = len(V), len(rings[0]); V += [p for r in rings for p in r]; F += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
        o = mesh('AoPhoi%d' % k, V, F, vai('Vai%d' % k, col), True); o.location = (cx, YL, kz(cx))
        for f in range(1, int(SEC * FPS) + 14, 5):
            t = f / FPS; o.rotation_euler = (math.radians(-amp * (.9 + .8 * math.sin(t * 2.6 + k * .9) + .3 * math.sin(t * 5.7 + k * 1.7))), math.radians(roll), math.radians(yaw + amp * 1.5 * math.sin(t * 1.9 + k * 1.3))); o.keyframe_insert('rotation_euler', frame=f)
        if moc: h = tubes('MocAo%d' % k, moc, .0040, nhua, 8); h.parent = o
        return o
    TH = [(math.cos(2 * math.pi * i / 80), math.sin(2 * math.pi * i / 80)) for i in range(80)]
    def ao(s, dai, k):                                                                                                             # a shirt on its hanger: shoulders slope off the wire, folds deepen towards the hem
        q = random.Random(k); p = [q.uniform(0, 6.28) for _ in range(6)]; body = []; D0 = .055
        gap = lambda i, w: .55 * math.sin(i * .55 + p[0] + w * 1.3) + .38 * math.sin(i * .94 + p[1] - w * 1.9) + .30 * math.sin(i * .31 + p[2] + w * .6)
        for j in range(44):
            w = j / 43; r = []
            for i, (c, sn) in enumerate(TH):
                a = abs(c); top = (.03 + .080 * (a - .33) / .67) if a >= .33 else .03 + (.080 if sn < 0 else .016) * (1 - (a / .33) ** 2) ** .6
                f = (.003 + .034 * w ** 1.1) * gap(i, w) * (1 - .55 * a ** 6); hw = (.212 + .036 * smooth(w * 4.5) - .020 * w); dp = (.004 if a >= .33 else .022) * (1 - smooth(w * 6)) + .062 * smooth(w * 3.2)
                r.append((s * (hw * c + .35 * f * c), s * (dp * sn + f * (1 if sn >= 0 else -1) * min(1, abs(sn) * 3)), -D0 - s * (top + (.70 + .010 * math.sin(i * .47 + p[3]) - top) * w)))
            body.append(r)
        parts = [body]
        for sd in (-1, 1):
            an = math.radians(54 if dai < .3 else 80) + q.uniform(-.06, .10); ux, uz = sd * math.cos(an), -math.sin(an); r_ = []
            for j in range(24):
                w = j / 23; e_ = smooth(min(1, w * (3 if dai < .3 else 7))); ax, az = sd * math.sin(an) * e_, 1 - (1 - math.cos(an)) * e_; hh = (.096 - (.010 if dai < .3 else .034) * w); r = []
                for i, (c, sn) in enumerate(TH):
                    f = .010 * (.4 + w) * math.sin(i * .63 + p[4] + sd + w * 5) + .006 * math.sin(i * .31 + p[5] + w * 9)
                    r.append((s * (sd * .196 + ux * dai * w + ax * hh * c), s * ((.018 + .016 * e_) * sn + f), -D0 - s * (.205 - uz * dai * w - az * hh * c)))
                r_.append(r)
            parts.append(r_)
        return parts
    def quan(s, k):                                                                                                                # trousers pegged at the waist: one piece down to the crotch, then two legs
        q = random.Random(k); p = [q.uniform(0, 6.28) for _ in range(4)]; parts = []
        for sd in (-1, 1):
            r_ = []
            for j in range(44):
                w = j / 43; hw = .106 - .026 * smooth((w - .22) * 6); dp = .006 + .040 * smooth(w * 3); r = []
                for i, (c, sn) in enumerate(TH): f = (.002 + .015 * w) * (math.sin(i * .47 + p[0] + sd + w * 2) + .6 * math.sin(i * .31 + p[1] - w * 3)); r.append((s * (sd * (.100 + .018 * w) + hw * c + f * .3), s * (dp * sn + f), -.004 - s * (w * .96 + .014 * (1 - w) * math.cos((sd * .1 + hw * c) * 15))))
                r_.append(r)
            parts.append(r_)
        return parts
    khan = [[[(.125 * (1 - .95 * w) * c + .012 * w, .004 * sn + (.004 + .020 * w) * math.sin(c * 5 + w * 4), -.004 - .44 * w - .010 * (1 - c * c) * (1 - w)) for c, sn in TH] for w in [j / 30 for j in range(31)]]]
    nhua = plain('NhuaMoc', (.10, .30, .55), .4); moc_ = lambda s: [([(-.205 * s, 0, -.055 - .105 * s), (0, 0, -.055 - .012 * s), (.205 * s, 0, -.055 - .105 * s), (-.205 * s, 0, -.055 - .105 * s)], None), ([(0, 0, -.067), (0, 0, -.012), (.004, .010, .006), (.004, .002, .013), (.004, -.012, .004)], None)]
    for k, cx, s, dai, col, yaw, roll in ((1, -1.38, 1.05, .20, (.13, .20, .28), 38, 3), (3, -.36, .74, .19, (.62, .61, .56), -34, -4), (6, .92, 1.0, .52, (.40, .32, .21), 44, 5), (7, 1.30, .98, .20, (.30, .085, .075), 52, -3)): treo(k, cx, ao(s, dai, k), col, yaw, roll, 5.0, moc_(s))
    treo(2, -.84, quan(1.0, 2), (.050, .058, .080), 7, 0, 3.5); treo(5, .44, quan(.72, 5), (.035, .048, .095), -6, 0, 4.0); treo(4, .10, khan, (.55, .030, .022), 4, 0, 9.0)
    boxes('KepAo', [((.011, .020, .055), (x, YL, kz(x) - .006)) for x in (-1.0, -.68, .32, .56, .00, .20)], plain('NhuaKep', (.70, .28, .10), .4))
    for x, y, s, p in ((-1.62, -4.75, .8, 'weed_plant_02'), (1.42, -5.2, .9, 'weed_plant_02'), (-1.66, -6.3, .55, 'fern_02'), (1.48, -7.9, .7, 'fern_02'), (-1.60, -8.4, 1.0, 'weed_plant_02'), (.55, -9.6, .8, 'nettle_plant'), (-.35, -5.9, .45, 'weed_plant_02'), (.72, -5.5, .40, 'fern_02')): model(p, (x, y, DZ + .01), q_.uniform(0, 360), s)
    lv, lf_ = [], []
    for i in range(260):
        x, y, a, s, c = q_.uniform(-1.7, 1.5), q_.uniform(-10.5, -4.3), q_.uniform(0, 6.283), q_.uniform(.022, .042), q_.uniform(.2, 1); b = len(lv); ca, sa = math.cos(a), math.sin(a)
        for u, v, h in ((-1, 0, .1), (-.35, .42, .3), (.4, .36, .25), (1.15, 0, .5), (.4, -.36, .25), (-.35, -.42, .3), (0, 0, .02)): lv.append((x + s * (u * ca - v * sa), y + s * (u * sa + v * ca), DZ + .015 + s * h * c * .5))
        lf_ += [(b + 6, b + j, b + (j + 1) % 6) for j in range(6)]
    mesh('LaRung', lv, lf_, leaf_mat('LaKho', (.20, .105, .035), (.30, .17, .05), .6), True); ghe = model('plastic_monobloc_chair_01', (.95, -8.9, DZ + .36), 30, .95, tilt=(88, 0)); bpy.context.view_layer.update(); ghe.location.z += DZ + .014 - min((c.matrix_world @ v.co).z for c in ghe.children_recursive if c.type == 'MESH' for v in c.data.vertices)
    bon = plain('Inox', (.66, .67, .67), .24, metal=1, smudge=.6); hp = [(0, 0), (.46, 0), (.50, .03)] + [p for z in (.18, .44, .70, .96) for p in ((.50, z - .03), (.514, z), (.50, z + .03))] + [(.50, 1.14), (.46, 1.21), (.17, 1.33), (.17, 1.40), (0, 1.41)]
    for x, y in ((-3.75, -10.9), (4.6, -13.5)): lathe('Bon', hp, bon, 96, (x, y, DZ + .62)); boxes('GiaBon', [((.05, .05, .62), (x + a, y + b, DZ + .31)) for a in (-.38, .38) for b in (-.38, .38)] + [((.86, .05, .05), (x, y + b, DZ + .60)) for b in (-.38, .38)] + [((.05, .86, .05), (x + a, y, DZ + .60)) for a in (-.38, .38)], sat_)
    ground('Dat', -60, 60, -120, 0, 30, lambda x, y: 0, pbr('painted_concrete_02', 3, (.5, .5, .48), wet=.7, puddle=.4))
    model('fern_02', (-.52, -.60, 7.33), 40, .55); model('fern_02', (.66, -1.02, 7.40), 200, .45)
    c, tg, fo = shot('static', 50, 4.5, (.17, .12, 8.30), (-.10, -4.0, 7.85), focus=(0, -5, 7.6))
    g_ = np.linspace(0, 1, 401); w_ = g_ ** .7 * (1 - g_) ** 2.2; w_ = np.cumsum(w_) / w_.sum(); f_ = lambda u: float(np.interp(min(1, u / .95), g_, w_))      # quick away from the roofs, long and soft onto the seedling
    A, B, U = Vector((.17, .12, 8.30)), Vector((.072, -.375, 7.62)), [i / 14 for i in range(15)]; d0, d1 = (Vector((-.35, -3.4, 7.75)) - A).normalized(), (Vector((.030, -.812, 7.452)) - B).normalized()
    keys(c, 'location', [(SEC * u, A.lerp(B, f_(u))) for u in U], ease=0); keys(tg, 'location', [(SEC * u, A.lerp(B, f_(u)) + d0.slerp(d1, f_(u)) * (3.6 - 3.126 * f_(u))) for u in U], ease=0)
    keys(fo, 'location', [(0, (0, -4.6, 7.2)), (SEC * .30, (0, -2.6, 7.4)), (SEC * .60, (.03, -.805, 7.454)), (SEC, (.03, -.805, 7.454))], ease=.1)
    done(OUT, 1536, 768)

if SHOT in ('si02', 'si03'):                                                                       # 1 unit = 1 cm from here on
    light('day', SUNNY, rot=0, elev=24, azim=38, sun=7.5, k=4000, sky=.22, fill=.20, exposure=.15, air=False, fog=0, soft=1.2)
    yc = lambda x: .10 + .10 * N_(x, 3, 0, 1.1) + .035 * N_(x, 5, 0, 5) + .010 * N_(x, 5, 0, 19); cw = lambda x: .115 + .045 * N_(x, 7, 0, 2.2) + .02 * N_(x, 8, 0, 9)
    SEED = (.03, yc(.03) - .005, -.045)
    def hgt(x, y):
        h = .035 * N_(x, y, 1, 1.7) + .022 * N_(x, y, 2, 6) + .012 * abs(N_(x, y, 3, 14)) + .006 * N_(x, y, 4, 38); d = (y - yc(x)) / cw(x); c = smooth(1.45 - abs(d)); crumb = .5 + .5 * N_(x, y, 9, 22)
        q = math.hypot((x + .95) * .8, y - .62) + .22 * N_(x, y, 5, 1.6) + .07 * N_(x, y, 6, 7); w = smooth((.92 - q) / .16); w *= 1 - smooth(1.7 - abs(d))
        h += w * ((.050 + .055 * N_(x, y, 12, 4) + .030 * N_(x, y, 13, 15)) if SHOT == 'si03' else (.085 + .05 * N_(x, y, 12, 5) + .02 * N_(x, y, 13, 18))); floor_ = -.105 + .03 * crumb if abs(x - .03) < .34 else -.38 + .06 * crumb; k = smooth((abs(x - .03) - .22) / .3); floor_ = (-.075 + .03 * crumb) * (1 - k) + (-.42 + .06 * crumb) * k
        return h * (1 - c) + floor_ * c, w, c
    def field(name, x0, x1, y0, y1, n, mat):
        m = max(2, round(n * (y1 - y0) / (x1 - x0))); V, a, b, g = [], [], [], []
        for j in range(m + 1):
            for i in range(n + 1):
                x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m; z, w, c = hgt(x, y); V.append((x, y, z)); a.append(w); b.append(c); g.append(smooth((.35 * N_(x, y, 30, 1.3) + .3 * N_(x, y, 31, 6) + .35 * c - .16) / .2) * (1 - w))
        o = mesh(name, V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat, True); paintv(o, 'phan', a); paintv(o, 'khe', b); paintv(o, 'reu', g); return o
    con = pbr('painted_concrete_02', 7.0, (.66, .60, .52), bump=1.0, sat=.6, grime=0, wet=.35); con = stain(con, 'reu', (.045, .062, .016), .85, noise_=.4); con = stain(con, 'khe', (.050, .034, .021), .8, new=False, amount=.85); con = stain(con, 'phan', (.56, .52, .43), .85, new=False, noise_=.55, amount=.85) if SHOT == 'si03' else stain(con, 'phan', (.80, .78, .70), .6, new=False, noise_=.10)
    field('Gan', -1.5, 1.5, -.8, 1.4, 900, con); field('Xa', -9, 9, 1.4, 11, 420, con); field('Trai', -4.5, -1.5, -.8, 1.4, 160, con); field('Phai', 1.5, 4.5, -.8, 1.4, 160, con); field('Truoc', -3, 3, -3, -.8, 200, con)
    # sand: quartz, brick dust, dark grit
    G = [plain('Cat%d' % i, c, .45, bump=.4, bscale=30, transmission=tr, smudge=.4) for i, (c, tr) in enumerate((((.72, .60, .44), .0), ((.50, .40, .30), 0), ((.42, .16, .08), 0), ((.12, .11, .10), 0), ((.80, .76, .68), 0)))]; K = [ico('Hat%d' % i, 1, 2, .8, i, G[i % 5], (1, .8, .7), 1.4) for i in range(10)]
    for k in K: k.hide_render = True
    def grain(x, y, q, lift=.3): o = put(K[R.randrange(10)].data, 'cat'); o.location = (x, y, hgt(x, y)[0] + q * lift); o.scale = (q,) * 3; o.rotation_euler = (R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6))
    for _ in range(1500):
        x = R.uniform(-1.4, 1.4); y = yc(x) + R.gauss(0, 1) * cw(x) * .75; q = .008 + .030 * R.random() ** 2.4
        if math.hypot(x - SEED[0], (y - SEED[1])) > .085 + q: grain(x, y, q)
    for _ in range(900):
        x, y = R.uniform(-1.5, 1.5), R.uniform(-.75, 1.9); q = .006 + .030 * R.random() ** 5
        if hgt(x, y)[1] < .3 and math.hypot(x - SEED[0], y - SEED[1]) > .10 + q: grain(x, y, q)
    # pulp of the fig with more seeds, stuck in the droppings
    pulp = plain('ThitQua', (.10, .016, .045), .18, coat=.6, sss=.2, bump=.6, bscale=20); hs = plain('HatSi', (.56, .33, .13), .30, coat=.35, bump=.25, bscale=60, sss=.12)
    for i in range(9): x, y = -1.02 + R.gauss(0, .24), .66 + R.gauss(0, .2); o = ico('Thit%d' % i, R.uniform(.07, .17), 4, .9, i, pulp, (1, .8, .42), 2.2); o.location = (x, y, hgt(x, y)[0] + .03)
    def seed(x, y, z, rot, s=1.0): o = ico('HatSi', .052 * s, 3, .16, R.randrange(99), hs, (1.0, .78, .72), 1.3); o.location = (x, y, z); o.rotation_euler = [math.radians(a) for a in rot]; return o
    for i in range(16): x, y = -.95 + R.gauss(0, .30), .60 + R.gauss(0, .22); seed(x, y, hgt(x, y)[0] + .035 + R.uniform(0, .05), (R.uniform(0, 360), R.uniform(0, 360), 0), R.uniform(.85, 1.1))
    hero = seed(*SEED[:2], hgt(*SEED[:2])[0] + .040, (12, 8, 25))
    # a sesame seed beside it: a flat teardrop, 3 mm
    V, F = [], []; n, m = 40, 24
    for i in range(n + 1):
        u = i / n; r = .092 * math.sin(math.pi * u ** .72) ** .75 * (1.0 if 0 < i < n else 0)
        for k in range(m): a = 6.28318 * k / m; V.append((.30 * (u - .5), r * math.cos(a), r * .46 * math.sin(a) * (1 + .10 * math.cos(a * 2))))
    F = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(n) for k in range(m)]
    o = mesh('Vung', V, F, plain('Vung', (.74, .58, .36), .42, coat=.15, sss=.25, bump=.35, bscale=40), True); sx, sy = .46, -.10; o.location = (sx, sy, max(hgt(sx + a, sy + b)[0] for a in (-.12, 0, .12) for b in (-.05, 0, .05)) + .034); o.rotation_euler = (math.radians(4), math.radians(3), math.radians(24))
    wd = plain('Nuoc', (1, 1, 1), .01, transmission=1.0, ior=1.33, smudge=0)
    for x, y, q in ((-.42, -.16, .085), (-.62, -.30, .045), (.28, -.42, .055), (.80, .50, .10), (-.20, .62, .07), (.52, .85, .08), (1.05, .10, .05)): o = ico('Giot', q, 4, .06, x, wd, (1, 1, .62)); o.location = (x, y, hgt(x, y)[0] + q * .30); o.visible_shadow = False
    # moss stalks and, far behind, leaves turned into discs of light
    ms = leaf_mat('Reu', (.055, .095, .016), (.13, .20, .04), .6); B = []
    for i in range(5):
        V, F = [], []
        for k in range(16): a, t_ = R.uniform(0, 6.283), R.random(); h = .17 * t_; l = .055 * (1.15 - t_ * .6); b = len(V); d = Vector((math.cos(a), math.sin(a), .75)); s_ = Vector((-math.sin(a), math.cos(a), 0)) * .009; p = Vector((0, 0, h)); V += [p - s_, p + s_, p + d * l * .6 + s_ * .8, p + d * l, p + d * l * .6 - s_ * .8]; F.append((b, b + 1, b + 2, b + 3, b + 4))
        o = mesh('Reu%d' % i, V, F, ms, True); o.hide_render = True; B.append(o)
    pts = []
    for _ in range(9000):
        x, y = R.uniform(-2.6, 2.6), R.uniform(-.3, 4.5); z, w, c = hgt(x, y)
        if w < .1 and c < .5 and .35 * N_(x, y, 30, 1.3) + .3 * N_(x, y, 31, 6) > .10 and math.hypot((x - .22) * .8, y - .02) > .60: pts.append((x, y, z - .01))
    col_ = scatter(pts, B, (.6, 1.5), None, 24, 3, 'ReuMoc')
    for o in col_.objects: o.hide_render = False
    far = plain('Phong', (.11, .16, .055), .9, emit=.25); bg = mesh('Phong', [(-60, 46, -30), (60, 46, -30), (60, 46, 40), (-60, 46, 40)], [(0, 1, 2, 3)], far); bg.visible_shadow = False
    for i in range(70): c = R.choice(((1, .78, .42), (.65, .85, .35), (1, .92, .7), (.45, .70, .30))); o = ico('Bk', R.uniform(.10, .36), 1, 0, 0, plain('Bk%d' % i, c, .5, emit=R.uniform(1.0, 6.0))); o.location = (R.uniform(-9, 9), R.uniform(20, 44), R.uniform(-7, 6)); o.visible_shadow = False
    lamp('AREA', (-3.2, -2.6, 3.4), (0, 0, 0), 26, 5200, 3.0, 3.0, spec=.6)
    if SHOT == 'si03':
        # the sprout: a hook that breaks out, straightens and opens two round leaves
        z0 = hgt(*SEED[:2])[0] + .03; seg = 26; G_ = lambda t: 0 if t < .22 else 1.12 * smooth((t - .22) / 1.05) - .12 * smooth((t - 1.05) / .5)
        def spine(g):
            L = .02 + .52 * g; hook = math.radians(172) * (1 - smooth((g - .35) / .6)); lean = .30 * math.sin(g * 9) * (1 - g * .6); p = Vector((SEED[0], SEED[1], z0 - .06)); P_ = [p.copy()]
            for i in range(seg): s = i / (seg - 1); a = hook * smooth((s - .55) / .45) + lean * .35 * s; p = p + Vector((math.sin(a) * .85, -math.sin(a) * .25 - .06 * s, math.cos(a))) * (L / seg); P_.append(p.copy())
            return P_
        st = [i / 14 * 1.12 for i in range(15)]; stages = []
        for g in st: V, F = rod(spine(g), [.029 * (.55 + .45 * smooth(g * 2)) * (1.15 - .45 * i / seg) for i in range(seg + 1)], 14, .10, 2); stages.append(V)
        stem = plain('Than', (.40, .46, .19), .60, sss=.35, bump=.15, bscale=40); morph('Mam', stages, F, lambda t: min(14, G_(t) / 1.12 * 14), stem, 60)
        lm = leaf_mat('LaMam', (.085, .185, .030), (.17, .30, .06), .55); t_ = T(lm.node_tree); xy = t_('ShaderNodeSeparateXYZ', Vector=t_('ShaderNodeTexCoord').outputs['UV']); ax_ = t_.math('ABSOLUTE', t_.math('SUBTRACT', xy.outputs['X'], .5)); vn_ = t_.math('ABSOLUTE', t_.math('SUBTRACT', t_.math('FRACT', t_.math('SUBTRACT', t_.math('MULTIPLY', xy.outputs['Y'], 6.0), t_.math('MULTIPLY', ax_, 3.2))), .5))
        vn_ = t_.math('MINIMUM', t_.ramp(vn_, 0, .10, 0, 1), t_.ramp(ax_, 0, .05, 0, 1)); hn_ = t_.math('ADD', t_.math('MULTIPLY', vn_, .6), t_.math('MULTIPLY', t_('ShaderNodeTexNoise', Vector=t_('ShaderNodeTexCoord').outputs['Object'], Scale=90.0, Detail=3.0).outputs[0], .5)); pb_ = next(q for q in lm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); lm.node_tree.links.new(t_('ShaderNodeBump', Strength=.45, Distance=.006, Height=hn_).outputs[0], pb_.inputs['Normal']); t_.put(pb_, 'Base Color', t_.mix(vn_, (.125, .220, .060), (.085, .190, .032)))
        next(q for q in lm.node_tree.nodes if q.type == 'MIX_SHADER').inputs[0].default_value = .22
        for side in (1, -1):
            V, F = [], []; n, m = 20, 10
            for i in range(n + 1):
                u = i / n; w = .135 * math.sin(math.pi * min(1, u * .94 + .03) ** .8) ** .62; notch = .035 * smooth((u - .86) / .14)
                for j in range(m + 1): v = j / m * 2 - 1; V.append((.30 * u - notch * (1 - abs(v)) ** 2, w * v, .030 * v * v + .05 * u * u - .012 * math.sin(u * 3.1)))
            F = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(n) for j in range(m)]; o = mesh('LaMam', V, F, lm, True, uv=[(k % (m + 1) / m, k // (m + 1) / n) for f in F for k in f]); s = o.modifiers.new('day', 'SOLIDIFY'); s.thickness = .008; o.rotation_mode = 'QUATERNION'
            for f in range(int(SEC * 60) + 2):
                t = f / 60; g = G_(t); P_ = spine(g); d = (P_[-1] - P_[-3]).normalized(); op = math.radians(4 + 74 * smooth((t - .85) / .75)); x_ = Vector((.92, -.38, 0)); x_ = (x_ - d * x_.dot(d)).normalized() * side; ax = d * math.cos(op) + x_ * math.sin(op); up = (x_ * -math.cos(op) + d * math.sin(op)); M_ = Matrix((ax, up.cross(ax), up)).transposed(); o.location = P_[-1] - d * .02; o.rotation_quaternion = M_.to_quaternion(); k = .05 + .72 * smooth((g - .12) / .8); o.scale = (k,) * 3
                for a in ('location', 'rotation_quaternion', 'scale'): o.keyframe_insert(a, frame=1 + f)
        bake(hero, lambda t: ((SEED[0] - .05 * smooth(G_(t) * 3), SEED[1] - .03 * smooth(G_(t) * 3), z0 + .01 + .012 * math.sin(min(1, G_(t) * 3) * 3.14)), (12 + 40 * smooth(G_(t) * 3), 8, 25 + 60 * smooth(G_(t) * 3))), 60)
        for k in range(26):                                                                                          # grains thrown aside
            a = R.uniform(0, 6.283); q = R.uniform(.010, .026); o = put(K[R.randrange(10)].data, 'cat'); o.scale = (q,) * 3; p = Vector((SEED[0] + .05 * math.cos(a), SEED[1] + .05 * math.sin(a), z0 + .01)); d = R.uniform(.05, .20); e_ = p + Vector((math.cos(a) * d, math.sin(a) * d, 0)); e_.z = hgt(e_.x, e_.y)[0] + q * .4; ts = .22 + R.random() * .35
            bake(o, lambda t, p=p, e_=e_, ts=ts, d=d: (p.lerp(e_, smooth((t - ts) / .22)) + Vector((0, 0, d * 1.2 * math.sin(math.pi * max(0, min(1, (t - ts) / .22))))), (900 * d * smooth((t - ts) / .22), 0, 0)), 60)
        shot('push', 100, .42, (.10, -5.35, 1.90), (.12, .05, .25), .28, focus=(.05, .06, .25))
    else:
        # the seed leaves the droppings, rolls over the lip and drops into the crack on "lọt đúng vào khe nứt"
        A0 = Vector((-.46, .36)); A1 = Vector(SEED[:2]); R0_, R1_ = 1.85, 2.72
        def path(t):
            u = max(0, min(1, (t - R0_) / (R1_ - R0_))); w_ = u ** 1.7; p = A0.lerp(A1, w_); p.y += .05 * math.sin(math.pi * w_); z = sum(hgt(p.x + dx, p.y + dy)[0] for dx in (-.03, 0, .03) for dy in (-.03, 0, .03)) / 9 + .042; q = t - R1_
            if q > 0: z += .030 * math.exp(-q * 7) * abs(math.sin(q * 14))
            return (p.x, p.y, max(z, hgt(p.x, p.y)[0] + .036)), (12 + 610 * w_, 8, 25 + 230 * w_)
        bake(hero, path, 60)
        shot('push', 100, .40, (.16, -4.75, 3.05), (.17, .05, -.01), 1.15, focus=(.10, .06, .0))
    motes((0, 2, 1), (5, 5, 3), 90, (.004, .011), (1, .9, .7), 1.0, .05)
    done(OUT, 1536, 768)

if SHOT == 'si04':
    light('jungle', SUNNY, rot=0, elev=38, azim=238, sun=15, k=4300, sky=.45, fill=.30, exposure=.12, air=False, fog=0, soft=.35)
    grow = lambda t: smooth(t / SEC * .35) * .9 + .22 * smooth((t - .75) / .16) + .22 * smooth((t - 1.55) / .14) + .30 * smooth((t - 2.35) / .16); G1 = grow(SEC); g = lambda t: grow(t) / G1        # creeps, then lets go in jolts
    BW, BH, J = .212, .064, .011; core = pbr('brown_mud_leaves_01', .5, (.42, .38, .33), sat=.5, grime=.2); br = [pbr('painted_concrete_02', .35, c, bump=1.0, rough=(.30, .75), grime=.22, name='Gach%d' % i) for i, c in enumerate(((.95, .36, .19), (.80, .27, .14), (1.0, .46, .27), (.66, .22, .13)))]; mo = pbr('painted_concrete_02', .30, (.52, .48, .41), bump=1.0, grime=.4, sat=.5)
    mesh('Lung', [(-1, .10, -1), (1, .10, -1), (1, .10, 1), (-1, .10, 1)], [(0, 1, 2, 3)], pbr('painted_concrete_02', .3, (.12, .10, .08), bump=1.0))
    def brick(x, z, w, h, d, m, sd):
        n = (26, 10); V, F = [], []; r = .006                                                               # front skin with worn edges, folded back at the rim
        for j in range(n[1] + 1):
            for i in range(n[0] + 1):
                a, b = (i / n[0] - .5) * w, (j / n[1] - .5) * h; e_ = min(w / 2 - abs(a), h / 2 - abs(b)); q = smooth(e_ / .009); chip = max(0, N_(a + sd, b, sd, 26) - .22) * .05 * (1 - smooth(e_ / .03)); V.append((a * (1 - .0), -.004 * q + .010 * (1 - q) + chip + .0016 * N_(a + sd, b, sd, 45) + .0008 * N_(a, b, sd, 160), b))
        k = n[0] + 1; F = [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(n[1]) for i in range(n[0])]; o = mesh('Gach', V, F, m, True); s = box('Than', (w - .004, d, h - .004), (0, d / 2 + .008, 0), m); s.parent = o; return o
    # courses; the bed joint at z=0 left of x=.05 and the head joint at x=.05 above it are the root's way in
    H = BH + J
    for j in range(-6, 8):
        z = (j + .5) * H
        for i in range(-3, 5):
            x = i * (BW + J) + (.5 * (BW + J) if j % 2 else 0) - .058
            m = R.choice(br); o = brick(x, z, BW + R.uniform(-.004, .002), BH + R.uniform(-.004, .002), .10, m, R.uniform(0, 90)); up = z > 0; near = math.exp(-((x + .02) / .30) ** 2) * math.exp(-max(0, z - .04) / .55)
            tilt = (-3.4 if x < .04 else 4.2) * near * R.uniform(.6, 1.2); yaw = R.uniform(-5, 5) * near; out = R.uniform(.006, .024) * near; lift = .040 * near; push_ = (-.010 if x < .04 else .016) * near; jx, jy = R.uniform(-.002, .002), R.uniform(-.003, .004)
            if up: bake(o, lambda t, x=x, z=z, tilt=tilt, yaw=yaw, out=out, lift=lift, push_=push_, jy=jy: ((x + push_ * g(t), jy - out * g(t), z + lift * g(t)), (0, tilt * g(t), yaw * g(t))))
            else: o.location = (x, jy, z); o.rotation_euler = (0, math.radians(R.uniform(-.4, .4)), math.radians(R.uniform(-.6, .6)))
    # mortar between, missing where the root is
    V, F = grid(-.6, .6, -.5, .55, 420, 360, lambda x, z: (x, .010 + .004 * N_(x, z, 3, 30) + .003 * N_(x, z, 4, 110) + .055 * smooth((.035 + .02 * N_(x, z, 6, 18) - min(abs(z) if x < .09 else 9, math.hypot(max(0, abs(x - .05) - .004), max(0, -z)) if z > -.02 else 9)) / .02), z)); mesh('Vua', V, F, mo, True)
    # old plaster still holding on the left and at the bottom
    keep = lambda x, z: x + .30 + .10 * N_(x, z, 8, 5) + .035 * N_(x, z, 9, 19) + .4 * max(0, z + .1) * .2; low = lambda x, z: -(z + .150 + .05 * N_(x, z, 18, 6) + .018 * N_(x, z, 19, 26))
    V, F = grid(-.62, .62, -.5, .55, 460, 390, lambda x, z: (x, -.021 + .0012 * N_(x, z, 14, 20) + .06 * smooth((min(keep(x, z), -low(x, z)) + .004) / .008), z)); pl = pbr('worn_mossy_plasterwall', .9, (.95, .86, .60), bump=.8, grime=.35, streaks=.4, moss=.2); mesh('VoiVua', V, F, pl, True)
    # the root: down through the head joint, then both ways along the bed joint, with rootlets
    rm = pbr('japanese_camphor_bark', .16, (.46, .40, .32), bump=1.0, sat=.6, moss=.18); main = [(.17, -.055, .46), (.13, -.052, .36), (.085, -.046, .27), (.058, -.035, .19), (.050, -.018, .11), (.040, -.010, .045), (.005, -.012, .006), (-.075, -.016, -.002), (-.165, -.020, .002), (-.255, -.030, -.006), (-.34, -.040, -.03), (-.43, -.045, -.10)]
    side_ = [(.045, -.006, .05), (.060, -.010, .012), (.10, -.018, -.006), (.17, -.028, -.004), (.25, -.036, -.018), (.31, -.040, -.075), (.35, -.036, -.16), (.36, -.034, -.26)]; third = [(-.10, -.016, .0), (-.12, -.030, -.03), (-.115, -.034, -.09), (-.14, -.034, -.16), (-.13, -.034, -.24), (-.16, -.03, -.34)]
    def spl(P_, n):
        P_ = [Vector(p) for p in P_]; out = []
        for i in range(n + 1): u = i / n * (len(P_) - 1); k = min(len(P_) - 2, int(u)); f = u - k; a, b, c, d = P_[max(0, k - 1)], P_[k], P_[k + 1], P_[min(len(P_) - 1, k + 2)]; out.append(.5 * ((2 * b) + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
        return out
    CL = []
    for name, P_, r0, r1, n, sd in (('ReChinh', main, .010, .034, 90, 1), ('ReNhanh', side_, .006, .022, 70, 2), ('ReBa', third, .003, .013, 50, 3)):
        S_ = spl(P_, n); st = []; CL += [p + Vector((.004 * N_(i * .13, sd), -.35 * r0 * .6, .004 * N_(i * .13, sd + 5))) for i, p in enumerate(S_)][{1: 41, 2: 10, 3: 0}[sd]:]
        for q in (0, .5, 1):
            pp = [p + Vector((.004 * N_(i * .13, sd), -.35 * (r0 + (r1 - r0) * q) * .6, .004 * N_(i * .13, sd + 5) + .020 * q * math.exp(-(p.x / .3) ** 2) * (1 if p.z > -.03 else 0))) for i, p in enumerate(S_)]; V, F = rod(pp, [(r0 + (r1 - r0) * q) * (1.0 - .45 * i / n) * (1 + .22 * N_(i * .16, sd, 3)) for i in range(n + 1)], 28, .34, sd); st.append(V)
        morph(name, st, F, lambda t: g(t) * 2, rm)
    hair = []
    for i in range(26):
        P_ = R.choice((main[5:], side_[1:], third)); p = Vector(R.choice(P_[:-1])).lerp(Vector(P_[-1]), R.random() * .3); d = Vector((R.uniform(-.5, .5), -.05, -1)).normalized(); q = [min(CL, key=lambda c: (c - p).length).copy()]      # they start inside the root
        for k in range(R.randint(6, 14)): d = (d + nvec(q[-1] * 14 + Vector((i, 0, 0))) * .55 + Vector((0, 0, -.12))).normalized(); q.append(q[-1] + Vector((d.x, d.y * .15, d.z)) * .016)
        hair.append((q, [1.7 * (1 - k / len(q)) ** .8 + .22 for k in range(len(q))]))
    tubes('ReCon', hair, .0019, rm, 6)
    # mortar crumbs at every jolt
    ck = [ico('Vun%d' % i, 1, 2, .9, i, mo if i % 3 else br[i % 4], (1, .8, .7), 1.5) for i in range(8)]
    for k in ck: k.hide_render = True
    for i in range(110):
        t0 = R.choice((.75, 1.55, 2.35)) + abs(R.gauss(0, .10)); x = R.uniform(-.24, .30); p = Vector((x, -.02, R.uniform(-.01, .03) if R.random() < .7 else R.uniform(.05, .3))); p.x = p.x if p.z < .035 else .05 + R.gauss(0, .012); v = Vector((R.gauss(0, .12), -R.uniform(.05, .32), R.uniform(-.1, .30))); q = .0013 + .0060 * R.random() ** 3; w_ = [R.uniform(-700, 700) for _ in range(3)]; o = put(ck[i % 8].data, 'vun'); o.scale = (q,) * 3
        def fly(t, p=p, v=v, t0=t0, w_=w_):
            u = max(0, t - t0); return (p + v * u + Vector((0, 0, -4.9 * u * u)) if t >= t0 else p + Vector((0, .06, 0)), [a * u for a in w_])
        bake(o, fly, 60)
    for t0 in (.75, 1.55, 2.35): puff((R.uniform(-.08, .08), -.07, .0), t0, .10, 5.0, (.72, .60, .48), 1.0, .7, -.03, int(t0 * 9))
    fm = [leaf_spray('Canh%d' % i, leaf_mat('La%d' % i, (.05, .12, .018), (.12, .22, .04)), 12, .085, .40, i) for i in range(3)]
    for i in range(16): o = put(fm[i % 3].data, 'canh'); o.location = (R.uniform(-1.0, .5), R.uniform(-1.0, -.45), R.uniform(.60, 1.25)); o.rotation_euler = (R.uniform(-.5, .5), R.uniform(0, .8), R.uniform(0, 6)); o.scale = (1.0,) * 3
    for i, (x, z, s) in enumerate(((.36, .15, .32), (-.37, .20, .30), (.33, -.17, .26))): o = put(fm[i].data, 'canhgan'); o.location = (x, -.07, z); o.rotation_euler = (.6, .5, i * 2.2); o.scale = (s,) * 3
    for f_ in fm: f_.hide_render = True
    lamp('AREA', (.9, -1.5, .3), (0, 0, 0), 9, 5600, 1.0, 1.0, spec=.4); shot('static', 85, 4.0, (.05, -1.42, .10), (.012, 0, .045), 0, focus=(.02, -.03, .03)); motes((0, -.3, .1), (.8, .4, .6), 70, (.0002, .0006)); done(OUT, 1536, 768)

if SHOT == 'si05':
    light('dawn', SUNNY, rot=0, elev=24, azim=242, sun=8.5, k=4300, sky=.50, fill=.40, fog=.014, exposure=.22, falloff=4, g=.6); LX = .16
    rods = (-.085, .02, .105); spots = [(-.07, 2.32, .10, .34), (.08, 1.55, .085, .30), (-.10, .82, .06, .20), (.10, 2.85, .06, .16)]
    def skin(u, z, sd):                                                                       # how far the face has fallen back, and how much rust runs over it
        dep = 0; ru = 0
        for a, b, w, h in spots:
            a = a if sd == 0 else -a * .9; b = b + (0 if sd == 0 else -.35); k = math.hypot((u - a) / w, (z - b) / h) + .42 * N_(u, z, 3 + sd, 9) + .16 * N_(u, z, 5 + sd, 34); dep = max(dep, smooth((1.0 - k) / .10)); q = (b - z) / (h * 4.6)
            if -.12 < q < 1: ru = max(ru, .62 * (1 - q) ** 1.3 * smooth((1.05 - abs(u - a) / (w * .95)) / .5) * (.35 + .9 * max(0, N_(u, z * .06, 7 + sd, 46) + .25)))
            ru = max(ru, .5 * smooth((1.25 - k) / .25) * (.5 + N_(u, z, 8, 30)))
        for q in rods: c = abs(u - q - .024 * N_(z, q, 1, 3.2) - .010 * N_(z, q, 2, 14) - .004 * N_(z, q, 3, 50)); cr = smooth((.0045 - c) / .003) * smooth((N_(z, q, 9, 1.4) + .35) / .2); dep = max(dep, cr * .45); ru = max(ru, .42 * math.exp(-c / .008) * smooth((N_(z, q, 9, 1.4) + .35) / .3))
        return dep, max(0, min(1, ru))
    con = pbr('painted_concrete_02', .9, (.86, .85, .81), bump=.8, grime=.40, sat=.3, streaks=.5, wet=.25, moss=.25); con = stain(con, 'hoc', (.30, .27, .235), .95, noise_=.5); con = stain(con, 'gi', (.17, .068, .026), .8, new=False, noise_=.7)
    def face(name, ang, x, y, sd):
        n, m = 84, 860; V, a, b = [], [], []
        for j in range(m + 1):
            z = 3.05 * j / m
            for i in range(n + 1): u = -LX + 2 * LX * i / n; d, r = skin(u, z, sd); ed = smooth((LX - abs(u)) / .012); V.append((u, d * (.034 + .010 * N_(u, z, 12, 40) + .006 * N_(u, z, 13, 110)) + .004 * (1 - ed) + .0012 * N_(u, z, 15, 26), z)); a.append(d); b.append(r)
        o = mesh(name, V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], con, True); paintv(o, 'hoc', a); paintv(o, 'gi', b); o.location = (x, y, 0); o.rotation_euler.z = math.radians(ang); return o
    face('CotTruoc', 0, 0, -LX, 0); face('CotPhai', 90, LX, 0, 1); face('CotTrai', -90, -LX, 0, 2); box('Loi', (.22, .22, 3.05), (0, 0, 1.525), plain('Loi', (.10, .09, .08), .9))
    iron = pbr('rusty_metal_04', .25, (.95, .62, .42), bump=1.0, rough=(.15, .8)); L = [([(q, -LX + .024, .02), (q, -LX + .024, 3.05)], None) for q in rods] + [([(LX - .024, q, .02), (LX - .024, q, 3.05)], None) for q in rods] + [([(-.13, -LX + .034, z), (.13, -LX + .034, z)], None) for z in (.4, .62, .84, 1.06, 1.28, 1.5, 1.72, 1.94, 2.16, 2.38, 2.60, 2.82)]; tubes('Thep', L, .0085, iron, 8, False)
    # the slab and beam it still carries
    slab = pbr('concrete_moss' if False else 'painted_concrete_02', 1.4, (.60, .59, .55), bump=.8, grime=.6, sat=.3, moss=.3, wet=.3, streaks=.4); box('Dam', (7, .30, .42), (.6, 0, 3.26), slab, .012); ragged_slab('San', -2.6, 4.2, -1.05, 3.6, 3.62, slab, iron, .14, .5, 4)
    for x in (-3.0, 3.6): box('CotXa', (.32, .32, 3.1), (x, 0, 1.55), slab, .01)
    box('TuongSau', (17, .2, 6.4), (-2, 3.4, 3.2), pbr('worn_mossy_plasterwall', 1.8, (.80, .84, .78), grime=.6, streaks=.6, moss=.4)); box('Cua', (1.1, .1, 2.2), (1.5, 3.28, 1.1), plain('Toi', (.008, .008, .009), .9)); box('Cua2', (.9, .1, 1.1), (-1.4, 3.28, 1.7), plain('Toi', (.008, .008, .009), .9))
    ground('Nen', -9, 9, -5, 12, 200, lambda x, y: .05 * N_(x, y, 2, .8) + .02 * N_(x, y, 3, 4), pbr('brown_mud_leaves_01', 1.6, (.62, .58, .50), wet=.6, puddle=.38, moss=.3)); G_ = protos('grass_medium_01', None)
    for i in range(16): model(R.choice(('fern_02', 'weed_plant_02', 'nettle_plant', 'fern_02')), (R.uniform(-3, 3.6), R.uniform(-.5, 3.0), 0), R.uniform(0, 360), R.uniform(.6, 1.2))
    for x, y in ((-.42, -.25), (.40, .10), (.22, -.42)): model('fern_02', (x, y, 0), R.uniform(0, 360), R.uniform(.45, .7))
    pw = pbr('painted_concrete_02', .5, (.62, .60, .56), bump=1.0, grime=.2, sat=.3)
    for i in range(34): q = .015 + .09 * R.random() ** 3; a = R.uniform(0, 6.283); d = .22 + abs(R.gauss(0, .25)); o = ico('Manh', q, 2, 1.1, i, pw, (1, .8, .45), 1.2); o.location = (d * math.cos(a), d * math.sin(a) - .1, q * .25)
    bk = pbr('japanese_camphor_bark', .35, (.40, .36, .30), bump=1.0, moss=.5, sat=.5); solid = [o for o in bpy.data.objects if o.name.startswith(('TuongSau', 'CotXa', 'Dam'))]; roots(solid, [(x, -.17, 3.45) for x in (-1.9, -1.5, 1.7, 2.3, 2.7)] + [(x, 3.28, 3.4) for x in (-2.5, -.4, .3, 2.8)], bk, 2, 3, 4.5, r0=.03)
    wd = plain('Nuoc', (1, 1, 1), .02, transmission=1.0, ior=1.33, smudge=0)
    for i in range(14):
        o = ico('Roi', R.uniform(.002, .0034), 1, 0, 0, wd, (1, 1, 1.3)); o.visible_shadow = False; x, y, t0, per = R.uniform(-1.4, 1.4), R.uniform(-.75, -.45), R.uniform(-.8, 0), R.uniform(.80, 1.2)
        for f in range(int(SEC * 30) + 2): t = (f / 30 - t0) % per; o.location = (x, y, 3.45 - 4.9 * t * t); o.keyframe_insert('location', frame=1 + f * 2)
    lamp('AREA', (-2.4, -2.6, 2.2), (0, 0, 1.6), 60, 5200, 1.6, 1.6, spec=.4)
    c, tg, fo = shot('static', 35, 2.8, (.62, -1.75, 2.62), (0, 0, 2.5), focus=(0, -.16, 2.3)); keys(c, 'location', [(0, (.56, -1.28, 2.62)), (SEC, (.66, -1.40, 1.22))], ease=.15); keys(tg, 'location', [(0, (.02, 0, 2.52)), (SEC, (.06, 0, 1.28))], ease=.15); keys(fo, 'location', [(0, (.04, -.16, 2.5)), (SEC, (.04, -.16, 1.3))], ease=.15); done(OUT, 1536, 768)

if SHOT == 'si06':
    light('day', SUNNY, rot=0, elev=40, azim=252, sun=9, k=5300, sky=.42, fill=.34, exposure=.22, air=False, fog=0, soft=.4); from mathutils.geometry import tessellate_polygon
    T0 = 1.35; sw = lambda t: .16 * smooth(t / T0) + .10 * smooth((t - .45) / .10) + .12 * smooth((t - .95) / .10) + .62 * smooth((t - T0) / .5); jag = lambda x, z: (x + .0045 * N_(x, z, 3, 48) + .0016 * N_(x, z, 4, 190), z + .0045 * N_(x, z, 6, 48) + .0016 * N_(x, z, 7, 190))
    REG = [(math.cos(a) * .062 * (1 + .30 * math.sin(a * 3 + 1) + .15 * math.sin(a * 5)), math.sin(a) * .098 * (1 + .16 * math.cos(a * 3))) for a in [6.28318 * i / 40 for i in range(40)]]
    def clip(P_, a, b):
        """The part of polygon P_ nearer to a than to b."""
        mx, mz, nx_, nz_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, b[0] - a[0], b[1] - a[1]; f = lambda p: (p[0] - mx) * nx_ + (p[1] - mz) * nz_; out = []
        for p, q in zip(P_, P_[1:] + P_[:1]):
            u, v = f(p), f(q)
            if u <= 0: out.append(p)
            if u * v < 0: k = u / (u - v); out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        return out
    def dense(P_, st=.0022):
        out = []
        for p, q in zip(P_, P_[1:] + P_[:1]): n = max(1, int(math.dist(p, q) / st)); out += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
        return out
    S_ = [(-.030, .070), (.028, .076), (-.034, .028), (.010, .034), (.045, .022), (-.022, -.012), (.026, -.016), (-.030, -.052), (.012, -.056), (.040, -.060), (-.006, -.088), (-.004, .004)]
    con = pbr('painted_concrete_02', .55, (.74, .75, .74), bump=.9, grime=.3, sat=.3, streaks=.5, name='BeTong'); con = stain(con, 'gi', (.19, .070, .024), .8, noise_=.7, amount=.8); con = stain(con, 'nut', (.05, .035, .025), .9, new=False); inn = pbr('painted_concrete_02', .22, (.56, .52, .46), bump=1.2, sat=.4, name='Trong')
    rx = lambda z: .004 * math.sin(z * 20); hair = lambda x, z: abs(x - rx(z) - .006 * N_(z, 1, 0, 12) - .002 * N_(z, 2, 0, 60))
    def run(x, z): return min(1, .9 * math.exp(-hair(x, z) / .010) * (.5 + .5 * smooth((abs(z) + .05) / .1)) + .75 * smooth((-z - .02) / .10) * smooth((.052 - abs(x)) / .03) * max(0, N_(x, z * .05, 5, 60) + .30) * 1.3)
    inside = lambda x, z: sum((a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(REG, REG[1:] + REG[:1])) % 2 == 1
    n, m = 560, 330; V, a, b, c_ = [], [], [], []
    for j in range(m + 1):
        for i in range(n + 1):
            x, z = -.30 + .60 * i / n, -.175 + .35 * j / m; k = jag(x, z); hole = inside(2 * x - k[0], 2 * z - k[1]); cr = smooth((.0016 - hair(x, z)) / .0012) * (0 if hole else 1); y = (.026 + .007 * N_(x, z, 8, 60) + .004 * N_(x, z, 9, 170)) if hole else .0010 * N_(x, z, 10, 30) + .0005 * N_(x, z, 11, 120) + .006 * cr; V.append((x, y, z)); a.append(1.0 if hole else 0.0); b.append(run(x, z) * (.35 if hole else 1)); c_.append(cr)
    fc = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]; con = stain(con, 'hoc', (.34, .30, .25), .95, new=False, noise_=.7); w_ = mesh('MatTuong', V, fc, con, True)
    for k, v in (('hoc', a), ('gi', b), ('nut', c_)): paintv(w_, k, v)
    for i in range(150):                                                                                        # gravel showing in the wound
        x, z = R.uniform(-.075, .075), R.uniform(-.11, .11)
        if inside(x * 1.12, z * 1.12) and abs(x) > .010: q = R.uniform(.0025, .0085); o = ico('Soi', q, 2, .7, i, plain('Soi%d' % i, [c * sh for sh in (R.uniform(.7, 1.3),) for c in R.choice(((.36, .34, .31), (.22, .21, .21), (.44, .36, .27)))], .7, bump=.3), (1, .8, .8)); o.location = (x, .024, z); o.rotation_euler = (R.uniform(0, 6), R.uniform(0, 6), 0)
    st = []
    for q in (0, 1):
        pp = [(rx(z), .013 - .004 * q, z) for z in [-.19 + .38 * i / 400 for i in range(401)]]; V, F = rod(pp, [(.0062 + .0052 * q) * (1 + .15 * (1 if i % 11 < 3 else 0) + q * .30 * abs(N_(i * .21, 3)) + q * .12 * N_(i * .9, 6)) for i in range(401)], 30, .10 + .35 * q, 4); st.append(V)
    iron = pbr('rust_coarse_01', .12, (.62, .42, .32), bump=1.2, rough=(.2, .8)); morph('Thep', st, F, sw, iron)
    ts = [T0 + .02, T0, T0 + .07, T0 - .02, T0 + .30, T0 + .05, T0 + .02, T0 + .12, T0 + .62, T0 + .95, T0 + 1.25, T0 + .0]
    for k, s in enumerate(S_):
        P_ = list(REG)
        for q in S_:
            if q != s: P_ = clip(P_, s, q)
        if len(P_) < 3: continue
        D = [jag(*p) for p in dense(P_)]; cx, cz = sum(p[0] for p in D) / len(D), sum(p[1] for p in D) / len(D); D = [(cx + (p[0] - cx) * .992, cz + (p[1] - cz) * .992) for p in D]; dn = len(D); th = .017 + .004 * R.random(); V = [(p[0], .0010 * N_(p[0], p[1], 10, 30), p[1]) for p in D] + [(cx + (p[0] - cx) * .93 + .002 * N_(p[0], p[1], 40, 90), th * (.75 + .5 * N_(p[0], p[1], 41, 60) + .25), cz + (p[1] - cz) * .93) for p in D]
        tri = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in D]]); F = [tuple(q) if (D[q[1]][0] - D[q[0]][0]) * (D[q[2]][1] - D[q[0]][1]) - (D[q[1]][1] - D[q[0]][1]) * (D[q[2]][0] - D[q[0]][0]) > 0 else tuple(q)[::-1] for q in tri]; nf = len(F); F += [tuple(i + dn for i in q)[::-1] for q in F]; ns_ = len(F); F += [(i, i + dn, (i + 1) % dn + dn, (i + 1) % dn) for i in range(dn)]
        o = mesh('Manh', V, F, con); o.data.materials.append(inn); o.data.polygons.foreach_set('material_index', [0] * nf + [1] * (len(F) - nf)); paintv(o, 'gi', [run(v[0], v[2]) for v in V]); paintv(o, 'nut', [smooth((.0016 - hair(v[0], v[2])) / .0012) for v in V]); paintv(o, 'hoc', [0] * len(V))
        C = Vector((cx, th / 2, cz)); d0 = Vector((cx * .9, -1, cz * .25)).normalized(); v0 = Vector((cx * 5 + R.gauss(0, .10), -R.uniform(.35, .8), R.uniform(-.05, .45))); w0 = [R.uniform(-420, 420), R.uniform(-160, 160), R.uniform(-420, 420)]; tk = ts[k]; tl = (R.uniform(-2.5, 2.5) - cz * 40, 0, cx * 70)
        def go(t, C=C, d0=d0, v0=v0, w0=w0, tk=tk, tl=tl):
            pr = .0052 * sw(min(t, tk)) / .38; u = max(0, t - tk); r_ = Euler([math.radians(a_ * sw(min(t, tk)) * .8 + b_ * u) for a_, b_ in zip(tl, w0)]); p = C + d0 * pr + v0 * u + Vector((0, 0, -4.9 * u * u)); return p - r_.to_matrix() @ C, [math.degrees(q) for q in r_]
        bake(o, go, 60)
    ck = [ico('Vun%d' % i, 1, 1, .9, i, inn if i % 4 else iron, (1, .8, .7), 1.5) for i in range(8)]
    for k in ck: k.hide_render = True
    for i in range(330):
        big = R.random() < .75; t0 = (T0 + abs(R.gauss(0, .05)) if big else R.choice((.45, .95, T0 + .3, T0 + .62, T0 + .95)) + abs(R.gauss(0, .08))); a_ = R.uniform(0, 6.283); q0 = R.random() ** .5; p = Vector((.055 * q0 * math.cos(a_), .004, .088 * q0 * math.sin(a_))); v = Vector((p.x * 9 + R.gauss(0, .22), -R.uniform(.15, 1.5) if big else -R.uniform(.05, .25), R.gauss(.15, .4))); q = .0005 + .0032 * R.random() ** 3; ww = [R.uniform(-900, 900) for _ in range(3)]; o = put(ck[i % 8].data, 'vun'); o.scale = (q,) * 3
        bake(o, lambda t, p=p, v=v, t0=t0, ww=ww: (p + v * max(0, t - t0) + Vector((0, 0, -4.9 * max(0, t - t0) ** 2)) if t >= t0 else p + Vector((0, .02, 0)), [a_ * max(0, t - t0) for a_ in ww]), 60)
    puff((0, -.03, .0), T0 - .01, .17, 7.0, (.72, .66, .58), 1.6, 1.0, -.04, 3); puff((.03, -.02, -.05), T0 + .62, .07, 5.0, (.70, .60, .50), 1.0, 1.0, -.03, 5); puff((0, -.012, .07), .95, .04, 4.0, (.70, .60, .50), .8, .8, -.05, 6)
    lamp('AREA', (.7, -1.0, .1), (0, 0, 0), 5, 5600, .8, .8, spec=.4); shot('push', 100, 4.0, (.10, -1.02, .035), (.004, 0, 0), .06, focus=(0, -.004, 0)); motes((0, -.2, 0), (.5, .3, .4), 80, (.0001, .0003)); done(OUT, 1536, 768)
