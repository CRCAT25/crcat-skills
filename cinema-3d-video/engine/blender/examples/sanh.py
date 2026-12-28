# The lobby of an apartment block, twenty years on: Vàng's grandchildren live here now (sanh01)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32); rn = random.Random(4); nz = lambda p, s=1.0, k=0: noise.noise(Vector(p) * s + Vector((k, 0, 0))); X0, X1, Y0, Y1, Z, ZC = -5.4, 5.4, -8.4, 9.0, 4.3, 3.35
light('jungle', SUNNY, rot=110, leak=True, air=False, elev=34, azim=72, sun=13, k=4500, sky=1.0, fill=.7, exposure=.72, soft=.9)
flo = pbr('large_floor_tiles_02', 1.5, (.84, .72, .54), bump=1.2, rough=(.04, .95), grime=1.0, puddle=.24, wet=.85, moss=.10, sat=.8, coat=.05); con = pbr('concrete_floor_damaged_01', 2.0, (1.05, 1.0, .92), bump=.8, grime=.6, streaks=.6, moss=.12, sat=.5)
wal = pbr('worn_mossy_plasterwall', 2.6, (1.0, .97, .86), bump=.8, grime=.45, streaks=.7, moss=.14, sat=.75); steel = pbr('rusty_metal_02', 1.2, (.75, .74, .72), bump=.4, metal=.8, rough=(-.1, .9), sat=.5); rust = pbr('rust_coarse_01', .6, (.9, .8, .7), bump=.8); green = pbr('rusty_painted_metal', .8, (.42, .60, .60), bump=.5)
fz = lambda x, y: .012 * nz((x * .6, y * .6, 2), 1) + .10 * max(0, (x - 3.6) / 1.8) ** 1.6 * (.6 + .5 * nz((x, y, 5), .8)); gd = ground('San', X0, X1 + .6, Y0, Y1, 90, fz, flo)
box('Lung', (X1 - X0 + .4, .3, Z), (0, Y1 + .15, Z / 2), wal); box('Trai', (.3, Y1 - Y0, Z), (X0 - .15, (Y0 + Y1) / 2, Z / 2), wal); box('Truoc', (X1 - X0, .3, Z), (0, Y0 - .15, Z / 2), wal); box('SanTren', (X1 - X0 + .8, Y1 - Y0, .3), (.2, (Y0 + Y1) / 2, Z + .15), con)
for y in (-8.0, -4.6, -1.2, 2.2, 5.6, 9.0): box('Cot', (.55, .55, Z), (X1, y, Z / 2), con, .03); box('Dam', (X1 - X0, .35, .45), (0, y, Z - .22), con, .02)
box('DamBien', (.4, Y1 - Y0, .75), (X1 + .05, (Y0 + Y1) / 2, Z - .37), con, .02)
# what is left of the glass front: frames, a few panes, teeth along the edges
fr = [((.06, .08, 3.5), (X1, y0 + q * 3.4, 1.75), (0, rn.uniform(-3, 3), 0)) for y0 in (-8, -4.6, -1.2, 2.2, 5.6) for q in (.36, .68) if rn.random() < .8]; boxes('Khung', fr + [((.06, 2.8, .07), (X1, y0 + 1.7, z)) for y0 in (-8, -4.6, 2.2, 5.6) for z in (.06, 2.5)], steel)
gl = plain('Kinh', (.80, .95, .90), .06, transmission=1.0, ior=1.45, smudge=.9); V, F = [], []
for y0 in (-4.6, -1.2, 2.2, 5.6):
    for k in range(16):
        s = rn.choice((-1, 1)); z = rn.uniform(.1, 2.4); y = y0 + (.32 if s > 0 else 3.08); l = rn.uniform(.1, .55); a_ = len(V); V += [(X1, y, z), (X1, y, z + rn.uniform(.15, .5)), (X1, y + s * l, z + rn.uniform(-.1, .4))]; F.append((a_, a_ + 1, a_ + 2))
o = mesh('Kinh', V, F, gl); o.visible_shadow = False
# the hung ceiling: a grid of thin rails, half its boards gone, some hanging by a corner, more on the floor
bd = pbr('white_plaster_02', 1.5, (.92, .86, .74), bump=.5, grime=.95, streaks=.0, sat=.8); G = .61; T_ = []; D_ = []; hole = lambda x, y: nz((x * .42, y * .42, 8), 1) + .20 * (x > 2.4) - .16
for i in range(17):
    for j in range(28):
        x, y = X0 + .3 + G * i, Y0 + .3 + G * j; h = hole(x, y)
        if h < .02: T_.append(((G - .02, G - .02, .014), (x, y, ZC + rn.uniform(0, .008)), (rn.uniform(-1, 1), rn.uniform(-1, 1), 0)))
        elif h < .09: a_ = rn.uniform(35, 88); T_.append(((G - .02, G - .02, .014), (x, y + .3 - .3 * math.cos(math.radians(a_)), ZC - .3 * math.sin(math.radians(a_))), (a_, 0, rn.uniform(-9, 9))))
        elif rn.random() < .45: D_.append((x + rn.gauss(0, .3), y + rn.gauss(0, .3)))
boxes('TranThach', T_, bd); boxes('VunTran', [((rn.uniform(.15, .6), rn.uniform(.12, .5), .014), (x, y, fz(x, y) + .012 + .02 * rn.random()), (rn.uniform(-5, 5), rn.uniform(-5, 5), rn.uniform(0, 180))) for x, y in D_ if not (1.5 < x < 3.9 and -4.4 < y < -1.7)], bd)
boxes('Ray', [((.024, Y1 - Y0, .03), (X0 + G * i, (Y0 + Y1) / 2, ZC)) for i in range(18) if i % 5 != 3] + [((X1 - X0, .024, .03), (0, Y0 + G * j, ZC)) for j in range(28) if j % 6 != 2], steel)
tubes('RayCong', [([(X0 + G * i, y0 + k * .3, ZC - .55 * d * (k / 7) ** 2) for k in range(8)], None) for i, y0, d in ((3, -2.0, 1.4), (8, 1.0, 1.0), (13, -3.6, 1.8), (13, 3.0, 1.2))], .012, steel, 6); tubes('DayDien', [([(x + .1 * math.sin(k * .6 + x), y + .06 * k, Z - (Z - z) * math.sin(math.pi * k / 11) ** .7) for k in range(12)], None) for x, y, z in ((-2.6, -1, 2.3), (.6, 1.6, 2.5), (2.2, -2.6, 2.2), (-1.0, 4, 2.6), (3.4, 3.2, 2.4))], .009, plain('DayDien', (.02, .02, .02), .5), 6)
tubes('Ong', [([(x, Y0, Z - .52), (x, Y1, Z - .52)], None) for x in (-3.3, -3.0, 1.2)], .06, rust, 14)
for x, y, a_ in ((-2.1, -2.6, 0), (1.0, .4, 24)): box('Den', (1.2, .3, .07), (x, y, ZC - (.02 if not a_ else .30)), steel, .008, (a_, a_ * .6, 4))
# two lifts at the back, one with its doors stuck half open on the dark shaft
hole_ = plain('Gieng', (.006, .006, .007), .9)
for x, op in ((-2.3, .10), (.9, .46)):
    box('Gieng', (1.2, .02, 2.2), (x, Y1 - .012, 1.1), hole_); [box('Canh', (.56 - op * .5, .03, 2.18), (x + s * (.30 + op * .5), Y1 - .035, 1.10), steel, .004) for s in (-1, 1)]; boxes('VienThang', [((.14, .10, 2.36), (x + s * .68, Y1 - .05, 1.18)) for s in (-1, 1)] + [((1.50, .10, .16), (x, Y1 - .05, 2.28))], steel); box('SoTang', (.34, .02, .13), (x, Y1 - .11, 2.29), hole_)
box('NutGoi', (.10, .03, .26), (-.72, Y1 - .02, 1.12), steel, .004); boxes('Op', [((X1 - X0, .03, .10), (0, Y1 - .02, 2.62)), ((X1 - X0, .03, .16), (0, Y1 - .02, .08)), ((.03, Y1 - Y0, .16), (X0 + .02, .3, .08))], con)
# letter boxes along the left wall, a few still shut
mb = []; [mb.append(((.30, .285, .185), (X0 + .15, -1.2 + .30 * i, .80 + .20 * j))) for i in range(12) for j in range(6)]; bev(boxes('HomThu', mb, green), .004)
boxes('CuaHom', [((.012, .27, .17), (X0 + .31 + (.10 if op else 0), -1.2 + .30 * i - (.12 if op else 0), .80 + .20 * j), (0, 0, 68 if op else 0)) for i in range(12) for j in range(6) for op in [rn.random() < .22]], green); boxes('Khe', [((.004, .14, .016), (X0 + .318, -1.2 + .30 * i, .845 + .20 * j)) for i in range(12) for j in range(6)], hole_)
# the guard's desk, the sofa, the chair
wd = pbr('worn_planks', 1.0, (.55, .42, .32), bump=.6, grime=.6); bev(boxes('Ban', [((.70, 2.5, 1.05), (-3.4, 5.6, .52)), ((.86, 2.7, .05), (-3.36, 5.6, 1.08))], wd), .01); model('plastic_monobloc_chair_01', (-1.9, 4.6, 0), 200, 1.0); model('cardboard_box_01', (-3.9, 2.6, 0), 20, 1.0)
# green coming in from the sunny side
lm = leaf_mat(); ls = [leaf_spray('Leo%d' % i, lm, 8, .06, .26, i, .8) for i in range(3)]; [setattr(q, 'hide_render', True) for q in ls]; P_ = []; vines_ = []
for k in range(120):
    y = rn.uniform(Y0 + .3, Y1 - .3); x = X1 - .25 - abs(rn.gauss(0, .5)); z0 = Z - .5 if x > X1 - .6 else ZC; L_ = rn.uniform(.3, 1.9) * (1 if x > X1 - .7 else .6); pts = [(x + .05 * math.sin(i * .8 + k), y + .05 * math.cos(i * .7 + k), z0 - L_ * i / 10) for i in range(11)]; vines_.append((pts, None)); P_ += [((p[0], p[1], p[2]), (-1, rn.uniform(-.6, .6), .2)) for p in pts for _ in range(2)]
tubes('DayLeo', vines_, .005, plain('DayLeo', (.10, .075, .045), .9), 5); scatter(P_, ls, (.7, 1.5), align=.7, tilt=35, name='LaLeo')
dye(protos('grass_medium_01', 'LOD0'), (.95, 1.15, .6), 1.1, 1.8); edge = lambda n, lo, hi, sd: [(x, y, fz(x, y) - .01) for x, y in ((X1 + .4 - (random.Random(sd * 999 + i).random() ** 1.7) * (hi - lo), random.Random(sd * 777 + i).uniform(Y0 + .4, Y1 - .3)) for i in range(n))]
scatter(edge(420, 0, 2.6, 1), protos('grass_medium_01', 'LOD0'), (.7, 1.7), .1, 12, 1, 'Co'); scatter(edge(46, 0, 2.2, 2), protos('fern_02'), (.5, 1.1), .1, 10, 2, 'DuongXi'); crk = [(rn.uniform(-4.6, 3.4), Y0 + 1 + rn.random() * 15) for _ in range(260)]; scatter([(round(x / .75) * .75, y, fz(x, y)) for x, y in crk], protos('grass_medium_01', 'LOD0'), (.35, .8), .1, 14, 4, 'CoKhe')
lf = leaf_mat('LaKho', (.24, .13, .05), (.34, .20, .08)); q_ = [leaf_spray('Kho%d' % i, lf, 3, .06, .09, i, .1) for i in range(3)]; [setattr(q, 'hide_render', True) for q in q_]; [q.data.transform(Matrix.Diagonal((1, 1, .3, 1))) for q in q_]; scatter([(x, y, fz(x, y) + .004) for x, y in ((rn.triangular(X0, X1, X1), rn.uniform(Y0, Y1)) for _ in range(5200))], q_, (.5, 1.1), 0, 12, 5, 'LaRung')
scatter([(x, y, fz(x, y) + .005) for x, y in ((rn.uniform(X0, X1), rn.uniform(Y0, Y1)) for _ in range(420))], [box('vun', (.06, .04, .02), (0, 0, -30), bd, .004), box('vun', (.03, .025, .015), (0, 0, -30), con, .003)], (.4, 1.6), tilt=40, name='Vun')
# outside
ground('Ngoai', X1 + .5, 40, -24, 30, 50, lambda x, y: .10 + .25 * nz((x * .3, y * .3, 1), 1) + 6.0 * max(0, (x - 16) / 24) ** 1.3, pbr('forest_leaves_03', 2.2, (.85, .9, .55), bump=.8, moss=.4)); rt = random.Random(21); woods([(x, y, .0 + 6.0 * max(0, (x - 16) / 24) ** 1.3) for x, y in ((rt.uniform(12.5, 44), rt.uniform(-12, 46)) for _ in range(24))], (1.5, 2.5), 26, (2, -5), 21); [model('shrub_03', (x, y, 0), 60 * i, 1.4) for i, (x, y) in enumerate(((8, -2.4), (8.6, 1.4), (7.8, 4.6), (9.4, 7.6), (8.2, -5.5), (7.4, 9.5), (8.8, 12), (10.5, 15), (11.5, 3.2), (12, 10), (10.6, -.6), (13, 6), (14, 13), (15, 9), (16, 5)))]
bpy.context.view_layer.update(); [model('shrub_02', (rn.uniform(9, 21), rn.uniform(-6, 26), .2 + rn.uniform(0, .8)), rn.uniform(0, 360), rn.uniform(1.8, 3.4), pick='shrub_02_' + 'abd'[i % 3]) for i in range(20)]
# the pack: Vàng's great-grandchildren asleep in the bars of sun, one keeping watch, two more trotting in at the far end
GOLD, RED, BLK, CHO, PALE = ((.36, .245, .125), (.67, .485, .270)), ((.21, .115, .055), (.42, .25, .125)), ((.007, .006, .005), (.028, .024, .020)), ((.075, .038, .020), (.21, .115, .062)), ((.50, .40, .26), (.84, .73, .54)); BEL = ((.53, .41, .275), (.81, .70, .53))
def top(o):
    while o.parent: o = o.parent
    return o
PK = []
def goer(x, y, rot, coat, st, sp=1.6, size=1.0, kids=8, **k):
    d, b = dog((x, y, 0), rot, 'Walk', start=st, speed=sp, kids=kids, coat=coat, belly=BEL if coat in (GOLD, PALE) else coat, seed=st, **k); PK.append(b); r = top(d); a_ = math.radians(rot); r.scale = [q * size for q in r.scale]; v = .55 * sp * size
    P = [(t / 4 * SEC, (x + math.sin(a_) * v * t / 4 * SEC, y - math.cos(a_) * v * t / 4 * SEC, fz(x, y))) for t in range(5)]; move(r, P); return P
def sleeper(x, y, rot, coat, lie, size=1.0, kids=10, seed=1, **k):
    d, b = dog((x, y, fz(x, y)), rot, 'Idle_2', start=seed * 7, lie=lie, kids=kids, coat=coat, belly=BEL if coat in (GOLD, PALE) else coat, seed=seed, **k); PK.append(b); r = top(d); r.scale = [q * size for q in r.scale]
TAN, SAND = ((.165, .100, .048), (.35, .225, .115)), ((.085, .058, .034), (.20, .140, .085)); nap = dict(lids=1, breath=(.30, 1.0))
sleeper(1.18, -2.20, 44, TAN, 'SL', 1.0, 28, 3, **nap); sleeper(2.72, -1.62, -58, CHO, 'SR', .96, 18, 5, **nap); sleeper(.05, -.85, 84, RED, 'R', .92, 14, 7, **nap)
look_ = lambda t: 24 - 30 * min(1, max(0, (t - .6) / .8)) ** 2 * (3 - 2 * min(1, max(0, (t - .6) / .8)))
sleeper(3.55, .35, -34, SAND, True, .94, 12, 11, pose={'Neck1': (4, 0, 0), 'Head': lambda t: (4, 0, look_(t))}, breath=(.30, 1.0))
goer(-.55, 3.4, 64, BLK, 5, 1.5, 1.0, 6)
lamp('AREA', (X1 + 1.2, -1.2, 2.6), (0, -1, .6), 500, 6000, 6.0, 2.8, volume=.10, name='Troi'); lamp('AREA', (-1.5, -8.0, 3.0), (.8, -1.5, .5), 26, 6600, 4.5, 1.6, volume=0, spec=.2, name='Dem'); lamp('AREA', (-2, 5.5, 3.2), (-1.5, 8.5, 1), 70, 5400, 2.5, 1.2, volume=.05, spec=.3, name='Cuoi')
dg_ = [o for o in bpy.data.objects if o in PK or o.name.startswith(('DogShadow', 'DogFace'))]
link_light(lamp('AREA', (4.6, -4.4, 1.9), (1.9, -1.8, .2), 12, 4700, .9, .7, volume=0, spec=.5, name='NangCho'), dg_, only=True); link_light(lamp('AREA', (.2, 1.4, 2.5), (2.0, -1.5, .3), 40, 5400, 1.0, .8, volume=0, spec=.4, name='VienCho'), dg_, only=True); bpy.data.objects['VienCho'].data.use_shadow = False
motes((2.2, 1.2, 1.2), (6, 6, 2.2), 420, strength=.8); fog(.016, (.96, .95, .90), (X1 - X0 + .2, Y1 - Y0 - .2, Z - .1), (0, .3, .95), g=.62, falloff=40, patchy=.6, base=1)
lamp('SPOT', (11.5, -5.2, 6.7), (1.9, -1.5, 0), 6200, 4300, .22, spec=.6, volume=.5, name='NangVao')
shot('push', 37, 8, (2.15, -7.1, 1.18), (1.25, -1.2, .62), .5, focus=(1.4, -2.2, .2), ease=.05)
bpy.context.scene.render.use_motion_blur = False
if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')      # at 4K as fine as 4 at 1080p, a quarter of the memory
done(OUT, 1024, 512)
