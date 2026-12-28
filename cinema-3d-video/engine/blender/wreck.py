"""Things that really come apart: every brick, clod and leaf on its own path. Plain numpy, one mesh and one point cache per group,
so 5,000 pieces cost the renderer no more than one object.
  turn = topple(T0, T1, 76)                      degrees fallen at second t: creeps, tips, speeds up, hits, rocks out
  R = fly(centres, turn=turn, pivot=…, rel=…)    rest pose → (positions, quaternions) at 60 samples a second
  cached('Gach', centres, sizes, R, …)           the moving mesh
  a, b = tear(roots_object, ring)                one strand object → the part that goes with the tree, the part that stays in the ground"""
import math, os, struct
import numpy as np
import bpy
from mathutils import Vector

CUBE = (np.array([(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)], 'f'), [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
_g = (1 + 5 ** .5) / 2
LUMP = (np.array([(-1, _g, 0), (1, _g, 0), (-1, -_g, 0), (1, -_g, 0), (0, -1, _g), (0, 1, _g), (0, -1, -_g), (0, 1, -_g), (_g, 0, -1), (_g, 0, 1), (-_g, 0, -1), (-_g, 0, 1)], 'f') / 3.8,
        [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
LEAF = (np.array([(-.5, 0, 0), (0, -.24, .06), (.5, 0, 0), (0, .24, .06)], 'f'), [(0, 1, 2), (0, 2, 3)])


def topple(t0, t1, end=76.0, creep=5.0, tau=.80, rock=2.6):
    """An inverted pendulum let go by its roots: angle in degrees. Leans by creep first, then runs away until it hits at t1."""
    dt = 1 / 480; a, w = math.radians(creep), math.radians(creep) / tau; k = 1 / tau ** 2; A = [a]
    while a < math.radians(end) and len(A) < 9600: w += k * math.sin(a) * dt; a += w * dt; A.append(a)
    A = np.degrees(np.array(A)); T = t1 - (len(A) - 1 - np.arange(len(A))) * dt; s = T[0]

    def at(t):
        if t >= t1: q = t - t1; return end - rock * math.exp(-q * 3.0) * math.sin(q * 11)
        if t >= s and s > t0: return float(np.interp(t, T, A))
        if s <= t0: return float(np.interp(t, T, A)) * _smooth((t - t0) / .8) if t > t0 else 0.0
        return creep * _smooth((t - t0) / (s - t0)) if t > t0 else 0.0
    return at


def _smooth(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def _mul(a, b):
    w, x, y, z = a.T; W, X, Y, Z = b.T
    return np.stack((w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W), 1)


def _mat(q):
    w, x, y, z = q.T
    return np.stack((np.stack((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)), 1), np.stack((2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)), 1), np.stack((2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)), 1)), 1)


def _flat(q, rnd):
    """The nearest way for a block to lie on one of its faces, a little askew."""
    R = _mat(q); k = np.abs(R[:, 2, :] * np.array((1.0, 1.25, 1.6))).argmax(1); i = np.arange(len(q)); a = R[i, :, k]; s = np.sign(a[:, 2]); s[s == 0] = 1
    b = np.zeros_like(a); b[:, 2] = s; b[:, :2] = rnd.normal(0, .16, (len(q), 2)); b /= np.linalg.norm(b, axis=1)[:, None]
    h = np.concatenate(((1 + (a * b).sum(1))[:, None], np.cross(a, b)), 1); h /= np.maximum(np.linalg.norm(h, axis=1), 1e-6)[:, None]
    return _mul(h, q)


def fly(c, sec, turn=None, pivot=(0, 0, 0), rel=None, still=None, vel=None, group=None, ground=None, seed=1, fps=60, sub=4, kick=.45, spin=1.8, half=.04, grav=9.81, drag=0.0, wind=(0, 0, 0), bounce=.22, heap=.0018, own=.16):
    """c (n, 3) rest centres. A piece turns with turn(t) degrees about +Y through pivot (falling to +x), or stands (still) until second rel, then flies.
    group: pieces with one number leave as a clump; vel (n, 3): extra push when let go; heap: m³ each adds to the pile it lands on."""
    c = np.asarray(c, float); n = len(c); rnd = np.random.default_rng(seed); pv = np.asarray(pivot, float); rel = np.full(n, 1e9) if rel is None else np.asarray(rel, float); still = np.zeros(n, bool) if still is None else np.asarray(still, bool)
    group = np.arange(n) if group is None else np.asarray(group); G = int(group.max()) + 1; turn = turn or (lambda t: 0.0); gz = ground or (lambda x, y: 0.0); vel = np.zeros((n, 3)) if vel is None else np.asarray(vel, float)
    gv = rnd.normal(0, kick, (G, 3)) * (1, 1.25, .6); gw = rnd.normal(0, spin, (G, 3)); v = np.zeros((n, 3)); w = np.zeros((n, 3)); p = c.copy(); q = np.zeros((n, 4)); q[:, 0] = 1
    st = np.zeros(n, int); hits = np.zeros(n, int); q0, q1, ts = q.copy(), q.copy(), np.zeros(n); lo = c[:, :2].min(0) - 9; N = 200; cell = .15; pile = np.zeros((N, N)); dt = 1 / (fps * sub); K = int(round(sec * fps)) + 2; P, Q = np.zeros((K, n, 3), 'f'), np.zeros((K, n, 4), 'f'); wind = np.asarray(wind, float)
    for s in range(K * sub):
        t = s * dt
        if s % sub == 0: P[s // sub], Q[s // sub] = p, q
        a = math.radians(turn(t)); da = (math.radians(turn(t + dt)) - a) / dt; r = c - pv; ca, sa = math.cos(a), math.sin(a); on = st == 0; go = on & ~still
        p[go] = pv + np.stack((r[go, 0] * ca + r[go, 2] * sa, r[go, 1], -r[go, 0] * sa + r[go, 2] * ca), 1); q[go] = (math.cos(a / 2), 0, math.sin(a / 2), 0)
        new = on & (t >= rel)
        if new.any():
            d = p[new] - pv; m = (~still[new])[:, None]; v[new] = np.stack((da * d[:, 2], 0 * d[:, 0], -da * d[:, 0]), 1) * m + gv[group[new]] + rnd.normal(0, own, (new.sum(), 3)) + vel[new]
            w[new] = np.array((0, da, 0)) * m + gw[group[new]] + rnd.normal(0, spin * .35, (new.sum(), 3)); st[new] = 1
        f = st == 1
        if f.any():
            v[f] += ((0, 0, -grav) - drag * (v[f] - wind)) * dt; p[f] += v[f] * dt; h = w[f] * dt / 2; dq = np.concatenate((np.ones((len(h), 1)), h), 1); x = _mul(dq, q[f]); q[f] = x / np.linalg.norm(x, axis=1)[:, None]
            i = np.where(f)[0]; ij = np.clip(((p[i, :2] - lo) / cell).astype(int), 0, N - 1); g_ = np.array([gz(a_, b_) for a_, b_ in p[i, :2]]) + pile[ij[:, 0], ij[:, 1]]; low = p[i, 2] < g_ + half * 1.5; hit = i[low & (v[i, 2] < 0)]
            if len(hit):
                gh = g_[low & (v[i, 2] < 0)]; soft = (np.abs(v[hit, 2]) < 1.1) | (hits[hit] > 2) | (drag > 0); b_ = hit[~soft]; e_ = hit[soft]; hits[hit] += 1; p[hit, 2] = np.maximum(p[hit, 2], np.minimum(gh + half * 1.2, p[hit, 2] + .10))
                v[b_, 2] *= -bounce * rnd.uniform(.5, 1.5, len(b_)); v[b_, :2] = v[b_, :2] * .5 + rnd.normal(0, .35, (len(b_), 2)); w[b_] = w[b_] * .5 + rnd.normal(0, 4.5, (len(b_), 3))
                for k in e_:                                                 # comes to rest where the pile is no steeper than ~40 degrees: rubble makes cones, never towers
                    a_, b2 = (int(min(N - 2, max(1, x))) for x in (p[k, :2] - lo) / cell); a0, b0 = a_, b2
                    for _ in range(60):
                        nb = pile[a_ - 1:a_ + 2, b2 - 1:b2 + 2]; m_ = int(nb.argmin())
                        if pile[a_, b2] - nb.flat[m_] < cell * .55: break
                        a_, b2 = min(N - 2, max(1, a_ + m_ // 3 - 1)), min(N - 2, max(1, b2 + m_ % 3 - 1))
                    st[k] = 2; ts[k] = t; q0[k] = q[k]; q1[k] = _flat(q[k][None], rnd)[0]; go_ = np.array((a_ - a0, b2 - b0)) * cell; v[k, :2] = v[k, :2] * .4 + go_ * 9
                    v[k, 2] = gz(p[k, 0] + go_[0], p[k, 1] + go_[1]) + pile[a_, b2] + half; pile[a_, b2] += heap / cell ** 2
        z = st == 2
        if z.any():                                                          # lies down over a quarter of a second, slides to a stop
            u = np.clip((t - ts[z]) / .22, 0, 1); u = (u * u * (3 - 2 * u))[:, None]; s_ = np.sign((q0[z] * q1[z]).sum(1))[:, None]; x = q0[z] * (1 - u) + q1[z] * s_ * u; q[z] = x / np.linalg.norm(x, axis=1)[:, None]
            v[z, :2] *= 1 - 9 * dt; p[z, :2] += v[z, :2] * dt; p[z, 2] += (v[z, 2] - p[z, 2]) * min(1, 16 * dt)
    return P, Q


def cached(name, c, size, run, out, shape=CUBE, mats=(), faces=None, rough=0.0, first=0.0, seed=1, fps=60, smooth=False, gone=None):
    """One mesh that plays run = fly(…). size (n, 3); faces(i, k) → material slot of face k of piece i; first: seconds before which nothing moves; rough: jitter of the corners;
    gone (n,): hide the piece until that second (clods still in the ground)."""
    P, Q = run; T, F = shape; n, m = len(c), len(T); size = np.asarray(size, 'f'); rnd = np.random.default_rng(seed); k0 = max(0, int(first * fps) - 1); K = len(P)
    L = T[None] * size[:, None, :] * (1 + rnd.normal(0, rough, (n, m, 3)) if rough else 1); V = (np.asarray(c, 'f')[:, None, :] + L).reshape(-1, 3)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(i * m + j for j in f) for i in range(n) for f in F]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for x in mats: me.materials.append(x)
    if faces: me.polygons.foreach_set('material_index', [faces(i, k) for i in range(n) for k in range(len(F))])
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    n0 = np.empty(len(me.polygons) * 3, 'f'); me.polygons.foreach_get('normal', n0); me.attributes.new('rest_n', 'FLOAT_VECTOR', 'FACE').data.foreach_set('vector', n0)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'wb') as f:
        f.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, n * m, 0.0, 1.0, K - k0))
        for k in range(k0, K):
            X = np.einsum('nij,nmj->nmi', _mat(Q[k].astype('f')).astype('f'), L) + P[k][:, None, :]
            if gone is not None: X[(k / fps) < gone] = (0, 0, -60)
            f.write(X.astype('<f4').tobytes())
    d = o.modifiers.new('Cache', 'MESH_CACHE'); d.cache_format = 'PC2'; d.filepath = os.path.abspath(out); d.interpolation = 'LINEAR'; d.frame_start = 1 + k0; d.time_mode = 'FRAME'; d.play_mode = 'SCENE'
    return o


def stick(mat, o):
    """The same material, painted on the pieces instead of on the place where they are: world and object coordinates → where each point was at rest."""
    m = mat.copy(); nt = m.node_tree; co = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0)
    g = nt.nodes.new('ShaderNodeTexCoord'); a = nt.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; nt.links.new(g.outputs['Generated'], a.inputs[0]); a.inputs[1].default_value = [float(x) for x in hi - lo]; a.inputs[2].default_value = [float(x) for x in lo]
    for l in list(nt.links):
        if (l.from_node.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Position') or (l.from_node.type == 'TEX_COORD' and l.from_node != g and l.from_socket.name == 'Object'): s = l.to_socket; nt.links.remove(l); nt.links.new(a.outputs[0], s)
        elif l.from_node.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Normal' and l.to_node.type == 'SEPXYZ' and 'rest_n' in o.data.attributes:                      # moss stays where it grew, it does not flash up while a brick tumbles
            s = l.to_socket; q = nt.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'rest_n'; nt.links.remove(l); nt.links.new(q.outputs['Vector'], s)
    return m


def ride(mat):
    """The same material for something that turns as a whole (parented, modelled where it stands at rest): noises, moss and rain streaks travel with it."""
    m = mat.copy(); nt = m.node_tree; own = nt.nodes.new('ShaderNodeTexCoord')          # its Object and Normal outputs turn with the object (a Vector Transform node gives zeros here)
    for s, f in [(l.to_socket, l.from_socket.name) for l in nt.links if l.from_node.type == 'NEW_GEOMETRY' and (l.from_socket.name == 'Position' or (l.from_socket.name == 'Normal' and l.to_node.type == 'SEPXYZ'))]:
        nt.links.new(own.outputs['Object' if f == 'Position' else 'Normal'], s)
    return m


def plate(c, r, ground, soil, bark, seed=1, n=120, lip=.05):
    """What an uprooted tree lifts out of the ground: a lens of soil with torn rootlets under it. c centre, r radii; the top stays lip below ground(x, y), so nothing shows while the tree stands.
    Returns [soil, rootlets]."""
    import bmesh, random
    from mathutils import Vector, noise
    from cine import tubes
    rr = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); low = []
    for v in bm.verts:
        p = v.co.copy(); k = 1 + .17 * noise.noise(p * 2.1 + Vector((seed, 0, 0))) + .11 * noise.noise(p * 5.3) + .06 * noise.noise(p * 13) + .035 * noise.noise(p * 29); q = Vector([c[i] + r[i] * p[i] * k for i in range(3)])
        if p.z < 0: q.z -= .16 * r[2] * max(0, noise.noise(p * 7 + Vector((0, seed, 0)))) * 4
        if p.z < -.12 and rr.random() < .02: low.append((q.copy(), Vector([p[i] / r[i] for i in range(3)]).normalized()))
        q.z = min(q.z, ground(q.x, q.y) - lip); v.co = q
    me = bpy.data.meshes.new('BauDat'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(soil); o = bpy.data.objects.new('BauDat', me); bpy.context.scene.collection.objects.link(o)
    rr.shuffle(low); L = []
    for p, d in low[:n]:
        ln = rr.uniform(.25, 1.0) * (1.5 if rr.random() < .15 else 1); r0 = rr.choice((.006, .009, .013, .02, .034)); d = (d + Vector((rr.gauss(0, .5), rr.gauss(0, .5), rr.gauss(-.25, .4)))).normalized(); p = p - d * .12; A, R = [], []
        for i in range(9): A.append(p.copy()); R.append(r0 * (1 - .8 * i / 8)); d = (d + Vector((rr.gauss(0, .28), rr.gauss(0, .28), rr.gauss(-.06, .28)))).normalized(); p = p + d * ln / 8
        L.append((A, R))
    return [o, tubes('ReCon', L, 1.0, bark, 4)]


def tear(o, ring, seed=1, name=None):
    """Split every strand of a roots() object where ring(point) first turns true on its way down. Returns (moving part, part left in the ground); each end tapers to a torn tip."""
    rnd = np.random.default_rng(seed); A, B = [], []
    for s in o.data.splines:
        n = len(s.points); co = np.empty(n * 4, 'f'); s.points.foreach_get('co', co); co = co.reshape(-1, 4)[:, :3]; r = np.empty(n, 'f'); s.points.foreach_get('radius', r); i = next((k for k in range(n) if ring(co[k])), n); i = min(n, i + int(rnd.integers(0, 7)))
        for L, a, b, end in ((A, 0, i, -1), (B, i, n, 0)):
            if b - a < 5: continue
            q = r[a:b].copy(); m = min(6, b - a - 1)
            if i < n: w = np.linspace(.12, 1, m) ** .7; q[:m] = q[:m] * w if end == 0 else q[:m]; q[-m:] = q[-m:] * w[::-1] if end == -1 else q[-m:]
            L.append((co[a:b], q))
    out = []
    for k, L in enumerate((A, B)):
        d = o.data.copy(); d.splines.clear()
        for pts, rad in L: s = d.splines.new('NURBS'); s.points.add(len(pts) - 1); s.points.foreach_set('co', np.concatenate((pts, np.ones((len(pts), 1), 'f')), 1).ravel()); s.points.foreach_set('radius', rad); s.order_u = 4; s.use_endpoint_u = True; s.use_smooth = True
        x = bpy.data.objects.new((name or o.name) + ('Theo', 'O_lai')[k], d); bpy.context.scene.collection.objects.link(x); out.append(x)
    bpy.data.objects.remove(o); print('TORN', out[0].name, len(A), len(B)); return out
