# A08 the house twenty years later. blender -b -P nha.py -- <out.blend> [seconds]
import sys, os; sys.path.insert(0, os.path.join(os.environ.get('CINEMA_SKILL', os.path.expanduser('~/.claude/skills/cinema-3d-video')), 'engine/blender'))
from vn import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; SEC = float(a[1]) if len(a) > 1 else 4
new(SEC, 60, samples=32); R = random.Random(7)
light('jungle', PH + '/hdri/kloofendal_48d_partly_cloudy_puresky.hdr', rot=60, elev=36, azim=122, sun=17, k=4300, sky=.75, fill=.40, fog=.0038, exposure=.25, falloff=7)
bark = pbr('japanese_camphor_bark', .55, (.31, .285, .24), bump=1.0, moss=.55, sat=.55, grime=.3); leaf = leaf_mat()


def house(x, **k):
    old = set(bpy.data.objects); q = tube_house(age=1.0, **k)
    for o in set(bpy.data.objects) - old: o.location.x += x
    return q


h = tube_house(age=1.0, seed=3)
nb = [house(-4.0, w=3.9, floors=2, H0=3.0, seed=8, paint=(.62, .78, .74), tank=False, number=False, tex='white_plaster_02'), house(4.05, w=4.0, floors=2, H0=3.8, H=2.9, seed=12, paint=(.95, .66, .52), tank=True, number=False, tex='white_plaster_02'),
      house(-7.9, w=3.8, floors=4, seed=15, H0=3.6, paint=(1, .93, .80), number=False), house(8.1, w=4.0, floors=3, seed=19, H0=3.1, H=3.0, paint=(.70, .80, .84), tank=False, number=False, tex='white_plaster_02'), house(12.3, w=4.2, floors=2, seed=23, paint=(1, .9, .7), number=False)]
bpy.context.view_layer.update(); NS_ = [o for q in nb for o in q['solid']]
# the lane: broken paving gone to soil, puddles
n, m = 84, 120; V = [(-15 + 30 * i / m, -20 + 21 * j / n, .13 * noise.noise(Vector((i * .27, j * .27, 3))) + .05 * noise.noise(Vector((i * .9, j * .9, 5)))) for j in range(n + 1) for i in range(m + 1)]
gd = mesh('Ground', V, [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(n) for i in range(m)], pbr('overgrown_concrete_pavers', 2.4, (.40, .46, .40), sat=.22, bump=.9, puddle=.16, moss=.30, wet=.5), True)
far = pbr('leafy_grass', 3.5, (.5, .5, .42), bump=.8, sat=.7); mesh('Far', [(-90, -.4, -.06), (90, -.4, -.06), (90, 140, -.06), (-90, 140, -.06), (90, -60, -.10), (15, -60, -.10), (15, -.4, -.06)], [(0, 1, 2, 3), (6, 5, 4, 1)], far)
for x, y, s, r in ((-11.5, 9, 2.6, 30), (3.5, 12, 2.7, 150), (11.5, 7, 2.4, 260), (-3.8, 11, 2.3, 80), (24, 8, 2.8, 40), (31, 2, 2.6, 300), (40, 12, 3.4, 90), (36, -9, 2.4, 190), (16.5, 1.0, 1.7, 10), (20, -4.0, 1.9, 120), (15.4, -3.6, .9, 200)): model('tree_small_02', (x, y, -.3), r, s, pick='small_02_LOD1')
for i, (x, y, s, r) in enumerate(((3.9, -1.5, .85, 0), (-4.6, -1.3, .9, 80), (6.5, -2.0, 1.1, 200), (-7.4, -1.8, 1.0, 140), (1.9, -1.2, .55, 60))): model('shrub_02', (x, y, -.1), r, s, pick='shrub_02_' + 'abdab'[i])
W = pole((2.55, -3.1, 0)); W2 = pole((15.6, -2.9, -.25)); wires([(p, (R.uniform(-1.6, 1.7), -.06, R.uniform(5.6, 6.6))) for p in W[:5]] + [(p, (p.x - 14, -3.4 + R.uniform(-.3, .3), p.z + R.uniform(-.6, .4))) for p in W] + list(zip(W, W2)) + [(p, (p.x + R.uniform(1.5, 4), p.y + R.uniform(-2, .5), .1)) for p in W2[1:7:2]] + [(p, (p.x + 16, p.y + .5, p.z + R.uniform(-.4, .2))) for p in W2[::2]], sag=.8)
model('exterior_aircon_unit', (1.05, -.36, 5.55), 180, 1.0, pick='rusted')
# the strangler: scanned roots at the foot, grown ones over the front, thin ones hanging free
SO = h['solid'] + [gd]
roots(SO, h['starts'], bark, n=3, seed=5, length=12, r0=.050, wander=.75, fork=.075, name='Big', lead=(-.25, .8, -.35))
roots(SO, [(x, -.05, h['top'] + .9) for x in (1.6, 1.3, .9, -.2, -1.2, -1.6)], bark, n=3, seed=8, length=14, r0=.15, wander=.62, spread=.55, fork=.05, name='Trunk', lead=(0, .75, -.45))
roots(NS_ + [gd], [(x, -.05, 7.4) for x in (-2.4, -3.0, 2.4, 3.1, 4.4)], bark, n=2, seed=15, length=9, r0=.05, name='Next')
curtain([(x, -1.02, z) for z in (6.4, 3.3) for x in (-1.7, -1.0, -.2, .6, 1.3, 1.8)] + [(x, -.26, h['top'] - .05) for x in (-1.6, -.5, .7, 1.5)] + [(x, -.26, 6.1) for x in (-5, -3, 3.4, 4.8)], bark, n=8, length=(.8, 3.4), r=.006, seed=6)
crown, sp = fig_crown((.5, .5, h['top'] + .6), 5.6, 6.4, bark, leaf, 11000, 4, lean=(-.05, -.60), r0=.22, size=.10)
nz = lambda p, s, k: noise.noise(p * s + Vector((k, 0, 0)))
front = lambda p, m: p.y < .02 and m.y < -.3
scatter(surface_points(h['solid'], 3600, 3, (-.3, .5), lambda p, m: front(p, m) and nz(p, .55, 2) > -.05), sp, (.55, 1.05), .75, 30, 2, 'Creeper')
scatter(surface_points(NS_, 9000, 4, (-.3, .5), lambda p, m: front(p, m) and nz(p, .38, 9) > -.10), sp, (.6, 1.2), .75, 30, 3, 'Creeper2')
gp = lambda k, sd, lo, hi: surface_points([gd], k, sd, None, lambda p, m: -13 < p.y < -.6 and -10 < p.x < 14 and lo < abs(p.y + 5.2 + .9 * nz(p, .35, 1)) < hi)
dye(protos('grass_medium_01', 'LOD0'), (.95, 1.2, .60), 1.1, 2.1); scatter(gp(5400, 1, .8, 8), protos('grass_medium_01', 'LOD0'), (1.5, 3.1), .3, 12, 1, 'Grass'); scatter(gp(2600, 11, 0, 1.2), protos('grass_medium_01', 'LOD0'), (.6, 1.2), .3, 12, 4, 'GrassLow')
scatter(gp(150, 2, 2.4, 8), protos('fern_02'), (.8, 1.5), .2, 10, 2, 'Fern'); scatter(gp(120, 3, 2.2, 8), protos('nettle_plant'), (.7, 1.2), 0, 8, 3, 'Nettle')
motes((0, -5, 3), (8, 8, 5), 300, r=(.0012, .0035))
scatter([((-5.3, -9.3, .05), (0, 0, 1)), ((-1.9, -9.5, .03), (0, 0, 1)), ((-4.6, -8.9, .03), (0, 0, 1))], protos('fern_02'), (1.2, 1.5), 0, 6, 9, 'Near')
shot('push', 19, 2.8, (-4.1, -11.6, .95), (.15, 0, 4.75), 1.4, focus=(0, -.6, 3.2))
done(OUT, 1280, 512)
for i in sorted(bpy.data.images, key=lambda i: -i.size[0] * i.size[1] * max(i.depth, 1))[:12]: print('IMG', i.name, tuple(i.size), i.depth)
print('IMGS', len(bpy.data.images), 'GP %.2f' % (sum(i.size[0] * i.size[1] for i in bpy.data.images) / 1e9))
