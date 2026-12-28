# The four bowls in the flood mud: bep09 (sinking) and bep10 (weeks later). blender -b -P bun.py -- blender/out/bep09.blend 2.7
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
S_ = SHOT; start(32); n3 = lambda x, y, s, k=0: nvec(Vector((x * s, y * s, k)))
mud = pbr('brown_mud_leaves_01', 1.3, (.62, .50, .36), bump=.7, wet=.9, puddle=.25) if S_ == 'bep10' else pbr('brown_mud_leaves_01', 1.3, (.30, .235, .15), bump=.8, sat=.35)
if S_ == 'bep09':
    light('overcast', GREY, leak=True, air=False, elev=62, azim=-20, sun=0, sky=.0, fill=.12, exposure=.55); world(None, 1.0, .9, color=(.150, .118, .048))
    f = lambda x, y: .035 * n3(x, y, 1.6).x + .012 * n3(x, y, 6, 3).y + .004 * n3(x, y, 22, 5).x
    ground('Bun', -7, 7, -2.5, 9, 220, f, mud)
    SP = lamp('SPOT', (.35, 1.1, 2.6), (0, .15, 0), 420, 5000, 1.1, volume=1.0, angle=50, name='TroiQuaNuoc'); lamp('AREA', (0, .3, 2.2), (0, .2, 0), 26, 5600, 2.6, 2.0, volume=1.0, name='NuocSang'); lamp('AREA', (-.6, -1.6, .8), (0, .1, .1), 1.6, 5200, .8, .6, volume=.0, name='Mat')
    fog(.30, (.62, .50, .22), (15, 13, 3.4), (0, 3, .7), g=.62, falloff=40, patchy=.6, base=1)
    for i, (x, y, t0, r) in enumerate(((-.17, .02, -.9, 20), (.10, .17, .10, 80), (.30, -.04, .75, 160), (-.02, .42, .45, 250))):
        g = put(None, 'chim'); b = bowl((0, 0, 0), 0); b = b if hasattr(b, 'parent') else b[0]; b.parent = g; z0 = f(x, y); T = 2.2
        P = []; R = []
        for k in range(0, 40):
            t = k * .1; q = (t - t0) / T; h = max(0, 1 - q) * .40 if q > 0 else .40 - q * .40; sw = min(1, h / .10)
            P.append((t, (x + .035 * sw * math.sin(t * 2.6 + i * 2), y + .02 * sw * math.cos(t * 2.1 + i), z0 - .012 + h))); R.append((t, (sw * 16 * math.sin(t * 2.6 + i * 2 + .8) + (1 - sw) * (8, -14, 11, -6)[i], sw * 13 * math.cos(t * 2.2 + i) + (1 - sw) * (-10, 6, 13, 9)[i], r + 24 * min(t, max(t0 + T, .01)))))
        move(g, P, R)
    chopsticks((-.34, .30, f(-.34, .30) + .012), (-.14, .36, f(-.14, .36) + .010), pbr('worn_planks', .5, (.95, .72, .42), bump=.1)); motes((0, .2, .45), (1.8, 2.0, 1.1), 1500, r=(.0004, .0012), color=(.55, .50, .32), strength=.22, drift=.02)
    shot('push', 50, 2.8, (.03, -1.18, .30), (.05, .15, .13), .13, focus=(.10, .12, .10)); murk((.150, .118, .048), 1.75, 2.2)
else:
    light('dawn', MIST, rot=20, leak=False, air=False, elev=15, azim=38, sun=7.5, k=4200, sky=.8, fill=.40, exposure=.25, soft=1.5)
    f0 = lambda x, y: .020 * n3(x, y, 2.2).x + .007 * n3(x, y, 9, 3).y + .0022 * n3(x, y, 34, 5).x
    BW = ((-.155, .03, 14, (17, -9)), (.055, .13, 120, (-8, 14)), (.235, -.01, 200, (9, 21)), (-.03, .35, 300, (-20, -6)))
    def f(x, y):
        z = f0(x, y)
        for bx, by, _, _ in BW: d = math.hypot(x - bx, y - by); z += .010 * math.exp(-((d - .068) / .018) ** 2)
        return z
    ground('Bun', -1.6, 1.6, -1.0, 3.2, 420, f, mud)
    for i, (x, y, r, (tx, ty)) in enumerate(BW):
        g = put(None, 'vui'); b = muddy(bowl((0, 0, 0), r), z=(.024, .014, .030, .034)[i]); b.parent = g; g.location = (x, y, f0(x, y) - .024); g.rotation_euler = (math.radians(tx), math.radians(ty), 0)
        lathe('BunTrongBat', [(0, .031), (.030, .029), (.046, .034)], mud, 48, (0, 0, 0)).parent = g
    box('NuocDong', (3.0, 4.0, .002), (0, 1.1, -.0095), water('NuocDong', ((.10, .07, .04), (.13, .09, .05)), .03, .6, .02, (0, 0), rain=0.0))
    model('fern_02', (-.52, .85, 0), 30, .30); lf = leaf_spray('LaKho', leaf_mat('LaKho', (.13, .075, .02), (.16, .10, .03), .5), 1, .07, .03, 2, .3, .35); lf.location = (0, 0, -9)
    rn = random.Random(4); scatter([(x, y, f(x, y) + .004) for x, y in ((rn.uniform(-.7, .7), rn.uniform(-.3, 1.3)) for _ in range(34))], [lf], (.6, 1.2), tilt=14, name='LaKhoS')
    chopsticks((-.33, -.02, f(-.33, -.02) + .006), (-.26, .20, f(-.26, .20) + .005), pbr('worn_planks', .5, (.75, .55, .32), bump=.1, wet=.5))
    wt = water('Giot', ((.10, .07, .04), (.13, .09, .05)), .03, .1, .02, (0, 0), rain=0.0)
    for k in range(3):                                                        # a drip from the leaves and the ring it leaves behind
        t0 = .35 + 1.0 * k; d_ = lathe('Giot%d' % k, [(0, -.0022), (.0016, -.0014), (.0019, 0), (.0010, .0022), (0, .0040)], wt, 20, (0, 0, 0)); p0 = Vector((.13 + .03 * (k % 2), -.10 - .02 * k, -.008))
        move(d_, [(t0 - .28, p0 + Vector((0, 0, .384))), (t0 - .20, p0 + Vector((0, 0, .352))), (t0 - .12, p0 + Vector((0, 0, .258))), (t0 - .05, p0 + Vector((0, 0, .125))), (t0, p0 - Vector((0, 0, .01)))])
        for j in range(3):
            r_ = lathe('Vong%d%d' % (k, j), [(.92, 0), (.96, .0011), (1.0, .0016), (1.04, .0011), (1.08, 0)], wt, 72, p0 + Vector((0, 0, -.0006))); r_.visible_shadow = False
            keys(r_, 'scale', [(t0 + .06 * j, (.001, .001, .3)), (t0 + .06 * j + .05, (.008, .008, 1.2)), (t0 + .06 * j + .9, (.075, .075, .0))], ease=0)
    fog(.03, (.95, .95, .92), (6, 6, 1.5), (0, 1.5, .7), g=.6, falloff=30, patchy=.5, base=1); shot('truck', 85, 2.8, (.02, -1.30, .36), (.03, .12, .012), .05, focus=(.055, .09, .02))
done(OUT, 1536, 768)
