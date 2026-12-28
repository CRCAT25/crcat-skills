"""dien01: the control desk of an old coal power station in the second it trips. Panel in the x-z plane, things stand out toward -y. Metres."""
import os
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(24); R = random.Random(11)
FD = os.path.join(os.environ.get('MTN_PROJECTS', os.path.expanduser('~/ai-video-projects')), 'assets/fonts/BeVietnamPro-%s.ttf')
RX = (math.radians(90), 0, 0)
light('overcast', GREY, rot=60, leak=True, air=False, sun=0, sky=.055, fill=.075, tint=(.75, .88, 1.15), exposure=.35)


class C4(T):
    def put(s, n, key, v):
        sock = n.inputs[key] if not isinstance(key, str) or key in n.inputs else n.inputs[int(key.strip(' i'))]
        T.put(s, n, key, (*v, 1.0) if isinstance(v, tuple) and len(v) == 3 and sock.type == 'RGBA' else v)


def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt, C4(nt)


def hammer(name, hx, hz, color, rub=()):
    """Hammer-finish enamel on steel: 3 mm dimples, chipped rim, grime in the lows, hand-polished spots rub = [(x, z, r)] in the plate's own metres."""
    m, nt, t = nodes(name); co = t('ShaderNodeTexCoord').outputs['Object']; q = t('ShaderNodeSeparateXYZ', None, i0=co); X, Z = q.outputs[0], q.outputs[2]
    nz = lambda s, d=5.0, r=.6: t('ShaderNodeTexNoise', Vector=co, Scale=s, Detail=d, Roughness=r).outputs[0]
    vo = t('ShaderNodeTexVoronoi', dict(feature='SMOOTH_F1'), Vector=t('ShaderNodeVectorMath', dict(operation='ADD'), i0=co, i1=t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=t('ShaderNodeTexNoise', Vector=co, Scale=160.0).outputs[1], Scale=.0016)), Scale=400.0).outputs[0]
    big, mid, fine = nz(9.0), nz(42.0, 7.0, .68), nz(420.0, 3.0)
    ex = t.math('SUBTRACT', hx, t.math('ABSOLUTE', X)); ez = t.math('SUBTRACT', hz, t.math('ABSOLUTE', Z)); ed = t.math('MINIMUM', ex, ez)
    chip = t.ramp(t.math('SUBTRACT', t.math('MULTIPLY', t.math('SUBTRACT', mid, .42), .022), ed), .0, .0008)
    pol = 0.0
    for x, z, r in rub:
        d = t.math('SQRT', t.math('ADD', t.math('POWER', t.math('SUBTRACT', X, x), 2.0), t.math('POWER', t.math('SUBTRACT', Z, z), 2.0)))
        pol = t.math('MAXIMUM', pol, t.math('MULTIPLY', t.ramp(d, r * .55, r * 1.5, 1.0, 0.0), t.ramp(mid, .35, .7)))
    c = t.mix(t.ramp(vo, .0, .55), tuple(v * 1.22 for v in color), tuple(v * .70 for v in color)); c = t.mix(t.ramp(big, .3, .75, 0, .55), c, tuple(v * .62 for v in color))
    c = t.mix(t.math('MULTIPLY', t.ramp(mid, .52, .72), .45), c, (.115, .095, .068)); c = t.mix(t.math('MULTIPLY', pol, .5), c, tuple(v * 1.35 for v in color))
    c = t.mix(chip, c, t.mix(t.ramp(fine, .4, .65), (.16, .15, .14), (.085, .045, .024)))
    sc = t.ramp(t('ShaderNodeTexNoise', Vector=t('ShaderNodeVectorMath', dict(operation='MULTIPLY'), i0=co, i1=(900.0, 1.0, 26.0)), Scale=1.0, Detail=2.0).outputs[0], .70, .74); c = t.mix(t.math('MULTIPLY', sc, .30), c, (.34, .37, .34))
    ro = t.math('ADD', t.math('ADD', .30, t.math('MULTIPLY', big, .26)), t.math('SUBTRACT', t.math('MULTIPLY', t.ramp(mid, .5, .72), .22), t.math('MULTIPLY', pol, .16)))
    h = t.math('SUBTRACT', t.math('MULTIPLY', vo, 1.0), t.math('MULTIPLY', chip, .8))
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=ro, Metallic=t.math('MULTIPLY', chip, .75), Normal=t('ShaderNodeBump', Strength=.42, Distance=.0008, Height=h)); b.inputs['Specular IOR Level'].default_value = .5
    nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


def enamel(name, color, rough=.35, dirt=.4, speck=.0, metal=0.0, rim=None):
    """Painted sheet or bakelite, metres in object space; rim = radius where dirt has crept in under a bezel."""
    m, nt, t = nodes(name); co = t('ShaderNodeTexCoord').outputs['Object']; nz = lambda s, d=6.0, r=.65: t('ShaderNodeTexNoise', Vector=co, Scale=s, Detail=d, Roughness=r).outputs[0]
    a, b_, f = nz(26.0), nz(120.0), nz(900.0, 2.0); c = t.mix(t.math('MULTIPLY', t.ramp(a, .35, .75), dirt), color, tuple(v * q for v, q in zip(color, (.62, .52, .36))))
    c = t.mix(t.math('MULTIPLY', t.ramp(f, .66, .72), speck), c, (.10, .07, .04))
    if rim: q = t('ShaderNodeSeparateXYZ', None, i0=co); d = t.math('SQRT', t.math('ADD', t.math('POWER', q.outputs[0], 2.0), t.math('POWER', q.outputs[1], 2.0))); c = t.mix(t.math('MULTIPLY', t.ramp(t.math('ADD', d, t.math('MULTIPLY', t.math('SUBTRACT', b_, .5), .010)), rim * .80, rim * 1.03), .75), c, (.20, .13, .06))
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Metallic=metal, Roughness=t.math('ADD', rough - .12, t.math('MULTIPLY', b_, .26)), Normal=t('ShaderNodeBump', Strength=.12, Distance=.0004, Height=b_)); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); return m


def pane(name, dust=.05, tint=(1, 1, 1)):
    """Old window glass: see through, mirror by Fresnel, wiped dust and finger marks that catch the light."""
    m, nt, t = nodes(name); co = t('ShaderNodeTexCoord').outputs['Object']; n = t('ShaderNodeTexNoise', Vector=co, Scale=34.0, Detail=6.0, Roughness=.7).outputs[0]; w = t('ShaderNodeTexNoise', Vector=t('ShaderNodeVectorMath', dict(operation='MULTIPLY'), i0=co, i1=(60.0, 420.0, 60.0)), Scale=1.0, Detail=3.0).outputs[0]
    fr = t('ShaderNodeFresnel', IOR=1.52).outputs[0]; g = t('ShaderNodeBsdfGlossy', Roughness=t.math('ADD', .012, t.math('MULTIPLY', t.ramp(n, .5, .75), .09)))
    a = t('ShaderNodeMixShader', None, i0=t.math('MULTIPLY', fr, 1.0), i1=t('ShaderNodeBsdfTransparent', Color=tint), i2=g); d = t('ShaderNodeBsdfDiffuse', Color=(.62, .58, .50))
    x = t('ShaderNodeMixShader', None, i0=t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(n, .42, .75), t.ramp(w, .35, .7)), dust), i1=a, i2=d); nt.links.new(x.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); S(m, 'surface_render_method', 'BLENDED'); S(m, 'use_transparent_shadow', True); return m


def text(s, x, y, z, size, mat, wt='Medium', sx=1.0, out=.00012, space=1.0, par=None):
    cu = bpy.data.curves.new('Chu_' + s, 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(FD % wt, check_existing=True); cu.size = size; cu.extrude = out; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = space; cu.space_line = .92; cu.resolution_u = 6
    o = put(cu, 'Chu_' + s); cu.materials.append(mat); o.location = (x, y, z); o.rotation_euler = RX; o.scale = (sx, 1, 1); return o


green = (.105, .150, .125)
bake_ = enamel('Bakelit', (.018, .016, .015), .30, .5); black = enamel('SonDen', (.022, .022, .021), .38, .5); ink = plain('Muc', (.016, .015, .014), .55, smudge=.1); red = plain('Do', (.42, .035, .02), .5, smudge=.1); white = enamel('Trang', (.72, .69, .60), .5, .5)
steel = enamel('Thep', (.50, .49, .46), .30, .55, metal=1.0); chrome = enamel('Crom', (.66, .65, .62), .20, .6, metal=1.0); dark = plain('Toi', (.004, .004, .004), .8); glass = pane('Kinh', .10)

# ── the sheet-metal desk: two plates with a seam ──
A = (.62, .21); box('TamTren', (1.24, .012, .42), (0, .006, .2975), hammer('SonBuaA', .62, .21, green, [(-.104, -.1875, .05)]), .0016)
box('TamDuoi', (1.24, .012, .42), (0, .006, -.1245), hammer('SonBuaB', .62, .21, green, [(-.176, .022, .040), (.176, .022, .045), (.1, .06, .05)]), .0016); box('Lung', (1.3, .01, 1.0), (0, .022, 0), dark)


def screw(x, z, r=.0042, y=0.0, a=None):
    a = R.uniform(0, 180) if a is None else a; o = lathe('Vit', [(r, 0), (r, r * .25), (r * .82, r * .52), (r * .45, r * .66), (0, r * .70)], steel, 28, (x, y, z)); o.rotation_euler = RX
    box('Ranh', (r * 1.72, r * .5, r * .26), (x, y - r * .62, z), dark, 0, (0, a, 0))


for x in (-.232, -.060, .066, .232): screw(x, .0785 if abs(x) > .1 else .0785, .0036)
for x in (-.30, .30): screw(x, .134, .0036)


def ring(name, prof, mat, x, z, seg=128, y=0.0): o = lathe(name, prof, mat, seg, (x, y, z)); o.rotation_euler = RX; return o


def gauge(x, z, r, top, step, minor, label, unit, square=False, redfrom=None, ls=.0072, a0=-120, a1=120, face=(.66, .61, .47)):
    """Round panel meter, face radius r: bezel, cream dial, print, glass. Gives back the needle and value -> degrees."""
    F_, G_ = .0050, .0150                                                # height of the dial and of the glass over the panel
    if square:
        w = r * 2.46; n = 4; o = bpy.data.objects.new('x', None); k = r * 1.02; P_ = []; N = 96
        for lv, (s, h) in enumerate([(w / 2, 0), (w / 2, .0125), (w / 2 - .0022, .0150), (None, .0150), (None, .0135), ('in', .0040)]):
            for i in range(N):
                an = 2 * math.pi * (i + .5) / N; c, s_ = math.cos(an), math.sin(an)
                if isinstance(s, float): e = 9.0; q = s / (abs(c) ** e + abs(s_) ** e) ** (1 / e)
                else: q = k + .0012 if lv == 3 else k
                P_.append((q * c, q * s_, h))
        fs = [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(5) for i in range(N)]
        o = mesh('Vanh', P_, fs, bake_, True); o.location = (x, 0, z); o.rotation_euler = RX; o.modifiers.new('g', 'EDGE_SPLIT').split_angle = math.radians(38)
        for sx in (-1, 1):
            for sz in (-1, 1): screw(x + sx * w * .425, z + sz * w * .425, .0026, -.0150)
    else:
        ring('Vanh', [(r * 1.25, 0), (r * 1.25, .0035), (r * 1.235, .0050), (r * 1.13, .0056), (r * 1.115, .0070), (r * 1.10, .0165), (r * 1.085, .0190), (r * 1.055, .0196), (r * 1.025, .0186), (r * 1.012, .0165), (r * 1.01, .0040)], black, x, z)
        ring('Nep', [(r * 1.052, .0192), (r * 1.050, .0204), (r * 1.036, .0208), (r * 1.022, .0200), (r * 1.016, .0180)], chrome, x, z)
        for an in (45, 135, 225, 315): q = math.radians(an); screw(x + r * 1.185 * math.cos(q), z + r * 1.185 * math.sin(q), .0030, -.0054)
    fc = ring('Mat', [(0, F_), (r * .5, F_), (r * 1.02, F_)], enamel('MatSo', face, .55, .22, .5, rim=r), x, z)
    deg = lambda v: a0 + (a1 - a0) * v / top; V, Fc, Vr, Fr = [], [], [], []; y = -F_ - .00012

    def bar(v0, r0, r1, w, VV, FF):
        an = math.radians(deg(v0)); d = (math.sin(an), math.cos(an)); n_ = (d[1], -d[0]); i = len(VV)
        for q, s in ((r0, -1), (r0, 1), (r1, 1), (r1, -1)): VV.append((x + d[0] * q + n_[0] * s * w / 2, y, z + d[1] * q + n_[1] * s * w / 2))
        FF.append((i, i + 1, i + 2, i + 3))

    def arc(v0, v1, r0, r1, VV, FF, n=90):
        for j in range(n):
            i = len(VV)
            for v, q in ((v0 + (v1 - v0) * j / n, r0), (v0 + (v1 - v0) * (j + 1) / n, r0), (v0 + (v1 - v0) * (j + 1) / n, r1), (v0 + (v1 - v0) * j / n, r1)): an = math.radians(deg(v)); VV.append((x + math.sin(an) * q, y, z + math.cos(an) * q))
            FF.append((i, i + 1, i + 2, i + 3))
    k = r / .066
    for i in range(int(round(top / minor)) + 1):
        v = i * minor; mj = abs(v / step - round(v / step)) < 1e-6; md = abs(v / (step / 2) - round(v / (step / 2))) < 1e-6
        bar(v, r * (.80 if mj else .845 if md else .865), r * .925, (.0013 if mj else .0008 if md else .00045) * k ** .5, V, Fc)
    arc(0, top, r * .925, r * .938, V, Fc)
    if redfrom: arc(redfrom, top, r * .945, r * .985, Vr, Fr, 24); mesh('VachDo', Vr, Fr, red)
    mesh('Vach', V, Fc, ink)
    for i in range(int(round(top / step)) + 1): v = i * step; an = math.radians(deg(v)); text('%d' % v, x + math.sin(an) * r * .665, y, z + math.cos(an) * r * .665, ls * 1.28, ink, 'SemiBold', .92)
    text(label, x, y, z - r * .36, ls * 1.02, ink, 'SemiBold', .90); text(unit, x, y, z + r * .33, ls * 1.25, ink, 'Medium', .95); text('Cấp 1,5     ~     50 Hz' if not square else 'Cấp 2,5', x, y, z - r * .56, ls * .42, ink, 'Medium', .95)
    # needle: a lance with a tail, turning about y; it floats 4 mm over the print and drops a shadow on it
    L = r * .885; w = .0010 * k ** .6; nd = mesh('Kim', [(-w * .8, 0, -r * .24), (w * .8, 0, -r * .24), (w * 1.25, 0, 0), (w * 1.0, 0, L * .62), (w * 2.1, 0, L * .70), (w * .30, 0, L), (-w * .30, 0, L), (-w * 2.1, 0, L * .70), (-w * 1.0, 0, L * .62), (-w * 1.25, 0, 0)], [tuple(range(10))[::-1]], ink); so = nd.modifiers.new('d', 'SOLIDIFY'); so.thickness = .0005; nd.location = (x, -F_ - .0045, z)
    hub = ring('Truc', [(r * .135, 0), (r * .135, .0040), (r * .12, .0056), (r * .06, .0064), (0, .0066)], bake_, x, z, 48, -F_); screw(x, z, r * .045, -F_ - .0064)
    N = 10; gl = ring('Kinh', [(r * 1.012 * math.sin(i / N * .30) / math.sin(.30), G_ + .0012 * k + r * .16 * (math.cos(i / N * .30) - math.cos(.30)) / (1 - math.cos(.30)) * .30) for i in range(N + 1)], glass, x, z); gl.visible_shadow = False
    return nd, deg


def plate(s, x, z, w, h, size):
    """Engraved label: black laminate, the letters cut down to the white core."""
    box('Bien', (w, .0020, h), (x, -.0010, z), black, .0004); box('VienBien', (w - .0030, .0001, h - .0030), (x, -.00205, z), white); box('LongBien', (w - .0038, .0002, h - .0038), (x, -.0021, z), black); text(s, x, -.00225, z, size, white, 'SemiBold', .92, space=1.06)
    for q in (-1, 1): screw(x + q * (w / 2 - .0052), z, .0016, -.0021)


GZ = -.008; big, dg = gauge(0, GZ, .0665, 120, 20, 2, 'CÔNG SUẤT', 'MW', redfrom=110)
coal, dc = gauge(-.176, .022, .0385, 80, 20, 4, 'THAN CẤP', 't/h', True, ls=.0062); hot, dh = gauge(.176, .022, .0385, 160, 40, 8, 'ÁP LỰC HƠI', 'kgf/cm²', True, redfrom=140, ls=.0062)
plate('THAN CẤP', -.176, -.0405, .062, .0145, .0074); plate('ÁP LỰC HƠI', .176, -.0405, .070, .0145, .0074); plate('TỔ MÁY 1', .158, .1075, .098, .0245, .0135)


def power(t):
    if t < .35: return 104 + .55 * math.sin(t * 61) + .4 * math.sin(t * 97 + 1) - 1.2 * (t / .35) ** 3
    if t < 1.12: u = (t - .35) / .77; return 102.8 * (1 - u ** 1.55 * (1.32 - .32 * u))
    u = t - 1.12; return 4.6 * math.exp(-u * 9.5) * abs(math.sin(u * 17.5))


def turn(nd, f, deg):
    for i in range(round(SEC * FPS) + 3): t = i / FPS; nd.rotation_euler = (0, math.radians(deg(f(t))), 0); nd.keyframe_insert('rotation_euler', frame=1 + i)


turn(big, power, dg); turn(coal, lambda t: .5 + .12 * math.sin(t * 40) * (t < 1.4), dc); turn(hot, lambda t: 103 - 12 * ss(t, .4, 1.9) + .35 * math.sin(t * 47), dh)

# ── alarm windows ──
soot, nt, t = nodes('MucDen'); q = t('ShaderNodeBsdfPrincipled', Base_Color=(.006, .005, .004), Roughness=.9); q.inputs['Specular IOR Level'].default_value = .05; nt.links.new(q.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface'])
AL = [('MỨC THAN\nTHẤP', -.104), ('QUẠT KHÓI\nNGỪNG', -.190), ('NƯỚC CẤP\nTHẤP', -.018)]; BL = [(0, 1), (.30, 1), (.38, .05), (.50, .05), (.55, 1), (.88, 1), (.96, .05), (1.08, .05), (1.13, 1), (1.36, 1), (1.42, .05), (1.52, .05), (1.57, 1), (2.2, 1)]
for s, x in AL:
    z = .1085; on = x == -.104; w, h = .080, .041; V = [(sx * w / 2 * a_, -b_, sz * h / 2 * c_) for a_, b_, c_ in ((1, 0, 1), (1, .0100, 1), (.965, .0125, .94), (.86, .0125, .76), (.845, .0085, .73)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = mesh('Khung', V, [(j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i) for j in range(4) for i in range(4)], black); o.location = (x, 0, z); bev(o, .0006, 2)
    m, nt, t = nodes('OBao' + s[:3]); q = t('ShaderNodeSeparateXYZ', None, i0=t('ShaderNodeTexCoord').outputs['Object']); gx = lambda c: t.math('EXPONENT', t.math('MULTIPLY', t.math('ADD', t.math('POWER', t.math('DIVIDE', t.math('SUBTRACT', q.outputs[0], c), .017), 2.0), t.math('POWER', t.math('DIVIDE', q.outputs[2], .014), 2.0)), -1.0))
    glow = t.math('ADD', .22, t.math('ADD', gx(-.016), gx(.016))); n = t('ShaderNodeTexNoise', Vector=t('ShaderNodeTexCoord').outputs['Object'], Scale=60.0, Detail=5.0).outputs[0]; bc = (.30, .13, .025) if on else (.33, .31, .25)
    b = t('ShaderNodeBsdfPrincipled', Base_Color=t.mix(t.ramp(n, .4, .75, 0, .5), bc, tuple(v * .5 for v in bc)), Roughness=.32); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface'])
    if on:
        t.put(b, 'Emission Color', t.mix(t.ramp(glow, .3, 1.2), (1.0, .20, .008), (1.0, .36, .03))); k_ = t('ShaderNodeValue'); t.put(b, 'Emission Strength', t.math('MULTIPLY', glow, k_.outputs[0]))
        for q_, v in BL: k_.outputs[0].default_value = v * 1.25; k_.outputs[0].keyframe_insert('default_value', frame=1 + q_ * FPS)
        l = lamp('area', (x, -.016, z), (x, -1, z), 1, 2000, .066, .028, color=(1, .36, .04)); knob(l.data, 'energy', [(q_, v * .030) for q_, v in BL]); l2 = lamp('point', (x, -.045, z), None, 1, 2000, .02, spec=.0, color=(1, .36, .04)); knob(l2.data, 'energy', [(q_, v * .020) for q_, v in BL])
    mi = box('Mica', (w * .85, .0015, h * .75), (x, -.0080, z), m); tx = text(s, x, -.0089, z, .0098, soot, 'SemiBold', .92)
    if on: [link_light(q, [mi, tx]) for q in (l, l2)]

# ── indicator lamps: two rows of glass caps ──
CL = dict(g=((.010, .070, .024), (.006, .42, .05)), w=((.30, .28, .23), (.80, .46, .17)), r=((.16, .010, .008), (1.0, .04, .015)), y=((.26, .11, .012), (1.0, .34, .02))); MT = {}
for c, (base, em) in CL.items():
    m, nt, t = nodes('Den_' + c); lw = t('ShaderNodeLayerWeight', Blend=.35).outputs['Facing']; oi = t('ShaderNodeObjectInfo').outputs['Color']; q = t('ShaderNodeSeparateColor', None, i0=oi).outputs[0]
    b = t('ShaderNodeBsdfPrincipled', Base_Color=base, Roughness=.06, Coat_Weight=.6); t.put(b, 'Emission Color', t.mix(t.ramp(lw, .0, .55), tuple(min(1, v * 1.25 + .05) for v in em), em)); t.put(b, 'Emission Strength', t.math('MULTIPLY', q, t.ramp(lw, .0, .26, .50, .055))); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); MT[c] = m


def jewel(x, z, mat, a, n=9):
    """Cut-glass cap of an old pilot lamp: flat facets, every ring turned by half a step."""
    V, F = [], []
    for j, (r, h) in enumerate(((.0066, .0040), (.0067, .0074), (.0058, .0099), (.0036, .0118))):
        for i in range(n): an = 2 * math.pi * (i + (j % 2) * .5) / n; V.append((r * math.cos(an), r * math.sin(an), h))
    for j in range(3):
        for i in range(n): a0, a1, b0, b1 = j * n + i, j * n + (i + 1) % n, (j + 1) * n + i, (j + 1) * n + (i + 1) % n; F += [(a0, a1, b0), (a1, b1, b0)] if j % 2 == 0 else [(a0, a1, b1), (a0, b1, b0)]
    F.append(tuple(range(3 * n, 4 * n))); o = mesh('Den', V, F, mat); o.location = (x, 0, z); o.rotation_euler = RX; o.rotation_euler.rotate_axis('Z', math.radians(a)); bev(o, .00022, 2); return o


ROW = [('gggwgrgg', -.1005, .0), ('wgywggwg', -.1265, .035)]; OFF = {(0, 5), (1, 2), (1, 6)}
for j, (cs, z, dl) in enumerate(ROW):
    for i, c in enumerate(cs):
        x = -.1085 + i * .031; ring('VongDen', [(.0106, 0), (.0106, .0022), (.0098, .0032), (.0086, .0036), (.0080, .0060), (.0072, .0066), (.0066, .0058), (.0066, .0020)], chrome, x, z, 48); o = jewel(x, z, MT[c], R.uniform(0, 40))
        t0 = .75 + dl + i * .090 + R.uniform(-.018, .018); on = (j, i) not in OFF
        for q, v in ((0, 1), (t0, 1), (t0 + .035, .45), (t0 + .11, 0)): o.color = (v * on, 0, 0, 1); o.keyframe_insert('color', frame=1 + q * FPS)


def rotary(x, z, a, L_, R_):
    ring('De', [(.0215, 0), (.0215, .0016), (.0206, .0024), (.012, .0026)], black, x, z, 72); mk = [bpy.context.scene]
    for an in (-45, 0, 45): q = math.radians(an); box('Vach', (.0009, .0002, .0042), (x + math.sin(q) * .0185, -.0025, z + math.cos(q) * .0185), white, 0, (0, an, 0))
    text(L_, x - .0265, -.0002, z + .0172, .0058, white, 'Medium', .92); text(R_, x + .0265, -.0002, z + .0172, .0058, white, 'Medium', .92)
    ring('Nui', [(.0150, .0026), (.0152, .0060), (.0140, .0086), (.0118, .0096), (0, .0100)], bake_, x, z, 72)
    V = []; n = 40
    for h, s in ((.0085, 1.0), (.0195, .90), (.0215, .84), (.0222, .70)):
        for i in range(n): an = 2 * math.pi * i / n; c, s_ = math.cos(an), math.sin(an); w = .0043 * s; l = .0165 * s; V.append((w * (abs(s_) ** .55) * math.copysign(1, s_), l * (abs(c) ** .75) * math.copysign(1, c), h))
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(3 * n, 4 * n))]; o = mesh('Tay', V, [q[::-1] for q in f], bake_, True); o.location = (x, 0, z); o.rotation_euler = (RX[0], math.radians(a), 0); o.rotation_mode = 'XYZ'
    m = box('VachTay', (.0011, .0004, .0075), (0, 0, 0), white); m.parent = o; m.rotation_euler = (math.radians(90), 0, 0); m.location = (0, .0105, .0222)


rotary(-.181, -.0960, -45, 'CẮT', 'ĐÓNG'); rotary(.181, -.0960, 45, 'TAY', 'TỰ ĐỘNG')

# ── light: a tube on the ceiling, a window with dusk in it on the left ──
KT, KW, KD = 13.0, 4.8, 3.3
tube_ = lamp('area', (.22, -.80, .98), (0, 0, 0), KT, 4300, 1.1, .16); FL = [(-.1, 1), (1.44, 1), (1.46, .04), (1.50, .04), (1.52, .75), (1.55, .75), (1.57, .03), (1.63, .03), (1.645, .34), (1.665, .34), (1.69, 0), (2.2, 0)]
knob(tube_.data, 'energy', [(q, KT * v) for q, v in FL]); wall_ = lamp('area', (.5, -1.9, .5), (0, 0, 0), KW, 4000, 1.6, 1.2, spec=.15); knob(wall_.data, 'energy', [(q, KW * v) for q, v in FL])
for i in (0, 1):
    for j in (0, 1): lamp('area', (-.98 + i * .30, -.95 - i * .20, .16 + j * .40), (0, 0, 0), KD, 14000, .30, .34, color=(.30, .52, 1.0), spec=.42)
for o in bpy.data.objects:
    if o.type == 'FONT': o.visible_shadow = False
c, tg, fo = shot('push', 70, 3.8, (.330, -.955, .050), (-.002, 0, .003), .030, SEC, (0, -.006, GZ), ease=.05)
if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')
done(OUT, 1024, 512)
