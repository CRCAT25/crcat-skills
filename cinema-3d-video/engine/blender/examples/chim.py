import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(24); R = random.Random(11); G = np.random.default_rng(7)
SOLO = os.environ.get('CHIM') == 'solo'
MM = .001; rad = math.radians


class C4(T):
    def put(s, n, key, v):
        sock = n.inputs[key] if not isinstance(key, str) or key in n.inputs else n.inputs[int(key.strip(' i'))]
        T.put(s, n, key, (*v, 1.0) if isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA' else v)


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, C4(nt)


# ---------------------------------------------------------------- the bird: millimetres, beak +x, up +z, feet at 0,0,0
A = np.array
def ax(p): c, s = math.cos(rad(p)), math.sin(rad(p)); return A([[c, 0, s], [0, 1, 0], [-s, 0, c]])
HD = A((-3.0, 0, -8.0))                # the head as first drawn stood on a long neck: everything on it is shifted by this
ELL = [((-6, 0, 41), (31, 19.5, 19), 38), ((8, 0, 47), (20.5, 20, 20.5), 42), ((-8, 0, 35), (20, 17, 14), 22), ((-27, 0, 28), (19, 9.5, 8), 25),
       ((-38, 0, 21), (15, 5.8, 4.8), 14), ((13.5, 0, 59), (17, 16.5, 17.5), 50), ((18.5, 0, 67), (13, 13.4, 13.5), 58), ((23.5, 0, 73.2), (12.6, 11.2, 10.6), 8), ((33, 0, 72), (6.5, 5.8, 5.6), -8),
       ((-4, 9, 26), (7, 5, 8), -25), ((-4, -9, 26), (7, 5, 8), -25)]
ELL = [(A(c, float), A(r, float), ax(p)) for c, r, p in ELL]


def SDF(p, k=2.6):
    s = 0
    for c, r, m in ELL:
        q = (p - c) @ m.T; a = np.linalg.norm(q / r, axis=-1) + 1e-6; b = np.linalg.norm(q / (r * r), axis=-1) + 1e-9
        s = s + np.exp(-np.clip(a * (a - 1) / b, -30, 60) / k)
    return -k * np.log(s + 1e-30)


def grad(p, h=.4):
    g = np.stack([SDF(p + A(e) * h) - SDF(p - A(e) * h) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)
    return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)


def onto(p, h=0.0, n=3):
    for _ in range(n): p = p - grad(p) * (SDF(p) - h)[..., None] * .92
    return p


def nets(lo, hi, st):
    """Surface nets: a quad skin on the zero level of SDF."""
    ax_ = [np.arange(a, b + st, st) for a, b in zip(lo, hi)]; g = np.stack(np.meshgrid(*ax_, indexing='ij'), -1); v = SDF(g); n = v.shape
    ins = v < 0; c = sum(ins[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k].astype(int) for i in (0, 1) for j in (0, 1) for k in (0, 1))
    act = (c > 0) & (c < 8); idx = -np.ones(act.shape, int); idx[act] = np.arange(act.sum()); V = g[:-1, :-1, :-1][act] + st / 2; F = []
    for d in range(3):
        o = [e for e in range(3) if e != d]; sl0 = [slice(1, -1)] * 3; sl1 = [slice(1, -1)] * 3; sl0[d] = slice(0, -1); sl1[d] = slice(1, None)
        a, b = ins[tuple(sl0)], ins[tuple(sl1)]; w = np.argwhere(a != b); fl = a[tuple(w.T)]; w[:, o[0]] += 1; w[:, o[1]] += 1
        def cell(u, t): q = w.copy(); q[:, o[0]] += u; q[:, o[1]] += t; return idx[tuple(q.T)]
        q = np.stack([cell(-1, -1), cell(0, -1), cell(0, 0), cell(-1, 0)], 1); fl = fl if d != 1 else ~fl; q[~fl] = q[~fl][:, ::-1]; F.append(q)
    return onto(V, 0, 3), np.concatenate(F)


SPINE = A([(47, 0, 71.5), (35, 0, 74), (25, 0, 75), (16.5, 0, 69), (8, 0, 56), (-6, 0, 41), (-26, 0, 27), (-60, 0, 14)], float)
def along(p):
    """Position along the spine in mm from the beak, and the way the feathers point there."""
    a, b = SPINE[:-1], SPINE[1:]; d = b - a; L = np.linalg.norm(d, axis=1); at = np.r_[0, np.cumsum(L)[:-1]]
    t = np.clip(((p[..., None, :] - a) * d).sum(-1) / L ** 2, 0, 1); r = np.linalg.norm(p[..., None, :] - (a + t[..., None] * d), axis=-1)
    w = np.exp(-(r - r.min(-1, keepdims=True)) / 2.5); w /= w.sum(-1, keepdims=True)
    return (w * (at + t * L)).sum(-1), (w[..., None] * (d / L[:, None])).sum(-2)


DEN, NAU, NAU2 = A((.0060, .0052, .0056)), A((.128, .094, .066)), A((.060, .041, .028))
TRANG, KEM, DO = A((.80, .77, .72)), A((.50, .41, .31)), A((.72, .045, .018))
def lerp(a, b, f): return a + (b - a) * f[..., None]
def bodyab(p):
    c, s = math.cos(rad(38)), math.sin(rad(38)); return (p[..., 0] + 5) * c + (p[..., 2] - 42) * s, -(p[..., 0] + 5) * s + (p[..., 2] - 42) * c


def mau(p):
    """The plumage, by place on the resting bird."""
    p = p - HD * ss(p[..., 2] + .45 * p[..., 0], 58, 76)[..., None]; x, y, z = p[..., 0], np.abs(p[..., 1]), p[..., 2]; a, v = bodyab(p); n = fb(x * .22, p[..., 1] * .22, z * .22, 3, 5) * 2.0
    c = lerp(np.broadcast_to(TRANG, p.shape), KEM, ss(-a + v * .3 + n * 3, 4, 26) * .75)
    c = lerp(c, NAU, ss(v + n + ss(-a, 5, 30) * 3, 1.5, 5.5))
    col = ss(a, 17, 21) * (1 - ss(a, 27.5 + v * .25, 31 + v * .25)) * ss(v + (y - 9) * .8 + n * 1.4, -12, -8) * ss(y, 5, 9)
    c = lerp(c, NAU2 * .7, col); nv = -(x - 18) * .80 + (z - 69) * .60; c = lerp(c, lerp(NAU, NAU2 * .55, ss(z, 62, 74)), ss(a, 22, 28) * ss(nv + n, -.5, 2.5))
    zr = z - (24 + (x + 30) * .35); c = lerp(c, DO, ss(-x + n, 18, 22) * (1 - ss(zr + n * .5, .2, 2.2)))
    zc = np.interp(x, [4, 10, 16, 22, 28, 34, 42], [82, 74, 73.5, 77.0, 80.4, 81.4, 79.6])
    head = ss(a, 27, 31); cap = ss(z - zc + n * .3, -.5, .7) * ss(x + n, 9, 15)
    c = lerp(c, TRANG * 1.04, head * (1 - cap) * (1 - ss(nv + n, -.5, 2.5))); c = lerp(c, DEN, cap)
    e = np.hypot((x - 29.6) / 7.6, (z - 76.3 - (x - 29.6) * .16) / 4.1)
    c = lerp(c, DEN * 1.4, ss(e, 1.02, 1.12) * (1 - ss(e, 1.27, 1.42)) * (1 - ss(z - (x - 29.6) * .2, 77.5, 79)) * head * ss(x, 18, 22))
    r = np.hypot((x - 27.9) / 4.0, (z - 80.6 - (x - 27.9) * .10) / 1.75); return lerp(c, DO * 1.1, 1 - ss(r, .85, 1.1))


EYE = A([[33.2, s * 0, 83.3] for s in (1, -1)], float) + HD
def side_y(x, z, h=0.0):
    lo, hi = np.zeros_like(x), np.full_like(x, 34.0)
    for _ in range(22):
        m = (lo + hi) / 2; out = SDF(np.stack([x, m, z], -1)) > h; hi = np.where(out, m, hi); lo = np.where(out, lo, m)
    return (lo + hi) / 2
_y = float(side_y(EYE[:1, 0], EYE[:1, 2])[0]); EYE[0, 1], EYE[1, 1] = _y - .95, -_y + .95


def fsize(p):
    """Length of a feather (mm) by place."""
    a, v = bodyab(p); u = along(p)[0]; L = np.interp(u, [8, 14, 24, 34, 46, 62, 90, 120], [1.7, 2.3, 3.4, 5.2, 7.5, 9.5, 10.5, 11.5])
    return L * (1 + .25 * ss(-v, 0, 12) * ss(u, 40, 60)) * np.where((p[..., 2] < 26) & (np.abs(p[..., 0] + 3) < 9), .62, 1)


BONES = dict(than=(0, 0, 40), co=(11, 0, 60), dau=(20, 0, 69), ham=(36, 0, 71.4), si=(50, 0, 71), canhL=(14, 13.5, 55), canhR=(14, -13.5, 55), duoi=(-33, 0, 25))
def wbody(p):
    u = along(p)[0]; h = 1 - ss(u, 24, 41); b = ss(u, 36, 60); t = ss(-p[..., 0], 34, 46) * .8
    return dict(than=np.clip(b, 0, 1) * (1 - t), dau=np.minimum(h, 1 - b), co=np.clip(1 - h - b, 0, 1), duoi=t * b)


bpy.ops.object.armature_add(); ARM = bpy.context.object; ARM.name = 'Xuong'; bpy.ops.object.mode_set(mode='EDIT')
eb = ARM.data.edit_bones; eb.remove(eb[0])
for k_, p_ in BONES.items(): b_ = eb.new(k_); b_.head = Vector(p_) * MM; b_.tail = b_.head + Vector((0, .01, 0)); b_.roll = 0
for k_, q_ in dict(co='than', dau='co', ham='dau', si='dau', canhL='than', canhR='than', duoi='than').items(): eb[k_].parent = eb[q_]
bpy.ops.object.mode_set(mode='OBJECT'); ARM.hide_render = True


def mk(name, V, F, mat, W, col=None, uv=None, pha=None, N=None, keys_=None, smooth=True):
    V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F); me = bpy.data.meshes.new(name); nf, k = F.shape
    me.vertices.add(len(V)); me.vertices.foreach_set('co', (V * MM).astype('f').ravel()); me.loops.add(nf * k); me.loops.foreach_set('vertex_index', F.astype('i').ravel())
    me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(0, nf * k, k, 'i')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(nf, smooth))
    if col is not None: at = me.attributes.new('mau', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.clip(col.reshape(-1, 3), 0, 4), np.ones(len(V))].astype('f').ravel())
    if uv is not None: at = me.attributes.new('vuv', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.c_[uv.reshape(-1, 2), pha.ravel()].astype('f').ravel())
    if N is not None: me.normals_split_custom_set_from_vertices(N.reshape(-1, 3).tolist())
    o = put(me, name); me.materials.append(mat); W = W if isinstance(W, dict) else {W: np.ones(len(V))}
    for b, w in W.items():
        g = o.vertex_groups.new(name=b); q = np.round(np.broadcast_to(np.asarray(w).ravel(), (len(V),)) * 24).astype(int)
        for l in range(1, 25):
            i = np.nonzero(q == l)[0]
            if len(i): g.add(i.tolist(), l / 24, 'REPLACE')
    if keys_:
        o.shape_key_add(name='0')
        for n, K in keys_.items(): s = o.shape_key_add(name=n); s.data.foreach_set('co', (K.reshape(-1, 3) * MM).astype('f').ravel()); s.value = 0
    d = o.modifiers.new('X', 'ARMATURE'); d.object = ARM; o.parent = ARM; return o


def grid_faces(N, r, c, off=0):
    j, i = np.meshgrid(np.arange(r - 1), np.arange(c - 1), indexing='ij'); q = (j * c + i).ravel()
    f = np.stack([q, q + 1, q + c + 1, q + c], 1); return (f[None] + (np.arange(N) * r * c)[:, None, None]).reshape(-1, 4) + off


def feather_mat(name, barb=1.0, edge=0.0, sheen=.25, trans=.22, k=1.0):
    m, nt, t = nodes(name); at = t('ShaderNodeAttribute', dict(attribute_name='mau')); uv = t('ShaderNodeSeparateXYZ', i0=t('ShaderNodeAttribute', dict(attribute_name='vuv')).outputs['Vector'])
    x, y, p = uv.outputs[0], uv.outputs[1], uv.outputs[2]; ab = t.math('ABSOLUTE', x); d = t.math('SUBTRACT', y, t.math('MULTIPLY', ab, 1.15))
    vec = t('ShaderNodeCombineXYZ', X=t.math('MULTIPLY', d, 2.1), Y=t.math('ADD', t.math('MULTIPLY', x, .10), t.math('MULTIPLY', p, 37.0)), Z=0.0).outputs[0]
    n1 = t('ShaderNodeTexNoise', Vector=vec, Scale=1.0, Detail=3.0, Roughness=.7).outputs[0]
    f = t.math('ADD', 1 - .5 * barb, t.math('MULTIPLY', n1, barb)); f = t.math('MULTIPLY', f, t.math('ADD', .84, t.math('MULTIPLY', p, .32)))
    col = t.mix(1.0, at.outputs['Color'], t('ShaderNodeCombineColor', Red=f, Green=f, Blue=f).outputs[0], 'MULTIPLY')
    if edge:
        rib = t.ramp(ab, .30, .12); col = t.mix(t.math('MULTIPLY', rib, .75), col, (.028, .017, .010))
    bm = t('ShaderNodeBump', Strength=.5, Distance=.00016, Height=n1)
    b = t('ShaderNodeBsdfPrincipled', i0=col, Roughness=.52, Normal=bm.outputs[0]); b.inputs['Specular IOR Level'].default_value = .32
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .4
    tr = t('ShaderNodeBsdfTranslucent', Color=t.mix(.35, col, (.42, .29, .18)), Normal=bm.outputs[0])
    mx = t('ShaderNodeMixShader', i0=trans, i1=b.outputs[0], i2=tr.outputs[0]); o = t('ShaderNodeOutputMaterial', Surface=mx.outputs[0]); return m


VU, CANH = feather_mat('VuThan', .75, sheen=.05, trans=.20), feather_mat('VuCanh', .62, 1.0, .05, .22)
sV, sF = nets((-60, -26, 6), (48, 26, 100), 1.25)
sN = grad(sV); sU = along(sV)[0]
mk('Da', sV - sN * .55, sF, VU, wbody(sV), mau(sV) * .55, np.zeros((len(sV), 2)), np.full(len(sV), .5))

# contour feathers: a shingle of soft blades with loose barbs round the tip
tri = np.concatenate([sF[:, [0, 1, 2]], sF[:, [0, 2, 3]]]); e1, e2 = sV[tri[:, 1]] - sV[tri[:, 0]], sV[tri[:, 2]] - sV[tri[:, 0]]
area = np.linalg.norm(np.cross(e1, e2), axis=1) / 2; Lc = fsize(sV[tri[:, 0]]); pr = area / Lc ** 2; pr /= pr.sum(); NC = 60000 if SOLO else 60000
q_ = G.choice(len(tri), NC, p=pr); r1, r2 = G.random(NC), G.random(NC); fl = r1 + r2 > 1; r1[fl], r2[fl] = 1 - r1[fl], 1 - r2[fl]
cand = onto(sV[tri[q_, 0]] + e1[q_] * r1[:, None] + e2[q_] * r2[:, None]); cl = fsize(cand); keep, cells = [], {}
cand_ok = (cand[:, 0] < 38.6) & (np.linalg.norm(cand[:, None] - EYE[None], axis=-1).min(1) > 2.45)
for i in range(NC):
    if not cand_ok[i]: continue
    p, d = cand[i], cl[i] * .235; c0 = (p // 4).astype(int); ok = True
    for ii in range(c0[0] - 1, c0[0] + 2):
        for jj in range(c0[1] - 1, c0[1] + 2):
            for kk in range(c0[2] - 1, c0[2] + 2):
                for q, dq in cells.get((ii, jj, kk), ()):
                    if (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 < min(d, dq) ** 2: ok = False; break
                if not ok: break
            if not ok: break
        if not ok: break
    if ok: keep.append(i); cells.setdefault(tuple(c0), []).append((p, d))
P0 = cand[keep]; L0 = cl[keep] * G.uniform(.85, 1.15, len(keep)); n0 = len(P0); N0 = grad(P0); T0 = along(P0)[1]
wild = ss(L0, 6, 10); T0 = T0 + G.normal(0, 1, (n0, 3)) * (.07 + .05 * wild)[:, None]; T0 -= N0 * (T0 * N0).sum(-1, keepdims=True); T0 /= np.linalg.norm(T0, axis=1, keepdims=True); B0 = np.cross(N0, T0)
PH_ = G.random(n0); HW = L0 * .33; lift = .075 * L0 + .22; r_, c_ = 6, 5
s = np.linspace(0, 1, r_); c = np.linspace(-1, 1, c_); prof_ = np.interp(s, [0, .2, .45, .7, .88, 1], [.25, .72, 1, .95, .62, .10])
def lay(sx, bx, hh):
    """Points of feather i at length sx, side bx (mm), height hh over the skin."""
    sh = sx.shape; w = lambda a: a.reshape((n0,) + (1,) * (len(sh) - 1) + (3,)); p = w(P0) + w(T0) * sx[..., None] + w(B0) * bx[..., None]
    p = onto(p.reshape(-1, 3), 0, 2); g = grad(p); return (p + g * hh.reshape(-1)[:, None]).reshape(sh + (3,)), g.reshape(sh + (3,))
S_ = L0[:, None, None] * (s[None, :, None] - .12 * np.abs(c[None, None, :]) * s[None, :, None]); B_ = HW[:, None, None] * prof_[None, :, None] * c[None, None, :]
H_ = .05 + lift[:, None, None] * s[None, :, None] ** 1.2 * (1 - .28 * c[None, None, :] ** 2) + .0
V1, G1 = lay(np.broadcast_to(S_, (n0, r_, c_)), np.broadcast_to(B_, (n0, r_, c_)), np.broadcast_to(H_, (n0, r_, c_)))
tipc = mau(P0 + T0 * L0[:, None] * .6); C1 = lerp(np.broadcast_to(tipc[:, None, None], V1.shape), mau(V1), np.broadcast_to((1 - ss(L0, 3, 6))[:, None, None] * .8, V1.shape[:3]))
dark = np.interp(s, [0, .5, 1], [.55, .92, 1.06])[None, :, None, None]; brown = ss(C1.mean(-1), .02, .10) * (1 - ss(C1.mean(-1), .16, .34)); edge_ = (np.abs(c)[None, None, :] ** 3 + s[None, :, None] ** 6).clip(0, 1)
C1 = C1 * dark * (1 + .38 * (brown * edge_)[..., None]); UV1 = np.stack([np.broadcast_to(B_, V1.shape[:3]), np.broadcast_to(S_, V1.shape[:3])], -1); PH1 = np.broadcast_to(PH_[:, None, None], V1.shape[:3])
okf = (np.linalg.norm(V1[..., None, :] - EYE, axis=-1).min((1, 2, 3)) > 2.27) & (V1[..., 0].max((1, 2)) < 40)
gn_ = np.cross(np.gradient(V1, axis=2), np.gradient(V1, axis=1)); gn_ /= np.linalg.norm(gn_, axis=-1, keepdims=True) + 1e-9; gn_ *= np.sign((gn_ * G1).sum(-1, keepdims=True)); tl = G.normal(0, 1, (n0, 2)); Nn = G1 * .5 + gn_ * .5 + (B0 * tl[:, :1] * .13 + T0 * tl[:, 1:] * .09)[:, None, None]; Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
# loose barbs
nb, rb = 13, 4; sb0 = G.uniform(.28, .92, (n0, nb)); sg = np.sign(G.random((n0, nb)) - .5); tb = np.linspace(0, 1, rb); bl = G.uniform(.26, .48, (n0, nb)) * (1.12 - .35 * sb0)
wS = L0[:, None, None] * (sb0[..., None] + bl[..., None] * tb * .92); wB = HW[:, None, None] * sg[..., None] * (np.interp(sb0, s, prof_)[..., None] * G.uniform(.1, .95, (n0, nb))[..., None] + .30 * tb * (1 - .45 * tb) * G.uniform(.3, 1.5, (n0, nb))[..., None])
wH = .10 + lift[:, None, None] * (sb0[..., None] + bl[..., None] * tb) ** 1.2 * G.uniform(.85, 1.25, (n0, nb))[..., None] + .05 * L0[:, None, None] * tb ** 2 * G.uniform(-.3, 1.1, (n0, nb))[..., None]
wr = np.interp(L0, [2, 5, 11], [.055, .075, .10])[:, None, None] * np.interp(tb, [0, .6, 1], [1, .75, .12])
VB = np.stack([wB - wr, wB + wr], -1); SB = np.stack([wS, wS], -1); HB = np.stack([wH, wH], -1); V2, G2 = lay(SB, VB, HB)
C2 = np.broadcast_to(tipc[:, None, None, None], V2.shape) * G.uniform(.68, 1.25, (n0, nb))[..., None, None, None]; C2 = lerp(C2, mau(V2), np.broadcast_to((1 - ss(L0, 3, 6))[:, None, None, None] * .7, V2.shape[:-1])); PH2 = np.broadcast_to(PH_[:, None, None, None], V2.shape[:-1])
okb = okf[:, None] & (np.linalg.norm(V2[..., None, :] - EYE, axis=-1).min((2, 3, 4)) > 2.22); UV2 = np.stack([VB, SB], -1)
nk, bk = okf.sum(), okb.sum(); Vb = np.concatenate([V1[okf].reshape(-1, 3), V2[okb].reshape(-1, 3)])
Fb = np.concatenate([grid_faces(nk, r_, c_), grid_faces(bk, rb, 2, nk * r_ * c_)])
mk('Long', Vb, Fb, VU, wbody(Vb), np.concatenate([C1[okf].reshape(-1, 3), C2[okb].reshape(-1, 3)]), np.concatenate([UV1[okf].reshape(-1, 2), UV2[okb].reshape(-1, 2)]),
   np.r_[PH1[okf].ravel(), PH2[okb].ravel()], np.concatenate([Nn[okf].reshape(-1, 3), G2[okb].reshape(-1, 3)]))
print('CHIM feathers', nk, 'barbs', bk, 'verts', len(Vb))


# crest: narrow blades from the crown that meet in a point
def strands(name, root, mid, tip, w0, col, bone, mat=VU, rows=9, face=(0, 1, 0)):
    n = len(root); t_ = np.linspace(0, 1, rows)[None, :, None]; r, m, q = (A(v, float)[:, None] for v in (root, mid, tip)); p = r * (1 - t_) ** 2 + m * 2 * t_ * (1 - t_) + q * t_ ** 2
    d = np.gradient(p, axis=1); f = np.broadcast_to(A(face, float), (n, 3)) if np.ndim(face) == 1 else face; b = np.cross(d, f[:, None]); b /= np.linalg.norm(b, axis=-1, keepdims=True) + 1e-9
    w = A(w0, float).reshape(-1, 1, 1) * np.interp(t_, [0, .3, .7, 1], [.6, 1, .72, .05]); ny = np.cross(b, d); ny /= np.linalg.norm(ny, axis=-1, keepdims=True) + 1e-9
    V = np.stack([p - b * w, p + ny * w * .25, p + b * w], 2); ph = G.random(n); cc = np.broadcast_to(A(col, float).reshape((-1, 1, 1, 3)) if np.ndim(col) > 1 else A(col), V.shape) * np.broadcast_to(np.interp(t_, [0, 1], [.8, 1.15])[..., None], V.shape)
    uv = np.stack([np.broadcast_to(np.stack([-w, w * 0, w], 2)[..., 0], V.shape[:3]), np.broadcast_to(t_ * 20, V.shape[:3])], -1)
    return mk(name, V, grid_faces(n, rows, 3), mat, bone, cc, uv, np.broadcast_to(ph[:, None, None], V.shape[:3]))


nq = 900; cx = 17.5 + 22.5 * G.random(nq) ** .82; cy = (G.normal(0, 3.6, nq)).clip(-8, 8); base = onto(np.stack([cx, cy, np.full(nq, 93.0)], 1) + HD, -.6, 7); APEX = A((20.5, 0, 114.5)) + HD
rk = np.abs(G.normal(0, .42, nq)).clip(0, .90); rk = (1 - rk) * (1 - .62 * (np.abs(cy) / 8) ** 1.3) * np.interp(cx, [17.5, 20, 24, 30, 35, 40], [.30, .60, .95, 1, .86, .55]); ap = APEX + np.c_[G.normal(0, .7, nq), G.normal(0, .45, nq), G.normal(0, 1.1, nq)]
tip = base + (ap - base) * rk[:, None]; midp = base * .55 + tip * .45 + np.stack([np.interp(cx, [17.5, 24, 32, 40], [1.4, .8, -.2, -1.2]), cy * -.12, np.full(nq, .6)], 1) * (rk[:, None] + .2)
strands('Mao', base, midp, tip, G.uniform(.30, .62, nq) * np.interp(rk, [0, .3, 1], [.7, 1, 1]), DEN * G.uniform(.7, 1.7, (nq, 1)), 'dau', face=np.c_[np.interp(cx, [16, 39], [-.6, .6]) + G.normal(0, .3, nq), np.sign(cy + G.normal(0, .8, nq)), G.normal(0, .25, nq)])


# ---------------------------------------------------------------- wings: every feather has a folded and an open place
WA, WB = A((12.5, 54.5)), A((-52.5, 18.5)); wd = (WB - WA) / np.linalg.norm(WB - WA); wn = A((-wd[1], wd[0])); wn = wn if wn[1] > 0 else -wn
def folded(a, b, lay_):
    a = np.where(a > 20, 20 + (a - 20) * .87, a); sink = 2.6 * (1 - ss(a, -1, 11)) + 1.5 * ss(-b, 3.5, 8.5) * (1 - ss(a, 34, 52)) + 1.9 * ss(b, 4.5, 8.5)
    x, z = WA[0] + wd[0] * a + wn[0] * b, WA[1] + wd[1] * a + wn[1] * b
    base = np.interp(a, [0, 10, 25, 42, 56, 70, 84, 95], [13.0, 17.6, 19.6, 18.0, 14.0, 9.8, 7.4, 6.3]) - np.maximum(b - 1, 0) ** 2 / 20 - np.maximum(-b - 4, 0) ** 2 / 26
    y = side_y(x, z, .7); y = 1.2 * np.logaddexp(y / 1.2, base / 1.2); return np.stack([x, y + lay_ - sink, z], -1)
ES, EC = A((.10, 1.0, 0.0)), A((-.87, 0, -.50)); EN = np.cross(EC, ES) * -1; EN /= np.linalg.norm(EN); EN = EN if EN[2] > 0 else -EN; SH = A((14.0, 13.0, 56.0))
def opened(sp, ch, lay_):
    cam_ = -.0016 * sp ** 2 + 4.2 * np.exp(-((ch - 6) / 14.0) ** 2) - .0042 * np.maximum(ch - 8, 0) ** 2; return SH + ES * sp[..., None] + EC * ch[..., None] + EN * (cam_ + lay_)[..., None]


wf = []       # folded root a,b, tip a,b, half width, layer | open root span,chord, angle from backwards, length, half width, layer | colour, pale edge
for i in range(9):
    k = i / 8; wf.append(((15, -5 - k * 2.2), (60 + 24 * k ** .8, -1.2 - 2.4 * k + 1.6 * k ** 3), 3.3, .10 + (8 - i) * .10, (44 + 17 * k, 3 - 3 * k), 12 + 62 * k ** 1.05, 57 + 9 * math.sin(k * 2.6), 4.5 - 1.2 * k, .1 + (8 - i) * .12, .80, .9))
for i in range(7):
    k = i / 6; wf.append(((16, -1 - k * 4), (52 + 7 * k, 4.6 - 5.0 * k), 3.7, 1.1 + (6 - i) * .12, (14 + 30 * k, 6 - 3 * k), 1 + 10 * k, 49 + 3 * k, 5.0, 1.2 + (6 - i) * .12, .88, 1.2))
for i in range(3):
    k = i / 2; wf.append(((14, 4 - k), (38 + 11 * k, 9.2 - 3.1 * k), 4.9, 2.0 + (2 - i) * .16, (3 + 6 * k, 7), -6 + 5 * k, 38 + 7 * k, 5.4, 2.1 + (2 - i) * .16, 1.0, 1.0))
for i in range(11):
    k = i / 10; wf.append(((5 + 4 * k, 8 - 14 * k), (25 + 5.5 * math.sin(k * 3.1), 9.0 - 15.6 * k), 2.9, 2.5 + (10 - i) * .07, (7 + 50 * k, 3 - 2 * k), 0 + 40 * k ** 2, 24 - 3 * k, 3.9, 2.6 + (10 - i) * .07, 1.0, 1.5))
for i in range(12):
    k = i / 11; wf.append(((2 + 3 * k, 8 - 13.5 * k), (16.5 + 4 * math.sin(k * 3.1), 9.4 - 15.6 * k), 2.6, 3.2 + (11 - i) * .05, (6 + 48 * k, 0 - k), 0 + 30 * k, 14.5, 3.4, 3.3 + (11 - i) * .05, 1.06, 1.3))
for i in range(210):
    k = R.random(); q = R.random() ** .8; L = R.uniform(4.6, 7.0); wf.append(((-2.5 + 11 * q - 1.5 * abs(k - .5), 8.6 - 14.2 * k), (-2.5 + 11 * q + L, 9.2 - 15.4 * k), 1.5 + .5 * q, 3.85 - .9 * (1 - q) - q * .25, (4 + 50 * k, -5 + 7 * q), R.uniform(-8, 22), L + 1.5, 2.3, 3.6 - q * .3, R.uniform(.92, 1.12), .8))
W_ = lambda j: A([f[j] for f in wf], float); nw = len(wf); rs, cs = 15, 7; s = np.linspace(0, 1, rs)[None, :, None]; c = np.linspace(-1, 1, cs)[None, None, :]
fr, ft, fh, fl_, orr, oa, ol, oh, oy, cb, pe = (W_(j) for j in range(11)); long_ = (ol > 30)[:, None, None]
wp = np.where(long_, np.interp(s, [0, .1, .3, .75, .9, .97, 1], [.22, .55, .95, 1, .80, .45, .06]), np.interp(s, [0, .2, .5, .75, .92, 1], [.35, .8, 1, .95, .62, .10])); rag = 1 + .05 * G.normal(0, 1, (nw, rs, cs)) * np.abs(c) * np.minimum(1, 4 * (1 - s) + .2)
def flat(r0, r1, hw, bow):
    d = r1 - r0; L = np.linalg.norm(d, axis=1)[:, None, None]; d = d / np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1); g = L * (s - .09 * np.abs(c) ** 1.6 * s ** 2); h = hw[:, None, None] * wp * rag * c + bow * L * s * (1 - s) * 4
    return r0[:, 0][:, None, None] + d[:, 0][:, None, None] * g + n[:, 0][:, None, None] * h, r0[:, 1][:, None, None] + d[:, 1][:, None, None] * g + n[:, 1][:, None, None] * h
camb = lambda hw: -.13 * hw[:, None, None] * c ** 2 + .10 * hw[:, None, None] * np.sin(c * 9 + 3) * 0
fa, fb_ = flat(fr, ft, fh, .018); VF = folded(fa, fb_, fl_[:, None, None] + camb(fh) * 1.4 + .25 * s)
ot = orr + np.stack([np.sin(np.radians(oa)), np.cos(np.radians(oa))], 1) * ol[:, None]; oa_, ob_ = flat(orr, ot, oh, -.03); VO = opened(oa_, ob_, oy[:, None, None] + camb(oh) * 1.6)
cw = NAU * cb[:, None, None, None] * (1 + G.normal(0, .06, nw))[:, None, None, None]; ed = np.clip(np.abs(c) ** 5 * .9 + s ** 14, 0, 1) * np.where(long_, ss(s, .1, .4), 1); inner = np.where(long_, 1 - .42 * ss(c * -1, -.2, .7), 1)
CW = np.broadcast_to(cw * inner[..., None], VF.shape) * (1 + (pe[:, None, None] * .30 * ed)[..., None] * A((1.0, .92, .78))); UVw = np.stack([np.broadcast_to(oh[:, None, None] * c, VF.shape[:3]), np.broadcast_to(ol[:, None, None] * s, VF.shape[:3])], -1); PHw = np.broadcast_to(G.random(nw)[:, None, None], VF.shape[:3])
WINGS = []
for nm, sg_ in (('canhL', 1), ('canhR', -1)):
    m_ = A((1, sg_, 1)); f = grid_faces(nw, rs, cs); f = f if sg_ > 0 else f[:, ::-1]; WINGS.append(mk(nm, VF * m_, f, CANH, nm, CW, UVw, PHw, keys_=dict(mo=VO * m_)))

# tail
nt_ = 12; i_ = np.arange(nt_); sd = np.where(i_ % 2 == 0, 1, -1); rk_ = (i_ // 2) / 5.0; Lt = 77 - 5.5 * rk_ + G.normal(0, .6, nt_); hwt = np.full(nt_, 4.3); s = np.linspace(0, 1, 18)[None, :, None]; c = np.linspace(-1, 1, 7)[None, None, :]
def tail_(ang, yo):
    a = np.radians(sd * (rk_ * ang + ang * .06))[:, None, None]; g = Lt[:, None, None] * (s - .05 * np.abs(c) ** 1.6 * s ** 2); h = hwt[:, None, None] * np.interp(s, [0, .1, .4, .8, .93, .985, 1], [.25, .5, .85, 1, .86, .5, .08]) * c * (1 + .035 * G.normal(0, 1, (nt_, 18, 7)) * np.abs(c))
    y = g * np.sin(a) + h * np.cos(a) + yo * (sd * rk_)[:, None, None]; x = -g * np.cos(a) + h * np.sin(a); z = -(rk_ * 1.9 + .12 * (i_ % 2))[:, None, None] - np.abs(y) * .16 - .10 * hwt[:, None, None] * c ** 2 - .0011 * g ** 2
    d = rad(10); return np.stack([-35 + x * math.cos(d) + z * -math.sin(d), y, 26.2 + x * math.sin(d) + z * math.cos(d)], -1)
VT, VT2 = tail_(4.5, 1.6), tail_(33, 2.5); wt = ss(s * Lt[:, None, None], 77 - 5.5 * rk_[:, None, None] - 11 + 3 * np.abs(c), 77 - 5.5 * rk_[:, None, None] - 7 + 3 * np.abs(c)) * ss(rk_, .15, .45)[:, None, None]
ct = np.broadcast_to(NAU * .62, VT.shape) * (1 + .45 * np.abs(c) ** 5)[..., None]; ct = lerp(ct, TRANG, np.broadcast_to(wt, VT.shape[:3])); uvt = np.stack([np.broadcast_to(hwt[:, None, None] * c, VT.shape[:3]), np.broadcast_to(Lt[:, None, None] * s, VT.shape[:3])], -1)
TAIL = mk('Duoi', VT, grid_faces(nt_, 18, 7)[:, ::-1], CANH, 'duoi', ct, uvt, np.broadcast_to(G.random(nt_)[:, None, None], VT.shape[:3]), keys_=dict(xoe=VT2))


# ---------------------------------------------------------------- beak, eyes, feet, fig
SUNG = plain('Sung', (.011, .010, .011), .34, coat=.12, bump=.25, bscale=900); CHANMAT = plain('Chan', (.030, .025, .023), .46, coat=.08, bump=.5, bscale=700)
def loft(name, X, Z, wy, up, dn, mat, bone, seg=20):
    f = np.linspace(0, 2 * math.pi, seg, endpoint=False); cy_, sy_ = np.cos(f), np.sin(f); V = np.stack([np.broadcast_to(X[:, None], (len(X), seg)), wy[:, None] * np.sign(cy_) * np.abs(cy_) ** .85, Z[:, None] + np.where(sy_ > 0, up[:, None] * np.abs(sy_) ** 1.15, -dn[:, None] * np.abs(sy_))], -1)
    F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(X) - 1) for i in range(seg)]; return mk(name, V + HD, A(F)[:, ::-1], mat, bone)
u = np.linspace(0, 1, 22); X = 38 + 16.0 * u; prf = (1 - u ** 2.2) ** .75
loft('MoTren', X, 80.0 - .2 * u - 1.7 * u ** 3, 3.1 * prf * (1 - .35 * u) + .10, 2.7 * prf * (1 - .15 * u) + .12, .35 * prf + .10, SUNG, 'dau')
loft('MoDuoi', 38 + 14.9 * u, 79.45 - .15 * u - .75 * u ** 3, 2.7 * prf * (1 - .3 * u) + .08, .25 * prf + .06, 1.75 * prf + .08, SUNG, 'ham')
br = [((37.5 + R.uniform(-1, 1), sgn * R.uniform(2.6, 3.6), 72.2 + R.uniform(-.8, 1.0)), sgn) for sgn in (1, -1) for _ in range(7)]
strands('Ria', [b[0] for b in br], [(b[0][0] + 3, b[0][1] + b[1] * .9, b[0][2] - .4) for b in br], [(b[0][0] + R.uniform(5, 7), b[0][1] + b[1] * 1.0, b[0][2] - 1.7) for b in br], np.full(len(br), .07), DEN, 'dau')

m, nt, t = nodes('Mat'); g_ = t('ShaderNodeAttribute', dict(attribute_name='vuv')); r_ = t('ShaderNodeSeparateXYZ', i0=g_.outputs['Vector']).outputs[0]
col = t.mix(t.ramp(r_, .46, .52), (.0015, .0012, .0012), t.mix(t.ramp(r_, .52, .98), (.052, .020, .009), (.010, .005, .003)))
b = t('ShaderNodeBsdfPrincipled', i0=col, Roughness=.03); b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = .01; t('ShaderNodeOutputMaterial', Surface=b.outputs[0]); MAT_ = m
VIEN = plain('Mi', (.016, .013, .013), .5)
for e, sg_ in zip(EYE, (1, -1)):
    out = Vector((.24, sg_, .08)).normalized(); q = out.to_track_quat('Z', 'Y').to_matrix(); f, h = np.meshgrid(np.linspace(0, 2 * math.pi, 41), np.linspace(0, math.pi, 25)); rr_ = 2.15
    V = np.stack([np.cos(f) * np.sin(h), np.sin(f) * np.sin(h), np.cos(h)], -1); rho = np.where(h < math.pi / 2, np.sin(h) / .92, 1.2); F = [(j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i) for j in range(24) for i in range(40)]
    mk('Mat', V.reshape(-1, 3) * rr_ @ A(q).T + e, A(F)[:, ::-1], MAT_, 'dau', None, np.stack([rho, rho], -1), np.zeros(rho.size))
    f, h = np.meshgrid(np.linspace(0, 2 * math.pi, 41), np.linspace(0, 2 * math.pi, 11)); rr2 = 1.98 + .27 * np.cos(h); V = np.stack([rr2 * np.cos(f), rr2 * np.sin(f) * .93, .92 + .27 * np.sin(h)], -1); F = [(j * 41 + i, j * 41 + i + 1, (j + 1) * 41 + i + 1, (j + 1) * 41 + i) for j in range(10) for i in range(40)]
    mk('Mi', V.reshape(-1, 3) @ A(q).T + e, A(F), VIEN, 'dau')

SI, nt, t = nodes('QuaSi'); o_ = t('ShaderNodeTexCoord').outputs['Object']; n1 = t('ShaderNodeTexNoise', Vector=o_, Scale=330.0, Detail=4.0).outputs[0]; v1 = t('ShaderNodeTexVoronoi', Vector=o_, Scale=1500.0).outputs[0]
col = t.mix(t.ramp(n1, .42, .62), (.42, .014, .008), (.62, .10, .020)); col = t.mix(t.ramp(v1, .32, .18), col, (.70, .42, .16)); b = t('ShaderNodeBsdfPrincipled', i0=col, Roughness=.22, Normal=t('ShaderNodeBump', Strength=.6, Distance=.0003, Height=t.math('ADD', n1, t.math('MULTIPLY', v1, .5))).outputs[0])
b.inputs['Subsurface Weight'].default_value = .35; b.inputs['Subsurface Radius'].default_value = (.003, .0008, .0004); t('ShaderNodeOutputMaterial', Surface=b.outputs[0])
f, h = np.meshgrid(np.linspace(0, 2 * math.pi, 33)[:-1], np.linspace(.02, math.pi - .02, 20)); V = np.stack([np.cos(f) * np.sin(h) * 3.3, np.sin(f) * np.sin(h) * 3.0, np.cos(h) * 3.1], -1); V *= (1 + .34 * fb(V[..., 0] * .28 + 3, V[..., 1] * .28, V[..., 2] * .28, 3, 9) - .25 * ss(V[..., 0], 1, 3))[..., None]
mk('Si', V.reshape(-1, 3) + A((54.3, .3, 78.0)) + HD, A([(j * 32 + i, j * 32 + (i + 1) % 32, (j + 1) * 32 + (i + 1) % 32, (j + 1) * 32 + i) for j in range(19) for i in range(32)]), SI, 'si')

FOOT = {}
for sg_ in (1, -1):
    ps, rr3 = [], []; add = lambda pts, ra: (ps.append([Vector(p) * MM for p in pts]), rr3.append(ra))
    k = 12; add([(4 - 15.0 * (i / k) ** 1.05, sg_ * (.6 - 1.4 * i / k), 1.6 + 20.5 * i / k) for i in range(k + 1)], [1.30, 1.05] + [.95 + (.10 if i % 2 else 0) for i in range(k - 2)] + [1.25])
    add([(-11, -sg_ * .8, 22), (-6, 0, 28), (0, 0, 34)], [1.3, 1.6, 2.4])
    for an, L in ((22 * sg_, 11.5), (2, 14.5), (-24, 11.0) if sg_ > 0 else (24, 11.0), (180 + 6 * sg_, 9.0)):
        c0, s0 = math.cos(rad(an)), math.sin(rad(an)); q = []; w = []
        for i in range(13): f = i / 12; bump_ = .13 * math.cos(f * math.pi * 6.5); q.append((4 + c0 * L * f, sg_ * .5 + s0 * L * f, 1.05 + 1.0 * (1 - f) ** 3 + .30 * math.sin(f * 9.5) * f)); w.append(1.0 - .25 * f + bump_)
        add(q, w); cl_ = [(L * 1 + 4.6 * i / 6, .95 + 1.35 * math.sin(i / 6 * 2.4) - 1.15 * (i / 6) ** 2) for i in range(7)]; add([(4 + c0 * a, sg_ * .5 + s0 * a, z) for a, z in cl_], [.62 * (1 - i / 6) + .05 for i in range(7)])
    o = tubes('ChanChim', list(zip(ps, rr3)), MM * .95, CHANMAT, 8); FOOT[sg_] = o


# ---------------------------------------------------------------- how it moves
def hop(t, a, d): return float(ss(np.float64(t), a, a + d))
DAU = [(.52, .10, -6, 0, 0), (.78, .075, 22, 4, 5), (1.12, .07, -14, 2, 0), (1.36, .06, 4, 14, 0), (1.46, .085, 6, -46, 0), (1.60, .05, 6, -34, 0), (1.66, .06, 6, -52, 0), (1.80, .12, 2, 5, 0), (2.10, .07, -26, 0, -4), (2.50, .08, 34, 2, 9), (2.98, .06, 12, 10, 3), (3.34, .075, 48, -2, 7), (3.80, .07, 20, 0, 0)]
def dau(t):
    p = A((0, 0, 0), float)
    for a, d, *q in DAU: p = p + (A(q, float) - p) * hop(t, a, d)
    return p
def nhay(t, a, up=.035, dn=.12): return hop(t, a, up) * (1 - hop(t, a + up, dn))
LAND = .50; OFF = Vector((-.47, -.13, .235)); YAW = 22.0


def pose(t, W0):
    k = max(0.0, 1 - t / LAND); air = 1 - hop(t, LAND - .03, .06); pit = -20 * hop(.5 - t, .20, .28) + 26 * air * (1 - hop(.5 - t, .22, .2)) + 7 * nhay(t, .53, .05, .16) - 5 * nhay(t, 1.44, .08, .32) + 2.5 * nhay(t, 2.36, .05, .2) - 2 * hop(t, 2.95, .1) + 3 * hop(t, 3.3, .1)
    yaw = YAW - 26 * k ** 1.2 + 6 * hop(t, 2.48, .12); p = Vector(W0) + OFF * k ** 1.55 + Vector((0, 0, .03 * k * (1 - k) - .0065 * nhay(t, LAND, .055, .15) + .0022 * nhay(t, .72, .06, .12) - .003 * nhay(t, 2.92, .05, .14) + .00025 * math.sin(t * 15)))
    if k > 0: p.z += .006 * math.sin(2 * math.pi * 11.5 * t + 2.2) * min(1, k * 4)
    C_ = Matrix.Translation(Vector((-4, 0, 30)) * MM); M = Matrix.Translation(p) @ Matrix.Rotation(rad(yaw), 4, 'Z') @ C_ @ Matrix.Rotation(rad(-pit), 4, 'Y') @ C_.inverted(); return M, air, pit


def animate(W0):
    FIX = Matrix.Translation(W0) @ Matrix.Rotation(rad(YAW), 4, 'Z'); pb = ARM.pose.bones
    for b in pb: b.rotation_mode = 'XYZ'
    keys_ = lambda b, f, e: (setattr(pb[b], 'rotation_euler', tuple(rad(x) for x in e)), pb[b].keyframe_insert('rotation_euler', frame=f))
    for o in (*FOOT.values(),): o.rotation_mode = 'QUATERNION'
    ARM.rotation_mode = 'QUATERNION'; ends = [w.data.shape_keys.key_blocks['mo'] for w in WINGS]; xo = TAIL.data.shape_keys.key_blocks['xoe']; n = int(SEC * FPS) + 2
    def setm(o, M, f): o.location, o.rotation_quaternion = M.to_translation(), M.to_quaternion(); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    for f in range(0, n):
        t = max(0.0, (f - 1) / FPS); M, air, pit = pose(t, W0); setm(ARM, M, f); yw, pt, ro = dau(t); pt += pit * .8 * air
        keys_('co', f, (ro * .3, pt * .35, yw * .4)); keys_('dau', f, (ro * .7, pt * .65, yw * .6))
        op = 1 - hop(t, .50, .15); fl_ = 2 * math.pi * 11.5 * t + .6; th = (16 + 56 * math.cos(fl_)) * op; tw = (-12 * math.sin(fl_) + 6) * op; sw = 12 * math.sin(fl_ + .4) * op; ru = 5 * nhay(t, .70, .04, .08)
        keys_('canhL', f, (th + ru, tw, sw)); keys_('canhR', f, (-th - ru, tw, -sw))
        for e in ends: e.value = op; e.keyframe_insert('value', frame=f)
        fk = nhay(t, 2.36) + .8 * nhay(t, 3.18) + .35 * nhay(t, .60, .05, .16); keys_('duoi', f, (0, -8 * air * 0 - 30 * air * (1 - hop(.5 - t, .3, .2)) + 17 * fk, 0)); xo.value = min(1, air * .9 + .30 * fk + .04); xo.keyframe_insert('value', frame=f)
        gp = 5.0 * (1 - hop(t, 1.64, .06)) + 13 * nhay(t, 1.46, .05, .16) + 9 * nhay(t, 1.62, .04, .07); keys_('ham', f, (0, gp, 0))
        q = hop(t, 1.50, .16); si = pb['si']; si.location = Vector((-13.5 * q, 0, .8 * q)) * MM; si.scale = (1 - .45 * q if t < 1.67 else .001,) * 3; si.keyframe_insert('location', frame=f); si.keyframe_insert('scale', frame=f)
        for sg_, o in FOOT.items():
            place = Matrix.Translation(Vector((0, sg_ * 8.5, 0)) * MM); hip = Matrix.Translation(Vector((-4, sg_ * 8.5, 27)) * MM)
            Mf = M @ hip @ Matrix.Rotation(rad(-34 * air), 4, 'Y') @ hip.inverted() @ place; Ms = FIX @ place @ Matrix.Rotation(rad(sg_ * 7), 4, 'Z')
            setm(o, Mf if t < LAND - .012 else Ms, f)


TOP = 7.45; YB, YF = -.74, -.96; BX = .10; ME = Vector((BX, -.805, TOP + .0002))


def rail():
    r_=.014; LEN = [.085, 1.5708 * r_, (YB - YF) - 2 * r_, 1.5708 * r_, .085]; S0 = sum(LEN); W_r = .75; nx, ns = 900, 420
    x, s = np.meshgrid(np.linspace(-W_r, W_r, nx + 1), np.linspace(0, S0, ns + 1)); a = np.cumsum([0] + LEN)
    q1, q3 = np.clip((s - a[1]) / LEN[1], 0, 1) * math.pi / 2, np.clip((s - a[3]) / LEN[3], 0, 1) * math.pi / 2
    y = np.where(s < a[1], YB, np.where(s < a[2], YB - r_ * (1 - np.cos(q1)), np.where(s < a[3], YB - r_ - (s - a[2]), np.where(s < a[4], YF + r_ * (1 - np.sin(q3)), YF))))
    z = np.where(s < a[1], TOP - .085 - r_ + s, np.where(s < a[2], TOP - r_ + r_ * np.sin(q1), np.where(s < a[3], TOP, np.where(s < a[4], TOP - r_ + r_ * np.cos(q3), TOP - r_ - (s - a[4])))))
    ny_ = np.where(s < a[1], 1, np.where(s < a[2], np.cos(q1), np.where(s < a[3], 0, np.where(s < a[4], -np.sin(q3), -1)))); nz_ = np.where((s > a[1]) & (s < a[4]), np.where(s < a[2], np.sin(q1), np.where(s < a[3], 1, np.cos(q3))), 0)
    def N_(f, o, sd): return fb(x * f, s * f, x * 0 + sd, o, sd) * 2
    h = .0013 * N_(14, 3, 21) + .0007 * N_(80, 3, 80) + .0016 * N_(6, 2, 6); pit = ss(N_(120, 2, 44), .62, .9); h -= .0007 * pit
    V = np.stack([x, y + ny_ * h, z + nz_ * h], -1).reshape(-1, 3); j, i = np.meshgrid(np.arange(ns), np.arange(nx), indexing='ij'); q = (j * (nx + 1) + i).ravel(); F = np.stack([q, q + nx + 1, q + nx + 2, q + 1], 1)
    con = pbr('painted_concrete_02', .55, (1.15, 1.08, .96), bump=.7, grime=.22, sat=.5, wet=.38, rough=(.0, .8)); reu = ss(N_(9, 3, 3) + .30 * (np.abs(s - a[2]) < .02) + .12 * (s < a[1]), .32, .95) * .6
    mt = stain(con, 'reu', (.045, .065, .018), .85, noise_=.5); mt = stain(mt, 'khe', (.030, .026, .020), .5, new=False)
    o = mesh('TayVin', V, F, mt, True); paintv(o, 'reu', reu.ravel()); paintv(o, 'khe', (pit * .8 + ss(N_(25, 3, 60), .2, .8) * .35).clip(0, 1).ravel()); return o, con


if SOLO:
    light('day', SUNNY, rot=130, elev=17, azim=214, sun=1.5, k=4200, sky=.55, fill=.42, fog=.004, soft=4, exposure=.18, falloff=9, g=.65)
    rail(); box('Phong', (8, .1, 5), (0, -4.2, TOP), plain('Phong', (.20, .21, .19), .9))
else:       # the balcony of si01, minutes earlier: the same low sun behind the lane, everything dripping
    light('day', SUNNY, rot=130, elev=17, azim=214, sun=7.0, k=3700, sky=.60, fill=.46, fog=.012, exposure=.20, falloff=9, g=.65); con = rail()[1]; H = random.Random(5)
    for x0, x1 in ((-2.4, -.75), (.75, 2.4)): box('GoXa', (x1 - x0, YB - YF, .17), ((x0 + x1) / 2, (YB + YF) / 2, TOP - .087), con, .012)
    def side(objs, x, y, rot):
        bpy.context.view_layer.update(); M_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rad(rot), 4, 'Z')
        for o in objs: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = None; c.matrix_world = M_ @ o.matrix_world
    kinds = []
    for a in (dict(floors=2, H0=2.9, w=3.9, seed=8, paint=(.62, .78, .74), tank=False), dict(floors=2, H0=3.2, H=2.9, w=4.1, seed=12, paint=(.95, .66, .52), tank=True), dict(floors=3, H0=3.1, w=4.0, seed=19, paint=(.72, .80, .84)), dict(floors=4, w=3.8, seed=15, paint=(1, .93, .80))):
        o0 = set(bpy.data.objects); tube_house(age=.22, number=False, **a); kinds.append([o for o in bpy.data.objects if o not in o0])
    for x, k in ((-8.4, 2), (-4.2, 1), (-.1, 0), (4.0, 1), (8.1, 0), (12.2, 3)): side(kinds[k], x, -4.1, 180)
    for y0 in (-17.5, -34, -52):
        for i in range(9): side(kinds[H.choice((0, 1, 2, 3) if y0 < -20 else (0, 1, 2))], -17 + i * 4.15 + H.uniform(-.2, .2), y0, H.choice((0, 180)))
    for k in kinds:
        for o in k: o.hide_render = True
    for i in range(7): model('island_tree_02', (-14 + i * 4.8 + H.uniform(-1, 1), H.uniform(-27, -23), 0), H.uniform(0, 360), H.uniform(1.3, 1.9))
    model('island_tree_02', (-3.2, -13.8, 0), 70, 1.35); model('island_tree_02', (2.6, -14.6, 0), 200, 1.5)
    for x, y, s in ((-1.55, -5.0, 1.0), (-1.1, -5.3, .7), (.95, -4.9, .8), (1.5, -5.2, 1.1)): model('potted_plant_01', (x, y, 6.35), H.uniform(0, 360), s)
    ground('Dat', -60, 60, -120, 0, 30, lambda x, y: 0, pbr('painted_concrete_02', 3, (.5, .5, .48), wet=.7, puddle=.4))
    model('fern_02', (-.40, -.99, 7.38), 200, .42); model('potted_plant_01', (.52, -.40, 6.90), 150, 1.0)
    # beads on the rail, drops that swell under its edge and let go, a few late ones from the roof above
    wdr = plain('NuocMua', (1, 1, 1), .02, transmission=1.0, ior=1.33, smudge=0)
    for i in range(150): x = H.uniform(-.45, .45); y = H.uniform(YF + .02, YB - .012); q = H.uniform(.0010, .0034); o = ico('Giot', q, 2, .1, i, wdr, (1, 1, .55)); o.location = (x, y, TOP + .0010); o.visible_shadow = False
    for i in range(20):
        o = ico('Roi', H.uniform(.0016, .0026), 2, 0, 0, wdr, (1, 1, 1.35)); o.visible_shadow = False; x, y, t0, per, z0 = H.uniform(-.45, .45), H.choice((-1.35, -1.7, -2.3)) + H.uniform(-.1, .1), H.uniform(-1.4, 0), H.uniform(1.1, 1.9), 9.9
        for f in range(int(SEC * 30) + 2): q = (f / 30 - t0) % per; o.location = (x, y, z0 - 4.9 * q * q); o.keyframe_insert('location', frame=1 + f * 2)
animate(ME)
if SOLO: lamp('AREA', (BX - 1.05, -2.0, TOP + .75), (BX, -.8, TOP + .06), 8, 4600, .7, .5, volume=0, name='Vien')
lamp('AREA', (BX + 1.3, .5, TOP + .85), (BX, -.8, TOP + .06), 7, 5600, 1.2, .9, volume=0, name='Chinh')
lamp('AREA', (BX - .9, 1.0, TOP + .3), (BX, -.8, TOP + .06), 4.5, 6000, 1.2, 1.0, volume=0, name='Phu')
if not SOLO: lamp('AREA', (-.3, 1.1, TOP - .55), (-.05, -.74, TOP - .10), 9, 5600, 1.6, .7, volume=0, name='Lan', spec=.4)
EYE_ = (BX - .16, .97, TOP + .13)
ZO = float(os.environ.get('ZO', 0))
shot('push', ZO or 108, 11 if ZO else 4.5, EYE_, (BX - .01, -.80, TOP + .058) if ZO else (BX - .022, -.80, TOP + .076), .03, SEC, (BX, -.795, TOP + .06), ease=.05)
if not SOLO: haze(60, 9, (.95, .80, .60), EYE_[2])
if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')
done(OUT, 1024, 1024)
