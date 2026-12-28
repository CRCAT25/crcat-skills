# The exclusion zone in April: the road, the arch over reactor 4, and the dogs (pri01, pri02)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(24); R = random.Random(11); rs = np.random.default_rng(11); PK = []
if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')

def fastmesh(name, V, Q, T3, mats, mq, mt, attrs):
    """Quads Q and triangles T3 with one material index per face, plus float attributes per vertex."""
    me = bpy.data.meshes.new(name); V = np.asarray(V, 'f'); Q = np.asarray(Q, 'i').reshape(-1, 4); T3 = np.asarray(T3, 'i').reshape(-1, 3); nq, nt = len(Q), len(T3)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(nq * 4 + nt * 3); me.loops.foreach_set('vertex_index', np.concatenate([Q.ravel(), T3.ravel()])); me.polygons.add(nq + nt); me.polygons.foreach_set('loop_start', np.concatenate([np.arange(nq) * 4, nq * 4 + np.arange(nt) * 3]).astype('i'))
    me.polygons.foreach_set('material_index', np.concatenate([np.full(nq, mq), np.full(nt, mt)]).astype('i')); me.polygons.foreach_set('use_smooth', np.concatenate([np.ones(nq, bool), np.zeros(nt, bool)])); me.update(calc_edges=True); o = put(me, name)
    for m in mats: me.materials.append(m)
    for k, v in attrs.items(): paintv(o, k, v)
    return o


def swaying(nt, t, sh, amp):
    """Leaves and twigs move a few centimetres; 'lay' says how far a vertex may go."""
    out = t('ShaderNodeOutputMaterial'); nt.links.new(sh.outputs[0], out.inputs['Surface']); x = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeNewGeometry').outputs['Position']); f = t('ShaderNodeValue'); drive(f.outputs[0], 'frame/%d' % FPS); f = f.outputs[0]; ph = t.math('ADD', t.math('MULTIPLY', x.outputs[0], .55), t.math('MULTIPLY', x.outputs[1], .4))
    wv = lambda a_, b_, k_, z_: t.math('MULTIPLY', t.math('SINE', t.math('ADD', t.math('MULTIPLY', f, a_), t.math('ADD', t.math('MULTIPLY', ph, b_), t.math('MULTIPLY', x.outputs[2], z_)))), k_); l_ = t.math('MULTIPLY', t('ShaderNodeAttribute', dict(attribute_name='lay')).outputs['Fac'], amp)
    gx = t.math('MULTIPLY', t.math('ADD', wv(1.5, 1.0, .7, .2), wv(6.5, 7.0, .16, 5.0)), l_); gz = t.math('MULTIPLY', wv(5.3, 8.0, .13, 6.0), l_); vd = t('ShaderNodeVectorDisplacement', dict(space='WORLD')); nt.links.new(t('ShaderNodeCombineXYZ', X=gx, Y=t.math('MULTIPLY', gx, .4), Z=gz).outputs[0], vd.inputs[0]); vd.inputs['Midlevel'].default_value = 0; nt.links.new(vd.outputs[0], out.inputs['Displacement'])


def leafy(name, front, back, up=.45, amp=.05, gloss=.42):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); g = t('ShaderNodeNewGeometry'); rnd = t.math('FRACT', t.math('ADD', t('ShaderNodeObjectInfo').outputs['Random'], g.outputs['Random Per Island'])); tree = t('ShaderNodeObjectInfo').outputs['Random']
    hue = t.mix(tree, (.88, .95, .9), (1.16, 1.04, 1.0)); c = t.mix(1.0, t.mix(rnd, tuple(x * .66 for x in front), tuple(x * 1.38 for x in front)), hue, 'MULTIPLY'); c2 = t.mix(1.0, t.mix(rnd, back, tuple(x * 1.5 for x in back)), hue, 'MULTIPLY')
    sc = lambda v, f: t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=v, Scale=f); n = t('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=t('ShaderNodeVectorMath', dict(operation='ADD'), i0=sc(g.outputs['Normal'], 1 - up), i1=(0, 0, up)))
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=gloss, Specular_IOR_Level=.35, Normal=n); tr = t('ShaderNodeBsdfTranslucent', Color=c2, Normal=n); mx = t('ShaderNodeMixShader', Factor=.42); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); swaying(nt, t, mx, amp); m.displacement_method = 'DISPLACEMENT'; return m


def bark(name, kind, amp=.05):
    """Birch: white skin with black dashes and a cracked black foot. Aspen: grey-green with dark diamonds. Thin wood is dark in both."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); oc = t('ShaderNodeTexCoord').outputs['Object']; z = t('ShaderNodeSeparateXYZ', Vector=oc).outputs['Z']; r = t('ShaderNodeAttribute', dict(attribute_name='day')).outputs['Fac']
    def ns(s, sc, d=5.0, ro=.6):
        q = t('ShaderNodeMapping', Vector=oc); q.inputs['Scale'].default_value = s; return t('ShaderNodeTexNoise', Vector=q, Scale=sc, Detail=d, Roughness=ro).outputs[0]
    big = ns((1, 1, .5), 2.2); foot = t.math('ADD', t.ramp(z, .1, 1.9, .30, 0), t.math('MULTIPLY', big, .8))
    if kind == 'birch':
        dash = t.ramp(ns((1, 1, 9), 7.0, 3.0), .60, .66); blot = t.ramp(ns((1, 1, 2.2), 5.5, 6.0, .7), .60, .68); c = t.mix(big, (.40, .385, .345), (.70, .68, .63)); c = t.mix(t.math('MULTIPLY', dash, .8), c, (.045, .038, .032)); c = t.mix(blot, c, (.035, .030, .027)); c = t.mix(t.ramp(foot, .60, .74), c, t.mix(ns((3, 3, 1), 12.0), (.02, .018, .016), (.16, .15, .13)))
        c = t.mix(t.ramp(r, .008, .026), (.050, .030, .024), c); rough_ = .62
    else:
        dash = t.ramp(ns((1, 1, 2.0), 8.0, 4.0), .58, .66); c = t.mix(big, (.125, .125, .092), (.27, .27, .205)); c = t.mix(t.math('MULTIPLY', dash, .75), c, (.040, .036, .028)); c = t.mix(t.ramp(foot, .52, .74), c, t.mix(ns((5, 5, .8), 10.0), (.022, .019, .015), (.12, .105, .08))); c = t.mix(t.ramp(r, .006, .022), (.075, .058, .042), c); rough_ = .8
    bm_ = t('ShaderNodeBump', Strength=.5, Distance=.01, Height=ns((2, 2, 1), 14.0)); b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=rough_, Specular_IOR_Level=.25, Normal=bm_.outputs[0]); swaying(nt, t, b, amp); m.displacement_method = 'DISPLACEMENT'; return m


KIND = dict(birch=dict(elev=(30, 64), len=.30, bend=.05, twig=-.34, s0=.27, r=.0082, wob=.030), aspen=dict(elev=(28, 60), len=.31, bend=.10, twig=.06, s0=.36, ex=.40, r=.0095, wob=.022), poplar=dict(elev=(56, 74), len=.21, bend=.10, twig=.10, s0=.16, r=.0100, wob=.018), shrub=dict(elev=(40, 72), len=.50, bend=.03, twig=.03, s0=.10, r=.0070, wob=.06))
def grow(name, h, kind, mats, seed=1, n=(30, 6, 5, 5), leaf=.055, stems=1, bare=.0):
    """A thin northern tree as one mesh: stem, branches, twigs, and small folded leaves on the twigs. n = branches, side branches, twigs, leaves on each."""
    K = KIND[kind]; rg = np.random.default_rng(seed); VV, QQ, RR, LL = [], [], [], []; cnt = [0]; TW = []
    def limb(P, r0, r1, seg, l0, l1):
        m = len(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; ref = np.array([.31, .95, .02]) if abs(D[0, 2]) > .5 else np.array([0, 0, 1.0]); A = np.cross(D, ref); A /= np.linalg.norm(A, axis=1)[:, None] + 1e-9; B = np.cross(D, A); an = np.arange(seg) / seg * 6.2832; u = np.linspace(0, 1, m); r = (r0 + (r1 - r0) * u)[:, None, None]
        V = P[:, None] + (A[:, None] * np.cos(an)[None, :, None] + B[:, None] * np.sin(an)[None, :, None]) * r; i = np.arange(m * seg).reshape(m, seg); j = np.roll(i, -1, 1); VV.append(V.reshape(-1, 3)); QQ.append(np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4) + cnt[0]); RR.append(np.repeat(r[:, 0, 0], seg)); LL.append(np.repeat(l0 + (l1 - l0) * u, seg)); cnt[0] += m * seg
    def path(p, d, L, m, bend, jit):
        P = [np.array(p, float)]; d = np.array(d, float)
        for _ in range(m - 1): d = d + np.array([0, 0, bend]) + rg.normal(0, jit, 3); d /= np.linalg.norm(d); P.append(P[-1] + d * L / (m - 1))
        return np.array(P)
    at = lambda P, u: (lambda x, i: P[i] + (P[min(i + 1, len(P) - 1)] - P[i]) * (x - i))(u * (len(P) - 1), min(int(u * (len(P) - 1)), len(P) - 1))
    for st in range(stems):
        hh = h * (1 if stems == 1 else rg.uniform(.65, 1.0)); m = 15; s = np.linspace(0, 1, m); w = np.cumsum(rg.normal(0, K['wob'], (m, 2)), 0) * hh * .22 * s[:, None]; ln = rg.normal(0, .05 if stems == 1 else .26, 2); a0 = rg.uniform(0, 6.28); base = np.array([math.cos(a0), math.sin(a0)]) * (0 if stems == 1 else rg.uniform(.03, .22))
        P = np.column_stack([base[0] + w[:, 0] + ln[0] * hh * s, base[1] + w[:, 1] + ln[1] * hh * s, s * hh - .12]); r0 = hh * K['r'] * rg.uniform(.85, 1.15); rad = lambda q: r0 * (1 - q) ** .85 + .004
        k0 = cnt[0]; limb(P, 1, 1, 9 if stems == 1 else 6, 0, 0); seg = 9 if stems == 1 else 6; rr_ = rad(s) * (1 + .5 * np.exp(-s * 45)); V = VV[-1].reshape(m, seg, 3); VV[-1] = (P[:, None] + (V - P[:, None]) * rr_[:, None, None]).reshape(-1, 3); RR[-1] = np.repeat(rr_, seg); LL[-1] = np.repeat(s ** 2 * .7, seg); az = rg.uniform(0, 6.28)
        for i in range(n[0]):
            q = K['s0'] + (.985 - K['s0']) * (i + rg.uniform(0, .9)) / n[0]; az += 2.4 + rg.normal(0, .5); p = at(P, q); el = math.radians(rg.uniform(*K['elev'])) + .25 * q; L = hh * K['len'] * (1 - q) ** K.get('ex', .48) * min(1, .55 + (q - K['s0']) * 3) * rg.uniform(.35, 1.35) + .12; d = (math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)); B = path(p, d, L, 7, K['bend'], .09); rb = rad(q) * .46 + .001; l0 = q * q * .7; limb(B, rb, .0035, 5, l0, l0 + .5)
            for _ in range(max(1, round(n[1] * min(1.3, L / (hh * .13))))):
                u = rg.uniform(.22, 1); pp = at(B, u); dd = (B[-1] - B[0]) / (np.linalg.norm(B[-1] - B[0]) + 1e-9) + rg.normal(0, .55, 3); dd /= np.linalg.norm(dd); L2 = L * rg.uniform(.22, .5) * (1.15 - .5 * u) + .06; C = path(pp, dd, L2, 4, K['twig'] * .35, .12); limb(C, rb * .42 * (1.1 - u * .6) + .0012, .0018, 4 if stems == 1 else 3, l0 + .5 * u, l0 + .6)
                for _ in range(n[2]):
                    u2 = rg.uniform(.15, 1); d3 = (C[-1] - C[0]) / (np.linalg.norm(C[-1] - C[0]) + 1e-9) + rg.normal(0, .65, 3); d3 /= np.linalg.norm(d3); W = path(at(C, u2), d3, rg.uniform(.16, .46) * (1 if hh > 4 else .55), 4, K['twig'], .10); limb(W, .0026, .0012, 3, l0 + .6, l0 + .9)
                    if rg.random() > bare: TW.append((W, l0 + .9))
    nL = n[3]; W = np.array([w for w, _ in TW]); lw = np.array([l for _, l in TW]); k = len(W); u = rg.uniform(.15, 1, (k, nL)) * 2.999; i = u.astype(int); f = (u - i)[..., None]; I = np.arange(k)[:, None]; p = (W[I, i] * (1 - f) + W[I, i + 1] * f).reshape(-1, 3); N = len(p)
    d = rg.normal(0, 1, (N, 3)) * [1, 1, .7] + [0, 0, -.45]; d /= np.linalg.norm(d, axis=1)[:, None]; sd = np.cross(d, rg.normal(0, 1, (N, 3))); sd /= np.linalg.norm(sd, axis=1)[:, None]; nn = np.cross(d, sd); z = (leaf * rg.uniform(.6, 1.25, N))[:, None]; p0 = p + d * z * .25
    LV = np.stack([p0, p0 + d * z * .42 + sd * z * .40 + nn * z * .10, p0 + d * z * 1.1 - nn * z * .08, p0 + d * z * .42 - sd * z * .40 + nn * z * .10], 1).reshape(-1, 3); b = cnt[0] + np.arange(N)[:, None] * 4; T3 = np.concatenate([b + [0, 1, 2], b + [0, 2, 3]], 1).reshape(-1, 3); lv = np.repeat(np.repeat(lw, nL), 4) + np.tile([0, .3, .5, .3], N)
    o = fastmesh(name, np.concatenate(VV + [LV]), np.concatenate(QQ), T3, mats, 0, 1, dict(day=np.concatenate(RR + [np.zeros(N * 4)]), lay=np.concatenate(LL + [lv]))); o.hide_render = o.hide_viewport = True; print('TREE', name, sum(len(q) for q in QQ) * 2 + N * 2, 'tris', N, 'leaves'); return o


def litter(name, P, size=(.022, .048), seed=1, cols=((.20, .115, .055), (.33, .23, .125), (.12, .075, .042))):
    """Last year's leaves lying where P (n, 3) says: curled, brown, one mesh."""
    rg = np.random.default_rng(seed); P = np.asarray(P, 'f'); n = len(P); a = rg.uniform(0, 6.283, n); ti = rg.uniform(-.28, .28, (n, 2)); d = np.stack([np.cos(a), np.sin(a), ti[:, 0]], 1); s = np.stack([-np.sin(a), np.cos(a), ti[:, 1]], 1); z = rg.uniform(*size, n)[:, None]; c = rg.uniform(.05, .45, n)[:, None] * z; up = np.array([0, 0, 1.0])
    V = np.stack([P + up * c * .7, P + d * z * .5 + s * z * .36 + up * c * .3, P + d * z * 1.1 + up * c, P + d * z * .5 - s * z * .36 + up * c * .3, P + d * z * .5 + up * .003], 1).reshape(-1, 3); V[:, 2] += .004; T3 = (np.arange(n)[:, None, None] * 5 + np.array([[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]])).reshape(-1, 3)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); r = t('ShaderNodeNewGeometry').outputs['Random Per Island']; c_ = t.mix(t.ramp(r, .0, .55), cols[2], cols[0]); c_ = t.mix(t.ramp(r, .55, 1.0), c_, cols[1]); b = t('ShaderNodeBsdfPrincipled', Base_Color=c_, Roughness=.75, Specular_IOR_Level=.2); out = t('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], out.inputs['Surface']); return fastmesh(name, V, [], T3, [m], 0, 0, {})

def top(o):
    while o.parent: o = o.parent
    return o


def rows(y0, y1, d, k):
    """Row positions that open up with distance: d metres at first, then a share k of the way."""
    y = [y0]
    while y[-1] < y1: y.append(y[-1] + max(d, k * y[-1]))
    return np.array(y)


def thin(P, gap):
    """Drops points that stand closer than gap to an earlier one."""
    K_ = []
    for p in P:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (gap * (1 + .01 * p[1])) ** 2 for q in K_): K_.append(p)
    return K_


RX0, RX1, SL = -4.0, 2.2, 5.4; MID = (RX0 + RX1) / 2
def joints(x, y):
    """1 in the joints between the slabs and in the cracks across them, 0 on sound concrete."""
    x = np.asarray(x, 'f'); y = np.asarray(y, 'f'); j = .10 * gn(x * 1.3, y * 1.3, seed=3) + .03 * gn(x * 7, y * 7, seed=4); v = (y + 1.3 + j) / SL; dv = np.abs(v - np.round(v)) * SL; du = np.abs(x - MID + .6 * j); w = .022 + .035 * ss(gn(x * .8, y * .8, seed=5), -.3, .6)
    a = np.exp(-(np.minimum(du, dv) / w) ** 2); c1 = np.abs(gn(x * .42 + .5 * gn(x * 1.6, y * 1.6, seed=8), y * .33 + .4 * gn(x * 1.9, y * 1.9, seed=9), seed=6)); c2 = np.abs(gn(x * .9 + 9 + .3 * gn(x * 3, y * 3, seed=18), y * .8, seed=16)); on = ss(gn(x * .25, y * .2, seed=7), -.05, .2); c = np.maximum(np.exp(-(c1 / .024) ** 2), .9 * np.exp(-(c2 / .028) ** 2) * on)
    return np.maximum(a, c)
edge = lambda x, y: np.minimum(np.asarray(x) - RX0, RX1 - np.asarray(x)) - .16 - .16 * fb(np.asarray(x) * .5, np.asarray(y) * 1.1, o=3, seed=12)


def road_z(x, y):
    x = np.asarray(x, 'f'); y = np.asarray(y, 'f'); i = np.floor((y + 1.3) / SL).astype(int); s = (x > MID).astype(int); h_ = lambda k: np.modf(np.abs(np.sin(i * 12.9 + s * 78.2 + k * 37.7) * 43758.5))[0] - .5
    return .035 + .018 * h_(1) + .010 * h_(2) * (x - MID) / 3 + .010 * h_(3) * np.sin((y + 1.3) / SL * 3.14) + .010 * gn(x * .7, y * .7, seed=2) - .030 * joints(x, y) - .075 * (1 - ss(edge(x, y), -.10, .05))


def land_z(x, y):
    x = np.asarray(x, 'f'); y = np.asarray(y, 'f'); d = np.maximum(RX0 - x, x - RX1); return np.where(d < 0, -.09, -.02 - .20 * np.exp(-((d - 1.9) / 1.0) ** 2) * (y < 400) + .05 * fb(x * .5, y * .5, o=3, seed=21) * ss(d, 0, 1) + .35 * gn(x * .05, y * .05, seed=22) * ss(d, 2, 14))
fz = lambda x, y: float(max(road_z(x, y), land_z(x, y))) if RX0 < x < RX1 else float(land_z(x, y))
GREEN = ((.040, .048, .014), (.150, .185, .050), (.30, .27, .13)); STRAW = ((.10, .080, .045), (.36, .30, .175), (.46, .40, .26))


def zone(y1=130, near=(0, 0)):
    """Slab road, verges, last year's grass and leaves, this year's green."""
    x = np.linspace(RX0 - .25, RX1 + .25, 300); y = rows(1.6, y1 * 1.6, .02, .0062); X, Y = np.meshgrid(x, y); con = pbr('concrete_floor_damaged_01', 2.6, (1.0, .985, .95), bump=.6, sat=.08, val=1.32, grime=.0)
    con = stain(stain(con, 'khe', (.050, .042, .027), .95, noise_=.4), 'ban', (.115, .098, .068), .95, amount=.8, new=False, noise_=.9); rd = field('Duong', X, Y, road_z(X, Y), con); jx = joints(X, Y); paintv(rd, 'khe', np.clip(jx * 1.15, 0, 1).ravel()); paintv(rd, 'ban', np.clip(1 - ss(edge(X, Y), -.05, .55) + .75 * ss(fb(X * .5, Y * .5, o=5, seed=31), .0, .5) + .5 * ss(gn(X * .3, Y * .3, seed=5) - 0 * X, .1, .6) * np.exp(-((np.abs(X - MID)) / .5) ** 2), 0, 1).ravel())
    u = np.linspace(-1, 1, 260); gx = MID + np.sinh(u * 5.2) / math.sinh(5.2) * 900; gy = np.concatenate([[-3, 0], rows(1.5, 2600, .12, .028)]); GX, GY = np.meshgrid(gx, gy); soil = pbr('forest_leaves_03', 1.9, (1.0, .93, .80), bump=.9, sat=.72, val=.95); soil = stain(soil, 'xa', (.235, .205, .105), .95, noise_=.7); gd = field('Dat', GX, GY, land_z(GX, GY), soil); paintv(gd, 'xa', ss(np.hypot(GX, GY), 25, 110).ravel())
    off = lambda x, y: np.maximum(RX0 - x, x - RX1); cl = lambda x, y, k, s: ss(fb(x * s, y * s, o=3, seed=k), -.35, .35)
    blades(gd, 150000, near, lambda x, y, z, n: (y > 1) * ss(off(x, y), -.10, .5) * cl(x, y, 41, .45) * (y < 160), (.16, .46), .0034, STRAW, 7.0, .8, .22, seed=3, name='CoKho', grow=.60, p=1.35); blades(gd, 210000, near, lambda x, y, z, n: (y > 1) * ss(off(x, y), -.12, .25) * (.35 + .65 * cl(x, y, 43, .6)) * (y < 160), (.07, .24), .0036, GREEN, 6.0, .55, .28, seed=4, name='CoXanh', grow=.62, p=1.35)
    blades(rd, 26000, near, lambda x, y, z, n: np.clip(ss(joints(x, y), .55, .95) * (.25 + .75 * cl(x, y, 47, .9)) + .8 * (1 - ss(edge(x, y), -.05, .22)) * cl(x, y, 48, 1.1), 0, 1), (.04, .17), .0030, GREEN, 5.0, .6, .28, seed=6, name='CoKhe', grow=.50, p=1.2)
    n = 60000; lx = np.concatenate([rs.uniform(RX0 - .4, RX1 + .4, n), rs.uniform(-26, 20, n)]); ly = 1.6 + 44 * np.concatenate([rs.random(n), rs.random(n)]) ** 1.5; on = (lx > RX0) & (lx < RX1); e_ = edge(lx, ly); jn = joints(lx, ly); w = np.where(on, .012 + .5 * (1 - ss(e_, -.1, .7)) + .30 * jn + .10 * ss(fb(lx * .8, ly * .8, o=3, seed=52), .25, .6), .42); k = rs.random(2 * n) < w; lx, ly, on = lx[k], ly[k], on[k]
    lz = np.where(on, np.maximum(road_z(lx, ly), land_z(lx, ly)), land_z(lx, ly)); print('LITTER', len(lx)); litter('LaKho', np.column_stack([lx, ly, lz]), seed=5); return rd, gd


def cracks(n, y1=40, seed=8):
    """Jagged dark hairline breaks lying on the slabs: they start at a joint or an edge and fork."""
    rg = np.random.default_rng(seed); V, Q = [], []
    def run(x, y, a, L, w, k):
        P = [(x, y)]; b = a
        for _ in range(max(3, int(L / .055))): b += rg.normal(0, .42); b += (a - b) * .25; x += math.cos(b) * .055; y += math.sin(b) * .055; P.append((x, y))
        P = np.array(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; m = len(P); ww = w * np.linspace(1, .25, m) * rg.uniform(.5, 1.5, m); N_ = np.column_stack([-D[:, 1], D[:, 0]]) * ww[:, None] / 2; E_ = np.stack([P + N_, P - N_], 1).reshape(-1, 2); c = sum(len(v) for v in V); V.append(np.column_stack([E_, road_z(E_[:, 0], E_[:, 1]) + .0035 + .00012 * E_[:, 1]])); i = np.arange(m - 1)[:, None] * 2 + c; Q.append(np.concatenate([i, i + 1, i + 3, i + 2], 1))
        if k:
            for _ in range(rg.integers(1, 4)): j = rg.integers(m // 4, m); run(P[j][0], P[j][1], a + rg.choice([-1, 1]) * rg.uniform(.5, 1.3), L * rg.uniform(.25, .55), w * .7, k - 1)
    for _ in range(n): run(rg.uniform(RX0 + .3, RX1 - .3), 1.8 + (y1 - 2) * rg.random() ** 1.7, rg.uniform(0, 6.283), rg.uniform(.5, 2.4), rg.uniform(.005, .013), 2)
    V = np.concatenate(V); on = (V[:, 0] > RX0 + .1) & (V[:, 0] < RX1 - .1); Q = np.concatenate(Q); o = fastmesh('VetNut', V, Q[on[Q].all(1)], [], [plain('Nut', (.028, .025, .020), .95)], 0, 0, {}); o.visible_shadow = False
    P = np.column_stack([rg.uniform(RX0, RX1, 26000), 1.6 + 26 * rg.random(26000) ** 1.6]); w = .15 + ss(fb(P[:, 0] * .9, P[:, 1] * .9, o=3, seed=71), -.1, .4) + joints(P[:, 0], P[:, 1]); P = P[rg.random(len(P)) < w * .7]; G = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, .8), (0, 0, -.5)]); F = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4)])
    for j, c in enumerate(((.25, .235, .21), (.11, .10, .09), (.20, .19, .17))):
        q = P[j::3]; k = len(q); a = rg.uniform(0, 6.283, k); W = G[None] * rg.uniform(.6, 1.3, (k, 6, 1)) * (.0018 + .0055 * rg.random((k, 1, 1)) ** 3); W = np.stack([W[..., 0] * np.cos(a)[:, None] - W[..., 1] * np.sin(a)[:, None], W[..., 0] * np.sin(a)[:, None] + W[..., 1] * np.cos(a)[:, None], W[..., 2]], -1) + np.column_stack([q, road_z(q[:, 0], q[:, 1]) + .002])[:, None]
        fastmesh('SoiVun', W.reshape(-1, 3), [], (np.arange(k)[:, None, None] * 6 + F).reshape(-1, 3), [plain('Soi%d' % j, c, .9)], 0, 0, {}).visible_shadow = False


def forest_kit(far=True):
    bb, ab = bark('VoBach', 'birch'), bark('VoDuong', 'aspen'); lb = leafy('LaBach', (.110, .165, .030), (.27, .36, .060)); la = leafy('LaDuong', (.115, .145, .042), (.27, .31, .080)); ls_ = leafy('LaBui', (.090, .118, .030), (.22, .27, .060), amp=.03)
    K_ = dict(near=[grow('BachA', 9.5, 'birch', (bb, lb), 1, (38, 6, 5, 8)), grow('BachB', 11.5, 'birch', (bb, lb), 2, (42, 6, 5, 7)), grow('BachC', 7.0, 'birch', (bb, lb), 3, (32, 6, 5, 7)), grow('DuongA', 12.0, 'aspen', (ab, la), 4, (38, 6, 5, 7)), grow('DuongB', 9.0, 'aspen', (ab, la), 5, (34, 6, 5, 7)), grow('DuongC', 13.5, 'poplar', (ab, la), 6, (56, 5, 5, 6))],
              far=[grow('XaA', 9.5, 'birch', (bb, lb), 11, (30, 5, 3, 7), .10), grow('XaB', 11.5, 'birch', (bb, lb), 12, (32, 5, 3, 7), .10), grow('XaC', 12.0, 'aspen', (ab, la), 13, (32, 5, 3, 7), .10), grow('XaD', 13.5, 'poplar', (ab, la), 14, (44, 4, 3, 6), .10), grow('XaE', 8.0, 'aspen', (ab, la), 15, (28, 5, 3, 6), .10)],
              hau=[grow('HauA', 10, 'birch', (bb, lb), 21, (20, 4, 2, 9), .26), grow('HauB', 12, 'aspen', (ab, la), 22, (22, 4, 2, 9), .26), grow('HauC', 13, 'poplar', (ab, la), 23, (26, 3, 2, 9), .26)],
              bush=[grow('BuiA', 1.9, 'shrub', (ab, ls_), 31, (9, 4, 4, 7), .024, 7), grow('BuiB', 1.3, 'shrub', (ab, ls_), 32, (8, 4, 4, 7), .021, 8), grow('BuiC', 2.6, 'shrub', (ab, ls_), 33, (10, 4, 4, 6), .027, 6)])
    return K_


def plant(K_, P, s=(.8, 1.2), seed=1, near=34, name='Cay'):
    a_ = [p for p in P if math.hypot(p[0], p[1]) < near]; b_ = [p for p in P if near <= math.hypot(p[0], p[1]) < 170]; c_ = [p for p in P if math.hypot(p[0], p[1]) >= 170]; print('PLANT', len(a_), len(b_), len(c_))
    for q, k, i in ((a_, 'near', 0), (b_, 'far', 1), (c_, 'hau', 2)):
        if q: scatter(q, K_[k], s, None, 5, seed + i, name + k)


def lamp_post(x, y, lean, turn, mat, steel, arm=1):
    z = fz(x, y); a_ = lathe('Cot', [(0, 8.2), (.075, 8.2), (.085, 7.9), (.15, 0), (.15, -.5)], mat, 20); b_ = tubes('Tay', [([(0, 0, 7.9), (0, 0, 8.5), (.35 * arm, 0, 8.95), (1.0 * arm, 0, 9.12), (1.6 * arm, 0, 9.15)], None)], .032, steel, 8); c_ = lathe('Chup', [(0, .13), (.09, .12), (.13, .05), (.19, -.05), (.17, -.07), (.10, -.03), (0, -.03)], plain('ChupDen', (.16, .16, .155), .6), 20, (1.68 * arm, 0, 9.13)); c_.scale = (1.7, .85, 1); r = put(None, 'CotDen')
    for q in (a_, b_, c_): q.parent = r
    r.location = (x, y, z); r.rotation_euler = [math.radians(q) for q in (lean[0], lean[1], turn)]; return r


def arch(x, y, rot):
    """New Safe Confinement: 257 m span, 108 m high, 162 m long, ribs along the vault, end wall set back, darker cut-out round the old building."""
    n = 72; an = np.linspace(0, math.pi, n + 1); e_ = 2 / 2.35; px = 128.5 * np.sign(np.cos(an)) * np.abs(np.cos(an)) ** e_; pz = 108 * np.abs(np.sin(an)) ** e_
    def skin(name, seam, base, lines):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); u = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeTexCoord').outputs['UV']); q = u.outputs[0]; v = u.outputs[1]; ln = lambda a_, k, w: t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', t.math('FRACT', t.math('MULTIPLY', a_, k)), .5)), w, w * 1.6, 1, 0); f = t.math('MAXIMUM', ln(q, lines[0], .07), t.math('MULTIPLY', ln(v, lines[1], .05), .5)); dirt = t('ShaderNodeTexNoise', Vector=t('ShaderNodeTexCoord').outputs['Object'], Scale=.03, Detail=5.0).outputs[0]
        c = t.mix(1.0, t.mix(f, base, seam), t.mix(dirt, (.84, .84, .84), (1.1, 1.1, 1.1)), 'MULTIPLY'); b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=.42, Metallic=.25); out = t('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], out.inputs['Surface']); return m
    shell = skin('Vom', (.14, .15, .16), (.24, .255, .27), (18, 14)); wall = skin('VachVom', (.19, .20, .21), (.26, .275, .29), (30, 12)); dark = skin('VachToi', (.05, .055, .06), (.085, .092, .10), (30, 12)); L_ = 81.0; V, F, U = [], [], []
    for k, (yy, s) in enumerate(((-L_, 1), (L_, 1))): V += [(px[i] * s, yy, pz[i] * s) for i in range(n + 1)]
    F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
    for i in range(n): U += [(0, i / n), (0, (i + 1) / n), (1, (i + 1) / n), (1, i / n)]
    r = put(None, 'Vom'); obs = [mesh('Vom', V, F, shell, True, U)]
    ring = [(px[i] * s, yy, pz[i] * s) for s, yy in ((1, -L_), (.955, -L_), (.955, -L_ + 5)) for i in range(n + 1)]; obs.append(mesh('Vien', ring, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in (0, 1) for i in range(n)], plain('Vien', (.60, .62, .64), .4)))
    W = [(px[i] * .955, -L_ + 5, pz[i] * .955) for i in range(n + 1)]; obs.append(mesh('Vach', W, [tuple(range(n + 1))], wall, False, [((w[0] + 128) / 257, w[2] / 108) for w in W]))
    for x0, x1, h1 in ((-92, 58, 46), (-52, 40, 62), (58, 98, 30)): Q = [(x0, -L_ + 4.4, 0), (x1, -L_ + 4.4, 0), (x1, -L_ + 4.4, h1), (x0, -L_ + 4.4, h1)]; obs.append(mesh('VachToi', Q, [(0, 1, 2, 3)], dark, False, [((w[0] + 128) / 257, w[2] / 108) for w in Q]))
    for sz, lc in (((190, 40, 26), (215, 20, 13)), ((60, 30, 40), (150, 40, 20)), ((44, 44, 15), (-190, -30, 7))): obs.append(box('NhaMay', sz, lc, dark if sz[0] > 100 else wall))
    for q in obs: q.parent = r
    r.location = (x, y, -2); r.rotation_euler = (0, 0, math.radians(rot)); return r


def marks(body, kind, cw=(.50, .46, .39), ck=(.022, .019, .016), seed=1):
    """A mongrel's markings over the tinted coat, laid on the resting body: 'saddle' = shepherd mix, 'socks' = dark with white, 'pied' = white with patches."""
    fur = next(c for c in body.parent.children if c.name.startswith('DogFace_Fur')); fur.data = fur.data.copy(); h = fur.data.attributes; m = len(fur.data.curves); me = body.data
    def get(col, attr, k, dt=np.float32): a = np.empty(len(col) * k, dt); col.foreach_get(attr, a); return a.reshape(-1, k) if k > 1 else a
    co = get(me.shape_keys.key_blocks['Basis'].data, 'co', 3); V = np.stack([get(h['i%d' % i].data, 'value', 1, np.int32) for i in range(3)], 1); w = get(h['bw'].data, 'vector', 3); rt = (co[V] * w[..., None]).sum(1)
    ey = co[np.abs(get(me.shape_keys.key_blocks['eye turn'].data, 'co', 3) - co).max(1) > 1e-6]; ec = np.array([ey[ey[:, 0] > 0].mean(0), ey[ey[:, 0] < 0].mean(0)])
    def pat(p):
        rim = np.exp(-(np.linalg.norm(p[:, None] - ec[None], axis=-1).min(1) / .095) ** 4); x, y, z = p[:, 0], p[:, 1], p[:, 2]; n1 = gn(y * 1.6 + x, z * 1.6, seed=seed) * .5 + gn(y * 5 + x * 2, z * 5, seed=seed + 1) * .22; s = lambda v, a, b: ss(v, a, b); hd = s(-y, 1.62, 1.80) * s(z, 2.05, 2.2)
        sock = 1 - s(z + .35 * n1, .42, .66); bib = s(-y, .95, 1.15) * (1 - s(np.abs(x) + .25 * n1, .16, .30)) * s(z, 1.0, 1.2) * (1 - s(z, 2.05, 2.2)); belly = (1 - s(z + .25 * n1, 1.12, 1.32)) * s(z, .8, .95) * (1 - s(np.abs(x), .22, .34)); tip = s(y, 2.35, 2.6)
        blaze = hd * (1 - s(np.abs(x) + .05 * n1, .05, .10)) * s(z, 2.3, 2.45); muz = s(-y, 2.12, 2.26) * (1 - s(np.abs(x), .20, .30)); ear = s(np.abs(x), .30, .37) * s(-y, 1.5, 1.6) * s(z, 2.2, 2.3)
        if kind == 'saddle': return np.clip(.55 * bib + .5 * sock + .5 * belly, 0, 1), np.clip(s(z + .32 * n1, 1.62, 1.92) * s(y, -1.35, -.9) + .85 * s(y, 1.55, 1.9) * s(n1, -.4, .1) + .85 * muz * (1 - s(z, 2.42, 2.55)) + .9 * ear + .6 * hd * s(z, 2.62, 2.75) + rim, 0, 1)
        if kind == 'socks': return np.clip(sock + bib + belly + tip + blaze + .9 * muz * (1 - s(z, 2.44, 2.52)), 0, 1), np.zeros(len(x))
        q = s(n1 + .25 * gn(y * .9 + 3, z * .7, seed=seed + 5), .02, .10); q = np.maximum(q * s(z, 1.05, 1.25), np.maximum(ear, hd * s(np.abs(x) + .05 * n1, .06, .11) * s(z, 2.36, 2.44))); return 1 - np.clip(q, 0, 1), .35 * ear
    for me_, P, dom in ((me, co, 'POINT'), (fur.data, rt, 'CURVE')):
        for nm, v in zip(('mktrang', 'mkden'), pat(P)): a = me_.attributes.new(nm, 'FLOAT', dom); a.data.foreach_set('value', np.asarray(v, 'f'))
    sk = body.data.materials[0]; fm = fur.material_slots[0].material
    for mt in (sk, fm):
        N, L = mt.node_tree.nodes, mt.node_tree.links; t = T(mt.node_tree); im = next(n for n in N if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('Image_0')); to = next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'] if mt == sk else next(n for n in N if n.type == 'VECT_MATH' and n.operation == 'SCALE').inputs[0]; src = to.links[0].from_socket
        g = t.math('MINIMUM', t.math('DIVIDE', t('ShaderNodeRGBToBW', Color=im.outputs[0]).outputs[0], .27), 1.35); at = lambda n: t('ShaderNodeAttribute', dict(attribute_name=n)).outputs['Fac']; sc = lambda c: t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=c, Scale=g).outputs[0]
        L.new(t.mix(at('mkden'), t.mix(at('mktrang'), src, sc(cw)), sc(ck)), to)


def goer(x, y, rot, coat, st, sp=1.6, size=1.0, kids=8, mk=None, **k):
    d, b = dog((x, y, 0), rot, 'Walk', start=st, speed=sp, kids=kids, coat=coat, belly=k.pop('belly', coat), seed=st, **k); marks(b, **mk) if mk else None; PK.append(b); r = top(d); a_ = math.radians(rot); r.scale = [q * size for q in r.scale]; v = .55 * sp * size
    P = [(t / 8 * SEC, (x + math.sin(a_) * v * t / 8 * SEC, y - math.cos(a_) * v * t / 8 * SEC, fz(x + math.sin(a_) * v * t / 8 * SEC, y - math.cos(a_) * v * t / 8 * SEC))) for t in range(9)]; move(r, P); return P


def stayer(x, y, rot, coat, clip='Idle_2', size=1.0, kids=10, seed=1, mk=None, **k):
    d, b = dog((x, y, fz(x, y)), rot, clip, start=seed * 7, kids=kids, coat=coat, belly=k.pop('belly', coat), seed=seed, **k); marks(b, **mk) if mk else None; PK.append(b); r = top(d); r.scale = [q * size for q in r.scale]; return r
BRN = ((.06, .042, .028), (.17, .12, .075)); SAND = ((.095, .078, .058), (.265, .222, .170)); BLK = ((.014, .012, .011), (.056, .049, .042))
turn = lambda t0, d, a_, b_: (lambda t: a_ + (b_ - a_) * float(ss(t, t0, t0 + d)))
conc = lambda: pbr('concrete_moss', 1.4, (.95, .93, .88), bump=.6, sat=.35, streaks=.6); iron = lambda: pbr('rust_coarse_01', .5, (.62, .52, .46), bump=.6)

def hull(V, lo, hi, r):
    c = np.clip(V, lo + r, hi - r); q = (V - c) / r; return c + q / np.maximum(1e-9, np.linalg.norm(q, axis=1))[:, None] * r
def rbox(name, lo, hi, r, step=.07, mat=None):
    """Closed rounded box on a fine even grid, so that cut-outs keep its shading clean."""
    lo, hi, r = (np.array(q, float) for q in (lo, hi, r)); V, F, k0 = [], [], 0; n = np.maximum(2, np.ceil((hi - lo) / step).astype(int))
    for a in range(3):
        u, w = (a + 1) % 3, (a + 2) % 3
        for s in (0, 1):
            A, B = np.meshgrid(np.linspace(lo[u], hi[u], n[u] + 1), np.linspace(lo[w], hi[w], n[w] + 1), indexing='ij'); q = np.zeros(A.shape + (3,)); q[..., u], q[..., w], q[..., a] = A, B, (lo, hi)[s][a]
            I = np.arange(A.size).reshape(A.shape) + k0; k0 += A.size; f = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); V.append(q.reshape(-1, 3)); F.append(f if s else f[:, ::-1])
    V, j = np.unique(np.round(hull(np.concatenate(V), lo, hi, r), 5), axis=0, return_inverse=True); return mesh(name, V.tolist(), j.ravel()[np.concatenate(F)].tolist(), mat, True)
def rr(cx, cz, w, h, r=.1, n=5):
    return [(cx + sx * (w / 2 - r) + r * math.cos(a0 + math.pi / 2 * i / n), cz + sz * (h / 2 - r) + r * math.sin(a0 + math.pi / 2 * i / n)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for i in range(n + 1)]
def prisms(name, L):
    import bmesh
    V, F = [], []
    for ax, pts, a, b in L:
        k, n = len(V), len(pts)
        for q in (a, b): V += [(q, p, z) if ax == 'x' else (p, q, z) for p, z in pts]
        F += [tuple(range(k, k + n)), tuple(range(k + n, k + 2 * n))] + [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
    o = mesh(name, V, F, None, False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def carve(o, cutters):
    for c in cutters: m = o.modifiers.new('Cat', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    for c in cutters: bpy.data.objects.remove(c)

def rod(name, L, mat, cyclic=False):
    m = max(r_ for _, r_ in L); return tubes(name, [(p, [r_ / m] * len(p)) for p, r_ in L], m, mat, cyclic=cyclic)

def bus(loc, rot, seed=3):
    """An old town bus left since 1986: nose at local -Y, doors on its right (local -X), every pane dirty, broken or gone."""
    Q = random.Random(seed); old = set(bpy.data.objects); lo, hi, r_ = np.array((-1.25, -4.7, .1)), np.array((1.25, 4.7, 2.95)), np.array((.32, .45, .40)); face = lambda x, z, d=0.0: tuple(hull(np.array([[x, -4.7, z]]), lo, hi, r_)[0] + np.array((0, d, 0)))
    old_ = dict(bump=.55, streaks=.55, grime=.35, moss=.40, rag=1.6, sat=.85, mossy=(.040, .052, .018)); kem = pbr('rusty_metal_04', 2.7, (1.22, 1.08, .80), name='SonKem', **old_); do = pbr('rusty_metal_04', 2.3, (1.0, .40, .30), name='SonDo', **old_)
    body = rbox('Xe', lo, hi, r_, .07); T_ = .045; core = rbox('Long', lo + T_, hi - T_, r_ - T_ * .6, .12); BELT = .1 + 2.85 / 41 * 19
    W = [(-1, y, .95) for y in (-2.62, -1.5, -.38, .74, 1.86)] + [(-1, 3.93, .56)] + [(1, y, .95) for y in (-3.62, -2.5, -1.38, -.26, .86, 1.98, 3.1)]; D_ = [(-3.80, .86), (3.02, .86)]; fr = [rr(s * .585, 1.97, 1.05, .90, .13) for s in (-1, 1)]; ax_ = (-2.55, 1.62)
    cut = [('x', rr(y, 2.05, w, .74, .11), s * 1.0, s * 1.6) for s, y, w in W] + [('x', rr(y, 1.49, w, 1.86, .07), -1.0, -1.6) for y, w in D_] + [('y', p, -5.4, -4.05) for p in fr] + [('y', rr(0, 1.98, 1.7, .72, .16), 4.2, 5.4)]
    arch_ = [('x', [(y + .60 * math.cos(a), .56 + .60 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], s * .9, s * 1.6) for y in ax_ for s in (-1, 1)]
    carve(body, [core, prisms('Cua1', cut), prisms('Cua2', arch_), box('Cua3', (4, 12, 1.45), (0, 0, -.27))]); me = body.data; me.materials.clear(); me.materials.append(kem); me.materials.append(do); n = len(me.polygons); c = np.empty(n * 3, np.float32); me.polygons.foreach_get('center', c); me.polygons.foreach_set('material_index', (c.reshape(-1, 3)[:, 2] < BELT).astype(np.int32))
    rub = plain('Gioang', (.020, .019, .018), .85, bump=.3); alu = pbr('rust_coarse_01', .7, (.85, .80, .74), bump=.3, name='Nep', sat=.45); ir = iron()
    rod('GioangXe', [([(s * 1.253, y, z) for y, z in rr(yc, 2.05, w, .74, .11)], .021) for s, yc, w in W] + [([face(x, z, -.004) for x, z in p], .024) for p in fr], rub, cyclic=True)
    rod('NepXe', [([(s * 1.256, y, BELT) for y in np.linspace(-4.2, 4.2, 12)], .016) for s in (-1, 1)] + [([face(x, BELT, -.004) for x in np.linspace(-1.1, 1.1, 14)], .016)] + [([(s * 1.225, y, 2.60) for y in np.linspace(-4.2, 4.2, 12)], .014) for s in (-1, 1)] + [([(s * 1.254, y - w / 2, 2.25), (s * 1.254, y + w / 2, 2.25)], .011) for s, y, w in W], alu)
    V, F = [], []
    def pane(P3, kind):
        if kind == 'none': return
        P3 = [Vector(p) for p in P3]; k, n, m = len(V), len(P3), sum((Vector(p) for p in P3), Vector()) / len(P3)
        if kind == 'full': V.extend(P3); F.append(tuple(range(k, k + n))); return
        off = Vector((0, Q.uniform(-.12, .12), Q.uniform(-.10, .12))); inn = [m + off + (p - m) * Q.choice((.38, .55, .7, .82, .93)) for p in P3]; V.extend(P3 + inn); F.extend((k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n))
    for s, y, w in W: pane([(s * 1.238, a, b) for a, b in rr(y, 2.05, w, .74, .11)], Q.choice(('none', 'full', 'full', 'vo', 'vo')) if s < 0 else Q.choice(('none', 'none', 'vo', 'full')))
    kinh = plain('KinhBan', (.085, .09, .08), .16, alpha=.40, smudge=.8); mesh('KinhXe', [tuple(p) for p in V], F, kinh, False)
    for p, broke in zip(fr, (True, False)):
        cx, cz, m = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p), 8; L = [Vector(p[i]).lerp(Vector(p[(i + 1) % len(p)]), u) for i in range(len(p)) for u in ((0, .34, .67) if (Vector(p[i]) - Vector(p[(i + 1) % len(p)])).length > .2 else (0,))]; n = len(L); k_ = [(Q.choice((.30, .52, .60, .74, .86)) if broke else .02) for _ in L]
        g = [face(cx + (q.x - cx) * (k + (1 - k) * j / m) + (.10 * (1 - j / m) if broke else 0), cz + (q.y - cz) * (k + (1 - k) * j / m), .016) for j in range(m + 1) for q, k in zip(L, k_)]
        mesh('KinhLai', g, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], kinh, not broke)
    den = plain('ToiXe', (.012, .012, .011), .8); mesh('BienTuyen', [face(-.62 + 1.24 * i / 14, 2.60 + .20 * j / 3, -.006) for j in range(4) for i in range(15)], [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(3) for i in range(14)], plain('KinhTuyen', (.06, .062, .055), .35, smudge=.9), True)
    boxes('KheGio', [((.92, .03, .034), (0, -4.705, .80 + .062 * i)) for i in range(5)], den); rbox('Can', (-1.23, -4.84, .50), (1.23, -4.64, .62), (.025, .06, .025), .03, plain('CanXe', (.050, .047, .043), .55, bump=.3))
    for s in (-1, 1):
        for x, rad, gone in ((.90, .125, s < 0), (.62, .085, s > 0)):
            o = lathe('VanhDen', [(rad * .86, -.05), (rad * 1.16, -.02), (rad * 1.18, .018), (rad, .034), (rad * .9, .012), (rad * .84, -.05)], alu, 40, (s * x, -4.70, .93)); o.rotation_euler.x = math.pi / 2; o = lathe('ChoaDen', [(.001, -.06 if gone else .03), (rad * .6, -.045 if gone else .022), (rad * .92, 0)], den if gone else plain('KinhDen', (.20, .19, .16), .30, coat=.4, smudge=.9), 40, (s * x, -4.70, .93)); o.rotation_euler.x = math.pi / 2
    rod('GatMua', [([face(s * .25, 1.50, -.03), face(s * .62, 1.86, -.035)], .008) for s in (-1, 1)] + [([(-1.20, -4.52, 2.30), (-1.42, -4.80, 2.26), (-1.44, -4.82, 1.98)], .013), ([(1.20, -4.52, 2.30), (1.40, -4.78, 2.24), (1.41, -4.80, 2.02), (1.33, -4.84, 1.80)], .013)], den); boxes('Guong', [((.17, .03, .28), (-1.44, -4.83, 1.84), (6, 0, 20))], den)
    lop = plain('LopXe', (.030, .028, .026), .92, bump=.4)
    for y in ax_:
        for s in (-1, 1):
            o = lathe('Lop', [(.27, -.13), (.40, -.145), (.485, -.11), (.50, 0), (.485, .11), (.40, .145), (.27, .13)], lop, 56, (s * 1.06, y, .55)); o.rotation_euler.y = s * math.pi / 2; o.scale = (.93, 1.04, 1.05); o = lathe('Vanh', [(.001, .03), (.09, .05), (.11, .015), (.22, -.02), (.255, .05), (.285, .10), (.27, .02), (.26, -.10)], ir, 48, (s * 1.06, y, .55)); o.rotation_euler.y = s * math.pi / 2
    boxes('SanXe', [((2.38, 9.1, .06), (0, 0, .84))] + [((.5, .84, .05), (-1.0, y, .60)) for y, _ in D_], den); ghe = pbr('worn_planks', .5, (.42, .16, .11), bump=.4, name='GheXe')
    boxes('Ghe', [q for y in np.arange(-2.3, 4.2, .82) for x in (-.93, -.48, .93, .48) if Q.random() < .84 and not (x < 0 and 2.4 < y < 3.6) for a in (Q.uniform(-7, 7),) for q in (((.43, .07, .60), (x, y + .2, 1.52), (-8 + a, 0, a * .5)), ((.43, .42, .09), (x, y, 1.18), (0, a * .4, 0)))], ghe)
    rod('TayVin', [([(x, -3.2, 2.42), (x, 4.2, 2.42)], .016) for x in (-.33, .33)] + [([(x, y, .85), (x, y, 2.75)], .017) for x, y in ((-.72, -3.28), (-.72, 2.5), (.33, -1.0), (-.33, .8))] + [([(.62 + .21 * math.cos(a), -3.92 - .21 * math.sin(a) * .42, 1.50 + .21 * math.sin(a) * .9) for a in np.linspace(0, 2 * math.pi, 25)], .013), ([(.62, -3.9, 1.5), (.62, -4.2, .9)], .022)], ir)
    for y, w in D_:      # folded leaves, hanging open
        for k, a in ((-1, 78), (1, -66)):
            c = (-1.25 - .19 * math.sin(math.radians(abs(a))), y + k * (w / 2 - .03 - .19 * math.cos(math.radians(a))), 0); g = (0, 0, 90 + k * (90 - abs(a))); boxes('CanhCua', [((.38, .035, .62), (c[0], c[1], .92), g)], do); boxes('KhungCua', [((.38, .035, .06), (c[0], c[1], z), g) for z in (1.26, 2.36)], kem); ux, uy = math.cos(math.radians(g[2])) * .17, math.sin(math.radians(g[2])) * .17; rod('ThanhCua', [([(c[0] + e_ * ux, c[1] + e_ * uy, 1.2), (c[0] + e_ * ux, c[1] + e_ * uy, 2.38)], .02) for e_ in (-1, 1)], rub)
    rbox('NapGio', (-.42, -1.6, 2.90), (.42, -.7, 3.04), (.06, .06, .05), .08, kem); rbox('NapGio', (-.42, 1.5, 2.90), (.42, 2.4, 3.03), (.06, .06, .05), .08, kem)
    root = bpy.data.objects.new('XeBuyt', None); bpy.context.scene.collection.objects.link(root)
    for o in set(bpy.data.objects) - old - {root}:
        if not o.parent: o.parent = root
    root.location = loc; root.rotation_euler = (math.radians(.6), math.radians(-1.6), math.radians(rot)); bpy.context.view_layer.update(); return root

def block(x, y, w, rot, floors=9, seed=1, win=(.105, .112, .115)):
    """A nine-storey panel block in the haze behind the trees."""
    Q = random.Random(seed); h = floors * 3.0 + 1.2; r_ = bpy.data.objects.new('Nha9T', None); bpy.context.scene.collection.objects.link(r_); n = int(w / 3.2)
    a = [box('Tam', (w, 12, h), (0, 0, h / 2), pbr('concrete_floor_damaged_01', .22, (1.30, 1.28, 1.22), bump=.3, sat=.18, streaks=.8, name='TamNha')), boxes('CuaSo', [((Q.choice((1.5, 1.5, 2.1)), .2, 1.45), (-w / 2 + 1.7 + 3.2 * i, -5.93, 2.1 + 3 * j)) for i in range(n) for j in range(floors)], plain('ToiNha', win, .6)), boxes('Logia', [((2.7, 1.0, 1.0), (-w / 2 + 1.7 + 3.2 * i, -6.4, 1.35 + 3 * j)) for i in range(1, n, 4) for j in range(floors) if Q.random() < .93], pbr('concrete_floor_damaged_01', .4, (1.05, 1.10, 1.12), bump=.3, sat=.18, streaks=.8, name='Logia'))]
    for o in a: o.parent = r_
    r_.location = (x, y, fz(x, y) - .5); r_.rotation_euler.z = math.radians(rot); return r_

if SHOT == 'pri01':
    light('overcast', GREY, rot=20, air=False, elev=46, azim=48, sun=1.5, sky=.95, fill=1.3, exposure=.55, k=6000); rd, gd = zone(); cracks(95); K_ = forest_kit()
    side = lambda y: (-(8 + .185 * y), 5.2 + .085 * y); P = []
    for i in range(3200):
        y = 9 + 150 * R.random() ** 1.3; l, r_ = side(y); w = 26 + .34 * y; x = l - w * R.random() ** 1.25 if R.random() < .55 else r_ + w * R.random() ** 1.25
        P.append((x, y, fz(x, y)))
    P = thin(P, 1.7); plant(K_, P, (.72, 1.15), 3)
    B_ = [(x, y, fz(x, y)) for x, y in thin([((lambda l, r_: l + R.gauss(.8, 1.6) if R.random() < .55 else r_ + R.gauss(-.6, 1.3))(*side(y)), y) for y in [8 + 90 * R.random() ** 1.3 for _ in range(150)]], 1.2)]; scatter(B_, K_['bush'], (.6, 1.2), None, 8, 5, 'Bui')
    FB = [(math.sin(a_) * d, math.cos(a_) * d, fz(math.sin(a_) * d, math.cos(a_) * d)) for a_, d in ((math.radians(R.uniform(-30, 30)), R.uniform(210, 900) ) for _ in range(620)) if abs(math.sin(a_) * d + .9) > 7]; plant(K_, FB, (.55, 1.1), 9)
    cm, ir = conc(), iron(); [lamp_post(-5.3 + R.uniform(-.2, .2), y, (R.uniform(-3, 3), l), R.uniform(-8, 8), cm, ir) for y, l in ((25, 5.5), (49, -3.0), (73, 7.0), (97, -4), (121, 3))]
    a_ = math.radians(3.5); arch(math.sin(a_) * 1330, math.cos(a_) * 1330, 33)
    look = turn(.9, .9, 4, 34); stayer(.78, 4.95, -52, SAND, size=1.02, kids=20, seed=3, mk=dict(kind='saddle'), lids=-.8, lie=True, lean=2.3, pose={'Neck1': (2, 0, 0), 'Head': lambda t: (-9, 0, look(t)), 'Ear1.L': (0, -36, -12), 'Ear1.R': (0, 34, 11)}, breath=(.30, 1.0))
    goer(.08, 8.9, -82, BLK, 4, 1.25, .92, 8, mk=dict(kind='socks'), lean=2.2, pose={'Head': lambda t: (-4 + 2 * math.sin(t * 3), 0, 0)}); stayer(3.0, 13.2, -118, BRN, 'Idle', 1.05, 6, 6, mk=dict(kind='pied', seed=4, cw=(.34, .315, .27)), lean=2.2, pose={'Neck1': (0, 0, 24), 'Head': lambda t: (2, 0, 34 + 6 * math.sin(t))})
    shot('push', 52, 5.6, (0, 0, .62), (-.10, 12, .62 + 12 * math.tan(math.radians(2.0))), .45, SEC, focus=(.7, 4.9, .3), ease=.05)
    haze(reach=1900, h=18, color=(.62, .64, .655), eye=.62, base=.18, patch=.25, far=2500, top=1500)
elif SHOT == 'pri02':      # the dog that still waits: a mongrel sits before one of the evacuation buses
    import dog as DG; exec(compile(open(__file__.rsplit('/', 1)[0] + '/ngoi.py').read(), 'ngoi.py', 'exec'), DG.__dict__); DG._down = DG._sit
    light('overcast', GREY, rot=20, air=False, elev=46, azim=48, sun=1.5, sky=.95, fill=1.3, exposure=.55, k=6000); rd, gd = zone(); cracks(80, seed=23); K_ = forest_kit()
    bx, by, br = -2.75, 17.6, 31.0; X_ = bus((bx, by, fz(bx, by) - .15), br); M_ = X_.matrix_world.copy(); clear = lambda x, y: (lambda q: abs(q.x) > 2.1 or abs(q.y) > 5.9)(M_.inverted() @ Vector((x, y, 0)))
    side = lambda y: (-(6.4 + .15 * y), 4.7 + .070 * y); P = []
    for i in range(3200):
        y = 9 + 150 * R.random() ** 1.3; l, r_ = side(y); w = 26 + .34 * y; x = l - w * R.random() ** 1.25 if R.random() < .55 else r_ + w * R.random() ** 1.25
        if clear(x, y): P.append((x, y, fz(x, y)))
    P = thin(P, 1.7); plant(K_, P, (.72, 1.15), 13)
    B_ = [(x, y, fz(x, y)) for x, y in thin([((lambda l, r_: l + R.gauss(.8, 1.6) if R.random() < .55 else r_ + R.gauss(-.6, 1.3))(*side(y)), y) for y in [8 + 90 * R.random() ** 1.3 for _ in range(170)]], 1.2) if clear(x, y)]
    B_ += [(q.x, q.y, fz(q.x, q.y)) for q in (M_ @ Vector(p) for p in ((-2.2, .5, 0), (-2.3, 4.6, 0), (-1.2, 5.4, 0), (1.9, 1.0, 0), (-1.75, 2.1, 0), (-1.72, -2.75, 0)))]; scatter(B_, K_['bush'], (.6, 1.2), None, 8, 5, 'Bui')
    q = M_ @ Vector((-.15, -1.15, .9)); plant(K_, [(q.x, q.y, q.z)], (.60, .60), 4, name='CayXe')
    top_ = [M_ @ Vector((R.uniform(-.95, .95), R.uniform(-4.3, 4.4), 2.965)) for _ in range(520)]; litter('LaMui', np.array([tuple(p) for p in top_]), seed=6)
    block(17, 172, 58, -9, 9, 4); block(-44, 238, 80, 12, 9, 9)
    look = turn(.35, .8, -16, -4); stayer(1.12, 5.2, 188, SAND, size=1.0, kids=20, seed=6, mk=dict(kind='saddle'), lie=True, pose={'Neck1': (3, 0, 0), 'Head': lambda t: (-6, 0, look(t)), 'Ear1.R': lambda t: (0, 10 * math.exp(-((t - .5) / .09) ** 2), 0)}, breath=(.35, 1.0))
    shot('push', 45, 11, (0, 0, .58), (-.02, 12, .58 + 12 * math.tan(math.radians(2.2))), .30, SEC, focus=(1.0, 6.6, .4), ease=.05)
    haze(reach=1900, h=18, color=(.62, .64, .655), eye=.58, base=.18, patch=.25, far=2500, top=1500)
elif SHOT == 'san01':      # the stadium of Pripyat: rotten benches, moss on the steps, and the pitch is a young wood
    light('overcast', GREY, rot=200, air=False, elev=24, azim=-98, sun=7.5, sky=.80, fill=.95, exposure=.42, k=4500, soft=3); K_ = forest_kit()
    TR, RS, NR = .80, .36, 24; G = -NR * RS - .9; rg = np.random.default_rng(5); wood = pbr('worn_planks', 1.1, (.60, .60, .565), bump=.8, sat=.22, moss=.30, rag=1.9, grime=.2, mossy=(.050, .066, .018)); cm, ir = conc(), iron()
    # the stand: a height field with close columns of points at every riser
    prof = [(0, 0), (.03, .012), (.10, .004), (.25, 0), (.42, 0), (.60, 0), (.72, -.002), (.775, -.006), (.798, -.020)]
    ys, zs, ft = [-2.4, -1.4, -.6, -.2], [0] * 4, [0] * 4
    for k in range(NR):
        for a_, b_ in prof: ys.append(k * TR + a_); zs.append(-k * RS + b_); ft.append(math.exp(-(a_ / .16) ** 2))
    ys, zs, ft = np.array(ys, 'f'), np.array(zs, 'f'), np.array(ft, 'f'); xa = rows(.02, 170, .05, .012); xb = rows(.02, 34, .05, .012); xs = np.concatenate([-xa[::-1], xb]); X, Y = np.meshgrid(xs, ys); row = np.round((Y - .4) / TR); sl = np.floor((X + 2.1 * np.sin(row * 2.3)) / 5.8); hs = lambda k: np.modf(np.abs(np.sin(sl * 12.9 + row * 78.2 + k * 37.7) * 43758.5))[0] - .5
    jn = np.exp(-((np.abs(np.modf(np.abs((X + 2.1 * np.sin(row * 2.3)) / 5.8))[0] - .5) - .5) * 5.8 / .06) ** 2); nose = ss(np.mod(Y + 1e-4, TR), .70, .80); chip = ss(gn(X * 2.1, row * 3.7, seed=3) + .5 * gn(X * 7, row * 5.1, seed=4), .28, .75)
    Z = zs[:, None] + .030 * hs(1) + .012 * hs(2) * np.mod(X, 5.8) + .010 * gn(X * .9, Y * .9, seed=2) - .030 * jn - .11 * chip * nose; Yw = Y - .07 * chip * nose
    mo = np.clip(ft[:, None] * (.75 + .6 * gn(X * .7, row * 2.1, seed=8)) + jn * .9 + 1.25 * ss(fb(X * .32, Y * .8, o=5, seed=9), .02, .45), 0, 1); con = pbr('concrete_floor_damaged_01', 2.4, (1.0, .985, .94), bump=.75, sat=.10, val=1.16, grime=.12, streaks=.4)
    con = stain(stain(con, 'ban', (.085, .070, .046), .95, amount=.85, noise_=.7), 'reu', (.058, .078, .020), .98, new=False, noise_=.9); st = field('Khan', X, Yw, Z, con); paintv(st, 'reu', mo.ravel()); paintv(st, 'ban', np.clip(ft[:, None] * 1.2 + .8 * ss(fb(X * .6 + 7, Y * .9, o=4, seed=19), .05, .5), 0, 1).ravel())
    def kz(x, y): k = np.clip(np.floor(np.asarray(y) / TR), 0, NR - 1); return np.where(np.asarray(y) < 0, 0, -k * RS)
    # benches: three slats on concrete stubs; many slats gone, some hang by one end
    L_, C_ = [], []
    for k in range(1, NR):
        x = -150 + 3.0 * rg.random()
        while x < 28:
            y, z = k * TR + .46, -k * RS; near = math.hypot(x, y) < 30; lost = gn(x * .11, k * .6, seed=31) > .16
            for q in (-.75, .75): C_.append(((.11, .30, .36), (x + q, y, z + .17), (R.uniform(-3, 3), R.uniform(-3, 3), 0)))
            for j in range(3):
                if R.random() < (.80 if lost else .20): continue
                w = 2.96; dx, tz, rz = 0, 0, R.gauss(0, .5); zz = z + .375 - .012 * abs(R.gauss(0, 1))
                if R.random() < .16: w = R.uniform(.9, 2.0); dx = R.choice((-1, 1)) * (2.96 - w) / 2; tz = R.choice((-1, 1)) * R.uniform(2, 9); zz -= .06
                elif R.random() < .10: rz = R.gauss(0, 7); tz = R.gauss(0, 5); zz = z + .20; 
                L_.append(((w, .098, .036), (x + dx, y + (j - 1) * .118, zz), (R.gauss(0, 2.0), tz, rz)))
            x += 3.0
    boxes('Ghe', L_, wood); boxes('TruGhe', C_, cm)
    rail = [([(x, NR * TR + .12, G + .9 + R.uniform(-.04, .04)), (x + R.gauss(0, .05), NR * TR + .12 + R.gauss(0, .08), G + 1.95)], .024) for x in np.arange(-150, 30, 2.4)] + [([(x0 + 1.2 * i, NR * TR + .12 + .10 * gn(x0 + i, 3.0, seed=4), G + h_ + .05 * float(gn((x0 + i) * .4, h_, seed=6))) for i in range(9)], .021) for x0 in np.arange(-150, 26, 9.6) for h_ in (1.42, 1.95) if R.random() < .8]; rod('LanCan', rail, ir)
    # the ground below: cinder track along the stand, kerb, then leaf litter under the trees
    u = np.linspace(-1, 1, 240); gx = -30 + np.sinh(u * 4.2) / math.sinh(4.2) * 900; gy = np.concatenate([[NR * TR - .02], NR * TR + rows(.25, 1500, .25, .03)]); GX, GY = np.meshgrid(gx, gy); soil = pbr('forest_leaves_03', 1.9, (1.0, .93, .80), bump=.9, sat=.72, val=.95); soil = stain(stain(soil, 'xi', (.120, .088, .066), .95, amount=.75, noise_=.9), 'xa', (.085, .115, .032), .97, amount=.9, new=False, noise_=.9)
    dz = lambda x, y: G + .10 * gn(np.asarray(x) * .25, np.asarray(y) * .25, seed=22); gd = field('San', GX, GY, dz(GX, GY), soil); paintv(gd, 'xa', np.maximum(ss(GY, 60, 150), ss(fb(GX * .16, GY * .26, o=4, seed=61), -.12, .30)).ravel()); paintv(gd, 'xi', (1 - ss(GY, 25.6, 27.0)).ravel()); fg = lambda x, y: float(dz(x, y))
    boxes('Via', [((.97, .11, .20), (x, 26.6 + .06 * float(gn(x * .2, 1, seed=3)), G + .10), (R.gauss(0, 2), R.gauss(0, 1.2), R.gauss(0, 1.5))) for x in np.arange(-90, 26, 1.0) if R.random() < .82], pbr('concrete_floor_damaged_01', 1.1, (1.15, 1.13, 1.08), bump=.6, sat=.08, moss=.35, rag=1.9, name='DaVia'))
    # a goal that nobody moved
    gm = Matrix.Translation((-20.2, 23.2, fg(-20.2, 23.2))) @ Matrix.Rotation(math.radians(28), 4, 'Z') @ Matrix.Rotation(math.radians(3), 4, 'X'); g_ = lambda P: [tuple(gm @ Vector(p)) for p in P]; white = pbr('rusty_metal_04', .9, (2.1, 2.1, 2.0), bump=.5, sat=.55, streaks=.4, name='SonGon')
    rod('KhungThanh', [(g_([(-3.66, 0, -.1), (-3.66, 0, 2.44)]), .056), (g_([(3.66, 0, -.1), (3.66, 0, 2.44)]), .056), (g_([(-3.72, 0, 2.44), (-1.2, 0, 2.425), (1.4, 0, 2.415), (3.72, 0, 2.44)]), .056)], white); rod('GiangSau', [(g_([(s * 3.66, 0, 2.44), (s * 3.66, .75, 2.36), (s * 3.66, 1.9, .02)]), .024) for s in (-1, 1)] + [(g_([(-3.66, 1.9, .03), (3.66, 1.9, .03)]), .024), (g_([(-3.66, .75, 2.36), (3.66, .75, 2.34)]), .018)], ir)
    # the wood on the pitch, saplings between the rows, the town's forest behind
    fi = lambda x, y: math.degrees(math.atan2(-x, y)); P = []
    for i in range(110):
        for j in range(42):
            x, y = -232 + 2.55 * i + R.gauss(0, .75), 23.2 + 2.55 * j + R.gauss(0, .75)
            if 14 < fi(x, y) < 97 and not (33 < fi(x, y) < 50 and y < 27.2) and (y > 27.2 or R.random() < .30) and R.random() < .72 + .5 * float(gn(x * .07, y * .07, seed=71)): P.append((x, y, fg(x, y)))
    cl = lambda p, f_=.045: float(gn(p[0] * f_, p[1] * f_, seed=77)) + R.gauss(0, .13); edge_ = [p for p in P if p[1] < 30]; hi, md, lo_ = [], [], []
    for p in P:
        if p[1] >= 30: v_ = cl(p); (hi if v_ > .24 else md if v_ > -.16 else lo_).append(p)
    plant(K_, hi, (.84, 1.22), 3); plant(K_, md, (.58, .90), 13); plant(K_, lo_, (.36, .62), 23); plant(K_, edge_, (.34, .66), 6, name='CayMep')
    scatter([(x, y, fg(x, y)) for x, y in ((-6 - 120 * R.random() ** 1.3, 28 + 40 * R.random() ** 1.5) for _ in range(420)) if 16 < fi(x, y) < 95], K_['bush'], (.40, 1.25), None, 8, 25, 'BuiSan')
    scatter([(x, y, fg(x, y)) for x, y in ((R.uniform(-90, 4), 20.2 + 8 * R.random() ** 1.4) for _ in range(120)) if not (32 < fi(x, y) < 51 and y < 25.5)], K_['bush'], (.45, 1.1), None, 8, 5, 'BuiMep')
    S_ = [(x, k * TR + .10, -k * RS) for x, k in ((-95 * R.random() ** 1.15 - 5, R.randint(2, NR - 1)) for _ in range(64)) if math.hypot(x, k * TR) > 10.5 and not (31 < fi(x, k * TR) < 52 and k > 6)]; plant(K_, S_, (.16, .42), 12, name='CayBac'); plant(K_, [(-6.6, .86, -RS)], (.33, .33), 5, name='CayTruoc')
    scatter([(x, k * TR + .08, -k * RS) for x, k in ((-70 * R.random() ** 1.3 - 2.4, R.randint(1, NR - 1)) for _ in range(90)) if math.hypot(x, k * TR) > 5.0 and not (33 < fi(x, k * TR) < 50 and k > 15)], K_['bush'], (.18, .55), None, 8, 15, 'BuiBac')
    FB = [(-math.sin(a_) * d, math.cos(a_) * d, G) for a_, d in ((math.radians(R.uniform(18, 94)), R.uniform(175, 900)) for _ in range(1500)) if math.cos(a_) * d > 132 or math.sin(a_) * d > 236]; [plant(K_, [p for p in FB if a_ <= cl(p, .012) < b_], s_, 9 + i, name='RungXa') for i, (a_, b_, s_) in enumerate(((-9, -.12, (.50, .85)), (-.12, .20, (.80, 1.20)), (.20, 9, (1.15, 1.65))))]
    ks = lambda x, y: np.mod(np.asarray(y) + 1e-4, TR); kn = lambda x, y, z, n: (np.asarray(n) > .6) * np.clip(np.exp(-(ks(x, y) / .10) ** 2) * ss(gn(x * .8, np.floor(np.asarray(y) / TR) * 2.1, seed=8), -.45, .25) + .55 * ss(fb(x * .32, np.asarray(y) * .8, o=4, seed=9), .10, .5), 0, 1)
    blades(st, 120000, (0, 1.4), kn, (.05, .24), .0034, GREEN, 4.2, .6, .28, seed=6, name='CoBac', grow=.55, p=1.25); blades(st, 50000, (0, 1.4), kn, (.10, .38), .0032, STRAW, 4.6, .8, .22, seed=7, name='CoKhoBac', grow=.55, p=1.25)
    blades(gd, 90000, (-12, 19), lambda x, y, z, n: .25 + .75 * ss(fb(x * .5, y * .5, o=3, seed=43), -.3, .3), (.10, .42), .0040, GREEN, 9.0, .6, .28, seed=4, name='CoSan', grow=.60, p=1.2); blades(gd, 60000, (-12, 19), None, (.20, .55), .0040, STRAW, 9.0, .8, .22, seed=3, name='CoKhoSan', grow=.60, p=1.2)
    n = 26000; lx = 3 - 60 * rg.random(n) ** 1.6; k = np.minimum(NR - 1, (NR * rg.random(n) ** 1.25).astype(int)); off_ = np.where(rg.random(n) < .72, .02 + .16 * rg.random(n) ** 1.6, .78 * rg.random(n)); litter('LaBac', np.stack([lx, k * TR + off_, -k * RS + .010 + .02 * (off_ < .1)], 1), (.020, .046), 9); litter('LaLoi', np.stack([1.0 - 16 * rg.random(5200) ** 1.5, .16 - 1.9 * rg.random(5200) ** 1.8, np.full(5200, .012)], 1), (.020, .050), 10)
    # floodlight masts: lattice, a bent rack of lamps, half of them blind
    def mast(x, y, h, rot, seed):
        q = random.Random(seed); wd = lambda z: 1.05 - .72 * z / h; T_ = []; lv = [0]
        while lv[-1] < h - 1.2: lv.append(lv[-1] + max(.9, 1.5 * wd(lv[-1])))
        lv.append(h)
        cr = lambda z: [(s * wd(z), r_ * wd(z), z) for s, r_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): T_.append(([cr(z)[i] for z in lv], .050))
        for a_, b_ in zip(lv, lv[1:]):
            A, B = cr(a_), cr(b_)
            for i in range(4): j = (i + 1) % 4; T_ += [([A[i], B[j]], .024), ([A[j], B[i]], .024), ([B[i], B[j]], .026)]
        T_ += [([(-2.5, -.5, h + .3 + .82 * j), (2.5, -.5, h + .3 + .82 * j - .10)], .045) for j in range(4)] + [([(sx, -.5, h - .2), (sx, -.5, h + 2.95)], .040) for sx in (-2.4, -.8, .8, 2.4)] + [([(s * .33, .3, h - .4), (s * .8, -.5, h + 2.0)], .045) for s in (-1, 1)] + [([(1.2, -.55, h + .4), (1.35, -.6, h - 1.5), (1.1, -.5, h - 4.2)], .014)]
        a_ = rod('CotPha', T_, ir); r_ = put(None, 'CotPha'); a_.parent = r_; cup = plain('ChoaPha', (.23, .225, .21), .5, metal=.5); gl = plain('KinhPha', (.30, .32, .33), .18, coat=.6, smudge=.7)
        for j in range(4):
            for i in range(6):
                if q.random() < .30: continue
                o = lathe('Pha', [(0, .30), (.12, .28), (.22, .12), (.27, 0), (.25, -.01)], cup, 20, (-2.05 + .82 * i, -.62, h + .3 + .82 * j - .05)); o.rotation_euler = (math.radians(-90 + q.gauss(28, 6)), 0, math.radians(q.gauss(0, 9))); o.parent = r_
                if q.random() < .62: o2 = lathe('KinhPha', [(0, .03), (.24, .01)], gl, 20, o.location); o2.rotation_euler = o.rotation_euler; o2.parent = r_
        r_.location = (x, y, G); r_.rotation_euler = (math.radians(1.2), math.radians(-1.6), math.radians(rot)); return r_
    mast(-46, 42, 17.2, 40, 1); mast(-152, 46, 20.5, 60, 2); mast(-118, 128, 20.5, 160, 3)
    for x, y, w, r_, f in ((-268, 128, 58, 66, 9), (-372, 236, 96, 54, 9), (-196, 322, 30, 32, 16), (-250, 330, 70, 40, 9)): block(x, y, w, r_, f, 3, (.004, .004, .005)).location.z = G - .5
    birds((-74, 74, 7.5), (16, 7, 4), 11, (6.5, -2.0, .8), .85, (.022, .022, .024), 5)
    shot('push', 30, 9, (0, 0, 1.62), (-24.6, 17.2, -2.85), .55, SEC, focus=(-14, 10, -3), ease=.05)
    haze(reach=430, h=26, color=(.655, .650, .635), eye=1.62, z0=G, base=.15, patch=.28, far=2500, top=1500)
done(OUT, 1024, 512)
