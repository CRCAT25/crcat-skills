"""sieu01: hai mươi năm sau, chó hoang nằm rình một con gà trống trong siêu thị sập trần. SIEU=ga: chỉ xem con gà."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(24); R = random.Random(11); G = np.random.default_rng(5); A = np.array; rad = math.radians; GA = os.environ.get('SIEU') == 'ga'
PT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/paint/')
S(bpy.context.scene.eevee, 'shadow_pool_size', '1024')
if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')
Z, ZS, X0, X1, Y0, Y1 = 2.75, 3.10, -4.4, 4.4, -1.6, 13.0; BX, BY = -.17, 4.35
EL, AZ = 50, -13; sd = A((math.sin(rad(AZ)) * math.cos(rad(EL)), math.cos(rad(AZ)) * math.cos(rad(EL)), math.sin(rad(EL)))); sh = sd[:2] / sd[2] * ZS
PX, PY = (-1.6, .80), (3.55, 8.9); HX, HY = [p + sh[0] for p in PX], [p + sh[1] for p in PY]      # sunlit floor -> hole in the roof


class C4(T):
    def put(s, n, key, v):
        sock = n.inputs[key] if not isinstance(key, str) or key in n.inputs else n.inputs[int(key.strip(' i'))]
        T.put(s, n, key, (*v, 1.0) if isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA' else v)


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, C4(nt)


def pic(name, path, rough=.55, dust=.55, k=1.0, trans=0.0):
    """Painted picture on UV, with dust lying on whatever faces up."""
    m, nt, t = nodes(name); im = bpy.data.images.load(path, check_existing=True); tx = t('ShaderNodeTexImage', dict(image=im), Vector=t('ShaderNodeUVMap').outputs[0]); ge = t('ShaderNodeNewGeometry')
    n = t('ShaderNodeTexNoise', Vector=ge.outputs['Position'], Scale=34.0, Detail=4.0, Roughness=.65).outputs[0]; up = t('ShaderNodeSeparateXYZ', i0=ge.outputs['Normal']).outputs[2]
    d = t.math('MULTIPLY', t.ramp(t.math('ADD', t.math('MULTIPLY', up, .55), t.math('MULTIPLY', n, .9)), .38, .92), dust); col = t.mix(1.0, tx.outputs[0], (k, k, k), 'MULTIPLY'); col = t.mix(d, col, (.20, .165, .115))
    b = t('ShaderNodeBsdfPrincipled', i0=col, Roughness=t.math('ADD', rough, t.math('MULTIPLY', d, .4)), Normal=t('ShaderNodeBump', Strength=.35, Distance=.003, Height=n).outputs[0]); out = b
    if trans: out = t('ShaderNodeMixShader', i0=trans, i1=b.outputs[0], i2=t('ShaderNodeBsdfTranslucent', Color=col).outputs[0])
    t('ShaderNodeOutputMaterial', Surface=out.outputs[0]); return m


# ---------------------------------------------------------------- the rooster: metres, beak +x, up +z, feet on 0,0,0
def grid_faces(N, r, c, off=0):
    j, i = np.meshgrid(np.arange(r - 1), np.arange(c - 1), indexing='ij'); q = (j * c + i).ravel(); f = np.stack([q, q + 1, q + c + 1, q + c], 1); return (f[None] + (np.arange(N) * r * c)[:, None, None]).reshape(-1, 4) + off


def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def hide(name, k, rough=.5, trans=.0, spec=.4, sheen=0.0):
    m, nt, t = nodes(name); at = t('ShaderNodeAttribute', dict(attribute_name='mau')).outputs['Color']; n = t('ShaderNodeTexNoise', Vector=t('ShaderNodeTexCoord').outputs['Object'], Scale=k, Detail=3.0).outputs[0]
    f = t.math('ADD', .62, t.math('MULTIPLY', n, .76)); col = t.mix(1.0, at, t('ShaderNodeCombineColor', Red=f, Green=f, Blue=f).outputs[0], 'MULTIPLY'); b = t('ShaderNodeBsdfPrincipled', i0=col, Roughness=rough); b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Sheen Weight'].default_value = sheen; out = b
    if trans: out = t('ShaderNodeMixShader', i0=trans, i1=b.outputs[0], i2=t('ShaderNodeBsdfTranslucent', Color=t.mix(1.0, at, (1.5, 1.4, 1.3), 'MULTIPLY')).outputs[0])
    t('ShaderNodeOutputMaterial', Surface=out.outputs[0]); return m


MV = [hide('GaLong', 260, .42, .30, .45, .1), hide('GaDa', 420, .5, .28, .4), hide('GaSung', 300, .45, 0, .45)]          # feathers, red skin, horn and legs


class Bag:
    def __init__(s): s.V, s.F, s.C, s.M, s.n = [], [], [], [], 0
    def add(s, V, F, C, m):
        V = np.asarray(V, float).reshape(-1, 3); s.V.append(V); s.F.append(np.asarray(F) + s.n); s.C.append(np.broadcast_to(np.asarray(C, float), V.shape) if np.ndim(C) == 1 else np.asarray(C, float).reshape(-1, 3)); s.M.append(np.full(len(F), m)); s.n += len(V)
    def build(s, name):
        V, F, C, M = (np.concatenate(q) for q in (s.V, s.F, s.C, s.M)); me = bpy.data.meshes.new(name); nf = len(F); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(nf * 4); me.loops.foreach_set('vertex_index', F.astype('i').ravel())
        me.polygons.add(nf); me.polygons.foreach_set('loop_start', np.arange(0, nf * 4, 4, 'i')); [me.materials.append(m) for m in MV]; me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(nf, True)); me.polygons.foreach_set('material_index', M.astype('i'))
        at = me.attributes.new('mau', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[np.clip(C, 0, 4), np.ones(len(V))].astype('f').ravel()); return put(me, name)


def blades(bag, C, S_, N, w, col, m=0, rib=.24):
    """Feathers: centre lines C (n, r, 3), side and up vectors, half widths (n, r), colour (n, r, 3) or one colour."""
    n, r = C.shape[:2]; w = w[..., None]; V = np.stack([C - S_ * w, C + N * w * rib, C + S_ * w], 2); col = np.broadcast_to(np.asarray(col, float), C.shape)[:, :, None] * A((1.08, .62, 1.08))[None, None, :, None]; bag.add(V, grid_faces(n, r, 3), col.reshape(-1, 3), m)


def egg(bag, c, r, col, m, rot=0.0, n=14):
    a, b = np.linspace(0, math.pi, n), np.linspace(0, 2 * math.pi, n + 4); P = np.stack([np.cos(a)[:, None] * np.ones(n + 4), np.sin(a)[:, None] * np.cos(b), np.sin(a)[:, None] * np.sin(b)], -1) * A(r); q = rad(rot); x, z = P[..., 0] * math.cos(q) + P[..., 2] * math.sin(q), -P[..., 0] * math.sin(q) + P[..., 2] * math.cos(q)
    bag.add(np.stack([x, P[..., 1], z], -1) + A(c), grid_faces(1, n, n + 4), col, m)


U_ = A([-.150, -.125, -.085, -.035, .020, .070, .105, .128]); UP, DN, WY, CZ = A([.010, .030, .045, .052, .054, .050, .036, .010]), A([.010, .034, .054, .070, .076, .066, .042, .010]), A([.008, .030, .048, .060, .064, .056, .036, .008]), A([.040, .030, .014, .002, .000, .008, .018, .024])
fine = np.linspace(-.19, .14, 331); ker = np.hanning(25); ker /= ker.sum(); smooth_ = lambda q: np.convolve(np.pad(np.interp(fine, U_, q), 12, 'edge'), ker, 'valid'); UPs, DNs, WYs, CZs = (smooth_(q) for q in (UP, DN, WY, CZ)); at_ = lambda u, q: np.interp(u, fine, q)
def bs(u, f): c = np.cos(f); a = np.where(c > 0, at_(u, UPs), at_(u, DNs)); return np.stack([u, at_(u, WYs) * np.sin(f), at_(u, CZs) + a * c], -1)
def bn_(u, f): n = unit(np.cross(bs(u, f + .02) - bs(u, f - .02), bs(u + .002, f) - bs(u - .002, f))); o_ = bs(u, f) - np.stack([np.zeros_like(u), np.zeros_like(u), at_(u, CZs)], -1); o_[..., 0] = 0; return n * np.sign((n * o_).sum(-1, keepdims=True) + 1e-9)


BLK, MAR, GLD, ORG, CIN = A((.008, .013, .010)), A((.150, .020, .009)), A((.56, .235, .035)), A((.47, .125, .016)), A((.200, .075, .022))
body = Bag(); f_ = np.linspace(-math.pi, math.pi, 29); u_ = np.linspace(-.150, .128, 40); UU, FF = np.meshgrid(u_, f_, indexing='ij'); body.add(bs(UU, FF), grid_faces(1, 40, 29), BLK, 0)
rt = np.linspace(0, 1, 6); shp = lambda kind: np.interp(rt, [0, .2, .5, .8, 1], [.35, .85, 1, .82, .15] if kind == 'r' else [.5, .9, 1, .6, .03])
n = 2900; u0 = G.uniform(-.140, .126, n); f0 = G.uniform(-math.pi, math.pi, n); L = np.interp(u0, [-.14, 0, .126], [.044, .036, .026]) * G.uniform(.85, 1.2, n); u = u0[:, None] - L[:, None] * rt * .95; f = f0[:, None] + G.normal(0, .10, n)[:, None] * rt
N = bn_(u, f); C = bs(u, f) + N * (.0012 + .0075 * rt + G.uniform(0, .002, n)[:, None])[..., None]; T_ = unit(np.gradient(C, axis=1)); top_ = np.cos(f0); col = np.where((top_ > .25)[:, None], MAR, BLK) * G.uniform(.7, 1.35, (n, 1)); blades(body, C, unit(np.cross(N, T_)), N, L[:, None] * .24 * shp('r'), col[:, None])
# folded wings: shoulder, dark bar, brown secondaries, black tips
def yw(u, z, s, lay): f = np.arccos(np.clip((z - at_(u, CZs)) / np.where(z > at_(u, CZs), at_(u, UPs), at_(u, DNs)), -1, 1)); return s * (np.maximum(at_(u, WYs) * np.sin(f), .060 - 7 * (z - .004) ** 2 - .95 * np.maximum(0, -u - .04) ** 1.5 - 9 * np.maximum(0, u - .06) ** 2) + .004 + lay)
def wing(roots, L, W, ang, col, lay, kind='r'):
    ro = A(roots, float); n = len(ro); L, W, ang, lay = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (L, W, ang, lay)); a = rad(1) * ang[:, None]; uu = ro[:, :1] - L[:, None] * rt * np.cos(a); zz = ro[:, 1:] - L[:, None] * rt * np.sin(a) + .10 * L[:, None] * rt ** 2 * .5
    for s in (-1, 1): C = np.stack([uu, yw(uu, zz, s, lay[:, None] + .003 * rt), zz], -1); N = np.zeros_like(C); N[..., 1] = s; N[..., 2] = .25; N = unit(N); blades(body, C, unit(np.cross(N, unit(np.gradient(C, axis=1)))), N, W[:, None] * shp(kind), np.broadcast_to(np.asarray(col, float), (n, 3))[:, None] * G.uniform(.75, 1.25, (n, 1, 1)))
k = np.linspace(0, 1, 8); wing(np.c_[.010 - .03 * k, -.040 + .012 * k], .118 - .02 * k, .0085, 7 - 3 * k, BLK, .0002 * np.arange(8)); k = np.linspace(0, 1, 11); wing(np.c_[.016 - .022 * k, -.034 + .066 * k], .100 - .012 * k, .0092, 8 - 7 * k, CIN, .0024 + .0003 * np.arange(11))
k = np.linspace(0, 1, 15); wing(np.c_[.040 - .030 * k, -.034 + .076 * k], .034, .0085, 10, (.010, .020, .024), .0052); wing(np.c_[.056 - .030 * k, -.030 + .076 * k], .032, .0085, 10, (.010, .020, .024), .0062); m_ = 110; a_, r_ = G.uniform(0, 6.283, m_), np.sqrt(G.random(m_)); wing(np.c_[.050 + .046 * r_ * np.cos(a_) + .012 * r_ * np.sin(a_), .016 + .029 * r_ * np.sin(a_)], G.uniform(.022, .034, m_), .0072, G.uniform(8, 17, m_), A((.17, .024, .010))[None] * G.uniform(.6, 1.3, (m_, 1)), .0072)
# saddle: long gold blades down over the wing tips
n = 340; u0 = G.uniform(-.115, -.010, n); f0 = G.uniform(-1.35, 1.35, n); L = G.uniform(.062, .105, n); u = u0[:, None] - L[:, None] * rt * .74; f = f0[:, None] * (1 + .42 * rt); N = bn_(u, f); C = bs(u, f) + N * (.003 + .010 * rt + G.uniform(0, .004, n)[:, None])[..., None]; C[..., 2] -= .022 * rt ** 2
blades(body, C, unit(np.cross(N, unit(np.gradient(C, axis=1)))), N, np.full((n, 1), .0040) * shp('p'), (ORG + (GLD - ORG) * rt[:, None])[None] * G.uniform(.7, 1.25, (n, 1, 1)))
# tail: fan, sickles, coverts
def arc(root, th0, th1, L, r=14, e=1.3): t_ = np.linspace(0, 1, r); th = np.radians(th0[:, None] + (th1 - th0)[:, None] * t_ ** e); d = np.stack([-np.cos(th), np.zeros_like(th), np.sin(th)], -1) * (L[:, None] / (r - 1))[..., None]; return root[:, None] + np.concatenate([np.zeros_like(d[:, :1]), np.cumsum(d[:, :-1], 1)], 1)
def tail_(n, th0, th1, L, W, y0, out, col, e=1.3):
    s = np.where(np.arange(n) % 2, 1.0, -1.0); C = arc(np.c_[np.full(n, -.128) + G.uniform(-.008, .008, n), s * y0, np.full(n, .042) + G.uniform(-.006, .006, n)], th0, th1, L, e=e); t_ = np.linspace(0, 1, 14); C[..., 1] += (s * out)[:, None] * t_ ** 1.2; T_ = unit(np.gradient(C, axis=1)); N = np.zeros_like(C); N[..., 1] = s[:, None]; N = unit(N - T_ * (N * T_).sum(-1, keepdims=True)); w = np.interp(t_, [0, .15, .6, .9, 1], [.45, .85, 1, .55, .04])
    blades(body, C, unit(np.cross(N, T_)), N, np.broadcast_to(np.asarray(W, float), (n,))[:, None] * w, np.asarray(col, float) * G.uniform(.7, 1.4, (n, 1, 1)), rib=.35)
GRN = A((.007, .020, .013)); tail_(14, np.linspace(26, 74, 14), np.linspace(18, 52, 14), G.uniform(.125, .155, 14), .0110, G.uniform(.002, .008, 14), G.uniform(.002, .014, 14), GRN * .8); tail_(2, A((80., 74.)), A((-62., -70.)), A((.315, .290)), .0105, .004, A((.018, .026)), GRN * 1.3)
tail_(12, G.uniform(56, 78, 12), G.uniform(-78, -40, 12), G.uniform(.165, .245, 12), .0080, G.uniform(.004, .014, 12), G.uniform(.012, .045, 12), GRN * 1.15); tail_(34, G.uniform(20, 66, 34), G.uniform(-60, 10, 34), G.uniform(.070, .115, 34), .0075, G.uniform(.004, .022, 34), G.uniform(.006, .030, 34), GRN)

# neck and head follow q: 0 = beak on the floor, 1 = head up
HIP = A((0, 0, .190)); lp = lambda a, b, q: a + (b - a) * q
def bend(q): return rad(lp(26, -13, q))
nS, nF = np.linspace(0, 1, 30), np.linspace(-math.pi, math.pi, 21); nR = lambda s: np.where(s >= 0, np.interp(s, [0, .22, .5, .82, 1], [.050, .037, .0245, .0170, .0145]), .050 - s * .07)
nh = 1150; hs = .14 + .84 * G.random(nh) ** .85; hf = G.uniform(-math.pi, math.pi, nh); keep = ((np.cos(hf) > -.75) | (hs < .8)) & ((np.cos(hf) > -.1) | (hs > .46)); hs, hf = hs[keep], hf[keep]; nh = len(hs); hl = np.interp(hs, [0, .5, 1], [.074, .062, .026]) * G.uniform(.85, 1.2, nh); hj = G.uniform(0, .0035, nh); hw = np.interp(hs, [0, 1], [.0036, .0020])[:, None] * shp('p'); hc = (ORG * .8 + (GLD * 1.15 - ORG * .8) * np.clip(rt[:, None] * .7 + .45 * (1 - hs[:, None, None]), 0, 1)) * G.uniform(.75, 1.25, (nh, 1, 1))
def neck(q, yaw):
    a = bend(q); c, s = math.cos(a), math.sin(a); P0 = HIP + A((.050 * c + .004 * s, 0, -.050 * s + .004 * c)); al, d = rad(lp(-37, 67, q)), lp(.188, .172, q); P3 = P0 + d * A((math.cos(al), 0, math.sin(al))); b0, b3 = rad(lp(-21, 47, q)), rad(lp(-50, 66, q)); k = .38 * d
    P1, P2 = P0 + k * A((math.cos(b0), 0, math.sin(b0))), P3 - k * A((math.cos(b3), 0, math.sin(b3))); tt = np.linspace(0, 1, 121)[:, None]; cv = P0 * (1 - tt) ** 3 + 3 * P1 * tt * (1 - tt) ** 2 + 3 * P2 * tt ** 2 * (1 - tt) + P3 * tt ** 3; sl = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv, axis=0), axis=1))]; Ln = sl[-1]; sl /= Ln; tg = unit(np.gradient(cv, axis=0))
    def frame(s):
        x, z = np.interp(s, sl, cv[:, 0]), np.interp(s, sl, cv[:, 2]); tx, tz = np.interp(s, sl, tg[:, 0]), np.interp(s, sl, tg[:, 2]); lo = np.minimum(s, 0) * Ln; o = np.stack([x + lo * tx, 0 * x, z + lo * tz], -1); t_ = unit(np.stack([tx, 0 * tx, tz], -1)); return o, t_, np.stack([-t_[..., 2], 0 * x, t_[..., 0]], -1)
    def turn(V, s): w = yaw * np.clip(s, 0, 1) ** 3; x, y = V[..., 0] - P3[0], V[..., 1]; return np.stack([P3[0] + x * np.cos(w) - y * np.sin(w), x * np.sin(w) + y * np.cos(w), V[..., 2]], -1)
    b = Bag(); SS, FN = np.meshgrid(nS, nF, indexing='ij'); o, t_, nn = frame(SS); r = nR(SS)[..., None]; b.add(turn(o + r * (nn * np.cos(FN)[..., None] + A((0, 1, 0)) * np.sin(FN)[..., None]), SS), grid_faces(1, 30, 21), ORG * .35, 0)
    s = hs[:, None] - hl[:, None] * rt / Ln; f = np.broadcast_to(hf[:, None], s.shape); o, t_, nn = frame(s); N = nn * np.cos(f)[..., None] + A((0, 1, 0)) * np.sin(f)[..., None]; C = turn(o + N * (nR(s) + .0015 + .0085 * rt + hj[:, None])[..., None], s); blades(b, C, unit(np.cross(N, t_)), N, hw, hc)
    H = Bag(); RED = (.42, .018, .012); egg(H, (.004, 0, .001), (.0215, .0108, .0125), (.30, .022, .012), 1); egg(H, (-.004, 0, .003), (.0190, .0116, .0122), ORG * .7, 0)
    egg(H, (.028, 0, -.0005), (.0125, .0048, .0052), (.13, .10, .055), 2, 14); egg(H, (.024, 0, -.0052), (.0095, .0040, .0028), (.10, .08, .045), 2, 10); [egg(H, (.0095, y_ * .0098, .0035), (.0034, .0016, .0034), (.55, .16, .01), 2, n=9) for y_ in (-1, 1)]; [egg(H, (.0098, y_ * .0112, .0036), (.0019, .0008, .0019), (.004, .003, .003), 2, n=7) for y_ in (-1, 1)]
    [egg(H, (.0125, y_ * .0052, -.0225), (.0082, .0022, .0150), RED, 1, -8) for y_ in (-1, 1)]; [egg(H, (-.0065, y_ * .0112, -.0050), (.0046, .0014, .0062), (.46, .33, .27), 1) for y_ in (-1, 1)]
    a_, v_ = np.meshgrid(np.linspace(0, 1, 61), np.linspace(0, 1, 7), indexing='ij'); tooth = np.abs(np.sin(a_ * math.pi * 5.5 + .25)) ** .8; h_ = (.0095 + .0195 * tooth) * np.sin(np.clip(a_ * 1.05 + .03, 0, 1) * math.pi) ** .45; xb = .0235 - .0420 * a_; th = .0024 * (1 - v_ ** 2.2) + .0003
    for y_ in (-1, 1): H.add(np.stack([xb - .38 * h_ * v_, y_ * th, .0095 - .10 * (a_ - .35) ** 2 * .05 + h_ * v_], -1), grid_faces(1, 61, 7), RED, 1)
    ha = rad(lp(64, 3, q)); c, s_ = math.cos(ha), math.sin(ha)
    for V, F, C, M in zip(H.V, H.F, H.C, H.M): W = np.stack([V[:, 0] * c + V[:, 2] * s_, V[:, 1], -V[:, 0] * s_ + V[:, 2] * c], -1) + P3; b.V.append(turn(W, np.ones(len(W)))); b.F.append(F + b.n); b.C.append(C); b.M.append(M)
    b.n += H.n; return b


def q_of(t): return .20 - .20 * sum(math.exp(-((t - c_) / .055) ** 2) for c_ in (.16, .43, .70)) + .80 * float(ss(t, .95, 1.33)) + .035 * math.exp(-((t - 1.38) / .06) ** 2)
def yaw_of(t): return rad(30) * float(ss(t, 1.62, 1.74)) - rad(10) * float(ss(t, 2.05, 2.16))
root = put(None, 'Ga'); root.location = (BX, BY, .004); root.rotation_euler.z = rad(198); bo = body.build('GaThan'); bo.parent = root; bo.location = HIP; step = 2; last = int(round(SEC * FPS)) + 2; fr = list(range(1, last + step, step)); bo.rotation_mode = 'XYZ'
for k_ in fr: bo.rotation_euler.y = bend(q_of((k_ - 1) / FPS)); bo.keyframe_insert('rotation_euler', index=1, frame=k_)
nk = neck(q_of(0), yaw_of(0)).build('GaDau'); nk.parent = root; nk.shape_key_add(name='0')
for i_, k_ in enumerate(fr[1:]): b_ = neck(q_of((k_ - 1) / FPS), yaw_of((k_ - 1) / FPS)); sk = nk.shape_key_add(name=str(i_ + 1)); sk.data.foreach_set('co', np.concatenate(b_.V).astype('f').ravel())
ks_ = nk.data.shape_keys; ks_.use_relative = False; pos = [kb.frame for kb in ks_.key_blocks]; print('SIEU keys', len(pos), pos[:3], pos[-1], 'verts', len(nk.data.vertices), len(bo.data.vertices))
for i_, k_ in enumerate(fr): ks_.eval_time = pos[i_]; ks_.keyframe_insert('eval_time', frame=k_)
legs = Bag(); LG = A((.150, .140, .085))
def limb(P, r, col, m, c=12): P = A(P, float); n = len(P); T_ = unit(np.gradient(P, axis=0)); a = unit(np.cross(T_, A((.02, 1, .03)))); b = np.cross(T_, a); an = np.linspace(0, 2 * math.pi, c); legs.add(P[:, None] + A(r)[:, None, None] * (a[:, None] * np.cos(an)[None, :, None] + b[:, None] * np.sin(an)[None, :, None]), grid_faces(1, n, c), col, m)
for y_, dx in ((-1, .014), (1, -.016)):
    hk = A((-.014 + dx, y_ * .037, .088)); ft = A((.006 + dx, y_ * .036, .010)); hp = A((.002 + dx * .4, y_ * .034, .190)); limb([hp, hp * .55 + hk * .45, hk + A((.001, 0, .012)), hk], (.040, .027, .0095, .0066), BLK, 0); limb([hk, hk * .5 + ft * .5, ft], (.0064, .0049, .0056), LG, 2)
    for an, ln in ((0, .046), (32, .038), (-32, .037), (172, .020)): d_ = A((math.cos(rad(an)), math.sin(rad(an)), 0)); limb([ft + A((0, 0, -.002)), ft + d_ * ln * .5 + A((0, 0, -.0045)), ft + d_ * ln * .85 + A((0, 0, -.0065)), ft + d_ * ln * 1.1 + A((0, 0, -.0095))], (.0050, .0040, .0032, .0006), LG, 2, 8)
    limb([hk * .42 + ft * .58, hk * .42 + ft * .58 + A((-.014, 0, .003))], (.0034, .0004), LG * 1.3, 2, 8); nq = 170; r0 = G.random(nq); an = G.uniform(0, 6.283, nq); P_ = (hp[None] * (1 - r0[:, None]) + hk[None] * r0[:, None]); rr_ = np.interp(r0, [0, .45, .9, 1], [.040, .027, .0095, .008]); N = np.stack([np.cos(an), np.sin(an), 0 * an], -1); dn_ = unit(hk - hp); L = np.interp(r0, [0, 1], [.030, .016])
    C = (P_ + N * rr_[:, None])[:, None] + dn_ * (L[:, None] * rt)[..., None] + N[:, None] * (.002 + .002 * rt - .30 * L[:, None] * rt * (r0[:, None] < .8))[..., None]; NN = np.broadcast_to(N[:, None], C.shape); blades(legs, C, unit(np.cross(NN, unit(np.gradient(C, axis=1)))), NN, L[:, None] * .26 * shp('r'), BLK * G.uniform(.7, 1.4, (nq, 1, 1)))
lg = legs.build('GaChan'); lg.parent = root; CHICK = [bo, nk, lg]

#### PHÒNG
from mathutils import noise
rn = random.Random(4); nz = lambda p, s=1.0, k=0: noise.noise(Vector(p) * s + Vector((k, 0, 0)))
def geo(o): o = top(o); return [q for q in [o, *o.children_recursive] if q.type != 'EMPTY']
def top(o):
    while o.parent: o = o.parent
    return o
def inst(p, loc, rot=(0, 0, 0), s=1.0): o = bpy.data.objects.new(p.name + '_', p.data); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = [rad(a) for a in rot]; o.scale = (s, s, s); return o
def hid(o): o.hide_render = True; o.hide_viewport = True; return o
def join(a, *bs):
    with bpy.context.temp_override(active_object=a, object=a, selected_objects=[a, *bs], selected_editable_objects=[a, *bs]): bpy.ops.object.join()
    return a
def pillow(name, i, mat, w=.17, h=.215, d=.020, seed=0):
    a, b = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 17), indexing='ij'); u, v = a.ravel(), b.ravel(); g = np.array([nz((x * 5, y * 6, seed), 1) for x, y in zip(u, v)]); e_ = d * (1 - np.abs(2 * u - 1) ** 2.4) ** .6 * (1 - np.abs(2 * v - 1) ** 5) ** .55 * (1 + .45 * g) + .0006
    x = (u - .5) * w * (1 - .05 * np.sin(math.pi * v)); z = v * h; V = np.r_[np.c_[x, -e_, z], np.c_[x, e_, z]]; q = grid_faces(1, 13, 17); F = np.r_[q[:, ::-1], q + 221]; cu, cv = (i % 4) / 4, .5 - .5 * (i // 4); uv = np.r_[np.c_[cu + u / 4, cv + v / 2], np.c_[cu + u / 4, cv + v / 2]]
    return hid(mesh(name, V.tolist(), F.tolist(), mat, True, [tuple(uv[k]) for f in F for k in f]))
def can(name, i, mat, metal, r=.037, h=.112):
    n = 28; a = np.linspace(0, 2 * math.pi, n + 1); V, F, UV = [], [], []; cu, cv = (i % 4) / 4, .5 - .5 * (i // 4)
    for k in range(n): V += [((r + .0004) * math.cos(a[k + j]), (r + .0004) * math.sin(a[k + j]), z) for j, z in ((0, .010), (1, .010), (1, h - .010), (0, h - .010))]; F.append((4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3)); p = (k % 14) / 14; UV += [(cu + (p + dx) / 4, cv + dz * .46 + .02) for dx, dz in ((0, 0), (1 / 14, 0), (1 / 14, 1), (0, 1))]
    b = lathe(name, [(.001, .004), (r - .003, .004), (r - .001, 0), (r + .0012, .003), (r, .007), (r, h - .007), (r + .0012, h - .003), (r - .001, h), (r - .003, h - .004), (.001, h - .004)], metal, 28); return hid(join(b, mesh(name + 'N', V, F, mat, True, UV)))
def bottle(name, glass, cap, h=.27, r=.036):
    a = lathe(name, [(.001, .003), (r * .8, 0), (r, .008), (r, h * .56), (r * .82, h * .68), (.0145, h * .80), (.0130, h * .93), (.0130, h * .955), (.001, h * .955)], glass, 24); return hid(join(a, lathe(name + 'N', [(.001, h * .90), (.0155, h * .90), (.0155, h), (.001, h)], cap, 18)))


def quay():
    flo = pbr('large_floor_tiles_02', 1.5, (.60, .52, .40), bump=1.2, rough=(.12, .95), grime=1.0, puddle=.12, wet=.6, moss=.24, sat=.8, rag=1.4); con = pbr('concrete_floor_damaged_01', 2.0, (1.0, .95, .87), bump=.8, grime=.7, streaks=.6, moss=.22, sat=.5, rag=1.5)
    wal = pbr('worn_mossy_plasterwall', 2.6, (1.0, .97, .86), bump=.8, grime=.45, streaks=.7, moss=.18, sat=.75); bd = pbr('white_plaster_02', 1.5, (.92, .86, .74), bump=.5, grime=.95, sat=.8); steel = pbr('rusty_metal_04', .9, (.86, .84, .78), bump=.5, sat=.75, grime=.5, streaks=.5, name='ThepSon'); rust = pbr('rust_coarse_01', .7, (.72, .68, .64), bump=.7, sat=.8, name='ThepRi')
    fz = lambda x, y: .010 * nz((x * .6, y * .6, 2)) + .10 * math.exp(-(((x + .3) / 1.5) ** 2 + ((y - 7.5) / 1.15) ** 2)) * (.7 + .5 * nz((x, y, 5), 1.6)); gd = ground('San', X0, X1, Y0, Y1 + 6, 150, fz, flo); root.location.z = fz(BX, BY) + .003
    co = np.empty(len(gd.data.vertices) * 3); gd.data.vertices.foreach_get('co', co); so = np.array([1.15 - math.hypot((x + .3) / 1.9, (y - 6.7) / 2.5) + .45 * nz((x, y, 3), 1.7) + max(0, y - 11.5) for x, y, _ in co.reshape(-1, 3)]); paintv(gd, 'dat', np.clip(so * 1.7, 0, 1)); stain(flo, 'dat', (.060, .042, .024), .95, noise_=.5)
    # roof slab, one ring round a jagged hole
    cx, cy, hx, hy = sum(HX) / 2, sum(HY) / 2, (HX[1] - HX[0]) / 2, (HY[1] - HY[0]) / 2; n = 320; th = np.linspace(0, 2 * math.pi, n, endpoint=False); ct, st = np.cos(th) + 1e-9, np.sin(th) + 1e-9
    rin = ((abs(ct) / hx) ** 4 + (abs(st) / hy) ** 4) ** -.25 * A([1 + .11 * nz((c * 2, s * 2, 1)) + .055 * nz((c * 7, s * 7, 4)) + .025 * nz((c * 23, s * 23, 7)) for c, s in zip(ct, st)]); rout = np.minimum(np.where(ct > 0, X1 + .3 - cx, X0 - .3 - cx) / ct, np.where(st > 0, Y1 + .3 - cy, Y0 - .3 - cy) / st)
    ks = [0, .012, .05, .14, .35, .65, 1]; V = []; jag = A([.03 * nz((c * 11, s * 11, 2)) for c, s in zip(ct, st)])
    for z, o_ in ((ZS, 0), (ZS + .07, 1), (ZS + .15, 2)):
        for i_, k in enumerate(ks if o_ != 1 else ks[:1]): r_ = rin + jag * (1.0 if o_ == 1 else 0) + (rout - rin) * k; V.append(np.c_[cx + ct * r_, cy + st * r_, np.full(n, z) + (.02 * jag / .03 if i_ == 0 else 0)])
    V = np.concatenate(V); F = []; band = lambda a, b, fl: [((a * n + i, a * n + (i + 1) % n, b * n + (i + 1) % n, b * n + i) if fl else (b * n + i, b * n + (i + 1) % n, a * n + (i + 1) % n, a * n + i)) for i in range(n)]
    for k in range(6): F += band(k, k + 1, True) + band(8 + k, 9 + k, False)
    F += band(7, 0, True) + band(8, 7, True); mesh('Mai', V.tolist(), F, con)
    boxes('Tuong', [((.2, Y1 - Y0 + .4, ZS), (X0 - .1, (Y0 + Y1) / 2, ZS / 2)), ((.2, Y1 - Y0 + .4, ZS), (X1 + .1, (Y0 + Y1) / 2, ZS / 2)), ((X1 - X0 + .4, .2, ZS), (0, Y0 - .1, ZS / 2)), ((1.5, .22, ZS), (X0 + .75, Y1, ZS / 2)), ((1.5, .22, ZS), (X1 - .75, Y1, ZS / 2)), ((X1 - X0, .22, .26), (0, Y1, ZS - .13))], wal)
    boxes('KhungCua', [((.05, .07, 2.86), (x, Y1 - .02, 1.43), (0, a, 0)) for x, a in ((-2.9, 0), (-1.75, 0), (-.62, 1.5), (.55, 0), (1.7, -2), (2.9, 0))] + [((5.8, .07, .05), (0, Y1 - .02, z)) for z in (.05, 2.15, 2.84)] + [((1.1, .05, .04), (-1.2, Y1 - .02, 1.0), (0, 8, 0))], steel)
    # hung ceiling
    g = .61; T_, D_, F_, B_ = [], [], [], []; dh = lambda x, y: max(abs(x - cx) / (hx + .15), abs(y - cy) / (hy + .15)) + .24 * nz((x, y, 8), .9)
    for i in range(14):
        for j in range(24):
            x, y = X0 + .15 + g * (i + .5), Y0 + g * (j + .5); d, k = dh(x, y), rn.random()
            if y > cy + hy - .1: continue
            if .1 < x < 2.1 and 6.2 < y < 9.4: k = 1
            if d > 1.02: B_ += [((.024, g, .03), (x - g / 2, y, Z)), ((g, .024, .03), (x, y - g / 2, Z))]
            if d < 1.12 or k < .05: F_ += [(x, y)] * (rn.random() < .5)
            elif (d < 1.46 and k < .62) or k < .09: a = rn.uniform(35, 88); D_.append(((g - .02, g - .02, .014), (x, y + .3 - .3 * math.cos(rad(a)), Z - .3 * math.sin(rad(a))), (a, 0, rn.uniform(-9, 9))))
            else: T_.append(((g - .02, g - .02, .014), (x, y, Z + rn.uniform(0, .008)), (rn.uniform(-1, 1), rn.uniform(-1, 1), 0)))
    boxes('TamTran', T_ + D_, bd); boxes('Ray', B_, steel); boxes('TamRoi', [((rn.uniform(.2, .5), rn.uniform(.2, .5), .014), (x, y, fz(x, y) + rn.uniform(.012, .05)), (rn.uniform(-9, 9), rn.uniform(-9, 9), rn.uniform(0, 90))) for x, y in F_ if abs(x - BX) > .55 or y > 6.6], bd)
    rim = [(cx + c * r_, cy + s * r_, c, s) for c, s, r_ in zip(ct, st, rin)]; tubes('CotThep', [([(x - c * .05, y - s * .05, ZS + .07), (x - c * .28 * q, y - s * .28 * q, ZS + .06 - .02 * q), (x - c * .50 * q, y - s * .50 * q + rn.uniform(-.04, .04), ZS - .06 - .22 * q * rn.random())], None) for x, y, c, s in rim[::11] for q in [rn.uniform(.35, 1.1)]], .006, rust, 5)
    # gondolas and what is left on them
    goi = pic('Goi', PT + 'sieu_hang.png', .36, .8, .95); nhan = pic('Nhan', PT + 'sieu_hang.png', .7, .7, .8); gia = pic('Gia', PT + 'sieu_gia.png', .5, .55, .9); lon = pbr('rusty_metal_04', .22, (.95, .9, .84), bump=.4, metal=.5, name='VoLon'); nau = plain('ChaiNau', (.050, .019, .006), .22, coat=.4, smudge=.5); xanh = plain('ChaiXanh', (.018, .045, .020), .25, coat=.4, smudge=.5)
    PK = [pillow('goi%d' % i, i, goi, seed=i) for i in range(8)]; CN = [can('lon%d' % i, i, nhan, lon) for i in (0, 4, 5, 7)]; BT = [bottle('chai0', nau, plain('NapDo', (.30, .02, .015), .4)), bottle('chai1', xanh, plain('NapVang', (.45, .22, .02), .4), .24, .033), bottle('chai2', nau, plain('NapXanh', (.03, .12, .04), .4), .22, .030)]
    BO, RL, PN, RLv, RLf, RLu = [], [], [], [], [], []
    def rail(fx, s, y, z, a):
        i = len(RLv); u = rn.uniform(0, .5); c, q = math.cos(rad(a)), math.sin(rad(a)); P = [(fx - s * .012, y + e_ * .48 * c, z + e_ * .48 * q + dz) for e_, dz in ((-1, -.022), (1, -.022), (1, .022), (-1, .022))]; P = P if s < 0 else [P[1], P[0], P[3], P[2]]; RLv.extend(P); RLf.append((i, i + 1, i + 2, i + 3)); RLu.extend([(u, .02), (u + .5, .02), (u + .5, .98), (u, .98)])
    for fx, s, seed in ((-1.18, -1, 3), (1.27, 1, 8)):
        r_ = random.Random(seed); D = .42
        for b in range(10):
            y = 2.55 + b * 1.0 + .5; lean = r_.uniform(-1.2, 1.2); BO.append(((.035, .06, 1.86), (fx + s * (D - .02), y - .5, .93), (0, lean, 0))); PN.append(((.008, .98, 1.55), (fx + s * D, y, .98), (0, lean, 0))); BO.append(((D, .94, .10), (fx + s * D / 2, y, .055)))
            for z in (.13, .50, .88, 1.26, 1.62):
                k = r_.random(); a = r_.uniform(-.8, .8)
                if k < .17 and z > .2: continue
                if k < .36 and z > .2: a = r_.choice((-1, 1)) * r_.uniform(7, 17)
                zc = z - abs(math.sin(rad(a))) * .48; BO.append(((D - .05, .96, .022), (fx + s * (D / 2 - .01), y, zc), (a, s * r_.uniform(-1, 3), 0))); rail(fx, s, y, zc + .004, a)
                if abs(a) > 5 and r_.random() < .6: continue
                yy = y - .42
                while yy < y + .40:
                    t_ = r_.random(); x = fx + s * r_.uniform(.055, .17); zz = zc + .012 + (yy - y) * math.tan(rad(a)); face = 90 if s < 0 else -90; j = r_.uniform(-14, 14)
                    if t_ < .20: q = r_.choice(PK); fl_ = r_.random() < .35; inst(q, (x, yy + .08, zz + (.018 if fl_ else 0)), (-88 if fl_ else r_.uniform(-14, -5), 0, face + j), r_.uniform(.9, 1.05)); yy += .16
                    elif t_ < .34: q = r_.choice(CN); fl_ = r_.random() < .25; inst(q, (x, yy + .04, zz + (.038 if fl_ else 0)), (90 if fl_ else 0, 0, r_.uniform(0, 360))); yy += .085
                    elif t_ < .44: fl_ = r_.random() < .3; inst(r_.choice(BT), (x, yy + .04, zz + (.036 if fl_ else 0)), (90 if fl_ else 0, 0, face + j if fl_ else j)); yy += .09
                    else: yy += r_.uniform(.06, .22)
    boxes('Ke', BO, steel); boxes('LungKe', PN, pbr('painted_concrete_02', 1.2, (.92, .93, .84), bump=.4, sat=.7, grime=.7, streaks=.35, name='LungKe')); mesh('NhanGia', RLv, RLf, gia, False, RLu)
    boxes('VanRoi', [((.37, .96, .022), (-.92, 4.25, .20), (0, 38, 6)), ((.37, .96, .022), (1.02, 6.1, .17), (0, -42, -9)), ((.37, .96, .022), (-.55, 8.9, .09), (4, 9, 50)), ((.37, .96, .022), (.62, 3.6, .035), (1, 3, 64))], steel)
    for i in range(46):
        x, y = rn.uniform(-1.05, 1.15), rn.uniform(2.6, 11.5); q = rn.choice(PK * 2 + CN * 2 + BT); pk = q in PK
        if math.hypot(x - BX, (y - BY) * .6) > .42 and not (abs(x - y * BX / BY) < .22 and 2 < y < BY): inst(q, (x, y, fz(x, y) + (.014 if pk else .037)), ((-90 if rn.random() < .8 else 90) if pk else 90, 0, rn.uniform(0, 360)), .96)
    [model('cardboard_box_01', p, r, s) for p, r, s in (((-.86, 6.2, fz(-.86, 6.2)), 20, .9), ((.98, 8.4, fz(.98, 8.4)), 65, 1.0))]
    # trolley on its side
    lp3 = lambda a, b, k: tuple(a[i] + (b[i] - a[i]) * k for i in range(3)); TP, BM = [(-.27, -.44, .98), (.27, -.44, 1.02), (.27, .42, .92), (-.27, .42, .92)], [(-.21, -.30, .50), (.21, -.30, .50), (.19, .38, .56), (-.19, .38, .56)]; W, H_ = [], []
    for i in range(4):
        a, b, c, d = TP[i], TP[(i + 1) % 4], BM[i], BM[(i + 1) % 4]; m = 9 if i % 2 == 0 else 15; W += [([lp3(a, b, k / m), lp3(c, d, k / m)], None) for k in range(m)] + [([lp3(a, c, h), lp3(b, d, h)], None) for h in (.15, .32, .49, .66, .83, 1)]; H_.append(([a, b], None))
    W += [([lp3(BM[0], BM[1], k / 8), lp3(BM[3], BM[2], k / 8)], None) for k in range(9)]; H_ += [([(x, -.44, 1.0), (x, -.56, 1.06)], None) for x in (-.27, .27)] + [([(x, -.34, .98), (x * .95, -.30, .30), (x * .95, -.26, .12)], None) for x in (-.24, .24)] + [([(x, -.28, .16), (x * .8, .42, .20), (x * .8, .42, .12)], None) for x in (-.22, .22)]
    tr = put(None, 'XeDay'); q = [tubes('XeLuoi', W, .0024, steel, 5), tubes('XeKhung', H_, .0105, steel, 8), tubes('TayCam', [([(-.27, -.56, 1.06), (.27, -.56, 1.06)], None)], .0145, plain('NhuaDo', (.36, .035, .025), .5, smudge=.6), 10)] + [lathe('Banh%d' % i, [(.001, -.014), (.045, -.014), (.056, -.008), (.056, .008), (.045, .014), (.001, .014)], plain('CaoSu', (.018, .017, .016), .8), 24, p) for i, p in enumerate(((-.22, -.26, .06), (.22, -.26, .06), (-.175, .42, .06), (.175, .42, .06)))]
    for o in q[3:]: o.rotation_euler = (0, rad(90), rad(rn.uniform(-40, 40)))
    for o in q: o.parent = tr
    tr.location = (-.86, 5.45, fz(-.86, 5.45)); tr.rotation_euler = (rad(1.5), rad(-3), rad(-16)); tr.scale = (.94, .94, .94)
    # aisle sign on one wire
    sx, sy, sz, w, h = 1.0, 8.7, 2.06, 1.30, .596; sg = put(None, 'BienTreo'); sg.location = (sx, sy, sz); sg.rotation_euler = (rad(-3), rad(9), rad(4)); q = [box('BienThan', (w + .03, .022, h + .03), (0, .013, 0), steel, .004), mesh('BienMat', [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], pic('Bien', PT + 'sieu_bien.png', .5, .45, 1.0), False, [(0, 0), (1, 0), (1, 1), (0, 1)])]
    for o in q: o.parent = sg
    tubes('DayBien', [([(sx - .57, sy, sz + .36), (sx - .57, sy, Z + .3)], None), ([(sx + .57, sy, sz + .18), (sx + .585, sy, sz + .32), (sx + .64, sy - .02, sz + .24), (sx + .66, sy - .02, sz + .05)], None)], .0025, rust, 5)
    # what grew: vines through the hole, ferns and grass where the sun lands, two saplings
    lm = leaf_mat(); ls = [hid(leaf_spray('Leo%d' % i, lm, 8, .06, .26, i, .8)) for i in range(3)]; ld = [hid(leaf_spray('Cay%d' % i, leaf_mat('LaCay', (.050, .125, .020), (.10, .20, .045)), 9, .085, .30, 20 + i, .55)) for i in range(3)]; vn_, P_ = [], []
    def vine(x, y, z0, L_, k): p = [(x + .05 * math.sin(i * .8 + k), y + .05 * math.cos(i * .7 + k), z0 - L_ * i / 10) for i in range(11)]; vn_.append((p, None)); P_.extend(((q[0], q[1], q[2]), (rn.uniform(-1, 1), rn.uniform(-1, .4), .3)) for q in p for _ in range(3))
    for i in range(0, 320, 9):
        x, y, c, s = rim[i]
        if (s > .1 or rn.random() < .4) and not (abs(x + .45) < .38 and s > 0 and rn.random() < .7): vine(x - c * .03, y - s * .03, ZS + .1, rn.choice((.35, .6, .9, 1.4)) * rn.uniform(.8, 1.2), i)
    for x in (-2.6, -2.0, -1.3, -.8, .7, 1.2, 1.9, 2.5): vine(x, Y1 - .15, 2.5, rn.uniform(.5, 1.9), x * 7)
    for y, z in ((4.6, 1.62), (6.4, 1.26), (7.5, 1.62), (9.4, 1.62)): vine(-1.17, y, z, rn.uniform(.6, 1.3), y)
    for y, z in ((6.9, 1.62), (8.8, 1.62), (10.3, 1.62)): vine(1.26, y, z, rn.uniform(.6, 1.2), y)
    for i in range(320):
        x, y, c, s = rim[i]; P_.append(((x + c * rn.uniform(-.02, .3), y + s * rn.uniform(-.02, .3), ZS + rn.uniform(.10, .2)), (-c, -s, .8)))
    tubes('DayLeo', vn_, .0045, plain('DayLeo', (.10, .075, .045), .9), 5); curtain([(x, y, ZS + .05) for x, y, c, s in rim[14:150:17]], plain('ReTreo', (.11, .080, .050), .9), n=3, length=(.4, 1.5), r=.004, seed=3)
    for k, (x, y, h) in enumerate(((-.90, 7.25, 1.75), (.72, 7.55, 1.35), (-1.0, 11.2, 1.9), (1.0, 11.9, 1.6))):
        st_ = [(x + .05 * math.sin(i * .9 + k), y + .04 * math.cos(i * 1.1 + k), fz(x, y) + h * i / 8) for i in range(9)]; L_ = [(st_, [1 - .09 * i for i in range(9)])]; Q_ = []
        for i in range(3, 9):
            for m in range(2): a = i * 2.4 + m * 3.1 + k; l = h * (.30 - .025 * i); e_ = (st_[i][0] + math.cos(a) * l, st_[i][1] + math.sin(a) * l, st_[i][2] + l * .45); L_.append(([st_[i], lp3(st_[i], e_, .5), e_], [.42, .3, .15])); Q_ += [(lp3(st_[i], e_, f), (math.cos(a), math.sin(a), .5)) for f in (.45, .75, 1.0)]
        tubes('Than%d' % k, L_, .0095, plain('ThanCay', (.085, .065, .042), .85, bump=.4, bscale=90), 7); scatter(Q_ + [(st_[8], (0, 0, 1))] * 2, ld, (.7, 1.25), align=.75, tilt=25, seed=k, name='LaCay%d' % k)
    scatter(P_, ls, (.6, 1.35), align=.7, tilt=35, seed=2, name='LaLeo'); dye(protos('grass_medium_01', 'LOD0'), (.95, 1.15, .6), 1.1, 1.8)
    def spots(n, y0, y1, keep, sd_):
        q = random.Random(sd_); o = []
        while len(o) < n:
            x, y = q.uniform(-1.12, 1.2), q.uniform(y0, y1)
            if keep(x, y) and q.random() < (1.0 if 5.9 < y < 8.6 else .35): o.append((x, y, fz(x, y) - .005))
        return o
    clear_ = lambda x, y: math.hypot(x - BX, (y - BY) * .8) > .52 and not (abs(x - y * BX / BY) < .34 and y < BY + .2); scatter(spots(150, 4.4, 12.5, clear_, 1), protos('grass_medium_01', 'LOD0'), (.32, .85), .1, 12, 1, 'Co'); scatter(spots(26, 6.1, 12.5, lambda x, y: clear_(x, y) and abs(x - BX) > .4, 2), protos('fern_02'), (.45, .95), .1, 10, 2, 'DuongXi')
    ln_ = [hid(leaf_spray('Ngoai%d' % i, leaf_mat('LaNgoai%d' % i, (.040 + .012 * i, .125 + .022 * i, .014), (.17, .44, .05), .62), 11, .10, .42, 40 + i, .5)) for i in range(3)]; H2 = [(rn.uniform(-5.2, 5.2), 3.1 * rn.random() ** .8) for _ in range(1700)]; scatter([((x, Y1 + .8 + 1.5 * (.5 + nz((x * .7, z * .9, 6), 1)) + .3 * z + rn.uniform(0, .5), z), (rn.uniform(-.7, .7), -1, rn.uniform(0, .9))) for x, z in H2 if z < 2.3 + 1.1 * nz((x * .8, 2, 2), 1)], ln_, (1.3, 2.6), align=.8, tilt=30, seed=9, name='BuiNgoai'); scatter([((x, Y1 + 3.0 + .25 * z, z * .78), (rn.uniform(-.5, .5), -1, .5)) for x, z in H2], [hid(leaf_spray('NgoaiToi', leaf_mat('LaToi', (.012, .036, .006), (.018, .055, .008)), 11, .10, .42, 47, .5))], (3.0, 4.6), align=.8, tilt=30, seed=10, name='BuiToi'); scatter([(rn.choice((-1.12, 1.2)) + rn.uniform(-.06, .06), rn.uniform(2.7, 12), .01) for _ in range(60)], protos('grass_medium_01', 'LOD0'), (.25, .55), .1, 14, 6, 'CoMep')
    lf = leaf_mat('LaKho', (.24, .13, .05), (.34, .20, .08)); q_ = [hid(leaf_spray('Kho%d' % i, lf, 3, .06, .09, i, .1)) for i in range(3)]; [q.data.transform(Matrix.Diagonal((1, 1, .3, 1))) for q in q_]; W_ = []
    while len(W_) < 2600:
        x, y = rn.uniform(-1.15, 1.25), 1.2 + 11.5 * rn.random() ** 1.2
        if nz((x, y, 9), 1.3) > -.18: W_.append((x, y, fz(x, y) + .004))
    scatter(W_, q_, (.5, 1.1), 0, 12, 5, 'LaRung'); scatter([(x, y, fz(x, y) + .003) for x, y in ((rn.uniform(-1.15, 1.25), rn.uniform(1.3, 12)) for _ in range(520))], [hid(box('vun', (.06, .04, .02), (0, 0, -30), bd, .004)), hid(box('vun2', (.03, .025, .015), (0, 0, -30), con, .003))], (.4, 1.6), tilt=40, name='Vun')
    # the dog
    up_ = lambda t, a, b: min(1, max(0, (t - a) / (b - a))) ** 2 * (3 - 2 * min(1, max(0, (t - a) / (b - a)))); fl = lambda t, c: math.exp(-((t - c) / .05) ** 2)
    d, bo_ = dog(loc=(.50, 1.66, 0), rot=212, lie=True, kids=24, seed=3, coat=((.092, .052, .023), (.215, .127, .060)), belly=(.26, .19, .115), breath=.35, pose={'Head': lambda t: (2 - 3 * up_(t, .95, 1.4), 0, -20), 'Neck1': (3, 0, -8), 'Ear1.L': lambda t: (10 * fl(t, 1.12), 0, 0), 'Ear1.R': lambda t: (12 * fl(t, 1.20), 0, 0)}); dg_ = geo(d)
    # light: the real sun falls through the hole on the cock; soft day from the shop front; the dog keeps a thin rim
    light('jungle', SUNNY, rot=110, leak=True, air=False, elev=EL, azim=AZ, sun=6.8, k=4500, sky=1.0, fill=1.3, exposure=.55, soft=.9)
    lamp('AREA', (0, Y1 + .45, 1.7), (0, 6, .9), 240, 5800, 5.4, 2.6, volume=.03, name='CuaTruoc'); link_light(lamp('AREA', (0, .4, 2.6), (0, 5.5, .8), 34, 6000, 3.0, 1.4, volume=0, spec=.2, name='Dem'), dg_); lamp('AREA', (-.3, 6.4, .12), (-.3, 6.6, 3), 22, 4500, 2.0, 2.4, volume=0, spec=.1, name='HatSan')
    link_light(lamp('AREA', (-1.0, 3.7, 1.2), (.45, 1.7, .35), 6, 4900, .9, .9, volume=0, spec=.5, name='NangCho'), dg_, only=True); link_light(lamp('AREA', (.75, 3.0, 2.1), (.5, 1.7, .4), 42, 5000, .9, .7, volume=0, spec=.5, name='VienCho'), dg_, only=True); bpy.data.objects['VienCho'].data.use_shadow = False
    link_light(lamp('AREA', (BX - .9, BY - 1.6, 1.0), (BX, BY, .22), 10, 5000, .8, .8, volume=0, spec=.5, name='MatGa'), CHICK, only=True); link_light(lamp('AREA', (.5, 5.6, 1.5), (sx, sy, sz), 14, 5200, .8, .8, volume=0, spec=.2, name='MatBien'), geo(sg), only=True)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and (o.name.startswith('HatSan') or o.name.startswith('MatBien')): o.data.use_shadow = False
    fog(.011, (.98, .95, .88), (X1 - X0 + .1, 9.6 - Y0, ZS), (0, (Y0 + 9.6) / 2, .95), g=.62, falloff=40, patchy=.6, base=1); motes((-.5, 6.0, 1.2), (2.4, 3.0, 2.2), 260, strength=.8)
    shot('push', 42, 14, (0, 0, .46), (0, 8, .93), .35, focus=(BX, BY, .25), ease=.05)


if GA:
    ground('San', -3, 3, 0, 9, 40, lambda x, y: 0, pbr('concrete_floor_damaged_01', 2.0, bump=.8, grime=.6)); light('jungle', SUNNY, rot=110, air=False, elev=EL, azim=AZ, sun=13, k=4600, sky=1.0, fill=.7, exposure=.1, soft=.9); shot('push', 85, 11, (BX + .1, BY - 2.2, .45), (BX + .02, BY, .22), .05, focus=(BX, BY, .25), ease=.05)
else: quay()
done(OUT, 1024, 512)
