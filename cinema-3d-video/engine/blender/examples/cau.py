# Long Bien bridge, a century on: cau01 (sunset over the river) · cau02 (inside the truss) · cau03 (the painter's can) · cau04 (rust eats a rivet) · cau05 (a span lets go in the rain) · cau06 (the birds)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import bmesh
start(32); R = random.Random(4); NIGHT = SHOT in ('cau05', 'cau06'); nz = lambda p, s=1.0, k=0: noise.noise(Vector(p) * s + Vector((k, 0, 0))); L = 52.0; hh = lambda u: 4.6 + 10.4 * abs(2 * u - 1) ** 1.35; sm = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (x - a) / (b - a))))
if SHOT == 'cau01': light('golden', DAWN, rot=66, elev=6.5, azim=58, sun=8.5, k=2600, sky=.62, fill=.34, fog=.0024, air=(1.0, .86, .70), exposure=.10, falloff=14, g=.72)
if SHOT == 'cau02': light('golden', DAWN, rot=60, elev=13, azim=64, sun=17, k=3000, sky=.55, fill=.30, fog=.013, air=(1.0, .88, .74), exposure=.05, falloff=40, g=.62)
if SHOT == 'cau03': light('golden', DAWN, rot=60, elev=15, azim=64, sun=9, k=3200, sky=.70, fill=.50, fog=0, exposure=.15)
if SHOT == 'cau04': light('golden', DAWN, rot=60, elev=20, azim=250, sun=7, k=3600, sky=.60, fill=.22, fog=0, air=False, exposure=.2)
if NIGHT: light('moon', GREY, rot=150, elev=26, azim=52, sun=1.5, k=7600, sky=.045 if SHOT == 'cau05' else .10, fill=.05, tint=(.62, .82, 1.0), fog=.0022, air=(.55, .72, 1.0), exposure=.9, falloff=14, g=.6)
steel = lambda wet=.7: pbr('rust_coarse_01', 1.6, (.95, .72, .62), bump=.6, metal=.35, wet=wet, under=('rusty_metal_02', 1.2, .4))


def river(chop=.55, rain_=0.0, color=((.020, .016, .010), (.045, .032, .018)), rough=.08): return box('River', (900, 900, .02), (100, 200, 0), water(color=color, chop=chop, flow=(.9, 0), rain=rain_, rough=rough))


def bank(y=190, h=1.0, color=(.012, .016, .014), x0=-350, k=0):
    V = []
    for i in range(800): x = x0 + i * 2.4; h_ = h * (6 + 5 * nz((i * .06, k, 0)) + 3 * nz((i * .33, 4 + k, 0)) + 1.2 * nz((i * 1.1, 8 + k, 0))); V += [(x, y, -1), (x, y, h_)]
    return mesh('Bank', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(799)], plain('BankM', color, .95))


def snap_span(s, xc, seed=5):
    """Breaks a span at x = xc: every long member is cut where it crosses, its stub uneven and bent. s keeps the near part;
    returns the empty on the far pier that carries the rest."""
    rr = np.random.default_rng(seed); h = put(None, s.name + 'b'); h.location = s.location + Vector((L, 0, 0))
    for o in [o for o in s.children if o.type == 'MESH']:
        me = o.data; n = len(me.vertices); V = np.empty(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); E = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); lab = np.arange(n)
        while True:
            a = np.minimum(lab[E[:, 0]], lab[E[:, 1]]); q = lab.copy(); np.minimum.at(q, E[:, 0], a); np.minimum.at(q, E[:, 1], a)
            if (q == lab).all(): break
            lab = q
        lo = np.full(n, 1e9); hi = np.full(n, -1e9); np.minimum.at(lo, lab, V[:, 0]); np.maximum.at(hi, lab, V[:, 0]); mid = (lo + hi) / 2; cut = xc + np.clip(rr.normal(0, 1.1, n), -2.1, 2.1); lo, hi, mid, cut = (x[lab] for x in (lo, hi, mid, cut)); long_ = (hi - lo > 1.5) & (lo < cut) & (hi > cut)
        right = V[:, 0] > mid; A, B = np.zeros((n, 3)), np.zeros((n, 3)); ca, cb = np.zeros(n), np.zeros(n)
        np.add.at(A, lab[~right], V[~right]); np.add.at(ca, lab[~right], 1); np.add.at(B, lab[right], V[right]); np.add.at(cb, lab[right], 1)
        d = B / np.maximum(cb, 1)[:, None] - A / np.maximum(ca, 1)[:, None]; d = d[lab]; d = d / np.where(np.abs(d[:, :1]) < 1e-6, 1, d[:, :1])
        for side in (0, 1):
            W = V.copy(); over = long_ & ((V[:, 0] > cut) if not side else (V[:, 0] < cut)); W[over] -= d[over] * (V[over, 0] - cut[over])[:, None]
            bend = np.stack([np.zeros(n), rr.normal(0, .22, n), rr.uniform(-.75, .2, n)], 1)[lab]; W[over] += bend[over]; keep = long_ | ((mid <= cut) if not side else (mid > cut)); W[:, 0] -= L * side
            m2 = me.copy(); m2.vertices.foreach_set('co', W.ravel()); bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context='VERTS'); bm.to_mesh(m2); bm.free()
            if side: p = put(m2, o.name + 'b'); p.parent = h
            else: near = m2
        o.data = near
    bpy.context.view_layer.update(); return h


def scraps(at, t0, mat, n=16, seed=4, spread=(5, 3, 2.5)):
    """Torn members that come down with a breaking span: each its own piece, turning as it falls, gone into the river."""
    rr = random.Random(seed)
    for i in range(n):
        ln = rr.uniform(.8, 3.6); B = []; beam(B, (-ln / 2, 0, 0), (ln / 2, 0, 0), rr.uniform(.12, .26), rr.uniform(.10, .2), 0); o = beams('Manh%d' % i, B, mat); p = Vector(at) + Vector((rr.gauss(0, spread[0]) * .5, rr.gauss(0, spread[1]) * .7, rr.uniform(0, spread[2] * 2))); v = Vector((rr.gauss(0, 1.6), rr.gauss(-.4, 1.4), rr.uniform(-.5, 1.6))); t1 = t0 + rr.uniform(0, .35); w = [rr.uniform(-3, 3) for _ in range(3)]; r0 = [rr.uniform(-.4, .4), rr.uniform(-.5, .5), rr.uniform(-1.5, 1.5)]
        o.scale = (0, 0, 0); keys(o, 'scale', [(0, (0, 0, 0)), (t1 - .02, (0, 0, 0)), (t1, (1, 1, 1)), (SEC, (1, 1, 1))], ease=0)
        T = [t1 + k * .07 for k in range(26)]; keys(o, 'location', [(t, tuple(p + v * (t - t1) + Vector((0, 0, -4.9 * (t - t1) ** 2)))) for t in T], ease=0); keys(o, 'rotation_euler', [(t, tuple(r0[j] + w[j] * (t - t1) for j in range(3))) for t in T], ease=0)


def vines(spans, big=(2.2, 4.5), n=2600, seed=3, reach=1.0, ys=(-2.8, 2.8), to=None, ks=(0, 12)):
    """Creeper on the iron: thick at the piers and at deck height, thinning out as it climbs, hanging in ropes under the deck."""
    old = set(bpy.data.objects); rr = random.Random(seed); P = []; tops = []; lf = leaf_mat('DayLeo', (.040, .085, .016), (.11, .16, .035)); src = [leaf_spray('Leo%d' % k, lf, 16, .085, .45, k + 11, .8) for k in range(5)]
    for o in src: o.hide_render = o.hide_viewport = True
    while len(P) < n:
        i = rr.choice(spans); k = rr.randint(*ks); u = k / 12; y = rr.choice(ys); d = abs(2 * u - 1); g = .5 + .9 * nz((i * 3.1 + k * .7, y, seed)); top = hh(u) * reach * max(0, g) * (.25 + .75 * d)
        if g < .25: continue
        q = rr.random()
        if q < .55: z = rr.random() ** 1.5 * top; p = Vector((i * L + u * L + rr.gauss(0, .16), y + rr.gauss(0, .16), 9 + z))
        elif q < .85: p = Vector((i * L + u * L + rr.gauss(0, 1.5), y + rr.gauss(0, .2), 9 + rr.gauss(.05, .16)))
        else:
            p = Vector((i * L + u * L + rr.gauss(0, 1.3), y * rr.choice((1, 1.88)) + rr.gauss(0, .15), 8.7)); ln = rr.uniform(.6, 4.5) * g
            for j in range(int(ln * 7)): P.append((p + Vector((rr.gauss(0, .06), rr.gauss(0, .06), -j / 7)), Vector((rr.gauss(0, .3), rr.gauss(0, .3), -1)).normalized()))
            tops.append(tuple(p))
        P.append((p, Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(.4, .5))).normalized()))
    scatter(P, src, big, .6, 40, seed, 'DayLeo'); curtain(tops[:160], plain('DayM', (.05, .04, .025), .8), 2, (1.0, 5.0), .012, seed, .2, 'DayTreo')
    if to:
        bpy.context.view_layer.update(); I_ = to.matrix_world.inverted()
        for o in [o for o in bpy.data.objects if o not in old and o not in src]: o.parent = to; o.matrix_parent_inverse = I_
    return src


def rails(spans):
    B = []; st = pbr('rust_coarse_01', .7, (.62, .47, .40), bump=.5, metal=.4)
    for i in spans:
        for y in (-.5, .5): beam(B, (i * L, y, 9.255), (i * L + L, y, 9.255), .125, .022); beam(B, (i * L, y, 9.32), (i * L + L, y, 9.32), .018, .12); beam(B, (i * L, y, 9.392), (i * L + L, y, 9.392), .068, .035)
    return beams('Ray', B, st)


def peel(name, u0, u1, v0, v1, step, f, at, mat, thr=.10, soft=.10, curl=.012, th=.0007):
    """Old paint as a real skin: a sheet with holes where f(u, v) > thr, its edges lifting and curling off the metal. at(u, v, h) -> point h metres off the surface."""
    n, m = int((u1 - u0) / step), int((v1 - v0) / step); U = lambda i, j: (u0 + i * step, v0 + j * step); F_ = [[f(*U(i, j)) for i in range(n + 1)] for j in range(m + 1)]; V = []
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = U(i, j); q = max(0, (F_[j][i] - (thr - soft)) / soft); V.append(at(u, v, .0012 + curl * min(1.3, q) ** 2.2 * (.35 + 1.3 * abs(nz((u * 9, v * 9, 3)))) + .0009 * nz((u * 40, v * 40, 7))))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n) if max(F_[j][i], F_[j][i + 1], F_[j + 1][i], F_[j + 1][i + 1]) < thr]
    kept = [max(F_[j][i], F_[j][i + 1], F_[j + 1][i], F_[j + 1][i + 1]) < thr for j in range(m) for i in range(n)]; e_ = step * .5
    for j in range(1, m):
        for i in range(1, n):
            near = [kept[(j - 1) * n + i - 1], kept[(j - 1) * n + i], kept[j * n + i - 1], kept[j * n + i]]
            if any(near) and not all(near):                                        # slide the edge onto the true contour: no saw teeth
                u, v = U(i, j); gu, gv = (f(u + e_, v) - f(u - e_, v)) / step, (f(u, v + e_) - f(u, v - e_)) / step; g2 = gu * gu + gv * gv + 1e-6; k = (thr - F_[j][i]) / g2; du, dv = gu * k, gv * k; ln = math.hypot(du, dv); c_ = min(1, .95 * step / max(ln, 1e-9)); V[j * (n + 1) + i] = Vector(V[j * (n + 1) + i]) + (Vector(at(u + du * c_, v + dv * c_, 0)) - Vector(at(u, v, 0)))
    o = mesh(name, V, F, mat, True); s = o.modifiers.new('day', 'SOLIDIFY'); s.thickness = th; s.offset = 1; return o


def bristle(pos, mat, w=.050, t=.016, ln=.055, n=420, seed=1, up=Vector((1, 0, 0)), side=Vector((0, 1, 0)), sag=.2):
    rr = random.Random(seed); nn = up.cross(side); Q = []
    for i in range(n):
        a, b = rr.uniform(-.5, .5), rr.uniform(-.5, .5); p = Vector(pos) + side * a * w + nn * b * t; c = round(a * 5) / 5; l_ = ln * rr.uniform(.80, 1.05); e_ = Vector(pos) + side * (c * w * 1.12) + nn * b * t * .5 + up * l_ - nn * sag * l_; Q.append(([p, p.lerp(e_, .5) + nn * .001, e_], [.0007, .0008, .0004]))
    return tubes('Long', Q, 1.0, mat, 4)


if SHOT in ('cau01', 'cau02', 'cau05', 'cau06'):
    S, rust = long_bien(7, mat=steel(.7 if NIGHT else .12))

if SHOT == 'cau01':
    river(.50, color=((.045, .030, .016), (.10, .066, .034)), rough=.06); bank(150, 1.0, (.030, .034, .022)); bank(270, 1.5, (.05, .05, .04), k=5)
    # one span was bombed and mended with a plain low girder: the skyline of the real bridge is not regular
    for c in list(S[3].children):
        if c.name.startswith('Span'): c.hide_render = True
    B = []
    for y in (-2.4, 2.4):
        beam(B, (3 * L, y, 8.9), (4 * L, y, 8.9), .4, .5, 1); beam(B, (3 * L, y, 11.4), (4 * L, y, 11.4), .35, .35, 1)
        for k in range(16): beam(B, (3 * L + k * L / 16, y, 9 if k % 2 else 11.4), (3 * L + (k + 1) * L / 16, y, 11.4 if k % 2 else 9), .2, .2)
    for k in range(9): beam(B, (3 * L + k * L / 8, -5.4, 8.8), (3 * L + k * L / 8, 5.4, 8.8), .3, .4)
    beams('NhipVa', B, rust); vines((0, 1, 2, 3, 4), (3.0, 6.0), 7000, 3, .75)
    f = lambda x, y: .9 * sm(-y, 47, 60) + 2.6 * sm(-y, 60, 110) + .35 * nz((x, y, 0), .16) + .08 * nz((x, y, 5), .9) - .35 * (1 - sm(-y, 44, 50)); gd = ground('Bai', -30, 110, -100, -40, 200, f, pbr('brown_mud_leaves_01', 2.6, (.60, .50, .38), bump=1.0, moss=.3, wet=.2)); bpy.context.view_layer.update()
    gr = protos('grass_medium_01'); near = lambda p, m: p.y < -48 and nz(p, .22, 2) > -.35 and (p - Vector((29, -76, p.z))).length > 2.2; scatter(surface_points([gd], 4200, 5, None, near), gr, (1.6, 3.8), .25, 12, 5, 'Lau'); scatter(surface_points([gd], 5200, 15, None, lambda p, m: near(p, m) and 22 < p.x < 58 and p.y < -52), gr, (1.4, 3.4), .25, 12, 15, 'LauGan')
    scatter(surface_points([gd], 260, 8, None, lambda p, m: p.y < -49 and nz(p, .3, 8) > .05 and (p - Vector((29, -76, p.z))).length > 5), protos('nettle_plant'), (1.2, 2.2), .3, 10, 8, 'Gai'); [model('shrub_03', (x, y, f(x, y) - .1), r, s) for x, y, r, s in ((37.5, -62, 30, 1.5), (22, -58, 140, 2.0), (52, -58, 240, 1.8), (17, -66, 80, 1.6), (62, -66, 300, 1.7))]
    # a mast tree and a branch hold the sides of the frame
    lf = leaf_mat('LaBo', (.030, .060, .014), (.13, .16, .03)); bk = pbr('japanese_camphor_bark', .6, (.30, .27, .22), bump=.9); fig_crown((56.5, -66.5, 4.6), 6.5, 5.5, bk, lf, 9500, 9, lean=(.25, .1), r0=.20, size=.10); tubes('ThanBo', [([(55.6, -67, .6), (55.9, -66.9, 2.6), (56.5, -66.5, 4.8)], [.34, .27, .22])], 1.0, bk, 10)
    birds((165, -20, 27), (40, 20, 6), 70, (-7, 1, .6), span=.8, beat=3.0, t0=1.0); birds((95, -30, 16), (14, 10, 4), 14, (-6, 3, .5), span=.7, beat=2.6, t0=1.2, seed=9)
    shot('crane', 32, 4.0, (28, -78, 3.1), (128, 0, 12.5), 6.5, focus=(110, 0, 13))

if SHOT == 'cau02':
    river(.5, color=((.045, .030, .016), (.10, .066, .034))); bank(150, 1.0, (.030, .034, .022)); rails(range(0, 7)); vines((0, 1), (.9, 2.4), 9000, 5, .95); rr = random.Random(12)
    P = []
    while len(P) < 900:
        x = rr.uniform(9, 90); y = rr.choice((rr.gauss(-1.05, .22), rr.gauss(1.05, .22), rr.gauss(0, .16), rr.gauss(0, 1.2)))
        if abs(abs(y) - .5) < .10 or nz((x * .35, y * 1.2, 4)) < -.12: continue
        P.append((x, y, 9.14))
    scatter(P[::2], protos('grass_medium_01'), (.45, 1.15), .3, 14, 5, 'CoRay'); scatter(P[1::2], protos('weed_plant_02'), (.45, 1.0), .3, 14, 7, 'DaiRay'); scatter([p for i, p in enumerate(P) if i % 9 == 0], protos('nettle_plant'), (.6, 1.1), .3, 14, 6, 'GaiRay'); [model('fern_02', (x, y, 9.12), r, s) for x, y, r, s in ((14.6, 1.6, 20, .9), (17.8, -1.7, 100, 1.1), (23, 1.5, 200, 1.2), (30, -1.6, 300, 1.2))]
    for x, y, r, s in ((27, 2.3, 30, 1.0), (36, -2.2, 160, 1.3), (47, 2.2, 80, 1.5)): model('shrub_03', (x, y, 9.0), r, s)
    scatter([(rr.uniform(9, 40), rr.uniform(-2.6, 2.6), 9.26) for _ in range(700)], [leaf_spray('LaKho%d' % k, plain('LaKho', (.20, .11, .035), .7), 2, .06, .05, k + 3, .2) for k in range(3)], (.8, 1.6), .1, 60, 9, 'LaKho')
    # mended after the war: straight new members and bolted plates, once painted grey, among the old laced iron
    B = []; k_ = L / 12; [beam(B, (x0, y, z0), (x1, y, z1), .34, .30) for x0, x1, y, z0, z1 in ((5 * k_, 6 * k_, 2.8, 13.6, 13.6), (6 * k_, 6 * k_, 2.8, 9, 13.6), (5 * k_, 6 * k_, 2.8, 9.2, 13.4), (7 * k_, 7 * k_, -2.8, 9, 14.0), (7 * k_, 8 * k_, -2.8, 9.2, 14.8))]
    pt = pbr('rusty_painted_metal', 1.0, (.72, .78, .76), bump=.6, sat=.6, grime=.4); beams('Moi', B, pt); bl = []
    for x, y, z, w, h in ((5 * k_, 2.62, 13.3, .9, .8), (6 * k_, 2.62, 13.4, .9, .9), (6 * k_, 2.62, 9.5, 1.0, .9), (7 * k_, -2.62, 9.5, 1.0, .9), (7 * k_, -2.62, 13.8, .9, .9)):
        boxes('BanMa', [((w, .03, h), (x, y, z))], pt); bl += [((.05, .05, .05), (x + (i - 2) * w / 5.2, y - .03 * (1 if y > 0 else -1), z + (j - 2) * h / 5.2), None) for i in range(5) for j in range(5)]
    boxes('BuLong', [b[:2] for b in bl], rust); birds((62, 0, 13), (10, 3, 2.5), 16, (-7, .3, .5), span=.32, beat=7, t0=1.6, seed=4); motes((14, 0, 11), (10, 5, 3), 420, (.002, .005), strength=1.0, drift=.10)
    shot('push', 24, 4.0, (8.0, -.32, 10.35), (30, .25, 11.4), 5.2, focus=(20, 0, 10.6))

if SHOT == 'cau03':
    S, rust = long_bien(3, mat=steel(.1)); river(.5, color=((.045, .030, .016), (.10, .066, .034))); bank(150, 1.0, (.030, .034, .022)); rails((0, 1, 2)); vines((1,), (1.0, 2.2), 2600, 5, .6, (2.8,))
    X0, Y0, Z0 = 65.0, -2.99, 9.078; mt = pbr('rust_coarse_01', .42, (.80, .60, .47), bump=.9, metal=.15, rough=(.12, .9), grime=.45); pa = pbr('white_plaster_02', .5, (.36, .43, .40), bump=.35, rough=(-.05, .7), grime=.55, streaks=.5); pb = plain('SonKho', (.34, .41, .385), .42, smudge=.5, bump=.25, bscale=60)
    # the post: an iron box with plates and rivets, its last coat of paint coming off in curls
    bev(box('Tru', (.40, .36, 2.6), (X0, Y0 + .18, Z0 + 1.2), mt), .006); bev(box('NepT', (.09, .016, 2.6), (X0 - .155, Y0 - .008, Z0 + 1.2), mt), .003); bev(box('NepP', (.09, .016, 2.6), (X0 + .155, Y0 - .008, Z0 + 1.2), mt), .003); bev(box('BanMa', (.62, .020, .30), (X0, Y0 - .012, Z0 + .12), mt), .004)
    f = lambda u, v: .55 * nz((u * 3.0, v * 2.2, 1)) + .32 * nz((u * 8, v * 7, 5)) + .16 * nz((u * 22, v * 20, 9)) + .10 * sm(-v, -.55, 0) - .02
    peel('SonGiua', X0 - .108, X0 + .108, Z0 + .28, Z0 + 1.3, .0032, f, lambda u, v, h: (u, Y0 - h, v), pa, .06, .13, .020); g_ = lambda k: lambda u, v: f(u + k, v * 1.1 + k)
    for x in (-.155, .155): peel('SonNep', X0 + x - .043, X0 + x + .043, Z0 + .28, Z0 + 1.3, .0032, g_(x * 9), lambda u, v, h: (u, Y0 - .016 - h, v), pa, .05, .12, .016)
    peel('SonMa', X0 - .30, X0 + .30, Z0 + .0, Z0 + .262, .0034, g_(4.4), lambda u, v, h: (u, Y0 - .022 - h, v), pa, .02, .12, .017); peel('SonHong', Y0 + .01, Y0 + .34, Z0 + .28, Z0 + 1.3, .005, g_(7.7), lambda u, v, h: (X0 + .20 + h, u, v), pa, .05, .12, .016)
    dm = lathe('Dinh', [(.0165, 0), (.0160, .004), (.0135, .0085), (.0085, .0118), (0, .0128)], mt, 20); dp = lathe('DinhSon', [(.0170, 0), (.0165, .0045), (.0138, .0090), (.0088, .0122), (0, .0133)], pa, 20); rr = random.Random(5); pts = [(X0 + x, Y0 - .016, Z0 + .33 + k * .085) for x in (-.155, .155) for k in range(13)] + [(X0 + x * .083, Y0 - .022, Z0 + z) for x in range(-3, 4) for z in (.04, .13, .22)]
    for p in pts: s_ = dp if f(p[0], p[2]) < .0 else dm; o = put(s_.data, 'dinh'); o.location = p; o.rotation_euler = (math.radians(90), rr.uniform(0, 6), 0)
    dm.hide_render = dp.hide_render = True
    # flakes that already fell
    fl = []
    for k in range(7): V, F = grid(-1, 1, -1, 1, 6, 6, lambda x, y: (x * (1 + .3 * nz((k, y, 1))), y * (1 + .3 * nz((k, x, 4))), .45 * x * x + .10 * nz((x, y, k)))); o = mesh('Vay%d' % k, V, F, pa, True); s = o.modifiers.new('d', 'SOLIDIFY'); s.thickness = .06; o.hide_render = o.hide_viewport = True; fl.append(o)
    scatter([(X0 + rr.gauss(.05, .28), Y0 - .03 - abs(rr.gauss(0, .16)), Z0 + .004) for _ in range(420)], fl, (.004, .016), None, 40, 5, 'Vay')
    dk = pbr('chipped_concrete', .9, (.56, .53, .47), bump=.9, grime=.5, moss=.45); boxes('MatCau', [((1.10, 2.36, .06), (X0 - 1.32 + k * 1.13, Y0 - 1.22, Z0 - .032)) for k in range(4)], dk)
    # the can: dried grey skin over rust, runs down the side, a wire handle, the brush left standing in it for good
    cx, cy = X0 + .365, Y0 - .24; pr = [(.0, .0), (.083, .0), (.085, .004), (.085, .185), (.0885, .188), (.0885, .194), (.084, .196), (.081, .192), (.081, .150), (.0, .147)]; seg = 160; prof = []
    for a_, b_ in zip(pr, pr[1:]): m_ = max(1, int((Vector(a_) - Vector(b_)).length / .004)); prof += [(a_[0] + (b_[0] - a_[0]) * k / m_, a_[1] + (b_[1] - a_[1]) * k / m_) for k in range(m_)]
    prof.append(pr[-1]); V, mk = [], []
    for j, (r_, z_) in enumerate(prof):
        for i in range(seg):
            a = i / seg * 6.28318; run = .19 - .030 - .13 * max(0, nz((math.cos(a) * 3.2, math.sin(a) * 3.2, 2)) + .15) - .05 * max(0, nz((math.cos(a) * 9, math.sin(a) * 9, 6))); out_ = r_ > .0825; m_ = (1 if z_ > run else 0) if out_ else (1 if z_ > .12 else 0); dent = -.006 * max(0, nz((math.cos(a) * 1.4, math.sin(a) * 1.4, z_ * 9 + 4))) if r_ > .05 else 0; bulge = .0016 * m_ + (.0035 if out_ and 0 < z_ - run < .010 else 0); q = r_ + dent + bulge; V.append((q * math.cos(a), q * math.sin(a), z_)); mk.append(m_)
    n_ = len(prof); can = mesh('Lon', V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n_ - 1) for i in range(seg)], None, True); paintv(can, 'son', mk); can.data.materials.append(stain(pbr('rusty_metal_02', .30, (.92, .72, .58), bump=.8, metal=.35), 'son', (.34, .41, .385), .45)); can.location = (cx, cy, Z0); can.rotation_euler = (0, 0, .6)
    hd = [(cx + .088 * math.cos(a) * 1.0, cy + .088 * math.sin(a), Z0 + .176) for a in (2.75, 5.89)]; m_ = (Vector(hd[0]) + Vector(hd[1])) / 2; tube('Quai', [hd[0], (hd[0][0] - .012, hd[0][1] - .05, Z0 + .150), (m_.x - .05, m_.y - .118, Z0 + .112), (m_.x + .03, m_.y - .122, Z0 + .110), (hd[1][0] + .008, hd[1][1] - .05, Z0 + .148), hd[1]], .0021, rust, 8, smooth=True)
    wd = plain('GoCan', (.30, .165, .075), .62, smudge=.6, bump=.35, bscale=40); d_ = Vector((.55, .16, .82)).normalized(); p0 = Vector((cx - .035, cy, Z0 + .150)); side = Vector((-.28, .96, 0)).normalized()
    hb = tubes('CanCo', [([tuple(p0 + d_ * t) for t in (.055, .075, .10, .15, .20, .235, .245)], [.017, .015, .0095, .0115, .0125, .0095, .004])], 1.0, wd, 16); fe = tubes('DaiCo', [([tuple(p0 + d_ * t) for t in (.018, .062)], [.0185, .0175])], 1.0, pbr('rusty_metal_02', .2, (.85, .75, .68), bump=.5, metal=.7), 20); bristle(p0 + d_ * .020, pb, .034, .026, .045, 420, 3, -d_, side, .05)
    # the sleepers behind it: adzed timber gone grey, seated on the girders (the kit's concrete blocks read as boxes)
    go = pbr('worn_planks', .42, (.40, .33, .27), bump=1.2, rough=(.25, .7), grime=.6, moss=.12); r3 = random.Random(8)
    for o in {o.data: o for o in bpy.data.objects if o.name.startswith('Deck')}.values():
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.y) < 1.45], context='VERTS'); bm.to_mesh(o.data); bm.free()
    for k in range(int(L / .62)):
        x_ = L + .3 + k * .62
        V, F = [], []; n_, le = 12, r3.uniform(2.35, 2.62); w_, h_ = r3.uniform(.20, .235), r3.uniform(.145, .165); rr2 = [(-1, -1), (-.86, 1), (-.4, 1.05), (.1, .97), (.5, 1.04), (.88, 1), (1, .72), (1, -1)]
        for i in range(n_ + 1):
            for a, b in rr2: q = Vector((x_, i, a * 3 + b)); V.append((a * w_ / 2 + .010 * nz(q, 1.1), (i / n_ - .5) * le + .014 * nz(q, 2.3, 5) * (i in (0, n_)), b * h_ / 2 + .009 * nz(q, 1.4, 9)))
        m_ = len(rr2); F = [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n_) for j in range(m_)] + [tuple(range(m_)), tuple(range(n_ * m_ + m_ - 1, n_ * m_ - 1, -1))]
        o = bev(mesh('TaVet', V, F, go), .008); o.location = (x_, 0, 9.165); o.rotation_euler = (0, r3.gauss(0, .012), r3.gauss(0, .03))
    # a scraper and a wire brush, dropped where the hand let go
    sx, sy = X0 + .10, Y0 - .30; q = put(None, 'Cao'); old = set(bpy.data.objects); V, F = grid(0, .075, -.032, .032, 10, 8, lambda x, y: (x, y * (.42 + .58 * min(1, x / .05)), .004 + .010 * (1 - x / .075) ** 2)); o = mesh('LuoiCao', V, F, pbr('rusty_metal_02', .2, (.78, .62, .52), bump=.7, metal=.5), True); s = o.modifiers.new('d', 'SOLIDIFY'); s.thickness = .0012; tubes('CanCao', [([(0, 0, .014), (-.02, 0, .015), (-.06, 0, .015), (-.105, 0, .015), (-.115, 0, .015)], [.010, .012, .0145, .0125, .005])], 1.0, wd, 12)
    for o in set(bpy.data.objects) - old: o.parent = q
    q.location = (sx, sy, Z0); q.rotation_euler = (0, 0, math.radians(208))
    scatter([(X0 + rr.uniform(-.55, 1.0), Y0 - .08 - rr.random() ** 2 * .9, Z0) for _ in range(30)], protos('moss_01'), (.10, .24), None, 10, 5, 'Reu'); scatter([(X0 - .20 + k * .012 + rr.gauss(0, .05), Y0 - .035 + rr.gauss(0, .01), Z0) for k in range(5)] + [(X0 + .82 + rr.gauss(0, .09), Y0 + rr.gauss(-.10, .05), Z0) for k in range(7)], protos('grass_medium_01'), (.22, .42), None, 14, 5, 'Co')
    scatter([(X0 + rr.uniform(-.6, 1.2), Y0 - rr.uniform(.06, 1.0), Z0 + .006) for _ in range(34)], [leaf_spray('LaKho%d' % k, plain('LaKho', (.23, .12, .035), .7), 1, .05, .01, k + 3, .2) for k in range(3)], (.7, 1.3), .1, 60, 9, 'LaKho')
    lamp('AREA', (X0 - 1.6, Y0 - 2.6, Z0 + 1.9), (X0 + .2, Y0, Z0 + .4), 26, 6800, 1.6, volume=0, name='Troi'); motes((X0 + .3, Y0 - .6, Z0 + .4), (1.4, 1.0, .8), 220, (.0004, .0010), strength=1.2, drift=.03)
    shot('truck', 50, 2.8, (X0 + .22, Y0 - 1.72, Z0 + .42), (X0 + .10, Y0 - .05, Z0 + .205), .36, focus=(cx - .02, cy - .06, Z0 + .17))

if SHOT == 'cau04':
    # a hand's breadth of gusset plate: rust in layers, a row of rivets, one hole already through
    W, H = .56, .36; T0 = 3.3; n = 520; m = int(n * H / W); V = []; HO, SA, MO = [], [], []; riv = [(-.196 + i * .078 + (.039 if j % 2 else 0), -.070 + j * .070) for j in range(3) for i in range(6)]; lost = (riv[8][0], riv[8][1]); hole = (.052, -.045)
    for j in range(m + 1):
        for i in range(n + 1):
            x, z = W * (i / n - .5), H * (j / m - .5); a = nz((x * 7, z * 9, 1)) + .5 * nz((x * 17, z * 20, 4)) + .22 * nz((x * 45, z * 50, 8)); k = a * 5.5; fl_ = math.floor(k); lay = fl_ + sm(k - fl_, .84, 1.0); r1 = math.hypot((x - hole[0]) * 1.0, (z - hole[1]) * 1.35) + .012 * nz((x * 40, z * 40, 2)) + .006 * nz((x * 110, z * 110, 6)); thin = 1 - sm(r1, .022, .075); y = -.0016 * lay - .0006 * nz((x * 160, z * 160, 3)) - .0003 * nz((x * 400, z * 400, 5)) + .0065 * thin; near = min(math.hypot(x - p[0], z - p[1]) for p in riv); y += .0012 * math.exp(-((near - .019) / .0035) ** 2)
            V.append((x, y, z)); HO.append(r1); SA.append(min(1, max(0, .55 * thin + .5 * (k - fl_ > .70) * (k - fl_ < .97) + math.exp(-((near - .019) / .003) ** 2) * .8))); MO.append(max(0, min(1, (a - .10) * 2.6)) * (1 - thin * .6))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n) if min(HO[j * (n + 1) + i], HO[(j + 1) * (n + 1) + i + 1]) > .021]
    ring = {}
    for q in F:
        for a in range(4): ek = tuple(sorted((q[a], q[(a + 1) % 4]))); ring[ek] = ring.get(ek, 0) + 1
    for v_ in {a for ek, c in ring.items() if c == 1 for a in ek}:
        x, y, z = V[v_]; i_, j_ = v_ % (n + 1), v_ // (n + 1)
        if 0 < i_ < n and 0 < j_ < m:
            gx, gz = (HO[v_ + 1] - HO[v_ - 1]) * n / W / 2, (HO[v_ + n + 1] - HO[v_ - n - 1]) * m / H / 2; k = (.021 - HO[v_]) / (gx * gx + gz * gz + 1e-6); d_ = Vector((gx * k, 0, gz * k)); d_ *= min(1, .001 / max(d_.length, 1e-9)); V[v_] = (x + d_.x, y, z + d_.z)
    base = pbr('rust_coarse_01', .30, (.58, .41, .33), bump=1.0, metal=.12, rough=(.16, .85)); mt = stain(stain(base, 'moi', (.40, .155, .045), .92, amount=.45, noise_=.9), 'sau', (.030, .014, .009), .95, amount=.85, new=False, noise_=.5)
    pl = mesh('Ban', V, F, mt, True); paintv(pl, 'sau', SA); paintv(pl, 'moi', MO); s = pl.modifiers.new('d', 'SOLIDIFY'); s.thickness = .0030; s.offset = -1
    # what is left of the paint
    pa = pbr('white_plaster_02', .25, (.40, .47, .44), bump=.5, rough=(-.05, .7), grime=.5); Yp = lambda x, z: -.0016 * ((lambda k: math.floor(k) + sm(k - math.floor(k), .72, 1.0))((nz((x * 7, z * 9, 1)) + .5 * nz((x * 17, z * 20, 4)) + .22 * nz((x * 45, z * 50, 8))) * 5.5))
    peel('Son', -W / 2, W / 2, -H / 2, H / 2, .0016, lambda u, v: .30 - .85 * (nz((u * 5 + 2, v * 6, 21)) * .8 + nz((u * 16, v * 18, 25)) * .4 + .10 + .9 * (-u - .02) + .5 * v), lambda u, v, h: (u, Yp(u, v) - .0008 - h, v), pa, .10, .14, .010, .0005)
    rr = random.Random(3); mr = stain(pbr('rust_coarse_01', .07, (.86, .62, .50), bump=2.2, metal=.30, rough=(.10, .8)), 'sau', (.030, .014, .009), .95, amount=.9); mp = stain(stain(pbr('white_plaster_02', .10, (.36, .43, .40), bump=.6, rough=(-.1, .7), grime=.7), 'moi', (.20, .085, .035), .92, amount=1.0, noise_=.6), 'sau', (.030, .014, .009), .95, amount=.8, new=False, noise_=.5); heads = []
    for q, (x, z) in enumerate(riv):
        prof = [(.0178, -.004), (.0178, .0006), (.0174, .0024), (.0156, .0046), (.0120, .0064), (.0066, .0074), (.0, .0077)]; seg = 48; V = []; M_ = []; fine = [(a_[0] + (b_[0] - a_[0]) * k / 5, a_[1] + (b_[1] - a_[1]) * k / 5) for a_, b_ in zip(prof, prof[1:]) for k in range(5)] + [prof[-1]]
        for r_, h_ in fine:
            for i in range(seg):
                a = i / seg * 6.28318; p = Vector((r_ * math.cos(a), h_, r_ * math.sin(a))); b_ = nz((p.x * 90 + q * 5, p.y * 90, p.z * 90)); eat = max(0, b_ - .15) * (.0050 if q % 4 == 1 else .0022); V.append((p.x * (1 - eat * 20), -(h_ - eat + .0005 * nz((p.x * 380, h_ * 380, p.z * 380 + q))), p.z * (1 - eat * 20))); M_.append(min(1, max(0, b_ * 2.2)))
        o = mesh('Dinh%d' % q, V, [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(len(fine) - 1) for i in range(seg)] + [tuple(range(seg))], mp if q in (1, 3, 9, 10, 12, 15, 17) else mr, True); paintv(o, 'sau', M_); paintv(o, 'moi', [min(1, max(0, (nz((v[0] * 70 + q * 3, v[1] * 70, v[2] * 70)) + .35 * nz((v[0] * 260, v[1] * 260 + q, v[2] * 260)) - v[2] * 26 - .12) * 7 + .5)) for v in V]); y_ = Yp(x, z); o.location = (x, y_, z); heads.append(o)
    lo = heads[8]; p0 = Vector(lo.location); lathe('Ho', [(.0092, 0), (.0088, .0016), (.0060, .0024), (.0, .0026)], stain(pbr('rusty_metal_04', .05, (.42, .36, .32), bump=1.4, metal=.55, rough=(.12, .8)), 'gay', (.10, .045, .022), .9, amount=.0), 40, loc=tuple(p0 + Vector((0, .0002, 0)))).rotation_euler = (math.radians(90), 0, 0); lathe('Vet', [(.0172, 0), (.0168, .0005), (.0092, .0006), (.0088, .0)], mr, 48, loc=tuple(p0 + Vector((0, .0001, 0)))).rotation_euler = (math.radians(90), 0, 0)
    vay = []
    for k in range(6): V, F = grid(-1, 1, -1, 1, 7, 7, lambda x, y: (x * (1 + .35 * nz((k, y * 1.6, 1))), y * (1 + .35 * nz((k, x * 1.6, 4))), .38 * (x + .2) ** 2 + .16 * nz((x * 1.5, y * 1.5, k)))); o = mesh('Vay%d' % k, V, F, mr, True); paintv(o, 'sau', [min(1, .25 + .6 * abs(v[0])) for v in V]); s = o.modifiers.new('d', 'SOLIDIFY'); s.thickness = .10; o.hide_render = o.hide_viewport = True; vay.append(o)
    Q = []
    while len(Q) < 420:
        x, z = rr.uniform(-W / 2, W / 2), rr.uniform(-H / 2, H / 2); k = (nz((x * 7, z * 9, 1)) + .5 * nz((x * 17, z * 20, 4)) + .22 * nz((x * 45, z * 50, 8))) * 5.5; k -= math.floor(k)
        if .74 < k < .97 and min(math.hypot(x - p[0], z - p[1]) for p in riv) > .020: Q.append((Vector((x, Yp(x, z) - .0006, z)), Vector((rr.gauss(0, .45), -1, rr.gauss(.1, .45))).normalized()))
    scatter(Q, vay, (.0016, .0062), .9, 25, 5, 'VayGi')
    def drop(t):
        if t < T0: k = max(0, (t - T0 + .55) / .55); return p0 + Vector((0, -.0016 * k * k, -.0010 * k * k)), (14 * k * k + (1.2 * math.sin(t * 70) * k), 0, 0)
        u = t - T0; return p0 + Vector((.012 * u, -.0016 - .10 * u, -.001 - 4.9 * u * u)), (14 + 420 * u, 60 * u, 40 * u)
    bake(lo, drop, 60); fm = [ico('Vun%d' % k, 1, 1, .7, k, mr, (1, .35, .8)) for k in range(5)]
    for o in fm: paintv(o, 'sau', [rr.random() * .5 for _ in o.data.vertices]); o.hide_render = True
    for i in range(150):
        t1 = T0 - .25 + rr.expovariate(1.3) if i % 3 else rr.uniform(0, SEC); s0 = p0 + Vector((rr.gauss(0, .008), -.004, rr.gauss(-.010, .006))) if i % 3 else Vector((hole[0] + rr.gauss(0, .012), .001, hole[1] + rr.gauss(.01, .01))); v = Vector((rr.gauss(0, .035), -rr.uniform(.01, .07), rr.uniform(-.02, .05))); o = put(fm[i % 5].data, 'vun'); sz = .0005 + .0016 * rr.random() ** 3; w_ = [rr.uniform(-900, 900) for _ in range(3)]; tm = 1.4 * sz ** .0
        for t in [k / 30 for k in range(int(SEC * 30) + 2)]:
            u = min(.6, max(0, t - t1)); o.scale = (sz,) * 3 if 0 < t - t1 < .6 else (0, 0, 0); o.location = s0 + v * u + Vector((0, 0, -4.2 * u * u)); o.rotation_euler = [math.radians(a * u) for a in w_]
            for c in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(c, frame=1 + t * FPS)
    # behind: the river's glow, far out of focus, and the light that comes through the hole
    bk = box('Sau', (3, .01, 2), (0, 1.4, 0), plain('SauM', (.62, .47, .36), .9, emit=.15)); bk.visible_shadow = False
    lamp('SPOT', (-.62, -.34, .30), (.02, 0, -.02), 5.5, 4200, .05, angle=50, volume=0, name='Quet'); lamp('AREA', (.5, -.8, -.1), (0, 0, 0), 1.0, 7200, .5, volume=0, name='Phu'); motes((0, -.10, 0), (.40, .16, .24), 90, (.00006, .00016), color=(1, .82, .62), strength=.7, drift=.012)
    shot('push', 100, 5.6, (.115, -.92, -.055), (.008, 0, -.012), .13, focus=(lost[0], -.010, lost[1]))

if NIGHT:
    river(.55, .9); bank()
if SHOT == 'cau05':
    # span 2 gives way in the middle: it sags, tears at one panel, and both halves swing down off their piers into the river
    s = S[2]; T0, HIT, XC = 2.42, 3.58, 28.2; far = snap_span(s, XC); vines((2,), (2.4, 5.0), 640, 7, .6, to=s, ks=(0, 5)); vines((2,), (2.4, 5.0), 420, 8, .6, to=far, ks=(8, 12)); vines((0, 1, 3), (2.4, 5.0), 2700, 3, .6)
    def ang(t, end, more, sag):
        a0 = .15 + sag * (min(t, T0) / T0) ** 2; q = max(0, min(t, HIT) - T0) / (HIT - T0); return a0 + (end - a0) * q ** 1.9 + (more * (1 - math.exp(-2.2 * (t - HIT))) if t > HIT else 0)
    tt = [q * SEC / 144 for q in range(145)]; keys(s, 'rotation_euler', [(t, (math.radians(-.13 * ang(t, 18.6, 2.6, 1.6)), math.radians(ang(t, 18.6, 2.6, 1.6)), 0)) for t in tt], ease=0)
    keys(far, 'rotation_euler', [(t, (math.radians(.16 * ang(t, 22.0, 3.0, 1.9)), math.radians(-ang(t, 22.0, 3.0, 1.9)), 0)) for t in tt], ease=0); scraps((104 + XC, 0, 8.6), T0 + .02, rust)
    splash((131.5, 0, 0), HIT, 7.5, 11, 420, 150); splash((125.5, -3, 0), HIT + .10, 5.5, 7, 260, 130, seed=9); splash((137.5, -2, 0), HIT + .16, 5.0, 6.5, 220, 120, seed=12)
    for k, (dx, dy, h_, r) in enumerate(((0, -1, 11, 4.2), (-8, -2, 7, 4.0), (7, 0, 8, 4.0))):
        o = steam((131.5 + dx, dy, 0), h_, r * .6, r, density=.11, speed=5.0, color=(.8, .92, 1), swirl=2.5); z = o.location.z; keys(o, 'location', [(HIT, (o.location.x, o.location.y, -h_)), (HIT + .7, (o.location.x, o.location.y, z)), (HIT + 1.5, (o.location.x, o.location.y, z)), (SEC, (o.location.x, o.location.y, z - .5 * h_))], ease=0)
    fl = lamp('AREA', (70, -95, 55), (128, 0, 9), 1, 6800, 34, volume=.04, spec=.7, name='Lightning')
    for t_, v in ((0, 1), (2.25, 1), (2.38, 9), (2.57, 2.5), (2.76, 7), (3.35, 1.4), (5.05, 1.1), (5.12, 2.9), (5.25, 1.4), (5.33, 2.4), (5.8, 1.1), (SEC, 1)): fl.data.energy = 60000 * v; fl.data.keyframe_insert('energy', frame=int(t_ * 60))
    # the moon's shadow maps drew a hard-edged block into the mist: a twin without shadow lights the air instead
    k_ = next(o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'); a_ = k_.copy(); a_.data = k_.data.copy(); a_.name = 'TrangSuong'; bpy.context.scene.collection.objects.link(a_); k_.data.volume_factor = 0; a_.data.use_shadow = False; a_.data.diffuse_factor = a_.data.specular_factor = a_.data.transmission_factor = 0
    birds((120, -6, 21), (34, 10, 7), 90, (-10, -5, 2.0), span=.75, t0=1.45); rain((22, 22, 14), (98, -23.6, 0), 14000, wind=9, strength=.32, alpha=.30); rain((90, 40, 30), (125, 0, 0), 9000, wind=9, strength=.10, alpha=.22)
    shot('truck', 24, 2.8, (92, -37, 1.5), (134, 0, 10.5), 1.8, focus=(128, 0, 9))
if SHOT == 'cau06':
    # the span is in the river; everything that slept on the sandbank goes up at once
    far = snap_span(S[2], 28.2); vines((2,), (2.4, 5.0), 640, 7, .6, to=S[2], ks=(0, 5)); vines((2,), (2.4, 5.0), 420, 8, .6, to=far, ks=(8, 12)); S[2].rotation_euler = (math.radians(-2.8), math.radians(21), 0); far.rotation_euler = (math.radians(4), math.radians(-24.8), 0); vines((0, 1, 3), (2.4, 5.0), 2700, 3, .6); f = lambda x, y: 1.1 * sm(-y, 14, 24) + .25 * nz((x, y, 0), .2) + .05 * nz((x, y, 5), 1.1) - .3; gd = ground('Bai', 60, 150, -60, -10, 120, f, pbr('brown_mud_03', 2.0, (.35, .32, .28), bump=1.0, wet=.8, puddle=.5)); bpy.context.view_layer.update()
    ok = lambda p, m: p.y < -17 and nz(p, .25, 2) > -.2 and (p - Vector((101, -34, p.z))).length > 1.8; scatter(surface_points([gd], 2600, 5, None, ok), protos('grass_medium_01'), (1.4, 3.6), .25, 14, 5, 'Lau'); scatter(surface_points([gd], 120, 8, None, ok), protos('nettle_plant'), (1.2, 2.2), .3, 10, 8, 'Gai')
    fl = lamp('AREA', (60, 60, 70), (118, -5, 14), 1, 7200, 40, volume=.10, spec=.6, name='Lightning')
    for t_, v in ((0, 3), (.10, 1), (.34, 1), (.37, 10), (.41, 3), (.45, 8), (.62, 1.3), (1, 1)): fl.data.energy = 60000 * v; fl.data.keyframe_insert('energy', frame=1 + int(t_ * SEC * 60))
    birds((122, -14, 1), (13, 6, 2), 230, (-3, -3.5, 8.5), span=.42, beat=6.0, t0=.75, seed=3); birds((108, -24, .5), (6, 4, 1.2), 90, (1.5, 1.5, 8.0), span=.36, beat=7.0, t0=.88, seed=5); birds((140, 4, 12), (18, 8, 5), 160, (-8, -4, 4.5), span=.45, beat=5.5, t0=1.02, seed=8)
    rain((16, 16, 14), (105, -26, 0), 9000, wind=6, strength=.32, alpha=.28); c, tg, fo = shot('static', 28, 2.8, (101, -36, 1.75), (120, -4, 12), focus=(118, -8, 12)); keys(tg, 'location', [(0, (121, -4, 9.5)), (SEC, (117, -5, 17.5))], ease=.2)
done(OUT, 1536, 768)
