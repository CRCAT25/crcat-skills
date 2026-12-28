# Ta Prohm: a sandstone gallery nobody kept for a few hundred years, with a tree standing on its roof. den01 (24 mm, push) · den02 (50 mm, down the doorway)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32)
light('jungle', SUNNY, rot=60, elev=50, azim=122, sun=27, k=4700, sky=.80, fill=.40, fog=.0070, exposure=.06, falloff=9)
rn = random.Random(11); nz = lambda p, s, k=0: noise.noise(Vector(p) * s + Vector((k * 3.1, k * 1.7, k)))
st = pbr('concrete_floor_damaged_01', 2.2, (1.50, 1.47, 1.26), bump=1.1, moss=.34, grime=.60, streaks=.85, sat=.38, rough=(.12, .9), mossy=(.055, .085, .022))
blk = lambda name, q, mat, b=.018: bev(boxes(name, q, mat), b)
cv = pbr('concrete_floor_damaged_01', 1.4, (1.62, 1.55, 1.32), bump=.7, moss=.30, grime=.8, streaks=.55, sat=.42, rough=(.12, .9), mossy=(.05, .08, .022))

# the section of the gallery: (y, z) from the ridge down to the plinth
R0, EAVE = 1.72, 3.32
def vault(u): a = u * math.pi / 2; return R0 - 2.05 * math.sin(a) ** .92, EAVE + 2.15 * math.cos(a) ** .80          # u 0 ridge … 1 eave
WIN = [(-6.9, .62), (-3.55, .62), (3.75, .62), (7.1, .62)]; DW, D0, D1 = .56, .55, 2.62
def hole(x, z, w=0): return (abs(x) < DW + .30 + w and D0 - .1 < z < D1 + .3) or any(abs(x - c) < h_ + w and 1.32 < z < 2.50 for c, h_ in WIN)
def wall(name, y, s, x0, x1, seed):
    q = []; r_ = random.Random(seed); z = .60; k = 0
    while z < 2.92:
        h_ = r_.uniform(.27, .36); h_ = min(h_, 2.95 - z) if 2.95 - z - h_ > .12 else 2.95 - z; x = x0 - r_.uniform(0, .5)
        while x < x1:
            w = r_.uniform(.45, 1.05); cx, cz = x + w / 2, z + h_ / 2; e_ = [b for b in [(-DW - .3, DW + .3, D0 - .1, D1 + .3)] + [(c - g, c + g, 1.32, 2.50) for c, g in WIN] if b[2] < cz < b[3]]
            for a, b, _, _ in e_:
                if x < a < x + w: w = a - x
                elif a <= x < b: w = 0; x = b; break
            if w > .06: q.append(((w - .014, .46, h_ - .012), (x + w / 2, y + s * (.23 + abs(r_.gauss(0, .014)) - (.05 if r_.random() < .06 else 0)), cz), (r_.gauss(0, .35), r_.gauss(0, .3), r_.gauss(0, .5))))
            x += max(w, .001)
        z += h_
    return blk(name, q, st)
GONE = lambda x, u: x < -7.4 + 1.3 * nz((u * 3, 1, 2), 1) + 1.6 * u                             # the roof has fallen in on the left
def roof(s, seed):
    q = []; r_ = random.Random(seed); n = 11
    for i in range(n):
        (y0, z0), (y1, z1) = vault(i / n), vault((i + 1) / n); a = math.degrees(math.atan2(z0 - z1, y0 - y1)); L = math.hypot(y0 - y1, z0 - z1); x = -13 - r_.uniform(0, .5)
        while x < 14:
            w = r_.uniform(.55, 1.0)
            if not GONE(x + w / 2, i / n) and r_.random() > .015 and not (s > 0 and i >= 8 and abs(x + w / 2) < 1.05):
                y, z = (y0 + y1) / 2, (z0 + z1) / 2; d_ = abs(r_.gauss(0, .016)); q.append(((w - .012, L + .05, .30), (x + w / 2, y if s > 0 else 3.44 - y, z - .10 - d_), (s * (a) + r_.gauss(0, .8), r_.gauss(0, .5), r_.gauss(0, .5))))
            x += w
    return blk('Mai', q, st)
F_ = wall('Tuong', 0, 1, -13, 14, 3); B_ = wall('TuongSau', 3.44, -1, -13, 14, 5); R_ = roof(1, 7); R2 = roof(-1, 8)
rib = []                                                                                        # half-round tiles carved along the vault: Khmer roofs copy timber ones
for k in range(74):
    x = -12.6 + k * .36; P_ = [vault(u / 16) for u in range(17)]; pts = [(x, y - .02, z + .055) for (y, z), u in zip(P_, range(17)) if not GONE(x, u / 16) and not (abs(x) < 1.15 and u > 8)]
    if len(pts) > 3 and rn.random() > .07: a_ = rn.randrange(0, 3); rib.append((pts[a_:len(pts) - rn.randrange(0, 2)], None))
RB = tubes('Ngoi', rib, .075, st, 5)
def moulding(name, prof, x0, x1, s=1, y=0, seg=.9, seed=2, skip=None):
    """A carved string course: one profile of (out, z) cut into stones."""
    V, F, r_ = [], [], random.Random(seed); x = x0
    while x < x1:
        w = r_.uniform(.7, 1.3) * seg; j = r_.gauss(0, .010); dz = r_.gauss(0, .006)
        if not (skip and skip(x + w / 2)):
            m_ = 14
            for i in range(m_ + 1):
                xx = x + .007 + (w - .014) * i / m_
                for a, z in prof: V.append((xx, y - s * (a + j + .012 * nz((xx * 3, z * 9, seed), 1)), z + dz + .010 * nz((xx * 4, z * 5, seed + 3), 1)))
            b = len(V) - (m_ + 1) * len(prof); k = len(prof); F += [(b + i * k + q, b + (i + 1) * k + q, b + (i + 1) * k + q + 1, b + i * k + q + 1) for i in range(m_) for q in range(k - 1)] + [tuple(b + q for q in range(k)), tuple(b + m_ * k + q for q in range(k))[::-1]]
        x += w
    o = mesh(name, V, F, cv, False); return o
CORN = [(-.2, 2.90), (.05, 2.92), (.05, 2.97), (.11, 3.00), (.14, 3.05), (.13, 3.10), (.20, 3.12), (.24, 3.17), (.25, 3.23), (.33, 3.26), (.36, 3.31), (.36, 3.38), (.28, 3.41), (-.2, 3.42)]
PLIN = [(-.2, .62), (.10, .61), (.12, .56), (.20, .54), (.24, .48), (.24, .42), (.18, .39), (.17, .32), (.25, .28), (.33, .24), (.34, .16), (.40, .13), (.42, .02), (.42, -.2), (-.2, -.25)]
door_ = lambda x: abs(x) < .95
C_ = moulding('Gio', CORN, -13, 14, seed=4, skip=lambda x: x < -9.6); PL = moulding('Be', PLIN, -13, 14, seed=5, skip=door_); moulding('Gio2', CORN, -13, 14, -1, 3.44, seed=6); moulding('Be2', PLIN, -13, 14, -1, 3.44, seed=9, skip=door_)
blk('Chop', [((.20, .16, .34 * rn.uniform(.75, 1.1)), (-6.2 + i * .30, R0, 5.62), (rn.gauss(0, 2), rn.gauss(0, 3), 0)) for i in range(66) if rn.random() > .28 and not -.9 < -6.2 + i * .30 < 2.8], st, .05)

def carve(x, z, k=0):
    """Leaf scrolls the way Khmer lintels wear them: rows of spirals with a stem between."""
    u = x / .20 + k * 3.1; v = z / .20; row_ = math.floor(v); u += .5 * (row_ % 2); cx, cz = u - math.floor(u) - .5, v - row_ - .5; r_ = math.hypot(cx, cz); a = math.atan2(cz, cx) * (1 if (math.floor(u) + row_) % 2 else -1)
    s = .5 + .5 * math.sin(a * 1.0 + r_ * 21); rim = math.exp(-((r_ - .44) / .07) ** 2); return .75 * max(s * (r_ < .42), rim) + .25 * (.5 + .5 * math.sin(a * 7 + r_ * 9))
def slab(name, x0, x1, z0, z1, y, f, th=.24, step=.0125, inside=None):
    """A carved face standing proud of the wall; inside(x, z) cuts its outline."""
    n, m = max(2, int((x1 - x0) / step)), max(2, int((z1 - z0) / step)); V, F = grid(x0, x1, z0, z1, n, m, lambda x, z: (x, y - f(x, z), z))
    if inside: F = [q for q in F if inside(sum(V[i][0] for i in q) / 4, sum(V[i][2] for i in q) / 4)]
    ring = {}
    for q in F:
        for a in range(4): ek = (q[a], q[(a + 1) % 4]); ring[ek] = 1
    b = len(V); V += [(v[0], y + th, v[2]) for v in V]; F += [(a, a + b, c + b, c) for a, c in ring if (c, a) not in ring]; return mesh(name, V, F, cv, True)
worn = lambda x, z, k: max(0, min(1, .75 + 1.1 * nz((x, z, k), 1.7) + .4 * nz((x, z, k), 6)))
DOOR = []
for s in (-1, 1):
    DOOR.append(slab('Tru', *sorted((s * DW, s * (DW + .30))), .42, D1, -.34, lambda x, z: .020 * (abs(((abs(x) - DW) * 20) % 2 - 1) < .55) + .006 * nz((x, z, s), 4) + .012 * carve(x, z, 5) * worn(x, z, 3) * (.10 < abs(x) - DW < .20), .5))
    DOOR.append(slab('Tru2', *sorted((s * (DW + .52), s * (DW + .92))), .42, D1 + .02, -.42, lambda x, z: .034 * carve(x, z, s) * worn(x, z, 1) * (.05 < abs(x) - DW - .52 < .35) + .03 * (.02 < abs(x) - DW - .52 < .38), .5))
    pr = []; z = .55
    while z < D1 - .02: g = (z - .55) % .36; pr.append((.075 + .026 * (g < .05) + .038 * (.05 <= g < .09) + .022 * (.09 <= g < .13) + .012 * math.sin(z * 90) * (g > .2), z)); z += .013
    c_ = lathe('CotTron', [(.0, .55)] + pr + [(.0, D1)], cv, 16, (s * (DW + .41), -.46, 0)); DOOR.append(c_)
DOOR.append(slab('Lanh', -1.06, 1.06, D1 - .02, D1 + .56, -.56, lambda x, z: .060 * carve(x, z - D1, 1) * worn(x, z, 7) + .05 * math.exp(-((z - D1 - .27 - .07 * math.cos(x * 5.2)) / .05) ** 2) + .07 * math.exp(-(x * x + (z - D1 - .28) ** 2) / .02), .5))
arch = lambda x: D1 + .66 + 1.10 * max(0, 1 - (abs(x) / 1.16) ** 2.1) ** .62
DOOR.append(slab('Tran', -1.24, 1.24, D1 + .56, D1 + 1.90, -.50, lambda x, z: (.055 * carve(x, z, 2) * worn(x, z, 4) if z < arch(x) - .22 else .10 + .035 * abs(math.sin(math.atan2(z - D1 - .4, x) * 17)) + .02 * carve(x, z, 9)) + .16 * math.exp(-((x / .16) ** 2 + ((z - D1 - .98) / .26) ** 2)), .55, inside=lambda x, z: z < arch(x) + .07 * abs(math.sin(math.atan2(z - D1 - .4, x) * 17)) - .22 * max(0, nz((x, z, 1), 1.6))))
DOOR.append(blk('Bac', [((1.72, 2.4, .20), (0, .75, .44)), ((2.3, .50, .20), (0, -.72, .26)), ((2.7, .46, .20), (.05, -1.15, .08), (0, 1.5, 1)), ((1.12, .5, .30), (0, .22, D1 + .15)), ((1.12, .5, .30), (0, 3.2, D1 + .15))], st, .03)); blk('TruSau', [((.30, .5, 2.4), (s * (DW + .15), 3.2, 1.6)) for s in (-1, 1)], st, .02)
box('San', (27, 3.0, .3), (.5, 1.72, .42), st)
for c, h_ in WIN:                                                                               # false windows: turned stone balusters
    blk('KhungCua', [((2 * h_ + .30, .30, .14), (c, .02, 1.32)), ((2 * h_ + .30, .30, .14), (c, .02, 2.50)), ((.14, .30, 1.2), (c - h_ - .04, .02, 1.9)), ((.14, .30, 1.2), (c + h_ + .04, .02, 1.9)), ((2 * h_, .1, 1.2), (c, .42, 1.9))], cv, .015); pr = [(.0, 1.38)]; z = 1.38
    while z < 2.44: g = (z - 1.38) % .265; pr.append((.058 + .030 * (g < .04) + .042 * (.04 <= g < .07) + .022 * (.07 <= g < .10) + .010 * math.sin(math.pi * (g - .1) / .165) * (g >= .1), z)); z += .0125
    lost = rn.randrange(0, 5)
    for i in range(5):
        if i != lost or c > 5: lathe('ConTien', pr + [(.0, 2.44)], cv, 20, (c - h_ + .13 + i * (2 * h_ - .26) / 4, .10, 0))

# ground: leaf litter over old paving, blocks that came down
H_ = lambda x, y: .10 * nz((x, y, 1), .35) + .035 * nz((x, y, 4), 1.2) + .55 * math.exp(-((x + 9.5) ** 2 / 9 + (y + .6) ** 2 / 3)) - .02
gd = ground('Dat', -16, 17, -16, 14, 190, H_, pbr('forest_leaves_03', 2.4, (.80, .66, .48), bump=1.0, sat=.8, puddle=.03, moss=.16)); bpy.context.view_layer.update()
mesh('Xa', [(-130, 13.5, .0), (130, 13.5, .0), (130, 150, .0), (-130, 150, .0)], [(0, 1, 2, 3)], pbr('forest_leaves_03', 3.5, (.5, .5, .42), bump=.8, sat=.7))
q = []
for i in range(9):
    for j in range(9):
        x, y = -5.4 + i * 1.22 + rn.gauss(0, .05), -1.75 - j * .82 + rn.gauss(0, .04)
        if nz((x, y, 7), .45) > -.18 and rn.random() > .12: q.append(((1.17 * rn.uniform(.9, 1), .78, .16), (x, y, H_(x, y) - .035 + rn.gauss(0, .015)), (rn.gauss(0, 2.2), rn.gauss(0, 2.2), rn.gauss(0, 1.5))))
PV = blk('LatSan', q, st, .025); q = []
for i in range(64):
    x, y = (rn.gauss(-9.0, 1.7), rn.gauss(-1.0, 1.0)) if i < 40 else (rn.uniform(-7, 11), rn.uniform(-4.2, -1.1))
    if abs(x) < 1.9 and y > -6 or (i >= 40 and -4.5 < x < .5): continue
    q.append(((rn.uniform(.5, 1.0), rn.uniform(.36, .55), rn.uniform(.28, .40)), (x, y, H_(x, y) + .12 + (.42 * rn.random() if i < 34 and abs(x + 9) < 1.6 else 0)), (rn.gauss(0, 16), rn.gauss(0, 16), rn.uniform(0, 180))))
RK = blk('DaDo', q, st, .035)

# the tree: pale roots poured over the roof like wax, split by the doorway
bk = pbr('eucalyptus_bark', 1.9, (2.15, 2.00, 1.62), bump=1.0, sat=.55, moss=.30, grime=.75, streaks=.55, rough=(.10, .85), mossy=(.07, .10, .035)); TX, TY = .85, R0
SEC_ = [(TY, 6.2), (1.45, 5.72), (.95, 5.42), (.45, 4.98), (.02, 4.40), (-.28, 3.80), (-.47, 3.36), (-.52, 2.90), (-.40, 2.35), (-.34, 1.70), (-.42, 1.05), (-.62, .58), (-1.05, .26), (-1.75, .10), (-2.7, .03), (-3.9, -.05), (-5.2, -.22)]
def cat(P, t):
    t = max(0, min(len(P) - 1.0001, t)); i = int(t); f = t - i; p = [Vector(P[max(0, min(len(P) - 1, i + k))]) for k in (-1, 0, 1, 2)]; return .5 * (2 * p[1] + (p[2] - p[0]) * f + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * f * f + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * f ** 3)
S3 = [(0, y, z) for y, z in SEC_]
def flow(xa, xw, xg, r, end=16.0, seed=0, a=0.0, wob=.11):
    """One big root: xa where it leaves the trunk, xw where it runs down the wall, xg where it reaches on the ground."""
    pts, rad = [], []; n = 120
    for i in range(n + 1):
        t = a + (end - a) * i / n; p = cat(S3, t); d = (cat(S3, t + .05) - cat(S3, t - .05)); d.normalize(); nm = Vector((0, d.z, -d.y)); nm = nm if nm.y < 0 or nm.z > 0 else -nm
        k = sm_(t, .0, 7.0); g = sm_(t, 10.5, 16); x = (xa + (xw - xa) * k ** .75) + (xg - xw) * g ** 1.3 + wob * math.sin(math.pi * min(1, t / 11)) * nz((t * .55, seed, 1), 1) * 2.2 + .07 * nz((t * 1.5, seed, 5), 1)
        q_ = r * (1.30 - .30 * sm_(t, 0, 4)) * (1 - .30 * sm_(t, 5, 11)) * (1 + .22 * math.exp(-((t - 11.6) / .9) ** 2)) * (1 - .80 * sm_(t, 12.0, end)) * (1 + .16 * nz((t * .9, seed, 9), 1)); pts.append((x + p.x, p.y + nm.y * q_ * .55, p.z + nm.z * q_ * .55)); rad.append(max(.018, q_))
    return pts, rad
def sm_(x, a, b): x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x)
RT = [flow(.35, -1.32, -2.6, .215, 15.6, 1), flow(1.2, 1.38, 2.7, .235, 16, 2), flow(.10, -1.95, -4.3, .155, 15, 3), flow(1.45, 2.02, 4.6, .170, 15.4, 4), flow(-.05, -2.75, -5.4, .125, 14.6, 5), flow(1.6, 2.95, 5.6, .185, 15.8, 6), flow(-.15, -4.45, -7.2, .150, 15, 7), flow(1.75, 4.75, 8.2, .130, 14.5, 8), flow(.0, -5.5, -7.9, .085, 13.6, 9), flow(1.7, 6.0, 9.0, .105, 14.2, 10), flow(.55, -1.55, -1.7, .10, 14.2, 11), flow(1.1, 1.70, 2.0, .11, 14.6, 12), flow(1.35, 2.45, 3.4, .10, 14, 13), flow(.2, -3.4, -4.6, .08, 13.6, 14), flow(.7, .15, .2, .13, 5.7, 15), flow(.5, -.65, -1.0, .10, 6.6, 16), flow(1.0, .85, 1.0, .12, 6.4, 17)]
bk_side = lambda P: [(x, 2 * R0 - y, z) for x, y, z in P]
RT += [(bk_side(p), r) for p, r in (flow(.3, -1.8, -3, .2, 14, 21), flow(1.3, 2.2, 3.4, .22, 14, 22), flow(1.6, 4.2, 6, .16, 14, 23), flow(.0, -4, -6, .14, 14, 24))]
V, F = [], []; n, m = 72, 70                                                                    # trunk: flutes run down into the roots
for j in range(m + 1):
    z = 4.95 + 13 * (j / m) ** 1.5; h_ = z - 4.95
    for i in range(n): a = i / n * 6.2832; fl = .5 + .5 * math.cos(a * 7 + .25 * h_ + 1.2 * nz((h_ * .3, 1, 1), 1)); w = (.62 - .012 * h_) * (1 + .13 * nz((math.cos(a) * 1.4, math.sin(a) * 1.4, h_ * .3), 1)) + (.10 + .75 * math.exp(-h_ / .75)) * fl ** 1.6; V.append((TX + .035 * h_ + w * 1.15 * math.cos(a), TY - .02 * h_ + w * math.sin(a), z))
F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)] + [tuple(range(n))[::-1], tuple(m * n + i for i in range(n))]
tr = mesh('Than', V, F, bk, True); rt = to_mesh(tubes('ReTo', RT, 1.0, bk, 8)); bpy.context.view_layer.update()
with bpy.context.temp_override(active_object=tr, selected_editable_objects=[tr, rt], selected_objects=[tr, rt], object=tr): bpy.ops.object.join()
u = tr.modifiers.new('lien', 'REMESH'); u.mode = 'VOXEL'; u.voxel_size = .034; u.use_smooth_shade = True; u = tr.modifiers.new('muot', 'SMOOTH'); u.factor = .5; u.iterations = 9
nt = bpy.data.textures.new('GoGhe', 'CLOUDS'); nt.noise_scale = .22; u = tr.modifiers.new('ghe', 'DISPLACE'); u.texture = nt; u.strength = .035; u.mid_level = .5; u.texture_coords = 'GLOBAL'
SO = [F_, R_, C_, PL, gd] + DOOR[-3:]; roots(SO + [tr], [(x, vault(.55)[0] - .05, vault(.55)[1] + .12) for x in (-5.2, -4.0, -3.1, -2.3, -1.4, -.7, .2, 1.1, 1.9, 2.8, 3.7, 4.9, 6.2)], bk, n=3, seed=5, length=9.5, r0=.034, wander=.75, fork=.075, name='ReNho', spread=.4)

# forest
G_ = [(-8.4, 8.0, .7, 17, 8), (7.4, 9.0, .8, 18, 12), (-2.6, 12.5, .6, 17, 15), (3.6, 15, .7, 18, 21), (13.0, 6.5, .8, 18, 25), (-14.5, 5, .8, 18, 31)]; fb = bark(tint=(.34, .31, .26), moss=.75); gs = [giant(x, y, r, h_, s, fb) for x, y, r, h_, s in G_]
for i in range(46): o = gs[i % 6].copy(); bpy.context.scene.collection.objects.link(o); o.location = (rn.uniform(-1, 1) * (26 + 22 * i / 46) - G_[i % 6][0], 19 + 42 * i / 46 - G_[i % 6][1], 0)
backwoods(17, 66, 60, 7, z=-.3); leaf = leaf_mat(); crown, sp = fig_crown((TX + .4, TY - .2, 14.5), 5.0, 8, fb, leaf, 5000, 4, r0=.26, size=.11); can = []
while len(can) < 8500:
    p = Vector((rn.uniform(-18, 22), rn.uniform(-16, 20), rn.uniform(11, 16)))
    if nz(p, .19, 5) > .05 + .16 * (abs(p.x - 6) < 6 and p.y < 0): can.append((p, Vector((rn.gauss(0, .5), rn.gauss(0, .5), 1)).normalized()))
scatter(can, sp, (1.6, 3.2), .6, 40, 6, 'Tan')
for x, y, s, r in ((-10.5, 1.8, 1.0, 30), (10.8, -1.6, 1.0, 260), (11.6, 4.8, 1.6, 80), (-12.5, -3.0, 1.2, 40)): model('tree_small_02', (x, y, H_(x, y) - .2), r, s, pick='small_02_LOD1')
rootfree = bvh([tr]); free = lambda p: (lambda h_: h_[0] is None or h_[3] > .10)(rootfree.find_nearest(p, 1))
clear = lambda p, m: p.y < -.5 and free(p) and not (abs(p.x) < 1.1 and p.y > -5)
scatter(surface_points([gd], 620, 3, None, lambda p, m: clear(p, m) and nz(p, .5, 3) > .02), protos('fern_02'), (.35, .95), .2, 14, 2, 'Fern'); dye(protos('grass_medium_01', 'LOD0'), (.95, 1.2, .60), 1.05, 1.8); scatter(surface_points([gd, PV], 1500, 5, (.8, 1), lambda p, m: clear(p, m) and nz(p, .6, 8) > .08), protos('grass_medium_01', 'LOD0'), (.35, .9), .3, 14, 1, 'Co')
scatter(surface_points([R_, C_], 170, 9, (.35, 1), lambda p, m: free(p)), protos('fern_02'), (.22, .55), .5, 18, 12, 'DuongXi'); scatter(surface_points([R_, C_, PL], 300, 19, (.4, 1), lambda p, m: free(p)), protos('grass_medium_01', 'LOD0'), (.3, .7), .4, 18, 13, 'CoMai')
lt = leaf_mat('LaKho', (.30, .17, .06), (.24, .15, .07)); dl = []
for k in range(5): o = leaf_spray('LaRung%d' % k, lt, 1, .10, .02, k + 2, .2, .5); o.hide_render = o.hide_viewport = True; dl.append(o)
scatter(surface_points([PV, RK, gd, tr] + DOOR[-1:], 5200, 21, (.75, 1), lambda p, m: p.y < .2 and p.z < 1.2), dl, (.7, 1.5), .9, 25, 14, 'LaRung')
motes((0, -3, 2.6), (9, 5, 5), 300, r=(.0010, .0028))
if SHOT == 'den01': shot('push', 24, 4.0, (-2.9, -9.2, 1.35), (.35, 0, 3.05), 1.3, focus=(0, -.4, 2.0))
if SHOT == 'den02':
    c, tg, fo = shot('static', 50, 3.2, (1.55, -7.4, 3.55), (0, 0, 3.05), focus=(0, -.45, 2.2)); keys(c, 'location', [(0, (1.55, -7.4, 3.65)), (SEC, (1.35, -7.3, 1.75))]); keys(tg, 'location', [(0, (.05, 0, 3.25)), (SEC, (0, 0, 1.70))])
done(OUT, 1536, 768)
