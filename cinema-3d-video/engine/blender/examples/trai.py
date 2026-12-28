"""trai01–04: các trại chăn nuôi sau khi mất điện. 01 trại nhìn từ ngoài, 02 dãy chuồng gà, 03 lợn sau cửa chuồng khóa, 04 máng ăn đã cạn.
TRAI=ga: chỉ xem ba mức chi tiết của con gà; TRAI=lon: chỉ xem con lợn."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(24); R = random.Random(11); G = np.random.default_rng(5); A = np.array; rad = math.radians; XEM = os.environ.get('TRAI', '')
HERE = os.path.dirname(os.path.abspath(__file__)); PT = os.path.join(os.path.dirname(HERE), 'assets/paint/')
if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')
from mathutils import noise
nz = lambda p, s=1.0, k=0: noise.noise(Vector(p) * s + Vector((k, 0, 0)))
def rod(name, L, mat, res=6, cyclic=False, smooth=True): return tubes(name, [(p, [r] * len(p) if np.ndim(r) == 0 else r) for p, r in L], 1.0, mat, res, smooth, cyclic)
def top(o):
    while o.parent: o = o.parent
    return o


def bui(m, col=(.30, .245, .17), k=.6, lo=.40, hi=.95, scale=26.0):
    """Dust lying on whatever faces up, on top of any principled material."""
    nt = m.node_tree; t = T(nt); ge = t('ShaderNodeNewGeometry'); up = t('ShaderNodeSeparateXYZ', Vector=ge.outputs['Normal']).outputs['Z']; n = t('ShaderNodeTexNoise', Vector=ge.outputs['Position'], Scale=scale, Detail=5.0, Roughness=.65).outputs[0]
    f = t.math('MULTIPLY', t.ramp(t.math('ADD', t.math('MULTIPLY', up, .55), t.math('MULTIPLY', n, .9)), lo, hi), k)
    for b in [n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED']:
        s = b.inputs['Base Color']; old = s.links[0].from_socket if s.links else tuple(s.default_value)[:3]; nt.links.new(t.mix(f, old, col), s)
        r = b.inputs['Roughness']; old = r.links[0].from_socket if r.links else r.default_value; nt.links.new(t.math('MAXIMUM', old, t.math('MULTIPLY', f, 1.1)), r)
    return m


def dom(m, col, scale=9.0, lo=.52, hi=.70, k=.8, rough=.8, low=None, stretch=(1, 1, 1), ob=False):
    """Patches of rust, muck or run-off; low = (z0, z1) puts more of it near the floor, stretch makes streaks."""
    nt = m.node_tree; t = T(nt); po = t('ShaderNodeTexCoord').outputs['Object'] if ob else t('ShaderNodeNewGeometry').outputs['Position']; v = t('ShaderNodeVectorMath', dict(operation='MULTIPLY')); nt.links.new(po, v.inputs[0]); v.inputs[1].default_value = stretch; n = t('ShaderNodeTexNoise', Vector=v.outputs[0], Scale=scale, Detail=8.0, Roughness=.66, Distortion=.4).outputs[0]
    if low: n = t.math('ADD', n, t.math('MULTIPLY', t.ramp(t('ShaderNodeSeparateXYZ', Vector=po).outputs['Z'], low[1], low[0]), .26))
    f = t.math('MULTIPLY', t.ramp(n, lo, hi), k)
    for b in [n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED']:
        s = b.inputs['Base Color']; old = s.links[0].from_socket if s.links else tuple(s.default_value)[:3]; nt.links.new(t.mix(f, old, col), s)
        for key, to in (('Roughness', rough), ('Metallic', 0.0)): r = b.inputs[key]; old = r.links[0].from_socket if r.links else r.default_value; nt.links.new(t.fmix(f, old, to), r)
    return m


# ---------------------------------------------------------------- white broilers, built with the rooster of sieu.py, in namespaces of their own
SRC = open(os.path.join(HERE, 'sieu.py')).read(); cutt = lambda a, b: SRC[SRC.index(a):SRC.index(b)]
GA_A = cutt('class C4(T)', 'BLK, MAR, GLD, ORG, CIN ='); GA_B = cutt('body = Bag(); f_', 'def q_of(t)'); GA_C = cutt('legs = Bag()', "lg = legs.build('GaChan')")
def swap(s, L):
    for a, b in L: assert a in s, a; s = s.replace(a, b)
    return s
GA_A = swap(GA_A, [("hide('GaLong', 260, .42, .30, .45, .1)", "hide('GaLong', 90, .62, .36, .22, .15)"), ('A([.010, .034, .054, .070, .076, .066, .042, .010])', 'A([.012, .042, .068, .088, .096, .086, .054, .012])'), ('A([.008, .030, .048, .060, .064, .056, .036, .008])', 'A([.010, .038, .062, .078, .083, .074, .048, .010])')])
GA_B = swap(GA_B, [('tail_(14, np.linspace(26, 74, 14), np.linspace(18, 52, 14), G.uniform(.125, .155, 14)', 'tail_(14, np.linspace(10, 40, 14), np.linspace(4, 26, 14), G.uniform(.075, .098, 14)'), ('tail_(2, A(', '0 and tail_(2, A('), ('tail_(12, G.uniform', '0 and tail_(12, G.uniform'),
    ('tail_(34, G.uniform(20, 66, 34), G.uniform(-60, 10, 34), G.uniform(.070, .115, 34)', 'tail_(34, G.uniform(8, 44, 34), G.uniform(-40, 10, 34), G.uniform(.045, .075, 34)'), ('lp(.188, .172, q)', 'lp(.188, .146, q)'), ('.0095 + .0195 * tooth', '.0045 + .0070 * tooth'), ('(.0082, .0022, .0150)', '(.0052, .0018, .0070)'),
    ('ORG * .35, 0)', 'ORG * .95, 0)'), ('ORG * .7, 0)', 'ORG * .95, 0)'), ('RED = (.42, .018, .012)', 'RED = (.50, .060, .040)'), ('(.13, .10, .055), 2, 14', '(.50, .31, .085), 2, 14'), ('(.10, .08, .045), 2, 10', '(.42, .25, .065), 2, 10'), ('(.30, .022, .012), 1', '(.46, .085, .060), 1')])
GA_C = swap(GA_C, [('LG = A((.150, .140, .085))', 'LG = A((.52, .33, .10))')])
base = dict(globals()); exec(compile(GA_A, 'sieu.py', 'exec'), base); egg0 = base['egg']; WH, DIRT = A((.84, .80, .735)), A((.27, .175, .085))


def loai(lod):
    """One level of detail: numbers in the text of the rooster replaced, then run."""
    b_, c_, rows = GA_B, GA_C, 6
    if lod:
        nb, nw, nn_, nk, sn, sw, th, tw, ws, wk, tl, (gu, gf), (su, sf), rows = [(850, .44, 380, 1.75, 110, .0076, 44, .46, 44, 1.6, 12, (26, 19), (16, 13), 5), (150, .92, 90, 3.3, 26, .0150, 12, .85, 12, 2.6, 4, (14, 12), (9, 9), 4), (26, 1.5, 12, 6.0, 5, .0250, 3, 1.4, 3, 4.0, 0, (12, 10), (7, 8), 3)][lod - 1]
        b_ = swap(b_, [('n = 2900', 'n = %d' % nb), ("* .24 * shp('r')", "* %.2f * shp('r')" % nw), ('nh = 1150', 'nh = %d' % nn_), ("[.0036, .0020])[:, None]", "[%.4f, %.4f])[:, None]" % (.0036 * nk, .0020 * nk)), ('n = 340', 'n = %d' % sn), ('.0040) * shp', '%.4f) * shp' % sw), ('m_ = 110', 'm_ = %d' % ws), ('m_), .0072, G', 'm_), %.4f, G' % (.0072 * wk)),
            ('tail_(34, G.uniform(8, 44, 34), G.uniform(-40, 10, 34), G.uniform(.045, .075, 34), .0075, G.uniform(.004, .022, 34), G.uniform(.006, .030, 34)', 'tl and tail_(tl, G.uniform(8, 44, tl), G.uniform(-40, 10, tl), G.uniform(.045, .075, tl), .0120, G.uniform(.004, .022, tl), G.uniform(.006, .030, tl)'),
            ('np.linspace(-math.pi, math.pi, 29); u_ = np.linspace(-.150, .128, 40)', 'np.linspace(-math.pi, math.pi, %d); u_ = np.linspace(-.150, .128, %d)' % (gf, gu)), ('grid_faces(1, 40, 29)', 'grid_faces(1, %d, %d)' % (gu, gf)), ('np.linspace(0, 1, 30), np.linspace(-math.pi, math.pi, 21)', 'np.linspace(0, 1, %d), np.linspace(-math.pi, math.pi, %d)' % (su, sf)), ('grid_faces(1, 30, 21)', 'grid_faces(1, %d, %d)' % (su, sf)),
            ('np.linspace(0, 1, 61), np.linspace(0, 1, 7)', 'np.linspace(0, 1, 13), np.linspace(0, 1, 3)'), ('grid_faces(1, 61, 7)', 'grid_faces(1, 13, 3)'), ('rt = np.linspace(0, 1, 6)', 'rt = np.linspace(0, 1, %d)' % rows)])
        if lod > 1: b_ = swap(b_, [('k = np.linspace(0, 1, 8)', 'k = np.linspace(0, 1, 4)'), ('.0085, 7 - 3 * k', '.0170, 7 - 3 * k'), ('.0002 * np.arange(8)', '.0002 * np.arange(4)'), ('k = np.linspace(0, 1, 11)', 'k = np.linspace(0, 1, 5)'), ('.0092, 8 - 7 * k', '.0200, 8 - 7 * k'), ('.0003 * np.arange(11)', '.0003 * np.arange(5)'), ('k = np.linspace(0, 1, 15)', 'k = np.linspace(0, 1, 5)'), ('.034, .0085, 10', '.034, .0230, 10'), ('.032, .0085, 10', '.032, .0230, 10')])
        c_ = swap(c_, [('nq = 170', 'nq = %d' % th), ("L[:, None] * .26 * shp('r')", "L[:, None] * %.2f * shp('r')" % tw)])
    g2 = np.random.default_rng(40 + lod); q8 = [14, 10, 6, 5][lod]
    def white(bag, C, S_, N, w, col, m=0, rib=.24):
        n, r = C.shape[:2]; w = w[..., None]; V = np.stack([C - S_ * w, C + N * w * rib, C + S_ * w], 2); d = np.clip((-.012 - C[:, :1, 2:3]) / .07, 0, 1) * g2.uniform(.25, .85, (n, 1, 1)); c = (WH * g2.uniform(.80, 1.05, (n, 1, 1)) * (1 - d) + DIRT * d) * np.linspace(.72, 1.05, r)[None, :, None]
        bag.add(V, base['grid_faces'](n, r, 3), (np.broadcast_to(c, C.shape)[:, :, None] * A((1.03, .90, 1.03))[None, None, :, None]).reshape(-1, 3), m)
    ns = dict(base); W2 = WH * .88; ns.update(blades=white, egg=lambda bag, c, r, col, m, rot=0.0, n=14: egg0(bag, c, r, col, m, rot, min(n, q8)), BLK=W2, MAR=W2, GLD=WH, ORG=WH * .95, CIN=W2, tl=[34, 12, 4, 0][lod], G=np.random.default_rng(5 + lod))
    exec(compile(b_, 'sieu.py', 'exec'), ns); exec(compile(c_, 'sieu.py', 'exec'), ns); return ns


def flat(bag): return [np.concatenate(q) for q in (bag.V, bag.F, bag.C, bag.M)]
def tilt_(V, a): c, s = math.cos(a), math.sin(a); return np.stack([V[:, 0] * c + V[:, 2] * s, V[:, 1], -V[:, 0] * s + V[:, 2] * c], -1)
SIT = A((0, 0, -.092))
def ga(ns, q, yaw, name, sit=False):
    """One whole bird in one mesh."""
    b = ns['Bag'](); V, F, C, M = flat(ns['body']); b.add(tilt_(V, ns['bend'](q)) + ns['HIP'] + (SIT if sit else 0), F, C, M); V, F, C, M = flat(ns['neck'](q, yaw)); b.add(V + (SIT if sit else 0), F, C, M)
    if not sit: b.add(*flat(ns['legs']))
    return b.build(name)
def hid(o): o.hide_render = True; o.hide_viewport = True; return o


def song(ns, P, rz, s, q_of, yaw_of, sit=False, step=2):
    """A bird whose neck, head and body move: absolute shape keys, as the rooster."""
    r = put(None, 'GaSong'); r.location = (P[0], P[1], P[2]); r.rotation_euler.z = rz; r.scale = (s, s * 1.06, s); bo = ns['body_o'].copy(); bpy.context.scene.collection.objects.link(bo); bo.hide_render = bo.hide_viewport = False; bo.parent = r; bo.location = ns['HIP'] + (SIT if sit else 0); bo.rotation_mode = 'XYZ'; last = int(round(SEC * FPS)) + step; fr = list(range(1, last + step, step))
    for k_ in fr: bo.rotation_euler.y = ns['bend'](q_of((k_ - 1) / FPS)); bo.keyframe_insert('rotation_euler', index=1, frame=k_)
    nk = ns['neck'](q_of(0), yaw_of(0)).build('GaDau'); nk.parent = r; nk.location = SIT if sit else (0, 0, 0); nk.shape_key_add(name='0')
    for i_, k_ in enumerate(fr[1:]): sk = nk.shape_key_add(name=str(i_ + 1)); sk.data.foreach_set('co', np.concatenate(ns['neck'](q_of((k_ - 1) / FPS), yaw_of((k_ - 1) / FPS)).V).astype('f').ravel())
    ks_ = nk.data.shape_keys; ks_.use_relative = False; pos = [kb.frame for kb in ks_.key_blocks]
    for i_, k_ in enumerate(fr): ks_.eval_time = pos[i_]; ks_.keyframe_insert('eval_time', frame=k_)
    if not sit: lg = ns['legs_o'].copy(); bpy.context.scene.collection.objects.link(lg); lg.hide_render = lg.hide_viewport = False; lg.parent = r
    return r


def nhip(rr, kind):
    """How one bird moves: 'nhin' looks round in jerks, 'mo' pecks, 'dung' stands. Returns q(t), yaw(t)."""
    if kind == 'mo': t0, d, a = rr.uniform(-.1, .75), rr.uniform(.30, .42), rr.uniform(.0, .12); y0 = rad(rr.uniform(-14, 14)); hi = rr.uniform(.45, .7); return (lambda t: a + (hi - a) * (1 - sum(math.exp(-((t - t0 - k * d) / .070) ** 2) for k in range(5)))), (lambda t: y0)
    q0 = rr.uniform(.80, 1.02); y0, y1, y2 = [rad(rr.uniform(-58, 58)) for _ in range(3)]; t1, t2 = rr.uniform(.12, .5), rr.uniform(.62, 1.1); f = rr.uniform(0, 6.28)
    if kind == 'dung': y1 = y0 + .15; y2 = y1
    return (lambda t: q0 + .030 * math.sin(2.2 * t + f) - .07 * math.exp(-((t - t1) / .05) ** 2)), (lambda t: y0 + (y1 - y0) * float(ss(t, t1, t1 + .075)) + (y2 - y1) * float(ss(t, t2, t2 + .08)))


GA = {}
def dan_kit(lods=(0, 1, 2, 3)):
    POSE = [(.96, .0, 0), (.90, .62, 0), (.84, -.52, 0), (.62, .25, 0), (.06, .1, 0), (1.0, -.95, 0), (.88, .30, 1), (.94, -.45, 1), (.80, .85, 1)]
    for l in lods:
        ns = GA[l] = loai(l); ns['body_o'] = hid(ns['body'].build('GaThan%d' % l)); ns['legs_o'] = hid(ns['legs'].build('GaChan%d' % l)); P = POSE if l else POSE[:3]
        ns['poses'] = [hid(ga(ns, q, y, 'Ga%d_%d' % (l, i), bool(s_))) for i, (q, y, s_) in enumerate(P)]; print('GA lod', l, 'verts', [len(o.data.vertices) for o in ns['poses']][:2])


# ---------------------------------------------------------------- the broiler house: 12 m wide, eaves 2.5 m, air inlets under the eaves, fans standing still at the end
XW, HY0, HY1, EV, RD = 6.0, -7.0, 59.0, 2.5, .42; LINES = (-3.45, .75, 4.35); INL = [HY0 + 1.5 + 3 * k for k in range(22)]; HZ0, HZ1, HL = 1.74, 2.14, .56
def nha_mats():
    return dict(kem=bui(plain('OngKem', (.30, .315, .325), .55, metal=.55, smudge=.6), (.36, .30, .215), k=.55, lo=.25, hi=1.1), vach=bui(plain('TonVach', (.60, .615, .60), .48, smudge=.45), k=.35, lo=.5), tran=plain('TonTran', (.56, .575, .57), .42, smudge=.4), nhua=bui(plain('NhuaTrang', (.66, .665, .64), .42, smudge=.4), k=.75), do=bui(plain('NhuaDo', (.50, .020, .012), .34, coat=.25, smudge=.5), k=.62), xam=bui(plain('NhuaXam', (.36, .37, .37), .42, smudge=.4), k=.7), den=plain('Toi', (.012, .012, .013), .7), day=plain('DayCap', (.05, .05, .055), .6))
def ton(name, x, y0, y1, z0, z1, mat, s=1, pitch=.25, d=.016):
    n = int(round((y1 - y0) / pitch)); q = A([0, .42, .50, .80, .88]); ys = (y0 + (np.arange(n)[:, None] + q) * pitch).ravel(); dx = np.tile([0, 0, d, d, 0], n); m_ = len(ys); V = [(x - s * dx[i], ys[i], z) for z in (z0, z1) for i in range(m_)]; return mesh(name, V, [(i, i + 1, i + 1 + m_, i + m_) for i in range(m_ - 1)], mat)


def nha_ga(M, pan0=0.0):
    for s in (-1, 1):
        x = s * XW; ton('VachDuoi', x, HY0, HY1, .30, HZ0, M['vach'], s); ton('VachTren', x, HY0, HY1, HZ1, EV + .12, M['vach'], s); boxes('ChanTuong', [((.16, HY1 - HY0, .34), (x + s * .03, (HY0 + HY1) / 2, .15))], M['be'])
        cuts = [HY0] + [q for y in INL for q in (y - HL, y + HL)] + [HY1]; boxes('TruCua', [((.05, b - a, HZ1 - HZ0 + .04), (x + s * .012, (a + b) / 2, (HZ0 + HZ1) / 2)) for a, b in zip(cuts[::2], cuts[1::2])], M['vach'])
        boxes('KhungCua', [(sz, (x - s * .02, y + dy, z)) for y in INL for sz, dy, z in (((.13, .035, HZ1 - HZ0 + .07), -HL, (HZ0 + HZ1) / 2), ((.13, .035, HZ1 - HZ0 + .07), HL, (HZ0 + HZ1) / 2), ((.13, 2 * HL, .035), 0, HZ0), ((.13, 2 * HL, .035), 0, HZ1))], M['nhua'])
        boxes('CanhGio', [((.38, 2 * HL - .05, .018), (x - s * (.03 + .19 * math.sin(rad(56))), y, HZ1 - .02 - .19 * math.cos(rad(56))), (0, s * 34 + R.uniform(-3, 3), 0)) for y in INL], M['nhua'])
        rod('CapCua', [([(x - s * .36, HY0, 1.955), (x - s * .36, HY1, 1.955)], .004)], M['kem']); boxes('TruThep', [((.09, .09, EV), (x - s * .06, y + 1.5, EV / 2)) for y in INL], M['kem'])
    xs, ys = np.linspace(-XW, XW, 41), np.linspace(HY0, HY1, 265); X, Y = np.meshgrid(xs, ys); Z = EV + RD * (1 - np.abs(X) / XW) - .055 * np.abs(np.sin(np.pi * (Y - HY0) / 3)) + .010 * np.sin(X * 9 + np.sin(Y * 3)) * np.sin(Y * 5.3 + X); field('Tran', X, Y, Z, M['tran'])
    rod('XaTran', [([(-XW, y, EV - .03), (0, y, EV + RD - .05), (XW, y, EV - .03)], .021) for y in np.arange(HY0, HY1 + .1, 3)], M['kem'], smooth=False); rod('DayDien', [([(x, HY0, 2.62), (x, HY1, 2.62)], .006) for x in (-2.1, 2.1)], M['day'])
    rod('DenTat', [([(x, y, 2.61), (x, y, 2.50)], .004) for x in (-2.1, 2.1) for y in np.arange(HY0 + 1.5, 40, 3)], M['day']); bl = lathe('Bong', [(0, .0), (.012, .002), (.030, .030), (.034, .055), (.022, .085), (.016, .092), (.016, .115), (0, .118)], M['nhua'], 20); hid(bl)
    for x in (-2.1, 2.1):
        for y in np.arange(HY0 + 1.5, 40, 3): o = bl.copy(); bpy.context.scene.collection.objects.link(o); o.hide_render = o.hide_viewport = False; o.location = (x, y, 2.385)
    # end wall with five fans, shutters shut, thin light between the slats
    mesh('TuongDau', [(-XW, HY1, 0), (XW, HY1, 0), (XW, HY1, EV), (0, HY1, EV + RD), (-XW, HY1, EV)], [(0, 1, 2, 3, 4)], M['den']); em = plain('SangKhe', (1, .93, .82), 1.0, emit=2.6); wx = [-4.6, -2.3, 0, 2.3, 4.6]
    boxes('SangCua', [((1.30, .01, 1.30), (x, HY1 - .02, 1.15)) for x in wx], em); boxes('LaChop', [((1.32, .02, .122), (x, HY1 - .05, .56 + .13 * k)) for x in wx for k in range(10)], M['xam'])
    boxes('KhungQuat', [(sz, (x + dx, HY1 - .22, z)) for x in wx for sz, dx, z in (((.07, .4, 1.46), -.70, 1.15), ((.07, .4, 1.46), .70, 1.15), ((1.46, .4, .07), 0, .45), ((1.46, .4, .07), 0, 1.85))], M['kem']); boxes('CanhQuat', [((.60, .02, .17), (x + .33 * math.cos(a + x), HY1 - .30, 1.15 + .33 * math.sin(a + x)), (18, -math.degrees(a + x), 0)) for x in wx for a in np.arange(6) * math.pi / 3], M['kem'])
    boxes('TuongTrang', [((q1 - q0, .03, 2.1), ((q0 + q1) / 2, HY1 - .06, 1.15)) for q0, q1 in ((-6, -5.33), (-3.87, -3.03), (-1.57, -.73), (.73, 1.57), (3.03, 3.87), (5.33, 6))] + [((12, .03, .42), (0, HY1 - .06, .21)), ((12, .03, .75), (0, HY1 - .06, 2.25))], M['vach']); mesh('TuongSau', [(-XW, HY0, 0), (XW, HY0, 0), (XW, HY0, EV), (0, HY0, EV + RD), (-XW, HY0, EV)], [(0, 1, 2, 3, 4)], M['vach'])
    # feeder lines: auger tube, pans every 75 cm, winch cords; drinker lines with nipples
    rod('OngCam', [([(x, HY0, .335), (x, HY1 - 2, .335)], .0225) for x in LINES], M['kem'], 10); rod('CapTren', [([(x, HY0, .372), (x, HY1 - 2, .372)], .003) for x in LINES], M['day']); rod('DayTreo', [([(x, y, .35), (x, y, EV + RD * (1 - abs(x) / XW) - .04)], .0024) for x in LINES for y in np.arange(HY0 + .4, HY1 - 2, 3)], M['day'])
    PAN = [(x, pan0 + .75 * k) for x in LINES for k in range(int((HY0 + 1 - pan0) / .75), int((HY1 - 3 - pan0) / .75))]; mang(M, PAN); xd = (-5.25, -1.55, 2.75, 5.35)
    boxes('OngNuoc', [((.024, HY1 - HY0 - 3, .024), (x, (HY0 + HY1) / 2, .43)) for x in xd] + [((.030, HY1 - HY0 - 3, .012), (x, (HY0 + HY1) / 2, .465)) for x in xd], M['nhua']); rod('TreoNuoc', [([(x, y, .47), (x, y, EV + RD * (1 - abs(x) / XW) - .04)], .0022) for x in xd for y in np.arange(HY0 + 1.1, HY1 - 2, 3)], M['day'])
    boxes('NumNuoc', [((.011, .011, .030), (x, y, .405)) for x in xd for y in np.arange(HY0 + .1, 22, .25)], M['kem']); boxes('ChotDo', [((.017, .017, .010), (x, y, .421)) for x in xd for y in np.arange(HY0 + .1, 22, .25)], M['do']); return PAN


def mang(M, PAN):
    """Feeder pans, one mesh each part, shared by all."""
    dish = lathe('MangDo', [(0, .052), (.030, .050), (.058, .034), (.080, .028), (.122, .028), (.136, .034), (.158, .070), (.166, .086), (.171, .087), (.171, .083), (.166, .080), (.162, .066), (.140, .029), (.124, .022), (0, .022)], M['do'], 72); cone = lathe('MangNon', [(.060, .172), (.063, .170), (.063, .182), (.052, .225), (.040, .262), (.031, .275), (.031, .318), (.036, .322), (.036, .352), (0, .354)], M['xam'], 48)
    ring = lambda r, z, n=48: [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; spk = [([(r * math.cos(a), r * math.sin(a), z) for r, z in ((.162, .088), (.158, .104), (.135, .128), (.100, .150), (.062, .172))], .0026) for a in np.arange(14) * 2 * math.pi / 14]
    gr = to_mesh(rod('MangNan', spk, M['xam'], 5)); g2 = to_mesh(rod('MangVanh', [(ring(.163, .090), .0038), (ring(.127, .134), .0022), (ring(.062, .172), .0034)], M['xam'], 5, True)); parts = [dish, cone, gr, g2]; [hid(o) for o in parts]
    for i, (x, y) in enumerate(PAN):
        rz = R.uniform(0, 6.28); tl_ = (rad(R.uniform(-2.5, 2.5)), rad(R.uniform(-2.5, 2.5)))
        for o in parts: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.location = (x, y, .012); c.rotation_euler = (tl_[0], tl_[1], rz)


zt = lambda X, Y: .013 * np.sin(X * 5.1 + 1.7 * np.sin(Y * 2.3)) * np.sin(Y * 4.3 + X) + .008 * np.sin(X * 13 + Y * 7) * np.sin(Y * 11.5 - X * 3)
def nen(eye, n=60000):
    """Litter of rice husk: ground, husks near the camera, small feathers lying about."""
    X, Y = np.meshgrid(np.linspace(-6.05, 6.05, 300), np.concatenate([np.linspace(HY0, eye[1] + 9, 420), np.linspace(eye[1] + 9.2, HY1, 120)])); field('Trau', X, Y, zt(X, Y), pbr('brown_mud_dry', 1.5, tint=(2.9, 2.65, 2.1), bump=.8, rough=(.92, .1), sat=.5))
    b = base['Bag'](); d = .35 + 6.0 * G.random(n) ** 1.7; a = G.uniform(-.72, .72, n); P = np.stack([eye[0] + d * np.sin(a), eye[1] + d * np.cos(a)], -1); P = P[np.abs(P[:, 0]) < 5.9]; n = len(P); h = G.uniform(0, 2 * math.pi, n); L = G.uniform(.0032, .0048, n); W = L * G.uniform(.26, .40, n); ti = G.normal(0, .32, n); u = np.linspace(-1, 1, 3); D = np.stack([np.cos(h) * np.cos(ti), np.sin(h) * np.cos(ti), np.sin(ti)], -1); S_ = np.stack([-np.sin(h), np.cos(h), G.normal(0, .3, n)], -1); C0 = np.c_[P, zt(P[:, 0], P[:, 1]) + G.uniform(.0005, .006, n)]
    V = np.stack([C0[:, None] + D[:, None] * (u[None, :, None] * L[:, None, None]) + S_[:, None] * (k * W[:, None, None] * A([.35, 1, .35])[None, :, None]) + A((0, 0, 1)) * (.0011 * (k != 0) - .0) * 0 for k in (-1, 1)], 2); V[:, 1, :, 2] += .0009; col = np.where(G.random((n, 1)) < .16, A((.115, .080, .045)), A((.50, .36, .185))) * G.uniform(.55, 1.12, (n, 1)); b.add(V, base['grid_faces'](n, 3, 2), np.repeat(col, 6, 0), 0); long_vu(b, eye, 260); b.build('VoTrau')
def feathers(b, P, H, L, W, z):
    """Loose white feathers: P (n, 2) places, H headings, L lengths, W half widths."""
    n = len(P); t_ = np.linspace(0, 1, 9); dh = np.stack([np.cos(H), np.sin(H), 0 * H], -1); sd = np.stack([-np.sin(H), np.cos(H), 0 * H], -1); up_ = G.uniform(.10, .30, n); C = np.c_[P, z][:, None] + dh[:, None] * (L[:, None] * (t_ - .5))[..., None] + sd[:, None] * (L[:, None] * .22 * (t_ - .5) ** 2)[..., None] + A((0, 0, 1)) * (L[:, None] * (.03 + up_[:, None] * (2 * t_ - 1) ** 2))[..., None]; w = W[:, None] * np.interp(t_, [0, .22, .30, .5, .78, 1], [.05, .06, .75, 1, .8, .08])
    base['blades'](b, C, sd[:, None], np.zeros((n, 9, 3)) + A((0, 0, 1)), w, A((.80, .78, .72)), 0, .18)
def long_vu(b, eye, n): d = .5 + 6 * G.random(n) ** 1.2; a = G.uniform(-.65, .65, n); P = np.stack([eye[0] + d * np.sin(a), eye[1] + d * np.cos(a)], -1); feathers(b, P, G.uniform(0, 6.28, n), G.uniform(.018, .050, n), G.uniform(.004, .009, n), zt(P[:, 0], P[:, 1]) + .004)


def dan(eye, look, PAN, seed=3, half=31.0, far=57.0, mind=.31, near=(1.9, 5.5, 13.0), skip=lambda x, y: False, hand=()):
    """The flock: a ring of birds round every pan of the first metres, the rest at random; by distance four levels of detail, the near ones alive."""
    rr = random.Random(seed); ax = math.atan2(look[0] - eye[0], look[1] - eye[1]); cell = {}; out = []; key = lambda x, y: (int(x // .4), int(y // .4)); pan_at = {}
    for x, y in PAN: pan_at.setdefault(key(x, y), []).append((x, y))
    def seen(x, y): dx, dy = x - eye[0], y - eye[1]; r_ = math.hypot(dx, dy); return r_ < 1.6 and dy > -.9 or abs((math.atan2(dx, dy) - ax + math.pi) % (2 * math.pi) - math.pi) < rad(half) + .30 / max(r_, .3)
    def free(x, y, m_): kx, ky = key(x, y); return all((x - a) ** 2 + (y - b) ** 2 > m_ * m_ for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cell.get((kx + i, ky + j), ()))
    def pan_ok(x, y): kx, ky = key(x, y); return all((x - a) ** 2 + (y - b) ** 2 > .25 ** 2 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in pan_at.get((kx + i, ky + j), ()))
    def add(x, y, h, kind): cell.setdefault(key(x, y), []).append((x, y)); out.append((x, y, h, kind))
    for x, y, h, kind in hand: add(x, y, h, kind)
    for px, py in PAN:
        if not seen(px, py) or py > 30: continue
        a0 = rr.uniform(0, 6.28)
        for k in range(7):
            a = a0 + k * 2 * math.pi / 7 + rr.uniform(-.14, .14); r_ = rr.uniform(.300, .345); x, y = px + r_ * math.cos(a), py + r_ * math.sin(a)
            if rr.random() < .84 and abs(x) < 5.8 and math.hypot(x - eye[0], y - eye[1]) > .55 and not skip(x, y) and free(x, y, .20): add(x, y, a + math.pi + rr.uniform(-.25, .25), 'mo' if rr.random() < .5 else 'nhin')
    for _ in range(60000):
        y = eye[1] - .8 + (far - eye[1]) * rr.random() ** .85; w = min(5.8, .9 + math.tan(rad(half + 3)) * max(0, y - eye[1])); x = eye[0] + math.tan(ax) * (y - eye[1]) + rr.uniform(-w, w)
        if abs(x) < 5.82 and seen(x, y) and math.hypot(x - eye[0], y - eye[1]) > .62 and not skip(x, y) and pan_ok(x, y) and free(x, y, mind): add(x, y, rr.uniform(0, 6.28), 'ngoi' if rr.random() < .30 else 'dung' if rr.random() < .35 else 'nhin')
    cnt = [0] * 4
    for x, y, h, kind in out:
        r_ = math.hypot(x - eye[0], y - eye[1]); l = 0 if r_ < near[0] else 1 if r_ < near[1] else 2 if r_ < near[2] else 3; s = rr.uniform(.90, 1.08); z = float(zt(x, y)) - .004; cnt[l] += 1; sit = kind == 'ngoi'
        if l < 2: q_, y_ = nhip(rr, 'nhin' if sit else kind); song(GA[l], (x, y, z), h, s, q_, y_, sit, 2 if l == 0 else 4); continue
        i = rr.choice((6, 7, 8)) if sit else rr.choice((4, 3)) if kind == 'mo' else rr.choice((0, 1, 2, 5)); o = GA[l]['poses'][i].copy(); bpy.context.scene.collection.objects.link(o); o.hide_render = o.hide_viewport = False; o.location = (x, y, z); o.rotation_euler = (0, 0, h); o.scale = (s, s * rr.uniform(.98, 1.12), s)
    print('DAN', len(out), cnt)


def trong_nha(elev, azim, sun, fogd=.011, **over):
    light('dawn', MIST, leak=True, air=False, elev=elev, azim=azim, sun=sun, **dict(dict(rot=60, k=4600, sky=.95, fill=.62, tint=(1.04, 1.0, .95), exposure=.40, soft=2.0), **over))
    for s, e_, k in ((1, 95, 5200), (-1, 60, 6900)):
        for y in (4, 17, 34): lamp('AREA', (s * 5.55, y, 1.95), (s * 1.0, y, .2), e_ * (1 if y < 30 else 1.6), k, .45, 13, volume=.05, spec=.1)
    lamp('AREA', (0, 26, 2.36), (0, 26, 0), 1450, 5900, 9.5, 62, volume=0, spec=.1)
    fog(fogd, (.97, .94, .88), (12.2, 64, 2.95), (0, 26, .97), g=.30, falloff=30, patchy=.5, base=1)


# ---------------------------------------------------------------- the farm from outside: closed houses in a row, feed bins, a red yard
W_, L_, E_, RD_ = 14.0, 66.0, 2.9, 1.5
def ribs(n, pitch, d): return np.append(((np.arange(n)[:, None] + A([0, .42, .50, .80, .88])) * pitch).ravel(), n * pitch), np.append(np.tile([0, 0, d, d, 0], n), 0)
def strip(name, V0, V1, mat): n = len(V0); return mesh(name, [tuple(q) for q in V0] + [tuple(q) for q in V1], [(i, i + 1, i + 1 + n, i + n) for i in range(n - 1)], mat)
def painted(text, size, loc, mat):
    c = bpy.data.curves.new('Chu', 'FONT'); c.body = text; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(HERE.split('/ai-video-projects')[0] + '/assets/fonts/BeVietnamPro-ExtraBold.ttf', check_existing=True); c.materials.append(mat); o = bpy.data.objects.new('Chu', c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler.x = math.pi / 2; return o


def nha_ngoai(M, xc, no, hong=None):
    """One closed house: gable with four box fans towards the camera, blue roof, air inlets along the sides."""
    h, y0 = W_ / 2, 0.0; q, dx = ribs(int(W_ / .25), .25, .022); q = q - h; te = E_ + RD_ * (1 - np.abs(q) / h); O = [strip('DauHoi', np.c_[q, y0 - dx, 0 * q + .45], np.c_[q, y0 - dx, te], M['hoi'])]; ys, dy = ribs(int((L_ + 1) / .25), .25, .026); ys = ys - .5; sl = RD_ / h
    for s in (-1, 1):
        O.append(strip('Mai', np.c_[0 * ys + s * (h + .45), ys, E_ + .07 - sl * .45 + dy], np.c_[0 * ys, ys, E_ + .07 + RD_ + dy], M['mai'])); O.append(ton('VachBen', s * h, 0, L_, .45, E_ + .06, M['vach'], -s)); a = math.degrees(math.atan(sl)) * s
        O.append(boxes('Vien', [((h + .5, .05, .20), (s * (h + .5) / 2, y0 - .53, E_ + .02 + RD_ - sl * (h + .5) / 2), (0, a, 0)), ((.42, L_ + 1.04, .02), (s * .20, L_ / 2, E_ + .125 + RD_ - .04), (0, a, 0)), ((.13, L_ + 1, .13), (s * (h + .50), L_ / 2, E_ - .10))], M['vien']))
        yi = np.arange(1.6, L_ - 1, 3.0); O.append(boxes('LoGio', [((.05, 1.04, .36), (s * (h + .022), y, 1.95)) for y in yi], M['den'])); O.append(boxes('MuGio', [((.46, 1.20, .016), (s * (h + .20), y, 2.17), (0, s * 32, 0)) for y in yi] + [((.05, .04, .44), (s * (h + .03), y + k * .55, 1.95)) for y in yi for k in (-1, 1)] + [((.06, 1.14, .04), (s * (h + .03), y, 1.75)) for y in yi], M['nhua'])); O.append(rod('OngXoi', [([(s * (h + .50), y, E_ - .16), (s * (h + .10), y, E_ - .45), (s * (h + .10), y, .10)], .045) for y in (.6, 16, 32, 48)], M['nhua'], 10, smooth=False))
    O.append(boxes('Mong', [((W_ + .30, .26, .50), (0, y0 + .02, .22)), ((.26, L_, .50), (h, L_ / 2, .22)), ((.26, L_, .50), (-h, L_ / 2, .22)), ((W_ + 1.2, 1.7, .10), (0, -.90, .035))], M['be']))
    fx, zc = (-4.55, -1.60, 1.35, 4.30), 1.42; O.append(boxes('HopQuat', [(sz, (x + ddx, y0 - .23, zc + dz)) for x in fx for sz, ddx, dz in (((.05, .46, 1.46), -.71, 0), ((.05, .46, 1.46), .71, 0), ((1.46, .46, .05), 0, .71), ((1.46, .46, .05), 0, -.71), ((.035, .46, 1.40), 0, 0))], M['kem'])); O.append(boxes('Long', [((1.40, .02, 1.40), (x, y0 - .10, zc)) for x in fx], M['den']))
    L = []
    for i, x in enumerate(fx):
        for k in range(10):
            a = R.uniform(9, 15) if (hong is None or i != hong[0] or k not in hong[1]) else R.uniform(38, 66)
            for s in (-1, 1): L.append(((.655, .010, .150), (x + s * .345, y0 - .42 + .03 * (a > 30), zc - .61 + .136 * k + R.uniform(-.004, .004), ), (-a + R.uniform(-1.5, 1.5), 0, R.uniform(-.8, .8) * (1 + 3 * (a > 30)))))
    O.append(boxes('LaChop', L, M['kem2'])); O.append(boxes('Cua', [((.92, .05, 2.02), (6.05, y0 - .05, 1.14))], M['cua'])); O.append(boxes('KhungCua', [((.07, .12, 2.14), (6.05 + s * .50, y0 - .04, 1.16)) for s in (-1, 1)] + [((1.07, .12, .07), (6.05, y0 - .04, 2.21)), ((.03, .06, .16), (5.70, y0 - .09, 1.12)), ((1.3, .7, .16), (6.05, -.40, .14))], M['kem'])); O.append(painted('CHUỒNG SỐ ' + str(no), .62, (-.12, y0 - .032, 3.10), M['chu']))
    for o in O: o.location.x += xc
    return O


def silo(M, x, y, xw):
    """Feed bin on legs, with a ladder and the auger tube that runs into the house."""
    z = np.arange(2.0, 5.40, .0125); bd = [(1.05 + .013 * math.cos(q * 2 * math.pi / .075), q) for q in z]; o = lathe('Silo', [(.11, .80), (.13, .80)] + [(1.05 * k + .13 * (1 - k), .80 + 1.20 * k) for k in (.33, .66, .99)] + bd + [(1.10, 5.40), (1.10, 5.44), (.30, 6.08), (.31, 6.08), (.31, 6.20), (.36, 6.21), (.34, 6.27), (0, 6.33)], M['silo'], 72); o.location = (x, y, 0); an = np.arange(6) * math.pi / 3 + .3
    boxes('ChanSilo', [((.075, .075, 2.75), (x + 1.075 * math.cos(a), y + 1.075 * math.sin(a), 1.38), (0, 0, math.degrees(a))) for a in an] + [((.05, .012, 3.35), (x + 1.068 * math.cos(a), y + 1.068 * math.sin(a), 3.7), (0, 0, math.degrees(a) + 90)) for a in an], M['kem']); rod('GiangSilo', [([(x + 1.07 * math.cos(a), y + 1.07 * math.sin(a), .25), (x + 1.07 * math.cos(b), y + 1.07 * math.sin(b), 1.85)], .014) for a, b in zip(an, np.roll(an, 1))], M['kem'], smooth=False)
    a = rad(222); u, v = A([math.cos(a), math.sin(a)]), A([-math.sin(a), math.cos(a)]); f = lambda k, z_, r=1.17: (x + u[0] * r + v[0] * k, y + u[1] * r + v[1] * k, z_); rod('Thang', [([f(k, .4), f(k, 5.5), f(k, 6.0, .75)], .017) for k in (-.19, .19)] + [([f(-.19, z_), f(.19, z_)], .011) for z_ in np.arange(.6, 5.5, .28)], M['kem'], smooth=False)
    s = 1 if xw > x else -1; rod('OngTai', [([(x, y, .82), (x + s * .25, y + .2, .86), (xw + s * .1, y + 2.6, 2.62)], .055)], M['nhua'], 12, smooth=False); boxes('MoTo', [((.24, .34, .24), (x - s * .10, y - .12, .74), (0, 0, 30))], M['do'])


def keo(seed, la, vo, h=10.5):
    """An acacia as planted around Vietnamese farms: slim trunk, rising limbs, a dense crown of narrow leaves."""
    g = np.random.default_rng(seed); tp = h * g.uniform(.92, 1.08); ax = lambda s: A([.35 * math.sin(s * 2.2 + seed), .28 * math.sin(s * 1.7 + 2 * seed), s * tp]); S = np.linspace(0, 1, 9); tr = [([ax(s) for s in S], [1 - .82 * s for s in S])]; C = []
    for k in range(21):
        s = .26 + .70 * (k + g.random()) / 21; a = k * 2.4 + g.uniform(-.4, .4); L = (1.0 - abs(s - .50) * 1.1) * g.uniform(1.7, 2.7); d = A([math.cos(a), math.sin(a), g.uniform(.50, 1.1)]); d = d / np.linalg.norm(d); q = [ax(s) + d * L * t + A([0, 0, .22 * L * t * t]) for t in (0, .35, .7, 1.0)]
        tr.append((q, [.42 * (1 - .8 * t) * (1 - .6 * s) for t in (0, .35, .7, 1.0)])); C += [(q[j] + g.normal(size=3) * .28, r) for j, r in ((1, .52), (2, .68), (3, .74), (3, .62))]
    C += [(ax(s) + g.normal(size=3) * .2, .64) for s in (.70, .78, .86, .93, .99, 1.03)]; n = 120; c = np.repeat(A([q for q, _ in C]), n, 0); r = np.repeat(A([q for _, q in C]), n)[:, None]; u = g.normal(size=c.shape); u /= np.linalg.norm(u, axis=1)[:, None]
    p = c + u * r * (.45 + .55 * g.random((len(c), 1))) * A([1, 1, .74]); d = u * .8 + g.normal(size=c.shape) * .7 + A([0, 0, -.55]); d /= np.linalg.norm(d, axis=1)[:, None]; b = np.cross(d, u + g.normal(size=c.shape) * .5); b /= np.linalg.norm(b, axis=1)[:, None]; l, w = g.uniform(.075, .125, (len(c), 1)), g.uniform(.018, .030, (len(c), 1))
    V = np.stack([p - d * l, p - d * l * .1 - b * w, p + d * l, p - d * l * .1 + b * w], 1).reshape(-1, 3); o = mesh('LaKeo', V, np.arange(len(V)).reshape(-1, 4), la, False); t = tubes('ThanKeo', tr, .13, vo, 7); hid(o); hid(t); return o, t


def rung(spots, seed=1, s=(.85, 1.2)):
    la = leaf_mat('LaKeo', (.034, .082, .017), (.070, .130, .030), .45); vo = plain('VoKeo', (.17, .135, .10), .85); K_ = [keo(q, la, vo) for q in (1, 2, 3, 4)]; g = random.Random(seed)
    for x, y in spots:
        k = g.uniform(*s); a = g.uniform(0, 6.28); z = 6 * float(ss(A([y]), 90, 230)[0]) - .1
        for o in K_[g.randrange(4)]: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.location = (x, y, z); c.scale = (k * g.uniform(.95, 1.25),) * 2 + (k,); c.rotation_euler.z = a


def trai_ngoai():
    M = nha_mats(); M['be'] = pbr('concrete_moss', 1.8, tint=(1.0, .93, .82), bump=.5, sat=.35); wh = (.60, .60, .57); M['hoi'] = dom(plain('TonHoi', wh, .46, smudge=.4), (.27, .21, .15), 1.3, .56, .84, .45, .85, stretch=(1, 1, .16), ob=True, low=(.4, 2.4)); M['vach'] = dom(plain('TonBen', wh, .46, smudge=.4), (.27, .21, .15), 1.1, .58, .86, .40, .85, stretch=(1, 1, .16), ob=True, low=(.3, 1.6))
    M['mai'] = dom(dom(plain('TonXanh', (.085, .205, .285), .36, metal=.15, coat=.1, smudge=.5), (.30, .27, .215), .55, .46, .84, .38, .8, stretch=(.22, 1, .22), ob=True), (.20, .095, .045), 2.6, .70, .80, .45, .85, stretch=(.30, 1, .30), ob=True); M['vien'] = plain('VienTrang', (.52, .53, .52), .45, smudge=.4); M['cua'] = plain('CuaXanh', (.055, .145, .135), .42, smudge=.5); M['chu'] = plain('SonChu', (.035, .085, .20), .6)
    M['kem'] = dom(plain('KhungKem', (.36, .375, .385), .46, metal=.6, smudge=.6), (.24, .155, .085), 3.0, .52, .72, .6, .85, ob=True); M['kem2'] = dom(plain('LaKem', (.46, .475, .48), .40, metal=.55, smudge=.6), (.22, .15, .085), 2.2, .44, .72, .72, .9, stretch=(1, 1, .5), ob=True); M['silo'] = dom(plain('TonSilo', (.50, .52, .53), .34, metal=.72, smudge=.6), (.30, .22, .14), 1.2, .52, .80, .45, .8, stretch=(1, 1, .10), ob=True)
    for i, xc in enumerate((-10, 10, 30, 50)): nha_ngoai(M, xc, i + 1, {1: (1, (5, 6, 7)), 0: (2, (8,))}.get(i)); silo(M, xc + 8.75, 3.2, xc + 7)
    alley = lambda x: np.abs((np.asarray(x) + 10) % 20 - 10)      # distance from the middle of the nearest alley (x = 0, 20, 40 ...)
    def red(x, y): m = ss(y, -15.5, -13.0) * (1 - ss(y, .2, 2.6)) * ss(x, -31, -26); t = (1 - ss(alley(x - .4), 1.15, 1.75)) * ss(y, -2, 1) * (x > -9); return np.clip(np.maximum(m, t) * 1.5 - .30 + .55 * gn(x * .42, y * .42, 0 * x, 5) + .22 * gn(x * 1.7, y * 1.7, 0 * x, 6), 0, 1)
    zg = lambda x, y: .05 * gn(x * .11, y * .11, 0 * x, 2) + .015 * gn(x * .9, y * .9, 0 * x, 3); xs, ys = np.arange(-34, 74, .22), np.concatenate([np.arange(-34, 8, .22), np.arange(8.2, 72, .8)]); X, Y = np.meshgrid(xs, ys); m = red(X, Y); lu = np.exp(-((np.abs(Y + 6.6 + .8 * np.sin(X * .07)) - .85) / .22) ** 2) * (Y < 0) + np.exp(-((alley(X - .4) - .80) / .17) ** 2) * (Y > 0) * (X > -9); lu = np.clip(lu * (.65 + .5 * gn(X * .7, Y * .7, 0 * X, 8)), 0, 1)
    da = pbr('red_laterite_soil_stones', 2.6, tint=(1.12, 1.02, .92), bump=.7, sat=.58); stain(da, 'lun', (.25, .165, .115), rough=.8, noise_=.5, new=False); o = field('SanDat', X, Y, zg(X, Y) - .075 + .11 * m - .018 * lu, da); paintv(o, 'lun', (lu * .55).ravel())
    xs, ys = np.linspace(-120, 190, 260), np.concatenate([np.linspace(-34, 72, 150), np.linspace(74, 230, 60)]); X, Y = np.meshgrid(xs, ys); gd = field('Co', X, Y, zg(X, Y) + 6 * ss(Y, 90, 230) * (1 + gn(X * .02, Y * .02, 0 * X, 4)), pbr('leafy_grass', 3.2, tint=(.60, .86, .46), bump=.7, sat=.86)); eye = (-21.0, -21.5, 8.2); inhouse = lambda p: abs((p.x + 20) % 20 - 10) < 7.7 and 0 < p.y < 67 and p.x > -18
    keep = lambda p, n: math.hypot(p.x - eye[0], p.y - eye[1]) < 78 and p.x > -60 and not inhouse(p) and float(red(A(p.x), A(p.y))) < .22 and R.random() < min(1, (26 / (1 + math.hypot(p.x - eye[0], p.y - eye[1]))) ** 1.3); sm = field('MauCo', *np.meshgrid(np.linspace(-60, 6, 40), np.linspace(-30, 74, 60)), zg(*np.meshgrid(np.linspace(-60, 6, 40), np.linspace(-30, 74, 60))), M['be']); hid(sm); tufts(sm, 16000, seed=3, where=keep, s=(.55, 1.05), hue=(1.0, 1.12, .55), pick='LOD2', val=1.6, up=.8)
    boxes('CocRao', [((.11, .11, 1.62), (x, -13.6, .72)) for x in np.arange(-30, 72, 3)], M['be']); rod('KemRao', [([(-30, -13.67, z_), (71, -13.67, z_)], .0042) for z_ in (.35, .70, 1.05, 1.38)], M['kem'])
    P_ = [pole((x, -11.2 + .4 * math.sin(x), 0), h=8.4) for x in (-3, 27, 57, 90)]; wires([(a, b) for p, q in zip(P_[:-1], P_[1:]) for a, b in zip(p, q)], r=.010, sag=.55)
    th = plain('ThungXanh', (.018, .085, .30), .34, coat=.2, smudge=.5); d0 = lathe('Thung', [(0, .0), (.27, .0), (.285, .03), (.285, .30), (.295, .31), (.285, .32), (.285, .60), (.295, .61), (.285, .62), (.285, .88), (.27, .91), (0, .905)], th, 40); hid(d0); ba = plain('BaoCam', (.56, .50, .38), .75, smudge=.3)
    for x, y in ((-1.2, -1.7), (-.55, -2.0), (-1.0, -2.5), (17.6, -1.9), (18.2, -2.2)): c = d0.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.location = (x, y, .03); c.rotation_euler.z = R.uniform(0, 6)
    for i in range(26): o = ico('Bao', .30, 3, .10, i, ba); o.scale = (1.35, .78, .36); o.location = (-15.6 + .82 * (i % 3) + R.uniform(-.04, .04), -2.3 + .50 * ((i // 3) % 3), .20 + .19 * (i // 9)); o.rotation_euler = (R.uniform(-.05, .05), R.uniform(-.05, .05), R.uniform(-.1, .1))
    boxes('Pallet', [((2.7, .10, .03), (-14.8, -2.55 + .17 * k, .085)) for k in range(9)] + [((.09, 1.6, .08), (-15.9 + 1.1 * k, -1.85, .03)) for k in range(3)], plain('GoPallet', (.30, .20, .11), .8))
    G2 = random.Random(8); rung([(x + G2.uniform(-1.6, 1.6), y + G2.uniform(-1.4, 1.4)) for y in (76, 81, 86.5, 92, 99) for x in np.arange(-84, 176, 4.6)] + [(G2.uniform(-66, -30), G2.uniform(12, 72)) for _ in range(34)], seed=4)
    for i, (y, h_, c) in enumerate(((620, 74, (.040, .075, .030)), (1150, 165, (.045, .075, .045)))): xs = np.linspace(-1500, 2400, 1500); zs = h_ * np.clip(.50 + .75 * fb(xs / (190 + 160 * i), 0 * xs + 3.3 * i + 1.7, 0 * xs, 4, 3 + i), .12, 2) + 3.0 * fb(xs / 9, 0 * xs, 0 * xs + i, 3, 9); strip('Doi', np.c_[xs, 0 * xs + y, 0 * xs - 30], np.c_[xs, 0 * xs + y + 60, zs], plain('Doi' + str(i), c, .95))
    light('dawn', SUNNY, rot=0, elev=15, azim=250, sun=8.0, k=4100, sky=.55, fill=.45, fog=0, air=False, exposure=.20, soft=.8); shot('push', lens=28, fstop=16, eye=eye, look=(2.5, 14, 1.5), travel=.95, ease=.05); haze(520, 20, (.85, .825, .77), eye[2], base=.06, patch=.3, far=2600, top=1500); bpy.context.scene.camera.data.clip_end = 30000


# ---------------------------------------------------------------- pigs: one sculpted distance field, meshed with openvdb, kept in blender/cache
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(P, c, r): r = A(r, 'f'); q = (P - A(c, 'f')) / r; k0 = np.sqrt((q * q).sum(-1)) + 1e-9; q = q / r; return k0 * (k0 - 1) / (np.sqrt((q * q).sum(-1)) + 1e-9)
def nem(P, a, b, ra, rb, s=(1, 1, 1)):
    """Round cone from a to b; s stretches it."""
    s = A(s, 'f'); a, b = A(a, 'f') / s, A(b, 'f') / s; pa = P / s - a; ba = b - a; h = np.clip((pa @ ba) / (ba @ ba), 0, 1); return np.sqrt(((pa - h[..., None] * ba) ** 2).sum(-1)) - (ra + (rb - ra) * h)
def nrm(v): v = A(v, 'f'); return v / np.linalg.norm(v)


class Heo:
    """A 95 kg white crossbred pig, feet on z = 0, looking along -Y. Head frame: u to the snout, v up, w to the side."""
    NE = nrm((.40, .14, .90)); HW = 1.13
    def __init__(s, yaw=0.0, pitch=-17.0, roll=0.0, o=(0, -.42, .575), step=.05):
        p, y = rad(pitch), rad(yaw); u = A([0, -math.cos(p), math.sin(p)]); v = A([0, math.sin(p), math.cos(p)]); Z_ = A([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]]); u, v = Z_ @ u, Z_ @ v; w = np.cross(u, v); c, q = math.cos(rad(roll)), math.sin(rad(roll)); v, w = v * c + w * q, w * c - v * q
        s.o = A(o, 'f'); s.R = np.stack([u, v, w], 1).astype('f'); s.step = step; s.E = None; s.key = repr((yaw, pitch, roll, tuple(o), step))
        s.E = s.cham((.070, .032, .030), (.28, .10, .95)); s.TA = s.cham((-.040, .060, .040), (-.18, .80, .57))
    def cham(s, c, d):
        """Where a ray from inside the head, in head coordinates, leaves the skin."""
        d = nrm(d); t = np.arange(0, .16, .0008, 'f'); f = s.dau(A(c, 'f') + t[:, None] * d); i = int(np.argmax(f > 0)); return A(c, 'f') + d * t[i]
    def L(s, P): return (P - s.o) @ s.R
    def W(s, q): return s.o + s.R @ A(q, 'f')
    def dau(s, Q):
        u, v, w = Q[..., 0], Q[..., 1], Q[..., 2]
        h = smin(ell(Q, (0, .022, 0), (.104, .092, .084)), ell(Q, (.050, .043, .043), (.058, .034, .034)), .032); h = smin(h, nem(Q, (.025, -.004, 0), (.196, -.010, 0), .073, .0405, (1, 1, 1.15)), .03)
        h = smin(h, nem(Q, (0, -.074, 0), (.172, -.056, 0), .060, .0225, (1, 1, 1.18)), .018); h = smin(h, ell(Q, (-.014, -.046, .052), (.086, .084, .061)), .03); h = smin(h, ell(Q, (-.070, -.104, 0), (.10, .070, .088)), .045); h = smin(h, ell(Q, (-.042, .084, .062), (.036, .030, .027)), .03)
        dist = np.full(u.shape, 9.0, 'f'); K = [(.200, -.038), (.172, -.046), (.130, -.052), (.102, -.055), (.084, -.058)]
        for (a, b), (c, d) in zip(K[:-1], K[1:]): q = np.clip(((u - a) * (c - a) + (v - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2), 0, 1); dist = np.minimum(dist, np.hypot(u - a - q * (c - a), v - b - q * (d - b)))
        h = h + .0055 * np.exp(-(dist / .0042) ** 2) * ss(w, .006, .018)
        for u0, a in ((.112, .0016), (.130, .0022), (.147, .0024), (.163, .0022), (.178, .0018)): h = h + a * np.exp(-((u - u0 + .20 * w + .003 * np.sin(v * 160 + u0 * 90)) / .0034) ** 2) * ss(v, -.004, .022)
        c, q = math.cos(rad(9)), math.sin(rad(9)); a_, b_ = (u - .212) * c + (v + .006) * q, -(u - .212) * q + (v + .006) * c; D = np.stack([a_, b_, w], -1); e_ = np.sqrt((b_ / np.where(b_ > 0, .0345, .0375)) ** 2 + (w / .0475) ** 2); q_ = (e_ - 1) * .040; ax = np.abs(a_) - .0050
        dia = np.minimum(np.maximum(q_, ax), 0) + np.hypot(np.maximum(q_, 0), np.maximum(ax, 0)) - .0062; h = smin(h, dia, .009); h = smax(h, -ell(D, (.0185, -.001, 0), (.0085, .0265, .036)), .006); h = smax(h, -ell(D, (.0125, .0015, .0182), (.024, .0118, .0086)), .0045); h = h + .0016 * np.exp(-(w / .0022) ** 2) * ss(-b_, .006, .02) * ss(a_, 0, .008)
        if s.E is not None:
            ne = s.NE; t1 = nrm(A([1, .42, 0]) - ne * (A([1, .42, 0]) @ ne)); t2 = np.cross(ne, t1); t2 = t2 * np.sign(t2[1]); p = Q - (s.E - ne * .0100); al, x1, x2 = p @ ne, p @ t1, p @ t2; h = smin(h, np.sqrt((p * p).sum(-1)) - .0226, .013)
            bb = np.where(x2 > 0, .0122, .0084) * (1 - np.clip(np.abs(x1) / .0200, 0, 1) ** 2); da = np.where(np.abs(x1) < .0200, np.abs(x2) - bb, np.hypot(np.abs(x1) - .0200, x2)); h = smax(h, -np.maximum(da, .006 - al), .0018)
            q = np.hypot(x1 / .0290, x2 / .0215); h = h + (al > 0) * (.0013 * np.exp(-((q - 1.0) / .11) ** 2) + .0010 * np.exp(-((q - 1.42) / .10) ** 2) + .0009 * np.exp(-((q - 1.85) / .10) ** 2) * (x2 < 0))
        return h
    def __call__(s, P):
        Q = s.L(P); u = Q[..., 0]; Q = np.stack([u, Q[..., 1], np.abs(Q[..., 2])], -1); x, y, z = P[..., 0], P[..., 1], P[..., 2]; B = np.stack([np.abs(x), y - np.where(x > 0, s.step, -s.step) * (1 - ss(z, .16, .36)), z], -1)
        b = smin(ell(B, (0, .02, .465), (.168, .25, .212)), ell(B, (0, .40, .480), (.178, .47, .190)), .07); b = smin(b, ell(B, (0, .42, .388), (.157, .40, .152)), .05); b = smin(b, ell(B, (0, .80, .487), (.163, .24, .198)), .06); b = smin(b, ell(B, (.082, .83, .395), (.088, .17, .20)), .04); b = smin(b, ell(B, (0, -.07, .35), (.125, .17, .125)), .05)
        for p, q, ra, rb in (((.098, -.01, .36), (.098, -.035, .205), .078, .046), ((.098, -.035, .205), (.096, -.015, .105), .046, .033), ((.096, -.015, .105), (.096, -.045, .030), .033, .037), ((.10, .84, .38), (.105, .78, .265), .095, .066), ((.105, .78, .265), (.105, .905, .165), .060, .041), ((.105, .905, .165), (.104, .895, .085), .040, .033), ((.104, .895, .085), (.104, .865, .030), .033, .037)): b = smin(b, nem(B, p, q, ra, rb), .028)
        b = smin(b, nem(P, s.W((-.05, -.036, 0)), (0, .03, .478), .104, .170), .07); b = smin(b, s.dau(Q), .05); v, w = Q[..., 1], Q[..., 2]; wob = .010 * gn(P[..., 0] * 9, P[..., 1] * 9, P[..., 2] * 9, 3)
        for u0, a in ((-.098, .0065), (-.150, .0055), (-.205, .0035)): b = b + a * np.exp(-((u - u0 + wob - .22 * v) / .0075) ** 2) * ss(.05 - v, 0, .10)
        return b + .0020 * gn(x * 11, y * 11, z * 11) + .0009 * gn(x * 34, y * 34, z * 34, 5)
    def luoi(s, h):
        """Points and quads; only blocks of voxels near the skin are worked out."""
        import hashlib, openvdb as vdb
        os.makedirs(HERE + '/cache', exist_ok=True); f = HERE + '/cache/heo_' + hashlib.md5((HEO_SRC + s.key + repr(h)).encode()).hexdigest()[:12] + '.npz'
        if os.path.exists(f): z = np.load(f); return z['V'], z['F']
        lo = A([-.30, -.86, -.012], 'f'); m = [int(math.ceil(q / h / 4)) for q in (.60, 2.0, .90)]; I = np.stack(np.meshgrid(*[np.arange(q) for q in m], indexing='ij'), -1).reshape(-1, 3); d = np.concatenate([s(lo + (I[k:k + 200000] * 4 + 1.5).astype('f') * h) for k in range(0, len(I), 200000)]); a = np.repeat(np.repeat(np.repeat(np.where(d > 0, 3.0, -3.0).astype('f').reshape(m), 4, 0), 4, 1), 4, 2)
        J = I[np.abs(d) < 3.6 * h + .016]; o = np.stack(np.meshgrid(*[np.arange(4)] * 3, indexing='ij'), -1).reshape(-1, 3)
        for k in range(0, len(J), 5000): X = (J[k:k + 5000, None] * 4 + o).reshape(-1, 3); a[X[:, 0], X[:, 1], X[:, 2]] = np.clip(s(lo + X.astype('f') * h) / h, -3, 3)
        g = vdb.FloatGrid(); g.background = 3.0; g.copyFromArray(a); V, F = g.convertToQuads(0.0); V = V.astype('f') * h + lo; print('PIG', len(J), 'blocks', len(V), 'points'); np.savez(f, V=V, F=F); return V, F
HEO_SRC = open(os.path.abspath(__file__)).read(); HEO_SRC = HEO_SRC[HEO_SRC.index('def smin'):HEO_SRC.index('HEO_SRC =')]


def soi(name, P, D, N, L, w, mat, bend=.22):
    """Bristles: thin blades of two pieces, in one mesh."""
    n = len(P); L = L[:, None]; r = np.cross(D, G.normal(size=(n, 3))); r /= np.linalg.norm(r, axis=1)[:, None] + 1e-9; r = r * (w / 2); a = P - N * .0012; b = a + D * L * .55; c = a + D * L - N * L * bend
    V = np.stack([a - r, a + r, b + r * .8, b - r * .8, c], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 5; F = [tuple(q) for q in (k + A([0, 1, 2, 3])).tolist()] + [tuple(q) for q in (k + A([3, 2, 4])).tolist()]; return mesh(name, V.tolist(), F, mat, True)


HM = {}
def heo_mats():
    if HM: return HM
    da = plain('DaHeo', (.575, .385, .325), .50, smudge=.35, sss=.14, bump=.22, bscale=420); stain(da, 'hong', (.47, .215, .185), rough=.36, new=False); stain(da, 'ban', (.115, .074, .042), rough=.78, noise_=.20, new=False); stain(da, 'mong', (.05, .035, .025), rough=.6, new=False); nhan_da(da)
    ta = plain('TaiHeo', (.61, .42, .36), .52, smudge=.3, sss=.12, bump=.16, bscale=380); nhan_da(ta, 600.0, .0003, .4); nt = ta.node_tree; t = T(nt); out = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); b = out.inputs['Surface'].links[0].from_socket; tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); mi = nt.nodes.new('ShaderNodeMixShader'); mi.inputs[0].default_value = .22
    ob = t('ShaderNodeTexCoord').outputs['Object']; vn_ = t('ShaderNodeTexNoise', Vector=ob, Scale=38.0, Detail=6.0, Roughness=.62, Distortion=1.6).outputs[0]; nt.links.new(t.mix(t.ramp(vn_, .48, .66), (.80, .34, .225), (.56, .15, .095)), tr.inputs['Color']); nt.links.new(b, mi.inputs[1]); nt.links.new(tr.outputs[0], mi.inputs[2]); nt.links.new(mi.outputs[0], out.inputs['Surface'])
    HM.update(da=da, tai=ta, long=leaf_mat('LongHeo', (.62, .50, .36), (.95, .74, .48), .40)); return HM
def nhan_da(m, scale=520.0, dist=.00050, k=.55):
    """Leathery relief: small cells between fine folds, as on real skin."""
    nt = m.node_tree; t = T(nt); b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); ob = t('ShaderNodeTexCoord').outputs['Object']; s_ = b.inputs['Normal']; old = s_.links[0].from_socket if s_.links else None
    w = t('ShaderNodeVectorMath', dict(operation='ADD')); no_ = t('ShaderNodeTexNoise', Vector=ob, Scale=70.0, Detail=3.0); sc = t('ShaderNodeVectorMath', dict(operation='SCALE')); nt.links.new(no_.outputs['Color'], sc.inputs[0]); sc.inputs['Scale'].default_value = .010; nt.links.new(ob, w.inputs[0]); nt.links.new(sc.outputs[0], w.inputs[1])
    f1, f2 = (t.ramp(t('ShaderNodeTexVoronoi', dict(feature='DISTANCE_TO_EDGE'), Vector=w.outputs[0], Scale=q).outputs['Distance'], 0, .16) for q in (scale, scale * .42)); bu = t('ShaderNodeBump', Strength=k, Distance=dist, Height=t.math('ADD', t.math('MULTIPLY', f1, .55), f2))
    if old: nt.links.new(old, bu.inputs['Normal'])
    nt.links.new(bu.outputs[0], s_); return m
def mat_heo(d):
    """A brown eye that looks along d: oval pupil, darker ring, a little white in the corners."""
    m = plain('MatHeo', (.05, .03, .02), .04, coat=1.0, smudge=.0); nt = m.node_tree; t = T(nt); b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); ob = t('ShaderNodeTexCoord').outputs['Object']
    n_ = t('ShaderNodeVectorMath', dict(operation='NORMALIZE')); nt.links.new(ob, n_.inputs[0]); c = t('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT')); nt.links.new(n_.outputs[0], c.inputs[0]); c.inputs[1].default_value = tuple(float(q) for q in nrm(d)); c = c.outputs['Value']
    st = t('ShaderNodeTexNoise', Vector=ob, Scale=620.0, Detail=4.0).outputs[0]; ir = t.mix(t.ramp(st, .35, .65), (.050, .024, .011), (.150, .080, .034)); ir = t.mix(t.ramp(c, .790, .860), (.018, .010, .007), ir); q = t.mix(t.ramp(c, .765, .795), (.33, .225, .19), ir); nt.links.new(t.mix(t.ramp(c, .938, .957), q, (.003, .003, .003)), b.inputs['Base Color']); return m


def heo(yaw=0.0, pitch=-17.0, roll=0.0, h=.0032, n=34000, lop=.55, dirt=.5, seed=1, o=(0, -.42, .575)):
    """All parts of one pig, hidden originals for bay()."""
    M = heo_mats(); H = Heo(yaw, pitch, roll, o); V, F = H.luoi(h); ob = mesh('DaHeo', V.tolist(), F.tolist(), M['da'], True); Q = H.L(V); w = np.abs(Q[:, 2]); q3 = np.stack([Q[:, 0], Q[:, 1], w], -1); de = np.linalg.norm(q3 - H.E, axis=1); x, y, z = V.T; no = fb(x * 7, y * 7, z * 7, 4, seed); n2 = fb(x * 26, y * 26, z * 26, 3, seed + 4)
    hong = np.clip(.72 * ss(Q[:, 0], .196, .212) * (Q[:, 1] > -.05) + .50 * np.exp(-(de / .023) ** 2) + .30 * ss(Q[:, 0], .11, .20) + .25 * ss(.05 - Q[:, 1], .10, .2) + .55 * no + .25 * n2, 0, 1); ban = np.clip(1.05 * ss(.30 - z + .14 * no + .05 * n2, 0, .20) * (.60 + .40 * ss(n2 + .5 * no, -.40, .35)) + dirt * ss(no + .45 * n2, .0, .52) * (.35 + .65 * (Q[:, 0] < .02)) + .75 * ss(n2 + .3 * no, .16, .42) * ss(Q[:, 0], .185, .205), 0, 1)
    paintv(ob, 'hong', hong); paintv(ob, 'ban', ban); paintv(ob, 'mong', ss(.048 - z, 0, .008)); parts = [ob]; me = ob.data; N = np.zeros(len(V) * 3, 'f'); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    rg = np.random.default_rng(seed); ok = (Q[:, 0] < .200) & (de > .017) & (z > .10); i = rg.choice(np.nonzero(ok)[0], n); hd = ss(Q[i, 0], -.14, -.02)[:, None]; fl = (1 - hd) * A([0, 1, -.18]) - hd * H.R[:, 0]; Ni = N[i]; tg = fl - Ni * (fl * Ni).sum(1)[:, None]; tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-6; D = tg * .86 + Ni * .42 + rg.normal(size=(n, 3)) * .17; D /= np.linalg.norm(D, axis=1)[:, None]
    parts.append(soi('LongHeo', V[i] + rg.normal(size=(n, 3)) * h * .4, D, Ni, (.011 + .013 * rg.random(n)) * (1 - .5 * hd[:, 0]) * (1 + .7 * ss(z[i], .60, .68) * (1 - hd[:, 0])), .00034, M['long']))
    for sd in (-1, 1):
        f = lambda q: H.W((q[0], q[1], q[2] * sd)); ey = ico('MatHeo', .0202, 5, 0, 1, mat_heo(H.R @ (A([.60, .10, .79]) * A([1, 1, sd])))); ey.location = f(H.E - H.NE * .0100); parts.append(ey); ne = H.NE; t1 = nrm(A([1, .42, 0]) - ne * (A([1, .42, 0]) @ ne)); t2 = np.cross(ne, t1); t2 = t2 * np.sign(t2[1]); k = 40; a = rg.uniform(.10, .92, k) * math.pi
        c1 = np.cos(a) * .0190; c2 = .0124 * (1 - (c1 / .0200) ** 2) + .0010; pl = H.E - ne * .0100 + c1[:, None] * t1 + c2[:, None] * t2 + np.sqrt(np.maximum(.0224 ** 2 - c1 ** 2 - c2 ** 2, 1e-7))[:, None] * ne; dl = ne * .85 + np.cos(a)[:, None] * .35 * t1 + (np.sin(a) * .25 - .12)[:, None] * t2 + rg.normal(size=(k, 3)) * .10; g = lambda q: (q * A([1, 1, sd])) @ H.R.T; dl = g(dl); dl /= np.linalg.norm(dl, axis=1)[:, None]; parts.append(soi('MiHeo', g(pl) + H.o, dl, g(np.tile(ne, (k, 1))) * .3, rg.uniform(.009, .015, k), .00030, M['long'], .5))
        # the ear: a cupped blade that leans over and forward
        NS_, NT_, LG = 44, 29, .205; u, v, w_ = H.R[:, 0], H.R[:, 1], H.R[:, 2] * sd; d0, d1 = nrm(-.22 * u + .82 * v + .52 * w_), nrm(.78 * u + (.42 - .95 * lop) * v + .52 * w_); n0 = nrm(.80 * u + .06 * v + .50 * w_); c = f(H.TA) - d0 * .030; org = c.copy(); g_ = np.zeros((NS_, NT_, 3)); tt = np.linspace(-1, 1, NT_)
        for a in range(NS_): s_ = a / (NS_ - 1); d = nrm(d0 * (1 - s_ ** 1.35) + d1 * s_ ** 1.35); nn = nrm(n0 - d * (n0 @ d)); e1 = np.cross(d, nn); hw = .071 * (math.sin(math.pi * (.13 + .855 * s_ ** .92)) ** .80) + .004; cup = 1.05 * (1 - s_) ** 1.6 + .30; g_[a] = c + e1 * (hw * np.sin(tt * (1.0 + .45 * (1 - s_)))[:, None] / math.sin(1.0 + .45 * (1 - s_))) + nn * (hw * cup * (np.abs(tt) ** 1.8) + .0014 * np.sin(tt * 4 + s_ * 9) * s_)[:, None]; c = c + d * LG / NS_
        idx = np.arange(NS_ * NT_).reshape(NS_, NT_); ta = mesh('TaiHeo', (g_.reshape(-1, 3) - org).tolist(), np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4).tolist(), M['tai'], True); ta.location = org; so = ta.modifiers.new('t', 'SOLIDIFY'); so.thickness = .0040; so.offset = 0; su = ta.modifiers.new('s', 'SUBSURF'); su.levels = su.render_levels = 1; ta['tai'] = sd; parts.append(ta)
        rim = np.concatenate([g_[9:, 0], g_[-1], g_[9:, -1]]); mid = np.concatenate([g_[9:, 4], np.tile(g_[-5, NT_ // 2], (NT_, 1)), g_[9:, -5]]); q = rg.integers(0, len(rim), 520); dr = rim[q] - mid[q]; dr /= np.linalg.norm(dr, axis=1)[:, None] + 1e-6; bk = g_[8:].reshape(-1, 3)[rg.integers(0, (NS_ - 8) * NT_, 1500)]; dk = np.tile(nrm(d0 + d1 - n0 * .8), (1500, 1)) + rg.normal(size=(1500, 3)) * .25; dk /= np.linalg.norm(dk, axis=1)[:, None]
        lo = soi('LongTai', np.concatenate([rim[q] + rg.normal(size=(520, 3)) * .001, bk]) - org, np.concatenate([nrm(d1) * .55 + dr * .6 + rg.normal(size=(520, 3)) * .16, dk]), np.concatenate([dr, dk]) * 0, np.concatenate([rg.uniform(.008, .017, 520), rg.uniform(.006, .011, 1500)]), .00030, M['long']); lo.location = org; lo['tai'] = sd; parts.append(lo)
    a = np.linspace(0, 1, 40); tl = np.stack([.026 * np.sin(a * 9.5) * a ** .4, 1.035 + .05 * a + .022 * np.cos(a * 9.5) * a ** .4, .56 - .085 * a], 1); parts.append(rod('DuoiHeo', [(tl.tolist(), (.0125 * (1 - a) ** .7 + .003).tolist())], M['da'], 6)); [hid(q) for q in parts]; return dict(parts=parts, H=H)


def bay(K, loc, rot=0.0, s=1.0):
    """One pig on the floor. Returns its empty and the copies."""
    e_ = bpy.data.objects.new('Heo', None); bpy.context.scene.collection.objects.link(e_); e_.location = loc; e_.rotation_euler.z = rad(rot); e_.scale = (s,) * 3; L = []
    for o in K['parts']: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.parent = e_; L.append(c)
    return e_, L


# ---------------------------------------------------------------- the pen: gate of galvanised tube, chain and padlock, pigs behind it
def xich(name, P, mat, r=.0034, l=.0300, w=.0205, first=0):
    """A chain along a path: oval links, each a quarter turn on from the last."""
    P = A(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, int(round(d[-1] / (l - 2.15 * r)))); q = np.linspace(0, d[-1], n + 1); C = np.stack([np.interp(q, d, P[:, k]) for k in range(3)], 1); L = []; b = np.arange(16) / 16 * 2 * math.pi
    for i in range(n):
        c, t_ = (C[i] + C[i + 1]) / 2, nrm(C[i + 1] - C[i]); s1 = nrm(np.cross(t_, (0, 0, 1) if abs(t_[2]) < .8 else (1, 0, 0))); s2 = np.cross(t_, s1); a = rad(42 + 90 * ((i + first) % 2) + G.uniform(-14, 14)); e1 = s1 * math.cos(a) + s2 * math.sin(a); k = w / 2 - r
        L.append(([tuple(c + t_ * (math.cos(v) * k + (1 if math.cos(v) > 0 else -1) * (l - w) / 2) + e1 * math.sin(v) * k) for v in b], r))
    return rod(name, L, mat, 8, True)
def holder(name, loc): e_ = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e_); e_.location = loc; return e_
def hang(e_, obs):
    for o in obs: o.parent = e_; o.matrix_parent_inverse = Matrix.Translation(-e_.location)
def damp(t0, a, f, k): return lambda s: 0.0 if s < t0 else a * math.sin(2 * math.pi * f * (s - t0)) * math.exp(-(s - t0) / k)
def nhuc(L, H, K_):
    """Shape keys through the whole head: 'day' pushes it forward, 'hit' lifts the snout."""
    for o in L:
        me = o.data
        if not isinstance(me, bpy.types.Mesh): continue
        co = np.zeros(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); Q = H.L(co + A(o.location, 'f')); u = Q[:, 0]; o.shape_key_add(name='Goc', from_mix=False)
        for name, d in (('day', ss(u, -.32, -.04)[:, None] * A([.016, .003, 0])), ('hit', ss(u, .125, .20)[:, None] * A([-.0015, .0065, 0]))):
            if np.abs(d).max() < 1e-5: continue
            k = o.shape_key_add(name=name, from_mix=False); k.data.foreach_set('co', (co + (d @ H.R.T)).astype('f').ravel())
            for s_, v in K_[name]: k.value = v; k.keyframe_insert('value', frame=1 + s_ * FPS)


def o_khoa(at, dong, thep, den):
    """Brass padlock hanging from the point at, on a holder of its own."""
    e_ = holder('OKhoa', at); q = np.linspace(math.pi, 0, 13); th = [(-.0175, 0, -.044), (-.0175, 0, -.030)] + [(.0175 * math.cos(v), 0, -.0175 + .0175 * math.sin(v)) for v in q] + [(.0175, 0, -.030), (.0175, 0, -.044)]; O = [rod('Quai', [(th, .0043)], thep, 12)]
    b = box('ThanKhoa', (.064, .026, .056), (0, 0, -.066), dong, .0048); O += [b, box('MatKhoa', (.050, .0012, .040), (0, -.0133, -.067), dong, .0006)]; ri = lathe('VanhKhoa', [(0, 0), (.0088, 0), (.0092, .0012), (.0076, .0024), (0, .0022)], thep, 36); ri.rotation_euler.x = math.pi / 2; ri.location = (0, -.0136, -.070); O.append(ri); O += [box('LoKhoa', (.0021, .0012, .0092), (0, -.0160, -.0705), den, .0003)]
    for o in O: o.parent = e_
    return e_, O


def cong_chuong():
    """The gate in the plane y = 0; latch post at x = -.275. Returns the holder of the gate and the one of the lock."""
    ma = dom(dom(plain('ThepMa', (.42, .435, .44), .40, metal=.72, smudge=.7), (.20, .075, .030), 24, .575, .66, .85, .85), (.115, .075, .042), 9, .56, .84, .85, .8, low=(.18, .62)); X = [-.20 + .15 * k for k in range(11)]; O = [rod('SongCua', [([(x, 0, .11), (x, 0, .895)], .0118) for x in X[1:-1]], ma, 14), rod('KhungCua', [([(x, 0, .05), (x, 0, .955)], .0172) for x in (X[0], X[-1])] + [([(X[0], 0, z), (X[-1], 0, z)], .0162) for z in (.11, .895)], ma, 18)]
    O.append(boxes('MoiHan', [((.029, .029, .010), (x, 0, z), (0, 0, G.uniform(0, 90))) for x in X[1:-1] for z in (.128, .877)], dom(plain('MoiHan', (.20, .19, .18), .7, metal=.4), (.17, .06, .025), 60, .45, .6, .9, .9))); rod('TruCong', [([(-.275, .004, -.05), (-.275, .004, 1.08)], .0300)], ma, 24); boxes('NapTru', [((.066, .066, .008), (-.275, .004, 1.083))], ma)
    e1 = holder('BanLe', (X[-1], 0, 0)); hang(e1, O); xi = dom(plain('Xich', (.34, .345, .345), .36, metal=.85, smudge=.7), (.20, .080, .030), 55, .50, .66, .8, .85, ob=True); at = (-.236, -.0600, .640)
    loop = [(-.229, -.056, .636), (-.203, -.037, .646), (-.177, -.020, .655), (-.171, .012, .660), (-.196, .031, .662), (-.236, .040, .661), (-.279, .044, .660), (-.314, .024, .658), (-.318, -.012, .655), (-.300, -.040, .648), (-.268, -.056, .640), (-.243, -.061, .636)]; C = [xich('XichVong', loop, xi), xich('XichDuoi', [(-.249, -.066, .632), (-.262, -.070, .604), (-.266, -.069, .570), (-.267, -.068, .530)], xi, first=1)]
    e2, _ = o_khoa(at, dom(plain('Dong', (.41, .285, .120), .36, metal=1.0, smudge=.7, bump=.05, bscale=300), (.11, .070, .035), 34, .54, .78, .75, .7, ob=True), dom(plain('ThepQuai', (.50, .51, .52), .22, metal=1.0, smudge=.6), (.20, .08, .03), 60, .60, .70, .7, .8, ob=True), plain('LoToi', (.006, .005, .004), .9)); return e1, e2, C


def chuong_lon():
    """Old open pig house: half-height walls, daylight and trees behind them."""
    M = nha_mats(); tu = pbr('worn_mossy_plasterwall', 2.2, tint=(.92, .86, .74), bump=.7, sat=.8); ground('SanChuong', -4, 5, -3.2, 5, 90, lambda x, y: .005 * nz((x, y, 0), 2.2) + .0016 * nz((x, y, 0), 14), pbr('concrete_floor_damaged_01', 2.0, tint=(.56, .47, .36), bump=.8, wet=.35, grime=.8, sat=.9))
    for n, sz, c in (('Tru', (.21, .22, 1.24), (-.435, .06, .62)), ('Tru2', (.21, .22, 1.24), (1.47, .06, .62)), ('Tuong', (2.6, .12, .98), (-1.80, .06, .49)), ('Tuong2', (2.6, .12, .98), (2.84, .06, .49)), ('Ngan', (.12, 4.7, .92), (-2.25, 2.4, .46)), ('Ngan2', (.12, 4.7, .92), (2.75, 2.4, .46)), ('Sau', (9.5, .14, .94), (.2, 4.75, .47)), ('Cot', (.18, .18, 2.8), (-1.42, 4.75, 1.4)), ('Cot2', (.18, .18, 2.8), (1.95, 4.75, 1.4)), ('Cot3', (.18, .18, 2.8), (-3.9, 4.75, 1.4))): box(n, sz, c, tu, .012)
    boxes('Mai', [((13, 11.4, .03), (0, .25, 2.80))], M['tran']); boxes('XaMai', [((13, .07, .14), (0, y, 2.70)) for y in (-3, -1.2, .6, 2.4, 4.2, 5.7)], plain('GoXa', (.12, .075, .045), .8)); boxes('OngNuoc', [((4.8, .030, .030), (.2, 4.64, .62))], M['nhua'])
    gd = ground('Vuon', -40, 40, 4.8, 70, 60, lambda x, y: .10 * nz((x, y, 0), .35), pbr('leafy_grass', 2.4, tint=(.85, 1.0, .60), bump=.6)); tufts(gd, 1500, seed=2, where=lambda p, n: p.y < 26 and abs(p.x) < 14, s=(.8, 1.7), hue=(1.0, 1.15, .5), pick='LOD2', val=1.9, up=.8); G2 = random.Random(4); woods([(G2.uniform(-12, 13), G2.uniform(13, 24), 0) for _ in range(12)], s=(.75, 1.15), near=1, seed=6); backwoods(27, 60, 46, seed=5, s=(1.6, 2.6), x=46); return M


def mui(K, sx, sy, rot, s=1.0):
    """The pig K with its snout at (sx, sy)."""
    q = K['H'].W((.232, -.006, 0)) * s; c, d = math.cos(rad(rot)), math.sin(rad(rot)); return bay(K, (sx - c * q[0] + d * q[1], sy - d * q[0] - c * q[1], 0), rot, s)


if XEM == 'ga':
    dan_kit(); ground('San', -3, 3, -2, 3, 4, lambda x, y: 0, plain('NenThu', (.33, .27, .19), .9))
    for l in range(4):
        for i, o in enumerate(GA[l]['poses'][:3]): c = o.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.location = (-.95 + .56 * l + .02 * i, .42 * i, 0); c.rotation_euler.z = rad((-150, -60, 20)[i])
    shot('static', lens=50, fstop=16, eye=(-.1, -2.3, .55), look=(-.1, .2, .20)); light('day', SUNNY, rot=130, elev=35, azim=-60, sun=5, k=5000, sky=.8, fill=.6, fog=0, air=False, exposure=.1)
elif SHOT == 'trai02':
    S(bpy.context.scene.eevee, 'shadow_pool_size', '1024')
    M = nha_mats(); M['be'] = pbr('concrete_moss', 1.4, tint=(.85, .82, .76), bump=.4, sat=.4); eye, look = (-.75, 0, .66), (.35, 12, .42); PAN = nha_ga(M); nen(eye); dan_kit(); dan(eye, look, PAN)
    trong_nha(20, 62, 19); motes((.4, 3.2, 1.0), (4.5, 6, 1.8), n=700, r=(.0004, .0012), strength=1.0)
    shot('push', lens=35, fstop=5.6, eye=eye, look=look, travel=.34, focus=(.2, 3.6, .3), ease=.05)
elif SHOT == 'trai04':
    M = nha_mats(); M['be'] = pbr('concrete_moss', 1.4, tint=(.85, .82, .76), bump=.4, sat=.4); px, py = LINES[1], 3.71; eye, look = (px - .80, py - 1.05, .50), (px + .05, py + .10, .175); PAN = nha_ga(M, py); nen(eye, 70000); dan_kit()
    dan(eye, look, PAN, seed=8, half=24, skip=lambda x, y: math.hypot(x - px, y - py) < .55 or (x - eye[0]) * (look[1] - eye[1]) - (y - eye[1]) * (look[0] - eye[0]) < 0 and math.hypot(x - eye[0], y - eye[1]) < .55, hand=[(px + .315, py + .10, rad(198), 'mo'), (px - .05, py + .345, rad(-96), 'nhin'), (px - .36, py + .20, rad(-20), 'mo'), (px + .30, py - .28, rad(118), 'nhin')])
    b = base['Bag'](); feathers(b, A([(px - .092, py - .055), (px + .060, py - .100), (px - .02, py + .104)]), A([.6, 2.4, 4.0]), A([.044, .030, .036]), A([.0075, .0055, .0065]), A([.047, .046, .047])); th = G.uniform(0, 6.28, 34); rh = G.uniform(.084, .126, 34)
    for q_, r_ in zip(th, rh): base['egg'](b, (px + r_ * math.cos(q_), py + r_ * math.sin(q_), .0425), A((1, .7, .7)) * G.uniform(.0012, .0024), A((.34, .22, .09)) * G.uniform(.6, 1.1), 1, G.uniform(-30, 30), 6)
    b.build('SotLai'); trong_nha(17.1, 62, 19); motes((px, py + .3, .5), (1.6, 2.2, 1.0), n=420, r=(.0003, .0008), strength=.8)
    shot('push', lens=45, fstop=5.0, eye=eye, look=look, travel=.13, focus=(px - .08, py - .10, .09), ease=.05)
elif XEM in ('lon', 'dau'):
    K = heo(-12, -9, 3, h=.0021, n=42000, lop=.22, seed=2); ground('San', -4, 4, -3, 4, 4, lambda x, y: 0, plain('NenThu', (.30, .28, .25), .9)); L_x = {'lon': ((-1.35, 0, 8), (-.25, .1, -38), (1.15, .2, -90)), 'dau': ((0, 0, 8),)}[XEM]
    for x, y, r in L_x: bay(K, (x, y, 0), r)
    if XEM == 'lon': shot('static', lens=45, fstop=16, eye=(.25, -4.6, 1.05), look=(.25, 0, .42))
    else: shot('static', lens=60, fstop=11, eye=(.12, -1.9, .72), look=(-.03, -.4, .56))
    light('day', SUNNY, rot=130, elev=35, azim=-60 + 180, sun=5, k=5000, sky=.8, fill=.6, fog=0, air=False, exposure=.1)
elif SHOT == 'trai01':
    trai_ngoai()
elif SHOT == 'trai03':
    M = chuong_lon(); e1, e2, C = cong_chuong(); K0 = heo(-12, -9, 3, h=.0021, n=42000, lop=.22, seed=2); K1 = heo(14, -6, 0, h=.0046, n=15000, lop=.45, seed=3); K2 = heo(-22, -33, -4, h=.0046, n=15000, lop=.10, seed=4)
    h0, H0L = mui(K0, .175, -.030, -10); nhuc(H0L, K0['H'], dict(day=[(0, .15), (.42, .10), (.62, 1.0), (.80, .75), (1.12, .30), (1.30, .85), (1.50, .55), (1.85, .45)], hit=[(0, 0), (.30, .1), (.62, .9), (.74, .25), (.86, .8), (1.0, .1), (1.34, .1), (1.46, .8), (1.58, .2), (1.72, .7), (1.85, .3)]))
    for o in H0L:
        if 'tai' in o.keys():
            t0, sd = (.22, 1) if o['tai'] > 0 else (.98, -1)
            for s_, v in ((0, 0), (t0, 0), (t0 + .07, 1), (t0 + .15, -.25), (t0 + .22, .7), (t0 + .32, -.1), (t0 + .42, 0)): o.rotation_euler = (rad(-9 * v), rad(sd * 10 * v), rad(sd * 24 * v)); o.keyframe_insert('rotation_euler', frame=1 + s_ * FPS)
    for K, x, y, r, s in ((K1, -.34, 2.05, 9, .97), (K2, 1.62, 1.95, -84, 1.0), (K1, .28, 3.35, 164, 1.03), (K2, -1.45, 3.0, 58, .95), (K1, 2.0, 3.6, -120, 1.0)): bay(K, (x, y, 0), r, s)
    dz, dx, dy = damp(.60, .20, 3.1, .30), damp(.62, 7.0, 2.2, .75), damp(.62, 5.0, 2.6, .70); d2 = damp(1.28, .10, 3.1, .25)
    for f in range(1, int(SEC * FPS) + 3, 2): s_ = (f - 1) / FPS; e1.rotation_euler.z = rad(dz(s_) + d2(s_)); e1.keyframe_insert('rotation_euler', index=2, frame=f); e2.rotation_euler = (rad(dx(s_)), rad(4 + dy(s_)), rad(-7)); e2.keyframe_insert('rotation_euler', frame=f)
    light('dawn', MIST, leak=True, air=False, elev=15, azim=20, sun=17, rot=200, k=4200, sky=.95, fill=.70, tint=(1.04, 1.0, .93), exposure=.34, soft=1.2)
    lamp('AREA', (-1.5, -2.1, 1.9), (.12, 0, .56), 46, 5600, 1.3, 1.0, volume=0, spec=.45); lamp('AREA', (1.4, -1.6, 1.3), (.2, 0, .55), 12, 4600, 1.0, .8, volume=0, spec=.2); lamp('AREA', (.3, 2.2, 2.6), (.3, 2.2, 0), 60, 5900, 4.5, 4.0, volume=0, spec=.1)
    fog(.010, (.97, .94, .86), (9.5, 8.0, 2.75), (.2, 1.6, .97), g=.55, falloff=30, patchy=.5, base=1); motes((.1, .6, .75), (2.6, 3.2, 1.3), n=520, r=(.0003, .0009), strength=.9)
    shot('push', lens=42, fstop=6.3, eye=(.06, -1.55, .735), look=(.065, .05, .565), travel=.16, focus=(.10, .02, .58), ease=.05)


done(OUT, 1024, 512)