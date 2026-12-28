# The lane and the house, the same corner through a thousand years: ngo01 (year 0, along the lane) · ngo02 (day one) · ngo03/04 (first dark night) · ngo05 (flood) · ngo06 (20 years) · ngo07/08/09 (a century) · ngo10/11 (a thousand)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(); R = random.Random(7); NIGHT = SHOT in ('ngo03', 'ngo04'); nz = lambda p, s, k: noise.noise(p * s + Vector((k, 0, 0)))
CORNER = dict(lens=19, fstop=2.8, eye=(-4.1, -11.6, .95), look=(.15, 0, 4.75), focus=(0, -.6, 3.2))
if SHOT == 'ngo01': light('dawn', MIST, rot=0, elev=12, azim=82, sun=7.5, k=3600, sky=.6, fill=.42, fog=.020, exposure=.35, falloff=5, g=.6)
if SHOT == 'ngo02': light('day', SUNNY, rot=60, elev=32, azim=122, sun=8, k=4700, sky=.8, fill=.55, fog=.0022, exposure=.12)
if SHOT == 'ngo03': light('moon', None, elev=24, azim=200, sun=.05, fog=.0015, exposure=.9); starry((1, -.12, .62), 58, .40, .85, (.92, .97, 1.08))
if SHOT == 'ngo04': light('moon', MOON, rot=36, elev=9, azim=90, sun=.42, k=6800, sky=.035, fill=.03, fog=.017, exposure=.55, falloff=4, g=.72, soft=.7)
if SHOT == 'ngo05': light('storm', GREY, rot=20, elev=38, azim=150, sun=.5, sky=.42, fill=.62, fog=.008, exposure=.35)
if SHOT == 'ngo06': light('jungle', SUNNY, rot=60, elev=36, azim=122, sun=17, k=4300, sky=.75, fill=.40, fog=.0038, exposure=.25, falloff=7)
if SHOT == 'ngo07': light('jungle', SUNNY, rot=60, elev=38, azim=196, sun=10, k=4900, sky=.95, fill=.55, fog=.006, exposure=.2, falloff=7)
if SHOT in ('ngo08', 'ngo12'): light('jungle', SUNNY, rot=100, elev=34, azim=205, sun=9.5, k=4900, sky=.9, fill=.48, fog=.0075, exposure=.15, falloff=6)
if SHOT == 'ngo09': light('storm', GREY, rot=20, elev=32, azim=215, sun=1.4, k=7600, sky=.17, fill=.17, fog=.010, exposure=.80)
if SHOT == 'ngo10': light('jungle', SUNNY, rot=60, elev=46, azim=150, sun=22, k=4600, sky=.8, fill=.42, fog=.0115, exposure=.12, falloff=9)
if SHOT == 'ngo11': light('jungle', SUNNY, rot=60, elev=30, azim=60, sun=19, k=4500, sky=.7, fill=.42, fog=.005, exposure=.15, falloff=9)
bark = lambda **k: pbr('japanese_camphor_bark', .55, **{**dict(tint=(.31, .285, .24), bump=1.0, moss=.55, sat=.55, grime=.3), **k})


def place(objs, x, y=0, rot=0):
    bpy.context.view_layer.update(); M_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')
    for o in objs:
        if not o.parent: o.matrix_world = M_ @ o.matrix_world


def house(x, y=0, rot=0, **k):
    old = set(bpy.data.objects); q = tube_house(**{**dict(age=1.0, number=False), **k}); q['all'] = [o for o in bpy.data.objects if o not in old]; place(q['all'], x, y, rot); q['at'] = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'); return q


def twin(q, x, y=0, rot=0):
    """Another copy of a finished house; shares its meshes."""
    bpy.context.view_layer.update(); M_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ q['at'].inverted()
    for o in q['all']: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = None; c.matrix_world = M_ @ o.matrix_world


def tubelight(x, y, z, on=True, axis='x', p=14):
    """A strip light over a door, still burning because nobody is left to switch it off."""
    s = (.62, .035, .035) if axis == 'x' else (.035, .62, .035); boxes('Mang', [(tuple(a + .03 for a in s), (x, y + .03, z + .03))], plain('Mang', (.7, .7, .68), .5)); box('Tuyp', s, (x, y, z), plain('Tuyp%d' % on, (.9, .95, 1), .4, emit=9.0 if on else 0))
    if on: lamp('AREA', (x, y - .06, z - .05), (x, y - .7, z - 2.4), p, 6200, .6, .1, spec=.3)


def chair(x, y, rot, c=None, s=1.0, tilt=(0, 0), z=0): h_ = model('plastic_monobloc_chair_01', (x, y, z), rot, s, tilt=tilt); return h_


def tarp_moped(x, y, rot):
    """A motorbike asleep under its grey rain cover."""
    ru = plain('LopXeMay', (.015, .015, .016), .75); old = set(bpy.data.objects); w = [tube('LopXM', [(cx + .225 * math.cos(i / 32 * 6.2832), 0, .28 + .225 * math.sin(i / 32 * 6.2832)) for i in range(32)], .05, ru, 10, cyclic=True) for cx in (-.60, .62)]; P_ = [box('A', (1.15, .30, .42), (-.05, 0, .50)), box('B', (.72, .27, .12), (-.30, 0, .78)), box('C', (.14, .42, .55), (.48, 0, .68), rot=(0, -14, 0)), box('D', (.10, .70, .07), (.42, 0, 1.03)), box('E', (.05, .05, .22), (.40, .28, 1.14)), box('E', (.05, .05, .22), (.40, -.28, 1.14)), box('G', (4, 4, .02), (0, 0, -.01))]
    V, F = grid(-1.12, 1.12, -.86, .86, 58, 44, lambda a, b: (a, b, 1.34 + .02 * math.sin(a * 5) * math.cos(b * 6))); drape('Bat', V, F, P_, plain('Bat', (.30, .33, .36), .42, bump=.25, bscale=60, smudge=.6), 80, stiff=5, thick=.014)
    for o in P_: bpy.data.objects.remove(o)
    place([o for o in bpy.data.objects if o not in old], x, y, rot)


TWO = dict(tex='white_plaster_02'); MINT, PEACH, CREAM, BLUE, GOLD = (.62, .78, .74), (.95, .66, .52), (1, .93, .80), (.70, .80, .84), (1, .9, .7)
def row(age, ours=True):
    """Our side of the lane, the same six houses in every year."""
    q = [house(-4.0, age=age, w=3.9, floors=2, H0=3.0, seed=8, paint=MINT, tank=False, **TWO), house(4.05, age=age, w=4.0, floors=2, H0=3.8, H=2.9, seed=12, paint=PEACH, tank=True, **TWO), house(-7.9, age=age, w=3.8, floors=4, seed=15, H0=3.6, paint=CREAM), house(8.1, age=age, w=4.0, floors=3, seed=19, H0=3.1, H=3.0, paint=BLUE, tank=False, **TWO), house(12.3, age=age, w=4.2, floors=2, seed=23, paint=GOLD)]
    return (tube_house(age=age, seed=3) if ours else None), q


if SHOT in ('ngo01', 'ngo02', 'ngo03', 'ngo04', 'ngo05'):
    old = set(bpy.data.objects); h = tube_house(age=0, seed=3); h['all'] = [o for o in bpy.data.objects if o not in old]; h['at'] = Matrix(); _, nb = row(.06, False); L_ = nb[2]; twin(nb[3], 16.45, 0); twin(nb[1], 20.5, 0); twin(nb[2], 24.4, 0); twin(nb[0], 28.3, 0); twin(nb[1], -11.8, 0)
    LANE = SHOT in ('ngo01', 'ngo03', 'ngo04')
    if LANE:
        for x, q in ((-10.2, nb[1]), (-6.2, nb[3]), (-2.2, nb[0]), (1.8, nb[2]), (5.6, nb[1]), (9.6, nb[3]), (13.6, nb[2]), (17.5, nb[0]), (21.4, nb[4]), (25.5, nb[2])): twin(q, x, -4.1, 180)
    wetn = dict(puddle=.45, wet=.6) if SHOT in ('ngo01', 'ngo04') else dict(puddle=.10, wet=.15)
    ground('San', -26, 60, -24, 1, 130, lambda x, y: .012 * noise.noise(Vector((x * .5, y * .5, 1))) - .03 * math.exp(-((y + (2.05 if LANE else 1.35)) / .16) ** 2), pbr('painted_concrete_02', 2.6, (.60, .60, .59), bump=.6, grime=.5, sat=.22, **wetn))
    boxes('Them', [((2.3, .5, .10), (x + .02, -.22, .05)) for x in (-.5, 3.6, -4.4, 7.6, 11.8, 16)], pbr('painted_concrete_02', 1.2, (.62, .60, .57), bump=.5, grime=.4))
    W = pole((2.55, -3.1 if not LANE else -.75, 0)); W2 = pole((15.6, -2.9 if not LANE else -.75, 0)); wires([(p, (R.uniform(-1.6, 1.7), -.06, R.uniform(5.6, 6.6))) for p in W[:5]] + [(p, (p.x - 14, p.y - .3 + R.uniform(-.3, .3), p.z + R.uniform(-.6, .4))) for p in W if SHOT != 'ngo03'] + list(zip(W, W2)) + [(p, (p.x + 16, p.y + .5, p.z + R.uniform(-.4, .2))) for p in W2] + [((x, -.06, z), (x + R.uniform(-3, 3), -4.05, z + R.uniform(-.5, .5))) for x, z in ((-3, 5.2), (1.5, 5.6), (4.4, 5.0), (7, 5.8), (9.5, 5.3)) if LANE], sag=.55)
    model('power_box_01', (2.55, -3.27 if not LANE else -.95, 2.4), 0, 1.1)
    for x, z in ((1.05, 5.55), (4.9, 5.9), (-5.2, 5.2), (8.9, 5.2)): model('exterior_aircon_unit', (x, -.36, z), 180, 1.0, pick='=exterior_aircon_unit')
    washing(-1.55, 1.5, -.80, 6.05, 7, 3); washing(3.0, 5.6, -.72, 6.35, 6, 9); washing(-5.5, -3.4, -.72, 5.45, 5, 5); washing(6.8, 9.4, -.75, 8.6, 6, 12)
    decal('Khoan', os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/assets/paint/khoan.png', 2.30, 1.55, .95, .285, -.103 + .10, (.05, .07, .30))
    if SHOT != 'ngo04':
        for x, y, s in ((-1.75, -.42, .62), (-5.75, -.45, .7), (6.0, -.45, .66), (5.62, -.40, .5), (10.4, -.45, .75), (2.05, -.40, .5)): model('potted_plant_01', (x, y, 0), R.uniform(0, 360), s)
        for x in (-2.32, -2.75): model('planter_pot_clay', (x, -.35, 0), R.uniform(0, 360), .9)
        for i in range(1, 3):
            for x in (-1.55, 1.45): model('potted_plant_01', (x, -.62, 3.4 + (i - 1) * 3.15), R.uniform(0, 360), .45)
if SHOT == 'ngo01':
    chair(1.9, -1.15, 200); bicycle((-1.9, -3.72, 0), 6, lean=-6); model('plastic_broom', (3.05, -.22, 0), 20, 1.0, tilt=(-8, 0)); tarp_moped(7.4, -.9, 2)
    tubelight(-.5, -.10, 2.98); tubelight(3.6, -.12, 3.05); tubelight(8.0, -.12, 2.9); tubelight(5.0, -3.96, 2.95, p=8); lamp('POINT', (-.2, 2.2, 6.0), None, 60, 3000, .3); lamp('POINT', (7.8, 2.2, 5.4), None, 60, 2900, .3)
    motes((-2, -2, 2), (9, 3, 3), 240, r=(.0008, .002)); shot('pull', 28, 2.8, (-6.6, -2.25, 1.35), (4, -1.95, 2.05), 1.1, focus=(1.9, -1.15, .8))
if SHOT == 'ngo02':
    chair(-3.5, -8.75, 150, s=.92); chair(-2.55, -8.35, 215, s=.92); model('small_wooden_table_01', (-3.0, -8.05, 0), 12, .8); tarp_moped(3.4, -1.55, 6); bicycle((-4.4, -.62, 0), 4, lean=8); model('plastic_broom', (1.62, -.12, 0), 20, 1.0, tilt=(-8, 0)); model('plastic_thermos', (-3.12, -8.0, .8 * .5), 30, 1.0)
    tp = 3.6 + 3 * 3.15 + .9; box('Tum', (1.6, 3.6, 5.4), (-6.8, 6.201, tp + 2.69), L_['wall'])      # stair head: the back edge of the tall house runs straight out of the picture
    dye([q['solid'][1] for q in (h, L_, nb[4])], sat=.80); nt = bpy.context.scene.world.node_tree; ev = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT'); hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .82
    for l in list(ev.outputs[0].links): nt.links.new(hs.outputs[0], l.to_socket)
    nt.links.new(ev.outputs[0], hs.inputs['Color'])
    shot('push', travel=1.4, **CORNER)
if SHOT == 'ngo03':
    for o in bpy.data.objects:                    # the pole in front of the lens was only a black stump
        if o.name.split('.')[0] in ('Pole', 'Arm', 'Ins', 'Wires') or o.name.startswith('power_box'): o.hide_render = o.hide_viewport = True
    shot('truck', 24, 2.0, (-3.4, -.55, 7.15), (6, -2.4, 11.6), 1.1, focus=(8, -1, 8))
if SHOT == 'ngo04':
    d_, b_ = dog((2.95, -2.42, 0), 152, 'Idle', 20, 1.0, kids=40, jaw=lambda t: -20 + 34 * max(0, math.sin(t * 7.5)) ** 3, coat=((.020, .012, .007), (.060, .038, .022)), belly=((.035, .024, .015), (.080, .056, .036)), pose={'Neck1': lambda t: (16 * max(0, math.sin(t * 7.5)) ** 3, 0, 0), 'Head': lambda t: (20 * max(0, math.sin(t * 7.5)) ** 3 + 8, 0, 0)})
    m_ = mesh('Trang', [(0, 1.0 * math.cos(a / 48 * 6.2832), 1.0 * math.sin(a / 48 * 6.2832)) for a in range(48)], [tuple(range(48))], plain('Trang', (1, .92, .78), .5, emit=2.4)); m_.location = (55, -2.1, 9.8); m_.visible_shadow = False
    shot('static', 50, 2.8, (-.55, -2.0, .22), (4, -2.18, .72), 0, focus=(2.9, -2.35, .4))
if SHOT == 'ngo05':
    wm = water('Lut', ((.034, .024, .012), (.085, .060, .032)), .05, 1.3, .75, (.22, .05), 1.0, 1.1); sheet('Nuoc', -60, 90, -40, 0.16, .40, wm, ks=[(0, .40), (SEC, .47)]); rain((26, 16, 14), (0, -5, 0), 15000, 9.0, 6.0, .9, alpha=.16)
    c1 = chair(-2.6, -8.0, 40, s=.95, tilt=(62, 18), z=.30); bob(c1, .03, 4, (.10, .02)); s1 = slippers((-3.75, -10.15, .455), 40, .24, (.05, .16, .42), (10, -25)); bob(s1, .018, 3, (.07, .015), 2.1) if s1 else None
    ch_ = lathe('Chau', [(0, .012), (.15, .012), (.215, .14), (.235, .145), (.235, .152), (.208, .150), (.146, .02), (0, .02)], plain('Chau', (.55, .035, .03), .3, coat=.3), 64, (-1.35, -7.2, .42)); bob(ch_, .025, 5, (.12, .03), 2.3, 1); xb = box('Xop', (.42, .30, .24), (.7, -5.4, .47), plain('Xop', (.78, .78, .75), .8, bump=.3), .02, (4, 6, 25)); bob(xb, .02, 4, (.13, .02), 2.8, 2)
    lf = leaf_mat('LaTroi', (.10, .10, .02), (.14, .12, .03)); q_ = [leaf_spray('Tr%d' % i, lf, 3, .05, .08, i, .1) for i in range(3)]; [setattr(o, 'hide_render', True) for o in q_]; scatter([(R.uniform(-8, 6), R.uniform(-11, -2), .455) for _ in range(120)], q_, (.6, 1.2), 0, 4, 5, 'LaTroi')
    lamp('AREA', (0, -9, 9), (0, 0, 3), 260, 7600, 9, spec=.2, volume=0)
    shot('push', travel=.9, **CORNER)


def wild(gd, H_, fern=150, grass=5400, box_=(-10, 14, -13, -.6), path=True):
    x0, x1, y0, y1 = box_; gp = lambda k, sd, lo, hi: surface_points([gd], k, sd, None, lambda p, m: y0 < p.y < y1 and x0 < p.x < x1 and (not path or lo < abs(p.y + 5.2 + .9 * nz(p, .35, 1)) < hi))
    dye(protos('grass_medium_01', 'LOD0'), (.95, 1.2, .60), 1.1, 2.1); scatter(gp(grass, 1, .8, 8), protos('grass_medium_01', 'LOD0'), (1.5, 3.1), .3, 12, 1, 'Grass')
    if path: scatter(gp(grass // 2, 11, 0, 1.2), protos('grass_medium_01', 'LOD0'), (.6, 1.2), .3, 12, 4, 'GrassLow')
    scatter(gp(fern, 2, 2.4, 8), protos('fern_02'), (.8, 1.5), .2, 10, 2, 'Fern'); scatter(gp(int(fern * .8), 3, 2.2, 8), protos('nettle_plant'), (.7, 1.2), 0, 8, 3, 'Nettle')


def land(H_, tex='overgrown_concrete_pavers', back=True, **k):
    n, m = 84, 120; V = [(-15 + 30 * i / m, -20 + (21 if not back else 34) * j / n, 0) for j in range(n + 1) for i in range(m + 1)]; V = [(x, y, H_(x, y)) for x, y, z in V]
    return mesh('Ground', V, [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(n) for i in range(m)], pbr(tex, 2.4, **{**dict(tint=(.40, .46, .40), sat=.22, bump=.9, puddle=.16, moss=.30, wet=.5), **k}), True)


bump_ = lambda x, y: .13 * noise.noise(Vector((x * .27, y * .27, 3))) + .05 * noise.noise(Vector((x * .9, y * .9, 5)))
trees = lambda L: [model('tree_small_02', (x, y, -.3), r, s, pick='small_02_LOD1') for x, y, s, r in L]
WOODS = [(-11.5, 9, 2.6, 30), (3.5, 12, 2.7, 150), (11.5, 7, 2.4, 260), (-3.8, 11, 2.3, 80), (24, 8, 2.8, 40), (31, 2, 2.6, 300), (40, 12, 3.4, 90), (36, -9, 2.4, 190), (16.5, 1.0, 1.7, 10), (20, -4.0, 1.9, 120), (15.4, -3.6, .9, 200)]

def stilts(base, feet, mat, r=.14, seed=1, name='CotRe', bow=.35):
    """Thick roots that leave a tree's foot and reach down to given points: what holds a strangler up once the house under it has gone."""
    rn = random.Random(seed); L = []
    for k, f in enumerate(feet):
        a_, b_ = Vector(base), Vector(f); s = Vector((rn.gauss(0, .16), rn.gauss(0, .16), 0)); n = 34; r_ = r * rn.uniform(.6, 1.2); pts = []; rad = []
        for i in range(n + 1): u = i / n; h_ = u ** 1.9; q = Vector((a_.x + s.x + (b_.x - a_.x - s.x) * (1 - (1 - u) ** 2.2), a_.y + s.y + (b_.y - a_.y - s.y) * (1 - (1 - u) ** 2.2), a_.z + (b_.z - a_.z) * h_)); q += nvec(q * .8 + Vector((k * 3.7, seed, 0))) * bow * math.sin(math.pi * u); pts.append(q); rad.append(r_ * (1.35 - .55 * u + .35 * max(0, u - .85) / .15) * (1 + .10 * noise.noise(q * 2.2)))
        L.append((pts, rad))
    return tubes(name, L, 1.0, mat, 10)


if SHOT == 'ngo06':
    bk = bark(); leaf = leaf_mat(); h, nb = row(1.0); bpy.context.view_layer.update(); NS_ = [o for q in nb for o in q['solid']]; gd = land(bump_, back=False)
    mesh('Far', [(-90, -.4, -.06), (90, -.4, -.06), (90, 140, -.06), (-90, 140, -.06), (90, -60, -.10), (15, -60, -.10), (15, -.4, -.06)], [(0, 1, 2, 3), (6, 5, 4, 1)], pbr('leafy_grass', 3.5, (.5, .5, .42), bump=.8, sat=.7)); trees(WOODS)
    for i, (x, y, s, r) in enumerate(((3.9, -1.5, .85, 0), (-4.6, -1.3, .9, 80), (6.5, -2.0, 1.1, 200), (-7.4, -1.8, 1.0, 140), (1.9, -1.2, .55, 60))): model('shrub_02', (x, y, -.1), r, s, pick='shrub_02_' + 'abdab'[i])
    W = pole((2.55, -3.1, 0)); W2 = pole((15.6, -2.9, -.25)); wires([(p, (R.uniform(-1.6, 1.7), -.06, R.uniform(5.6, 6.6))) for p in W[:5]] + [(p, (p.x - 14, -3.4 + R.uniform(-.3, .3), p.z + R.uniform(-.6, .4))) for p in W] + list(zip(W, W2)) + [(p, (p.x + R.uniform(1.5, 4), p.y + R.uniform(-2, .5), .1)) for p in W2[1:7:2]] + [(p, (p.x + 16, p.y + .5, p.z + R.uniform(-.4, .2))) for p in W2[::2]], sag=.8)
    model('exterior_aircon_unit', (1.05, -.36, 5.55), 180, 1.0, pick='rusted'); SO = h['solid'] + [gd]
    roots(SO, h['starts'], bk, n=3, seed=5, length=12, r0=.050, wander=.75, fork=.075, name='Big', lead=(-.25, .8, -.35)); roots(SO, [(x, -.05, h['top'] + .9) for x in (1.6, 1.3, .9, -.2, -1.2, -1.6)], bk, n=4, seed=8, length=14, r0=.095, wander=.62, spread=.55, fork=.05, name='Trunk', lead=(0, .75, -.45)); roots(NS_ + [gd], [(x, -.05, 7.4) for x in (-2.4, -3.0, 2.4, 3.1, 4.4)], bk, n=2, seed=15, length=9, r0=.05, name='Next')
    curtain([(x, -1.02, z) for z in (6.4, 3.3) for x in (-1.7, -1.0, -.2, .6, 1.3, 1.8)] + [(x, -.26, h['top'] - .05) for x in (-1.6, -.5, .7, 1.5)] + [(x, -.26, 6.1) for x in (-5, -3, 3.4, 4.8)], bk, n=8, length=(.8, 3.4), r=.006, seed=6)
    crown, sp = fig_crown((.5, .5, h['top'] + .6), 5.6, 6.4, bk, leaf, 11000, 4, lean=(-.05, -.60), r0=.22, size=.10); front = lambda p, m: p.y < .02 and m.y < -.3
    scatter(surface_points(h['solid'], 3600, 3, (-.3, .5), lambda p, m: front(p, m) and nz(p, .55, 2) > -.05), sp, (.55, 1.05), .75, 30, 2, 'Creeper'); scatter(surface_points(NS_, 9000, 4, (-.3, .5), lambda p, m: front(p, m) and nz(p, .38, 9) > -.10), sp, (.6, 1.2), .75, 30, 3, 'Creeper2')
    wild(gd, bump_); motes((0, -5, 3), (8, 8, 5), 300, r=(.0012, .0035)); scatter([((-5.3, -9.3, .05), (0, 0, 1)), ((-1.9, -9.5, .03), (0, 0, 1)), ((-4.6, -8.9, .03), (0, 0, 1))], protos('fern_02'), (1.2, 1.5), 0, 6, 9, 'Near'); shot('push', travel=1.4, **CORNER)


def shell(x, floors, seed, paint, w=4.0, d=8.0, H0=3.4, H=3.15, tex='yellow_plaster', back=(0, 1), stairs=True):
    """What a street house is after a century: two side walls and a back wall with toothed edges, floors with their fronts bitten off, stairs going nowhere."""
    X0, X1 = -w / 2, w / 2; Y = lambda i: H0 + (i - 1) * H if i else 0; top = Y(floors); wall = pbr(tex, 1.9, paint, bump=.55, grime=.75, streaks=.9, moss=.85, under=('damaged_plaster', 1.7, .75), sat=.8); br = pbr('painted_concrete_02', .7, (.40, .15, .085), bump=.7, moss=.45, grime=.6, streaks=.4); conc = pbr('painted_concrete_02', 1.5, (.72, .70, .66), bump=.7, grime=.9, streaks=.9, moss=.9); bar = pbr('rust_coarse_01', .3, metal=.2); old = set(bpy.data.objects); S_ = []
    e_ = lambda u, k: 1.3 * noise.noise(Vector((u * .55, seed * 2.7 + k, .3))) + .5 * noise.noise(Vector((u * 1.9, seed + k, 1.3)))
    for s, xx, k in ((-1, X0, 0), (1, X1 - .22, 5)): S_ += masonry('Hong', .0, d, 0, top + .9, lambda u, z, k=k: z < top + .2 + 1.1 * e_(u, k) - (2.2 if k else .5) * max(0, 1 - u / 3) and u > .35 + .9 * abs(e_(z, k + 9)) + .10 * z + .30 * noise.noise(Vector((z * 8.7, seed + k, 7.1))), xx, br, wall, conc, 'y', seed=seed + k, holes=.34, damp=.9, step=.05, bats=.6)
    S_ += masonry('Hau', X0 + .22, X1 - .22, 0, top + .6, lambda u, z: z < top - .4 + 1.2 * e_(u, 20), d - .22, br, wall, conc, 'x', seed=seed + 11, holes=.34, damp=.9, step=.05, bats=.6, gaps=[(-.35, .65, Y(i) + .9, Y(i) + 2.2) for i in range(floors)])
    for i in range(1, floors + 1):
        if i == floors: S_ += ragged_slab('San', X0 + .2, X1 - .2, 3.6, d, Y(i), conc, bar, bite=2.6, seed=seed + i)
        else: S_ += ragged_slab('San', X0 + .2, X1 - .2, .3 + .5 * i, d, Y(i), conc, bar, bite=1.5, seed=seed + i)
    if stairs: S_.append(boxes('Thang', [((.82, .27, .16), (X0 + .65, 2.2 + j * .235, Y(i) + .20 + j * (Y(i + 1) - Y(i) - .2) / 15 - .08)) for i in range(floors - 1) for j in range(15)], conc))
    S_ += wall_with_hole('Ngan', X0 + .2, X1 - .2, 0, top - .2, .1, 1.0, 0, 2.1, 5.2, .11, wall) if False else []
    place([o for o in bpy.data.objects if o not in old], x); return dict(solid=S_, top=top, wall=wall, brick=br, conc=conc, bar=bar)


def rubble(gd_h, x0, x1, y0, y1, n, mats, seed=2, big=.7):
    rn = random.Random(seed); out = []
    for k in range(n):
        x, y = rn.uniform(x0, x1), rn.uniform(y0, y1); s = rn.uniform(.12, big) * (1 if rn.random() < .4 else .5); sz = (s * rn.uniform(.8, 2), s * rn.uniform(.6, 1.4), rn.uniform(.10, .24)); o = box('Gach', sz, (x, y, gd_h(x, y) + .04), rn.choice(mats), .015, (rn.uniform(-32, 32), rn.uniform(-32, 32), rn.uniform(0, 180))); out.append(o)
    return out


if SHOT == 'ngo07':
    bk = pbr('japanese_camphor_bark', .95, tint=(.235, .262, .225), bump=1.5, moss=.52, sat=.34, grime=.75, lichen=.45, streaks=.3, rag=1.9, mossy=(.034, .050, .014)); leaf = leaf_mat(); heap = lambda x, y: bump_(x, y) + 1.05 * math.exp(-(((y + .6) / 1.7) ** 2)) * (.75 + .55 * noise.noise(Vector((x * .5, 4, 0)))) + .5 * math.exp(-(((y + 1.6) / 1.2) ** 2 + ((x + .5) / 1.5) ** 2))
    h = shell(0, 2, 3, (1.0, .88, .62)); nb = [shell(-4.0, 2, 8, MINT, w=3.9, H0=3.0, tex='white_plaster_02', stairs=False), shell(4.05, 2, 12, PEACH, H0=3.2, H=2.9, tex='white_plaster_02'), shell(-7.9, 3, 15, CREAM, w=3.8), shell(8.1, 2, 19, BLUE, H0=3.1, tex='white_plaster_02')]
    gd = land(heap, 'forest_leaves_03', tint=(.55, .52, .42), sat=.8, puddle=.05, moss=.55); mesh('Far', [(-90, -.4, -.06), (90, -.4, -.06), (90, 140, -.06), (-90, 140, -.06), (90, -60, -.10), (15, -60, -.10), (15, -.4, -.06)], [(0, 1, 2, 3), (6, 5, 4, 1)], pbr('leafy_grass', 3.5, (.5, .5, .42), bump=.8, sat=.7))
    trees(WOODS + [(-5.2, -.6, 1.5, 70), (6.6, .2, 1.7, 200), (10.5, -1.2, 1.4, 10), (-9.6, -.8, 1.6, 300), (4.5, 3.5, 1.8, 120)]); NS_ = [o for q in nb for o in q['solid']]; bpy.context.view_layer.update()
    rubble(heap, -3.5, 5, -3.6, -.1, 46, [h['conc'], h['wall'], h['brick'], h['conc']]); tubes('CotThep', [([(x, y, heap(x, y)), (x + a, y - .2, heap(x, y) + .5), (x + a * 2.4, y - .3, heap(x, y) + .7)], None) for x, y, a in ((-1.2, -1.4, .3), (-1.0, -1.3, .2), (.9, -1.9, -.3), (1.6, -1.1, .4), (1.9, -1.2, .1))], .008, h['bar'], 6)
    SO = h['solid'] + [gd]; T_ = h['top']
    PY = .8; FEET = [(-2.75, -1, .12), (-2.15, -1, .22), (-1.62, -1, .17), (-.95, -1, .10), (-.25, -1, .13), (.75, -1, .09), (1.35, -1, .16), (1.95, -1, .24), (2.6, -1, .15), (-1.9, 1, .18), (-.4, 1, .13), (1.7, 1, .19)]; r1 = strangle((-.15, 0, T_ + .85), T_ + .05, FEET, .17, 11, .52, lambda x, y: heap(x, y + PY), None, bk, 3, 14, name='Trunk')
    for q in r1.data.splines:
        for p in q.points: p.co.y += PY
    roots(SO, [(x, 1.2, 6.5) for x in (-1.5, -.9, -.2, .5, 1.2, 1.6)] + [(x, .9, 3.4) for x in (-1.6, -.6, .4, 1.3)], bk, n=2, seed=8, length=9, r0=.032, wander=.7, spread=.4, fork=.07, name='Big')
    roots(NS_ + [gd], [(x, 1.0, 6.0) for x in (-2.15, -5.9, 2.15, 6.0)], bk, n=2, seed=15, length=10, r0=.08, name='Next'); curtain([(x, 1.1, z) for z in (6.4, 3.25) for x in (-1.6, -1.0, -.2, .6, 1.3)] + [(x, 4.1, T_ - .2) for x in (-1.6, -.5, .7, 1.5)], bk, n=9, length=(.8, 3.6), r=.007, seed=6)
    backwoods(); crown, sp = fig_crown((-.15, PY, T_ + .85), 6.3, 9.4, bk, leaf, 15000, 4, lean=(.10, -.35), r0=.52, size=.10, res=10); skin([r1, crown], .028, name='SiGia')
    up_ = lambda p, m: nz(p, .5, 2) > -.12; scatter(surface_points(h['solid'], 3000, 3, None, lambda p, m: up_(p, m) and (m.y < -.3 or m.z > .4 or abs(m.x) > .6)), sp, (.5, 1.0), .75, 30, 2, 'Creeper'); scatter(surface_points(NS_, 13000, 4, None, lambda p, m: nz(p, .38, 9) > -.25 and p.y < 5), sp, (.6, 1.25), .75, 30, 3, 'Creeper2')
    wild(gd, heap, 210, 4600, (-10, 14, -13, 1.2)); scatter(surface_points([gd], 60, 21, None, lambda p, m: -3 < p.y < -.2 and abs(p.x) < 4), protos('fern_02'), (.6, 1.1), .3, 14, 8, 'FernHeap'); motes((0, -5, 3), (8, 8, 5), 300, r=(.0012, .0035)); scatter([((-5.3, -9.3, .05), (0, 0, 1)), ((-1.9, -9.5, .03), (0, 0, 1)), ((-4.6, -8.9, .03), (0, 0, 1))], protos('fern_02'), (1.2, 1.5), 0, 6, 9, 'Near')
    shot('push', travel=1.4, **CORNER)

if SHOT in ('ngo08', 'ngo09', 'ngo12'):
    # one wall left standing inside a fist of roots; ngo09: the storm that takes them both, brick by brick
    FALL = SHOT == 'ngo09'; import wreck as wk
    bk = pbr('japanese_camphor_bark', .95, tint=(.235, .262, .225), bump=1.5, moss=.52, sat=.34, grime=.75, lichen=.45, streaks=.3, rag=1.9, mossy=(.034, .050, .014)); bk = wk.ride(bk) if FALL else bk; leaf = leaf_mat(); hill = lambda x, y: bump_(x, y) + .75 * math.exp(-((y / 1.5) ** 2 + (x / 3.2) ** 2)); wall = pbr('yellow_plaster', 1.9, (.80, .74, .58), bump=.7, grime=.8, streaks=.9, moss=.7, under=('damaged_plaster', 1.7, .75), sat=.75); br = vary(pbr('painted_concrete_02', .7, (.42, .16, .09), bump=.7, moss=.40, grime=.6, streaks=.4), .5, 1.35); conc = pbr('painted_concrete_02', 1.5, (.72, .70, .66), bump=.7, grime=.9, streaks=.9, moss=.9)
    foot = lambda x, y: ((x + .3) / 2.35) ** 2 + (y / 1.35) ** 2 + .30 * noise.noise(Vector((x * 1.4, y * 1.4, 8)))      # < 1 = what the root plate tears out of the ground
    e_ = lambda u, k: noise.noise(Vector((u * .7, k, .3))) + .45 * noise.noise(Vector((u * 2.3, k, 1.3))) + .22 * noise.noise(Vector((u * 6.7, k, 2.3))); full = lambda u, z: z < 4.9 + 1.5 * e_(u, 3) - .55 * max(0, abs(u + .2) - 1.6) and -3.4 + .8 * e_(z, 7) < u < 2.6 + .8 * e_(z, 12); win = lambda p: ((-1.5 if p.x < -.09 else 1.5) * max(0, 1 - abs(p.x + .09) / .85), 0, 0) if 1.3 < p.z < 4.4 else (0, 0, 0)   # no thick root across the window
    W_ = masonry('Tuong', -4.4, 3.8, -.1, 6.9, full, -.11, br, wall, conc, bare=.34, seed=4, holes=.36, damp=.4, raw=FALL, gaps=[(-.6, .42, 1.55, 2.95), (-.79, .61, 2.94, 3.06)]); S_ = ([boxes('Gach', W_['B'], br), boxes('Vua', W_['V'], conc), boxes('To', W_['P'], wall), boxes('Manh', W_['S'], wall)] if FALL else W_) + [box('Lanh', (1.4, .26, .12), (-.09, 0, 3.0), conc, .01)]
    gd = land(hill, 'forest_leaves_03', tint=(.55, .52, .42), sat=.8, puddle=.35 if FALL else .06, moss=.5); bpy.context.view_layer.update(); SO = S_ + [gd]; top_ = [(-1.9, 4.4), (-1.0, 5.0), (-.1, 5.2), (.8, 5.1), (1.7, 4.5)]
    FEET = [(-2.65, -1, .10), (-2.05, -1, .15), (-1.5, -1, .19), (-.98, -1, .155), (.80, -1, .165), (1.28, -1, .20), (1.85, -1, .15), (2.4, -1, .10), (-2.2, 1, .14), (-1.2, 1, .18), (.9, 1, .20), (1.9, 1, .14)]; onwall = lambda p: 1 if p[2] < 4.9 and abs(p[1]) < .5 else 0
    r1 = strangle((0, 0, 5.95), 5.2, FEET, .13, 5, .36, hill, (-.09, .51, 1.55, 3.05), bk, 2, 9, name='Trunk')
    r2 = roots(SO, [(x, -.2, z - .3) for x, z in top_ + [(-.55, 5.1), (.4, 5.1)]], bk, n=2, seed=9, length=11, step=.07, r0=.030, wander=1.05, spread=.6, fork=.085, name='Big', lead=lambda p: (-p.x * .7, -p.y * .6, 5.2 - p.z), res=10); r4 = roots(SO, [(x, -.2, z - .7) for x, z in top_], bk, n=3, seed=13, length=8, r0=.016, wander=1.3, spread=.9, fork=.06, name='Re', lead=lambda p: (-p.x * .4, -p.y * .4, .7), res=4)
    r3 = curtain([(x, y, 5.0) for x in (-2.3, -1.4, 1.5, 2.4) for y in (-.6, .5)], bk, n=8, length=(1.5, 4.2), r=.008, seed=6)
    old = set(bpy.data.objects); fig_crown_ = fig_crown((0, 0, 5.95), 7.5, 8.5, bk, leaf, 13000, 4, lean=(0, -.12), r0=.42, size=.10, res=10); sp = fig_crown_[1]; lim = skin([fig_crown_[0]], .026, name='Canh') if FALL else None; top = [o for o in bpy.data.objects if o not in old and not o.hide_render]
    old = set(bpy.data.objects); scatter(surface_points(S_, 620, 3, None, lambda p, m: nz(p, .8, 2) > .12), sp, (.4, .8), .75, 30, 2, 'Creeper'); creep = [o for o in bpy.data.objects if o not in old and not o.hide_render]
    woods([(-9, 9, -.1), (-3.5, 14, -.1), (6, 11, -.1), (12, 7.5, -.1), (-14, 5, -.1), (17, 5, -.1), (0, 22, -.1), (-20, 15, -.1), (22, 14, -.1), (10, 19, -.1), (-9, 21, -.1), (3, 17, -.1), (-15, 12, -.1), (15, 15, -.1)] + ([(-24, 3, -.1), (27, 7, -.1)] if FALL else []), (1.0, 2.1), 0, (0, -10), 6, 'RungGan')
    trees([(-9, 13, 2.4, 30), (8, 15, 2.5, 260), (-20, 19, 3.2, 190), (18, 19, 3.2, 120)]); backwoods(24, 80, 80); mesh('Far', [(-90, 13, -.05), (90, 13, -.05), (90, 140, -.05), (-90, 140, -.05), (-90, -40, -.12), (90, -40, -.12)], [(0, 1, 2, 3), (4, 5, 1, 0)], pbr('forest_leaves_03', 3.5, (.30, .34, .20), bump=.8, sat=.8, moss=.8))
    bui = surface_points([gd], 130, 21, None, lambda p, m: p.y > 3.2 and abs(p.x) < 14); scatter(bui[::3], protos('shrub_02'), (1.1, 2.2), .2, 10, 7, 'Bui'); scatter(bui[1::3], protos('fern_02'), (1.9, 3.2), .2, 12, 8, 'DuongXi'); scatter(bui[2::3], protos('nettle_plant'), (1.6, 2.8), .1, 10, 9, 'Gai')
    old = set(bpy.data.objects); wild(gd, hill, 170, 4200, (-10, 12, -9, 9), False); tuft = [o for o in bpy.data.objects if o not in old and not o.hide_render and foot(*o.matrix_basis.translation.xy) < 1.08]; rb = rubble(hill, -3.9, 3.9, -2.4, 2.0, 44, [conc, wall, br, br]); model('rock_moss_set_01', (-6.5, 3.4, -.5), 40, .35); model('tree_stump_01', (4.6, -1.4, 0), 70, .8)
    if not FALL: skin([r1, fig_crown_[0]], .022, press=onwall, name='SiGia'); gnarl(r2, .006, .4, 2)
    if FALL:
        import bmesh
        from mathutils import kdtree
        T0, T1, PV = 2.30, 5.15, (1.3, 0, .55); turn = wk.topple(T0, T1, 76); npr = np.random.default_rng(3); cut = lambda u: .85 + .55 * e_(u, 30) + .22 * u; DIR = os.path.join(os.path.dirname(os.path.abspath(OUT)), 'pc2_' + SHOT)
        tt = np.arange(0, T1, 1 / 240); AA = np.maximum.accumulate([turn(t) for t in tt]); when = lambda a: np.interp(a, AA, tt)                    # degrees → second
        hollow = lambda x, y: hill(x, y) - .04 - .85 * math.sqrt(max(0, 1 - foot(x, y))); mud = pbr('brown_mud_03', .5, (.50, .37, .26), bump=1.0, rough=(.18, 1), wet=.0)
        # who holds what: the closer to a thick root, the longer a piece hangs on
        pts = [p.co.xyz for s in r1.data.splines for p in s.points if abs(p.co.y) < .55 and p.co.z < 5.3]; kd = kdtree.KDTree(len(pts)); [kd.insert(p, i) for i, p in enumerate(pts)]; kd.balance(); NG = 330
        gap = lambda c: np.array([min(abs(kd.find(Vector(p))[2]), 1) for p in c]); seeds = npr.uniform((-4.5, -.1), (3.9, 6.9), (NG, 2)); clump = lambda c: ((c[:, None, 0] - seeds[None, :, 0]) ** 2 + (c[:, None, 2] - seeds[None, :, 1]) ** 2).argmin(1)
        two = lambda L: (np.array([q[1] for q in L], float), np.array([q[0] for q in L], float)); (c1, s1), (_, s1v), (c2, s2), (c4, s4) = (two(W_[k]) for k in 'BVPS'); n2 = len(c2)
        c2 = np.concatenate((c2 - (0, .055, 0), c2 + (0, .055, 0))); s2 = np.concatenate((s2, s2)) * (1, .5, 1); C = np.concatenate((c1, c2, c4, [(-.09, 0, 3.0)])); g_ = clump(C); u_, z_ = C[:, 0], C[:, 2]; cz = np.array([cut(u) for u in u_]); pit = np.array([foot(u, 0) < 1.05 for u in u_]); stub = (z_ <= cz) & ~pit
        luck = npr.uniform(0, 1, NG + 1)[g_]; grip = np.exp(-(gap(C) / .24) ** 2); grip = np.array([grip[g_ == k].mean() if (g_ == k).any() else 0 for k in range(NG)])[g_]
        ang = 9 + 62 * np.clip(.42 * luck + .85 * grip, 0, 1.15); loose = (~stub) & ((z_ > 4.3 + 1.0 * luck) | (u_ < -2.5) | ((z_ < cz + .30) & ~pit)) & (luck < .55); ang[loose] = 4 + 26 * luck[loose]; crush = (~stub) & (u_ > .8) & (z_ < cz + 1.0); ang[crush] = 6 + 34 * luck[crush]; base = pit & (z_ < .75) & ~crush; ang[base] = 8 + 45 * luck[base]
        rel = np.where(ang < 75, when(np.minimum(ang, 75.9)), np.where(npr.uniform(0, 1, NG + 1)[g_] < .85 - .5 * grip, T1 + .13 * luck, 1e9)) + npr.uniform(0, .07, len(C)); edge_ = stub & (z_ > cz - .22 - .35 * (u_ > .7)); rel[stub] = 1e9; k_ = edge_ & (luck < .55); rel[k_] = when(5 + 40 * luck[k_]) + npr.uniform(0, .1, k_.sum())
        side = np.where(npr.uniform(0, 1, NG + 1) < .62, -1, 1)[g_]; push = np.zeros((len(C), 3)); push[crush | k_] = np.stack((npr.normal(.2, .5, len(C)), side * npr.uniform(.4, 2.0, len(C)), npr.uniform(.1, 1.3, len(C))), 1)[crush | k_]; push[~stub & (rel >= T1)] = np.stack((npr.normal(1.2, .8, len(C)), side * npr.uniform(.3, 2.2, len(C)), npr.uniform(-.5, 1.4, len(C))), 1)[~stub & (rel >= T1)]
        RUN = wk.fly(C, SEC, turn, PV, rel, stub, push, g_, hollow, 5, half=.045); a_ = len(c1); b_ = a_ + len(c2); i1, i2, i4 = np.arange(a_), np.arange(a_, b_), np.arange(b_, len(C) - 1); far = T0 - .1; run_ = lambda i: (RUN[0][:, i], RUN[1][:, i]); f_ = lambda n: os.path.join(DIR, n + '.pc2')
        w1 = shade(wk.cached('GachRoi', c1, s1, run_(i1), f_('gach'), mats=[br], first=far, rough=.05), 6, 4); w2 = wk.cached('VuaRoi', c1, s1v, run_(i1), f_('vua'), mats=[conc], first=far, rough=.05); w3 = shade(wk.cached('ToRoi', c2, s2, run_(i2), f_('to'), mats=[br, wall], first=far, faces=lambda i, k: int(k == (2 if i < n2 else 4))), 6, 5); w5 = wk.cached('ManhRoi', c4, s4, run_(i4), f_('manh'), mats=[wall], first=far); w4 = wk.cached('LanhRoi', C[-1:], np.array([(1.4, .26, .12)]), run_([len(C) - 1]), f_('lanh'), mats=[conc], first=far)
        for o in (w1, w2, w3, w4, w5):
            for k, m_ in enumerate(list(o.data.materials)): o.data.materials[k] = wk.stick(m_, o)
        print('BRICKS', len(C), 'free', int((rel < T1).sum()), 'at impact', int(((rel >= T1) & (rel < 99)).sum()), 'stay', int((rel > 99).sum()))
        # the root plate: a lens of soil comes up with the tree and leaves a hole; roots outside it snap where they enter the ground
        away = lambda p: p[2] < hill(p[0], p[1]) + .34 and foot(p[0], p[1]) > 1; (a1, b1), (a2, b2), (a4, b4) = (wk.tear(r, away, i + 1, r.name) for i, r in enumerate((r1, r2, r4))); a1, b1 = skin([a1], .022, press=onwall, name='SiGia'), skin([b1], .022, name='GocRe'); a2, b2 = gnarl(a2, .007, .4, 2), gnarl(b2, .007, .4, 2)
        disc = wk.plate((-.3, 0, .15), (2.2, 1.2, .62), hill, wk.ride(mud), bk, seed=2, n=170); near_ = lambda v: foot(v.co.x, v.co.y) < 1.7; bm = bmesh.new(); bm.from_mesh(gd.data); bmesh.ops.subdivide_edges(bm, edges=[q for q in bm.edges if near_(q.verts[0]) and near_(q.verts[1])], cuts=3, use_grid_fill=True)
        for v in bm.verts:
            if near_(v): v.co.z = hill(v.co.x, v.co.y)
        bm.to_mesh(gd.data); bm.free(); gd.data.polygons.foreach_set('use_smooth', [True] * len(gd.data.polygons)); gd.shape_key_add(name='Basis'); ho = gd.shape_key_add(name='Ho')
        for i, v in enumerate(gd.data.vertices):
            if foot(v.co.x, v.co.y) < 1: ho.data[i].co.z = v.co.z - 1.8
        for t, v in ((0, 0), (when(.8), 0), (when(5), 1)): ho.value = v; ho.keyframe_insert('value', frame=1 + t * 60)
        ax, ay = 100, 68; Vh = [(-3.2 + 5.8 * i / ax, -1.9 + 3.8 * j / ay) for j in range(ay + 1) for i in range(ax + 1)]; mesh('LongHo', [(x, y, hollow(x, y) + .05 * noise.noise(Vector((x * 5, y * 5, 3))) * (foot(x, y) < .9)) for x, y in Vh], [(j * (ax + 1) + i, j * (ax + 1) + i + 1, (j + 1) * (ax + 1) + i + 1, (j + 1) * (ax + 1) + i) for j in range(ay) for i in range(ax)], mud, True)
        for o in rb:
            if foot(o.location.x, o.location.y) < 1.2: bpy.data.objects.remove(o)
        # soil: thrown up along the tear, then crumbs that keep raining from the underside of the plate
        n = 700; q_ = npr.uniform(0, 2 * math.pi, n); w_ = 1 + npr.normal(0, .07, n); cl = np.stack((-.3 + 2.35 * np.cos(q_) * w_, 1.35 * np.sin(q_) * w_, np.zeros(n)), 1); cl = cl[cl[:, 0] < 1.0]; n = len(cl); cl[:, 2] = [hill(x, y) - .10 for x, y in cl[:, :2]]; a_ = 3 + 45 * npr.uniform(0, 1, n) ** 1.4; rc = when(a_) + npr.uniform(0, .05, n); rate = np.interp(rc, tt[1:], np.diff(AA) * 240) / 100
        wk.cached('Dat', cl, npr.uniform(.02, .10, n)[:, None] * npr.uniform(.7, 1.4, (n, 3)), wk.fly(cl, SEC, rel=rc, still=np.ones(n, bool), vel=np.stack((npr.uniform(.2, 2.4, n), npr.normal(0, .9, n), npr.uniform(1.2, 3.2, n)), 1) * (.55 + rate)[:, None], ground=hollow, seed=6, kick=.3, spin=6, half=.02, heap=.0002), f_('dat'), wk.LUMP, [mud], first=far, rough=.22, gone=rc)
        n = 900; q_ = npr.uniform(0, 2 * math.pi, n); w_ = np.sqrt(npr.uniform(0, 1, n)); cl = np.stack((-.3 + 2.1 * np.cos(q_) * w_, 1.12 * np.sin(q_) * w_, .10 - .56 * np.sqrt(1 - w_ ** 2)), 1); rc = when(16 + 58 * npr.uniform(0, 1, n)) + npr.exponential(.25, n)
        wk.cached('DatRoi', cl, npr.uniform(.012, .06, n)[:, None] * npr.uniform(.7, 1.4, (n, 3)), wk.fly(cl, SEC, turn, PV, rc, np.zeros(n, bool), ground=hollow, seed=9, kick=.4, spin=5, half=.02, heap=.0002), f_('dat2'), wk.LUMP, [mud], first=far, rough=.22, gone=rc)
        n = 520; cl = np.stack((npr.uniform(4.6, 12.5, n), npr.normal(-.6, 1.9, n), np.zeros(n)), 1); cl[:, 2] = [hill(x, y) - .08 for x, y in cl[:, :2]]; rc = T1 - .10 + .012 * cl[:, 0] + npr.uniform(0, .10, n)
        wk.cached('Bun', cl, npr.uniform(.015, .07, n)[:, None] * npr.uniform(.7, 1.4, (n, 3)), wk.fly(cl, SEC, rel=rc, still=np.ones(n, bool), vel=np.stack((npr.normal(.8, 1.5, n), np.sign(cl[:, 1] + .6) * npr.uniform(.2, 2.8, n), npr.uniform(1.2, 5.6, n)), 1), ground=hill, seed=7, kick=.3, spin=8, half=.02, heap=.0001), f_('bun'), wk.LUMP, [mud], first=far, rough=.22, gone=rc)
        n = 900; cl = np.stack((npr.uniform(3.5, 14, n), npr.normal(-.8, 2.6, n), npr.uniform(.3, 6.5, n)), 1); rc = T1 - .12 + npr.uniform(0, 1, n) ** 2 * .5
        wk.cached('LaBay', cl, npr.uniform(.07, .15, n)[:, None] * np.array((1, 1, 1.0)), wk.fly(cl, SEC, rel=rc, still=np.ones(n, bool), vel=np.stack((npr.normal(1, 2.4, n), npr.normal(-.8, 2.4, n), npr.uniform(-.5, 5.5, n)), 1), ground=hill, seed=8, spin=7, half=.01, drag=1.9, wind=(3.4, -.5, .2)), f_('la'), wk.LEAF, [plain('LaRoi', (.075, .115, .035), .65)], first=far, gone=rc)
        # leaves of the wall go when their bricks go
        kb = kdtree.KDTree(len(C)); [kb.insert(p, i) for i, p in enumerate(C)]; kb.balance()
        for o in creep:
            r_ = rel[kb.find(o.matrix_world.translation)[1]]
            if r_ < 99: s_ = o.scale.copy(); o.keyframe_insert('scale', frame=1 + r_ * 60); o.scale = s_ * .001; o.keyframe_insert('scale', frame=1 + (r_ + .2) * 60); o.scale = s_
        for o in S_: bpy.data.objects.remove(o)
        pv = put(None, 'Truc'); pv.location = PV; pw = put(None, 'Tan'); pw.location = (0, 0, 5.95); bpy.context.view_layer.update()

        def hang(objs, to):
            inv = to.matrix_world.inverted()
            for o in objs:
                if not o.parent: mw = o.matrix_world.copy(); o.parent = to; o.matrix_parent_inverse = inv; o.matrix_world = mw
        hang(top, pw); hang([pw, a1, a2, a4, r3] + disc + creep + tuft, pv); q0 = None                                                         # the crown rides on the trunk: sways, lags in the fall, whips on when it lands
        for k in range(int(SEC * 60) + 3):
            t = k / 60; pv.rotation_euler = (0, math.radians(turn(t)), 0); pv.keyframe_insert('rotation_euler', frame=1 + k); rate = (turn(min(t, T1 - .02)) - turn(min(t, T1 - .02) - .02)) / .02; sway = 1.7 * math.sin(t * 2.6) + .9 * math.sin(t * 4.3 + 1); hold = 1 - wk._smooth((t - T0 - .6) / 1.2); lag = -.085 * rate
            if t > T1: q = t - T1; lag = math.exp(-2.8 * q) * (lag * math.cos(9 * q) + 11 * math.sin(9 * q))
            pw.rotation_euler = (0, math.radians(sway * hold + lag), 0); pw.keyframe_insert('rotation_euler', frame=1 + k)
        for i, (x, y, dt, r_, dn, z) in enumerate(((4.5, -.3, 0, 1.3, 1.0, .7), (7, .2, .05, 1.6, 1.0, .7), (9.5, -.5, .12, 1.8, 1.0, .7), (1.7, -.4, -.75, .8, .7, 1.2), (3.2, -.5, .02, 1.3, .9, .9))): puff((x, y, z), T1 + dt, r_, dn, (.38, .37, .35), 2.4, .5, .3, i)
        rain((34, 22, 16), (2, -4, 0), 21000, 10.5, 16.0, .55, alpha=.17); wl = lamp('AREA', (-9, 14, 15), (2, 0, 4), 1, 8800, 12, spec=.6, volume=.5, name='Chop'); fl = lambda a, p: [(a, 1500), (a + .03, p), (a + .09, p * .16), (a + .15, p * .75), (a + .50, 1500)]; knob(wl.data, 'energy', [(0, 1500)] + fl(2.38, 60000) + fl(4.30, 80000) + fl(T1 + .30, 60000)); lamp('AREA', (-7, -12, 9), (1, 0, 3), 1100, 7600, 7, spec=.35, volume=0, name='Ven')
        shot('static', 28, 4, (-2.4, -14.5, 1.25), (2.2, 0, 4.2), 0, focus=(0, 0, 3))
    elif SHOT == 'ngo12': motes((0, -2.5, 2.4), (4, 4, 3.5), 260, r=(.0008, .0024)); shot('push', 50, 2.8, (1.6, -5.6, 1.5), (-.1, 0, 2.45), .7, focus=(-.3, -.15, 2.4))
    else: motes((0, -4, 3), (8, 7, 5), 300, r=(.0012, .0035)); shot('orbit', 35, 4, (-3.8, -10.4, 1.45), (0, 0, 3.35), 22, focus=(0, 0, 3))


def giant(x, y, r=.8, h=16, seed=1, mat=None, fins=6):
    """A forest giant: a fluted trunk on plank buttresses."""
    rr = random.Random(seed); A_ = [rr.uniform(0, 6.283) for _ in range(fins)]; n, m = 96, 60; V = []; ph = rr.uniform(0, 9); lx, ly = rr.uniform(-.06, .06), rr.uniform(-.06, .06)
    for j in range(m + 1):
        z = h * (j / m) ** 1.7
        for i in range(n):
            a = i / n * 6.2832; fin = max(math.exp(-((math.atan2(math.sin(a - b), math.cos(a - b)) / .16) ** 2)) for b in A_); w_ = r * (1 - .035 * z) * (1 + .10 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z * .35 + ph)))) + fin * r * 2.0 * math.exp(-z / (.95 * r + .3)); V.append((x + lx * z + w_ * math.cos(a), y + ly * z + w_ * math.sin(a), z - .3))
    return mesh('DaiThu', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], mat, True)


if SHOT == 'ngo10':
    bk = bark(tint=(.34, .31, .26), moss=.75); leaf = leaf_mat(); mound = lambda x, y: bump_(x, y) * 1.4 + .95 * (1 / (1 + math.exp(-(y + .4) * 3.2))) * (1 / (1 + math.exp((abs(x) - 2.1) * 4))) + .8 * (1 / (1 + math.exp(-(y + .4) * 3.2))) * (1 / (1 + math.exp((abs(x - 5.0) - 1.9) * 4))) + .8 * (1 / (1 + math.exp(-(y + .4) * 3.2))) * (1 / (1 + math.exp((abs(x + 5.0) - 1.9) * 4)))
    gd = land(mound, 'forest_leaves_03', tint=(.62, .56, .44), sat=.85, puddle=.03, moss=.45); mesh('Far', [(-120, 13, .1), (120, 13, .1), (120, 140, .1), (-120, 140, .1), (-120, -40, -.2), (120, -40, -.2), (15, 13, .0), (15, -40, .0), (-15, 13, .0), (-15, -40, .0)], [(0, 1, 2, 3), (6, 7, 5, 1), (0, 4, 9, 8)], pbr('forest_leaves_03', 3.5, (.5, .5, .42), bump=.8, sat=.7)); bpy.context.view_layer.update()
    G_ = [(.7, 1.6, .85, 18, 3), (-7.2, 3.6, .7, 17, 8), (7.8, 4.6, .8, 18, 12), (-3.0, 9.5, .6, 17, 15), (4.2, 12, .7, 18, 21), (14.5, 9, .8, 18, 25), (-13, 10, .8, 18, 31), (11.5, -1.5, .55, 16, 33), (21, 4, .8, 18, 37), (0, 20, .8, 18, 41), (-8, 19, .7, 18, 43), (10, 20, .7, 18, 47), (27, 13, .9, 18, 51)]
    gs = [giant(x, y, r, h_, s, bk) for x, y, r, h_, s in G_]; rg = random.Random(9); backwoods(20, 70, 60, 7)
    for i in range(70): o = gs[i % 13].copy(); bpy.context.scene.collection.objects.link(o); o.location = (rg.uniform(-1, 1) * (30 + 18 * i / 70) - G_[i % 13][0], 24 + 46 * i / 70 - G_[i % 13][1], 0)
    roots([gs[0], gd], [(.7 + math.cos(a) * 1.0, 1.6 + math.sin(a) * 1.0, 7.5) for a in (3.6, 4.2, 4.8, 5.4)], bk, n=2, seed=4, length=11, r0=.07, name='Leo')
    crown, sp = fig_crown((.8, 1.6, 10.5), 6.0, 8.5, bk, leaf, 9000, 4, lean=(0, -.3), r0=.30, size=.11); rn = random.Random(3); can = []
    while len(can) < 15000:
        p = Vector((rn.uniform(-20, 26), rn.uniform(-14, 26), rn.uniform(10.5, 16)))
        if nz(p, .16, 5) > .02 + .10 * (abs(p.x - 2) < 5 and p.y < 0): can.append((p, Vector((rn.gauss(0, .5), rn.gauss(0, .5), 1)).normalized()))
    scatter(can, sp, (1.6, 3.2), .6, 40, 6, 'Tan'); VT = [(rn.uniform(-9, 11), rn.uniform(-3, 8), rn.uniform(10, 13)) for _ in range(26)]; vn_ = curtain(VT, bk, n=3, length=(4, 9.5), r=.016, seed=6, spread=.5)
    for k in reversed(range(26)):                 # no vine hangs from an empty sky
        x, y, z = VT[k]
        if not any(abs(p.x - x) < .7 and abs(p.y - y) < .7 and p.z > z - .3 for p, _ in can): [vn_.data.splines.remove(vn_.data.splines[3 * k]) for _ in range(3)]
    old = set(bpy.data.objects)
    for k in (2, 4, 5, 7, 8, 11, 12): t_ = sum((v.co for v in gs[k].data.vertices[-96:]), Vector()) / 96; fig_crown(t_ - Vector((0, 0, .7)), 5.0, 2.8, bk, leaf, 3400, 60 + k, r0=.17, size=.16)
    for o in set(bpy.data.objects) - old: o.visible_shadow = False
    trees([(-5.2, 1.0, 1.1, 30), (4.4, 1.8, 1.2, 150), (9.5, 1.5, 1.4, 260), (-10, 6.5, 1.8, 80), (2.0, 8.5, 1.7, 40), (16, 3, 1.6, 300), (13, 14, 2.2, 90)])
    for i, (x, y, s, r) in enumerate(((3.2, -1.4, .85, 0), (-4.6, -1.3, .9, 80), (6.5, -2.0, 1.1, 200), (-7.8, -1.0, 1.1, 140), (-1.7, .4, .6, 60))): model('shrub_02', (x, y, mound(x, y) - .1), r, s, pick='shrub_02_' + 'abdab'[i])
    model('rock_moss_set_01', (7.6, -4.2, -.75), 200, .34); model('dead_tree_trunk_02', (2.4, -4.6, .0), 24, 1.1); wild(gd, mound, 420, 900, (-11, 14, -13, 8), False); scatter(surface_points([gd], 240, 31, None, lambda p, m: -9 < p.y < 6 and -10 < p.x < 13 and nz(p, .5, 3) > 0), protos('moss_01'), (.8, 1.6), .5, 10, 5, 'Reu') if False else None
    motes((0, -4, 3), (9, 8, 6), 420, r=(.0012, .0035)); scatter([((-5.3, -9.3, .05), (0, 0, 1)), ((-1.9, -9.5, .03), (0, 0, 1)), ((-4.6, -8.9, .03), (0, 0, 1))], protos('fern_02'), (1.2, 1.5), 0, 6, 9, 'Near'); shot('push', travel=1.4, **CORNER)

if SHOT == 'ngo11':
    import bmesh
    # straight down through the forest: house plots that sank into the earth, soft and uneven, yet still in line along a lane nobody walks
    LOTS = [(-15.4, 5.2, 1.9, 3.6, .75, 5), (-11.5, 5.9, 1.5, 2.6, .42, -9), (-7.5, 5.2, 2.0, 3.9, 1.05, 3), (-3.3, 5.6, 1.6, 3.0, .60, 11), (.8, 5.0, 1.9, 3.5, .95, -5), (4.9, 6.3, 1.4, 2.2, .35, 14), (9.0, 5.3, 2.1, 3.8, 1.10, -3), (13.5, 5.6, 1.7, 3.0, .62, 8), (-13.5, -5.4, 1.7, 3.1, .60, -8), (-9.3, -5.0, 2.1, 3.7, 1.05, 4), (-5.1, -5.9, 1.4, 2.4, .40, -15), (-1.0, -5.2, 1.9, 3.7, .90, 6), (3.2, -5.6, 1.7, 2.9, .55, -7), (7.5, -5.1, 2.0, 3.8, 1.10, -2), (11.7, -6.0, 1.5, 2.5, .45, 12), (15.6, -5.2, 1.9, 3.5, .80, 5)]

    FIRM = {2: 1, 4: 1, 6: -1, 9: -1, 11: -1, 13: -1}      # mid-frame the walls held longer: straight sides and two corners; the side named here has slumped

    def uv_(i, x, y): cx, cy, w_, l_, h_, a = LOTS[i]; c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); return ((x - cx) * c + (y - cy) * d) / w_, ((y - cy) * c - (x - cx) * d) / l_

    def top_(x, y):
        q = Vector((x * .42, y * .42, 4)); wx, wy = .75 * noise.noise(q) + .28 * noise.noise(q * 3.1), 1.1 * noise.noise(q + Vector((9, 3, 1))) + .3 * noise.noise(q * 2.7 + Vector((2, 8, 0))); s = 0
        for i, (cx, cy, w_, l_, h_, a) in enumerate(LOTS):
            if abs(x - cx) > 6 or abs(y - cy) > 8: continue
            f = FIRM.get(i, 0); u, v = uv_(i, x + wx, y + wy); hard = 0
            if f: uf, vf = uv_(i, x + .16 * wx, y + .13 * wy); v = vf; hard = uf * f < 0; u = uf if hard else u
            e = 1.55 * h_ * (1.36 if f else 1) * math.exp(-.70 * (u * u) ** (6 if hard else 1.9) - .70 * (v * v) ** (7 if f else 1.9)) * (1 + (.22 if f else .55) * noise.noise(Vector((x * .55, y * .55, cx)))); s = math.sqrt(s * s + e * e)
        return s

    def rim_(x, y): return any(abs(u) < 1 + .9 / LOTS[i][2] and abs(v) < 1 + .9 / LOTS[i][3] for i in FIRM for u, v in (uv_(i, x, y),))      # on and beside those: hardly a fern, so the edge can be read
    H_ = lambda x, y: bump_(x, y) * .9 + top_(x, y); gd = ground('Dat', -24, 24, -15, 15, 300, H_, pbr('forest_leaves_03', 2.6, (.52, .47, .35), bump=1.0, sat=.80, moss=.20)); ground('Reu', -24, 24, -15, 15, 300, lambda x, y: H_(x, y) + max(-.12, min(.05, .16 * (top_(x, y) - .50) + .16 * noise.noise(Vector((x * .9, y * .9, 7))) + .07 * noise.noise(Vector((x * 4, y * 4, 2))))), pbr('forest_leaves_03', 2.6, (.46, .50, .30), bump=1.0, sat=.9, moss=.62)); bpy.context.view_layer.update(); leaf = leaf_mat(); bk = pbr('japanese_camphor_bark', .95, tint=(.185, .205, .170), bump=1.5, moss=.62, sat=.34, grime=.75, lichen=.45, streaks=.3, rag=1.9, mossy=(.034, .050, .014)); rn = random.Random(5)
    G_ = [(-14.6, 3.6, .60, 3), (-9.4, 7.9, .45, 8), (-5.6, 3.3, .52, 12), (2.9, 7.4, .46, 15), (7.3, 3.7, .62, 21), (11.4, 7.9, .42, 25), (16.2, 2.4, .50, 31), (-11.6, -3.6, .55, 33), (-7.2, -7.8, .46, 37), (-3.0, -4.4, .40, 41), (5.4, -7.0, .52, 43), (9.8, -3.3, .56, 47), (14.0, -7.6, .55, 51), (-16.8, -1.0, .45, 53), (1.2, -8.8, .38, 57), (-1.4, 9.0, .36, 59)]; W_ = []
    for x, y, r, s in G_:
        tr = giant(x, y, r, 24, s, bk, 5); tr.location.z = H_(x, y); st = bpy.data.objects.new('Goc', tr.data.copy()); bpy.context.scene.collection.objects.link(st); st.location = tr.location; bm = bmesh.new(); bm.from_mesh(st.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 3.2], context='VERTS'); bm.to_mesh(st.data); bm.free(); tr.visible_shadow = False; st.visible_camera = False; a0 = rn.uniform(0, 6.28); nr = rn.randint(3, 5); rf = random.Random(s); AF = [rf.uniform(0, 6.283) for _ in range(5)]
        for i, a in enumerate(AF + [a0 + i / nr * 6.283 for i in range(nr)]):
            fin = i < 5; p = Vector((x, y, 0)); n = 34; ln = r * rn.uniform(6, 13); P, Q = [], []; w0 = r * (rn.uniform(.30, .40) if fin else rn.uniform(.10, .22))
            for j in range(n + 1): t = j / n; a += (.22 if j > 9 or not fin else .03) * noise.noise(Vector((j * .33, s, i * 5.1))); p = p + Vector((math.cos(a), math.sin(a), 0)) * ln / n; w = w0 * (1 - t) ** .8 + .008; P.append((p.x, p.y, H_(p.x, p.y) + w * (.30 - 1.2 * t ** 3 + .5 * noise.noise(Vector((p.x * 1.1, p.y * 1.1, s)))))); Q.append(w)
            W_.append((P, Q))
    tubes('ReNoi', W_, 1.0, bk, 10)
    wet_ = lambda p: H_(p.x, p.y) < .34; dye(protos('grass_medium_01', 'LOD0'), (.95, 1.2, .60), 1.1, 1.9); scatter(surface_points([gd], 26000, 2, None, lambda p, m: top_(p.x, p.y) > .40 + .7 * nz(p, .8, 3)), protos('grass_medium_01', 'LOD0'), (.6, 1.5), .4, 14, 1, 'Grass')
    scatter(surface_points([gd], 5200, 3, None, lambda p, m: wet_(p) and nz(p, .33, 6) > (.16 if abs(p.y) < 1.5 else -.16) and (not rim_(p.x, p.y) or nz(p, 1.9, 5) > .30)), protos('fern_02'), (.8, 2.1), .2, 12, 2, 'Fern'); scatter(surface_points([gd], 900, 13, None, lambda p, m: not wet_(p) and nz(p, .4, 8) > .0 and (not rim_(p.x, p.y) or nz(p, 1.9, 5) > .34)), protos('fern_02'), (.6, 1.3), .3, 12, 7, 'FernDinh'); scatter(surface_points([gd], 1500, 9, None, lambda p, m: nz(p, .3, 11) > .05 and (not rim_(p.x, p.y) or nz(p, 1.9, 5) > .34)), protos('nettle_plant'), (.6, 1.2), 0, 8, 3, 'Nettle')
    for i, (x, y, s, r) in enumerate(((-9.6, .6, 1.0, 0), (6.2, -1.0, 1.2, 80), (12.6, .9, 1.1, 200), (-2.2, .4, .8, 140), (2.4, 9.4, 1.0, 60), (-12.4, -8.8, 1.1, 20), (-5.6, -6.4, .9, 250), (5.2, 6.0, 1.1, 310), (-11.8, 6.6, .9, 35), (12.0, -6.2, 1.0, 170))): model('shrub_02', (x, y, H_(x, y) - .1), r, s, pick='shrub_02_' + 'abdab'[i % 5])
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.angle = math.radians(1.6)
    model('dead_tree_trunk_02', (2.0, 1.2, H_(2.0, 1.2) - .1), 64, 1.0)
    src = [leaf_spray('Vom%d' % k, leaf, 16, .10, .42, k + 4, .6) for k in range(6)]; [(setattr(o, 'hide_render', True), setattr(o, 'hide_viewport', True)) for o in src]; can = []
    while len(can) < 17000:                       # the roof of the forest, open where the lens looks through; it throws the dapples
        p = Vector((rn.uniform(-32, 42), rn.uniform(-26, 36), rn.uniform(12, 19))); k = (27 - p.z) / 28 * 36 / 2
        if nz(p, .17, 5) > .03 and (abs(p.x) > k * 1.02 or abs(p.y) > k * .5625 * 1.02): can.append((p, Vector((rn.gauss(0, .5), rn.gauss(0, .5), 1)).normalized()))
    scatter(can, src, (1.6, 3.2), .6, 40, 6, 'Tan'); motes((0, 0, 8), (12, 7, 9), 260, r=(.0015, .004)); shot('push', 28, 5.6, (0, -.2, 27), (0, 0, 0), 2.2, focus=(0, 0, .5))
done(OUT, 1280, 512)
