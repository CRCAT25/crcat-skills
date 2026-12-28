# The dyke: de01 (in the rain, the river higher than the city) · de02 (inside it: a termite nest) · de03 (the leak) · de04 (gone; the river in the street). 
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from mathutils.bvhtree import BVHTree
start(32); R = random.Random(9)
if SHOT == 'de01':
    light('storm', GREY, rot=20, elev=42, azim=250, sun=.85, sky=.36, fill=.62, fog=0, air=False, exposure=.35)
    cx = lambda y: np.where(np.asarray(y) < 150, -.0011 * np.maximum(y, 0) ** 2, -24.75 - .33 * (np.asarray(y) - 150)); sp_ = lambda q, k: k * np.log1p(np.exp(np.clip(q / k, -40, 40)))
    def dyke(u, y):
        r = np.where(u > 0, -(u - 3.6) / 3.0, (u + 3.6) / 2.5); z = -sp_(-r, .16); z = -6 + sp_(z + 6, .30); return z + (.16 * fb(u * .3, y * .3) + .05 * gn(u * 1.7, y * 1.7)) * (.25 + .75 * ss(np.abs(u), 2, 5))
    u = np.concatenate([np.arange(-12, 10, .2), np.arange(10, 26, .4), np.arange(26, 92, 2.0)]); ys = [-12.0]
    while ys[-1] < 460: ys.append(ys[-1] + max(.2, (ys[-1] + 6) * .012))
    U, Y = np.meshgrid(u, np.array(ys)); Z = dyke(U, Y); grass = pbr('leafy_grass', 2.6, (.13, .17, .08), bump=1.0, wet=.25, sat=.8); gd = field('De', cx(Y) + U, Y, Z, grass)
    v = np.linspace(-2.7, 2.7, 46); U2, Y2 = np.meshgrid(v, np.array([y for y in ys if y < 260])); field('DuongDe', cx(Y2) + U2, Y2, dyke(U2, Y2) + .045 - .16 * ss(np.abs(U2) + .34 * fb(U2 * .5, Y2 * .45, seed=3) + .16 * gn(U2 * 3, Y2 * 3, seed=4), 1.55, 2.35), pbr('worn_asphalt', 3.6, (1.25, 1.30, 1.40), bump=.9, wet=.55, puddle=.42, sat=.35))
    yy = np.array(ys + [900.0]); field('Dong', np.stack([cx(yy) + 90, cx(yy) + 1500], 1), np.stack([yy, yy], 1), np.full((len(yy), 2), -6.0), grass)
    yw = np.array([-60, -20, 0, 20, 40, 60, 80, 100, 120, 140, 160, 220, 300, 460, 900.0]); field('Song', np.stack([yw * 0 - 1400, cx(yw) - 1.0], 1), np.stack([yw, yw], 1), np.full((len(yw), 2), -.80), water('SongDo', ((.075, .042, .024), (.135, .080, .048)), .12, 1.6, 1.0, (.1, -1.5), 1.0, 1.3, .8)); next(q for q in bpy.data.materials['SongDo'].node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['IOR'].default_value = 1.24
    # the city behind it, six metres down
    P_ = ((1.0, .90, .72), (.66, .80, .76), (.95, .70, .56), (.78, .80, .78), (.96, .86, .52)); K = [fuse(lambda s=s, f=f: tube_house(age=.9, w=w_, d=d_, floors=f, paint=P_[s], seed=s + 3, number=False, tank=s % 2 == 0, tex='yellow_plaster' if s == 2 else 'white_plaster_02'), 'NhaDe%d' % s) for s, (f, w_, d_) in enumerate(((3, 4.0, 8.0), (2, 4.0, 8.0), (4, 4.0, 8.0), (2, 5.2, 8.0), (3, 3.6, 8.0)))]; W_ = (4.0, 4.0, 4.0, 5.2, 3.6)
    for r_, (u0, a_) in enumerate(((27, -90), (45, 90), (52, -90), (70, 90), (77, -90), (95, 90), (102, -90), (120, 90), (130, -90), (150, 90))):
        y = -2.0 if r_ < 4 else 14.0
        while y < 250:
            i = R.randrange(5); y += W_[i] / 2
            if R.random() > .13: th = math.degrees(math.atan(.0022 * min(y, 150))); twins([K[i]], float(cx(y)) + u0, y, a_ + th + R.gauss(0, .8), -6.05 - R.uniform(0, .25))
            y += W_[i] / 2 + .02
    T_ = [(float(cx(y)) + q, y, -6.1) for y, q in [(R.uniform(4, 260), R.choice((23.5, 41, 49, 66, 74, 91, 99, 116, 126, 145)) + R.uniform(-1.5, 1.5)) for _ in range(150)]]; tr = light_tree(); lit_up(tr, .5, (.72, .95, .52), .95, 1.0); scatter(T_, tr, (1.7, 3.3), None, 5, 4, 'Cay')
    W0 = [pole((float(cx(y)) + 21.5, y, -6), 8.0) for y in (6, 34, 62, 90, 118)]; wires([(W0[i][k], W0[i + 1][k]) for i in range(4) for k in range(0, 8, 2)], sag=.8)
    bank = lambda x, y, z, nz: (y > -8) & (y < 95) & (x < 25) & (z > -5.75) & ((z > -.92) | (x > cx(y))); rim = lambda x, y, z, nz: bank(x, y, z, nz) * ss(np.abs(x - cx(y)) + .34 * fb((x - cx(y)) * .5, y * .45, seed=3) + .16 * gn((x - cx(y)) * 3, y * 3, seed=4), 1.42, 2.15)
    blades(gd, 560000, (1.15, -6.0), rim, (.06, .19), wind=.38, wet=.35, seed=2)
    blades(gd, 60000, (1.15, -6.0), lambda x, y, z, nz: bank(x, y, z, nz) & (np.abs(x - cx(y)) > 2.3) & (fb(x * .55, y * .55, seed=21) > .16), (.22, .50), .0042, ((.020, .036, .010), (.10, .135, .036), (.24, .21, .09)), lean=.7, wind=.45, wet=.35, seed=3, name='CoCao')
    scatter(surface_points([gd], 70, 8, None, lambda p, n: 6 < p.y < 90 and abs(p.x - float(cx(p.y))) > 5 and -5.6 < p.z), protos('shrub_02', 'shrub_02_a_LOD1'), (.7, 1.5), None, 8, 5, 'Bui')
    # kilometre stone of the Red River dyke
    n = 14; w_, h_ = .21, .58; ar = [(-w_, -.25), (w_, -.25)] + [(w_ * math.cos(math.pi * i / n), h_ - .10 + .10 * math.sin(math.pi * i / n)) for i in range(n + 1)]; m_ = len(ar); X_, Y_ = 2.62, -2.7
    st = mesh('CotKm', [(x, y, z) for y in (-.08, .08) for x, z in ar], [tuple(range(m_)), tuple(range(2 * m_ - 1, m_ - 1, -1))] + [(i, m_ + i, m_ + (i + 1) % m_, (i + 1) % m_) for i in range(m_)], picture(__file__.rsplit('/blender/', 1)[0] + '/assets/paint/de_km.png', .6, wear=.55, bump=.2), uv=[((x + w_) / (2 * w_), max(.01, z / h_)) for x, z in ar] + [((x + w_) / (2 * w_), max(.01, z / h_)) for x, z in ar[::-1]] + [(.03, .3)] * (4 * m_)); st.location = (X_, Y_, .13); st.rotation_euler = (math.radians(-5), math.radians(4), math.radians(-14))
    tufts(gd, 60, 6, lambda p, n: .2 < math.hypot(p.x - X_, p.y - Y_) < .75, (.5, 1.0), name='CoKm')
    # what is left of the bridge
    old = set(bpy.data.objects); S_, _m = long_bien(n=6, gone=None, seed=2)
    for k in (2,):
        for o in list(S_[k].children): bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o not in old and not o.parent]: o.location += Vector((-372, 235, -5.0))
    S_[4].rotation_euler = [math.radians(a) for a in (5, 10, 1.5)]                                       # one span has come down, its far end lies in the river
    for i, (x, y, r_) in enumerate(((-8.5, 15, 70), (-15, 34, 20), (-6.8, 46, 110))): h = model('dead_tree_trunk_02', (x, y, -1.16), r_, 1.0); h.rotation_euler.x += math.radians((4, -5, 3)[i]); dz = -.24 * (i == 0); keys(h, 'location', [(0, (x, y, -1.16 + dz)), (SEC, (x + .2, y - 1.5 * SEC, -1.13 + dz))], ease=0)
    rain((40, 44, 17), (0, 18.5, -6.5), 26000, 9.5, 8, .9, alpha=.20)
    haze(230, 14, (.27, .31, .35), [(0, .55), (SEC, 4.9)], z0=-6, base=.16, patch=.5, strength=.55, size=90); shot('rise', 24, None, (1.15, -6.0, .55), (2.5, 60, -2.0), 4.35, ease=.14)
if SHOT == 'de02':                                                                                     # 1 unit = 1 cm
    light('day', SUNNY, rot=182 - 232, elev=47, azim=232, sun=7.5, k=4700, sky=.55, fill=.40, fog=0, air=False, exposure=.10, soft=.5)
    A0, B0, D0 = 15.5, 9.5, 13.0; SAT = ((-24, 9.5, 6.5, 4.4, 7), (23, -11, 7, 4.6, 7.5), (25, 10.5, 5.0, 3.6, 5.5), (-22, -11.5, 5.8, 3.9, 6), (-4, 18.5, 4.2, 2.8, 4), (6, -20, 4.6, 3.0, 4.5), (-39, -3, 4.5, 3.4, 5), (40, -1, 4.8, 3.6, 5))
    WAY = [((-13, 4), (-17, 8.5), (-19, 9)), ((14, -4), (17, -8), (18, -10)), ((13.5, 5), (18, 7), (21, 10)), ((-13, -5), (-17, -8), (-18, -11)), ((-3, 9), (-6, 13), (-4, 16.5)), ((4, -9), (3, -14), (5, -17.5)), ((-30, 8), (-35, 4), (-38, 0)), ((29, -10), (34, -8), (38, -4)), ((29, 11), (33, 6), (39, 2)), ((-24, 13), (-27, 20), (-24, 31)), ((-4, 21), (1, 25), (0, 32)), ((25, 14), (21, 20), (25, 32)), ((-26, -14), (-32, -20), (-30, -32)), ((9, -22), (15, -26), (14, -33)), ((-42, -5), (-46, -8), (-52, -8)), ((44, 0), (48, 3), (54, 2)), ((-18, -14), (-8, -16), (1, -19)), ((8, 18), (14, 15), (21, 12)), ((-1, 18), (4, 20), (8, 18))]
    def smoothen(P):
        P = np.array(P, 'f'); q = np.linspace(0, len(P) - 1, 30); return np.stack([np.interp(q, range(len(P)), P[:, k]) for k in (0, 1)], 1) + np.stack([gn(q * 1.3, P[0, 0], seed=1), gn(q * 1.3, P[0, 1], seed=2)], 1) * .9
    WAY = [smoothen(p) for p in WAY]; x = np.arange(-50, 50.1, .2); z = np.arange(-31, 31.1, .2); X, Z = np.meshgrid(x, z); rough = 1.5 * fb(X * .05, Z * .05) + .5 * fb(X * .2, Z * .2, seed=2) + .26 * fb(X * .8, Z * .8, seed=4, o=3); dep = np.zeros_like(X); hole = np.zeros_like(X)
    for c0, c1, a_, b_, d_ in ((0, 0, A0, B0, D0),) + SAT: e_ = np.sqrt(((X - c0) / a_) ** 2 + ((Z - c1) / b_) ** 2) + .09 * gn(X * .22, Z * .22, seed=5) + .03 * gn(X * .9, Z * .9, seed=6); dep = np.maximum(dep, d_ * np.sqrt(np.clip(1 - e_ ** 2, 0, 1))); hole = np.maximum(hole, ss(e_, 1.10, .95))
    for P in WAY:
        dd = np.full(X.shape, 99., 'f')
        for p, q in zip(P[:-1], P[1:]): w = q - p; s_ = np.clip(((X - p[0]) * w[0] + (Z - p[1]) * w[1]) / (w @ w + 1e-6), 0, 1); dd = np.minimum(dd, np.hypot(X - p[0] - s_ * w[0], Z - p[1] - s_ * w[1]))
        dd += .22 * gn(X * .7, Z * .7, seed=8); dep = np.maximum(dep, 2.1 * np.sqrt(np.clip(1 - (dd / 1.15) ** 2, 0, 1))); hole = np.maximum(hole, ss(dd, 1.5, 1.0))
    soil = stain(pbr('excavated_soil_wall', 9, (.62, .50, .40), bump=1.6, rough=(.45, .55), sat=.62), 'lot', (.105, .064, .040), .88, amount=.80, new=False); wl = field('ThanDe', X, dep + rough * (1 - .6 * hole), Z, soil); paintv(wl, 'lot', hole.ravel())
    def comb(name, c, r, seed, sub=6):
        o = ico(name, 1.0, sub, mat=stain(plain('VuonNam', (.30, .215, .135), .9, bump=1.0, bscale=5, smudge=.3), 'khe', (.055, .034, .020), .95, new=False)); n_ = len(o.data.vertices); p = np.zeros(n_ * 3, 'f'); o.data.vertices.foreach_get('co', p); p = p.reshape(-1, 3); q = p * np.array(r) * .62 + seed * 3.1; w = np.stack([gn(q[:, 0] * .5, q[:, 1] * .5, q[:, 2] * .5, k) for k in (1, 2, 3)], 1); q = q + w * .8; fold = np.abs(gn(q[:, 0], q[:, 1], q[:, 2], 7)) + .25 * np.abs(gn(q[:, 0] * 2.1, q[:, 1] * 2.1, q[:, 2] * 2.1, 8)); k_ = ss(fold, .03, .42)
        s_ = 1 + .11 * gn(p[:, 0] * 1.6, p[:, 1] * 1.6, p[:, 2] * 1.6, seed); p = p * np.array(r) * s_[:, None]; nn = p / np.linalg.norm(p, axis=1)[:, None]; p = p + nn * (k_ - 1)[:, None] * 1.15 + np.array(c); o.data.vertices.foreach_set('co', p.ravel()); o.data.update(); paintv(o, 'khe', 1 - k_); return o
    CB = [comb('Nam0', (-.5, 8.2, -2.2), (10.8, 4.6, 5.6), 1), comb('Nam1', (23, 5.4, -11.6), (4.6, 2.6, 2.7), 2, 5), comb('Nam2', (-24, 5.0, 8.8), (4.2, 2.4, 2.6), 3, 5), comb('Nam3', (-22, 4.4, -12.2), (3.6, 2.1, 2.2), 4, 5), comb('Nam4', (25, 4.0, 10), (3.1, 1.9, 2.0), 5, 5)]
    nod = [ico('Hat%d' % i, 1.0, 2, .25, i, plain('HatNam', (.86, .80, .66), .45, sss=.3)) for i in range(3)]
    for o in nod: o.hide_render = True
    scatter([(p + n * .06, n) for p, n in surface_points(CB, 900, 5, None, lambda p, n: n.y < .1)], nod, (.05, .12), 1, 10, 6, 'HatNam')
    # rootlets and stones in the cut
    L = []
    for i in range(70):
        p = Vector((R.uniform(-46, 46), 0, R.uniform(-14, 31))); d_ = Vector((R.gauss(0, .5), 0, -1)); pts = []; r_ = R.uniform(.035, .13)
        for k in range(26):
            d_ = (d_ + Vector((R.gauss(0, .28), 0, R.gauss(-.04, .16)))).normalized(); p = p + d_ * .55; i0 = min(max(int((p.x + 50) / .2), 0), X.shape[1] - 1); j0 = min(max(int((p.z + 31) / .2), 0), X.shape[0] - 1)
            if hole[j0, i0] > .4 and k > 4 and dep[j0, i0] > 3: pts.append(Vector((p.x, max(-.3, pts[-1].y - .02), p.z)) if pts else Vector((p.x, .5, p.z))); continue
            pts.append(Vector((p.x, float(rough[j0, i0] + dep[j0, i0]) - r_ * .6 - .12 * abs(math.sin(k * .7 + i)), p.z)))
        L.append((pts, [r_ * (1 - .85 * k / len(pts)) for k in range(len(pts))]))
    tubes('ReCon', L, 1.0, plain('ReCon', (.30, .20, .12), .8, bump=.5, bscale=30), 5)
    sr = [ico('Soi%d' % i, 1.0, 3, .5, i, pbr('rock_face_03', 4, (.80, .70, .58), bump=.5), flat=(1, .8, .75)) for i in range(4)]
    for o in sr: o.hide_render = True
    scatter([(p + n * -.12, n) for p, n in surface_points([wl], 230, 9, None, lambda p, n: hole[min(int((p.z + 31) / .2), X.shape[0] - 1), min(int((p.x + 50) / .2), X.shape[1] - 1)] < .1)], sr, (.14, .75), .6, 40, 7, 'Soi')
    # the termites: one mesh, every leg walking
    V, F, M_, LEG = [], [], [], []
    def ell(c, r, m, nu=9, nv=6):
        b = len(V)
        for j in range(nv + 1):
            for i in range(nu): a, h = 6.2832 * i / nu, math.pi * j / nv; V.append((c[0] + r[0] * math.cos(h), c[1] + r[1] * math.sin(h) * math.cos(a), c[2] + r[2] * math.sin(h) * math.sin(a))); LEG.append(0)
        for j in range(nv):
            for i in range(nu): F.append((b + j * nu + i, b + j * nu + (i + 1) % nu, b + (j + 1) * nu + (i + 1) % nu, b + (j + 1) * nu + i)); M_.append(m)
    def bar(p, q, r0, r1, m, leg):
        p, q = Vector(p), Vector(q); d_ = (q - p).normalized(); n1 = d_.orthogonal().normalized(); n2 = d_.cross(n1); b = len(V)
        for c, r in ((p, r0), (q, r1)):
            for i in range(4): a = 1.5708 * i; V.append(tuple(c + n1 * math.cos(a) * r + n2 * math.sin(a) * r)); LEG.append(leg)
        for i in range(4): F.append((b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i)); M_.append(m)
    ell((.185, 0, .080), (.082, .064, .052), 0); ell((.085, 0, .070), (.060, .044, .036), 1); ell((-.095, 0, .082), (.145, .074, .066), 2); HIP = [(0, 0, 0)]
    for s in (-1, 1):
        bar((.25, s * .025, .085), (.37, s * .075, .12), .007, .004, 0, 0); bar((.255, s * .02, .06), (.295, s * .004, .055), .012, .004, 3, 0)
        for j, (hx, dx) in enumerate(((.115, .07), (.080, .0), (.045, -.09))): HIP.append((hx, s * .035, .06)); n_ = len(HIP) - 1; bar(HIP[-1], (hx + dx * .55, s * .115, .115), .010, .008, 1, n_); bar((hx + dx * .55, s * .115, .115), (hx + dx, s * .185, .0), .008, .004, 1, n_)
    V = np.array(V, 'f'); LEG = np.array(LEG); HIP = np.array(HIP, 'f'); PH_ = np.array([0, 0, math.pi, 0, math.pi, 0, math.pi]); nv_ = len(V); TV, TF = [], []
    for o in [wl] + CB: b = len(TV); TV += [tuple(v.co) for v in o.data.vertices]; TF += [tuple(b + i for i in f.vertices) for f in o.data.polygons]
    TREE = BVHTree.FromPolygons(TV, TF); N_ = 330; ST_ = int(SEC * 30) + 2; OUTV = np.zeros((ST_, N_ * nv_, 3), 'f')
    for i in range(N_):
        rn = random.Random(i * 7 + 1); size = 1.25 * rn.uniform(.85, 1.1) * (1.55 if i % 11 == 0 else 1); sp = rn.uniform(1.3, 2.6) / (1.3 if i % 11 == 0 else 1); lane = i % 3 == 0; pts = []
        if lane:
            P = WAY[rn.randrange(len(WAY))]; P = P[::-1] if rn.random() < .5 else P; s0 = rn.uniform(0, .8); ln = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); off = rn.uniform(-.45, .45)
        else: ang = rn.uniform(0, 6.28); rr_ = math.sqrt(rn.random()); hx = [rr_ * 13.5 * math.cos(ang), -1.5 + rr_ * 7.0 * math.sin(ang)]; hd = rn.uniform(0, 6.28)
        for s in range(ST_):
            if lane: u_ = (s0 + sp * s / 30 / ln) * 29; k = min(int(u_), 28); q = P[k] + (P[k + 1] - P[k]) * (u_ - k); w = P[k + 1] - P[k]; w = w / (np.linalg.norm(w) + 1e-6); a, c = float(q[0] - w[1] * off), float(q[1] + w[0] * off)
            else: hd += .10 * math.sin(s * .13 + i) + rn.gauss(0, .05); hx[0] += math.cos(hd) * sp / 30; hx[1] += math.sin(hd) * sp / 30; a, c = hx
            h_ = TREE.ray_cast(Vector((a, -30, c)), Vector((0, 1, 0))); pts.append((tuple(h_[0]), tuple(h_[1])) if h_[0] else ((a, 0, c), (0, -1, 0)))
        p = np.array([q[0] for q in pts], 'f'); nn = np.array([q[1] for q in pts], 'f'); nn[nn[:, 1] > 0] *= -1; ker = np.ones(11) / 11
        p = np.stack([np.convolve(np.pad(p[:, k], 5, 'edge'), ker, 'valid') for k in range(3)], 1); nn = np.stack([np.convolve(np.pad(nn[:, k], 5, 'edge'), ker, 'valid') for k in range(3)], 1) + np.array([0, -.25, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None]
        fw = np.gradient(p, axis=0); fw -= (fw * nn).sum(1)[:, None] * nn; fw /= np.linalg.norm(fw, axis=1)[:, None] + 1e-6; sd = np.cross(nn, fw); ph = np.arange(ST_) / 30 * sp * 11 + i
        for s in range(ST_): an = np.sin(ph[s] + PH_[LEG]) * .42 * (LEG > 0); d_ = V - HIP[LEG]; q = V.copy(); q[:, 0] = HIP[LEG][:, 0] + d_[:, 0] * np.cos(an) - d_[:, 1] * np.sin(an) * np.sign(V[:, 1] + 1e-6) * -1; q[:, 2] += np.maximum(0, np.cos(ph[s] + PH_[LEG])) * .02 * (LEG > 0); q *= size; OUTV[s, i * nv_:(i + 1) * nv_] = p[s] + q[:, :1] * fw[s] + q[:, 1:2] * sd[s] + q[:, 2:] * nn[s]
    tm = cached('Moi', OUTV, [tuple(i * nv_ + k for k in f) for i in range(N_) for f in F]); [tm.data.materials.append(m) for m in (plain('MoiDau', (.42, .15, .028), .22, coat=.4, smudge=.1), plain('MoiNguc', (.62, .40, .18), .30, smudge=.1), plain('MoiBung', (.82, .68, .46), .28, coat=.3, sss=.25, smudge=.1), plain('MoiHam', (.06, .02, .01), .25))]; tm.data.polygons.foreach_set('material_index', M_ * N_)
    lamp('AREA', (-9, -24, 10), (0, 7, -2), 1500, 4300, 9, spec=.6); lamp('AREA', (13, -10, -9), (0, 9, -2), 260, 3400, 6, spec=.3)
    shot('push', 35, .10, (-2.0, -58, 2.2), (-1.0, 4.0, -.6), 36, focus=(-1, 4.0, -1.5), ease=.10)
if SHOT == 'de03':
    light('overcast', GREY, rot=40, elev=46, azim=296, sun=1.9, sky=.80, fill=.70, fog=.006, exposure=.25, soft=9)
    H0 = np.array([0, 3.6]); dv = np.array([-.42, -.9075]); lv = np.array([dv[1], -dv[0]]); mid = lambda a: .10 * np.sin(a * 1.25) * ss(a, .7, 1.8)
    def cut(a, b): dp = np.interp(a, (-.05, .04, .95, 1.5, 7), (0, .47, .27, .17, .13)); w = np.interp(a, (0, .5, 1.2, 7), (.24, .36, .25, .20)); q = np.abs(b - mid(a)) + .07 * gn(a * 4, b * 4, seed=3); return dp * ss(q, w + .11, w - .03) + .13 * np.exp(-((a - .86) ** 2 + (b - mid(a)) ** 2) / .05)
    def zt(x, y): z0 = .16 * np.log1p(np.exp(np.clip(np.asarray(y) / 3 / .16, -40, 40))); a = (x - H0[0]) * dv[0] + (y - H0[1]) * dv[1]; b = (x - H0[0]) * lv[0] + (y - H0[1]) * lv[1]; return z0 + .05 * fb(x * .9, y * .9) + .012 * fb(x * 6, y * 6, o=3, seed=5) - cut(a, b)
    ax = lambda lo, hi, a, b, s, g: np.concatenate([np.arange(lo, a, g), np.arange(a, b, s), np.arange(b, hi, g)]); X, Y = np.meshgrid(ax(-14, 14, -2.6, 1.6, .025, .25), ax(-5, 24, -2.2, 4.6, .025, .25)); Z = zt(X, Y); A_ = (X - H0[0]) * dv[0] + (Y - H0[1]) * dv[1]; B_ = (X - H0[0]) * lv[0] + (Y - H0[1]) * lv[1]
    gm = stain(pbr('brown_mud_leaves_01', 1.5, (.36, .30, .20), bump=1.0, wet=.10, moss=.25), 'bun', (.082, .046, .025), .60, new=False, noise_=.25); gd = field('ChanDe', X, Y, Z, gm); wet_ = ss(np.abs(B_ - mid(A_)) + .10 * gn(X * 3, Y * 3, seed=9), .78, .40) * ss(A_, -.62, -.25); paintv(gd, 'bun', wet_.ravel())
    ok = lambda p, n: abs((p.x - H0[0]) * lv[0] + (p.y - H0[1]) * lv[1] - float(mid((p.x - H0[0]) * dv[0] + (p.y - H0[1]) * dv[1]))) > .36 + .16 * noise.noise(p * 3) or (p.x - H0[0]) * dv[0] + (p.y - H0[1]) * dv[1] < -.10
    A2 = lambda x, y: (x - H0[0]) * dv[0] + (y - H0[1]) * dv[1]; B2 = lambda x, y: (x - H0[0]) * lv[0] + (y - H0[1]) * lv[1]; okv = lambda x, y, k=.0: (np.abs(B2(x, y) - mid(A2(x, y))) > .40 + k + .16 * gn(x * 3, y * 3, seed=2) + .16 * ss(A2(x, y), -.05, .35) * ss(A2(x, y), 2.4, 1.4)) | (A2(x, y) < -.12)
    blades(gd, 430000, (1.20, -.45), lambda x, y, z, nz: (np.abs(x) < 9) & (y > -1.1) & (y < 22) & okv(x, y), (.05, .16), .0028, far=2.8, wind=.22, wet=.30, seed=2)
    blades(gd, 46000, (1.20, -.45), lambda x, y, z, nz: (np.abs(x) < 9) & (y > .3) & (y < 22) & okv(x, y, .22) & (fb(x * .8, y * .8, seed=21) > .10), (.18, .42), .0034, ((.020, .036, .010), (.10, .135, .036), (.24, .21, .09)), far=2.8, lean=.7, wind=.3, wet=.30, seed=3, name='CoCao')
    tufts(gd, 700, 2, lambda p, n: abs(p.x) < 4.2 and -1.0 < p.y < 9 and ok(p, n), (.40, 1.0), (.88, 1.0, .58), tilt=18, val=1.45); scatter(surface_points([gd], 26, 5, None, lambda p, n: 6 < p.y < 20), protos('shrub_02', 'shrub_02_a'), (.6, 1.2), None, 8, 5, 'Bui'); scatter(surface_points([gd], 40, 6, None, lambda p, n: abs(p.x) < 3 and .5 < p.y < 6 and ok(p, n)), protos('fern_02'), (.5, .9), .5, 10, 6, 'Dx')
    dk = plain('Lo', (.012, .007, .004), .9); lo = ico('LoRo', 1.0, 3, .25, 3, dk); lo.scale = (.075, .03, .075); lo.location = (H0[0] - dv[0] * .015, H0[1] - dv[1] * .015, 1.02); lo.rotation_euler = (0, 0, math.atan2(lv[1], lv[0]))
    # the jet: each ring of water left the hole t - tau seconds ago and keeps the shape it left with
    RT = 60; S_ = int(SEC * RT) + 2; NR, NS_ = 64, 30; d3 = np.array([dv[0], dv[1], 0.]); l3 = np.array([lv[0], lv[1], 0.]); p0 = np.array([H0[0], H0[1], 1.02]) - d3 * .06; an = np.arange(NS_) / NS_ * 6.2832; grow = lambda te: .50 + .25 * ss(te, .1, 1.2) + .55 * ss(te, 1.35, 1.75); vel = lambda te: 3.0 * (1 + .07 * gn(te * 5, 3.3) + .12 * ss(te, 1.3, 1.7)); vz = lambda te: .35 + .22 * gn(te * 4, 7.7); side = lambda te: .10 * gn(te * 5, 1.1); OUTV = np.zeros((S_, NR * NS_, 3), 'f')
    def jet(te, tau): return p0 + d3 * (vel(te) * tau)[..., None] + l3 * (side(te) * tau)[..., None] + np.stack([0 * tau, 0 * tau, vz(te) * tau - 4.905 * tau ** 2], -1)
    for s in range(S_):
        t = s / RT; tau = np.linspace(0, .315, NR); te = t - tau; c = jet(te, tau); g_ = np.gradient(c, axis=0); g_ /= np.linalg.norm(g_, axis=1)[:, None]; up = np.cross(l3, g_); q = tau / .315; r_ = .031 * grow(te) * (1 + 1.15 * q ** 1.6); TE, AN = np.meshgrid(te, an, indexing='ij'); am = (.09 + .62 * q ** 1.3)[:, None]
        rr_ = r_[:, None] * (1 + am * (gn(np.cos(AN) * 1.5, np.sin(AN) * 1.5, TE * 15, 2) * .9 + gn(np.cos(AN) * 3.4, np.sin(AN) * 3.4, TE * 38, 4) * .65 + gn(np.cos(AN) * 7, np.sin(AN) * 7, TE * 80, 6) * .3)); OUTV[s] = (c[:, None, :] + (l3 * np.cos(AN)[..., None] * 1.05 + up[:, None, :] * np.sin(AN)[..., None]) * rr_[..., None]).reshape(-1, 3)
    mw = plain('NuocBun', (.215, .125, .066), .07, smudge=.05, sss=.35, coat=.3); F = [(i * NS_ + k, i * NS_ + (k + 1) % NS_, (i + 1) * NS_ + (k + 1) % NS_, (i + 1) * NS_ + k) for i in range(NR - 1) for k in range(NS_)]; cached('Voi', OUTV, F, mw, RT)
    # the run-off
    a = np.linspace(.42, 5.6, 230); b = np.linspace(-.30, .30, 34); AA, BB = np.meshgrid(a, b, indexing='ij'); m_ = mid(AA); XX = H0[0] + dv[0] * AA + lv[0] * (BB + m_); YY = H0[1] + dv[1] * AA + lv[1] * (BB + m_); ctr = zt(H0[0] + dv[0] * a + lv[0] * mid(a), H0[1] + dv[1] * a + lv[1] * mid(a)); ctr = np.minimum.accumulate(np.convolve(np.pad(ctr + .13 * np.exp(-(a - .86) ** 2 / .05), 8, 'edge'), np.ones(17) / 17, 'valid')) + .072; OUTV = np.zeros((S_, AA.size, 3), 'f')
    for s in range(S_):
        t = s / RT; imp = np.exp(-((AA - .90) ** 2 + BB ** 2 * 1.4) / .045) * grow(t); fl = AA - 1.7 * t; h = ctr[:, None] + .016 * gn(fl * 5, BB * 8, t * 1.5, 1) + .010 * gn(fl * 13, BB * 16, t * 2, 2) + .012 * gn(AA * 6, BB * 9, t * 3, 3) + imp * (.035 + .055 * gn(AA * 13, BB * 13, t * 11, 4) + .035 * gn(AA * 28, BB * 28, t * 17, 5)) - .03 * (BB / .3) ** 2; OUTV[s] = np.stack([XX, YY, h], -1).reshape(-1, 3)
    wm = stain(water('DongBun', ((.085, .046, .023), (.17, .096, .050)), .07, .35, .6, (dv[0] * 1.6, dv[1] * 1.6), 0, 2.2), 'bot', (.52, .40, .28), .45, new=False, noise_=1.0); o = cached('Suoi', OUTV, quads(230, 34), wm, RT); foam = np.exp(-((AA - .95) ** 2 * .7 + BB ** 2) / .05) * .85 + .35 * ss(np.abs(BB) + .1 * gn(AA * 3, BB * 3), .10, .24) * ss(AA, 3.5, .8); paintv(o, 'bot', np.clip(foam, 0, 1).ravel())
    def spray(i, t):
        P_ = .34 + .22 * ((i * .6180) % 1); n_ = math.floor((t + i * .7548) / P_); rn = random.Random(i * 1009 + n_); t0 = n_ * P_ - i * .7548; u_ = t - t0; r_ = rn.choice((.0025, .003, .004, .005, .008)) * (.55 + .35 * ss(t0, 0, 1.2) if t0 < 1.4 else 1.25)
        if i % 5 < 2:                                                                                   # torn off the jet
            ta = min(u_, .60); p = jet(np.array(t0), np.array(ta)); v_ = d3 * float(vel(np.array(t0))) + np.array([0, 0, float(vz(np.array(t0))) - 9.81 * ta]); j = np.array([rn.gauss(0, .24), rn.gauss(0, .24), rn.gauss(.06, .22)]); p = p + j * ta + l3 * rn.uniform(-.025, .025); v_ = v_ + j
        else: ta = u_; v0 = d3 * rn.gauss(.55, .55) + l3 * rn.gauss(0, .55) + np.array([0, 0, rn.uniform(.5, 1.9)]); p = p0 + d3 * .98 + l3 * rn.uniform(-.10, .10) + np.array([0, 0, -.31]) + v0 * ta - np.array([0, 0, 4.905 * ta * ta]); v_ = v0 - np.array([0, 0, 9.81 * ta])
        return p, v_, r_ if p[2] > float(zt(p[0], p[1])) + .02 and u_ < P_ - .02 else 0
    drops('Giot', spray, 620, mw, 60, .012)
    hs = [ico('Mieng%d' % i, .016 + .020 * R.random(), 3, .7, i, pbr('brown_mud_03', .35, (.62, .43, .28), bump=1.2, wet=.05, rough=(.35, .6))) for i in range(9)]
    for i, o in enumerate(hs): a_ = i / 9 * 6.2832 + R.gauss(0, .1); r_ = .066 + R.uniform(0, .03); o.location = (H0[0] + lv[0] * r_ * math.cos(a_) + dv[0] * .02, H0[1] + lv[1] * r_ * math.cos(a_) + dv[1] * .02, 1.02 + r_ * math.sin(a_))
    for i in range(12):                                                                                 # the lip gives way
        o = ico('Tang%d' % i, R.uniform(.018, .062), 3, .7, i + 20, hs[0].data.materials[0]); rn = random.Random(i); s0 = np.array([H0[0], H0[1], 1.16]) + l3 * rn.uniform(-.14, .14) + d3 * rn.uniform(0, .03); t0 = 1.34 + rn.uniform(0, .22); a0 = rn.uniform(.15, .6); w_ = [rn.uniform(-500, 500) for _ in range(3)]
        def fall(t, s0=s0, t0=t0, a0=a0, w_=w_):
            u_ = max(0, t - t0); T1 = .30; q = s0 + d3 * min(u_, T1) * a0 * 3 + np.array([0, 0, -4.905 * min(u_, T1) ** 2])
            if u_ > T1: q = q + d3 * (u_ - T1) * 1.2 + np.array([0, 0, -.10 * (u_ - T1) * 3])
            return tuple(q), [k * min(u_, .5) for k in w_]
        bake(o, fall)
    for x, y, r_, tx_ in ((-1.45, 2.7, 80, None),): bev(box('GachVo', (.21, .10, .06), (x, y, float(zt(x, y)) + .035), pbr('rust_coarse_01', .6, (.95, .55, .42), bump=.6, wet=.3), .006), .006).rotation_euler = (.12, .1, math.radians(r_))
    rain((9, 8, 5.5), (0, 5.0, -.2), 5000, 9, 5, .8, alpha=.12); shot('static', 50, 3.2, (1.20, -.45, 1.42), (-.22, 3.05, .90), 0, focus=(-.15, 3.2, .95))
if SHOT == 'de04':                                                                                     # the river in the street: water, foam, drops and floating things come from tools/flood.py
    import bed04 as B, json
    light('golden', DAWN, rot=162, elev=7, azim=17, sun=9.5, k=2900, sky=.62, fill=.42, fog=0, air=False, exposure=.10, soft=1.2)
    CA = __file__.rsplit('/', 1)[0] + '/cache'; J = json.load(open(CA + '/de04_float.json')); xs, ys = np.array(J['x'], 'f'), np.array(J['y'], 'f')
    ax = lambda *s: np.unique(np.round(np.concatenate([np.arange(a, b, g) for a, b, g in s]), 3))
    # ground: street, pavements, dyke with the raw earth of the breach
    U, Y = np.meshgrid(ax((-3.36, 3.361, .14)), ax((-66, 2.7, .2))); field('Duong', U, Y, B.bed(U, Y) + .02 * fb(U * .8, Y * .5) + .006 * fb(U * 5, Y * 5, seed=3), pbr('worn_asphalt', 3.4, (1.05, 1.02, .98), bump=1.0, wet=.45, puddle=.5, moss=.20, sat=.6))
    pv = stain(pbr('square_concrete_pavers', 1.8, (.74, .70, .62), bump=1.0, wet=.2, moss=.12, grime=.7, sat=.6), 'bun', (.115, .078, .048), .85, new=False, noise_=.5)
    for s in (-1, 1):
        U, Y = np.meshgrid(np.sort(s * ax((3.30, 3.37, .06), (3.4, 5.61, .11))), ax((-66, 2.2, .12))); mud = ss(.5 * fb(U * .9, Y * .5, seed=31) + .3 * gn(U * 3, Y * 3, seed=32) + .30 * ss(np.abs(U), 4.1, 5.5), .02, .30); he = field('He', U, Y, np.where(np.abs(U) < 3.32, -.05, .10 + .03 * fb(U * .9, Y * .6, seed=8) + .035 * mud), pv); paintv(he, 'bun', mud.ravel())
        blades(he, 52000, (.6, -16), lambda x, y, z, nz: (np.abs(x) > 3.4) & (fb(x * .9, y * .5, seed=31) + .45 * ss(np.abs(x), 4.2, 5.5) > .26), (.08, .42), .006, ((.030, .044, .014), (.115, .135, .042), (.25, .21, .10)), lean=.7, wet=.1, seed=6 + s, name='CoHe')
    X, Y = np.meshgrid(ax((-150, -26, 4), (-26, -14, .5), (-14, 14.01, .16), (14, 26, .5), (26, 151, 4)), ax((1.0, 4.4, .2), (4.4, 40, .16), (40, 62, 1.0))); b = B.breach(X, Y); raw = np.clip(b * 6, 0, 1); Z = B.bed(X, Y) - .012 * (Y < 2.9) + (.10 * fb(X * .35, Y * .35) + .05 * gn(X * 1.6, Y * 1.6)) * ss(Y, 3, 7) * (1 - raw) + raw * (.16 * fb(X * 1.3, Y * 1.3, seed=5) + .05 * fb(X * 6, Y * 6, seed=6)) * ss(Y, 5, 8)
    soil = stain(stain(pbr('leafy_grass', 2.6, (.17, .20, .09), bump=1.0, wet=.15, sat=.8), 'dat', (.105, .050, .022), .85, new=False, noise_=.35), 'lop', (.060, .034, .020), .7, new=False, noise_=.5); gd = field('De', X, Y, Z, soil); paintv(gd, 'dat', raw.ravel()); paintv(gd, 'lop', (raw * ss(np.sin(Z * 7.5 + .6 * fb(X * .4, Y * .4)), .2, .8) * .7).ravel())
    for s in (-1, 1):                                                                                   # the road on the crest, broken off at the gap
        U, Y = np.meshgrid(s * ax((7.0, 14, .12), (14, 150, 3)), ax((21.3, 26.21, .16))); b = B.breach(U, Y); field('MatDe', U, Y, np.where(b > .10 + .10 * gn(U * 2.1, Y * 2.1, seed=4), -9.0, 5.93 + .03 * fb(U * .6, Y * .6)), pbr('worn_asphalt', 3.4, (1.15, 1.12, 1.05), bump=1.0, moss=.5, sat=.5), flip=s < 0)
    keep = lambda x, y, z, nz: (y > 5.2) & (y < 30) & (np.abs(x) < 60) & (B.breach(x, y) < .02) & ~((y > 21.2) & (y < 26.3)); blades(gd, 230000, (0, -4), keep, (.16, .42), .010, wind=.4, wet=.2, seed=2, far=14); scatter(surface_points([gd], 60, 8, None, lambda p, n: 6 < p.y < 20 and 11.5 < abs(p.x) < 60 and p.z > .4), protos('shrub_02', 'shrub_02_a_LOD1'), (.9, 1.9), None, 8, 5, 'Bui')
    # the houses of the bed: the same lots the water runs round
    P_ = ((1.0, .90, .72), (.66, .80, .76), (.95, .70, .56), (.78, .80, .78), (.96, .86, .52)); D_ = ((3, 4.0), (2, 4.0), (4, 4.0), (2, 5.2), (3, 3.6)); S0 = []
    def house(s): h_ = tube_house(age=.92, w=D_[s][1], d=8.0, floors=D_[s][0], paint=P_[s], seed=s + 3, number=False, tank=s % 2 == 0, tex='yellow_plaster' if s in (2, 4) else 'white_plaster_02'); return h_
    K = [fuse(lambda s=s: house(s), 'NhaDe%d' % s) for s in range(5)]; bpy.context.view_layer.update()
    lf = [leaf_spray('Leo%d' % i, leaf_mat('LaLeo', (.060, .125, .022), (.17, .26, .05)), 15, .10, .62, i, .75, .46) for i in range(5)]; [setattr(o, 'hide_render', True) for o in lf]; W_ = []; roof = []
    for s, yc, w, back, k in B.lots():
        if yc < -62: continue
        X_ = s * (B.FRONT + back); twins([K[k]], X_, yc, -90 * s, -.02); H_ = 3.4 + 3.15 * (D_[k][0] - 1)
        for _ in range(int(95 * w)):                                                                    # creepers hang from the roofs in sheets, thin towards the ground
            q, z = R.uniform(-w / 2, w / 2), R.uniform(.6, H_ + .5); m = noise.noise(Vector((s * 9.1, (yc + q) * .42, z * .30))) + .34 * (z / H_) - .05
            if m > .10: W_.append(((X_ - s * R.uniform(.04, .30), yc + q, z), (-s, R.gauss(0, .3), .25)))
        for _ in range(int(26 * w)): roof.append(((X_ + s * R.uniform(-.25, 2.5), yc + R.uniform(-w / 2, w / 2), H_ + R.uniform(.1, .7)), (-s * .4, 0, 1)))
    scatter(W_, lf, (.8, 1.7), .8, 26, 4, 'DayLeo'); scatter(roof, lf, (1.0, 2.0), .3, 40, 6, 'Mai')
    tr = light_tree(); lit_up(tr, .5, (.72, .95, .52), .95, 1.0); tv = light_tree((18000, 90000), 'cay_vua'); lit_up(tv, .5, (.72, .95, .52), .95, 1.0); scatter([(x, y, -.05) for x, y, r in B.TREES[:2]], tv, (1.5, 1.8), None, 3, 4, 'CayPho'); scatter([(s * R.uniform(6.2, 10), y, R.choice((6.6, 9.7))) for s in (-1, 1) for y in (-3, -9, -15, -22, -28)], tv, (.42, .75), None, 6, 7, 'CayMai')
    scatter([(s * R.uniform(24, 90), R.uniform(-4, 3), 0) for s in (-1, 1) for _ in range(14)], tr, (1.7, 2.9), None, 5, 8, 'CayDe'); W0 = [pole((x, y, 0), 8.0) for x, y in B.POLES] + [pole((3.85, -62, 0), 8.0)]; wires([(W0[0][k], W0[1][k]) for k in range(0, 8, 2)] + [(W0[1][k], W0[2][k]) for k in range(0, 8, 2)], sag=1.1)
    # the river outside, up to the far bank
    wm = water('SongDo', ((.070, .040, .023), (.150, .090, .054)), .10, 1.5, .9, (.1, -4.6), 0, 1.5, .9); next(q for q in wm.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['IOR'].default_value = 1.26
    for n_, a, b_ in (('SongXa', (-700, 700), (43.6, 900)), ('SongT', (-700, -12.7), (26.5, 43.7)), ('SongP', (12.7, 700), (26.5, 43.7))): U, Y = np.meshgrid(np.linspace(*a, 40), np.linspace(*b_, 30)); field(n_, U, Y, U * 0 + B.RIVER, wm)
    backwoods(520, 640, 90, 3, (4.5, 8.0), 420, 4.6)
    # the flood itself
    A_ = np.load(CA + '/de04_water.npy'); XX, YY = np.meshgrid(xs, ys); F_ = np.empty(A_.shape + (3,), 'f'); F_[..., 0] = XX; F_[..., 1] = YY; F_[..., 2] = A_; wf = wm.copy(); nt = wf.node_tree; t = T(nt); bs = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED')
    im = bpy.data.images.load(CA + '/de04_foam/0001.jpg'); im.source = 'SEQUENCE'; im.colorspace_settings.name = 'Non-Color'; q = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeNewGeometry').outputs['Position']); dx = float(xs[1] - xs[0]); uv = t('ShaderNodeCombineXYZ', X=t.math('DIVIDE', t.math('SUBTRACT', q.outputs['X'], float(xs[0]) - dx / 2), float(xs[-1] - xs[0]) + dx), Y=t.math('DIVIDE', t.math('SUBTRACT', q.outputs['Y'], float(ys[0]) - dx / 2), float(ys[-1] - ys[0]) + dx))
    tx = t('ShaderNodeTexImage', Vector=uv); tx.image = im; tx.extension = 'EXTEND'; tx.interpolation = 'Cubic'; tx.image_user.frame_duration = len(A_); tx.image_user.frame_start = 1; tx.image_user.use_auto_refresh = True
    mp = t('ShaderNodeMapping', Vector=t('ShaderNodeNewGeometry').outputs['Position']); dv_ = mp.inputs['Location'].driver_add('default_value', 1).driver; dv_.type = 'SCRIPTED'; dv_.expression = '5.0*frame/%d' % FPS; n1 = t('ShaderNodeTexNoise', Vector=mp, Scale=5.5, Detail=8.0, Roughness=.68).outputs[0]; n2 = t('ShaderNodeTexNoise', Vector=mp, Scale=1.3, Detail=5.0, Roughness=.6).outputs[0]; f = t.math('MULTIPLY', t.ramp(t.math('SUBTRACT', t.math('MULTIPLY', tx.outputs[0], 1.30), t.math('ADD', t.math('MULTIPLY', n1, .75), t.math('MULTIPLY', n2, .55))), .10, .62), .92); fc = t.mix(t.ramp(n1, .36, .66), (.23, .150, .092), (.56, .45, .34))
    for nm, new in (('Base Color', fc), ('Roughness', .55)): s_ = bs.inputs[nm]; src = s_.links[0].from_socket if s_.links else (tuple(s_.default_value)[:3] if nm == 'Base Color' else s_.default_value); nt.links.new(t.mix(f, src, new, 'MIX') if nm == 'Base Color' else t.fmix(f, src, new), s_)
    nb = t('ShaderNodeBump', Strength=1.0, Distance=.45, Height=t.math('MULTIPLY', t.math('ADD', n1, t.math('MULTIPLY', n2, 1.4)), f)); ns_ = bs.inputs['Normal']; (nt.links.new(ns_.links[0].from_socket, nb.inputs['Normal']) if ns_.links else None); nt.links.new(nb.outputs[0], ns_)
    o = cached('Lu', F_.reshape(len(A_), -1, 3), quads(*A_.shape[1:]), wf, 60); o.visible_shadow = False
    # drops: every one flies its own parabola, slots are used again
    Q = np.load(CA + '/de04_drops.npz')['d']; Q = Q[(np.abs(Q[:, 1]) < 13) & (Q[:, 2] < 26) & (Q[:, 0] > -1.0)]; Q = Q[np.argsort(Q[:, 0])]; life = np.minimum(1.1, (Q[:, 6] + np.sqrt(Q[:, 6] ** 2 + 2 * 9.81 * .35)) / 9.81); free = []; slot = np.zeros(len(Q), int)
    for i in range(len(Q)):
        for j, e_ in enumerate(free):
            if e_ < Q[i, 0]: slot[i] = j; free[j] = Q[i, 0] + life[i]; break
        else: slot[i] = len(free); free.append(Q[i, 0] + life[i])
    oc = np.array(OCTA[0], 'f'); S_ = int(SEC * 60) + 2; D3 = np.full((S_, len(free), 6, 3), -40.0, 'f'); print('CNTDROP', len(Q), 'slots', len(free))
    for s in range(S_):
        a = s / 60 - Q[:, 0]; i = np.nonzero((a >= 0) & (a < life))[0]; a = a[i, None]; p = Q[i, 1:4] + Q[i, 4:7] * a - np.array([0, 0, 4.905]) * a * a; v_ = Q[i, 4:7] - np.array([0, 0, 9.81]) * a; r_ = 1.35 * Q[i, 7] * np.minimum(1, (life[i] - a[:, 0]) / .12); D3[s, slot[i]] = p[:, None] + oc[None] * r_[:, None, None] + ((oc @ v_.T).T / (np.linalg.norm(v_, axis=1)[:, None] + 1e-6))[..., None] * v_[:, None] * .010
    cached('Giot', D3.reshape(S_, -1, 3), [tuple(i * 6 + k for k in f_) for i in range(len(free)) for f_ in OCTA[1]], plain('GiotBun', (.52, .41, .30), .2, sss=.6), 60)
    # what it carries
    wd = pbr('worn_planks', .9, (.62, .50, .38), bump=.6, wet=.6); gr = pbr('worn_planks', .9, (.30, .55, .46), bump=.6, wet=.5); PR = []
    def lay_(o, dz=0.0): o.location = (0, 0, 0); return o
    PR = [lambda i: box('Van', (2.3, .20, .05), (0, 0, 0), wd), lambda i: box('Cua', (.86, 2.05, .05), (0, 0, 0), gr), lambda i: tubes('Khuc', [([(-1.5, 0, 0), (-.5, .06, .03), (.6, -.04, 0), (1.6, .05, .05)], [.17, .16, .14, .10])], 1.0, wd, 8), lambda i: corrugated('Ton', .85, 1.9, pbr('rust_coarse_01', .7, (1.0, .72, .55), bump=.5, wet=.4)), lambda i: box('Xa', (3.2, .12, .12), (0, 0, 0), wd)]
    for i, b_ in enumerate(J['bits']):
        if i % 7 in (5, 6): o = bpy.data.objects.new('CayTroi', R.choice(list(tr.objects)).data); bpy.context.scene.collection.objects.link(o); k_ = R.uniform(.34, .60)
        else: o = PR[i % 7](i); k_ = 1.0
        T3 = b_['track']; at = b_['at']; tilt = 82 if i % 7 in (5, 6) else 0; ph = R.uniform(0, 6)
        def ride(t_, T3=T3, at=at, tilt=tilt, ph=ph, k_=k_, i=i):
            j = t_ * 60 - at; n_ = min(max(int(j), 0), len(T3) - 1); m_ = min(n_ + 1, len(T3) - 1); f_ = min(max(j - n_, 0), 1); a = [p_ + (q_ - p_) * f_ for p_, q_ in zip(T3[n_], T3[m_])]; w5 = math.radians(a[3]); sl = (a[4] * math.cos(w5) + a[5] * math.sin(w5), -a[4] * math.sin(w5) + a[5] * math.cos(w5)); z_ = a[2] - .02 + .04 * math.sin(t_ * 5 + ph); return (a[0], a[1], z_ if j >= 0 else -30.0), (tilt + math.degrees(math.atan(sl[1])) + 7 * math.sin(t_ * 4.1 + ph), -math.degrees(math.atan(sl[0])) + 8 * math.sin(t_ * 3.3 + ph * 2), a[3]), k_
        bake(o, ride, 30, True)
    # spray hanging in the low sun
    for i, (x, y, z, t0, r_, d_) in enumerate(((-5, 13, 2.0, -1.2, 4.6, .16), (5, 15, 2.2, -1.0, 4.8, .16), (0, 8, 1.6, -.9, 4.2, .14), (-7.5, 2.6, 1.4, -.35, 2.8, .34), (7.2, 2.6, 1.5, -.25, 3.0, .34), (0, -4, 1.0, .55, 3.0, .20), (-6.4, 3.0, 1.8, 1.4, 3.0, .26), (6.6, 3.2, 1.8, 1.7, 3.0, .26))): puff((x, y, z), t0, r_, d_ * 2.6, (.92, .84, .74), 6.0, .7, .9, i)
    billow((0, -13, .5), (12.5, 8, 3.6), 1.35, .34, (.92, .84, .74), 2.6, 1.7, 5, .8, .5); billow((0, -23, .4), (12.0, 9, 3.4), 2.55, .22, (.92, .84, .74), 2.8, 1.7, 8, .8, .5)      # torn spray over the running front (single puffs read as white balls)
    haze(520, 14, (.50, .47, .46), [(0, 2.6), (SEC, 7.5)], z0=0, to=(7, 17), glow=(1.0, .56, .24), base=.05, patch=.4, strength=.42, size=70)
    c, tg, fo = shot('static', 24, None, (.6, -16, 2.6), (.1, 14, 2.9)); keys(c, 'location', [(0, (.6, -16, 2.6)), (SEC * .5, (.8, -28.5, 4.3)), (SEC, (1.0, -40, 7.6))], ease=.06); keys(tg, 'location', [(0, (.1, 14, 3.1)), (SEC, (-.1, -10, 1.6))], ease=.10)
if SHOT == 'de05':                                                                                     # nine hundred years of earth: the dyke cut open, a layer for every dynasty, the river higher each time
    light('golden', SUNNY, rot=182 - 238, elev=27, azim=238, sun=9.5, k=4200, sky=.70, fill=.45, fog=0, air=False, exposure=.10, soft=1.0)
    src_ = open(__file__.rsplit('/', 1)[0] + '/dat.py').read(); exec(src_[src_.index('soil = lambda'):src_.index('def over')])
    Tk = (.95, 3.20, 3.82, 4.50, 5.28); DU = (1.0, .62, .62, .62, .62); Hk = (0, 2.7, 4.3, 5.9, 7.4, 8.9); Ck = (0, 1.5, 1.7, 1.9, 2.1, 2.4); Mk = (0, 0, .3, .6, .9, 1.2); Fk = (-.7, -.2, .5, 1.3, 2.1, 2.9); Wk = (-.35, 1.7, 3.2, 4.7, 6.1, 7.5); NF = int(SEC * 30) + 2
    cx = lambda y: np.where(np.asarray(y) < 150, -.0011 * np.maximum(y, 0) ** 2, -24.75 - .33 * (np.asarray(y) - 150)); sp_ = lambda q, k: k * np.log1p(np.exp(np.clip(q / k, -40, 40)))
    def stage(k, u, y):
        g = Fk[k] * (1 - ss(u, -3, 3)) - 5.2 * ss(-u, 17, 30) + .08 * fb(u * .3, y * .3, seed=2); d = Hk[k] - np.maximum(0, np.abs(u - Mk[k]) - Ck[k]) / 1.4 + .09 * fb(u * .4, y * .4, seed=k) + .03 * gn(u * 2.1, y * 2.1, seed=k); return g if k == 0 else g + sp_(d - g, .2)
    def grown(u, y):
        S = [stage(0, u, y)]; [S.append(np.maximum(S[-1], stage(k, u, y))) for k in range(1, 6)]; return S
    grow = lambda k, y, t: ss(t - np.asarray(y) / 110, Tk[k - 1], Tk[k - 1] + DU[k - 1]); at_ = lambda S, y, t: S[0] + sum((S[k] - S[k - 1]) * grow(k, y, t) for k in range(1, 6))
    u = np.concatenate([[-900, -400, -160, -90], np.arange(-60, -34, 3), np.arange(-34, -18, .8), np.arange(-18, 18, .2), np.arange(18, 40, .6), np.arange(40, 80, 4), [100, 160, 300, 700, 1500]]); ys = [0.0]
    while ys[-1] < 900: ys.append(ys[-1] + .22 + ys[-1] * .035)
    U, Y = np.meshgrid(u, np.array(ys)); S = grown(U, Y); A_ = np.empty((NF,) + U.shape + (3,), 'f'); A_[..., 0] = cx(Y) + U; A_[..., 1] = Y
    for f in range(NF): A_[f, ..., 2] = at_(S, Y, f / 30)
    gm = pbr('leafy_grass', 2.6, (.34, .40, .15), bump=1.0, sat=.95); nt = gm.node_tree; t = T(nt); b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); s_ = b.inputs['Base Color']; tv = t('ShaderNodeValue'); drive(tv.outputs[0], 'frame/%d' % FPS); yy = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeNewGeometry').outputs['Position']).outputs['Y']; ta = t.math('SUBTRACT', tv.outputs[0], t.math('DIVIDE', yy, 110.0)); raw = 0.0
    for a, d in zip(Tk, DU): raw = t.math('MAXIMUM', raw, t.math('MULTIPLY', t.ramp(ta, a, a + .12), t.ramp(ta, a + d + .25, a + d + 1.0, 1.0, 0.0)))
    ns = t('ShaderNodeTexNoise', Scale=.9, Detail=7.0, Roughness=.65, Vector=t('ShaderNodeNewGeometry').outputs['Position']).outputs[0]; nt.links.new(t.mix(t.math('MULTIPLY', raw, t('ShaderNodeAttribute', dict(attribute_name='doi')).outputs['Fac']), s_.links[0].from_socket, t.mix(t.ramp(ns, .35, .65), (.105, .055, .028), (.235, .135, .070))), s_)
    gd = cached('De', A_.reshape(NF, -1, 3), quads(*U.shape), gm, 30); paintv(gd, 'doi', ss(S[5] - S[0], .1, .5).ravel())
    v = np.linspace(-1.9, 1.9, 12); V2, Y2 = np.meshgrid(v, np.array(ys)); R2 = np.empty((NF,) + V2.shape + (3,), 'f'); R2[..., 0] = cx(Y2) + Mk[5] + V2; R2[..., 1] = Y2; S2 = grown(Mk[5] + V2, Y2)
    for f in range(NF): R2[f, ..., 2] = at_(S2, Y2, f / 30) + np.where(f / 30 - Y2 / 110 > Tk[4] + .45, .05, -3.0)
    cached('DuongDe', R2.reshape(NF, -1, 3), quads(*V2.shape), pbr('worn_asphalt', 3.6, (1.1, 1.08, 1.02), bump=.8), 30)
    # the cut: natural ground, then one band of earth for every age, a dark line of old turf on top of each
    uc = u[(u > -62) & (u < 60)]; Z0 = O0 = uc * 0; Sc = grown(uc, O0); fr = np.linspace(0, 1, 70)[:, None]; ZZ = -15 + (Sc[0] + 15) * fr; UU = np.broadcast_to(uc, ZZ.shape); De = Sc[0] - ZZ + .22 * fb(UU * .10, ZZ * .5, seed=9)
    C, r_ = layers(De, [(0, (.060, .040, .022), 0), (.35, (.165, .098, .050), .02), (1.5, (.235, .165, .095), -.05), (2.1, (.130, .080, .045), .03), (3.4, (.120, .098, .072), 0), (4.4, (.215, .130, .066), .04), (6.0, (.110, .078, .052), -.04), (7.2, (.180, .115, .064), .02), (12, (.14, .09, .05), 0), (30, (.14, .09, .05), 0)])
    g_ = C.mean(-1, keepdims=True); tint(field('Dat', UU, -.05 * fb(UU * .6, ZZ * .8, seed=3) - r_, ZZ, soil(3.2, bump=1.0)), (g_ + (C - g_) * .72) * (.92 - .035 * np.clip(-ZZ, 0, 12))[..., None])
    BM = [pbr('red_laterite_soil_stones', 2.4, (1.5, 1.9, 2.0), bump=1.0), pbr('brown_mud_dry', 3.0, (1.25, 1.20, 1.25), bump=1.0), pbr('excavated_soil_wall', 3.0, (.95, 1.15, 2.0), bump=1.0), pbr('brown_mud_dry', 2.2, (1.60, 1.75, 2.2), bump=1.0), pbr('brown_mud_03', 2.6, (1.7, 1.8, 2.1), bump=1.0)]
    for k in range(1, 6):
        lo, hi = Sc[k - 1], Sc[k]; B5 = np.empty((NF, 8, len(uc), 3), 'f'); q = np.concatenate([np.linspace(0, 1, 6), [1, 1]])[:, None]; B5[..., 0] = uc; B5[..., 1] = -.03 * k - .05 * fb(uc * .7, q * 2, seed=k)
        for f in range(NF): tp = lo + (hi - lo) * float(grow(k, 0, f / 30)); th = tp - lo; m = np.minimum(.13, th * .4); z = lo + (th - m) * q; z[6] = tp - m * .7; z[7] = tp; B5[f, ..., 2] = z
        o = cached('Lop%d' % k, B5.reshape(NF, -1, 3), quads(8, len(uc)), stain(BM[k - 1], 'mun', (.030, .022, .013), .95, amount=.9), 30); paintv(o, 'mun', np.repeat([0, 0, 0, 0, 0, 0, 1, 1], len(uc)))
    # the river, a little higher after every layer
    lv = lambda t_: Wk[0] + sum((Wk[k] - Wk[k - 1]) * ss(t_, Tk[k - 1] + .15, Tk[k - 1] + DU[k - 1] + .5) for k in range(1, 6)); rm_ = water('SongCo', ((.160, .084, .047), (.225, .124, .073)), .34, 1.2, .75, (.1, 1.2), 0, 1, .9); next(q for q in rm_.node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['IOR'].default_value = 1.18; uw = np.array([-900, -500, -250, -120, -60, -40, -28, -20, -14, -9, -4, 1.0]); U3, Y3 = np.meshgrid(uw, np.array(ys)); W3 = np.empty((NF,) + U3.shape + (3,), 'f'); W3[..., 0] = cx(Y3) + U3; W3[..., 1] = Y3
    for f in range(NF): W3[f, ..., 2] = lv(f / 30 - Y3 / 110)
    cached('SongHong', W3.reshape(NF, -1, 3), quads(*U3.shape), rm_, 30)
    ul = uc[uc < .3]; Sl = [s[uc < .3] for s in Sc]; W5 = np.empty((NF, 9, len(ul), 3), 'f'); W5[..., 0] = ul; W5[..., 1] = -.16
    for f in range(NF): bt = at_(Sl, 0, f / 30); W5[f, ..., 2] = bt + np.maximum(float(lv(f / 30)) - bt, 0) * np.linspace(0, 1, 9)[:, None]
    wc = plain('NuocCat', (.2, .12, .07), .12, coat=.4); n_ = wc.node_tree; t = T(n_); b = next(q for q in n_.nodes if q.type == 'BSDF_PRINCIPLED'); wv = t('ShaderNodeValue'); ps_ = t('ShaderNodeNewGeometry').outputs['Position']; dz = t.math('SUBTRACT', wv.outputs[0], t('ShaderNodeSeparateXYZ', Vector=ps_).outputs['Z'])
    for f in range(NF): wv.outputs[0].default_value = float(lv(f / 30)); wv.outputs[0].keyframe_insert('default_value', frame=1 + f / 30 * FPS)
    n4 = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=ps_, Scale=.55, Detail=5.0); drive(n4.inputs['W'], 'frame/%d*0.35' % FPS); dq = t.math('ADD', dz, t.math('MULTIPLY', t.math('SUBTRACT', n4.outputs[0], .5), 2.2)); t.put(b, 'Base Color', t.mix(t.ramp(dq, 0, 4.2), (.300, .180, .100), (.110, .064, .038))); cached('CatNuoc', W5.reshape(NF, -1, 3), quads(9, len(ul)), wc, 30).visible_shadow = False
    # the city behind it: tiled roofs for eight centuries, tube houses today
    tile, pl, wd = pbr('clay_roof_tiles_02', 2.2, (.74, .62, .54), bump=1.2, moss=.10, sat=.72, grime=.5), pbr('worn_mossy_plasterwall', 2.6, (1.1, 1.02, .90)), pbr('worn_planks', 1.6, (.50, .34, .24))
    def old(s):
        w, d, h = ((6.4, 6.6, 2.5), (9.5, 7.4, 2.8), (5.2, 6.0, 2.3))[s]; a = d / 2 + .75; r = (2.1, 2.5, 1.9)[s]; g = math.degrees(math.atan2(r, a)); l = math.hypot(a, r) + .1; box('Tuong', (w, d, h), (0, 0, h / 2), pl); mesh('Hoi', [(x, y, z) for x in (-w / 2, w / 2) for y, z in ((-d / 2, h), (d / 2, h), (0, h + r * d / (2 * a)))], [(0, 2, 1), (3, 4, 5)], pl)
        boxes('Mai', [((w + 1.3, l, .17), (0, -a / 2, h - .28 + r / 2 + .15), (g, 0, 0)), ((w + 1.3, l, .17), (0, a / 2, h - .28 + r / 2 + .15), (-g, 0, 0)), ((w + 1.4, .34, .36), (0, 0, h + r - .05), (0, 0, 0))], tile); n = int(w / 1.5); boxes('Cua', [((1.05, .08, 1.9), (-w / 2 + (i + .5) * w / n, -d / 2 - .03, .98), (0, 0, 0)) for i in range(n)] + [((.16, .16, h - .1), (-w / 2 + i * w / n, -d / 2 - .62, h / 2 - .05), (0, 0, 0)) for i in range(n + 1)], wd)
    KO = [fuse(lambda s=s: old(s), 'NhaCo%d' % s) for s in range(3)]; KN = [fuse(lambda s=s, f=f, w=w: tube_house(age=.12, w=w, d=9.0, floors=f, paint=((1.0, .88, .62), (.62, .80, .74), (.98, .74, .60), (.86, .88, .90))[s], seed=s + 5, number=False, tank=True, tex='yellow_plaster' if s % 2 == 0 else 'white_plaster_02'), 'NhaMoi%d' % s) for s, (f, w) in enumerate(((4, 4.0), (5, 4.2), (3, 4.6), (6, 4.4)))]
    def rise(L, x, y, t0, t1=None):
        for c in L:
            sx, sy, sz = c.scale; z = c.location.z; ks = [(0, (sx, sy, sz))] if t0 < 0 else [(0, (.0001,) * 3), (t0, (.0001,) * 3), (t0 + .02, (sx, sy, .02)), (t0 + .4, (sx, sy, sz))]
            if t1: ks += [(t1, (sx, sy, sz)), (t1 + .3, (sx, sy, .002)), (t1 + .31, (.0001, .0001, .0001))]
            if len(ks) > 1: keys(c, 'scale', ks)
    rh = random.Random(4); cells = [(20.5 + i * 8.6 + rh.uniform(-1.0, 1.0), 6.4 + j * 10.5 + rh.uniform(-1.4, 1.6)) for j in range(15) for i in range(6)]
    for x, y in cells:
        if y > 70 and rh.random() < .3: continue
        b_ = -1 if rh.random() < .42 else rh.choice(Tk[1:4]) + rh.uniform(0, .4); X_ = float(cx(y)) + x; rise(twins([KO[rh.randrange(3)]], X_, y, rh.choice((0, 0, 90, -90, 180)) + rh.uniform(-5, 5), -.05), X_, y, b_, Tk[4] + y / 110)
        ro = rh.choice((-90, -90, 0)); rise(twins([KN[rh.randrange(4)]], X_, max(y - (1.5 if ro else 4.0), 3.4 if ro else 1.4), ro + rh.uniform(-2, 2), -.05, rh.uniform(.9, 1.05)), X_, y, Tk[4] + .16 + y / 110 + rh.uniform(0, .12))
    tw = boxes('ThapBaoThien', [q for i in range(11) for q in ((((7.4 - i * .5), (7.4 - i * .5), 3.0 - i * .1), (0, 0, i * 3.0 - .05 * i * i + 1.5), (0, 0, 0)), ((9.8 - i * .56, 9.8 - i * .56, .38), (0, 0, (i + 1) * 3.0 - .05 * (i + 1) ** 2), (0, 0, 0)), ((1.5, 7.6 - i * .5, 1.9), (0, 0, i * 3.0 - .05 * i * i + 1.3), (0, 0, 0)), ((7.6 - i * .5, 1.5, 1.9), (0, 0, i * 3.0 - .05 * i * i + 1.3), (0, 0, 0)))] + [((1.1, 1.1, 5.0), (0, 0, 29.5), (0, 0, 0))], pbr('old_sandstone_02', 3.0, (.78, .60, .46), sat=.7, streaks=.5)); tw.location = (float(cx(150)) + 46, 150, 0); rise([tw], 0, 0, -1, Tk[4] + 1.2)
    tr = light_tree(); lit_up(tr, .6, (.80, 1.05, .55), 1.0, 1.25); scatter([(float(cx(y)) + x, y, -.05) for x, y in [(rh.uniform(17, 72), rh.uniform(2, 170)) for _ in range(120)]], tr, (.9, 1.7), None, 4, 5, 'CayPho'); backwoods(440, 560, 210, 3, (4.5, 8.5), 460, -7)
    # the ones who carried it
    def tb(P_, r, n=7):
        P_ = np.array(P_, 'f'); r = np.broadcast_to(np.array(r, 'f'), len(P_)); tn = np.gradient(P_, axis=0); tn /= np.linalg.norm(tn, axis=1)[:, None] + 1e-6; rf = np.where(np.abs(tn[:, 1:2]) < .9, np.array([[0, 1, 0]]), np.array([[1, 0, 0]])); a = np.cross(tn, rf); a /= np.linalg.norm(a, axis=1)[:, None] + 1e-6; b = np.cross(tn, a); g = np.arange(n) * 2 * math.pi / n
        return (P_[:, None] + r[:, None, None] * (np.cos(g)[None, :, None] * a[:, None] + np.sin(g)[None, :, None] * b[:, None])).reshape(-1, 3), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P_) - 1) for j in range(n)]
    def join_(L): V_, F_, n = [], [], 0; [(V_.append(v), F_.extend([tuple(i + sum(len(w) for w in V_[:-1]) for i in f) for f in fs])) for v, fs in L]; return np.concatenate(V_), F_
    def figure(p):
        s, cl, sk = math.sin(p), [], []; by = .02 * math.cos(2 * p)
        for y, g in ((.09, 1), (-.09, -1)): th = .44 * g * s; kn = th - .85 * max(0, g * math.cos(p)); h_ = np.array((0, y, .84 + by)); k_ = h_ + .42 * np.array((math.sin(th), 0, -math.cos(th))); a_ = k_ + .41 * np.array((math.sin(kn), 0, -math.cos(kn))); cl.append(tb([h_, (h_ + k_) / 2, k_], (.10, .095, .085))); sk.append(tb([k_, (k_ + a_) / 2, a_, a_ + (.15, 0, -.02)], (.050, .052, .034, .03)))
        B_ = lambda x, y, z: (x, y, z + by); cl.append(tb([B_(-.01, 0, .80), B_(.02, 0, 1.0), B_(.05, 0, 1.22), B_(.07, 0, 1.40), B_(.08, 0, 1.44)], (.14, .13, .155, .13, .05), 9)); w_ = -.35 * s
        cl += [tb([B_(.07, .17, 1.38), B_(.04 + .15 * w_, .21, 1.16)], (.055, .045)), tb([B_(.07, -.17, 1.38), B_(.19, -.23, 1.24)], (.055, .045))]; sk += [tb([B_(.04 + .15 * w_, .21, 1.16), B_(.10 + .5 * w_, .20, .94)], (.036, .028)), tb([B_(.19, -.23, 1.24), B_(.32, -.15, 1.44)], (.036, .028)), tb([B_(.085, 0, 1.42), B_(.10, 0, 1.50), B_(.11, 0, 1.58), B_(.11, 0, 1.66)], (.045, .085, .095, .05), 9)]
        bb = .05 * math.sin(2 * p - .6); st = [tb([B_(.11, 0, 1.79), B_(.11, 0, 1.70), B_(.11, 0, 1.60)], (.006, .13, .25), 14), tb([B_(-1.0, -.14, 1.40 + bb), B_(-.4, -.14, 1.48), B_(.07, -.14, 1.50), B_(.55, -.14, 1.48), B_(1.12, -.14, 1.40 + bb)], .022)]
        for x in (-.97, 1.09): st += [tb([B_(x, -.14, 1.40 + bb), B_(x - .17, -.14, .70 + bb)], .008, 4), tb([B_(x, -.14, 1.40 + bb), B_(x + .17, -.14, .70 + bb)], .008, 4), tb([B_(x, -.14, .47 + bb), B_(x, -.14, .50 + bb), B_(x, -.14, .60 + bb), B_(x, -.14, .71 + bb), B_(x, -.14, .74 + bb), B_(x, -.14, .82 + bb)], (.02, .15, .20, .23, .19, .02), 11)]
        return [join_(cl), join_(sk), join_(st)]
    MT = [plain('AoNau', (.100, .056, .034), .9), plain('DaNguoi', (.40, .22, .135), .6), plain('NonLa', (.56, .43, .25), .75)]; VR = []
    for v in range(4):
        G_ = [figure(v * 1.57 + f / 30 * 2 * math.pi * .95) for f in range(NF)]; VR.append([cached('Nguoi%d%d' % (v, j), np.array([g[j][0] for g in G_]), G_[0][j][1], MT[j], 30) for j in range(3)])
    for i in range(46):
        if i % 2: u0, y0, du, dy = rh.uniform(6, 19), 1.2 + rh.random() ** 1.6 * 42, -.95, rh.uniform(-.1, .5)                          # up the slope with full baskets
        else: d_ = rh.choice((-1, 1)); u0, y0, du, dy = rh.uniform(-.8, 2.6), 2 + rh.random() ** 1.5 * 60 + (7 if d_ < 0 else 0), 0, d_ * 1.12      # along the top
        E_ = put(None, 'Ng%d' % i); yw = math.degrees(math.atan2(dy, du - .0022 * y0 * dy)); sc = rh.uniform(.97, 1.08) * 1.12
        for o in VR[i % 4]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = E_
        off_ = Tk[4] - .50 + .22 * random.Random(i + 70).random(); S_ = {}; bake(E_, lambda t_, off_=off_, u0=u0, y0=y0, du=du, dy=dy, yw=yw, sc=sc: ((float(cx(y0 + dy * t_)) + u0 + du * t_, y0 + dy * t_, float(at_(grown(np.array([u0 + du * t_]), np.array([y0 + dy * t_])), y0 + dy * t_, t_)[0]) - .02), (0, 0, yw), sc * max(.001, float(ss(t_, off_ + .25, off_)))), 10, True)
    for q in VR:
        for o in q: o.hide_render = True
    # the names of the layers push out of the earth
    fn = bpy.data.fonts.load(__file__.rsplit('/', 3)[0] + '/../assets/fonts/BeVietnamPro-ExtraBold.ttf')
    for tx, x, z, sz, t0 in (('Lý · 1108', Mk[1], 1.22, 1.55, 1.55), ('Trần', Mk[2], 3.46, 1.44, Tk[1] + .32), ('Lê', Mk[3], 5.06, 1.44, Tk[2] + .32), ('Nguyễn', Mk[4], 6.58, 1.40, Tk[3] + .32), ('nay', Mk[5], 8.08, 1.44, Tk[4] + .32)):
        cu = bpy.data.curves.new(tx, 'FONT'); cu.body = tx; cu.font = fn; cu.size = sz; cu.extrude = .05; cu.bevel_depth = .008; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = bpy.data.objects.new(tx, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(plain('Chu', (.92, .86, .72), .45, emit=.12)); o.rotation_euler = (math.radians(90), 0, 0); o.location = (x, -.30, z); keys(o, 'scale', [(0, (.001,) * 3), (t0, (.001,) * 3), (t0 + .02, (.80, .80, .05)), (t0 + .24, (1, 1, 1))], ease=0)
    for k in range(5): puff((5.5 + k * .5, 5, Hk[k + 1] * .55), Tk[k] + .05, 2.6, .45, (.66, .50, .34), 1.8, .5, .6, k)
    haze(430, 20, (.66, .63, .58), [(0, 6.6), (SEC, 12.6)], z0=0, to=(27, 238), base=.10, patch=.45, strength=[(0, .25), (SEC, .22)], size=80)
    c, tg, fo = shot('static', 30, None, (2.6, -36, 7.8), (1.8, 6, 2.6)); keys(c, 'location', [(0, (3.4, -33.0, 6.6)), (SEC, (-.8, -36.5, 12.6))], ease=.10); keys(tg, 'location', [(0, (1.8, 6, 3.1)), (SEC, (1.2, 6, 5.0))], ease=.10)


done(OUT, 1536, 768)
