# Pripyat: the town drowned in the forest (prip01), the ferris wheel (prip02), the power plant over the treetops (prip03)
import os, sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
exec(compile(open(__file__.rsplit('/', 1)[0] + '/pri.py').read().split("if SHOT == 'pri01':")[0], 'pri.py', 'exec'), globals())
rad = math.radians; KM = []; RF = []; HO = []


def khoi_mats():
    if not KM:
        con = stain(pbr('concrete_floor_damaged_01', 2.2, (1.10, 1.12, 1.12), bump=.5, sat=.10, val=1.62, grime=.22, streaks=.9, name='TamKhoi'), 'ban', (.115, .110, .094), .95, amount=.72, noise_=.55)
        bal = stain(pbr('concrete_floor_damaged_01', 1.6, (.92, 1.04, 1.12), bump=.4, sat=.3, val=1.12, grime=.25, streaks=.9, name='BanCong'), 'ban', (.12, .085, .055), .95, amount=.75, noise_=.6)
        KM.extend([con, plain('Ke', (.030, .029, .027), .95), plain('KinhKhoi', (.020, .026, .030), .10), plain('LoKhoi', (.008, .008, .009), .9), plain('KhungKhoi', (.42, .41, .37), .8), bal, pbr('worn_asphalt', 3.0, (.80, .81, .77), bump=.5, sat=.2, val=1.25, moss=.30, rag=1.8, mossy=(.040, .048, .018), name='MaiKhoi')])
    return KM


def khoi(x, y, w, rot, floors=9, seed=1, d=12.6):
    """Panel block as seen from the air: each slab with its joint, window hole, frame and balcony; parapet, lift houses and vents on the roof."""
    g = np.random.default_rng(seed); Hf = 2.8; z0 = .9; h = z0 + floors * Hf + .25; hw, hd = w / 2, d / 2; V, F, M_, A = [], [], [], []
    def quad(P, m, k=.15): c = len(V); V.extend(P); F.append((c, c + 1, c + 2, c + 3)); M_.append(m); A.extend([min(1, k)] * 4)
    def bx(cx, cy, cz, sx, sy, sz, m, k=.3):
        x0, x1, y0, y1, z1 = cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, cz + sz; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for i in range(4): p, q = c[i], c[(i + 1) % 4]; quad([(*p, cz), (*q, cz), (*q, z1), (*p, z1)], m, k)
        quad([(*p, z1) for p in c], m, k)
    for s, (L_, o, ux, uy) in enumerate(((w, (-hw, -hd), (1, 0), (0, 1)), (d, (hw, -hd), (0, 1), (-1, 0)), (w, (hw, hd), (-1, 0), (0, -1)), (d, (-hw, hd), (0, -1), (1, 0)))):
        n = max(3, round(L_ / 3.3)); b = L_ / n; at = lambda u, v, q: (o[0] + ux[0] * u + uy[0] * q, o[1] + ux[1] * u + uy[1] * q, v)
        def rc(u0, u1, v0, v1, q, m, k=.15): quad([at(u0, v0, q), at(u1, v0, q), at(u1, v1, q), at(u0, v1, q)], m, k)
        [rc(max(0, i * b - .07), min(L_, i * b + .07), 0, h, .04, 1) for i in range(n + 1)]; [rc(0, L_, z0 + j * Hf - .07, h if j == floors else z0 + j * Hf + .07, .04, 1) for j in range(floors + 1)]; rc(0, L_, 0, z0 - .03, 0, 0, .6); rc(0, L_, h, h + .55, 0, 0, .45); rc(.3, L_ - .3, h, h + .55, .3, 0, .6); quad([at(0, h + .55, 0), at(L_, h + .55, 0), at(L_ - .3, h + .55, .3), at(.3, h + .55, .3)], 0, .35)
        for i in range(n):
            lg = s in (0, 2); bal = lg and i % 5 in (1, 3); stair = lg and i % 5 == 0
            for j in range(floors):
                u0, u1 = i * b + .018, (i + 1) * b - .018; v0 = z0 + j * Hf + .018; v1 = v0 + Hf - .036; k = .06 + .34 * g.random() ** 2 + .18 * (j == floors - 1) + .14 * (j < 2)
                if not lg and i != n // 2: rc(u0, u1, v0, v1, 0, 0, k); continue
                ww = 2.2 if bal else 1.0 if stair or not lg else g.choice((1.5, 1.5, 2.1)); a0 = (u0 + u1 - ww) / 2; a1 = a0 + ww; b0 = v0 + (.12 if bal else .88); b1 = v0 + 2.30; q = .5 if bal else .17
                rc(u0, u1, v0, b0, 0, 0, k + .17); rc(u0, u1, b1, v1, 0, 0, k); rc(u0, a0, b0, b1, 0, 0, k); rc(a1, u1, b0, b1, 0, 0, k)
                for p0, p1 in (((a0, b0), (a1, b0)), ((a1, b0), (a1, b1)), ((a1, b1), (a0, b1)), ((a0, b1), (a0, b0))): quad([at(*p0, 0), at(*p1, 0), at(*p1, q), at(*p0, q)], 0, .5)
                hole = g.random() < .5; rc(a0, a1, b0, b1, q, 3 if hole else 2)
                if g.random() < (.5 if hole else 1):
                    m_ = a0 + ww * .36
                    for r0 in ((a0, a1, b0, b0 + .07), (a0, a1, b1 - .07, b1), (a0, a0 + .07, b0, b1), (a1 - .07, a1, b0, b1), (m_ - .04, m_ + .04, b0, b1)): rc(*r0, q - .03, 4)
                if bal and g.random() < .94:
                    t_, y_ = v0 + 1.02, v0 - .06; e_ = k + .25 * g.random(); l_, r_ = u0 + .1, u1 - .1; rc(l_, r_, y_, t_, -1.05, 5, e_); rc(l_, r_, y_, t_, -.98, 5, e_)
                    for u in (l_, r_): quad([at(u, y_, 0), at(u, y_, -1.05), at(u, t_, -1.05), at(u, t_, 0)], 5, e_)
                    for v in (y_, v0 + .08): quad([at(l_, v, -1.05), at(r_, v, -1.05), at(r_, v, 0), at(l_, v, 0)], 0, .6)
    quad([(-hw, -hd, h), (hw, -hd, h), (hw, hd, h), (-hw, hd, h)], 6, 0)
    for i in range(max(1, int(w // 24))):
        cx = -hw + (i + .5) * w / max(1, int(w // 24)); bx(cx, 1.2, h, 3.6, 5.4, 2.7, 0, .35); bx(cx, 1.2, h + 2.7, 4.1, 5.9, .16, 6, .3); quad([(cx - .9, -1.515, h), (cx, -1.515, h), (cx, -1.515, h + 2), (cx - .9, -1.515, h + 2)], 3)
        for k in (-7, 6.5): bx(cx + k, g.uniform(-3.5, 3.5), h, 1.0, .7, 1.2, 0, .5)
    ob = mesh('Khoi', V, F, None, False); me = ob.data; [me.materials.append(m) for m in khoi_mats()]; me.polygons.foreach_set('material_index', np.array(M_, 'i')); paintv(ob, 'ban', np.array(A, 'f')); ob.location = (x, y, 0); ob.rotation_euler.z = rad(rot)
    ca, sa = math.cos(rad(rot)), math.sin(rad(rot)); HO.append((x, y, ca, sa, hw, hd))
    for _ in range(int(w * .16)): lx, ly = g.uniform(-hw + 1, hw - 1), g.choice((-1, 1)) * (hd - .9 - 2.4 * g.random() ** 2); RF.append((x + lx * ca - ly * sa, y + lx * sa + ly * ca, h))
    return ob


def air_kit():
    """The wood as the drone sees it: birches between broad darker crowns, young growth below."""
    KIND['rong'] = dict(KIND['aspen'], len=.40, elev=(16, 52), s0=.24, ex=.46, r=.0115, wob=.028); K_ = forest_kit(); ab = bpy.data.materials['VoDuong']; bb = bpy.data.materials['VoBach']; l1, l2, l3 = leafy('LaDam', (.052, .080, .022), (.13, .185, .034)), leafy('LaPhong', (.085, .105, .026), (.20, .235, .042)), leafy('LaBach2', (.092, .130, .030), (.22, .285, .052))
    A = [grow('TanA', 11.5, 'rong', (ab, l1), 41, (30, 7, 4, 8), .135), grow('TanB', 13.0, 'rong', (ab, l2), 42, (32, 7, 4, 8), .135), grow('TanC', 9.5, 'rong', (ab, l1), 43, (28, 6, 4, 8), .125), grow('TanD', 12.0, 'birch', (bb, l3), 44, (34, 6, 4, 8), .115), grow('TanE', 10.0, 'birch', (bb, l3), 45, (32, 6, 4, 8), .110), grow('TanF', 14.0, 'poplar', (ab, l2), 46, (50, 5, 4, 7), .115)]
    H = [grow('TanXaA', 12.0, 'rong', (ab, l1), 51, (22, 5, 3, 9), .27), grow('TanXaB', 13.0, 'rong', (ab, l2), 52, (24, 5, 3, 9), .27), grow('TanXaC', 11.0, 'birch', (bb, l3), 53, (24, 5, 3, 9), .24), grow('TanXaD', 14.0, 'poplar', (ab, l2), 54, (32, 4, 3, 8), .25)]
    K_.update(far=A + K_['far'][:2], hau=H, non=[grow('NonA', 4.2, 'rong', (ab, l2), 61, (16, 5, 4, 8), .095, 2), grow('NonB', 3.2, 'birch', (bb, l3), 62, (16, 5, 4, 8), .085, 2), grow('NonC', 5.0, 'rong', (ab, l1), 63, (18, 5, 4, 8), .10, 2)]); return K_


def toi(m, mul, rough=None, metal=None):      # darken one material, whatever feeds its colour
    nt = m.node_tree
    for b_ in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
        s_ = b_.inputs['Base Color']; x_ = nt.nodes.new('ShaderNodeVectorMath'); x_.operation = 'MULTIPLY'; x_.inputs[1].default_value = mul
        if s_.is_linked: nt.links.new(s_.links[0].from_socket, x_.inputs[0])
        else: x_.inputs[0].default_value = s_.default_value[:3]
        nt.links.new(x_.outputs[0], s_)
        for k_, v_ in (('Roughness', rough), ('Metallic', metal)):
            if v_ is not None and not b_.inputs[k_].is_linked: b_.inputs[k_].default_value = v_
    return m


def far_clip(v=30000, near=.3): c = bpy.context.scene.camera.data; c.clip_end, c.clip_start = v, near      # a near plane of 2 cm leaves no depth precision at 300 m


def free(X, Y, m=2.4):
    """True where no block stands."""
    ok_ = np.ones(np.shape(X), bool)
    for x, y, ca, sa, hw, hd in HO: dx, dy = X - x, Y - y; ok_ &= (np.abs(dx * ca + dy * sa) > hw + m) | (np.abs(-dx * sa + dy * ca) > hd + m)
    return ok_


def woodland(K_, rings, tan_, keep=None, x0=0):
    """Trees on a jittered grid in the view wedge: rings of (y0, y1, spacing, kind, scale)."""
    for i, (y0, y1, g_, kind, s) in enumerate(rings):
        ys = np.arange(y0, y1, g_); X, Y = np.meshgrid(np.arange(-tan_ * y1 - 25, tan_ * y1 + 25, g_), ys); X = X + rs.uniform(-.42, .42, X.shape) * g_ + x0; Y = Y + rs.uniform(-.42, .42, Y.shape) * g_; k = (np.abs(X - x0) < tan_ * Y + 14) & free(X, Y) & (rs.random(X.shape) < .93)
        if keep is not None: k &= keep(X, Y)
        P = np.column_stack([X[k], Y[k], 0 * X[k]]); print('RUNG', i, kind, len(P)); scatter([tuple(p) for p in P], K_[kind], s, None, 5, 20 + i, 'Rung%d' % i)


def floor_(y1=6000):
    m = stain(pbr('forest_leaves_03', 3.4, (.80, .84, .55), bump=.6, sat=.8, val=.8), 'co', (.070, .092, .026), .95, noise_=.9); u = np.sinh(np.linspace(-1, 1, 160) * 5) / math.sinh(5) * y1; v = np.concatenate([[-60, 0], rows(6, y1, 2, .05)]); X, Y = np.meshgrid(u, v); o = field('San', X, Y, 0 * X - .05, m); paintv(o, 'co', ss(fb(X * .06, Y * .06, o=4, seed=3), -.2, .3).ravel()); return o


def canopy(y0, y1, tan_, k=1.):
    """Far forest: one rolling skin of crowns."""
    v = np.concatenate([[y0], rows(y0, y1, 6, .012)]); u = np.linspace(-1, 1, 700); Y = np.repeat(v[:, None], 700, 1); X = u * (tan_ * Y + 60); Z = 6.5 + 3.4 * fb(X * .16, Y * .16, o=3, seed=5) + 2.2 * fb(X * .012, Y * .012, o=2, seed=6); m = stain(plain('TanXa', (.052, .076, .022), .95), 'non', (.115, .150, .045), .95, noise_=.8); o = field('TanXa', X, Y, Z * k, m); paintv(o, 'non', ss(fb(X * .16, Y * .16, o=3, seed=5), -.1, .5).ravel())


def stack(x, y, h=150):
    """Red and white banded vent stack in its lattice cage."""
    r_ = put(None, 'OngKhoi'); re, wh, st = plain('Do', (.33, .055, .035), .7, smudge=.4), plain('Trang', (.55, .54, .51), .7, smudge=.4), plain('Thep', (.20, .21, .22), .6)
    for i in range(9): z0, z1 = 62 + i * (h - 62) / 9, 62 + (i + 1) * (h - 62) / 9; lathe('Ong', [(4.6, z0), (4.6, z1)], re if i % 2 == 0 else wh, 32).parent = r_
    lathe('Ong', [(4.8, 30), (4.8, 62)], wh, 32).parent = r_; box('Khoi12', (52, 40, 44), (0, 0, 22), khoi_mats()[0]).parent = r_; L = []
    for i in range(6): a0, a1 = i * math.pi / 3, (i + 1) * math.pi / 3; L += [([(9 * math.cos(a0), 9 * math.sin(a0), 44), (6.2 * math.cos(a0), 6.2 * math.sin(a0), h - 22)], .38)] + [([(9 * math.cos(p), 9 * math.sin(p), 44 + 14 * j), (8.4 * math.cos(q), 8.4 * math.sin(q), 58 + 14 * j)], .2) for j in range(5) for p, q in ((a0, a1), (a1, a0))]
    rod('Dan', L, st).parent = r_; r_.location = (x, y, 0); return r_


def pylon(x, y, h=42, rot=0):
    b, t_ = 4.2, .8; r_ = put(None, 'CotDien'); at = lambda s, k: (s[0] * (b + (t_ - b) * k), s[1] * (b + (t_ - b) * k), h * k); C = ((1, 1), (-1, 1), (-1, -1), (1, -1)); L = [([at(s, 0), at(s, 1)], .13) for s in C] + [([at(C[i], j / 8), at(C[(i + 1) % 4], (j + 1) / 8)], .07) for i in range(4) for j in range(8)] + [([at(C[(i + 1) % 4], j / 8), at(C[i], (j + 1) / 8)], .07) for i in range(4) for j in range(8)]
    for z in (.70, .84, .97): L += [([(-9, 0, h * z), (9, 0, h * z)], .12), ([(-9, 0, h * z), (0, 0, h * z + 3)], .08), ([(9, 0, h * z), (0, 0, h * z + 3)], .08)]
    rod('Cot', L, plain('ThepCot', (.30, .31, .32), .55, .4)).parent = r_; r_.location = (x, y, 0); r_.rotation_euler.z = rad(rot); return r_


def wheel(x, y, rot, z=0):
    """The ferris wheel that never opened: 26 m, twenty yellow cabins, white paint gone to rust."""
    r_ = put(None, 'DuQuay'); zc, n = 14.7, 20; fr = pbr('rusty_metal_04', 1.3, (.86, .90, .92), bump=.5, name='SonKhung'); ye = stain(pbr('rusty_metal_04', 1.0, (1.30, .74, .06), bump=.5, sat=1.2, name='SonVang'), 'vang', (.66, .42, .028), .5, amount=.86, noise_=.8); yi = pbr('rust_coarse_01', .8, (.9, .7, .45), bump=.6, name='LongCabin'); dk = pbr('rust_coarse_01', 1.0, (.8, .72, .62), bump=.6, name='SetKhung')
    C = lambda a, R_, q: (R_ * math.sin(a), q, zc + R_ * math.cos(a)); an = [math.tau * (i + .35) / n for i in range(n)]; hf = math.tau / n / 2; L, L2 = [], []
    for q in (-.85, .85):
        for R_ in (10.7, 9.35): rod('Vanh', [([C(a, R_, q) for a in an], .060)], fr, True).parent = r_
        rod('VanhTrong', [([C(a, 4.7, q) for a in an], .040)], fr, True).parent = r_
        for a in an: L += [([C(a, .5, q * 1.45), C(a, 10.7, q)], .042)]; L2 += [([C(a, 9.35, q), C(a + hf, 10.7 * math.cos(hf), q)], .026), ([C(a + 2 * hf, 9.35, q), C(a + hf, 10.7 * math.cos(hf), q)], .026), ([C(a, 4.7, q), C(a + 2 * hf, 9.35, q)], .020)]
    for a in an: L += [([C(a, R_, -.85), C(a, R_, .85)], .05) for R_ in (9.35, 10.7)]; L2 += [([C(a, 9.35, -.85), C(a, 10.7, .85)], .026)]; L += [([C(a, 10.7, q), C(a, 11.35, q * .75)], .05) for q in (-.85, .85)] + [([C(a, 11.35, -.70), C(a, 11.35, .70)], .045)]
    for q in (-1.25, 1.25): h_ = lathe('May', [(0, -.10), (.62, -.10), (.66, 0), (.62, .10), (0, .10)], fr, 40); h_.location = (0, q, zc); h_.rotation_euler.x = rad(90); h_.parent = r_
    L += [([(0, -3.0, zc), (0, 3.0, zc)], .15)]
    for q in (-3.0, 3.0):
        P = lambda s, k: (s * 6.4 * k, q * (1 + .35 * k), zc * (1 - k)); L += [([P(s, 0), P(s, 1)], .17) for s in (-1, 1)] + [([P(-1, k), P(1, k)], .075) for k in (.3, .58, .84)] + [([P(-s, a_), P(s, b_)], .055) for s in (-1, 1) for a_, b_ in ((.3, .58), (.58, .84))]
    rod('Nan', L, fr).parent = r_; rod('GiangNan', L2, dk).parent = r_
    cap = lathe('DuCabin', [(.02, -.02), (.10, -.06), (.62, -.20), (1.24, -.40), (1.27, -.47), (1.22, -.47), (.60, -.26), (.02, -.12)], ye, 40); bo = lathe('Cabin', [(1.02, -1.50), (1.06, -1.47), (1.07, -1.53), (1.02, -1.60), (1.00, -2.02), (.92, -2.24), (.70, -2.38), (0, -2.42)], ye, 40); ins = lathe('LongCabin', [(1.02, -1.50), (.95, -1.60), (.93, -2.10), (0, -2.14)], yi, 40); po = lathe('TruCabin', [(.045, 0), (.045, -2.14)], fr, 14); se = lathe('GheCabin', [(.50, -1.86), (.92, -1.86), (.92, -1.90), (.50, -1.90)], dk, 36); rb = tubes('NanCabin', [([(1.08 * math.cos(t_), 1.08 * math.sin(t_), -1.52), (1.03 * math.cos(t_), 1.03 * math.sin(t_), -2.05), (.72 * math.cos(t_), .72 * math.sin(t_), -2.39)], None) for t_ in np.linspace(0, math.tau, 13)[:-1]], .018, ye)
    st_ = tubes('ThanhDu', [([(1.0 * math.cos(t_), 1.0 * math.sin(t_), -1.5), (1.0 * math.cos(t_), 1.0 * math.sin(t_), -.36)], None) for t_ in np.linspace(.4, math.tau + .4, 5)[:-1]], .016, fr); parts = [cap, bo, ins, po, se, rb, st_]; [paintv(o_, 'vang', np.ones(len(o_.data.vertices))) for o_ in (cap, bo)]
    for i, a in enumerate(an):
        g = put(None, 'TreoCabin'); g.parent = r_; g.location = C(a, 11.35, 0); f0, p0 = R.uniform(1.0, 1.5), R.uniform(0, 6.28); am = R.uniform(.010, .028); lean = R.uniform(-.05, .05); keys(g, 'rotation_euler', [(s, (0, lean + am * math.sin(f0 * s + p0), 0)) for s in np.arange(0, SEC + .4, .3)]); g.rotation_euler.z = 0
        for j, p in enumerate(parts):
            if j in (0, 6) and i in (3, 11): continue      # two canopies are gone
            c = p.copy(); bpy.context.scene.collection.objects.link(c); c.parent = g; c.rotation_euler.z = R.uniform(0, 6.28) if j < 6 else 0
    for p in parts: bpy.data.objects.remove(p)
    wd = pbr('rusty_metal_04', 1.0, (.55, .62, .66), bump=.6, name='SanDu'); a_ = [box('SanDu', (7.6, 4.4, .16), (0, -.3, .82), wd), boxes('BacDu', [((1.8, .32, .06), (0, -2.65 - .30 * i, .62 - .20 * i)) for i in range(3)], wd), boxes('ChanDu', [((.12, .12, .8), (x_, y_, .4)) for x_ in (-3.6, -1.2, 1.2, 3.6) for y_ in (-2.3, 1.7)], dk)]
    rl = [([(x0, y0, z_), (x1, y1, z_)], .024) for x0, y0, x1, y1 in ((-3.75, -2.45, -1.0, -2.45), (1.0, -2.45, 3.75, -2.45), (-3.75, -2.45, -3.75, 1.85), (3.75, -2.45, 3.75, 1.85), (-3.75, 1.85, 3.75, 1.85)) for z_ in (1.38, 1.88)] + [([(x_, y_, .9), (x_, y_, 1.88)], .026) for x_ in (-3.75, -2.4, -1.0, 1.0, 2.4, 3.75) for y_ in (-2.45, 1.85)]; a_.append(rod('LanCan', rl, fr))
    for o in a_: o.parent = r_
    r_.location = (x, y, z); r_.rotation_euler.z = rad(rot); return r_


SUN = dict(rot=200, air=False, sun=7.5, sky=.80, fill=.95, exposure=.42, k=4400, soft=2.5)
if SHOT == 'prip01':      # over the roofs of the town, down the boulevard the forest has taken
    light('overcast', GREY, elev=19, azim=-72, **dict(SUN, fill=1.25)); K_ = air_kit(); floor_()
    for i, b in enumerate(((-47, 104, 84, 90, 9), (-49, 216, 88, 91, 9), (-50, 330, 84, 90, 9), (44, 88, 62, -90, 5), (46, 186, 88, -90, 9), (47, 300, 80, -91, 9), (-26, 432, 27, 0, 16), (30, 432, 27, 0, 16), (-128, 150, 92, 0, 9), (128, 142, 84, 0, 5), (135, 238, 92, 0, 9), (-140, 262, 88, 0, 9), (-150, 372, 92, 3, 9), (150, 350, 90, -2, 9), (-245, 330, 80, 90, 9), (240, 318, 84, 90, 9), (-90, 540, 96, 0, 9), (110, 548, 92, 2, 9), (232, 520, 84, 0, 9), (-240, 520, 90, 0, 9), (10, 660, 90, 0, 9), (-150, 700, 90, 4, 9), (170, 720, 90, -3, 9))): khoi(*b, seed=20 + i, d=19 if b[4] == 16 else 12.6)
    y = rows(4, 640, .8, .02); X, Y = np.meshgrid(np.linspace(-5.2, 5.2, 40), y); rd = field('DaiLo', X, Y, .03 + .05 * fb(X * .4, Y * .4, o=3, seed=2), stain(pbr('worn_asphalt', 2.6, (.95, .95, .92), bump=.5, sat=.2, val=1.2, moss=.5, rag=1.8, mossy=(.050, .066, .020)), 'co', (.045, .052, .020), .95, noise_=.9)); paintv(rd, 'co', np.clip(ss(np.abs(X) + 1.8 * fb(X * .3, Y * .2, o=3, seed=7), 2.0, 4.6) + .8 * ss(fb(X * .25, Y * .12, o=3, seed=9), .16, .45), 0, 1).ravel())
    road = lambda X_, Y_: (np.abs(X_) > np.interp(Y_, [0, 60, 130], [1.6, 2.4, 4.4]) + 1.1 * np.sin(Y_ * .21)) | (Y_ > 640); woodland(K_, [(24, 190, 3.7, 'far', (.62, 1.18)), (24, 150, 3.9, 'non', (.6, 1.2)), (190, 440, 4.4, 'hau', (.70, 1.22)), (440, 900, 7.2, 'hau', (.95, 1.5))], .74, road)
    P = [(x_, y_, 0) for x_, y_ in zip(rs.uniform(-5.5, 5.5, 1700), 24 + 640 * rs.random(1700) ** 1.35)]; scatter(P, K_['bush'] + K_['non'] * 3, (.35, 1.0), None, 8, 5, 'BuiDuong'); scatter(RF, K_['bush'], (.55, 1.5), None, 8, 6, 'BuiMai'); scatter(RF[::4], K_['far'], (.22, .42), None, 6, 7, 'CayMai')
    canopy(860, 6000, .78); wheel(66, 560, 30); stack(60, 3050)
    shot('push', 27, 11, (8, -14, 45), (-1, 200, 15.5), 13, SEC, focus=(-20, 150, 14), ease=.05); far_clip(near=12); haze(reach=1900, h=26, color=(.70, .69, .655), eye=45, base=.20, patch=.45, far=5200, top=1800)
elif SHOT == 'prip02':      # the wheel, from the grass at its foot
    light('overcast', GREY, elev=26, azim=-68, **SUN); rd, gd = zone(); cracks(80, seed=31); K_ = forest_kit(); WX, WY = -.4, 31.5; wheel(WX, WY, 24, fz(-.9, WY))
    side = lambda y: (-(7.5 + .26 * y), 5.8 + .24 * y); P = []
    for i in range(3000):
        y = 9 + 150 * R.random() ** 1.3; l, r_ = side(y); w = 26 + .34 * y; x = l - w * R.random() ** 1.25 if R.random() < .55 else r_ + w * R.random() ** 1.25; P.append((x, y, fz(x, y)))
    P = thin(P, 1.7); plant(K_, P, (.62, 1.0), 23)
    B_ = [(x, y, fz(x, y)) for x, y in thin([((lambda l, r_: l + R.gauss(1.4, 1.8) if R.random() < .55 else r_ + R.gauss(-1.2, 1.5))(*side(y)), y) for y in [7 + 60 * R.random() ** 1.2 for _ in range(170)]], 1.1)] + [(WX + x_, WY + y_, 0) for x_, y_ in ((-5.2, -2.6), (5.0, -3.4), (-6.6, 1.0), (6.9, .8), (2.6, 3.2), (-2.4, 3.6), (-4.6, -4.4), (4.4, 4.0))]; scatter(B_, K_['bush'], (.6, 1.25), None, 8, 5, 'Bui')
    plant(K_, [(WX - 7.6, WY - 1.0, 0), (WX + 8.3, WY + 1.8, 0), (WX - 3.0, WY + 6.5, 0), (WX + 4.2, WY + 7.5, 0)], (.34, .50), 4, name='CayDu')
    FB = [(math.sin(a_) * d, math.cos(a_) * d, 0) for a_, d in ((rad(R.uniform(-48, 48)), R.uniform(170, 600)) for _ in range(420))]; plant(K_, FB, (.55, 1.0), 9); khoi(-46, 150, 66, 10, 9, 4); khoi(60, 190, 60, -12, 9, 9)
    shot('push', 21, 8, (.9, 0, 1.05), (-.25, 31.5, 10.6), .55, SEC, focus=(0, 28, 8), ease=.05); far_clip(); haze(reach=900, h=14, color=(.66, .67, .665), eye=1.05, base=.16, patch=.3, far=2000, top=1200)
elif SHOT == 'prip03':      # from the roof of a tower block: three kilometres of forest, then the silver arch
    light('overcast', GREY, elev=17, azim=-62, **dict(SUN, fill=1.2, sun=5.5, exposure=.30)); K_ = air_kit(); floor_()
    for i, b in enumerate(((-74, 470, 27, 12, 16), (62, 560, 88, 8, 9), (-20, 760, 92, -6, 9), (140, 760, 84, 14, 9), (-150, 700, 90, 10, 9), (92, 980, 90, 0, 9), (-120, 1010, 92, 0, 9), (-10, 1180, 90, 6, 9))): khoi(*b, seed=60 + i, d=19 if b[4] == 16 else 12.6)
    woodland(K_, [(400, 820, 5.4, 'hau', (.85, 1.35)), (820, 1500, 7.6, 'hau', (1.0, 1.5)), (1500, 2300, 12, 'hau', (1.2, 1.7))], .20); scatter(RF, K_['bush'], (.55, 1.5), None, 8, 6, 'BuiMai'); scatter(RF[::4], K_['far'], (.22, .42), None, 6, 7, 'CayMai'); canopy(1450, 9000, .24)
    arch(70, 2450, 30); toi(bpy.data.materials['Vom'], (.50, .52, .54), .62, 0); stack(-215, 2560); box('GianMay', (420, 45, 30), (-190, 2480, 15), khoi_mats()[0]); [pylon(x_, y_, 46, 20) for x_, y_ in ((250, 1500), (285, 1840), (318, 2200), (-330, 2150), (-300, 1750))]
    shot('truck', 112, 11, (-3.5, 0, 52), (-18, 2450, 58), 7, SEC, focus=(0, 1200, 20), ease=.05); far_clip(near=60); haze(reach=3300, h=30, color=(.60, .60, .585), eye=52, base=.20, patch=.45, far=8200, top=2200)
elif SHOT == 'prip04':        # the sleeping room of a kindergarten: the calendar beside the door has stopped in April 1986
    S(bpy.context.scene.eevee, 'shadow_pool_size', '1024')
    PT = __file__.rsplit('/', 2)[0] + '/assets/paint/'; XW, XE, YB, YF, ZC, ZS, XP = -2.4, 3.2, -3.6, 9.3, 3.1, .75, .55; rs = np.random.default_rng(86)
    light('dawn', MIST, rot=60, leak=True, air=False, elev=12, azim=-116, sun=20, k=3800, sky=.95, fill=.8, tint=(1.04, 1.0, .93), exposure=.33, soft=1.2)
    son = picture(PT + 'tuong86.png', rough=.70, bump=.45, wear=0); tranh = picture(PT + 'tuong_tranh.png', rough=.75, bump=.4, wear=0); voi = pbr('white_plaster_02', 2.0, (.84, .80, .71), bump=.6, grime=.55, name='VoiTrang'); go = pbr('worn_planks', .9, (1.5, 1.46, 1.34), bump=.5, sat=.3, name='GoSon'); sat = pbr('rusty_metal_04', .7, (.95, .96, .90), bump=.4, name='SatGiuong')
    q4 = lambda name, P_, U_, m: mesh(name, P_, [(0, 1, 2, 3)], m, uv=U_); MU = []
    def lw(y0, y1, z0, z1): q4('TuongCua', [(XW, y0, z0), (XW, y1, z0), (XW, y1, z1), (XW, y0, z1)], [(y0 / 4, z0 / ZC), (y1 / 4, z0 / ZC), (y1 / 4, z1 / ZC), (y0 / 4, z1 / ZC)], son); MU.append(((.36, y1 - y0, z1 - z0), (XW - .183, (y0 + y1) / 2, (z0 + z1) / 2)))
    WN = [(-2.75, -1.25, -1.62, 3.0), (.7, 2.1, 1.4, 2.75), (2.9, 4.3, 3.6, 2.75), (5.1, 6.5, 5.8, 2.75), (7.3, 8.7, 8.0, 2.75)]; ys = [YB] + [v for w in WN for v in w[:2]] + [YF]
    for a_, b_ in zip(ys[::2], ys[1::2]): lw(a_, b_, 0, ZC)
    KG, KV = [], []; kinh = plain('KinhVo', (.80, .85, .84), .12, alpha=.20)
    for i_, (y0, y1, ym, zt) in enumerate(WN):
        lw(y0, y1, 0, ZS); lw(y0, y1, zt, ZC); xf = XW - .20; box('BauCua', (.33, y1 - y0 + .10, .034), (XW - .055, (y0 + y1) / 2, ZS + .012), go, .006); KG += [((.07, .055, zt - ZS), (xf, y0 + .0275, (ZS + zt) / 2)), ((.07, .055, zt - ZS), (xf, y1 - .0275, (ZS + zt) / 2)), ((.07, y1 - y0, .055), (xf, (y0 + y1) / 2, zt - .0275)), ((.07, y1 - y0, .06), (xf, (y0 + y1) / 2, ZS + .055)), ((.062, .06, zt - ZS), (xf, ym, (ZS + zt) / 2))]
        if not i_: continue
        KG.append(((.062, y1 - y0, .055), (xf, (y0 + y1) / 2, 2.15)))
        for ya, yb in ((y0 + .055, ym - .03), (ym + .03, y1 - .055)):
            KG += [((.045, .035, 1.27), (xf, ya + .0175, 1.48)), ((.045, .035, 1.27), (xf, yb - .0175, 1.48)), ((.045, yb - ya, .035), (xf, (ya + yb) / 2, .862)), ((.045, yb - ya, .035), (xf, (ya + yb) / 2, 2.105))]
            for za, zb in ((.88, 2.09), (2.18, 2.70)):
                k_ = rs.random()
                if k_ < .30: q4('Kinh', [(xf, ya, za), (xf, yb, za), (xf, yb, zb), (xf, ya, zb)], [(0, 0)] * 4, kinh).visible_shadow = False
                elif k_ < .75:
                    for cy, cz, sy, sz in ((ya, za, 1, 1), (yb, za, -1, 1), (yb, zb, -1, -1)):
                        w_, h_ = rs.uniform(.08, .40, 2); V_ = [(xf, cy, cz), (xf, cy + sy * w_, cz), (xf, cy + sy * w_ * rs.uniform(.25, .5), cz + sz * h_ * rs.uniform(.3, .6)), (xf, cy, cz + sz * h_)]; q4('ManhKinh', V_, [(0, 0)] * 4, kinh).visible_shadow = False
    boxes('KhungCua', KG, go); boxes('LoiTuong', MU + [((.1, YF - YB + .4, ZC), (XE + .05, (YB + YF) / 2, ZC / 2)), ((XE - XW + .4, .1, ZC), (.4, YB - .05, ZC / 2)), ((XE - XW + .4, .1, ZC), (.4, YF + .055, ZC / 2)), ((XE - XW + .9, YF - YB + .4, .1), (.2, (YB + YF) / 2, ZC + .055)), ((XE - XW + .9, YF - YB + .4, .1), (.2, (YB + YF) / 2, -.06))], voi)
    q4('TuongTranh', [(XW, YF, 0), (XE, YF, 0), (XE, YF, ZC), (XW, YF, ZC)], [((x_ + 2.0) / 4, z_) for x_, z_ in ((XW, 0), (XE, 0), (XE, 1), (XW, 1))], tranh)
    for k_ in range(4):
        x0, x1 = XW + 1.4 * k_, XW + 1.4 * (k_ + 1); va, vb = ((.53, .985), (.985, .53))[k_ % 2]; q4('Tran', [(x0, YF, ZC), (x1, YF, ZC), (x1, YB, ZC), (x0, YB, ZC)], [(YF / 4, va), (YF / 4, vb), (YB / 4, vb), (YB / 4, va)], son)
    san = pbr('worn_planks', 2.2, (.78, .47, .31), bump=.8, grime=.6, sat=.95, moss=.10, name='SanGo'); mesh('San', [(XW, YB, 0), (XE, YB, 0), (XE, YF, 0), (XW, YF, 0)], [(0, 1, 2, 3)], san); boxes('NepChan', [((.02, YF - YB, .09), (XW + .012, (YB + YF) / 2, .045)), ((XE - XP, .02, .09), ((XE + XP) / 2 + .01, -.012, .045))], go)
    # the pier: one swept wall whose corner is knocked off here and there
    zr = np.linspace(0, ZC, 420); rr = .005 + .030 * ss(fb(zr * 3.1, zr * 0 + 4.2, o=4, seed=8), .02, .42) + .004 * fb(zr * 21, zr * 0, o=2, seed=9); rr = np.clip(rr, .003, .05); an = np.radians(np.linspace(-90, -180, 6))
    prof = [np.stack([np.full(420, x_), np.zeros(420)], 1) for x_ in (3.2, 2.2, 1.2, .70)] + [np.stack([XP + rr + rr * math.cos(t_), rr + rr * math.sin(t_)], 1) for t_ in an] + [np.stack([np.full(420, XP), np.full(420, .30)], 1)]; Pf = np.stack(prof, 1); nk = Pf.shape[1]; ul = np.where(Pf[..., 1] <= Pf[..., 0] - XP, Pf[..., 0], XP - Pf[..., 1]) / 4 + .30
    V_ = np.concatenate([Pf, np.repeat(zr[:, None, None], nk, 1)], -1); Ix = np.arange(420 * nk).reshape(420, nk)
    def swept(name, k0, k1, m, sm): i0, i1, j1, j0 = Ix[:-1, k0:k1], Ix[:-1, k0 + 1:k1 + 1], Ix[1:, k0 + 1:k1 + 1], Ix[1:, k0:k1]; F_ = np.stack([i1, i0, j0, j1], -1).reshape(-1, 4); UV_ = np.stack([ul.reshape(-1)[F_], V_.reshape(-1, 3)[F_][..., 2] / ZC], -1).reshape(-1, 2); return mesh(name, V_.reshape(-1, 3).tolist(), F_.tolist(), m, sm, uv=UV_.tolist())
    swept('VachMat', 0, 4, son, False); swept('VachGoc', 4, 9, pbr('damaged_plaster', .8, (.80, .70, .56), bump=1.0, name='VuaGoc'), True); swept('VachCanh', 9, 10, son, False)
    # calendar: one big sheet, its lower corner has come loose
    u_, v_ = np.meshgrid(np.linspace(0, 1, 44), np.linspace(0, 1, 60)); lift = .085 * np.clip((u_ + v_ - 1.42) / .58, 0, 1) ** 2 + .022 * np.clip((v_ - u_ - .55) / .45, 0, 1) ** 2; yy = -.004 - lift - .007 * np.sin(np.pi * u_) * np.sin(np.pi * v_) - .0035 * (fb(u_ * 3, v_ * 4, o=3, seed=12) + .5); xx = .97 + .62 * u_ - .25 * lift; zz = 1.86 - .88 * v_ + .30 * lift; i_ = np.arange(u_.size).reshape(u_.shape); F_ = np.stack([i_[1:, :-1], i_[1:, 1:], i_[:-1, 1:], i_[:-1, :-1]], -1).reshape(-1, 4); UV_ = np.stack([u_.reshape(-1)[F_], 1 - v_.reshape(-1)[F_]], -1).reshape(-1, 2)
    mesh('Lich1986', np.stack([xx, yy, zz], -1).reshape(-1, 3).tolist(), F_.tolist(), toi(picture(PT + 'lich1986.png', rough=.86, wear=.10, bump=.1), (.66, .63, .57)), True, uv=UV_.tolist()); [ico('Dinh', .006, 2, 0, 1, sat).__setattr__('location', p_) for p_ in ((.985, -.008, 1.845), (1.575, -.008, 1.845), (1.28, -.010, 1.848))]
    def chu(i, loc, rot, s_=.085):        # wooden letter cube, face i of the picture in front
        V_, U_ = [], []
        for k_, (n_, t_) in enumerate((((0, -1, 0), (1, 0, 0)), ((1, 0, 0), (0, 1, 0)), ((0, 1, 0), (-1, 0, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, 0, 1), (1, 0, 0)), ((0, 0, -1), (1, 0, 0)))):
            n_, t_ = Vector(n_), Vector(t_); b_ = n_.cross(t_); j_ = (i + k_ * 2 + (k_ > 2)) % 6; cx, cy = j_ % 3, 1 - j_ // 3
            for a_, c_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V_.append(tuple((n_ + t_ * a_ + b_ * c_) * s_ / 2)); U_.append(((cx + .5 + a_ * .49) / 3, (cy + .5 + c_ * .49) / 2))
        o_ = mesh('KhoiChu', V_, [tuple(range(k_ * 4, k_ * 4 + 4)) for k_ in range(6)], KC, uv=U_); o_.location = loc; o_.rotation_euler = [math.radians(q_) for q_ in rot]; return o_
    KC = picture(PT + 'khoi_chu.png', rough=.55, wear=.30, bump=.15); tu = model('painted_wooden_nightstand', (1.43, -.29, 0), 4, 1.0); bpy.context.view_layer.update(); vt = [c_.matrix_world @ v.co for c_ in tu.children_recursive if c_.type == 'MESH' for v in c_.data.vertices]; zt = max(v.z for v in vt); print('TU', zt, min(v.x for v in vt), max(v.x for v in vt), min(v.y for v in vt), max(v.y for v in vt))
    chu(3, (1.255, -.33, zt + .0425), (0, 0, 7)); chu(4, (1.357, -.325, zt + .0425), (0, 0, -5)); chu(5, (1.467, -.34, zt + .0425), (0, 0, 13)); chu(0, (-.30, .55, .0425), (0, 0, 31)); chu(1, (-.52, .86, .0425), (90, 0, -24)); chu(2, (-.12, 1.7, .0425), (0, 90, 12))
    # cots
    nem = picture(PT + 'nem_soc.png', rough=.92, wear=.30, bump=.3); goi = stain(plain('VaiGoi', (.50, .455, .36), .95, bump=.35), 'o', (.16, .10, .05), .95, noise_=.9); chan = plain('ChanDa', (.23, .085, .060), .97, bump=.6); chan2 = plain('ChanXanh', (.075, .13, .17), .97, bump=.6)
    def lump(name, hx, hy, hz, m, c_=(0, 0, 0), n_=(44, 24), p_=6, sag=0., wob=.006, seed=1):
        a_, b_ = np.meshgrid(np.linspace(-1, 1, n_[0]), np.linspace(-1, 1, n_[1])); h_ = np.sqrt(np.clip(1 - np.abs(a_) ** p_, 0, 1) * np.clip(1 - np.abs(b_) ** p_, 0, 1)); nz = wob * fb(a_ * 2.2, b_ * 1.6, o=3, seed=seed); sg = -sag * (1 - a_ ** 2) * (1 - .5 * b_ ** 2); X_, Y_ = c_[0] + hx * a_, c_[1] + hy * b_; t_, d_ = c_[2] + hz * h_ + nz * h_ + sg, c_[2] - hz * h_ + sg
        i_ = np.arange(a_.size).reshape(a_.shape); q_ = np.stack([i_[:-1, :-1], i_[:-1, 1:], i_[1:, 1:], i_[1:, :-1]], -1).reshape(-1, 4); F_ = np.concatenate([q_, q_[:, ::-1] + a_.size]); V_ = np.concatenate([np.stack([X_, Y_, t_], -1).reshape(-1, 3), np.stack([X_, Y_, d_], -1).reshape(-1, 3)]); U0 = np.stack([(b_ + 1) / 2, (a_ + 1) / 2], -1).reshape(-1, 2); return mesh(name, V_.tolist(), F_.tolist(), m, True, uv=np.concatenate([U0, U0])[F_].reshape(-1, 2).tolist())
    def giuong(kind, seed):
        L_, W_, o_ = .70, .31, []; end = lambda x_, h_: [(x_, -W_, 0), (x_, -W_, h_ - .09), (x_, -W_ + .012, h_ - .035), (x_, -W_ + .045, h_ - .006), (x_, -W_ + .09, h_), (x_, W_ - .09, h_), (x_, W_ - .045, h_ - .006), (x_, W_ - .012, h_ - .035), (x_, W_, h_ - .09), (x_, W_, 0)]
        o_.append(rod('Khung' + kind, [(end(-L_, .80), .0145), (end(L_, .64), .0145)] + [([(sx * L_, y_, .33), (sx * L_, y_, (.80 if sx < 0 else .64) - .004)], .0065) for sx in (-1, 1) for y_ in np.linspace(-.19, .19, 4)] + [([(-L_, sy * W_, .33), (L_, sy * W_, .33)], .0125) for sy in (-1, 1)] + [([(sx * L_, -W_, .33), (sx * L_, W_, .33)], .010) for sx in (-1, 1)], sat))
        o_.append(rod('Lo' + kind, [([(x_, y_, .33 - .05 * (1 - (x_ / L_) ** 2) * (1 - (y_ / W_) ** 2)) for x_ in np.linspace(-L_, L_, 9)], .0022) for y_ in np.linspace(-.27, .27, 10)] + [([(x_, y_, .33 - .05 * (1 - (x_ / L_) ** 2) * (1 - (y_ / W_) ** 2)) for y_ in np.linspace(-W_, W_, 7)], .0022) for x_ in np.linspace(-.62, .62, 17)], sat))
        if kind != 'D': o_.append(lump('Nem' + kind, .655, .292, .050, nem, (0, 0, .385), sag=.045, wob=.016, seed=seed))
        if kind in 'AC': p_ = lump('Goi' + kind, .15, .215, .050, goi, (-.47, .01, .462), (22, 26), 3, .0, .020, seed + 5); paintv(p_, 'o', np.clip(fb(np.array([v.co.x for v in p_.data.vertices]) * 9, np.array([v.co.y for v in p_.data.vertices]) * 9, o=3, seed=seed) * 2.2, 0, 1)); o_.append(p_)
        if kind in 'BC':
            a_, b_ = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 80)); arc = b_ * .52; hang = np.clip(np.abs(arc) - .285, 0, None); x_ = -.12 + .76 * a_ + .05 * fb(b_ * 2, a_ * 1.2, o=3, seed=seed); y_ = np.sign(arc) * (np.minimum(np.abs(arc), .285) + .030 * ss(hang, 0, .05)) + .02 * fb(a_ * 5, b_ * 2, o=3, seed=seed + 1) * (hang > 0); f_ = .030 * np.abs(fb(a_ * 3.1 + b_, b_ * 2.3, o=4, seed=seed + 2)) + .010 * fb(a_ * 9, b_ * 8, o=2, seed=seed + 3); z_ = .452 + f_ - hang * (1 + .3 * fb(a_ * 2.5, b_ * 0 + 1, o=2, seed=seed + 4)); i_ = np.arange(a_.size).reshape(a_.shape); o_.append(mesh('Chan' + kind, np.stack([x_, y_, z_], -1).reshape(-1, 3).tolist(), np.stack([i_[:-1, :-1], i_[:-1, 1:], i_[1:, 1:], i_[1:, :-1]], -1).reshape(-1, 4).tolist(), chan if kind == 'B' else chan2, True))
        return o_
    KG_ = {k_: giuong(k_, 3 + i_) for i_, k_ in enumerate('ABCD')}; used = set()
    for row, (xb, seq) in enumerate(((-1.52, 'BADCABDAC'), (.62, 'CDABACBDA'))):
        for k_, kd in enumerate(seq):
            em = bpy.data.objects.new('Giuong', None); bpy.context.scene.collection.objects.link(em); em.location = (xb + rs.uniform(-.05, .05), 1.0 + .93 * k_ + rs.uniform(-.04, .04), 0); em.rotation_euler = (0, 0, math.radians(rs.uniform(-3.5, 3.5) + 180 * row))
            for o_ in KG_[kd]:
                c_ = o_ if (kd, o_.name) not in used else o_.copy()
                if c_ is not o_: bpy.context.scene.collection.objects.link(c_)
                used.add((kd, o_.name)); c_.parent = em
    # radiators, ceiling globes, a ball
    rod('LoSuoi', [([(x_, y_, .13), (x_, y_, .60)], .026) for y0, y1, *_ in WN[1:] for y_ in np.arange(y0 + .15, y1 - .1, .075) for x_ in (-2.335, -2.275)], sat); opal = plain('ChupDen', (.66, .63, .55), .35, coat=.2, bump=.1)
    for y_ in (2.7, 5.4, 8.1): lathe('Chup', [(.045, .24), (.075, .23), (.118, .17), (.135, .10), (.118, .035), (.07, .004), (.001, 0)], opal, 48, (-.42, y_, 2.60)); rod('CanDen', [([(-.42, y_, 2.83), (-.42, y_, ZC)], .009), ([(-.42, y_, 2.825), (-.42, y_, 2.86)], .048)], sat)
    for a0, a1, col in ((0, 62, (.42, .045, .03)), (62, 84, (.62, .57, .45)), (84, 180, (.05, .11, .20))): lathe('Bong', [(max(.0005, .095 * math.sin(math.radians(q_))), .095 - .095 * math.cos(math.radians(q_))) for q_ in np.linspace(a0, a1, 14)], plain('Bong%d' % a0, col, .55, bump=.2, smudge=.6), 48, (.12, .95, .002))
    # what time has brought in: leaves, flakes of paint, a birch that found the light
    n_ = 1500; X_ = XW + .05 + 3.2 * rs.random(n_) ** 1.7; Y_ = rs.uniform(-3.0, 9.1, n_); litter('LaKho', np.stack([X_, Y_, 0 * X_ + .002], 1), (.018, .042), 5)
    n_ = 5200; w_ = rs.random(n_); X_ = np.where(w_ < .45, XW + .04 + np.abs(rs.normal(0, .35, n_)), np.where(w_ < .75, rs.uniform(-2.3, 3.0, n_), rs.uniform(XP, 2.6, n_))); Y_ = np.where(w_ < .75, rs.uniform(-3.2, 9.2, n_), -np.abs(rs.normal(0, .22, n_)) - .03); litter('VayVoi', np.stack([X_, Y_, 0 * X_ + .002], 1), (.008, .034), 6, ((.62, .59, .50), (.50, .47, .39), (.17, .28, .28)))
    bb, lb = bark('VoBach', 'birch'), leafy('LaBach', (.110, .165, .030), (.27, .36, .060)); scatter([(-1.98, 2.52, 0), (-2.05, 4.72, 0)], [grow('CayCon', 1.55, 'birch', (bb, lb), 51, (17, 4, 3, 5), .032)], (.8, 1.1), None, 3, 2, 'CayCon')
    # outside: grass, bushes and a birch wood where the yard was
    gx = np.linspace(-90, -2.8, 160); gy = np.linspace(-6, 140, 220); GX, GY = np.meshgrid(gx, gy); field('SanVuon', GX, GY, -.85 + .12 * fb(GX * .3, GY * .3, o=3, seed=4), pbr('forest_ground_04', 2.4, (.62, .74, .50), bump=1.0, sat=1.1, moss=.35, name='CoVuon')); K_ = forest_kit(); PC = []
    for y_ in np.concatenate([np.arange(11, 34, 1.6), np.arange(34, 100, 3.0)]):
        for k_ in range(int(2 + y_ * .07)): x_ = .15 - rs.uniform(.20, .86) * (y_ + 2.5); PC.append((x_, y_ + rs.uniform(-.8, .8), -.9))
    PC = thin([p_ for p_ in PC if p_[0] < -4.2], 1.7); plant(K_, PC, (.6, 1.1), 9, near=30); PB = thin([(rs.uniform(-15, -3.9), rs.uniform(1.0, 17), -.95) for _ in range(260)], 1.05); scatter(PB, K_['bush'], (.50, .92), None, 8, 7, 'BuiVuon')
    lamp('AREA', (XW - .12, -2.0, 1.9), (1.3, 0, 1.35), 60, 6700, 1.4, 2.0, volume=.05, name='Troi0'); [lamp('AREA', (XW - .12, (y0 + y1) / 2, 1.8), (.6, (y0 + y1) / 2 + .5, .7), 46, 6700, 1.3, 1.9, volume=.05, name='Troi') for y0, y1, *_ in WN[1:]]
    lamp('AREA', (1.4, -2.9, 2.5), (1.2, 0, 1.2), 8, 4300, 1.8, 1.4, volume=0, spec=0, name='Hat'); lamp('AREA', (1.6, 4.6, 2.6), (-.6, 4.6, .3), 16, 4400, 1.6, 6.0, volume=0, spec=0, name='Hat2')
    motes((.0, 1.2, 1.4), (3.4, 5.2, 2.2), 620, strength=1.0); fog(.015, (.96, .95, .91), (5.5, 12.8, 2.93), (.4, 2.85, .95), g=.30, falloff=30, patchy=.5, base=1)
    shot('push', 23, 11, (.15, -2.50, 1.32), (.15, 9, 1.32), .26, SEC, focus=(1.28, 0, 1.42), ease=.05)
done(OUT, 1024, 512)
