# cong01: a kerb drain swallowing a downpour, seen from ankle height.
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import random, math
from math import pi, sin, cos, atan2, hypot
start(24); R = random.Random(11)
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
OX0, OX1, OY0, OY1 = -.37, .37, -.55, -.07                    # the opening inside the iron frame
W, LX, R0, G = OY1 - OY0, OX1 - OX0, .16, 9.8
SM = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
_d = np.linspace(0, 5, 2500); _v = .46 + .46 * (1 - SM(_d / .36)); _T = np.concatenate([[0], np.cumsum(np.diff(_d) / _v[1:])])
speed_ = lambda d: np.interp(d, _d, _v); trav = lambda d: np.interp(d, _d, _T)


def field(x, y):
    """Distance to the opening, and which stream line a point sits on."""
    x, y = np.asarray(x, float), np.asarray(y, float); qx, qy = np.clip(x, OX0, OX1), np.clip(y, OY0, OY1); ox, oy = x - qx, y - qy
    far = np.where(oy < 0, W + np.arctan2(-oy, ox) * R0, np.where(oy > 0, -np.arctan2(oy, ox) * R0, OY1 - qy))
    near = np.where(oy < 0, W + R0 * pi / 2 + LX + np.arctan2(-ox, -oy) * R0, np.where(oy > 0, -R0 * pi / 2 - LX - np.arctan2(-ox, oy) * R0, W + R0 * pi + LX + qy - OY0))
    side = np.where(oy < 0, W + R0 * pi / 2 + OX1 - x, -R0 * pi / 2 - (OX1 - x))
    return np.hypot(ox, oy), np.where(ox > 0, far, np.where(ox < 0, near, side))


def ground(x, y, d): return -.012 + .012 * SM((d - .03) / .27) + .03 * np.clip(-.62 - np.asarray(y, float), 0, 9)


def level(x, y):
    d, _ = field(x, y); a = -.005 + .027 * SM(d / .36) + .004 * np.clip(np.asarray(x, float) - OX1, 0, 9); b = ground(x, y, d) + .003
    return .5 * (a + b + np.sqrt((a - b) ** 2 + .004 ** 2))


def stream(kind='mat'):
    """Storm water. UV = (stream line, seconds left to the drop): every pattern rides on the current."""
    m = bpy.data.materials.new('Nuoc_' + kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); fall = kind == 'man'
    uv = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeUVMap', dict(uv_map='UVMap')).outputs[0]); U, V = uv.outputs['X'], uv.outputs['Y']
    tm = t.math('ADD', V, 0.0); drive(tm.node.inputs[1], 'frame/60')
    def nz(a, b, w=1.5, det=2.0, dist=.3):
        n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('MULTIPLY', U, a), Y=t.math('MULTIPLY', tm, b)), Scale=1.0, Detail=det, Distortion=dist)
        drive(n.inputs['W'], 'frame/60*%f' % w); return t.math('SUBTRACT', n.outputs[0], .5)
    dep = t('ShaderNodeAttribute', dict(attribute_name='dep')).outputs['Fac']; pos = t('ShaderNodeNewGeometry').outputs['Position']
    H = 0.0; amp = t.ramp(dep, .002, .020, .42, 1.0) if not fall else 1.0
    for a, b, k, w in ((5, 4.2, .0110, .8), (15, 11, .0082, 1.8), (30, 22, .0036, 2.4), (62, 44, .0013, 3.0), (52, 3.0, .0022, .7)): H = t.math('ADD', H, t.math('MULTIPLY', nz(a, b, w), k * (1.0 if not fall else 1.5)))
    H = t.math('MULTIPLY', H, amp)
    if not fall:                                                                              # ripples that stand still while the water runs through them
        n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('MULTIPLY', U, 17.0), Y=t.math('MULTIPLY', V, 34.0)), Scale=1.0, Detail=1.5, Distortion=.6); drive(n.inputs['W'], 'frame/60*.9'); H = t.math('ADD', H, t.math('MULTIPLY', t.math('SUBTRACT', n.outputs[0], .5), t.math('MULTIPLY', t.ramp(dep, .003, .016, .35, 1.0), .0056)))
    if not fall:
        for i in range(9):                                                                    # rings: each layer strikes somewhere new every .42 s
            P_ = .42; off = i / 9.0; mv = t('ShaderNodeMapping', Vector=pos)
            for ax, k, k2 in ((0, 7.31, .46), (1, 3.77, 0.0)): drive2(mv.inputs['Location'], ax, 'floor(frame/60/%f+%f)*%f+%f*frame/60' % (P_, off, k + i, k2))
            sc = 12.0 + i * 1.7; vo = t('ShaderNodeTexVoronoi', dict(voronoi_dimensions='2D', feature='F1'), Vector=mv, Scale=sc, Randomness=1.0)
            cl = t('ShaderNodeSeparateColor', Color=vo.outputs['Color']); base = t.math('ADD', 0.0, 0.0); drive(base.node.inputs[0], 'fmod(frame/60/%f+%f,1)*%f' % (P_, off, P_))
            age = t.math('SUBTRACT', base, t.math('MULTIPLY', cl.outputs[0], .12)); live = t.math('MULTIPLY', t.ramp(age, .0, .012), t.ramp(age, .03, .19, 1.0, 0.0))
            dd = t.math('SUBTRACT', t.math('DIVIDE', vo.outputs['Distance'], sc), t.math('MULTIPLY', age, .17))
            ring = t.math('MULTIPLY', t.math('SINE', t.math('MULTIPLY', dd, 760.0)), t.ramp(t.math('ABSOLUTE', dd), 0.0, .0075, 1.0, 0.0))
            H = t.math('ADD', H, t.math('MULTIPLY', t.math('MULTIPLY', ring, live), t.math('MULTIPLY', t.ramp(cl.outputs[1], .25, .9, .25, 1.0), .00085)))
    grit = t('ShaderNodeTexVoronoi', dict(voronoi_dimensions='2D'), Vector=pos, Scale=130.0); g_ = t.math('MULTIPLY', t('ShaderNodeSeparateColor', Color=grit.outputs['Color']).outputs[0], 1.0)
    bed = t.mix(g_, (.010, .010, .010), (.050, .046, .040)); murk = t.mix(t.ramp(nz(3, 2, .3), -.2, .2), (.050, .038, .026), (.086, .067, .047))
    c = t.mix(t.math('SUBTRACT', 1.0, t.math('EXPONENT', t.math('DIVIDE', dep, -.0055))), bed, murk) if not fall else murk
    foam = t.math('MULTIPLY', t.ramp(nz(70, 9, .9, 3.0, .8), .07, .20), t.ramp(nz(9, 5, .5), -.04, .16)); c = t.mix(t.math('MULTIPLY', foam, .55 if not fall else .9), c, (.36, .33, .28))
    kw = {}
    if fall:
        q = t.math('MULTIPLY', V, -1.0); z_ = t('ShaderNodeSeparateXYZ', Vector=pos).outputs['Z']; c = t.mix(t.ramp(z_, -.40, -.04, 1.0, 0.0), c, (.004, .004, .004))
        st = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(nz(330, 5.0, .5, 4.0, .5), -.10, .26), t.ramp(nz(60, 2.2, .4, 2.0, .4), -.16, .12, .25, 1.0)), t.ramp(z_, -.46, -.03, .10, 1.0)); c = t.mix(t.math('MULTIPLY', st, .75), c, (.46, .43, .38))
        kw['Emission_Color'] = (.80, .84, .84, 1); kw['Emission_Strength'] = t.math('MULTIPLY', st, .10)
        kw['Alpha'] = t.ramp(t.math('SUBTRACT', t.math('ADD', nz(75, 8, 1.2, 3.0), .5), t.ramp(q, .10, .36, .0, .52)), -.02, .05); kw['Specular_IOR_Level'] = t.ramp(z_, -.22, -.03, .02, .5)
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=t.math('ADD', .045, t.math('MULTIPLY', foam, .4)), IOR=1.333, **kw)
    ds = t('ShaderNodeDisplacement', Height=H, Midlevel=0.0, Scale=1.0); out = t('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], out.inputs['Surface']); nt.links.new(ds.outputs[0], out.inputs['Displacement'])
    m.displacement_method = 'BOTH'; return m


def drive2(sock, i, expr): d = sock.driver_add('default_value', i).driver; d.type = 'SCRIPTED'; d.expression = expr


def grid(name, P3, UVs, dep, mat, keep=None):
    """P3 (n, m, 3), UVs (n, m, 2), dep (n, m)."""
    n, m_ = P3.shape[:2]; idx = np.arange(n * m_).reshape(n, m_); f = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)
    f = f.reshape(-1, 4) if keep is None else f[keep]
    used, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 4); v = P3.reshape(-1, 3)[used]; uv = UVs.reshape(-1, 2)[used]
    o = mesh(name, v.tolist(), f.tolist(), mat, True, uv[f.ravel()]); a = o.data.attributes.new('dep', 'FLOAT', 'POINT'); a.data.foreach_set('value', dep.reshape(-1)[used].astype('f')); return o


NUOC, MAN = stream('mat'), stream('man')
seg = lambda a, b, s: np.linspace(a, b, max(2, int(round(abs(b - a) / s)) + 1))
X = np.concatenate([seg(-1.05, OX0, .006), seg(OX0, OX1, .006)[1:], seg(OX1, .95, .004)[1:], seg(.95, 1.7, .008)[1:], seg(1.7, 6.0, .03)[1:]])
Y = np.concatenate([seg(-3.4, -1.3, .03), seg(-1.3, -.85, .010)[1:], seg(-.85, OY0, .005)[1:], seg(OY0, OY1, .004)[1:], seg(OY1, .012, .005)[1:]])
XX, YY = np.meshgrid(X, Y, indexing='ij'); D_, S_ = field(XX, YY); ZZ = level(XX, YY); cx, cy = (X[:-1] + X[1:]) / 2, (Y[:-1] + Y[1:]) / 2
inside = (cx[:, None] > OX0) & (cx[:, None] < OX1) & (cy[None] > OY0) & (cy[None] < OY1)
grid('Mat_nuoc', np.stack([XX, YY, ZZ], -1), np.stack([S_, trav(D_)], -1), ZZ - ground(XX, YY, D_), NUOC, ~inside)

# ── iron ──
IRON = pbr('rust_coarse_01', .45, tint=(.20, .155, .125), bump=.9, rough=(-.30, .8), wet=.6, grime=.4)
NB, PI_ = 11, W / 12; BARS = [OY1 - (j + 1) * PI_ for j in range(NB)]; BW = .0165
for k, (s, c) in enumerate([((LX + .07, .035, .05), (0, OY1 + .0175, -.0375)), ((LX + .07, .035, .05), (0, OY0 - .0175, -.0375)), ((.035, W, .05), (OX1 + .0175, (OY0 + OY1) / 2, -.0375)), ((.035, W, .05), (OX0 - .0175, (OY0 + OY1) / 2, -.0375))]): box('Khung%d' % k, s, c, IRON, .003)
for j, y in enumerate(BARS): box('Song%02d' % j, (LX + .01, BW, .045), (0, y, -.0355 + R.uniform(-.0012, .0012)), IRON, .0035, rot=(R.uniform(-1.2, 1.2), 0, R.uniform(-.12, .12)))
box('Ngang', (.022, W, .034), (.02, (OY0 + OY1) / 2, -.0425), IRON, .003)

# ── water going down ──
def curtain_(name, a, b, at, v, far=True, tm=.36, nt_=64):
    na = max(8, int(abs(b - a) / .003)); q, w = np.linspace(0, tm, nt_), np.linspace(0, 1, na); Q, WW = np.meshgrid(q, w, indexing='ij'); mid = (a + b) / 2
    y = mid + (a + (b - a) * WW - mid) * (1 - .30 * np.clip(Q / tm, 0, 1)); x = at - v * Q; z = -.0055 - G / 2 * Q * Q + .003 * np.sin(WW * pi) * np.clip(1 - Q / .05, 0, 1) - .0012; s = field(np.full_like(y, at + (1e-6 if far else -1e-6)), a + (b - a) * WW)[1]
    grid(name, np.stack([x, y, z], -1), np.stack([s, -Q], -1), np.full(Q.shape, .012), MAN)
EDGE = [OY1] + BARS + [OY0]
for j in range(12):
    a, b = EDGE[j] - (BW / 2 if j else 0), EDGE[j + 1] + (BW / 2 if j < 11 else 0); curtain_('Man%02d' % j, a, b, OX1, .80 + R.uniform(-.09, .09)); curtain_('ManG%02d' % j, a, b, OX0, -.42)
q, w = np.linspace(0, .36, 60), np.linspace(OX0, OX1, 220); Q, WX = np.meshgrid(q, w, indexing='ij')
grid('ManDuong', np.stack([WX, OY0 + .20 * Q, -.0065 - G / 2 * Q * Q], -1), np.stack([W + R0 * pi / 2 + OX1 - WX, -Q], -1), np.full(Q.shape, .012), MAN)
grid('ManVia', np.stack([WX, OY1 - .12 * Q, -.0065 - G / 2 * Q * Q], -1), np.stack([-R0 * pi / 2 - (OX1 - WX), -Q], -1), np.full(Q.shape, .012), MAN)
for j, y in enumerate(BARS):                                                                  # tongues of water running on along the bars
    L_ = R.uniform(.05, .17); u, w = np.meshgrid(np.linspace(0, 1, 30), np.linspace(-1, 1, 7), indexing='ij'); hh = .0045 * np.sqrt(np.clip(1 - w * w, 0, 1)) * np.sqrt(np.clip(1 - u ** 3, 0, 1))
    grid('Luoi%02d' % j, np.stack([OX1 + .002 - u * L_, y + w * BW * .52 * (1 - .35 * u ** 4), -.0135 + hh], -1), np.stack([OY1 - (y + w * BW * .5), -u * L_ / .8], -1), np.full(u.shape, .004), NUOC)
HO = pbr('concrete_moss', .8, tint=(.20, .17, .14), bump=1.0, wet=.6, grime=.7)
boxes('Ho_ga', [((LX + .4, .1, 1.0), (0, OY1 + .054, -.565)), ((LX + .4, .1, 1.0), (0, OY0 - .054, -.565)), ((.1, W + .2, 1.0), (OX1 + .054, -.31, -.565)), ((.1, W + .2, 1.0), (OX0 - .054, -.31, -.565)), ((LX, W, .05), (0, -.31, -1.04))], HO)

# ── kerb and pavement ──
VIA = pbr('painted_concrete_02', .9, tint=(.46, .45, .42), bump=1.5, wet=.7, moss=.55, grime=.75, lichen=.25, streaks=.4, rag=1.9, mossy=(.030, .048, .012))
for i in range(-2, 7): box('Via%d' % i, (.988, .15, .33), (i + .27 + .5, .076 + R.uniform(-.004, .004), -.015 + R.uniform(-.004, .004)), VIA, .012, rot=(R.uniform(-.6, .6), 0, R.uniform(-.3, .3)))
HE = pbr('square_concrete_pavers', 1.1, tint=(.42, .40, .37), bump=1.4, wet=.85, moss=.5, grime=.6, rag=1.9, mossy=(.030, .048, .012)); box('He', (9, 3.2, .3), (3.3, 1.755, -.006), HE)
for x, y, s, r in ((.60, .150, .55, 20), (.79, .155, .40, 140), (1.35, .152, .6, 250), (1.95, .15, .6, 70), (.28, .158, .30, 310)): model('weed_plant_02', (x, y, .135), r, s)

# ── the street above, for the reflections ──
TOI = [plain('Nha%d' % i, c, .8) for i, c in enumerate([(.050, .043, .032), (.030, .034, .032), (.066, .052, .034)])]
for s, y in ((1, 3.4), (-1, -11.5)):
    x = -9.0; k = 0
    while x < 46: w = R.uniform(3.6, 4.6); h = R.uniform(5.0, 8.5) if s > 0 else R.uniform(8.5, 15); box('N%d_%d' % (s, k), (w - .05, 7, h), (x + w / 2, y + s * 3.5, h / 2), TOI[k % 3]); x += w; k += 1
LA_ = plain('Vom', (.018, .030, .012), .9)
for x, y, z, r in ((8, 2.0, 6.5, 2.6), (17, 1.8, 7.5, 3.0), (27, 2.0, 7, 3), (13, -9.5, 7, 3), (24, -9.5, 7.5, 3.2), (52, -4, 5, 9)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, z)); bpy.context.object.data.materials.append(LA_)
pb = bpy.data.lightprobes.new('Phan_xa', 'SPHERE'); po = bpy.data.objects.new('Phan_xa', pb); bpy.context.scene.collection.objects.link(po); po.location = (.35, -.6, .55); pb.influence_distance = 7.0; pb.clip_start = .5; pb.clip_end = 90

# ── leaves ──
def la_mat(name, a, b, vein, spot):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); uv = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeUVMap', dict(uv_map='UVMap')).outputs[0]); u, v = uv.outputs['X'], t.math('ABSOLUTE', uv.outputs['Y']); P_ = t('ShaderNodeTexCoord').outputs['UV']
    n = t('ShaderNodeTexNoise', Vector=P_, Scale=3.0, Detail=5.0).outputs[0]; c = t.mix(t.ramp(n, .36, .62), a, b); side = t.math('SINE', t.math('MULTIPLY', t.math('SUBTRACT', u, t.math('MULTIPLY', v, .16)), 72.0))
    ve = t.math('MAXIMUM', t.ramp(v, .02, .055, 1.0, 0.0), t.math('MULTIPLY', t.ramp(side, .86, .98), t.ramp(v, .6, 1.0, .75, .15))); c = t.mix(ve, c, vein)
    s2 = t('ShaderNodeTexNoise', Vector=P_, Scale=9.0, Detail=4.0, Roughness=.7).outputs[0]; c = t.mix(t.math('MAXIMUM', t.ramp(s2, .60, .66), t.ramp(t.math('ADD', v, t.math('MULTIPLY', n, .3)), 1.0, 1.14)), c, spot)
    b_ = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.42, Specular_IOR_Level=.30, Coat_Weight=.08, Coat_Roughness=.16, Normal=t('ShaderNodeBump', Strength=.5, Distance=.002, Height=t.math('ADD', t.math('MULTIPLY', ve, 1.0), t.math('MULTIPLY', s2, .5)))); tr = t('ShaderNodeBsdfTranslucent', Color=c); mx = t('ShaderNodeMixShader', Factor=.25)
    nt.links.new(b_.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); out = t('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs['Surface']); return m


def leaf(name, L, W_, mat, pw=1.5, fold=.10, curl=.25, wav=.006, seed=0, nu=36, nv=12):
    r = random.Random(seed); ph = [r.uniform(0, 6.3) for _ in range(4)]; v, uvv, f = [], [], []
    for i in range(nu + 1):
        u = i / nu; w = W_ / 2 * max(.0, sin(pi * min(1, u ** pw))) ** .72
        for j in range(-nv, nv + 1):
            k = j / nv; y = k * w * (1 + .02 * sin(u * 40 + ph[0])); v.append(((u - .5) * L, y, abs(y) * fold + curl * L * (u - .5) ** 2 + wav * abs(k) ** 1.5 * sin(u * 13 + ph[1 + (k > 0)]) + .25 * wav * sin(u * 9 + k * 4 + ph[3]))); uvv.append((u, k))
    m_ = 2 * nv + 1
    for i in range(nu):
        for j in range(m_ - 1): a = i * m_ + j; f.append((a, a + m_, a + m_ + 1, a + 1))
    o = mesh(name, v, f, mat, True, [uvv[q] for F_ in f for q in F_]); s = tubes(name + '_cuong', [([(-.5 * L + .004, 0, curl * L * .25 + .0004), (-.5 * L - .008, .001, curl * L * .27), (-.5 * L - .020, .004, curl * L * .22)], [.0016, .0014, .0019])], 1.0, mat, 3); s.parent = o; return o


def ride_(o, x, y, t0, t1, rz, spin=0.0, lift=.002, land=None):
    """Drift on the current from (x, y) at t0; land = depth past the lip where it stops on the bars."""
    path, rot, f0 = [], [], t0; t = t0; dt = 1 / 60; a = rz; stop = None
    while t <= t1:
        d, _ = field(x, y); d = float(d)
        if stop is None and d < 1e-4 and land is not None: stop = (t, x)
        if stop: k = 1 - math.exp(-(t - stop[0]) * 9); xx = stop[1] - land * k; z = -.0125 + .006 + .0016 * sin(t * 41) * (1 - k * .5); path.append((t, (xx, y, z))); rot.append((t, (3 * sin(t * 33) * (1 - .6 * k), 4 * (1 - k) + 1.5 * sin(t * 27), a)))
        else:
            z = float(level(x, y)) + lift + .0012 * sin(t * 17 + rz); path.append((t, (x, y, z))); rot.append((t, (3 * sin(t * 9 + rz), 3 * cos(t * 7.3 + rz), a))); a += spin * dt
            g_ = np.array([float(field(x + 1e-3, y)[0]) - d, float(field(x, y + 1e-3)[0]) - d]); g_ /= max(1e-9, np.linalg.norm(g_)); v_ = float(speed_(d)) * (.9 + .1 * sin(t * 5 + rz)); x -= g_[0] * v_ * dt; y -= g_[1] * v_ * dt
        t += dt
    move(o, path[::3] + [path[-1]], rot[::3] + [rot[-1]]); return o


BANG = la_mat('Bang', (.36, .035, .010), (.42, .105, .012), (.46, .24, .05), (.060, .022, .010)); SAU = la_mat('Sau', (.30, .20, .020), (.18, .17, .020), (.36, .30, .08), (.05, .03, .012))
ride_(leaf('Bang0', .165, .096, BANG, seed=3, curl=.16), 1.02, -.27, 0, SEC + .05, 200, -26, land=.075)
l1 = leaf('Bang1', .150, .088, BANG, seed=8, curl=.12, fold=.10); l1.location = (-.075, -.440, -.0118); l1.rotation_euler = (.03, -.02, 2.25)
ride_(leaf('Bang2', .14, .082, BANG, seed=5, curl=.2), 1.72, -.62, 0, SEC + .05, 80, 40)
for i in range(16):
    o = leaf('Sau%02d' % i, R.uniform(.045, .07), R.uniform(.016, .024), SAU, pw=1.05, curl=R.uniform(.1, .5), fold=.15, wav=.002, seed=i + 20, nu=14, nv=4)
    if i < 6: o.location = (R.uniform(-.30, .33), R.choice(BARS) + R.uniform(-.004, .004), -.0095); o.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.1, .1), R.uniform(0, 6.3))
    else: ride_(o, R.uniform(.6, 2.1), R.uniform(-1.0, -.06), 0, SEC + .05, R.uniform(0, 360), R.uniform(-70, 70), .001, land=R.uniform(.02, .2) if i % 2 else None)

# ── bubbles, then drops striking ──
BONG = bpy.data.materials.new('Bong'); BONG.use_nodes = True; nt = BONG.node_tree; nt.nodes.clear(); t = T(nt); fr = t('ShaderNodeLayerWeight', Blend=.35).outputs['Facing']
b_ = t('ShaderNodeBsdfPrincipled', Base_Color=(.55, .56, .54, 1), Roughness=.02, IOR=1.4, Alpha=t.ramp(fr, .35, 1.0, .06, .75)); out = t('ShaderNodeOutputMaterial'); nt.links.new(b_.outputs[0], out.inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1.0); bg = bpy.context.object; bgm = bg.data; bpy.data.objects.remove(bg); bgm.polygons.foreach_set('use_smooth', [True] * len(bgm.polygons)); bgm.materials.append(BONG)
for i in range(150):
    o = put(bgm, 'Bb%03d' % i); t0 = R.uniform(-.9, SEC - .2); life = R.uniform(.35, 1.3); r = R.choice((.0035, .0045, .006, .0075, .0095)); x, y = R.uniform(.40, 1.7), R.uniform(-1.15, -.03)
    if R.random() < .3: x, y = R.uniform(-.8, .5), R.uniform(-1.15, -.62)
    ride_(o, x, y, t0, t0 + life, 0, 0, -.0005); a, b = t0 * 60 + 1, (t0 + life) * 60 + 1
    for f, s in ((a - 2, 0), (a, r), (b, r), (b + 1.5, 0)): o.scale = (s, s, s * .85); o.keyframe_insert('scale', frame=f)
v, f = [], []; n = 16
for i in range(n): a = 2 * pi * i / n; v += [(cos(a) * .62, sin(a) * .62, 0), (cos(a) * .78, sin(a) * .78, (.22, .34)[i % 2])]                  # a low thin wall ...
for i in range(n): j = (i + 1) % n; f.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
nw = len(f)
for i in range(11):                                                                           # ... and the beads it throws up
    a = 2 * pi * (i + R.uniform(-.3, .3)) / 11; d_, h_, r_ = R.uniform(.75, 1.35), R.uniform(.35, 1.45), R.uniform(.05, .13); b = len(v); v += [(cos(a) * d_ + p * r_, sin(a) * d_ + q * r_, h_ + s * r_ * 1.25) for p, q, s in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    f += [(b + p, b + (p + 1) % 4, b + 4) for p in range(4)] + [(b + (p + 1) % 4, b + p, b + 5) for p in range(4)]
GIOT = plain('Giot', (.80, .83, .83), .08, alpha=.70); MONG = plain('Mong', (.70, .73, .73), .05, alpha=.22); crown = mesh('Vm', v, f, GIOT, True); crown.data.materials.append(MONG)
for i in range(nw): crown.data.polygons[i].material_index = 1
jet = lathe('Tia', [(.0, 0), (1.0, 0), (.42, .22), (.26, .60), (.40, .80), (.34, .93), (0, 1.0)], GIOT, 10); cm, jm = crown.data, jet.data
for q in (crown, jet): bpy.data.objects.remove(q)
k = 0
while k < 3400:
    x, y = (R.uniform(-.68, 2.3), R.uniform(-1.6, .42)) if R.random() < .5 else (R.uniform(-.25, 1.0), R.uniform(-.85, .03))
    if OX0 < x < OX1 and OY0 < y < OY1 and min(abs(y - b) for b in BARS) > .006: continue
    z = .150 if y > .004 else (-.012 if OX0 < x < OX1 and OY0 < y < OY1 else float(level(x, y))); s = R.choice((.6, .75, .9, 1.1, 1.3, 1.7)) * R.uniform(.85, 1.15); f0 = R.uniform(-6, SEC * 60 + 2); k += 1
    c = put(cm, 'V%04d' % k); c.location = (x, y, z - .0005); c.rotation_euler = (R.uniform(-.15, .15), R.uniform(-.15, .15), R.uniform(0, 6))
    for f, a, h in ((f0, 0, 0), (f0 + 1, .0045, .0055), (f0 + 2.4, .0078, .0085), (f0 + 4, .0105, .0030), (f0 + 5, 0, 0)): c.scale = (a * s, a * s, h * s); c.keyframe_insert('scale', frame=f)
    if y < 0 and R.random() < .7:
        j = put(jm, 'T%04d' % k); j.location = (x, y, z - .001); j.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.2, .2), 0)
        for f, a, h in ((f0 + 3, 0, 0), (f0 + 5, .0026, .014), (f0 + 7, .0020, .0250), (f0 + 9, .0018, .014), (f0 + 10.5, 0, 0)): j.scale = (a * s, a * s, h * s); j.keyframe_insert('scale', frame=f)

light('storm', GREY, rot=20, elev=52, azim=60, sun=.35, sky=.85, fill=.4, fog=.0, exposure=.25)
lamp('AREA', (9, -4.2, 7.5), (.2, -.4, 0), 900, 7200, 5.5, 9, volume=0, name='Khe_troi'); lamp('AREA', (17, -1.6, 10), (.5, -.2, 0), 1500, 7200, 4, 12, volume=0, name='Khe_troi2')
mua = rain((4.5, 3.2, 1.9), (.9, -.7, -.02), n=38000, speed=8.5, wind=4.0, strength=1.15, alpha=.34, seed=5)
co = np.empty(len(mua.data.vertices) * 3); mua.data.vertices.foreach_get('co', co); co = co.reshape(-1, 4, 3); lo = (co[:, :1] + co[:, 1:2]) / 2; k_ = np.random.default_rng(4).uniform(.05, .16, (len(co), 1, 1))
co[:, 2:] = co[:, 1::-1] + (co[:, 2:] - co[:, 1::-1]) * k_; co = lo + (co - lo) * np.array([.62, .62, 1.0]); near = np.hypot(lo[:, 0, 0] + .9 + .80, lo[:, 0, 1] - .7 + .36) < .34; co[near] = lo[near]     # close up a drop draws a short thin line
mua.data.vertices.foreach_set('co', co.ravel()); mua.data.update()
shot('push', 50, 5.6, (-.86, -.37, .40), (.26, -.31, -.03), .16, focus=(.31, -.31, -.01), ease=.05)
done(OUT, 2048, 1024)
