# Under the ground: dat01 (down the side of a trench to the four bowls), bat01 (the bowls, clean, in dry mud), bat02 (a bowl of the Le court being dug out),
# bat03 (a million years: it breaks), bat04 (our own layer of rock: concrete, plastic, chicken bones). blender -b -P dat.py -- blender/out/dat01.blend 3.6
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from mathutils import Quaternion
S_ = SHOT; start(32); q = np.random.RandomState(8); PA = __file__.rsplit('/', 2)[0] + '/assets/paint/'
n3 = lambda x, y, s, k=0: nvec(Vector((x * s, y * s, k)))
soil = lambda s, **k: pbr('brown_mud_dry', s, (1, 1, 1), sat=.30, **k)      # near grey: tint() gives it the colour of each layer


def tint(o, rgb, name='mau'):
    """The colour of the ground, point by point (linear albedo)."""
    a = o.data.attributes.new(name, 'FLOAT_COLOR', 'POINT'); c = np.ones((len(o.data.vertices), 4), 'f'); c[:, :3] = np.clip(rgb, .012, 1).reshape(-1, 3) * 6.2; a.data.foreach_set('color', c.ravel())
    nt = o.data.materials[0].node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket
    t.put(b, 'Base Color', t.mix(1.0, s, t('ShaderNodeAttribute', dict(attribute_name=name)).outputs['Color'], 'MULTIPLY')); return o


def layers(D, L):
    """Beds of earth: L = [(where it starts, colour, how far it sticks out)] along D -> colours, relief."""
    dk, ck, rk = [], [], []
    for (a, c, r), nx in zip(L, L[1:]): g = min(.003, (nx[0] - a) * .3); dk += [a + g, nx[0] - g]; ck += [c, c]; rk += [r, r]
    return np.stack([np.interp(D, dk, [c[i] for c in ck]) for i in range(3)], -1), np.interp(D, dk, rk)


def over(C, m, c): return C * (1 - m[..., None]) + np.array(c) * m[..., None]


def chunk(name, seed, cols, sub=5, flat=(1, 1, 1), planes=11, rough=.05, freq=9.0):
    """A broken lump of radius 1: flat faces, sharp edges, stones of other colours inside. cols = [(threshold, colour)], the first one is the paste."""
    o = ico(name, 1, sub, 0, seed, soil(.05, bump=.5)); rs = np.random.RandomState(seed); n = len(o.data.vertices); V = np.empty(n * 3); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); V /= np.linalg.norm(V, axis=1)[:, None]
    N = rs.normal(size=(planes, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; h = rs.uniform(.58, .98, planes); r = np.minimum(1.12, (h / np.maximum(V @ N.T, .05)).min(1)); s = seed * 3.1
    V *= (r * (1 + rough * fb(V[:, 0] * 4 + s, V[:, 1] * 4, V[:, 2] * 4, 4, seed)))[:, None]; C = np.array(cols[0][1]) * (1 + .3 * fb(V[:, 0] * 3 + s, V[:, 1] * 3, V[:, 2] * 3, 4, seed + 1))[:, None]
    for i, (th, c) in enumerate(cols[1:]): C = over(C, ss(gn(V[:, 0] * freq + s, V[:, 1] * freq, V[:, 2] * freq, seed + 7 + i), th, th + .08), c)
    V *= np.array(flat); o.data.vertices.foreach_set('co', V.ravel()); o.data.update(); o.data.set_sharp_from_angle(angle=math.radians(28)); return tint(o, C)


def lay(src, loc, rot=(0, 0, 0), s=1.0, mat=None):
    """One more copy of a hidden object."""
    c = src.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.location = loc; c.rotation_euler = [math.radians(a) for a in rot]; c.scale = (s,) * 3 if isinstance(s, (int, float)) else s
    if mat: c.material_slots[0].link = 'OBJECT'; c.material_slots[0].material = mat
    return c


if S_ == 'dat01':
    light('golden', SUNNY, rot=182 - 248, elev=42, azim=248, sun=9, k=4600, sky=.9, fill=.6, fog=0, exposure=.2, soft=1.0)
    bpy.context.scene.render.motion_blur_shutter = .22          # a fast ride down: half a frame of blur smears the grains of the soil
    u = np.linspace(-1, 1, 760); X, Z = np.meshgrid(2.3 * (.42 * u + .58 * u ** 3), np.linspace(-2.65, 0, 660)); O = X * 0
    D = .035 * gn(X * 1.2, O, O, 3) + .014 * gn(X * 4.5, O, O, 4) + .005 * gn(X * 17, O, Z * 3, 5) - Z           # depth; the layers are never level
    TAN, SAND, BRN, CLAY, RED_ = (.40, .29, .175), (.56, .46, .32), (.23, .15, .09), (.12, .085, .055), (.36, .20, .11); L = [(-.3, (.050, .034, .021), .006), (.21, BRN, 0)]; d = .26
    while d < 1.24: L.append((d, (TAN, SAND, BRN, TAN, CLAY, RED_)[q.randint(6)], q.uniform(-.006, .006))); d += (.010, .018, .035, .05, .085)[q.randint(5)] * q.uniform(.8, 1.2)
    L += [(1.25, (.21, .155, .115), -.012), (1.58, (.10, .083, .068), .004), (1.66, (.135, .115, .095), 0), (1.93, (.25, .275, .28), .008), (2.9, (.25, .275, .28), .008)]
    C, rl = layers(D, L); C = C * (1 + .35 * fb(X * 7, O, Z * 7, 4, 1))[..., None]; rb = ss(D, 1.24, 1.29) * (1 - ss(D, 1.54, 1.59))
    for m, c in ((rb * ss(gn(X * 38, O, Z * 38, 11), .35, .5), (.42, .17, .085)), (rb * ss(gn(X * 55, O, Z * 55, 12), .45, .6), (.62, .57, .47)), (ss(D, 1.93, 1.97) * ss(gn(X * 14, O, Z * 9, 13), .3, .55), (.42, .22, .08))): C = over(C, m, c)
    Y = -(rl + .012 * fb(X * 4, O, Z * 4, 4, 2) + .0035 * fb(X * 30, O, Z * 30, 3, 6) + .0018 * gn(X * 3 + Z * 1.5, O, Z * 30, 9) + rb * .012 * fb(X * 11, O, Z * 11, 3, 7))
    BW = ((-.31, -1.752, (8, -6), 20, .012), (-.10, -1.722, (84, 3), 0, .078), (.115, -1.690, (172, 10), 90, .012), (.325, -1.748, (36, -24), 200, .04))      # x, z, tilt, turn, depth of its socket
    for x, z, a, b, dp in BW: d = np.hypot(X - x, Z + 1.722); Y += dp * (1 - ss(d, .046, .058)) - .007 * np.exp(-((d - .068) / .011) ** 2)
    lip = lambda x: .045 * float(gn(x * 1.6, 0., 0., 21)) + .032 * float(gn(x * 5.5, 0., 0., 22)) + .007 * float(gn(x * 19, 0., 0., 23)); LP = np.array([lip(float(x)) for x in X[0]], 'f'); tint(field('Vach', X, Y - .020 * gn(X * 7, O, O, 24) * ss(Z, -.12, 0), Z + LP[None] * ss(Z, -.24, 0), soil(.8, bump=.8)), C); yat = lambda x, z: float(Y[int(np.clip(round((z + 2.65) / 2.65 * 659), 0, 659)), int(np.argmin(abs(X[0] - x)))])
    mud = pbr('brown_mud_dry', .3, (.80, .74, .68), sat=.3, bump=.8)
    for i, (x, z, tl, a, dp) in enumerate(BW):
        g = put(None, 'bat%d' % i); b = muddy(bowl((0, 0, 0), 0), (.018, .010, .016, .022)[i], .012, (.13, .105, .08), .3); b.parent = g
        h, r = ((.047, .0528), (.026, .0435), (.020, .037), (.036, .0490))[i]; k = lathe('Ruot%d' % i, [(0, h), (r * .6, h - .001), (r, h - .004), (r * .9, h - .010)], mud, 48); k.parent = g
        g.location = (x, (.0, .042, .0, .006)[i], z); g.rotation_euler = [math.radians(v) for v in (*tl, a)]
    BR = pbr('brown_mud_dry', .30, (2.1, 1.25, 1.6), bump=.7, grime=.35); it = []
    for i in range(24):
        x, z = q.uniform(-1.25, 1.25), -q.uniform(1.30, 1.53); it.append((((.10 if q.rand() < .6 else .20) * q.uniform(.8, 1.05), .09, .055), (x, yat(x, z) + q.uniform(.012, .034), z), (q.uniform(-25, 25), q.uniform(-40, 40), q.uniform(-35, 35))))
    bev(boxes('Gach', it, BR), .006, 2)
    bev(boxes('Vua', [((q.uniform(.04, .11), .014, q.uniform(.03, .08)), (x_, yat(x_, z_) + .002, z_), (q.uniform(-20, 20), q.uniform(-60, 60), q.uniform(-20, 20))) for x_, z_ in zip(q.uniform(-1.1, 1.1, 16), -q.uniform(1.29, 1.54, 16))], plain('Vua', (.62, .55, .38), .95, bump=.4, bscale=90)), .003, 1)
    rust = pbr('rust_coarse_01', .12, (1, 1, 1)); tube('Thep1', [(.64, .05, -1.39), (.62, -.05, -1.40), (.575, -.13, -1.45), (.56, -.15, -1.50)], .006, rust); tube('Thep2', [(-.62, .05, -1.46), (-.60, -.05, -1.455), (-.57, -.11, -1.47)], .005, rust)
    pl = mesh('SoNha', [(-.145, 0, -.105), (.145, 0, -.105), (.145, 0, .105), (-.145, 0, .105)], [(0, 1, 2, 3)], picture(VN + '/plate.png', .35, coat=.2, wear=.75), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); pl.location = (.02, -.020, -1.475); pl.rotation_euler = [math.radians(a) for a in (-7, 17, 5)]
    Q = []
    for i in range(80):
        x, z, a, r0, pts = q.uniform(-1.2, 1.2), -q.uniform(.0, .16), q.uniform(-2.6, -.5), (.0009, .0013, .0020, .0042)[q.randint(4)], []
        for k in range(int(q.uniform(10, 46))):
            pts.append((x, yat(x, z) - r0 * .4 - .004 * abs(math.sin(k * .7 + i)), z)); a += q.uniform(-.45, .45) - .12 * (a + 1.57); x += .014 * math.cos(a); z += .014 * math.sin(a)
            if z > -.01: break
        if len(pts) > 3: Q.append((pts, [r0 * (1 - .85 * k / len(pts)) for k in range(len(pts))]))
    tubes('Re', Q, 1.0, plain('Re', (.20, .13, .08), .85, bump=.5, bscale=120), 5)
    n = 30; U, V = np.meshgrid(np.linspace(-.05, .05, n), np.linspace(-.036, .036, n)); s = field('Nhua', .40 + U + .008 * gn(V * 70, O[:n, :n], O[:n, :n], 3), -.018 + .016 * fb(U * 34, O[:n, :n], V * 34, 3, 5), -.83 + V + U * .5, plain('Nhua', (.05, .40, .44), .4, coat=.25)); s.modifiers.new('d', 'SOLIDIFY').thickness = .0008
    gd = ground('Mat', -2.3, 2.3, -.004, 3.0, 110, lambda x, y: .018 * n3(x, y, 2).x * min(1, max(0, y) / .06) + .012 * min(1, max(0, y) / .3) + lip(x) * math.exp(-max(0, y) / .45), pbr('forest_ground_04', 1.2, (.8, .75, .7))); blades(gd, 34000, (0, -1.6), h=(.07, .21), seed=3)
    woods([(-7, 11, -.2), (-2.5, 15, -.2), (3, 12, -.2), (7.5, 16, -.2), (-12, 19, -.2), (12, 13, -.2), (0, 24, -.2), (-6, 27, -.2), (7, 28, -.2)], (1.4, 2.3), 0, (0, -1.6), 4, 'RungSau'); woods([(-2.7, 5.2, -.2), (1.5, 6.4, -.2), (4.0, 5.0, -.2), (-.7, 8.2, -.2)], (1.1, 1.7), 0, (0, -1.6), 9, 'RungGan'); scatter(surface_points([gd], 34, 5, None, lambda p, n: p.y > .22), protos('fern_02'), (.35, .75), .4, 12, 6, 'DxTren')
    rl_ = random.Random(12); el = [(x, rl_.uniform(.03, .16)) for x in (-.86, -.66, -.38, .12, .33, .72, .98, -1.15, 1.25)]; scatter([((x, y, lip(x) + .005), (rl_.uniform(-.25, .25), -.55, 1)) for x, y in el], protos('fern_02'), (.30, .55), .9, 14, 8, 'DxMep')
    kho = [leaf_spray('LaKho%d' % k, leaf_mat('LaKho%d' % (k % 3), *(((.17, .085, .030), (.10, .05, .02)), ((.24, .15, .055), (.14, .08, .03)), ((.10, .055, .025), (.06, .03, .012)))[k % 3]), 5, .020, .052, k + 2, .5) for k in range(6)]; [(setattr(o, 'hide_render', True), setattr(o, 'hide_viewport', True)) for o in kho]
    scatter([((x, y, lip(x) * math.exp(-y / .45) + .008), (0, -.25, 1)) for x, y in ((rl_.uniform(-1.3, 1.3), abs(rl_.gauss(0, .10)) - .010) for _ in range(900)) if noise.noise(Vector((x * 2.6, 7.3, 1.1))) > rl_.uniform(-.10, .45)], kho, (.6, 1.3), .8, 28, 9, 'LaMep')
    ra = []
    for i in range(30):                           # blades and rootlets that fall over the lip
        x, l_ = rl_.gauss(rl_.choice((-.62, -.2, .3, .7)), .10), rl_.uniform(.03, .19); dx = rl_.uniform(-.09, .09); z0 = lip(x); ra.append(([(x + dx * t, .02 - .055 * math.sin(min(1, t * 1.6) * 1.57), z0 + .012 + .035 * math.sin(t * 2.2) * (1 - t) - l_ * t * t) for t in (k / 9 for k in range(10))], [(.0022 if i % 3 else .0012) * (1 - .8 * k / 9) for k in range(10)]))
    tubes('CoRu', ra, 1.0, plain('CoRu', (.13, .15, .045), .6, bump=.3, bscale=90), 4)
    motes((0, -.55, -1.3), (1.5, .7, 1.7), 220)
    c, tg, fo = shot('static', 35, 4.0, (-.05, -1.66, -.17), (0, 0, -.20), focus=(0, 0, -.25))
    g_ = np.linspace(0, 1, 401); w_ = g_ ** 1.05 * (1 - g_) ** 1.9; w_ = np.cumsum(w_) / w_.sum(); f_ = lambda u: .965 * float(np.interp(min(1, u / .82), g_, w_)) + .035 * u       # over the edge, down, a soft landing at the bowls
    U = [i / 18 for i in range(19)]; go = lambda o, a, b: keys(o, 'location', [(SEC * u, Vector(a).lerp(Vector(b), f_(u))) for u in U], ease=0)
    go(c, (-.05, -1.66, -.17), (.02, -.87, -1.575)); go(tg, (0, 0, -.20), (.01, 0, -1.713)); go(fo, (0, 0, -.25), (0, -.02, -1.72))

elif S_ == 'bat01':
    light('golden', SUNNY, rot=182 - 205, elev=26, azim=205, sun=8, k=4300, sky=.8, fill=.5, fog=0, exposure=.15, soft=.8)
    u, v = np.linspace(-1, 1, 900), np.linspace(-1, 1, 820); X, Y = np.meshgrid(1.5 * (.3 * u + .7 * u ** 3), .12 + 1.8 * (.3 * v + .7 * v ** 3)); O = X * 0; f0 = lambda X, Y: .018 * gn(X * 2.2, Y * 2.2, X * 0, 1)
    s = np.stack([q.uniform(-1.5, 1.5, 1250), q.uniform(-1.7, 1.95, 1250)], 1).astype('f'); P = np.stack([X + .016 * gn(X * 11, Y * 11, O, 5), Y + .016 * gn(X * 11, Y * 11, O, 6)], -1).reshape(-1, 2).astype('f'); dc = np.empty(len(P), 'f')
    for i in range(0, len(P), 8000): d = np.sqrt(((P[i:i + 8000, None] - s[None]) ** 2).sum(-1)); d.partition(1, 1); dc[i:i + 8000] = (d[:, 1] - d[:, 0]) * .5      # distance to the nearest crack
    dc = dc.reshape(X.shape); w = .0040 + .0018 * gn(X * 6, Y * 6, O, 8); k = ss(dc, w * .35, w * 1.25); BW = ((-.155, .03, 14, (17, -9)), (.055, .13, 120, (-8, 14)), (.235, -.01, 200, (9, 21)), (-.03, .35, 300, (-20, -6)))
    H = f0(X, Y) + .004 * fb(X * 9, Y * 9, O, 4, 2) + .0045 * np.exp(-dc / .012) + .0012 * fb(X * 60, Y * 60, O, 3, 5); H0 = H.copy()
    for x, y, a, tl in BW: d = np.hypot(X - x, Y - y); H += .010 * np.exp(-((d - .068) / .018) ** 2); k = np.maximum(k, 1 - ss(d, .070, .085))
    H -= (1 - k) * .021; C = np.array((.47, .375, .27)) * (1 + .30 * fb(X * 5, Y * 5, O, 4, 9) + .15 * gn(X * 40, Y * 40, O, 3))[..., None]; tint(field('Dat', X, Y, H, soil(.55, bump=.6)), C * (.22 + .78 * k)[..., None]); mud = pbr('brown_mud_dry', .2, (2.5, 1.95, 1.4), sat=.3, bump=.8)
    for i, (x, y, a, tl) in enumerate(BW):
        g = put(None, 'bat%d' % i); b = muddy(bowl((0, 0, 0), a), (.024, .014, .030, .030)[i], .010, (.36, .28, .19), .22); b.parent = g; lathe('Ruot%d' % i, [(0, .027), (.030, .026), (.0435, .0275), (.041, .022)], mud, 48).parent = g
        g.location = (x, y, float(f0(np.array([x]), np.array([y]))[0]) - .021); g.rotation_euler = (math.radians(tl[0]), math.radians(tl[1]), 0)
    motes((.05, .0, .12), (.8, .8, .3), 160); shot('orbit', 50, 4.0, (.13, -.70, .30), (.045, .11, .012), 14, focus=(.055, .09, .025))

elif S_ == 'bat02':
    light('day', GREY, leak=False, air=False, elev=50, azim=-60, sun=2.4, soft=9, k=5300, sky=.8, fill=.55, fog=0, exposure=.3); BX, BY = .062, .06
    u, v = np.linspace(-1, 1, 760), np.linspace(-1, 1, 640); X, Y = np.meshgrid(1.0 * (.32 * u + .68 * u ** 3), .02 + .85 * (.35 * v + .65 * v ** 3)); O = X * 0; d = np.hypot(X - BX, Y - BY)
    H = .042 * (1 - ss(d + .010 * gn(X * 14, Y * 14, O, 4), .100, .165)) + .007 * gn(X * 3, Y * 3, O, 1) + .0030 * fb(X * 14, Y * 14, O, 4, 2) + .0009 * fb(X * 70, Y * 70, O, 3, 5) + .0013 * gn(X * 6 + Y * 40, Y * 6, O, 7) * ss(d, .16, .2) + .004 * np.exp(-((d - .040) / .010) ** 2)
    C = np.array((.27, .185, .115)) * (1 + .38 * fb(X * 6, Y * 6, O, 4, 9) + .18 * gn(X * 45, Y * 45, O, 3))[..., None]; C = over(C, .7 * ss(gn(X * 60, Y * 60, O, 21), .55, .7), (.40, .17, .09)); C = over(C, .6 * ss(gn(X * 75, Y * 75, O, 22), .6, .75), (.05, .045, .04)); tint(field('Day', X, Y, H, soil(.6, bump=.7)), C)
    U, Z = np.meshgrid(np.linspace(-1.2, 1.2, 420), np.linspace(-.03, .7, 150)); L = [(-.1, (.20, .14, .09), 0)]; z = .02
    while z < .8: L.append((z, ((.33, .24, .15), (.20, .13, .08), (.42, .33, .22), (.13, .09, .06), (.30, .17, .10))[q.randint(5)], q.uniform(-.006, .006))); z += q.uniform(.015, .07)
    C, r = layers(Z + .012 * gn(U * 2, U * 0, U * 0, 3), L); r = r + .012 * fb(U * 5, U * 0, Z * 5, 4, 2); tint(field('VachSau', U, .74 - r, Z, soil(.8, bump=.7)), C); tint(field('VachTrai', -.86 + r, U, Z, soil(.8, bump=.7)), C)
    o2 = [(0, .0060), (.0225, .0060), (.0240, .0002), (.0285, .0002), (.0288, .0120), (.0375, .0150), (.0480, .0215), (.0570, .0320), (.0635, .0450), (.0690, .0590), (.0752, .0672)]; i2 = [(.0750, .0681), (.0742, .0682), (.0735, .0676), (.0668, .0590), (.0612, .0452), (.0545, .0325), (.0455, .0230), (.0350, .0170), (.0190, .0145), (0, .0140)]
    m = picture(PA + 'bat_le.png', .12, coat=.7, wear=.06); bt = lathe('BatLe', o2 + i2, m, 128, sub=2); bt.location = (BX, BY, .031); bt.rotation_euler = (math.radians(9), math.radians(-4), math.radians(35))
    # the soil still on it: k climbs and the earth comes away from left to right; the foot keeps some
    nt = m.node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p = t('ShaderNodeTexCoord').outputs['Object']; rp = t('ShaderNodeVectorRotate', dict(rotation_type='Z_AXIS'), Vector=p, Angle=math.radians(35)); xyz = t('ShaderNodeSeparateXYZ', Vector=rp.outputs[0])
    n = t('ShaderNodeTexNoise', Vector=p, Scale=34.0, Detail=7.0, Roughness=.62).outputs[0]; n2 = t('ShaderNodeTexNoise', Vector=p, Scale=210.0, Detail=4.0).outputs[0]; k = t('ShaderNodeValue'); e_ = t.math('SUBTRACT', t.math('ADD', t.math('MULTIPLY', xyz.outputs['X'], 5.0), t.math('MULTIPLY', n, 1.1)), k.outputs[0])
    dirt = t.math('MAXIMUM', t.ramp(t.math('ADD', e_, t.math('MULTIPLY', t.math('SUBTRACT', n2, .5), .10)), 0, .06), t.ramp(t.math('ADD', xyz.outputs['Z'], t.math('MULTIPLY', n, .012)), .013, .020, 1.0, 0.0)); film = t.math('MULTIPLY', t.ramp(e_, -.30, .02), .38)
    bc, rg = b.inputs['Base Color'].links[0].from_socket, b.inputs['Roughness'].links[0].from_socket; earth = t.mix(n2, (.17, .11, .065), (.36, .25, .155)); t.put(b, 'Base Color', t.mix(dirt, t.mix(film, bc, (.40, .30, .20)), earth)); t.put(b, 'Roughness', t.fmix(t.math('MAXIMUM', dirt, film), rg, .92)); t.put(b, 'Coat Weight', t.fmix(t.math('MAXIMUM', dirt, film), .7, 0.0))
    t.put(b, 'Normal', t('ShaderNodeBump', Strength=.9, Distance=.0016, Height=t.math('MULTIPLY', dirt, t.math('ADD', .6, t.math('MULTIPLY', n2, .8))))); knob(k.outputs[0], 'default_value', [(0, .30), (1.6, .42), (2.6, .55), (3.95, 1.22), (SEC, 1.24)])
    lathe('Ruot', [(0, .0335), (.030, .033), (.0500, .0318), (.0530, .0335), (.0500, .0280)], pbr('brown_mud_dry', .12, (1.55, 1.02, .62), sat=.5, bump=.9), 64).parent = bt
    zat = lambda x, y: float(H[int(np.argmin(abs(Y[:, 0] - y))), int(np.argmin(abs(X[0] - x)))])
    br = put(None, 'Choi'); wood = pbr('wood_table_large', .12, (1.0, .80, .55)); lathe('Can', [(0, -.17), (.006, -.168), (.0085, -.15), (.0070, -.11), (.0100, -.06), (.0085, -.012), (.0120, 0), (.0120, .004)], wood, 40).parent = br
    f = lathe('Dai', [(.0128, -.004), (.0140, -.002), (.0140, .018), (.0130, .020)], plain('Thiec', (.55, .54, .50), .32, metal=1, smudge=.6), 40); f.scale = (1.7, .62, 1); f.parent = br; Q = []
    for i in range(520): a, c = q.uniform(-1, 1), q.uniform(-1, 1); ln = .050 * q.uniform(.82, 1.05); Q.append(([(a * .021, c * .007, .012), (a * .0225, c * .008 + .001, .012 + ln * .5), (a * .025 + q.normal(0, .001), c * .008 + .006, .012 + ln)], [.0006, .0007, .0003]))
    tubes('Long', Q, 1.0, plain('Long', (.50, .37, .20), .7), 4).parent = br; br.location = (.182, -.112, zat(.182, -.112) + .0125); br.rotation_euler = (math.radians(-86), 0, math.radians(38))
    w_, h_ = .111, .01665; sb = mesh('Thuoc', [(-w_ / 2, -h_ / 2, 0), (w_ / 2, -h_ / 2, 0), (w_ / 2, h_ / 2, 0), (-w_ / 2, h_ / 2, 0)], [(0, 1, 2, 3)], picture(PA + 'thuoc10.png', .4, wear=.12), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); sb.modifiers.new('d', 'SOLIDIFY').thickness = .002; sb.location = (.052, -.108, zat(.052, -.108) + .006); sb.rotation_euler = (math.radians(9), math.radians(1), math.radians(4))
    cord = plain('Chi', (.82, .80, .72), .9); tube('Day1', [(-1, .36, .125), (0, .355, .118), (1, .35, .125)], .0010, cord); tube('Day2', [(-.215, -.9, .12), (-.205, .3, .121), (-.20, .8, .13)], .0010, cord); lathe('Dinh', [(0, -.03), (.002, 0), (.002, .10), (.0055, .101), (.0055, .103), (0, .104)], plain('Dinh', (.30, .29, .28), .4, metal=1), 20, (-.205, .357, .022))
    src = [chunk('Cuc%d' % i, i + 1, [(0, (.27, .185, .115)), (.5, (.36, .25, .16))], 4, (1, .85, .7), rough=.12, freq=4) for i in range(3)]
    for o in src: o.hide_render = True
    for i in range(130): a, r = q.uniform(0, 6.283), .085 + abs(q.normal(0, .09)); x, y = BX + r * math.cos(a), BY + r * math.sin(a); s = q.uniform(.0010, .0045) * (1 if q.rand() < .95 else 1.8); lay(src[i % 3], (x, y, zat(x, y) + s * .4), (q.uniform(0, 360), q.uniform(0, 360), 0), s)
    N = 220; a0, z0, t0, vv = q.uniform(math.pi, 2 * math.pi, N), q.uniform(.012, .066, N), q.uniform(0, 1, N), q.uniform(.5, 1.3, N)
    def fly(i, t):      # what the brush lifts: grains leave the glaze as the clean edge passes
        r = np.interp(z0[i], [.012, .032, .066], [.030, .057, .075]); x = r * math.cos(a0[i]); T0 = 2.45 + (x + .075) / .15 * 1.25 + t0[i] * .35; s = t - T0
        if s < 0 or s > .9: return (BX + x, BY + r * math.sin(a0[i]), .031 + z0[i]), (0, 0, 0), 0
        return (BX + x + .11 * vv[i] * s, BY + r * math.sin(a0[i]) - .035 * s, .033 + z0[i] + .045 * vv[i] * s - .10 * s * s), (.11, -.03, .02), (.00028 + .0005 * t0[i]) * (1 - s / .9)
    drops('BuiBay', fly, N, plain('BuiBay', (.42, .31, .20), .95)); lamp('AREA', (-.62, -.42, .66), (BX, BY, .06), 5.5, 5000, .34); shot('push', 72, 2.8, (.045, -.80, .285), (.0, .045, .050), .07, focus=(BX, BY - .058, .075))

elif S_ == 'bat03':
    light('overcast', GREY, leak=False, air=False, sun=0, sky=0, fill=.05, fog=0, exposure=.3); world(None, .02, .05); TB = 2.32; HIT = Vector((-.032, -.046, .055))
    u, v = np.linspace(-1, 1, 620), np.linspace(-1, 1, 520); X, Y = np.meshgrid(.75 * (.35 * u + .65 * u ** 3), .02 + .55 * (.4 * v + .6 * v ** 3)); O = X * 0; d = np.hypot(X, Y)
    H = .015 * (1 - ss(d + .010 * gn(X * 16, Y * 16, O, 4), .050, .165)) + .006 * gn(X * 4, Y * 4, O, 1) * ss(d, .05, .15) + .0022 * fb(X * 22, Y * 22, O, 4, 2) + .0007 * fb(X * 90, Y * 90, O, 3, 5); C = np.array((.30, .235, .165)) * (1 + .4 * fb(X * 9, Y * 9, O, 4, 9) + .2 * gn(X * 60, Y * 60, O, 3))[..., None]; tint(field('Be', X, Y, H, soil(.35, bump=.8)), C)
    zat = lambda x, y: float(H[int(np.argmin(abs(Y[:, 0] - y))), int(np.argmin(abs(X[0] - x)))]); U, Z = np.meshgrid(np.linspace(-.8, .8, 520), np.linspace(-.02, .5, 210)); L = [(-.1, (.20, .14, .09), 0)]; z = .0
    while z < .6: L.append((z, ((.36, .27, .18), (.22, .15, .10), (.46, .37, .26), (.15, .11, .08), (.40, .24, .14))[q.randint(5)], q.uniform(-.007, .007))); z += q.uniform(.006, .035)
    C, r = layers(Z + .010 * gn(U * 3, U * 0, U * 0, 3) + .10 * U, L); tint(field('Vach', U, .27 - r - .014 * fb(U * 8, U * 0, Z * 8, 4, 2), Z, soil(.4, bump=.8)), C)

    def shatter(n, mats, seed=4, nu=300, nv=100):
        """The rice bowl as n pieces that fit: [(object, centre, outward normal, points)], glazed on both sides, raw clay along the breaks."""
        full = np.array([(0, .0035), (.0215, .0035), (.0225, .0002), (.0262, .0002), (.0268, .0075), (.0335, .0115), (.0420, .0190), (.0490, .0295), (.0545, .0415), (.0580, .0552), (.0576, .0560), (.0566, .0560), (.0560, .0552), (.0522, .0415), (.0465, .0300), (.0395, .0205), (.0300, .0135), (.0180, .0105), (0, .0100)])
        arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(full, axis=0).T))]); A = np.column_stack([full, arc / arc[-1]]); mx = lambda f: A[17] * (1 - f) + A[16] * f; tk = arc[:10] / arc[9]; sd = np.linspace(0, 1, 1500); ker = np.hanning(45); ker /= ker.sum()
        def smooth(K): P = np.pad(np.stack([np.interp(sd, tk, K[:, c]) for c in range(3)], 1), ((22, 22), (0, 0)), 'edge'); return np.stack([np.convolve(P[:, c], ker, 'valid') for c in range(3)], 1)
        out, inn = smooth(A[:10]), smooth(np.array([A[18], A[17], mx(.15), mx(.45), mx(.62), A[16], A[15], A[14], A[13], A[12]])); g = lambda K, s: [np.interp(s, sd, K[:, c]) for c in range(3)]
        def at(K, th, s, sg):      # points, normals, picture v
            r, z, v = g(K, s); dr, dz = np.interp(s, sd, np.gradient(K[:, 0])), np.interp(s, sd, np.gradient(K[:, 1])); l = np.hypot(dr, dz) + 1e-9; nr, nz = sg * dz / l, -sg * dr / l
            return np.stack([r * np.cos(th), r * np.sin(th), z], -1), np.stack([nr * np.cos(th), nr * np.sin(th), nz], -1), v
        rs = np.random.RandomState(seed); dth = 2 * math.pi / nu; jc, ic = np.meshgrid(np.arange(nv) + .5, np.arange(nu) + .5, indexing='ij'); M = at((out + inn) / 2, ic * dth, jc / nv, 1)[0].reshape(-1, 3); w = np.hypot(M[:, 0], M[:, 1]) + 1e-4; nr = w * np.exp(-(np.linalg.norm(M - np.array(HIT), axis=1) / .028) ** 2)
        sp = M[np.concatenate([rs.choice(len(M), n - n // 3, p=w / w.sum()), rs.choice(len(M), n // 3, p=nr / nr.sum())])]; wb = np.stack([fb(M[:, 0] * 45, M[:, 1] * 45, M[:, 2] * 45, 3, 20 + c) for c in range(3)], 1) * .009; lab = np.argmin((((M + wb)[:, None] - sp[None]) ** 2).sum(-1), 1).reshape(nv, nu)
        eu = np.zeros((nv + 1, nu), bool); eu[1:nv] = lab[:-1] != lab[1:]; ev = lab != np.roll(lab, 1, 1); el = np.roll(eu, 1, 1); d = np.zeros((nv + 1, nu, 2))      # breaks run on the grid's edges: round their steps off
        for _ in range(14):
            s = (np.roll(d, -1, 1) + (0, 1)) * eu[..., None] + (np.roll(d, 1, 1) + (0, -1)) * el[..., None]; k = eu.astype(float) + el; s[:-1] += (d[1:] + (1, 0)) * ev[..., None]; k[:-1] += ev; s[1:] += (d[:-1] + (-1, 0)) * ev[..., None]; k[1:] += ev
            m = k >= 2; d[m] = .45 * d[m] + .55 * s[m] / k[m][:, None]; d[0] = 0; d[nv, :, 0] = 0
        J = np.clip((np.arange(nv + 1)[:, None] + d[..., 0]) / nv, 0, 1); I = np.arange(nu)[None] + d[..., 1]; (Po, No, Vo), (Pi, Ni, Vi) = at(out, I * dth, J, 1), at(inn, I * dth, J, -1); res = []
        for q_ in range(n):
            js, is_ = np.nonzero(lab == q_)
            if len(js) < 12: continue
            ix = -np.ones((nv + 1, nu), int); i1 = (is_ + 1) % nu; use = np.zeros_like(ix, bool)
            for a, b in ((js, is_), (js, i1), (js + 1, i1), (js + 1, is_)): use[a, b] = True
            n_ = int(use.sum()); ix[use] = np.arange(n_); V = [*Po[use], *Pi[use]]; N = [*No[use], *Ni[use]]; F, uv, mi = [], [], []
            for j, i, k in zip(js, is_, i1):
                e4 = [(j, i, 0), (j, k, 1), (j + 1, k, 1), (j + 1, i, 0)]; U_ = [((i + h + d[a, b, 1]) / nu, a, b) for a, b, h in e4]
                F.append(tuple(ix[a, b] for a, b, h in e4)); uv += [(x, Vo[a, b]) for x, a, b in U_]; mi.append(0); F.append(tuple(ix[a, b] + n_ for a, b, h in reversed(e4))); uv += [(x, Vi[a, b]) for x, a, b in reversed(U_)]; mi.append(0)
                for h, (nj, ni) in enumerate(((j - 1, i), (j, k), (j + 1, i), (j, (i - 1) % nu))):
                    if nj < 0 or (nj < nv and lab[nj, ni] == q_): continue
                    a, b = e4[h][:2], e4[(h + 1) % 4][:2]; b0 = len(V); V += [Po[b], Po[a], Pi[a], Pi[b]]; N += [(0, 0, 0)] * 4; F.append((b0, b0 + 1, b0 + 2, b0 + 3)); uv += [(.5, Vo[b]), (.5, Vo[a]), (.5, Vi[a]), (.5, Vi[b])]; mi.append(0 if nj == nv else 1)
            V = np.array(V); c = V[:2 * n_].mean(0); o = mesh('Manh%02d' % q_, [tuple(v) for v in V - c], F, mats[0], True, uv); o.data.materials.append(mats[1]); o.data.polygons.foreach_set('material_index', mi); o.data.polygons.foreach_set('use_smooth', [bool(f[0] < 2 * n_) for f in F]); o.data.normals_split_custom_set_from_vertices([tuple(x) for x in N]); o.location = c; res.append((o, Vector(c), Vector(No[use].mean(0)).normalized(), V - c))
        return res

    gl = picture(VN + '/bowl.png', .16, coat=.45, wear=.10); mid = put(None, 'goc')
    for n in gl.node_tree.nodes:
        if n.type == 'TEX_COORD': n.object = mid
    G = 1.35; rq = random.Random(6)
    for o, c, nn, vs in shatter(30, (gl, plain('Got', (.62, .53, .42), .95, bump=.5, bscale=900))):
        rad = Vector((c.x, c.y, 0)); rad = rad.normalized() if rad.length > .004 else Vector((1, 0, 0)); near = math.exp(-((c - HIT).length / .035) ** 2); low = c.z < .0165; dl = min(.10, (c - HIT).length * .9); hair = Vector([rq.uniform(-1, 1) for _ in range(3)]) * .00030 + rad * .00012
        up = -1 if rq.random() < .42 else 1; qr = nn.rotation_difference(Vector((0, 0, up))); qr = Quaternion((0, 0, 1), math.radians(rq.uniform(-35, 35))) @ qr
        xy = Vector((c.x, c.y, 0)) + rad * (rq.uniform(.012, .034) + .030 * near) + Vector((rq.uniform(-1, 1), rq.uniform(-1, 1), 0)) * .006; R3 = np.array(qr.to_matrix()); zr = zat(xy.x, xy.y) - float((vs @ R3.T)[:, 2].min()) - .0010 + rq.uniform(0, .003); vz = rq.uniform(.0, .055) + .05 * near; tl = (vz + math.sqrt(vz * vz + 2 * G * max(.002, c.z - zr))) / G; vb = .24 * (G * tl - vz); prev = [None]
        lq = Quaternion(Vector((-rad.y, rad.x, 0)), math.radians(rq.uniform(.6, 3.2)))
        def fall(t, c=c, hair=hair, low=low, dl=dl, qr=qr, xy=xy, zr=zr, vz=vz, tl=tl, vb=vb, prev=prev, lq=lq, rad=rad):
            crk = sum(w_ * min(1, max(0, (t - a) / .05)) for a, w_ in ((1.02, .30), (1.48, .25), (1.90, .25), (2.14, .20))); p = c + hair * crk; s = t - TB - dl; Q = Quaternion()
            if s > 0 and low: k = min(1, s / .14); k = k * (2 - k); p = p + rad * .0022 * k; Q = Quaternion().slerp(lq, k)
            elif s > 0:
                k = min(1, s / tl); z = c.z + vz * s - .5 * G * s * s if s < tl else zr + max(0, vb * (s - tl) - .5 * G * (s - tl) ** 2); sl = 1 - math.exp(-max(0, s - tl) * 9); p = Vector((c.x, c.y, 0)).lerp(xy, k) + rad * .005 * sl; p.z = max(z, zr); kq = min(1, s / (tl * 1.12)); Q = Quaternion().slerp(qr, kq * kq * (3 - 2 * kq))
            eu = Q.to_euler('XYZ', prev[0]) if prev[0] else Q.to_euler('XYZ'); prev[0] = eu; return p, [math.degrees(a) for a in eu]
        bake(o, fall)
    st = ico('Hon', .0125, 4, .28, 5, pbr('brown_mud_dry', .16, (1.5, 1.4, 1.3), sat=.25, bump=.9)); rs = Vector((.013, -.012, .0218)); h0 = HIT + Vector((0, 0, .011)); tf = .30
    def stone(t):
        s = t - TB
        if s < 0: k = (s + tf) / tf; return (h0.x + .012 * (1 - k), h0.y + .010 * (1 - k), h0.z + (.42 * (1 - k * k) if k > 0 else .5)), (t * 200, t * 120, 0)
        k = min(1, s / .52); z = h0.z + .16 * s - .5 * G * s * s; return (h0.x + (rs.x - h0.x) * k, h0.y + (rs.y - h0.y) * k, max(z, rs.z)), (TB * 200 - 260 * k * (2 - k), TB * 120 + 90 * k, 0)
    bake(st, stone); N = 260; jx, jy, js = q.normal(0, .0035, N), q.normal(0, .0035, N), q.uniform(.0005, .0012, N)
    def sand(i, t):      # a thread of sand, like a clock's
        s = t - (.05 + i * .0095); x, y = -.006 + jx[i], .004 + jy[i]
        return ((x, y, .42 - 4.9 * s * s), (0, 0, -9.8 * s), js[i]) if 0 < s < .286 else ((x, y, .02), (0, 0, -1), 0)
    drops('Cat', sand, N, plain('Cat', (.52, .41, .27), .9)); puff((HIT.x, HIT.y, .035), TB, .095, 34, (.62, .52, .40), 1.6, .55, .03, 2); puff((.02, .0, .028), TB + .10, .12, 18, (.62, .52, .40), 1.8, .45, .02, 5)
    lamp('AREA', (-.50, -.16, .36), (0, 0, .03), 6.0, 4100, .13); lamp('AREA', (.42, .20, .30), (0, 0, .04), 2.2, 7200, .10); lamp('AREA', (.1, -.7, .5), (0, .1, .05), .5, 5600, .5); shot('push', 85, 4.0, (.10, -.60, .185), (.0, -.004, .030), .035, focus=(-.01, -.050, .045))

elif S_ == 'bat04':
    light('day', SUNNY, rot=182 - 252, elev=46, azim=252, sun=5.5, soft=1.6, k=4900, sky=.8, fill=.55, fog=0, exposure=.15); X, Z = np.meshgrid(np.linspace(-.28, 1.0, 1020), np.linspace(-.17, .17, 280)); O = X * 0
    D = Z + .010 * gn(X * 2.2, O, O, 3) + .004 * gn(X * 9, O, O, 4) + .0012 * gn(X * 40, O, Z * 10, 5); L, z = [], -.25
    while z < -.088: L.append((z, ((.46, .36, .25), (.60, .51, .38), (.30, .21, .14), (.50, .38, .24))[q.randint(4)], q.uniform(-.004, .004))); z += q.uniform(.004, .017)
    L += [(-.085, (.040, .035, .032), -.003), (-.074, (.30, .28, .25), .002), (-.066, (.205, .182, .158), 0), (-.02, (.235, .212, .186), .001), (-.012, (.185, .165, .145), 0), (.030, (.25, .225, .20), .0015), (.038, (.195, .175, .15), 0), (.062, (.43, .42, .39), .003), (.071, (.44, .25, .13), .001)]; z = .078
    while z < .26: L.append((z, ((.44, .25, .13), (.55, .36, .20), (.33, .18, .10), (.50, .31, .17))[q.randint(4)], q.uniform(-.004, .004))); z += q.uniform(.004, .017)
    C, r = layers(D, L); hm = ss(D, -.072, -.064) * (1 - ss(D, .055, .062)); C = C * (1 + .30 * fb(X * 22, O, Z * 22, 4, 1) + .12 * gn(X * 160, O, Z * 160, 6))[..., None]
    for sc, sd_, th, c in ((130, 11, .50, (.47, .46, .43)), (170, 12, .60, (.05, .045, .04)), (150, 13, .60, (.44, .19, .10))): C = over(C, hm * ss(gn(X * sc, O, Z * sc, sd_), th, th + .12), c)
    Y = -(r + .0045 * fb(X * 14, O, Z * 20, 4, 2) + .0012 * fb(X * 95, O, Z * 95, 3, 6) + hm * .0022 * fb(X * 55, O, Z * 55, 3, 7)); tint(field('Vach', X, Y, Z, soil(.28, bump=.7)), C); yat = lambda x, z: float(Y[int(np.clip(round((z + .17) / .34 * 279), 0, 279)), int(np.clip(round((x + .28) / 1.28 * 1019), 0, 1019))])

    def bone(name, shafts, knobs, mat, vox=.0007):
        """Shafts and knobs melted into one bone. shafts = [(points, radii)], knobs = [(place, radius, flattening)]."""
        def make():
            for pts, rad in shafts: to_mesh(tubes('x', [(pts, rad)], 1.0, mat, 6))
            for p, r_, f in knobs: k = ico('k', r_, 3, .06, 3, mat, f); k.location = p
        o = fuse(make, name); o.hide_viewport = False
        for ty, kw in (('REMESH', dict(mode='VOXEL', voxel_size=vox, use_smooth_shade=True)), ('SMOOTH', dict(iterations=7, factor=.5))):
            m = o.modifiers.new(ty, ty)
            for a, b in kw.items(): setattr(m, a, b)
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; o.hide_render = o.hide_viewport = True; return o
    col_ = lambda n, c: stain(plain(n, c, .52, coat=.08, bump=.30, bscale=420, smudge=.7), n + 's', tuple(v * .38 for v in c), .8, noise_=60)
    XU = [plain('Xuong%d' % i, c, .50, coat=.10, bump=.30, bscale=420, smudge=.8) for i, c in enumerate(((.60, .47, .31), (.47, .33, .19), (.68, .57, .42), (.30, .20, .12)))]; f1 = (1, 1, 1)
    DUI = bone('Dui', [([(-.046, 0, 0), (-.030, 0, .001), (-.006, 0, .0015), (.022, 0, .001), (.046, 0, 0)], [.0082, .0050, .0034, .0031, .0044])], [((-.047, 0, .0030), .0082, (1, 1, .9)), ((-.046, .001, -.0045), .0070, f1), ((-.040, 0, .0075), .0038, (1.8, .7, 1)), ((.0475, .0034, 0), .0050, f1), ((.0475, -.0034, 0), .0050, f1)], XU[0])
    DUM = bone('DuiTren', [([(-.030, 0, 0), (-.014, 0, .0015), (.010, 0, .0018), (.030, 0, 0)], [.0056, .0039, .0038, .0056])], [((-.034, .001, .0046), .0050, f1), ((-.0325, 0, -.0036), .0058, f1), ((.0335, .0040, -.0010), .0058, f1), ((.0335, -.0040, -.0010), .0058, f1)], XU[1])
    CAN = bone('Canh', [([(-.028, 0, .001), (-.012, 0, 0), (.008, 0, -.001), (.028, 0, 0)], [.0070, .0040, .0033, .0050])], [((-.030, 0, .003), .0078, (1, .6, 1)), ((.030, 0, .0022), .0046, f1), ((.030, 0, -.0028), .0046, f1)], XU[2])
    CHAC = bone('ChacDoi', [([(0, 0, 0), (.012, 0, .0075), (.026, 0, .0135), (.041, 0, .0165)], [.0019, .0016, .0014, .0014]), ([(0, 0, 0), (.012, 0, -.0075), (.026, 0, -.0135), (.041, 0, -.0165)], [.0019, .0016, .0014, .0014])], [((-.004, 0, 0), .0034, (1.8, .5, 1)), ((.042, 0, .0168), .0019, f1), ((.042, 0, -.0168), .0019, f1)], XU[2], .0005)
    SUON = bone('Suon', [([(-.024, 0, 0), (-.012, 0, .0065), (.004, 0, .0085), (.018, 0, .0050), (.026, 0, -.0010)], [.0016, .0013, .0012, .0012, .0011])], [((-.0245, 0, -.0004), .0024, f1), ((.0262, 0, -.0012), .0015, f1)], XU[1], .0005)
    DOT = bone('Dot', [([(-.004, 0, 0), (.004, 0, 0)], [.0045, .0040])], [((0, 0, .0045), .0036, (1, .6, 1.2)), ((-.005, .003, 0), .0032, f1), ((.005, -.003, -.001), .0030, f1), ((0, .004, -.003), .0030, f1)], XU[3], .0005)
    big = [(DUI, .395, .012, 24, 0), (CHAC, .500, -.022, 160, 2), (DUM, .575, .024, -38, 1), (DUI, .670, -.012, 158, 2), (CAN, .455, -.045, 8, 0), (CHAC, .775, .020, 35, 0), (DUM, .800, -.034, 70, 0), (DUI, .905, .015, -20, 1)]; done_ = []
    for o, x, z, a, k in big: lay(o, (x, yat(x, z) - .0010, z), (q.uniform(0, 360) if o != CHAC else 0, a, q.uniform(-7, 7)), 1.0, XU[k]); done_.append((x, z, .030))
    for i in range(900):
        x, z = .235 + .74 * q.rand() ** .9, q.uniform(-.060, .050); o = (DUI, DUM, CAN, SUON, SUON, SUON, DOT, DOT, DOT, CAN, CHAC)[q.randint(11)]; r = {'Dui': .021, 'DuiTren': .016, 'Canh': .015, 'ChacDoi': .015, 'Suon': .011, 'Dot': .007}[o.name.split('.')[0]]
        if len(done_) > 118 or any(math.hypot(x - a, z - b) < (r + c) * .80 for a, b, c in done_): continue
        done_.append((x, z, r)); lay(o, (x, yat(x, z) + r * q.uniform(-.02, .13), z), (q.uniform(0, 360), q.uniform(0, 360), q.uniform(-20, 20)), q.uniform(.80, 1.08), XU[q.randint(4)])
    cr = [chunk('Vun%d' % i, 30 + i, [(0, (g, g * .985, g * .94)), (.42, (.23, .19, .15)), (.46, (.52, .47, .39)), (.55, (.10, .095, .09))], 5, (1, .8, .72)) for i, g in enumerate((.40, .32, .47))] + [chunk('Gach%d' % i, 40 + i, [(0, (.44, .15, .08)), (.45, (.55, .24, .14)), (.6, (.16, .07, .05))], 5, (1, .7, .8), 8) for i in range(2)]
    for o in cr: o.hide_render = True
    for i in range(520):
        x, z = (q.uniform(-.26, .21) if q.rand() < .72 else q.uniform(.2, 1.0)), q.uniform(-.066, .058); s = .0016 + .0105 * q.rand() ** 3.2; lay(cr[q.choice(5, p=(.30, .27, .27, .08, .08))], (x, yat(x, z) - s * q.uniform(-.25, .45), z), (q.uniform(0, 360), q.uniform(0, 360), q.uniform(0, 360)), s * q.uniform(.85, 1.2))
    PC = [plain('Nhua%d' % i, c, .38, coat=.3, smudge=.7) for i, c in enumerate(((.62, .035, .03), (.03, .36, .42), (.78, .76, .70), (.04, .12, .46), (.80, .46, .03), (.10, .36, .10)))]; n = 26
    for i in range(30):
        x, z = (q.uniform(.075, .270) if i < 23 else q.uniform(.3, .95)), q.uniform(-.055, .048); w, h = q.uniform(.010, .036), q.uniform(.006, .018); U, V = np.meshgrid(np.linspace(-w / 2, w / 2, n), np.linspace(-h / 2, h / 2, n)); o0 = U * 0 + i * 3.7
        o = field('Manh%d' % i, U + .16 * w * gn(V * 260, o0, o0, 3), .16 * w * fb(U * 75, o0, V * 75, 3, 5), V + .20 * h * gn(U * 260, o0, o0, 4), PC[(1, 0, 2, 3, 4, 5, 1, 2)[i % 8]]); o.modifiers.new('d', 'SOLIDIFY').thickness = .0006; o.location = (x, yat(x, z) - .0012, z); o.rotation_euler = [math.radians(a) for a in (q.uniform(-25, 25), q.uniform(0, 360), q.uniform(-25, 25))]
    cap = put(None, 'Nap'); lathe('Nap1', [(0, .0125), (.0115, .0125), (.0135, .0115), (.0142, .0), (.0130, .0), (.0124, .0105), (0, .0110)], PC[0], 72).parent = cap; boxes('Khia', [((.0012, .0011, .0100), (.0144 * math.cos(a), .0144 * math.sin(a), .0052), (0, 0, math.degrees(a))) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], PC[0]).parent = cap
    cap.location = (.185, yat(.185, .018) + .004, .018); cap.rotation_euler = [math.radians(a) for a in (78, 14, 9)]; tube('OngHut', [(.118, yat(.118, -.030) + .001, -.030), (.146, yat(.146, -.022) - .0012, -.022), (.172, yat(.172, -.012) + .0015, -.012)], .0030, PC[5])
    tubes('Day', [([(.205 + .0045 * k + .003 * math.sin(k * 1.3 + j), yat(.205 + .0045 * k, -.040 + .0022 * j) - .0008, -.040 + .0022 * j + .004 * math.sin(k * .8 + j * .5)) for k in range(12)], [.0006] * 12) for j in range(5)], 1.0, PC[3], 5)
    c, tg, fo = shot('static', 100, 5.6, (.045, -.90, .055), (.045, 0, -.004), focus=(.045, -.003, 0)); keys(c, 'location', [(0, (.045, -.90, .055)), (SEC, (.640, -.86, .045))]); keys(tg, 'location', [(0, (.045, 0, -.004)), (SEC, (.640, 0, -.003))]); keys(fo, 'location', [(0, (.045, -.003, 0)), (SEC, (.640, -.003, 0))])
done(OUT, 1536, 768)
