# The city from above: pho01 (dawn, a sea of roofs in mist) · pho02 (the blackout, block by block) · pho03 (the Milky Way over the roofs) · pho04 (a black city)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(24); R = random.Random(11); NIGHT = SHOT != 'pho01'; T0, T1 = 1.5, 2.3
if SHOT == 'pho01': light('dawn', MIST, rot=-105, elev=8, azim=28, sun=8.5, k=3100, sky=.62, fill=.85, fog=0, air=False, exposure=-.05, soft=1.0)
if SHOT == 'pho02': light('moon', None, elev=32, azim=300, sun=.05, fog=0, air=False, exposure=1.1); world(None, 1.0, 2.6, color=(.0035, .0050, .010))
if SHOT == 'pho03': light('moon', None, elev=34, azim=210, sun=.035, fog=0, air=False, exposure=1.0); starry((.10, 1, .50), 62, .40, .60, (.92, .97, 1.08))
if SHOT == 'pho04': light('moon', None, elev=14, azim=15, sun=.95, k=6800, fog=0, air=False, exposure=.75, soft=.7); starry((-.55, 1, .42), 50, .15, .50, (.74, .87, 1.08))
now = lambda t: (lambda v: (drive(v.outputs[0], 'frame/%d' % FPS), v.outputs[0])[1])(t('ShaderNodeValue'))
LIT = lambda t: t.math('LESS_THAN', now(t), t('ShaderNodeAttribute', dict(attribute_type='OBJECT', attribute_name='off')).outputs['Fac'])


def window_light(share=.62, power=3.2):
    """What is behind an opening: a dark room, or a lamp somebody left on; goes out when its block does."""
    m = bpy.data.materials.new('DenNha'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); s = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeTexCoord').outputs['Object']); rn = t('ShaderNodeObjectInfo').outputs['Random']
    w = t('ShaderNodeTexWhiteNoise', dict(noise_dimensions='3D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('FLOOR', t.math('DIVIDE', s.outputs['Z'], 3.1)), Y=t.math('GREATER_THAN', s.outputs['X'], .3), Z=t.math('MULTIPLY', rn, 91.0))); on = t.math('LESS_THAN', w.outputs[0], share); c = t('ShaderNodeSeparateXYZ', Vector=w.outputs[1])
    e_ = t.mix(t.math('GREATER_THAN', c.outputs['X'], .55), (1.0, .56, .22), (.78, .92, 1.0)); b = t('ShaderNodeBsdfPrincipled', Base_Color=(.02, .022, .025, 1), Roughness=.25, Emission_Color=e_, Emission_Strength=t.math('MULTIPLY', t.math('MULTIPLY', on, LIT(t)), t.math('MULTIPLY_ADD', c.outputs['Y'], power, power * .35))); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


def far_wall(name='TuongXa', bay=1.75, floor_=3.15, share=.5, power=2.4, tower=False):
    """Every facade beyond the first few streets: painted plaster, rows of windows, some of them lit."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); tc = t('ShaderNodeTexCoord'); s = t('ShaderNodeSeparateXYZ', Vector=tc.outputs['Object']); nn = t('ShaderNodeSeparateXYZ', Vector=tc.outputs['Normal']); rn = t('ShaderNodeObjectInfo').outputs['Random']; x, y, z = (s.outputs[q] for q in 'XYZ')
    face = t.math('GREATER_THAN', t.math('ABSOLUTE', nn.outputs['Y']), .5); side = t.math('MULTIPLY', t.math('GREATER_THAN', t.math('ABSOLUTE', nn.outputs['X']), .5), 1.0 if tower else 0.0); u = t.math('DIVIDE', t.fmix(face, y, x), bay); v = t.math('DIVIDE', z, floor_); fu, fv = t.math('FRACT', t.math('ADD', u, 500.0)), t.math('FRACT', v)
    inr = lambda q, a_, b_: t.math('MULTIPLY', t.math('GREATER_THAN', q, a_), t.math('LESS_THAN', q, b_)); win = t.math('MULTIPLY', t.math('MULTIPLY', inr(fu, .24, .76), inr(fv, .28, .80)), t.math('MAXIMUM', face, side))
    w = t('ShaderNodeTexWhiteNoise', dict(noise_dimensions='4D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('FLOOR', u), Y=t.math('FLOOR', v), Z=t.math('ROUND', t.math('MULTIPLY', nn.outputs['Y'], 3.0))), W=t.math('MULTIPLY', rn, 77.0)); c = t('ShaderNodeSeparateXYZ', Vector=w.outputs[1])
    hs = t('ShaderNodeTexWhiteNoise', dict(noise_dimensions='2D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('FLOOR', t.math('DIVIDE', x, 4.2)), Y=t.math('MULTIPLY', rn, 53.0))); h_ = t('ShaderNodeSeparateXYZ', Vector=hs.outputs[1]); paint = t.mix(h_.outputs['X'], (.55, .50, .40), (.34, .42, .42)); paint = t.mix(t.math('GREATER_THAN', h_.outputs['Y'], .6), paint, (.58, .36, .22)); paint = t.mix(t.math('GREATER_THAN', h_.outputs['Z'], .7), paint, (.62, .60, .56))
    if tower: paint = t.mix(rn, (.50, .46, .40), (.42, .45, .48))
    n = t('ShaderNodeTexNoise', Vector=tc.outputs['Object'], Scale=.55, Detail=6.0).outputs[0]; paint = t.mix(t.math('MULTIPLY', t.ramp(n, .35, .7), .6), paint, (.10, .095, .085)); paint = t.mix(t.math('MULTIPLY', t.math('LESS_THAN', fv, .07), .7), paint, (.05, .05, .05))
    on = t.math('MULTIPLY', t.math('MULTIPLY', win, t.math('LESS_THAN', w.outputs[0], share)), LIT(t)); street = t.math('MULTIPLY', t.math('MULTIPLY', t.math('EXPONENT', t.math('DIVIDE', z, -2.6)), .55 if NIGHT else 0.0), LIT(t)); e_ = t.mix(t.math('GREATER_THAN', c.outputs['X'], .58), (1.0, .55, .22), (.75, .90, 1.0)); e_ = t.mix(win, (1.0, .50, .16), e_)
    b = t('ShaderNodeBsdfPrincipled', Base_Color=t.mix(win, paint, (.03, .035, .04)), Roughness=t.fmix(win, .85, .22), Emission_Color=e_, Emission_Strength=t.math('ADD', t.math('MULTIPLY', on, t.math('MULTIPLY_ADD', c.outputs['Y'], power if NIGHT else 0.0, power * .3 if NIGHT else 0.0)), t.math('MULTIPLY', street, t.math('SUBTRACT', 1.0, win)))); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


def road(name, pitch, wid, power, tint=(1.0, .55, .20)):
    """Asphalt with a pool of lamp light every pitch metres."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); tc = t('ShaderNodeTexCoord'); s = t('ShaderNodeSeparateXYZ', Vector=tc.outputs['Object']); n = t('ShaderNodeTexNoise', Vector=tc.outputs['Object'], Scale=.8, Detail=7.0).outputs[0]
    fx = t.math('SUBTRACT', t.math('MULTIPLY', t.math('FRACT', t.math('DIVIDE', s.outputs['X'], pitch)), pitch), pitch / 2); g = t.math('EXPONENT', t.math('DIVIDE', t.math('ADD', t.math('MULTIPLY', fx, fx), t.math('MULTIPLY', s.outputs['Y'], s.outputs['Y'])), -wid * wid)); g = t.math('ADD', g, .06)
    b = t('ShaderNodeBsdfPrincipled', Base_Color=t.mix(n, (.05, .05, .052), (.11, .105, .10)), Roughness=.7, Emission_Color=(*tint, 1), Emission_Strength=t.math('MULTIPLY', t.math('MULTIPLY', g, LIT(t)), t.math('MULTIPLY', t.math('ADD', n, .35), power))); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


def fuse(make, name):
    """A whole house squeezed into one mesh: a city of them then costs one object each."""
    old = set(bpy.data.objects); make(); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        w = o.matrix_world.copy(); o.parent = None; o.modifiers.clear(); o.data = o.data.copy(); o.data.transform(w); o.matrix_world = Matrix(); o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; o.hide_render = o.hide_viewport = True
    for q in list(bpy.data.objects):
        if q not in old and q != o: bpy.data.objects.remove(q)
    return o


TIN = [pbr('painted_concrete_02', 2.2, c, bump=.15, grime=.5, streaks=.6, rough=(.30, .45)) for c in ((.86, .11, .06), (.10, .32, .66), (.10, .46, .30), (.72, .73, .74), (.72, .20, .09))]; TILE = pbr('clay_roof_tiles_02', 2.0, (.95, .72, .60), bump=.8, grime=.5, moss=.35); CONC = pbr('painted_concrete_02', 2.4, (.86, .83, .76), bump=.5, grime=.6, streaks=.6, moss=.2); STEEL = plain('Inox', (.36, .37, .39), .36, 1.0, smudge=.8); BLUE = plain('BonXanh', (.045, .11, .20), .5, smudge=.5); ROOM = [pbr('white_plaster_02', 2.2, c, bump=.3, grime=.6, streaks=.6, rough=(.4, .5)) for c in ((.95, .90, .78), (.80, .88, .86), (.98, .82, .62))]; IRON = plain('SatRoof', (.05, .05, .055), .6); FARW = far_wall(); WL = window_light(*((.62, 3.2) if NIGHT else (.12, .7)))


def on_roof(kind, w, d, top, seed, coarse=False):
    """What Ha Noi keeps on its roofs: tin sheds, stair huts, steel tanks, aerials, tiles."""
    rr = random.Random(seed); tin = rr.choice(TIN); room = rr.choice(ROOM); X = w / 2
    def tank(x, y, z):
        rib = [] if coarse else [(.48 - .012 * (j % 2), .20 + j * .036) for j in range(31)]; o = lathe('Tank', [(0, 0), (.42, .06), (.48, .14)] + rib + [(.48, 1.33), (.42, 1.41), (0, 1.47)], BLUE if seed % 4 == 2 else STEEL, 20 if coarse else 40)
        if not coarse: boxes('Gia', [((.05, .05, .75), (x + a_, y + b_, z - .37)) for a_ in (-.5, .5) for b_ in (-.38, .38)] + [((1.1, .05, .05), (x, y + b_, z)) for b_ in (-.38, .38)], IRON)
        o.rotation_euler = (0, math.pi / 2, math.radians(rr.uniform(-20, 20))) if rr.random() < .7 else (0, 0, 0); o.location = (x - .7 * (o.rotation_euler[1] > 0), y, z + (.5 if o.rotation_euler[1] > 0 else 0))
    def tin_roof(y0, y1, z, rise, o_=.25): corrugated('Ton', w + .1, (y1 - y0) + 2 * o_, tin, pitch=.5 if coarse else .19, amp=.03, loc=(0, (y0 + y1) / 2, z + rise / 2), rot=(math.degrees(math.atan2(rise, y1 - y0)), 0, 0))
    if kind == 'tin': tin_roof(.4, d - .1, top + 2.3, .75); boxes('Cot', [((.07, .07, 2.6), (sx * (X - .15), y, top + 1.3)) for sx in (-1, 1) for y in (.6, d / 2, d - .4)], IRON); box('Tum', (w - .5, 2.6, 2.5), (0, d - 1.5, top + 1.25), FARW if coarse else room); tank(.5, d - 1.6, top + 3.1)
    elif kind == 'flat': box('Tum', (2.0, 2.6, 2.3), (-X + 1.2, d - 2.4, top + 1.15), room); corrugated('Ton', 2.4, 3.1, tin, pitch=.5 if coarse else .19, amp=.03, loc=(-X + 1.2, d - 2.4, top + 2.42), rot=(5, 0, 0)); tank(.9, d - 2.0, top + .75); boxes('Rao', [((w, .12, .9), (0, .06, top + .45)), ((w, .12, .9), (0, d - .06, top + .45)), ((.12, d, .9), (-X + .06, d / 2, top + .45)), ((.12, d, .9), (X - .06, d / 2, top + .45))], CONC)
    elif kind == 'half': tin_roof(d * .42, d - .1, top + 2.2, .5); box('Tum', (w - .3, d * .5, 2.2), (0, d * .72, top + 1.1), FARW if coarse else room); tank(.4, d * .60, top + 2.9); boxes('Rao', [((w, .12, .9), (0, .06, top + .45)), ((.12, d * .5, .9), (-X + .06, d * .25, top + .45)), ((.12, d * .5, .9), (X - .06, d * .25, top + .45))], CONC)
    else:
        a_ = math.degrees(math.atan2(1.5, d / 2)); L_ = math.hypot(1.5, d / 2) + .35
        for s in (-1, 1): box('Ngoi', (w + .15, L_, .10), (0, d / 2 + s * d / 4, top + .85), TILE, rot=(-s * a_, 0, 0))
        mesh('Hoi', [(sx * (X - .05), y, z) for sx in (-1, 1) for y, z in ((.05, top - .1), (d - .05, top - .1), (d / 2, top + 1.42))], [(0, 1, 2), (3, 5, 4)], CONC)
    if rr.random() < .6: x, y = rr.uniform(-X + .5, X - .5), rr.uniform(1, d - 1); tubes('Angten', [([(x, y, top + 1), (x, y, top + 4.6)], None)] + [([(x - q, y, top + z), (x + q, y, top + z)], None) for q, z in ((.55, 4.5), (.45, 4.25), (.38, 4.0), (.3, 3.75))], .018, IRON, 5)


P_ = [(1.0, .88, .62), (.62, .78, .74), (.95, .66, .52), (1, .93, .80), (.70, .80, .84), (.85, .86, .80), (.92, .80, .55), (.60, .70, .66)]


ROOF = {}


def near_house(i):
    fl = (3, 2, 4, 3, 5, 3, 4, 2)[i]; kd = ('tin', 'half', 'flat', 'tile', 'tin', 'flat', 'half', 'tin')[i]; w = (4.0, 4.2, 3.9, 4.1, 4.0, 4.3, 3.8, 4.1)[i]; d = 8.4
    q = tube_house(age=.22, w=w, d=d, floors=fl, paint=P_[i], seed=30 + i, tex='yellow_plaster' if i in (0, 3, 6) else 'white_plaster_02', H0=3.5, tank=False, number=False, lived=False)
    on_roof(kd, w, d, q['top'], i); ROOF.update({i: q['top']} if kd in ('flat', 'half') else {}); X0, X1 = -w / 2, w / 2; V = []; F = []
    for k in range(1, fl):
        z = 3.5 + (k - 1) * 3.15
        for a_, b_, lo, hi in ((X0 + .62, X0 + 1.98, z + .02, z + 2.45), (X1 - 1.28, X1 - .52, z + .95, z + 2.30)): n = len(V); V += [(a_, .235, lo), (b_, .235, lo), (b_, .235, hi), (a_, .235, hi)]; F.append((n, n + 1, n + 2, n + 3))
    mesh('Den', V, F, WL)


def far_block(i, n=12, d=8.6):
    """Twelve houses back to back with twelve more, two to six floors: one mesh."""
    rr = random.Random(100 + i); x = -n * 2.1
    for k in range(n):
        for s in (0, 1):
            fl = rr.choice((2, 3, 3, 4, 4, 5, 6)); top = fl * 3.15 + .3; old = set(bpy.data.objects); box('Khoi', (4.16, d, top), (0, d / 2, top / 2), FARW); on_roof(rr.choice(('tin', 'tin', 'half', 'flat', 'tile')), 4.1, d, top, i * 50 + k * 2 + s, True); M_ = Matrix.Translation((x + 2.1 + k * 4.2, d * 2 if s else 0, 0)) @ Matrix.Rotation(math.pi * s, 4, 'Z'); bpy.context.view_layer.update()
            for o in bpy.data.objects:
                if o not in old: o.matrix_world = M_ @ o.matrix_world


NEAR = [fuse(lambda i=i: near_house(i), 'Nha%d' % i) for i in range(8)]; FAR_ = [fuse(lambda i=i: far_block(i), 'Day%d' % i) for i in range(5)]
far_t = far_wall('ThapXa', 2.6, 3.2, .42, 2.2, True)
def tower(i): w, d, h_ = ((26, 18, 74), (22, 22, 92), (34, 16, 58))[i]; box('Thap', (w, d, h_), (0, 0, h_ / 2), far_t); box('Mai', (w * .4, d * .5, 5), (0, 0, h_ + 2.5), CONC); boxes('Go', [((1.2, d + .8, h_), (x, 0, h_ / 2)) for x in (-w / 2, -w / 6, w / 6, w / 2)], CONC)
TOW = [fuse(lambda i=i: tower(i), 'Thap%d' % i) for i in range(3)]
city = bpy.data.collections.new('Pho'); bpy.context.scene.collection.children.link(city)
def dead(x, y):
    """When this block goes dark: the failure runs in from the horizon, but never quite in order."""
    if SHOT != 'pho02': return -1.0 if NIGHT else 99.0
    d = math.hypot(x, y); r_ = random.Random(int(round(x / 52) * 73 + round(y / 40) * 131 + 5)).random(); return T0 + (T1 - T0) * max(0, min(1, .72 * (1 - min(1, d / 620) ** .55) * 1.45 + .42 * (r_ - .35)))
def drop(src, x, y, rot, s=1.0, sz=1.0, k=None):
    o = bpy.data.objects.new(src.name, src.data); city.objects.link(o); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.radians(rot)); o.scale = (s, s, sz); o['off'] = dead(*(k or (x, y))); return o
RD, LN_ = road('Duong', 21.0, 8.5, 1.5), road('Ngo', 13.0, 3.6, .9, (1.0, .72, .42)); ground('Nen', -900, 900, -60, 1500, 8, lambda x, y: -.05, pbr('painted_concrete_02', 6, (.24, .23, .22), bump=.2))
def strip(x0, x1, y, w, m, k, rot=0):
    o = mesh('Mat', [(0, -w / 2, 0), (x1 - x0, -w / 2, 0), (x1 - x0, w / 2, 0), (0, w / 2, 0)], [(0, 1, 2, 3)], m); o.location = (x0, y, .02 + .01 * bool(rot)); o.rotation_euler = (0, 0, math.radians(rot)); o['off'] = dead(*k); return o
LAMPS = []; TREES = []; y = 6.0; r = 0; SEG = 54.6
while y < 900:
    wide = 13.0 if r % 3 == 2 else 3.3; half = 60 + y * .95; n = int(half // SEG) + 1; off = (r * 17) % 23 - 11
    for q in range(-n, n + 1):
        xc = q * SEG + off; k = (xc, y + 9)
        if y < 125 and abs(xc) < 118:
            x = xc - 23.5
            while x < xc + 21.5:
                for s in (0, 1):
                    if R.random() < .03: TREES.append((x + 2, y + 5 + 7 * s)); continue
                    i = R.randrange(8); drop(NEAR[i], x + 2.1, y + R.uniform(-.25, .25) + (17.6 if s else 0), 180 * s, 1.0, R.uniform(.96, 1.05), k)
                x += 4.22
        elif not (y > 200 and R.random() < .05): drop(FAR_[R.randrange(5)], xc, y, 0, 1.0, R.uniform(.9, 1.12), k)
        strip(xc - SEG / 2, xc + SEG / 2, y - (wide if r % 3 == 0 and r else 3.3) / 2 - .1, 13.0 if r % 3 == 0 and r else 3.3, RD if r % 3 == 0 and r else LN_, k); strip(xc + SEG / 2, xc + SEG / 2 + 17.6, y, 4.4, LN_, k, 90)
        if r % 3 == 0 and r and y < 260:
            TREES += [(xc + dx, y - 6.5 + sd * 4.6) for dx in range(-24, 25, 12) for sd in (-1, 1) if R.random() < .72]
        if y < 75 and abs(xc) < 80: LAMPS += [(xc + dx, y - 1.7, 5.2, k) for dx in (-18, 0, 18)]
    y += 17.6 + (13.0 if (r + 1) % 3 == 0 else 3.3); r += 1
for i in range(34): a_ = R.uniform(-.75, .75); d_ = R.uniform(330, 980); drop(TOW[i % 3], d_ * math.sin(a_), d_ * math.cos(a_), R.uniform(0, 180), 1, R.uniform(.75, 1.25))
bpy.context.view_layer.update(); POTS = [o for o in city.objects if o.name[:3] == 'Nha' and int(o.name[3]) in ROOF and abs(o.location.x) < 60 and o.location.y < 85]
for i in range(150):
    q = random.Random(700 + i); o = q.choice(POTS); top_ = ROOF[int(o.name[3])]
    v = o.matrix_world @ Vector((q.uniform(-1.5, 1.5), q.uniform(.5, 1.5), 0)); model(q.choice(('potted_plant_01', 'shrub_02', 'periwinkle_plant')), (v.x, v.y, top_ * o.scale.z), q.uniform(0, 360), q.uniform(.8, 1.4))
woods([(x, y_, -.2) for x, y_ in TREES], (1.2, 2.0), 45, (0, -3), 8, 'CayPho')
if SHOT == 'pho02':
    for x, y_, z, k in LAMPS:
        l = lamp('POINT', (x, y_, z), None, 130, 2300, .12, volume=0); l.data.use_shadow = False; off = dead(*k); knob(l.data, 'energy', [(0, 130), (max(.01, off - 1 / 60), 130), (off, 0)])
    bl = plain('Bong', (1.0, .62, .28), .4, emit=22.0)
    for x, y_, z, k in LAMPS: o = lathe('Bong', [(0, -.10), (.13, -.03), (.13, .05), (0, .08)], bl, 12, (x, y_, z)); off = dead(*k); knob(o, 'hide_render', [(0, False), (off, True)])
if SHOT == 'pho01':
    haze(50, 5.0, (.33, .41, .53), [(0, 14), (SEC, 25)], to=(7, 28), glow=(1.75, .82, .34), p=6, base=.026, patch=.75, size=60); birds((-60, 150, 30), (40, 30, 10), 46, (9, -2, .6), .5, seed=4, beat=3.4); shot('rise', 24, None, (-1.0, -3.0, 14), (7, 60, 9.0), 11.0, ease=.16)
if SHOT == 'pho02': haze(520, 26, (.10, .050, .020), 24, base=.12, patch=.3, strength=[(0, 1.0), (T0, 1.0), (T1, .035), (SEC, .03)], size=160); shot('static', 24, None, (0, -8, 24), (6, 90, 3), 0)
if SHOT == 'pho03': haze(420, 14, (.006, .009, .016), [(0, 11.6), (SEC, 16.6)], base=.10, patch=.4); shot('rise', 20, None, (-1.6, -2.0, 11.6), (2.5, 60, 38), 5.0)
if SHOT == 'pho04': haze(240, 11, (.022, .031, .046), 17, to=(16, 20), glow=(.075, .095, .125), p=4, base=.10, patch=.6); shot('truck', 35, None, (-6, -4, 17), (-18, 80, 9), 3.0, ease=.1); tg = bpy.data.objects['Look']; tg.animation_data_clear(); keys(tg, 'location', [(0, (-26, 80, 9)), (SEC, (10, 84, 9))], ease=.12)
done(OUT, 1024, 512)
