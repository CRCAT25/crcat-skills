"""vn.py: Vietnamese things to put in front of the lens, built on cine.py. Painted textures come from paint_vn.py (PH/vn).
Scanned libraries have no rice cooker with 'GIỮ ẤM' on it, no hoa lam bowl, no tube house, no Long Biên truss."""
from cine import *
VN = PH + '/vn'


def bowl(loc=(0, 0, 0), rot=0.0, down=False, mat=None, r=0.058, h=0.056, tilt=(0, 0)):
    """Everyday blue-and-white rice bowl, 11.6 cm across. down=True: turned over on its rim."""
    k = r / 0.058; q = h / 0.056
    out_ = [(0, .0035), (.0215, .0035), (.0225, .0002), (.0262, .0002), (.0268, .0075), (.0335, .0115), (.0420, .0190), (.0490, .0295), (.0545, .0415), (.0580, .0552)]
    in_ = [(.0576, .0560), (.0566, .0560), (.0560, .0552), (.0522, .0415), (.0465, .0300), (.0395, .0205), (.0300, .0135), (.0180, .0105), (0, .0100)]
    prof = [(a * k, b * q) for a, b in out_ + in_]
    o = lathe('Bowl', prof, mat or bpy.data.materials.get('bowl.png') or picture(VN + '/bowl.png', 0.09, coat=0.6, wear=0.05), 96, sub=2)
    if down: o.data.transform(Matrix.Translation((0, 0, h)) @ Matrix.Rotation(math.pi, 4, 'X'))
    o.location = loc; o.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
    return o


def chopsticks(a, b, mat, gap=0.011, r=0.0032):
    """A pair lying from a to b."""
    a, b = Vector(a), Vector(b); s = (b - a).cross(Vector((0, 0, 1))).normalized() * gap / 2
    return [tube('Dua', [a + s * k, (a + b) / 2 + s * k * .9, b + s * k * .55], r, mat, 8, rad=[.62, .85, 1.0], smooth=False) for k in (-1, 1)]


def rice_cooker(loc=(0, 0, 0), rot=0.0, body=(0.80, 0.78, 0.72), glow=5.0, led=None, lid=0.0, lcd=None):
    """The hinged-lid timer cooker of every Vietnamese kitchen, 27 cm wide, 25 cm tall. Front panel faces -Y.
    led=[(second, 'cook'|'warm'|None)...] switches the two lamps, led='off' = no power for days (blank display), lcd=[(second, 0..1)...] the display; lid = degrees open.
    Returns (holder, vent) where vent is the world point steam comes out of."""
    hold = put(None, 'NoiCom'); W, D = .136, .128; hinge = put(None, 'BanLe'); hinge.parent = hold; hinge.location = (0, .128, .183)

    def ring(r, z, seg=128, e=2.5):                                            # rounded-square section
        p = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; c, s = math.cos(a), math.sin(a)
            p.append((math.copysign(abs(c) ** (2 / e), c) * W * r, math.copysign(abs(s) ** (2 / e), s) * D * r, z))
        return p

    def shell(name, prof, mat, seg=128):
        V = [q for r, z in prof for q in ring(r, z, seg)]; F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
        o = mesh(name, V, F, mat, True); o.parent = hold; return o
    arc = lambda r0, z0, r1, z1, n=8, p=.5: [(r0 + (r1 - r0) * (1 - math.cos(i / n * math.pi / 2)), z0 + (z1 - z0) * math.sin(i / n * math.pi / 2)) for i in range(n + 1)]
    enamel = plain('CookerEnamel', body, 0.22, coat=0.5, smudge=0.35); steel = plain('CookerSteel', (.62, .61, .58), 0.24, 1.0, smudge=0.5); black = plain('CookerBlack', (.018, .018, .02), 0.32, smudge=0.4)
    shell('base', [(.80, 0), (.88, .002), (.90, .010), (.90, .016)], black)
    shell('body', [(.90, .012), (.955, .016), (.985, .030), (1.0, .060), (1.005, .100), (1.0, .140), (.995, .158)], enamel)
    shell('band', [(.985, .157), (1.012, .159), (1.016, .163), (1.016, .174), (1.012, .178), (.98, .180)], steel)
    shell('gap', [(.975, .150), (.975, .186)], black)
    shell('lid', [(.98, .1825), (1.006, .184), (1.010, .190), (1.0, .203), (.96, .219), (.88, .232), (.74, .2415), (.52, .2475), (.25, .2500), (0, .2505)], enamel)
    for o in hold.children:
        if o.name.split('.')[0] in ('lid', 'body'): s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = 2
    shell('lidin', [(.98, .1825), (.80, .1835), (.78, .178), (0, .178)], plain('CookerInner', (.34, .34, .33), .3, 1.0, smudge=.5))
    pot = lathe('pot', [(.112, .181), (.1135, .183), (.111, .183), (.108, .176), (.106, .06), (.096, .042), (0, .040)], plain('NonStick', (.035, .035, .038), .30, smudge=.4), 96); pot.parent = hold
    v = lathe('vent', [(0, .004), (.012, .004), (.013, .001), (.021, .001), (.0255, .004), (.027, .009), (.030, .011), (.033, .008), (.034, 0)], black, 48); v.location = (0, .045, .2455); v.parent = hold
    for i in range(5): s = box('slot', (.017 - abs(i - 2) * .003, .0016, .002), (0, .039 + i * .003, .2502), plain('Slot', (.002, .002, .002), .9)); s.parent = hold
    n, m = 24, 14; V, F, UV = [], [], []                                        # control panel wrapped on the front, bulging 2 mm
    for j in range(m + 1):
        z = .034 + .108 * j / m; pr = ring(1.004, z, 720)
        for i in range(n + 1):
            x = -.080 + .160 * i / n; q = min((p for p in pr if p[1] < 0), key=lambda p: abs(p[0] - x)); e = min(i, n - i, 2) / 2 * min(j, m - j, 2) / 2
            V.append((x, q[1] - .0005 - .0022 * e ** .5, z))
    for j in range(m):
        for i in range(n):
            a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1)); UV += [(i / n, j / m), ((i + 1) / n, j / m), ((i + 1) / n, (j + 1) / m), (i / n, (j + 1) / m)]
    off = led == 'off'; led = None if off else led
    p = mesh('panel', V, F, picture(VN + ('/panel_dead.png' if off else '/panel_off.png' if led else '/panel.png'), 0.16, coat=0.6, emit=None if off else VN + ('/panel_off_glow.png' if led else '/panel_glow.png'), strength=glow, wear=0.03), True, UV); p.parent = hold
    if led:
        fps = bpy.context.scene.render.fps
        for nme, x, c in (('cook', -.0549, (1, .055, .012)), ('warm', .0549, (1, .24, .012))):
            m = plain('Led_' + nme, c, .3, emit=1.0); d = lathe('led', [(0, .0011), (.0013, .0009), (.0021, .0003), (.0023, 0)], m, 32); d.rotation_euler = (math.pi / 2, 0, 0); d.location = (x, -.1254, .115); d.parent = hold
            s = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; s0 = None
            for tm, on in led:
                for f, val in (((1 + tm * fps - 1, s0), (1 + tm * fps, 14.0 if on == nme else 0.0)) if s0 is not None else ((1, 14.0 if on == nme else 0.0),)): s.default_value = val; s.keyframe_insert('default_value', frame=f)
                s0 = 14.0 if on == nme else 0.0
        if lcd:
            s = next(n for n in p.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; s0 = None
            for tm, val in lcd:
                if s0 is not None: s.default_value = s0 * glow; s.keyframe_insert('default_value', frame=1 + tm * fps - 1)
                s.default_value = val * glow; s.keyframe_insert('default_value', frame=1 + tm * fps); s0 = val
    b = box('latch', (.052, .016, .020), (0, -.132, .1905), steel, .006); b.parent = hold
    h = tube('handle', [(-.147, .0, .150), (-.150, .055, .168), (-.142, .112, .182), (-.10, .142, .188), (0, .150, .190), (.10, .142, .188), (.142, .112, .182), (.150, .055, .168), (.147, .0, .150)], .0085, black, 12); h.parent = hold
    for s in (-1, 1): k = lathe('pivot', [(0, 0), (.017, 0), (.019, .003), (.019, .010), (.016, .013), (0, .013)], black, 40); k.rotation_euler = (0, s * math.pi / 2, 0); k.location = (s * .136, 0, .150); k.parent = hold
    for o in list(hold.children):
        if o.name.split('.')[0] in ('lid', 'lidin', 'vent', 'slot', 'latch'): o.parent = hinge; o.location = Vector(o.location) - hinge.location
    hinge.rotation_euler = (math.radians(-lid), 0, 0)
    hold.location = loc; hold.rotation_euler = (0, 0, math.radians(rot)); bpy.context.view_layer.update()
    return hold, hold.matrix_world @ Vector((0, .045, .254))


def rice(spots, n=900, seed=1, name='Com', color=(.86, .83, .74), size=1.0):
    """Cooked rice, grain by grain. spots = mesh objects (grains lie on their upward faces) or [(pos, normal)]."""
    c = bpy.data.collections.new(name + 'Hat'); m = plain(name, color, .42, coat=.15, sss=.35, smudge=.2); bpy.context.scene.collection.children.link(c); L = []
    for k in range(4):
        rn = random.Random(k); V, F = [], []; bend = rn.uniform(-.5, .5)
        for i in range(9):
            a = math.pi * i / 8; x = -.0036 * math.cos(a); r = .00118 * max(.05, math.sin(a)) ** .55; b = bend * (x / .0036) ** 2 * .0009
            V += [(x, b + r * math.cos(q * math.pi / 4), r * 1.02 * math.sin(q * math.pi / 4)) for q in range(8)]
        F = [(i * 8 + q, i * 8 + (q + 1) % 8, (i + 1) * 8 + (q + 1) % 8, (i + 1) * 8 + q) for i in range(8) for q in range(8)]
        o = mesh('hat', V, F, m, True); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o)
    bpy.context.view_layer.layer_collection.children[c.name].exclude = True
    P_ = spots if isinstance(spots[0], tuple) else surface_points(spots, n, seed, up=(-.1, 1))
    return scatter(P_, c, (.85 * size, 1.15 * size), align=True, tilt=32, seed=seed, name=name)


def rice_bowl(loc, rot=0.0, n=1500, heap=1.0, seed=1, r=.058):
    """A bowl of hot rice, heaped."""
    k = r / .058; b = bowl(loc, rot, r=r, h=.056 * k); rn = random.Random(seed)
    prof = [(.0500, .0395), (.0495, .0420), (.045, .0480), (.036, .0560 + .004 * heap), (.024, .0600 + .008 * heap), (.012, .0620 + .010 * heap), (0, .0625 + .0105 * heap)]
    o = lathe('ComNen', [(a * k, z * k) for a, z in prof], plain('ComNen', (.80, .77, .68), .6, sss=.3), 48)
    for v_ in o.data.vertices: v_.co += Vector((0, 0, 1)) * (.0035 * nvec(v_.co * 55 + Vector((seed * 7, 0, 0))).x) * (1 if v_.co.xy.length < .046 * k else 0)
    o.location = loc; bpy.context.view_layer.update(); return b, o, rice([o], n, seed, 'Com%d' % seed)


def plate(loc, r=.105, h=.022, mat=None):
    """White enamel-glazed plate with a blue rim."""
    m = mat or picture(VN + '/plate.png', .10, coat=.6, wear=.04)
    o = lathe('Dia', [(0, .003), (r * .52, .003), (r * .55, 0), (r * .60, 0), (r * .62, .004), (r * .86, h * .55), (r, h), (r * .995, h + .0022), (r * .84, h * .66), (r * .60, .0075), (0, .0065)], m, 96, sub=1); o.location = loc; return o


def slippers(loc, rot=0.0, gap=.115, color=(.80, .55, .16), skew=(4, -9)):
    """Dép tổ ong: the honeycomb rubber slippers under every staircase in the North. Toes point to +Y."""
    m = plain('DepToOng', color, .62, smudge=.5, bump=.3, bscale=300); hole = plain('DepLo', tuple(c * .25 for c in color), .9); h = put(None, 'Dep')
    for s in (-1, 1):
        g = put(None, 'dep'); g.parent = h; g.location = (s * gap / 2, skew[0] * .004 * s, 0); g.rotation_euler = (0, 0, math.radians(skew[(s + 1) // 2])); n = 64; V = []
        for z, k in ((0, .96), (.004, 1), (.018, 1), (.022, .97)):
            for i in range(n):
                a = 2 * math.pi * i / n; y = .130 * math.sin(a); u = (y + .130) / .26; w = (.036 + .013 * u - .010 * math.exp(-((u - .42) / .16) ** 2)) * abs(math.cos(a)) ** .62
                V.append((math.copysign(w, math.cos(a)) * k + s * -.006 * u, y * k, z + .010 * max(0, u - .8) * u))
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n)), tuple(reversed(range(n)))]
        o = mesh('de', V, F, m, False); o.parent = g; bev(o, .0015, 2); L = []
        for j in range(-11, 12):
            for i in range(-4, 5):
                x, y = i * .0092 + (j % 2) * .0046, j * .0108; u = (y + .13) / .26; w = .036 + .013 * u - .010 * math.exp(-((u - .42) / .16) ** 2)
                if abs(x + s * .006 * u) < w * (1 - (abs(y) / .13) ** 3) - .007: L.append(((.0066, .0076, .0006), (x, y, .0222 + .010 * max(0, u - .8) * u)))
        q = boxes('lo', L, hole); q.parent = g
        for k in range(4):                                                    # the wide strap, four ribs
            y0 = .030 + k * .016; w = .047; q = tube('quai', [(-w, y0 - .018, .010), (-w * .86, y0 - .006, .038), (0, y0 + .004, .056), (w * .86, y0 - .006, .038), (w, y0 - .018, .010)], .0078, m, 10, smooth=True); q.scale = (1, 1, 1); q.parent = g
    h.location = loc; h.rotation_euler = (0, 0, math.radians(rot)); return h


def bars(x0, x1, z0, z1, y, mat, n=9, r=0.0065):
    """Song cửa sổ: welded window bars with a row of rings, the pattern on half the windows in the country."""
    L = [([(x0 + (x1 - x0) * i / n, y, z0), (x0 + (x1 - x0) * i / n, y, z1)], None) for i in range(n + 1)]
    H = z1 - z0; L += [([(x0, y, z), (x1, y, z)], None) for z in (z0 + H * .06, z0 + H * .70, z0 + H * .94)]
    o = tubes('Bars', L, r, mat, 8, smooth=False); w = (x1 - x0) / n; rr = w * .47; L = []
    for i in range(n):
        cx, cz = x0 + w * (i + .5), z0 + H * .82; L.append(([(cx + rr * math.cos(a * math.pi / 12), y, cz + rr * math.sin(a * math.pi / 12)) for a in range(25)], None))
    return o, tubes('Rings', L, r * .75, mat, 8, smooth=False)


def wall_with_hole(name, x0, x1, z0, z1, hx0, hx1, hz0, hz1, y, th, mat):
    """Four boxes around an opening: thick, light-tight, no boolean."""
    P = lambda a, b, c, d: box(name, (b - a, th, d - c), ((a + b) / 2, y + th / 2, (c + d) / 2), mat)
    return [P(x0, hx0, z0, z1), P(hx1, x1, z0, z1), P(hx0, hx1, z0, hz0), P(hx0, hx1, hz1, z1)]


# ───────────────────────── streets and houses ─────────────────────────

def boxes(name, L, mat=None):
    """Many plain boxes as one mesh: L = [(size, loc)] or [(size, loc, (rx, ry, rz) degrees)]."""
    V, F = [], []
    for it in L:
        s, l = it[0], Vector(it[1]); R = Euler([math.radians(a) for a in it[2]]).to_matrix() if len(it) > 2 else None; b = len(V)
        for z in (-.5, .5):
            for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)): v = Vector((x * s[0], y * s[1], z * s[2])); V.append((R @ v if R else v) + l)
        F += [tuple(b + i for i in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return mesh(name, V, F, mat)


def facade(name, x0, x1, z0, z1, holes, y, th, mat):
    """A wall from solid boxes around openings [(hx0, hx1, hz0, hz1)] that do not overlap in x."""
    out, x = [], x0; P = lambda a, b, c, d: out.append(box(name, (b - a, th, d - c), ((a + b) / 2, y + th / 2, (c + d) / 2), mat)) if b - a > .001 and d - c > .001 else None
    for a, b, c, d in sorted(holes): P(x, a, z0, z1); P(a, b, z0, c); P(a, b, d, z1); x = b
    P(x, x1, z0, z1); return out


def shutter(x, y, z0, z1, w, side, angle, mat, drop=0.0):
    """One louvred leaf hinged at x. side -1/1 = opens to the left/right; angle 0 closed, 170 flat on the wall; drop = hangs off one hinge (degrees)."""
    H = z1 - z0; c = H / 2; L = [((.05, .035, H), (-side * k, 0, c)) for k in (.025, w - .025)] + [((w - .1, .035, .07), (-side * w / 2, 0, z)) for z in (.035, c, H - .035)]
    L += [((w - .1, .040, .008), (-side * w / 2, 0, .10 + i * .046), (38, 0, 0)) for i in range(int((H - .2) / .046))]
    o = boxes('Shutter', L, mat); o.location = (x, y, z0); o.rotation_euler = (0, math.radians(drop), math.radians(-side * angle)); return o


def corrugated(name, w, l, mat, pitch=.076, amp=.012, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Mái tôn: a corrugated sheet, w across the waves, l along them."""
    n = max(8, int(w / pitch * 8)); V = [(-w / 2 + w * i / n, (j - .5) * l, amp * math.sin(i / 8 * 2 * math.pi)) for j in (0, 1) for i in range(n + 1)]
    o = mesh(name, V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], mat, True); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .0015; o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o


def pole(loc, h=8.5, mat=None):
    """Cột điện: tapered concrete post with cross-arms and porcelain insulators. Returns the wire points at the top."""
    x, y, z = loc; mat = mat or pbr('concrete_moss', 1.2, sat=.35, bump=.5, streaks=.6)
    lathe('Pole', [(0, h), (.085, h), (.085, h - .01), (.15, 0), (.15, -.4)], mat, 24, loc); st = pbr('rusty_metal_04', .6, metal=.6); W = []
    for k, dz in enumerate((.25, .95)):
        box('Arm', (1.3, .06, .06), (x, y - .1, z + h - dz), st, .004)
        for dx in (-.58, -.36, .36, .58):
            lathe('Ins', [(0, .13), (.018, .13), (.034, .10), (.022, .085), (.040, .055), (.024, .040), (.040, .012), (0, 0)], plain('Porcelain', (.55, .50, .44), .15), 20, (x + dx, y - .1, z + h - dz + .03)); W.append(Vector((x + dx, y - .1, z + h - dz + .15)))
    return W


def wires(pairs, mat=None, r=.008, sag=.35, seed=2):
    """Hanging cables between point pairs, each with its own sag: the tangle over every Vietnamese alley."""
    rr = random.Random(seed); L = []
    for a, b in pairs:
        a, b = Vector(a), Vector(b); s = sag * rr.uniform(.5, 1.5) * (a - b).length / 6; L.append(([a.lerp(b, i / 14) - Vector((0, 0, s * 4 * (i / 14) * (1 - i / 14))) for i in range(15)], [rr.uniform(.6, 1.5)] * 15))
    return tubes('Wires', L, r, mat or plain('Cable', (.012, .012, .013), .55), 6)


def tube_house(age=0.0, w=4.0, d=8.0, floors=3, paint=(1.0, .88, .62), seed=1, tex='yellow_plaster', H0=3.4, H=3.15, tank=True, number=True, wood=(.42, .62, .50), lived=None):
    """Nhà ống: narrow street house, front wall on y=0 facing -Y, centred on x=0. age 0 = lived in, 1 = decades of rain.
    Returns dict(solid=objects for roots()/surface_points(), top=z of the roof slab, starts=good places for roots to begin)."""
    rr = random.Random(seed); A = age; X0, X1 = -w / 2, w / 2; T_ = .22; Y = lambda i: H0 + (i - 1) * H if i else 0; top = Y(floors); S_ = []
    wall = pbr(tex, 1.9, paint, bump=.45, grime=.2 + .5 * A, streaks=.12 + .75 * A, moss=.62 * A, under=('damaged_plaster', 1.7, .12 + .5 * A), sat=1 - .15 * A)
    trim = pbr('white_plaster_02', 1.4, (.95, .92, .84), bump=.4, grime=.25 + .5 * A, streaks=.2 + .75 * A, moss=.66 * A); conc = pbr('painted_concrete_02', 1.5, bump=.5, grime=.4 + .4 * A, streaks=.8 * A, moss=.7 * A)
    lived = A <= .3 if lived is None else lived; r2 = random.Random(seed + 500)                    # lived: shutters mostly to, glass and curtains behind the open ones, clean roller doors
    leaf = pbr('rusty_painted_metal', .9, wood, bump=.35, grime=.3 * A, sat=1 - .2 * A); iron = pbr('rusty_metal_04', .5, (.8, .9, .85) if A < .3 else (1, .8, .65), metal=.3); dark = plain('Inside', (.05, .045, .04), .9)
    # carcass: side walls, back, floors, dark rooms
    S_ += [box('SideL', (T_, d, top + .9), (X0 + T_ / 2, d / 2 + .001, (top + .9) / 2), wall), box('SideR', (T_, d, top + .9), (X1 - T_ / 2, d / 2 + .001, (top + .9) / 2), wall)]
    box('Back', (w, T_, top), (0, d, top / 2), dark)
    for i in range(1, floors + 1): box('Slab', (w - .02, d, .16), (0, d / 2 + .03, Y(i) - .08), conc if i == floors else dark)
    # ground floor: roller door and a side door
    S_ += facade('F0', X0 + T_, X1 - T_, 0, H0, [(X0 + .42, X0 + 2.62, 0, 2.55), (X1 - .98, X1 - .42, 0, 2.3)], .0, T_, wall)
    rust = pbr('rusted_shutter' if A > .3 else 'rusty_painted_metal', 1.3, (.75, .85, .9) if A < .3 else (1, .92, .85), bump=.2, metal=.3) if not lived else plain('Cuon%d' % seed, ((.34, .36, .38), (.09, .20, .32), (.11, .25, .19), (.44, .41, .35), (.34, .085, .055), (.50, .52, .53))[(seed * 7 + 1) % 6], .42, .3, smudge=.7, bump=.15, bscale=30); lift = .28 if A > .3 else 0
    n = int((2.55 - lift) / .08); V = []; F = []
    for j in range(n * 4 + 1):
        z = lift + (2.55 - lift) * j / (n * 4); yy = .11 + .010 * abs(math.sin(j * math.pi / 4)); V += [(X0 + .40, yy, z), (X0 + 2.64, yy, z)]
    F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n * 4)]; o = mesh('Roller', V, F, rust); o.rotation_euler = (0, math.radians(1.6 * A), 0); S_.append(o)
    S_.append(box('Hood', (2.4, .34, .36), (X0 + 1.52, -.03, 2.75), rust, .01)); boxes('Door', [((.56, .05, 2.3), (X1 - .70, .14, 1.15))] + [((.44, .03, .5), (X1 - .70, .11, z)) for z in (.45, 1.15, 1.85)], leaf)
    # upper floors: slab balcony with turned balusters, a pair of louvred doors, a barred window
    prof = [(0, .60), (.045, .60), (.045, .56), (.028, .54), (.032, .50), (.026, .44), (.050, .26), (.058, .17), (.040, .09), (.030, .06), (.045, .04), (.045, 0), (0, 0)]; proto = None
    for i in range(1, floors):
        z = Y(i); a, b = X0 + .62, X0 + 1.98; c, e_ = X1 - 1.28, X1 - .52
        S_ += facade('F%d' % i, X0 + T_, X1 - T_, z, z + H, [(a, b, z + .02, z + 2.45), (c, e_, z + .95, z + 2.30)], .0, T_, wall)
        S_.append(box('Balcony', (w - .10, .98, .14), (0, -.48, z - .05), conc, .01)); S_.append(box('Lip', (w - .02, .10, .20), (0, -.99, z - .04), trim, .015))
        S_.append(box('RailB', (w - .16, .14, .07), (0, -.93, z + .09), trim, .008)); S_.append(box('RailT', (w - .12, .17, .08), (0, -.93, z + .80), trim, .015)); boxes('SideRail', [((.10, .84, .08), (s * (X1 - .12), -.46, z + .80)) for s in (-1, 1)] + [((.10, .84, .07), (s * (X1 - .12), -.46, z + .09)) for s in (-1, 1)], trim)
        k = int((w - .5) / .155)
        for j in range(k + 1):
            if A > .3 and rr.random() < .16 * A: continue                                       # some have fallen
            if proto is None: proto = lathe('Baluster', prof, trim, 20); q = proto
            else: q = bpy.data.objects.new('Baluster', proto.data); bpy.context.scene.collection.objects.link(q)
            q.location = (X0 + .25 + j * (w - .5) / k, -.93, z + .13)
        for s in (-1, 1): S_.append(box('Post', (.17, .17, .84), (s * (X1 - .12), -.93, z + .45), trim, .01))
        way = r2.choice(('shut', 'ajar', 'open', 'shut', 'half')) if lived else None
        if lived:
            boxes('Kinh', [((b - a, .012, 2.42), ((a + b) / 2, .165, z + 1.23)), ((e_ - c, .012, 1.35), ((c + e_) / 2, .165, z + 1.62))], plain('KinhToi', (.10, .12, .13), .04, transmission=.75, coat=.6)); boxes('DoKinh', [((.06, .05, 2.42), (x, .15, z + 1.23)) for x in (a + .03, (a + b) / 2, b - .03)] + [((b - a, .05, .06), ((a + b) / 2, .15, z + q)) for q in (.45, 2.05)], leaf)
            cw = r2.uniform(.25, .8) * (b - a); N = 40; V = [(a + cw * i / N, .200 + .018 * math.sin(i * 1.05 + z), z + q) for q in (.05, 2.4) for i in range(N + 1)]; mesh('Rem', V, [(i, i + 1, N + 2 + i, N + 1 + i) for i in range(N)], plain('Rem%d%d' % (seed, i), r2.choice(((.55, .50, .40), (.30, .36, .42), (.50, .28, .22), (.42, .46, .36))), .9), True)
        for s, x in ((-1, a), (1, b)): shutter(x, -.02 if A > .5 and s > 0 else .02, z + .03, z + 2.42, (b - a) / 2 - .005, s, (rr.uniform(8, 24) if s < 0 else rr.uniform(95, 140)) if A > .3 else 165 if not lived else {'shut': 1.5, 'ajar': r2.uniform(12, 40), 'open': 165, 'half': 2 if s < 0 else r2.uniform(95, 150)}[way], leaf, drop=rr.uniform(2, 5) * A * (s > 0))
        boxes('Frame', [((.07, .12, 2.45), (x, .12, z + 1.225)) for x in (a, b)] + [((b - a, .12, .07), ((a + b) / 2, .12, z + 2.42))] + [((.05, .10, 1.35), (x, .12, z + 1.625)) for x in (c + .02, e_ - .02)] + [((e_ - c, .10, .05), ((c + e_) / 2, .12, z + q)) for q in (.97, 2.28)], leaf)
        S_.append(box('Lintel', (b - a + .3, .16, .10), ((a + b) / 2, -.05, z + 2.55), trim, .01)); S_.append(box('LintelW', (e_ - c + .24, .16, .08), ((c + e_) / 2, -.05, z + 2.38), trim, .01)); S_.append(box('SillW', (e_ - c + .2, .16, .06), ((c + e_) / 2, -.05, z + .92), trim, .01))
        bars(c + .03, e_ - .03, z + .97, z + 2.28, .05, iron, 7); S_.append(box('Belt', (w + .02, .12, .16), (0, -.045, z + H - .26), trim, .015))
    for s in (-1, 1):                                                                            # pilasters
        S_.append(box('Pil', (.30, .10, top + .1), (s * (X1 - .15), -.045, (top + .1) / 2), trim, .01))
    # cornice, breeze-block parapet, water tank
    for q, (yy, hh) in enumerate(((.10, .10), (.20, .10), (.32, .08))): S_.append(box('Cornice', (w + .1 + q * .06, .22 + yy, hh), (0, .11 - yy / 2, top - .10 + q * .095), trim, .012))
    B = []; m = int((w - .7) / .30); x0 = -m * .15
    for j in range(m):
        for r_ in range(2):
            if A > .3 and rr.random() < .10 * A: continue
            cx, cz = x0 + .15 + j * .30, top + .26 + r_ * .30; B += [((.30, .10, .035), (cx, .05, cz + q)) for q in (-.135, .135)] + [((.035, .10, .30), (cx + q, .05, cz)) for q in (-.135, .135)] + [((.33, .08, .03), (cx, .05, cz), (0, q, 0)) for q in (-45, 45)]
    S_.append(boxes('Breeze', B, trim)); S_.append(box('Cap', (w, .20, .08), (0, .05, top + .76), trim, .012)); [S_.append(box('PPost', (.3, .24, .95), (s * (X1 - .15), .05, top + .42), trim, .012)) for s in (-1, 1)]
    if tank:
        st = plain('InoxTank', (.60, .60, .58), .28 + .2 * A, 1.0, smudge=.8); R = .46; pr = [(0, 0), (.30, .015), (.42, .06), (R, .14)] + [(R + (.012 if j % 2 else 0), .14 + j * .07) for j in range(1, 17)] + [(R, 1.33), (.42, 1.41), (.30, 1.455), (0, 1.47)]
        o = lathe('Tank', pr, st, 64); o.rotation_euler = (0, math.pi / 2, math.radians(8)); o.location = (-.95, 1.7, top + 1.75 - .25 * A); S_.append(o)
        boxes('TankStand', [((.05, .05, 1.25), (x, y, top + .62)) for x in (-.8, .3) for y in (1.4, 2.05)] + [((1.3, .05, .05), (-.25, y, top + 1.24)) for y in (1.4, 2.05)], iron)
    if number: o = mesh('Plate', [(X1 - .30, -.0995, 1.78), (X1 - .01, -.0995, 1.78), (X1 - .01, -.0995, 1.99), (X1 - .30, -.0995, 1.99)], [(0, 1, 2, 3)], picture(VN + '/plate.png', .3, coat=.3, wear=.2 + .5 * A), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    starts = [(X1 - .3 - rr.random() * (w - .6), -.05, top + .8) for _ in range(5)] + [(X1 - .4, -.05, top + .85)] * 3 + [(rr.uniform(X0 + .3, X1 - .3), -.95, Y(i) + .85) for i in range(1, floors) for _ in range(2)]
    return dict(solid=S_, top=top, starts=starts, wall=wall, trim=trim, conc=conc, iron=iron)


def strangle(heart, crest, feet, face=.13, seed=1, trunk=.36, ground=None, shun=None, mat=None, forks=2, ties=8, name='Re'):
    """The roots of a cây si that has swallowed a wall running along x. Every stem comes down the short trunk as one of its flutes, spreads over the shoulder of the wall, runs down one face,
    flares at the soil and dives in; forks and thin ties join neighbours. heart (x, y, z): where the crown's limbs begin, about a metre above the wall; crest: height of the wall under the trunk;
    feet = [(x, side, radius), ...] with side -1 = front (-Y), 1 = back; face: half the thickness of the wall; ground(x, y): height of the soil; shun = (x, half width, z from, z to): an opening no stem crosses.
    Returns a curve: tear() it if the tree has to fall, then skin()."""
    rr = random.Random(seed); hx, hy, hz = heart; g = ground or (lambda x, y: 0.); L = []; N_ = lambda a, b, c=0.: noise.noise(Vector((a, b, c + seed))); st = lambda v: max(0., min(1., v)) ** 2 * (3 - 2 * max(0., min(1., v)))

    def clear(x, z, r, way):                                                                   # keep the opening free
        if not shun: return x
        c, w, z0, z1 = shun; k = st((z - z0 + .55) / .5) * st((z1 + .75 - z) / .6); return c + way * max((x - c) * way, (w + r * .85) * k) if k > 0 else x

    def down(x0, z0, xf, sd, r, w, bend, y0=None):                                              # from (x0, z0) to the soil at xf, hugging the face; then out into the ground
        zf = g(xf, sd * (face + .3)); way = 1 if xf > (shun[0] if shun else hx) else -1; n = max(8, int((z0 - zf) / .055)); P, R = [], []
        for i in range(n + 1):
            q = i / n; z = z0 + (zf + r * .3 - z0) * q; m = min(1, q * 4); x = x0 + (xf - x0) * (1 - (1 - q) ** bend) + m * (.17 * N_(q * 3.0, w) + .055 * N_(q * 8.5, w, 4)); x = clear(x, z, r, way)
            f = max(0, (q - .84) / .16); y = sd * (face + r * .42 + m * .05 * N_(q * 4, w, 9) + .42 * f * f + r * .35 * f); y = y if y0 is None else y0 + (y - y0) * st(q * 5); P.append((x, y, z)); R.append(r * (1.04 - .36 * q + .30 * f * f))
        x, y, z = P[-1]; dx = way * rr.uniform(.15, .9); ln = rr.uniform(.8, 1.9) * (.6 + r * 3); k = 16; r1 = R[-1]
        for i in range(1, k + 1): t = i / k; X, Y = x + dx * ln * t + .14 * N_(t * 3, w, 2) * t, y + sd * ln * t * .8; h = r1 * (.30 - .95 * t); P.append((X, Y, g(X, Y) + h)); R.append(r1 * (1 - .74 * t))
        return P, R
    top = crest + .12; stems = []
    for i, (xf, sd, r) in enumerate(feet):
        a = math.atan2(sd * .95, (xf - hx) / 1.7); rx, ry = math.cos(a) * trunk, math.sin(a) * trunk * .86; H = hz + .30 - top; tw = .22 * N_(i * 1.7, 3); P = []
        for j in range(9): t = j / 8; c, s = math.cos(tw * (1 - t)), math.sin(tw * (1 - t)); k = .70 + .30 * st(t * 1.2); P.append((hx + (rx * c - ry * s) * k, hy + (rx * s + ry * c) * k, hz + .30 - H * t))
        x0, y0, z0 = P[-1]; D, R = down(x0, z0, xf, sd, r, i * 4.7 + 1, 2.3 + .5 * rr.random(), y0); L.append((P[:-1] + D, [r * (1.0 + .10 * j / 8) for j in range(8)] + R)); stems.append((D, R, xf, sd))
        for _ in range(forks):
            q = rr.uniform(.14, .66); j = int(q * (len(D) - 17)); p = D[j]; rb = R[j] * rr.uniform(.34, .60); way = rr.choice((-1, 1)); xb = xf + way * rr.uniform(.28, .85)
            if shun and (xb - shun[0]) * (xf - shun[0]) < 0: xb = xf - way * rr.uniform(.28, .85)
            B, S_ = down(p[0], p[2], xb, sd, rb, i * 9.1 + _ * 3.3 + 40, 1.7, p[1]); L.append((B, S_))
    L.append(([(hx, hy, hz + .25 - (hz + .15 - top) * j / 7) for j in range(8)], [trunk * (.80 + .15 * j / 7) for j in range(8)]))      # heartwood
    for _ in range(ties):
        i = rr.randrange(len(stems)); D, R, xf, sd = stems[i]; mate = sorted((s for s in stems if s is not stems[i] and s[3] == sd), key=lambda s: abs(s[2] - xf))[:2]
        if not mate: continue
        E = rr.choice(mate)[0]; n = len(D) - 17; j = int(n * rr.uniform(.1, .62)); k = min(n, int(j + n * rr.uniform(.10, .32))); a, b = D[j], E[k]
        if shun and (a[0] - shun[0]) * (b[0] - shun[0]) < 0 and min(a[2], b[2]) < shun[3] + .1 and max(a[2], b[2]) > shun[2] - .1: continue
        r = rr.uniform(.020, .052); w = rr.random() * 50; L.append(([(a[0] + (b[0] - a[0]) * t + .06 * N_(t * 3, w), sd * (face + r * .5 + .05 * math.sin(math.pi * t) * N_(t * 2, w, 5)), a[2] + (b[2] - a[2]) * (t + .35 * t * (1 - t)) ) for t in np.linspace(0, 1, 14).tolist()], [r] * 14))
    return tubes(name, L, 1.0, mat, 12)


def fig_crown(base, height=5.0, spread=4.0, bark=None, leaf=None, sprays=5000, seed=4, lean=(0, 0), r0=.16, limbs=6, size=.085, res=7):
    """Cây si: a crown of real limbs that fork three times, leaf sprays clustered on every tip. Returns (limbs, tips)."""
    rr = random.Random(seed); L, tips = [], []

    def grow(p, d, ln, r, dep, old=None):                                                 # a fork leaves along the parent limb and bends away, it does not kink
        pts, rad = [p.copy()], [r]; n = 9
        for i in range(n):
            w = nvec(p * .9 + Vector((seed, 0, 0))) * .42; d = (d + w * .5 + Vector((0, 0, .05))).normalized(); p = p + (old.lerp(d, (i + 1) / 4).normalized() if old and i < 3 else d) * ln / n; pts.append(p.copy()); rad.append(r * (1 - .55 * (i + 1) / n))
            if dep >= 2: tips.append((p.copy(), d.copy()))
        L.append((pts, rad))
        if dep < 3:
            for _ in range(3 if dep else rr.choice((3, 4))):
                q = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(.12, .6))).normalized(); grow(p.copy(), (d * .85 + q * .85).normalized(), ln * rr.uniform(.52, .78), r * .45 * rr.uniform(.8, 1.1), dep + 1, d)
    for i in range(limbs):
        a = i / limbs * 6.283 + rr.uniform(-.4, .4); d = Vector((math.cos(a) * spread / height + lean[0], math.sin(a) * spread / height + lean[1], rr.uniform(.55, 1.2))).normalized(); grow(Vector(base), d, height * .42 * rr.uniform(.8, 1.2), r0 * rr.uniform(.6, 1.1), 0)
    leaf = leaf or leaf_mat(); src = []
    for k in range(6): o = leaf_spray('Spray%d' % k, leaf, 16, size, .42, k + seed, .6); o.hide_render = o.hide_viewport = True; src.append(o)
    P = []
    for _ in range(sprays): p, d = rr.choice(tips); q = Vector((rr.gauss(0, .26), rr.gauss(0, .26), rr.gauss(0, .17))); P.append((p + q, (d + q * 2 + Vector((0, 0, .4))).normalized()))
    scatter(P, src, (.75, 1.35), .55, 35, seed, 'Leaves')
    return tubes('Limbs', L, 1.0, bark, res), src


def curtain(tops, mat, n=6, length=(1.2, 4.0), r=.007, seed=1, spread=.35, name='Curtain'):
    """Aerial roots hanging free: bundles of thin strands dropping from each point in tops [(x, y, z)]."""
    rr = random.Random(seed); L = []
    for t in tops:
        for _ in range(n):
            p = Vector(t) + Vector((rr.gauss(0, spread), rr.gauss(0, spread * .4), 0)); ln = rr.uniform(*length); k = rr.uniform(.5, 1.6) * r; ph = rr.uniform(0, 9)
            L.append(([p + Vector((.05 * math.sin(ph + q * .7) * q / 9, .04 * math.cos(ph + q * .9) * q / 9, -ln * q / 9)) for q in range(10)], [k * (1 - .6 * q / 9) for q in range(10)]))
    return tubes(name, L, 1.0, mat, 5)


def beam(L, a, b, w, h, lace=0):
    """One riveted steel member between a and b, appended to L as (size, centre, matrix). lace > 0: two flats joined by zigzag bars, as French bridges of 1900 were built."""
    a, b = Vector(a), Vector(b); d = b - a; ln = d.length; y = d.normalized(); x = y.cross(Vector((0, 1, 0))); x = Vector((1, 0, 0)) if x.length < 1e-3 else x.normalized(); z = x.cross(y).normalized(); M = Matrix((x, y, z)).transposed()
    if not lace: L.append(((w, ln, h), (a + b) / 2, M)); return
    for s in (-1, 1): L.append(((w * .16, ln, h), (a + b) / 2 + x * s * w * .42, M))
    n = max(2, int(ln / (w * 1.5))); lw = w * .84; st = ln / n; dl = math.hypot(lw, st); an = math.atan2(lw, st)
    for i in range(n):
        for q in (-1, 1): L.append(((w * .13, dl, .012), a + y * (i + .5) * st + z * q * h * .46, M @ Matrix.Rotation(-an if (i + (q > 0)) % 2 else an, 3, 'Z')))


def beams(name, L, mat):
    V, F = [], []
    for s, c, M in L:
        k = len(V); V += [c + M @ Vector((x * s[0] / 2, y * s[1] / 2, z * s[2] / 2)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        F += [tuple(k + q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return mesh(name, V, F, mat)


def long_bien(n=6, L=52.0, deck=9.0, w=5.6, low=4.6, peak=15.0, panels=12, gone=None, seed=2, mat=None, stone=None):
    """Cầu Long Biên: riveted cantilever trusses along +X, tallest over the stone piers, rail in the middle, a road hung on each side.
    Span i runs from x=i*L to (i+1)*L. Returns (spans, mat): move or key a span object to let it fall (its origin is the left pier, at deck height)."""
    rr = random.Random(seed); mat = mat or pbr('rust_coarse_01', 1.6, (.95, .72, .62), bump=.6, metal=.35, wet=.7, under=('rusty_metal_02', 1.2, .4)); stone = stone or pbr('chipped_concrete', 2.4, (.62, .62, .58), bump=.8, grime=.7, moss=.5, wet=.6)
    hh = lambda u: low + (peak - low) * abs(2 * u - 1) ** 1.35; P = panels; X = lambda i: L * i / P; B = []
    for y in (-w / 2, w / 2):
        for i in range(P):
            a, b = X(i), X(i + 1); ha, hb = hh(i / P), hh((i + 1) / P); beam(B, (a, y, 0), (b, y, 0), .42, .36, 1); beam(B, (a, y, ha), (b, y, hb), .46, .38, 1); beam(B, (a, y, 0), (a, y, ha), .30, .26, 1)
            up = i < P / 2; beam(B, (a, y, ha if up else 0), (b, y, 0 if up else hb), .26, .20, 1)
            if max(ha, hb) > 8: m = (a + b) / 2; beam(B, (a, y, ha / 2), (b, y, hb / 2), .14, .12); beam(B, (a, y, 0 if up else ha / 2), (b, y, hb / 2 if up else 0), .12, .10)
        beam(B, (L, y, 0), (L, y, peak), .5, .4, 1)
    for i in range(P + 1):
        x, h = X(i), hh(i / P); beam(B, (x, -w / 2 - 2.6, -.25), (x, w / 2 + 2.6, -.25), .28, .5); beam(B, (x, -w / 2, h), (x, w / 2, h), .24, .24, 1)
        if h > 6.2: beam(B, (x, -w / 2, h), (x, w / 2, 5.4), .13, .10); beam(B, (x, w / 2, h), (x, -w / 2, 5.4), .13, .10); beam(B, (x, -w / 2, 5.4), (x, w / 2, 5.4), .2, .2)
        if i < P: q = hh((i + 1) / P); beam(B, (x, -w / 2, h), (X(i + 1), w / 2, q), .13, .10); beam(B, (x, w / 2, h), (X(i + 1), -w / 2, q), .13, .10)
    for y in (-1.6, -.5, .5, 1.6): beam(B, (0, y, -.05), (L, y, -.05), .16, .34)
    for y in (-w / 2 - 2.55, w / 2 + 2.55):                                                          # footway railings
        for z in (.45, .8, 1.1): beam(B, (0, y, z), (L, y, z), .05, .05)
        for i in range(int(L / 1.6)):
            if rr.random() > .12: beam(B, (i * 1.6, y, 0), (i * 1.6, y, 1.12), .07, .07)
    plank = [((1.05, 2.3, .07), Vector((x * 1.12 + .5, s * (w / 2 + 1.4), .04)), Matrix.Rotation(rr.gauss(0, .02), 3, 'Z')) for x in range(int(L / 1.12)) for s in (-1, 1) if rr.random() > .16] + [((.22, 2.5, .16), Vector((x * .7, 0, .16)), Matrix.Rotation(rr.gauss(0, .03), 3, 'Z')) for x in range(int(L / .7)) if rr.random() > .1]
    pm = pbr('painted_concrete_02', 1.6, (.5, .47, .42), bump=.7, grime=.8, moss=.5, wet=.6); S0 = beams('Span', B, mat); D0 = beams('Deck', plank, pm); out = []
    for i in range(n):
        h = put(None, 'SPAN%d' % i); h.location = (i * L, 0, deck)
        for s in (S0, D0): o = s if not i else put(s.data, s.name); o.parent = h
        out.append(h)
    for i in range(n + 1):                                                                         # piers: battered, with a pointed cutwater, and a cap
        V = []; prof = [(-1.6, -4.4), (1.6, -4.4), (1.9, 0), (1.6, 4.4), (0, 6.2), (-1.6, 4.4), (-1.9, 0)]
        prof = [(-1.7, -4.6), (0, -6.6), (1.7, -4.6), (1.7, 4.6), (0, 6.6), (-1.7, 4.6)]; Z = [(-3, 1.22), (deck - 1.9, 1.0), (deck - 1.85, 1.12), (deck - 1.45, 1.12), (deck - 1.4, .98), (deck - .55, .98)]
        for z, k in Z: V += [(i * L + x * k, y * k, z) for x, y in prof]
        m = len(prof); bev(mesh('Pier', V, [(r * m + q, r * m + (q + 1) % m, (r + 1) * m + (q + 1) % m, (r + 1) * m + q) for r in range(len(Z) - 1) for q in range(m)] + [tuple(range((len(Z) - 1) * m, len(Z) * m))], stone), .05)
    return out, mat


def bicycle(loc, rot=0.0, color=(.05, .12, .20), lean=7.0, basket=True):
    """Xe đạp: a plain city bike, front wheel towards +X at rot 0, leaning to its left. Returns its parent."""
    fr = plain('KhungXe', color, .3, coat=.4, smudge=.5); ch = plain('Mạ', (.55, .55, .56), .22, 1.0, smudge=.6); ru = plain('Lop', (.012, .012, .013), .7); sa = plain('Yen', (.02, .018, .017), .5, bump=.3); R = .325; h = put(None, 'XeDap'); old = set(bpy.data.objects)
    ci = lambda cx, r, y=0, n=48, a0=0, a1=6.2832: [(cx + r * math.cos(a0 + (a1 - a0) * i / n), y, R + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (a1 - a0 < 6.28))]
    tubes('Lop', [(ci(x, R - .012), None) for x in (0, 1.05)], .016, ru, 8, cyclic=True); tubes('Vanh', [(ci(x, R - .036), None) for x in (0, 1.05)], .010, ch, 6, cyclic=True)
    tubes('Nan', [([(x + .02 * math.cos(a), .022 * s, R + .02 * math.sin(a)), (x + (R - .04) * math.cos(a + .25 * s), 0, R + (R - .04) * math.sin(a + .25 * s))], None) for x in (0, 1.05) for k in range(28) for a, s in ((k / 28 * 6.2832, 1 if k % 2 else -1),)], .0011, ch, 4)
    bb, st, hb, ht = (.43, 0, .28), (.30, 0, .76), (.90, 0, .60), (.85, 0, .84)
    tubes('Khung', [([bb, st], None), ([bb, hb], None), ([(.335, 0, .62), (.862, 0, .78)], None), ([hb, ht], None)], .016, fr, 10); tubes('Cang', [([(.30 + .02, .0, .70), (.10, .05 * s, .45), (0, .055 * s, R)], None) for s in (-1, 1)] + [([bb, (.12, .055 * s, .31), (0, .055 * s, R)], None) for s in (-1, 1)] + [([hb, (.96, .05 * s, .52), (1.05, .055 * s, R)], None) for s in (-1, 1)], .009, fr, 8)
    tubes('GhiDong', [([(.85, 0, .84), (.84, 0, 1.0)], None), ([(.66, -.29, 1.02), (.76, -.27, 1.03), (.86, -.12, 1.0), (.86, .12, 1.0), (.76, .27, 1.03), (.66, .29, 1.02)], None), ([(.30, 0, .76), (.285, 0, .86)], None)], .011, ch, 8); tubes('TayNam', [([(.64, .29 * s, 1.018), (.755, .272 * s, 1.03)], None) for s in (-1, 1)], .017, ru, 8)
    tubes('ChanBun', [(ci(0, R + .022, 0, 30, .3, 3.3), None), (ci(1.05, R + .022, 0, 24, .15, 2.4), None)], .021, fr, 6); tubes('Dia', [([(.43 + .085 * math.cos(i / 32 * 6.2832), .05, .28 + .085 * math.sin(i / 32 * 6.2832)) for i in range(33)], None), ([(.43, .05, .28), (.52, .07, .42)], None), ([(.43, -.05, .28), (.34, -.07, .14)], None), ([(.43, .05, .365), (0, .05, .365)], None), ([(.43, .05, .195), (0, .05, .285)], None)], .007, ch, 6)
    boxes('BanDap', [((.09, .09, .02), (.52, .115, .42)), ((.09, .09, .02), (.34, -.115, .14))], ru); boxes('Yen', [((.25, .13, .05), (.27, 0, .885)), ((.12, .05, .045), (.42, 0, .885))], sa); tubes('GacBaGa', [([(.24, .05 * s, .70), (-.22, .06 * s, .70), (0, .055 * s, R)], None) for s in (-1, 1)] + [([(-.05 * k + .1, -.06, .70), (-.05 * k + .1, .06, .70)], None) for k in range(6)], .006, ch, 6)
    if basket: bx = lambda x, y, z: (.93 + .30 * x, .17 * y * (.85 + .15 * z), .76 + .24 * z); tubes('Gio', [([bx(0, -1, z), bx(1, -1, z), bx(1, 1, z), bx(0, 1, z), bx(0, -1, z)], None) for z in (0, .25, .5, .75, 1)] + [([bx(x, y, 0), bx(x, y, 1)], None) for x in (0, .2, .4, .6, .8, 1) for y in (-1, 1)] + [([bx(x, y, 0), bx(x, y, 1)], None) for y in (-.6, -.2, .2, .6) for x in (0, 1)] + [([bx(0, y, 0), bx(1, y, 0)], None) for y in (-.6, -.2, .2, .6)], .0022, ch, 4)
    for o in set(bpy.data.objects) - old: o.parent = h
    h.location = loc; h.rotation_euler = (math.radians(-lean), 0, math.radians(rot)); return h


def bricks(name, u0, u1, z0, z1, keep, at, mat, core, axis='x', bare=.35, th=.22, seed=1, mortar=None, raw=False):
    """A broken wall: brick courses, toothed where keep(u, z) turns false, plaster still on where no edge is near. at = the wall's other coordinate.
    mat = the bricks that show at the broken edge, core = the plastered face, mortar = what lies between the bare bricks (default: core). raw=True: only the three lists of (size, centre)."""
    B, P, V = [], [], []; rr = random.Random(seed); n = int((z1 - z0) / .075); m = int((u1 - u0) / .22) + 2; put_ = lambda L, u, z, l, t, h_: L.append(((l, t, h_), (u, at + th / 2, z)) if axis == 'x' else ((t, l, h_), (at + th / 2, u, z)))
    for j in range(n):
        for i in range(m):
            u = u0 + (i + (.5 if j % 2 else 0)) * .22; z = z0 + (j + .5) * .075
            if u < u0 or u > u1 or not keep(u, z): continue
            q = bare * (.45 + 1.1 * noise.noise(Vector((u * 1.3, z * 1.3, seed)))); edge = any(not keep(u + a, z + b) for a, b in ((q, 0), (-q, 0), (0, q), (0, -q)))
            if edge: put_(B, u, z, .206, th - .05 + rr.uniform(-.012, .012), .062)
            else: put_(P, u, z, .2203, th, .0753)
            if edge: put_(V, u, z, .2203, th - .08, .0753)
    if raw: return B, V, P
    if mortar: return [boxes(name + 'Gach', B, mat), boxes(name + 'Vua', V, mortar), boxes(name + 'To', P, core)]
    return [boxes(name + 'Gach', B, mat), boxes(name + 'Vua', P + V, core)]


def ragged_slab(name, x0, x1, y0, y1, z, mat, bar, th=.14, bite=.7, seed=1, n=26, rods=12):
    """A concrete floor whose front edge (y0 side) has broken off, reinforcing bars sticking out and drooping."""
    rr = random.Random(seed); f = lambda x: y0 + bite * (.5 + noise.noise(Vector((x * .9, seed * 3.1, 0))) + .35 * noise.noise(Vector((x * 4.2, seed, 2)))); xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; V = []; F = []
    for x in xs: V += [(x, f(x), z), (x, y1, z), (x, f(x) + rr.uniform(.02, .10), z - th), (x, y1, z - th)]
    for i in range(n): a, b = i * 4, i * 4 + 4; F += [(a, b, b + 1, a + 1), (a + 2, a + 3, b + 3, b + 2), (a, a + 2, b + 2, b)]
    L = []
    for k in range(rods):
        x = rr.uniform(x0 + .1, x1 - .1); y = f(x) + .05; ln = rr.uniform(.15, .75); dr = rr.uniform(.05, .5); sx = rr.uniform(-.15, .15); L.append(([(x + sx * q * q, y - ln * q, z - th * .55 - dr * q * q) for q in (0, .25, .5, .75, 1)], None))
    return [mesh(name, V, F, mat), tubes(name + 'Thep', L, .007, bar, 6)]


def vary(mat, lo=.55, hi=1.25, name='ngau'):
    """Every brick its own shade: multiplies the colour by the per-face attribute that masonry() (or shade()) writes."""
    nt = mat.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); s = bs.inputs['Base Color'] if bs else None
    if not s or not s.is_linked: return mat
    src = s.links[0].from_socket; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = lo; r.inputs['To Max'].default_value = hi; nt.links.new(a.outputs['Fac'], r.inputs['Value'])
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; nt.links.new(src, m.inputs[6]); nt.links.new(r.outputs['Result'], m.inputs[7]); nt.links.new(m.outputs[2], s); return mat


def shade(o, per=6, seed=1, name='ngau'):
    """One random number for every per faces (one box) of o, read by vary()."""
    me = o.data; n = len(me.polygons); v = np.random.default_rng(seed).beta(2.2, 2.2, n // per + 1).repeat(per)[:n].astype('f'); a = me.attributes.new(name, 'FLOAT', 'FACE'); a.data.foreach_set('value', v); return o


def masonry(name, u0, u1, z0, z1, keep, at, brick, plaster, mortar, axis='x', bare=.35, th=.22, seed=1, holes=.36, damp=.35, step=.035, skin=.026, raw=False, gaps=(), bats=0.):
    """A broken brick wall whose plaster has come away in real patches: toothed bricks where keep(u, z) ends, and over them a sheet of plaster with its own torn outline (not the outline of the bricks),
    fallen islands inside (holes: lower = more) and a rotten foot (damp, metres). at = the wall's other coordinate, th = thickness.
    gaps: windows and doors as (u0, u1, z0, z1): bricks are cut straight at the jamb and the plaster runs up to it, unlike the toothed torn edge of keep().
    bats: share of the half-brick gaps along the torn edge that still hold a broken half brick (.5 = irregular; 0 = every second course stands out like the rungs of a ladder).
    raw=True: dict of lists of (size, centre): B bricks, V their mortar, P plastered blocks, S small plates along the torn edge, for walls that must fall apart (wreck.py)."""
    from mathutils import kdtree
    nu, nz_ = int((u1 - u0) / step) + 1, int((z1 - z0) / step) + 1; U = [u0 + i * step for i in range(nu + 1)]; Z = [z0 + j * step for j in range(nz_ + 1)]; N = noise.noise
    K = [[bool(keep(u, z)) for u in U] for z in Z]; out = [(U[i], Z[j]) for j in range(nz_ + 1) for i in range(nu + 1) if not K[j][i] and any(K[b][a] for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if 0 <= a <= nu and 0 <= b <= nz_)]
    kd = kdtree.KDTree(len(out) + 1); kd.insert((1e3, 0, 1e3), 0); [kd.insert((u, 0, z), i + 1) for i, (u, z) in enumerate(out)]; kd.balance()

    def field(u, z):                                                                   # metres of plaster left between here and the nearest torn edge; < 0 = bare brick
        fine = .040 * N(Vector((u * 8, z * 8, seed))) + .020 * N(Vector((u * 21, z * 21, seed + 5))); d = kd.find((u, 0, z))[2] - bare * max(.10, .45 + 1.1 * N(Vector((u * 1.3, z * 1.3, seed)))) - fine
        isle = (holes - N(Vector((u * .8 + 7, z * .8, seed + 40))) - .5 * N(Vector((u * 2.1, z * 2.1, seed + 41)))) * .8 - fine; foot = (z - z0) - damp * (.5 + 1.4 * N(Vector((u * 1.1, 3.3, seed + 9)))) - fine * 2
        return min(d, isle, foot)
    hole = lambda u, z: any(a - .04 < u < b + .04 and c - .02 < z < d + .02 for a, b, c, d in gaps); F = [[field(U[i], Z[j]) if K[j][i] and not hole(U[i], Z[j]) else -.05 for i in range(nu + 1)] for j in range(nz_ + 1)]

    def parts(a, b, z):
        r = [(a, b)]
        for p, q, lo, hi in gaps:
            if lo < z < hi: r = [w for x, y in r for w in ((x, min(y, p)), (max(x, q), y)) if w[1] - w[0] > .035]
        return r
    f_at = lambda u, z: F[min(nz_, max(0, int((z - z0) / step + .5)))][min(nu, max(0, int((u - u0) / step + .5)))]
    B, V, P, S = [], [], [], []; rr = random.Random(seed); rb = random.Random(seed + 77); n = int((z1 - z0) / .075); m = int((u1 - u0) / .22) + 2; put_ = lambda L, u, z, l, t, h_, o=0: L.append(((l, t, h_), (u, at + th / 2 + o, z)) if axis == 'x' else ((t, l, h_), (at + th / 2 + o, u, z)))
    for j in range(n):
        for i in range(m):
            u = u0 + (i + (.5 if j % 2 else 0)) * .22; z = z0 + (j + .5) * .075
            if u < u0 or u > u1 or not keep(u, z):
                for sd in (-1, 1) if bats and rb.random() < bats * 1.3 else ():
                    c = u + sd * .055
                    if u0 < c < u1 and keep(u + sd * .12, z) and keep(u + sd * .22, z) and not hole(c, z): l = rb.uniform(.07, .125); put_(B, u + sd * (.11 - l / 2), z + rb.uniform(-.003, .003), l, th - 2 * skin + rb.uniform(-.05, .004), .062); put_(V, u + sd * (.11 - l / 2), z, l * .9, th - 2 * skin - .05, .0753)
                continue
            for ua, ub in parts(u - .11, u + .11, z):
                l = ub - ua; c = (ua + ub) / 2; w = l / .22; sub = [(c + a * .0735 * w, z + b * .0188) for a in (-1, 0, 1) for b in (-1, 1)]; on = [f_at(*q) > 0 for q in sub]
                if all(on) and min(f_at(c + a * w, z + b) for a in (-.11, .11) for b in (-.05, .05)) > .02: put_(P, c, z, l + .0003, th if raw else th - 2 * skin + .004, .0753); continue
                put_(B, c, z, l - .014, th - 2 * skin + rr.uniform(-.014, .004), .062); put_(V, c, z, l + .0003, th - 2 * skin - .024, .0753)
                if raw:
                    for (a, b), k in zip(sub, on):
                        if k: put_(S, a, b, .0735 * w, skin, .0377, -(th - skin) / 2); put_(S, a, b, .0735 * w, skin, .0377, (th - skin) / 2)
    if raw: return dict(B=B, V=V, P=P, S=S)
    vs, fs = [], []; P3 = (lambda u, y, z: (u, y, z)) if axis == 'x' else (lambda u, y, z: (y, u, z)); flip = axis != 'x'
    for y, yb, front in ((at, at + skin + .004, True), (at + th, at + th - skin - .004, False)):
        def poly(q):
            b = len(vs); vs.extend(P3(u, y, z) for u, z in q); r = list(range(b, b + len(q))); fs.append(tuple(r if front != flip else r[::-1]))
        for j in range(nz_):
            run = None
            for i in range(nu + 1):
                c = [(U[a], Z[b], F[b][a]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))] if i < nu else None; full = c and all(q[2] > 0 for q in c)
                if full: run = i if run is None else run; continue
                if run is not None: poly([(U[run], Z[j]), (U[i], Z[j]), (U[i], Z[j + 1]), (U[run], Z[j + 1])]); run = None
                if not c or all(q[2] <= 0 for q in c): continue
                q, cut = [], []
                for k in range(4):
                    a, b = c[k], c[(k + 1) % 4]
                    if a[2] > 0: q.append((a[0], a[1]))
                    if (a[2] > 0) != (b[2] > 0): t = a[2] / (a[2] - b[2]); x = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); q.append(x); cut.append((x, a[2] > 0))
                if len(q) > 2: poly(q)
                for k in range(0, len(cut) - 1, 2):                                      # the broken edge of the sheet: 2-3 cm of plaster seen from the side
                    a, b = (cut[k][0], cut[k + 1][0]) if cut[k][1] else (cut[k + 1][0], cut[k][0]); s = len(vs); vs.extend((P3(a[0], y, a[1]), P3(b[0], y, b[1]), P3(b[0], yb, b[1]), P3(a[0], yb, a[1]))); r = (s, s + 1, s + 2, s + 3); fs.append(r[::-1] if front != flip else r)
    return [shade(boxes(name + 'Gach', B, brick), 6, seed), boxes(name + 'Vua', V + P, mortar), mesh(name + 'To', vs, fs, plaster, False)]
