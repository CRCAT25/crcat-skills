# The crossroads on the first morning: nga01 (a red light still counting down) · nga02 (nobody at the line)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32); R = random.Random(5); PA = __file__.rsplit('/', 2)[0] + '/assets/paint/'
light('dawn', MORN, rot=66, elev=13, azim=60, sun=6.0, k=3900, sky=.55, fill=.50, fog=0, air=False, exposure=.15, soft=1.0)
ASP = pbr('worn_asphalt', 4.2, (.62, .63, .66), bump=.7, wet=.25, puddle=.22, rough=(.12, .80)); PAV = pbr('square_concrete_pavers', 2.2, (.86, .80, .74), bump=.8, grime=.35, moss=.15); KERB = pbr('painted_concrete_02', 1.6, (.85, .84, .80), bump=.5, grime=.5); IRON = plain('SatDen', (.045, .047, .05), .55, .4, smudge=.5); GALV = plain('Kem', (.42, .44, .45), .42, .85, smudge=.7)


def lines(name='SonDuong', c=(.80, .79, .74)):
    """Road paint: worn through where the wheels pass."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t('ShaderNodeTexCoord').outputs['Object']; n = t('ShaderNodeTexNoise', Vector=p, Scale=9.0, Detail=9.0, Roughness=.72).outputs[0]; g = t('ShaderNodeTexNoise', Vector=p, Scale=.7, Detail=3.0).outputs[0]
    k = t.math('MULTIPLY', t.ramp(t.math('ADD', n, t.math('MULTIPLY', t.math('SUBTRACT', .5, g), .5)), .60, .50, 0, 1), .93); b = t('ShaderNodeBsdfPrincipled', Base_Color=t.mix(g, c, (.42, .41, .38)), Roughness=.62, Alpha=k); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


def led(name, c, power, pitch=.0125):
    """A signal lens: a honeycomb of small lamps behind clear plastic."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); s = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeTexCoord').outputs['Object'])
    def grid(ox, oy):
        fx = t.math('SUBTRACT', t.math('FRACT', t.math('ADD', t.math('DIVIDE', s.outputs['X'], pitch), 100 + ox)), .5); fz = t.math('SUBTRACT', t.math('FRACT', t.math('ADD', t.math('DIVIDE', s.outputs['Z'], pitch * 1.732), 100 + oy)), .5); fz = t.math('MULTIPLY', fz, 1.732); return t.math('SQRT', t.math('ADD', t.math('MULTIPLY', fx, fx), t.math('MULTIPLY', fz, fz)))
    d = t.math('MINIMUM', grid(0, 0), grid(.5, .5)); on = t.ramp(d, .20, .36, 1, 0, True); halo = t.ramp(d, .15, .62, .16, .03, True); e_ = t.math('MULTIPLY', t.math('ADD', on, halo), power)
    b = t('ShaderNodeBsdfPrincipled', Base_Color=t.mix(on, (.010, .010, .011), tuple(q * .12 + .02 for q in c)), Roughness=.16, Coat_Weight=.6, Emission_Color=(*c, 1), Emission_Strength=e_); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


RED, AMB, GRN = led('DenDo', (1.0, .030, .010), 7.5), led('DenVang', (1.0, .45, .03), .0), led('DenXanh', (.03, 1.0, .45), .0); SEG = led('DenSo', (1.0, .030, .010), 8.0, .0145); CASE = plain('VoDen', (.020, .021, .022), .48, smudge=.7); CLEAR = plain('MatDen', (.008, .008, .009), .30)
NUM = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abcdg', '4': 'bcfg', '5': 'acdfg'}
def digit(ch, x, z, w=.150, h_=.30, t_=.036):
    s = dict(a=(0, h_ / 2, 0), b=(w / 2, h_ / 4, 1), c=(w / 2, -h_ / 4, 1), d=(0, -h_ / 2, 0), e=(-w / 2, -h_ / 4, 1), f=(-w / 2, h_ / 4, 1), g=(0, 0, 0)); V = []; F = []
    for q in NUM[ch]:
        cx, cz, up = s[q]; L_ = (h_ / 2 if up else w) - t_ * .55; hx, hz = (t_ / 2, L_ / 2) if up else (L_ / 2, t_ / 2); n = len(V); V += [(x + cx - hx, 0, z + cz - hz), (x + cx + hx, 0, z + cz - hz), (x + cx + hx, 0, z + cz + hz), (x + cx - hx, 0, z + cz + hz)]; F.append((n, n + 1, n + 2, n + 3))
    return mesh('So' + ch, V, F, SEG)


def head(loc, rot, count=True, s=1.0):
    """Three lenses and the number box beside them, facing -Y at rot 0."""
    h = put(None, 'DauDen'); P = [box('Vo', (.36, .20, 1.06), (0, .10, 0), CASE, .03)]
    for z, m in ((.345, RED), (0, AMB), (-.345, GRN)):
        P.append(lathe('Mat', [(0, .012), (.10, .009), (.142, 0)], m, 48)); P[-1].rotation_euler = (math.pi / 2, 0, 0); P[-1].location = (0, -.004, z); P[-1].data.transform(Matrix.Rotation(0, 4, 'X')); n = 28; V = [((.152 + .012 * k) * math.sin(a_), y0, z + (.152 + .012 * k) * math.cos(a_)) for k in (0, 1) for y0f in (0, 1) for a_ in [math.radians(-118 + 236 * i / n) for i in range(n + 1)] for y0 in [(-.02 - y0f * (.155 + .05 * math.cos(a_)))]]
        q = n + 1; F = [(b_ * q + i, b_ * q + i + 1, (b_ + 1) * q + i + 1, (b_ + 1) * q + i) for b_ in (0, 2) for i in range(n)] + [(q + i, q + i + 1, 3 * q + i + 1, 3 * q + i) for i in range(n)]; P.append(mesh('Mu', V, F, CASE, True))
    if count:
        P += [box('VoSo', (.62, .16, .50), (.54, .10, .30), CASE, .02), box('MatSo', (.55, .01, .43), (.54, .018, .30), CLEAR)]; tens = digit('4', .43, .30); P.append(tens); c0 = .55
        for ch, a_, b_ in zip('543' if SHOT == 'nga01' else '210', (-1, c0, c0 + 1), (c0, c0 + 1, 99)):                     # 45, 44, 43 in nga01, then 42, 41, 40
            o = digit(ch, .65, .30); P.append(o)
            if a_ > 0: knob(o, 'hide_render', [(0, True), (a_, False)] + ([(b_, True)] if b_ < 90 else []))
            else: knob(o, 'hide_render', [(0, False), (b_, True)])
        for o in P[-4:]: o.location.y = .008
    for o in P: o.parent = h
    h.location = loc; h.rotation_euler = (0, 0, math.radians(rot)); h.scale = (s, s, s); return h


def mast(x, y, rot, arm=4.6):
    """The galvanised mast: one head at eye height for the front row, one hung out over the road."""
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot)); at = lambda u, v, z: (x + u * c - v * s, y + u * s + v * c, z); lathe('Cot', [(0, 6.2), (.07, 6.2), (.11, 0), (.19, 0), (.19, -.1)], GALV, 28, (x, y, 0)); tube('Tay', [at(0, 0, 5.4), at(-arm * .4, 0, 6.05), at(-arm, 0, 6.2)], .05, GALV, 12); head(at(.02, -.12, 2.75), rot); head(at(-arm + .3, -.10, 5.72), rot); box('Hop', (.34, .24, .55), at(0, .12, 1.25), GALV, .01, rot=(0, 0, rot))


# the road, the four corners of pavement, the markings
ground('DuongNhua', -95, 95, -60, 120, 60, lambda x, y: .012 * noise.noise(Vector((x * .3, y * .3, 0))), ASP); RX, RY = 5.6, 7.0
for sx in (-1, 1):
    for sy in (-1, 1):
        box('ViaHe', (86, 100, .16), (sx * (RY + 43), sy * (RX + 50), .08), PAV, .0); box('BoVia', (86, .22, .19), (sx * (RY + 43), sy * RX, .095), KERB, .02); box('BoVia', (.22, 100, .19), (sx * RY, sy * (RX + 50), .095), KERB, .02)
MK = lines(); Q = []
for sy in (-1, 1):
    Q += [(-6.3 + i * 1.05, sy * (RX + 2.6), .55, 3.2) for i in range(13)] + [((sy * 3.45), sy * -(RX + 5.4), 6.6, .30)] + [(0, sy * (RX + 9 + i * 5.5), .13, 3.0) for i in range(16)] + [(sy * 3.4, -sy * (RX + 9 + i * 7.0), .11, 2.2) for i in range(12)]
for sx in (-1, 1): Q += [(sx * (RY + 2.6), -4.8 + i * 1.05, 3.2, .55) for i in range(10)] + [(sx * (RY + 5.4), sx * 2.7, .30, 5.2)] + [(sx * (RY + 9 + i * 5.5), 0, 3.0, .13) for i in range(14)]
V = []; F = []
for x, y, w, h_ in Q:
    n = len(V); V += [(x - w / 2, y - h_ / 2, .021), (x + w / 2, y - h_ / 2, .021), (x + w / 2, y + h_ / 2, .021), (x - w / 2, y + h_ / 2, .021)]; F.append((n, n + 1, n + 2, n + 3))
mesh('Vach', V, F, MK)

# houses: eight made once, set out along both roads, each with a board over its door
PAL = [(1.0, .86, .58), (.70, .84, .80), (.96, .72, .58), (.98, .95, .86), (.74, .82, .88), (.90, .88, .74), (.86, .76, .84), (.95, .82, .60)]; HOUSE = []
def fuse_(make, name):
    old = set(bpy.data.objects); make(); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH']; dg = bpy.context.evaluated_depsgraph_get()
    for o in ms:
        w = o.matrix_world.copy(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)) if o.modifiers else o.data.copy(); o.modifiers.clear(); o.parent = None; o.data = me; me.transform(w); o.matrix_world = Matrix()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.hide_render = o.hide_viewport = True
    for q in list(bpy.data.objects):
        if q not in old and q != o: bpy.data.objects.remove(q)
    return o
for i in range(8): HOUSE.append(fuse_(lambda: tube_house(age=.10, w=4.1, d=8.6, floors=(3, 4, 3, 2, 4, 3, 5, 3)[i], paint=PAL[i], seed=60 + i, tex='yellow_plaster' if i in (0, 2, 7) else 'white_plaster_02', number=False, tank=i % 2 == 0), 'Pho%d' % i))
SIGN = [picture(PA + 'bien_%s.png' % k, .35, coat=.2, wear=.12) for k in ('tapho', 'com', 'pho', 'cattoc', 'suaxe', 'thuoc', 'caphe', 'giat', 'banhmi', 'may')]; last = [None]
def board(M_, i):
    k = R.choice([q for q in range(10) if q != last[0]]); last[0] = k; W_, H_ = 3.3, .70; o = mesh('Bien', [(-W_ / 2, 0, -H_ / 2), (W_ / 2, 0, -H_ / 2), (W_ / 2, 0, H_ / 2), (-W_ / 2, 0, H_ / 2)], [(0, 1, 2, 3)], SIGN[k], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); b = box('KhungBien', (W_ + .05, .10, H_ + .05), (0, .056, 0), IRON); T_ = Matrix.Translation((0, -1.12, 3.72)) @ Matrix.Rotation(math.radians(-5), 4, 'X')
    o.matrix_world = M_ @ T_; b.matrix_world = M_ @ T_ @ Matrix.Translation((0, .058, 0))
def row(x, y, rot, n, dx, dy):
    for k in range(n):
        i = R.randrange(8); o = bpy.data.objects.new('Nha', HOUSE[i].data); bpy.context.scene.collection.objects.link(o); M_ = Matrix.Translation((x + dx * k * 4.16, y + dy * k * 4.16, .16)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'); o.matrix_world = M_
        if R.random() < .72: board(M_, k)
SET = 3.6
for s in (-1, 1):
    row(s * (RY + SET + 2.1), RX + SET, 0, 15, s, 0); row(s * (RY + SET), RX + SET + 8.7 + 2.1, -90 * s, 18, 0, 1)
    row(s * (RY + SET + 2.1), -RX - SET, 180, 12, s, 0); row(s * (RY + SET), -RX - SET - 8.7 - 2.1, -90 * s, 6, 0, -1)

# masts at the four corners, poles and their tangle, trees with limewashed feet, bins, covered cars
mast(RY + .8, RX + 1.0, 0); mast(-RY - .8, -RX - 1.0, 180); mast(-RY - .9, RX + .9, 90); mast(RY + .9, -RX - .9, -90)
WP = [[pole((x, sy * (RX + 1.1), .16)) for x in (-77, -55, -33, -12, 12, 33, 55, 77)] for sy in (-1, 1)]; WY = [[pole((sx * (RY + 1.2), y, .16)) for y in (-26, 14, 36, 58, 80)] for sx in (-1, 1)]
wires([(a_, b_) for g in WP + WY for p_, q_ in zip(g, g[1:]) for a_, b_ in zip(p_, q_)] + [(WY[0][1][i], WY[1][1][i]) for i in range(0, 8, 2)] + [(p_, p_ + Vector((R.uniform(-3, 3), (3.0 if p_.y > 0 else -3.0), -R.uniform(1.5, 3)))) for g in WP for q_ in g for p_ in q_[::3]], sag=.32, r=.010)
lime = pbr('white_plaster_02', .8, (.96, .96, .93), bump=.6, grime=.35)
NEAR_ = lambda x, y: y < 30 and abs(x) < 24
if SHOT == 'nga02': CAYP = light_tree((18000, 90000), 'cay_vua'); TM_ = {s.material for c_ in (CAYP, light_tree()) for o in c_.objects for s in o.material_slots if s.material}
def street_tree(x, y):
    r_, s_ = R.uniform(0, 360), R.uniform(1.25, 1.75)
    if SHOT == 'nga02': return scatter([(x, y, .12)], CAYP, (s_, s_ * 1.02), None, 3, int(abs(x) * 7 + abs(y)), 'CayPho')
    return model('tree_small_02', (x, y, .12), r_, s_, pick='small_02_LOD1')
for x, y in [(sx * (RY + 1.5), RX + 13 + k * 9.0) for sx in (-1, 1) for k in range(8)] + [(sx * (RY + 12 + k * 11), sy * (RX + 1.6)) for sx in (-1, 1) for sy in (-1, 1) for k in range(5)]: ([scatter([(x + dx_, y + dy_, .12 - dz_)], CAYP if y < 75 else light_tree(), (1.3, 1.7), None, 5, int(abs(x) * 7 + abs(y) + k_ * 131), 'CayPho') for k_, (dx_, dy_, dz_) in enumerate(((0, 0, 0), (.10, .06, .35), (-.08, .10, .6)))] if SHOT == 'nga02' else street_tree(x, y) if NEAR_(x, y) else woods([(x, y, .12)], (1.25, 1.75), 60, (0, 0), int(abs(x) * 7 + y), 'CayPho')); box('BonCay', (1.1, 1.1, .14), (x, y, .20), KERB, .02)
for x, y, r_ in ((RY - 1.4, RX + 14, 2), (-RY + 1.4, RX + 24, 181), (RY - 1.4, RX + 33, 1), (RY + 17, RX - 1.4, 91), (-RY - 13, RX - 1.3, 89)): model('covered_car', (x, y, .02), r_, 1.0)
for x, y in ((-RY - 2.0, RX + 1.9), (RY + 2.4, RX + 3.0)): model('plastic_monobloc_chair_01', (x, y, .16), R.uniform(0, 360), .9); model('painted_wooden_stool', (x + .8, y + .3, .16), 20, .8)

# a night's worth of dead leaves: drifts along the kerb, a few still travelling
LF = [plain('LaKho%d' % i, c, .7, sss=.1) for i, c in enumerate(((.30, .16, .045), (.20, .10, .035), (.38, .25, .06), (.16, .15, .045)))]; LP = []
for i in range(4): LP.append(mesh('La%d' % i, [((u - .5) * .10, (v - .5) * .05 * math.sin(math.pi * min(.98, max(.04, u))) ** .7 * 1.6, .012 * math.sin(u * 3 + i) + .018 * abs(v - .5) * (1 + i % 2)) for u in (0, .2, .4, .6, .8, 1) for v in (0, .5, 1)], [(a_ * 3 + b_, a_ * 3 + 3 + b_, a_ * 3 + 4 + b_, a_ * 3 + 1 + b_) for a_ in range(5) for b_ in (0, 1)], LF[i], True)); LP[-1].hide_render = True
def leaf(x, y, z, s): o = bpy.data.objects.new('La', LP[R.randrange(4)].data); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (R.uniform(-.4, .4), R.uniform(-.4, .4), R.uniform(0, 6.3)); o.scale = (s, s, s); return o
for i in range(1500):
    if i % 3: x = R.choice((-1, 1)) * (RY - .15 - abs(R.gauss(0, .55))); y = R.uniform(-RX - 20, 45); y = y if abs(y) > RX else math.copysign(RX + 1, y)
    else: x, y = R.uniform(-9, 9), R.uniform(-22, 26)
    leaf(x, y, .035, R.uniform(.7, 1.5))
for i in range(70):
    x, y, z = R.uniform(-9, 5), R.uniform(-15, 22), max(.04, R.gauss(.05, .35)); o = leaf(x, y, z, R.uniform(.8, 1.4)); u = R.uniform(1.2, 2.8); a_ = R.uniform(0, 6); keys(o, 'location', [(k * .25, (x + u * k * .25, y + .35 * math.sin(k * .7 + a_), max(.04, z + .22 * abs(math.sin(k * .9 + a_)) - .1))) for k in range(int(SEC / .25) + 2)], ease=0); keys(o, 'rotation_euler', [(0, (a_, 0, a_)), (SEC, (a_ + R.uniform(-9, 9), R.uniform(-12, 12), a_ + R.uniform(-5, 5)))], ease=0)
if SHOT == 'nga01':
    birds((14, 60, 16), (6, 6, 3), 7, (-5, -1, .4), .45, seed=3, beat=4); haze(190, 6, (.34, .42, .52), 2, to=(13, 60), glow=(1.7, .90, .42), base=.0, patch=.5); c_ = (RY + .8 + .30, RX + 1.0 - .12, 2.94); shot('push', 85, 2.0, (RY + 2.35, RX - 9.4, 2.0), (c_[0] - .02, c_[1], c_[2] - .10), .22, focus=c_, ease=.05)
else:
    birds((-6, 34, 5), (12, 8, 3), 22, (6, -3.0, 1.0), .42, seed=8, beat=5); sg = haze(120, 6, (.42, .46, .52), [(0, 1.0), (SEC, 6.4)], to=(13, 60), glow=(.92, .70, .50), p=2.2, base=.0, patch=.3); s2 = sg.copy()      # the crowns stay as green as in nga01
    mx = next(n for n in s2.nodes if n.type == 'MIX_SHADER'); l_ = mx.inputs[0].links[0].from_socket; k_ = s2.nodes.new('ShaderNodeMath'); k_.operation = 'MULTIPLY'; k_.inputs[1].default_value = .50; s2.links.new(l_, k_.inputs[0]); s2.links.new(k_.outputs[0], mx.inputs[0]); em = next(n for n in s2.nodes if n.type == 'EMISSION'); vm = s2.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY'; vm.inputs[1].default_value = (.50, .68, .44); s2.links.new(em.inputs[0].links[0].from_socket, vm.inputs[0]); s2.links.new(vm.outputs[0], em.inputs[0])
    for m in TM_:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and n.node_tree == sg: n.node_tree = s2
        for n in [n for n in m.node_tree.nodes if n.type in ('BSDF_PRINCIPLED', 'BSDF_TRANSLUCENT', 'BSDF_DIFFUSE') and n.inputs[0].is_linked]: h_ = m.node_tree.nodes.new('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value, h_.inputs['Value'].default_value = .76, .82; m.node_tree.links.new(n.inputs[0].links[0].from_socket, h_.inputs['Color']); m.node_tree.links.new(h_.outputs[0], n.inputs[0])
    shot('rise', 21, None, (-2.6, -RX - 9.6, 1.0), (.8, 12, 3.3), 5.4, ease=.14)
done(OUT, 1024, 512)
