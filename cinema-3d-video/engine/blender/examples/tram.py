# loa01: the ward loudspeaker that says nothing · bom01: Yen So pumping station, twenty pumps at rest · bom02: a cooling pump running down
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32); R = random.Random(5); PA = __file__.rsplit('/', 2)[0] + '/assets/paint/'


def at(o, M):
    """Place a part built at the origin."""
    o.matrix_world = M; return o


if SHOT == 'loa01':
    light('day', GREY, rot=0, elev=38, azim=-55, sun=2.1, k=5900, sky=.95, fill=.8, fog=0, air=False, exposure=.05, soft=2.0)
    GR = pbr('painted_concrete_02', .7, (.60, .62, .58), bump=.12, rough=(-.2, .8), grime=.55, streaks=.7); DK = plain('Loa', (.05, .05, .052), .5, smudge=.5); ST_ = pbr('rusty_metal_04', .4, metal=.7)
    bell = [(.052 + .20 * (i / 15) ** 2.3, .03 + .34 * i / 15) for i in range(16)]
    def horn(M, s=1.0):
        M = M @ Matrix.Scale(s, 4)
        at(lathe('Loa', bell + [(.262, .372), (.266, .378), (.262, .384), (.250, .378)] + [(r - .006, z) for r, z in bell[::-1]], GR, 72), M); at(lathe('LoaTrong', [(0, .325), (.035, .322), (.066, .305), (.078, .28), (.070, .24), (.052, .16), (.044, .05), (0, .05)], GR, 48), M)
        at(lathe('CuLoa', [(0, -.20), (.050, -.198), (.066, -.18), (.070, -.15), (.070, -.02), (.058, .0), (.056, .035), (0, .035)], DK, 40), M); at(lathe('Dai', [(.072, -.10), (.076, -.10), (.076, -.07), (.072, -.07)], ST_, 40), M)
        for sx in (-1, 1): at(box('Gong', (.006, .028, .26), (sx * .082, 0, -.02), ST_, .002), M @ Matrix.Rotation(sx * .0, 4, 'Y') @ Matrix.Translation((sx * .082, 0, -.02)))
        at(box('Gong', (.17, .028, .006), (0, 0, -.15), ST_, .002), M @ Matrix.Translation((0, 0, -.152)))
    W = pole((0, 0, 0), 8.6); Z = 6.35
    box('Xa', (1.25, .07, .07), (0, -.16, Z - .28), ST_, .004); box('Xa', (.07, 1.1, .07), (.0, -.05, Z + .30), ST_, .004)
    for (x, y, z), az, el, s in (((-.46, -.26, Z - .02), 212, -8, 1.0), ((.46, -.26, Z - .02), 140, -8, 1.0), ((.02, -.42, Z + .56), 176, -5, .92), ((.05, .42, Z + .56), 20, -5, .92)):
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); horn(Matrix.Translation((x, y, z)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), s)
        tubes('DayLoa', [([Vector((x, y, z)) - d * .2, Vector((x, y, z)) - d * .30 + Vector((0, 0, -.12)), Vector((x * .5, y * .4, z - .34)), Vector((0, -.12, z - .55))], None)], .006, DK, 8)
    model('power_box_01', (0, -.20, 4.75), 0, 1.0)
    far = [Vector((x, y, z)) for x, y, z in ((-15, 5, 7.9), (15, 4, 8.1))]; wires([(w, far[0] + Vector((0, i * .22, .1 * (i % 2)))) for i, w in enumerate(W)] + [(w, far[1] + Vector((0, i * .22, .1 * (i % 2)))) for i, w in enumerate(W)], sag=.5); wires([((0, -.1, 5.6 + .08 * i), (s * 13, 6, 6.4 + .16 * i)) for i in range(5) for s in (-1, 1)], r=.012, sag=.7, seed=6)
    for i, (x, y, fl) in enumerate(((-9.2, 15, 3), (-4.7, 15.6, 4), (-.2, 15, 3), (4.3, 15.3, 4), (8.8, 15, 3))):
        before = set(bpy.data.objects); tube_house(.16, 4.4, 7, fl, ((1.0, .88, .62), (.82, .92, .86), (1, .95, .85), (.96, .80, .66), (.80, .88, .95))[i], seed=21 + i, number=False)
        for o in [o for o in bpy.data.objects if o not in before and not o.parent]: o.location.x += x; o.location.y += y
    model('island_tree_02', (-5.6, 9.5, -.4), 40, 1.0); model('island_tree_02', (6.4, 10.5, -.8), 200, 1.1)
    LF = [plain('LaKho%d' % i, c, .7, sss=.1) for i, c in enumerate(((.30, .16, .045), (.20, .10, .035), (.38, .25, .06)))]
    for i in range(16):
        o = mesh('La', [((u - .5) * .10, (v - .5) * .05 * math.sin(math.pi * min(.98, max(.04, u))) ** .7 * 1.6, .012 * math.sin(u * 3 + i) + .018 * abs(v - .5)) for u in (0, .2, .4, .6, .8, 1) for v in (0, .5, 1)], [(a * 3 + b, a * 3 + 3 + b, a * 3 + 4 + b, a * 3 + 1 + b) for a in range(5) for b in (0, 1)], LF[i % 3], True); x, y, z = R.uniform(-2.6, 1.6), R.uniform(-2.6, 2.4), R.uniform(5.6, 8.6); v = R.uniform(.5, 1.0); ph = R.uniform(0, 6)
        for k in range(9): t = SEC * k / 8; o.location = (x + .75 * t + .18 * math.sin(3 * t + ph), y + .1 * math.sin(2 * t), z - v * t + .06 * math.sin(6 * t + ph)); o.rotation_euler = (ph + 2.6 * t, ph * 2 + 1.9 * t, ph + 1.2 * t); o.keyframe_insert('location', frame=1 + t * FPS); o.keyframe_insert('rotation_euler', frame=1 + t * FPS)
    birds((4, 40, 16), (18, 6, 5), 14, (-3.2, .4, .3), .5, seed=3)
    shot('pull', 85, 2.8, (-1.9, -6.6, 4.55), (.02, 0, Z + .12), 1.0, focus=(-.3, -.3, Z), ease=.10)
elif SHOT == 'bom02':
    # the cooling pump of a power station abroad: the diesel runs dry, the tubes stutter out, the shaft winds down, the needle falls to nothing
    light('overcast', GREY, leak=True, air=False, sun=0, sky=.10, fill=.10, exposure=.35); X90 = Matrix.Rotation(math.pi / 2, 4, 'Y'); T0, T1 = 2.58, 2.76
    WA = pbr('plastered_wall_03', 2.0, (.62, .70, .62), grime=.5, streaks=.5); CL = plain('VoNhom', (.66, .67, .66), .34, .95, smudge=.7, bump=.06, bscale=60); SS = plain('Inox', (.55, .55, .54), .28, 1.0, smudge=.6); BR = plain('Dong', (.55, .36, .14), .35, 1.0, smudge=.7)
    DK = plain('Den', (.02, .021, .023), .45, smudge=.5); RED = plain('Do', (.50, .02, .015), .38, coat=.4, smudge=.5); MO = pbr('painted_concrete_02', .5, (.10, .22, .30), bump=.10, rough=(-.35, .75), grime=.35, coat=.2); YEL = plain('Vang', (.75, .42, .02), .42, coat=.2, smudge=.6); GR = plain('Xam', (.36, .39, .39), .42, coat=.2, smudge=.6)
    flick = lambda E: [(0, E), (T0, E), (T0 + .03, .12 * E), (T0 + .08, .15 * E), (T0 + .10, .80 * E), (T0 + .14, .72 * E), (T1, 0), (SEC + .1, 0)]
    def lay(name, prof, mat, x, y, z, seg=72): return at(lathe(name, prof, mat, seg), Matrix.Translation((x, y, z)) @ X90)
    # the pipe the gauge stands on, clad in aluminium
    lay('Ong', [(.11, 0), (.11, 3.0)], CL, -1.5, 0, 1.25)
    for x in (-.46, -.02 + .20, .62): lay('Dai', [(.1102, 0), (.1130, .0025), (.1130, .0275), (.1102, .03)], CL, x, 0, 1.25)
    boxes('Vit', [((.006, .006, .003), (x + .015, math.sin(a) * -.1135, 1.25 + math.cos(a) * .1135), (math.degrees(a), 0, 0)) for x in (-.46, .18, .62) for a in (-.3, .1, .5, .9)], SS)
    GP = Vector((-.085, 0, 1.522)); lathe('Ren', [(.017, 1.352), (.017, 1.366), (.011, 1.368), (.011, 1.378)], SS, 24, (GP.x, 0, 0)); lathe('DaiOc', [(0, 1.376), (.0165, 1.376), (.0175, 1.379), (.0175, 1.392), (.0165, 1.395), (0, 1.395)], BR, 6, (GP.x, 0, 0)); lathe('CoOng', [(.0085, 1.39), (.0085, 1.44)], SS, 24, (GP.x, 0, 0))
    at(lathe('VanBi', [(0, -.020), (.010, -.020), (.0135, -.012), (.0135, .012), (.010, .020), (0, .020)], BR, 24), Matrix.Translation((GP.x, 0, 1.404)) @ X90); bev(box('TayVan', (.074, .010, .0045), (GP.x + .034, -.017, 1.404), RED), .002, 2)
    # the gauge: 160 mm, steel case, painted dial, a needle on its own spindle
    GM = Matrix.Translation(GP) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(1.25, 4)
    at(lathe('VoDongHo', [(0, -.022), (.064, -.022), (.066, -.018), (.0665, .004), (.069, .005), (.0695, .012), (.066, .0155), (.0615, .0155), (.0600, .010), (.0600, 0)], plain('Crom', (.62, .62, .61), .16, 1.0, smudge=.45), 96), GM)
    n = 72; V = [(0, 0, .001)] + [(.0602 * math.cos(math.tau * i / n), .0602 * math.sin(math.tau * i / n), .001) for i in range(n)]; F = [(0, i + 1, (i + 1) % n + 1) for i in range(n)]
    at(mesh('MatDongHo', V, F, picture(PA + 'dongho.png', .5, wear=.10), uv=[(.5 + V[j][0] / .12, .5 + V[j][1] / .12) for f in F for j in f]), GM)
    nd = put(None, 'KimTruc'); at(nd, GM); W = ((-.0145, .0024), (-.004, .0016), (.0, .0020), (.044, .0007), (.0475, .0001))
    k = mesh('Kim', [(s * w, y, z) for z in (.0045, .0058) for y, w in W for s in (-1, 1)], [(10 + 2 * i, 11 + 2 * i, 13 + 2 * i, 12 + 2 * i) for i in range(4)] + [(2 * i, 2 * i + 2, 10 + 2 * i + 2, 10 + 2 * i) for i in range(4)] + [(2 * i + 1, 11 + 2 * i, 13 + 2 * i, 2 * i + 3) for i in range(4)], plain('KimDen', (.012, .012, .013), .4, smudge=.2)); k.parent = nd
    c_ = lathe('ChotKim', [(.0052, .004), (.0052, .0075), (.0042, .0085), (0, .0085)], SS, 32); c_.parent = nd
    q = at(lathe('KinhDongHo', [(0, .0135), (.0612, .0135)], plain('KinhMat', (.9, .95, .95), .04, alpha=.05, coat=1.0, smudge=.10), 72), GM); q.visible_shadow = False
    def bar(t):
        s = min(1, max(0, (t - T0 - .06) / .62)); b = 12.2 * (1 - s) ** 1.35 if s < 1 else .42 * math.exp(-(t - T0 - .68) * 9) * abs(math.sin((t - T0 - .68) * 22))
        return b + (1 - s) * (.10 * math.sin(math.tau * 13 * t) + .07 * math.sin(math.tau * 7.3 * t + 1))
    base = GM.to_quaternion()
    nd.rotation_mode = 'QUATERNION'
    for f in range(int(SEC * FPS) + 3): nd.rotation_quaternion = base @ Matrix.Rotation(math.radians(135 - 270 * bar(f / FPS) / 16), 4, 'Z').to_quaternion(); nd.keyframe_insert('rotation_quaternion', frame=1 + f)
    # behind it, out of focus: motor, coupling, pump
    PY, PZ = 1.62, 1.36; spin = put(None, 'Truc'); spin.location = (0, PY, PZ)
    def turn(o, x=0, rot=True): o.matrix_basis = Matrix.Translation((x, 0, 0)) @ (X90 if rot else Matrix()); o.parent = spin; return o
    turn(lathe('TrucThep', [(.032, 0), (.032, .75)], SS, 40), .02); half = [(.032, 0), (.055, 0), (.055, .055), (.118, .058), (.130, .064), (.130, .092), (.122, .098), (.032, .098)]
    turn(lathe('Khop', half, GR, 72), .19); o = turn(lathe('Khop', half, GR, 72), .19); o.matrix_basis = Matrix.Translation((.50, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y'); turn(lathe('CaoSu', [(.03, 0), (.112, 0), (.112, .114), (.03, .114)], DK, 48), .288)
    turn(boxes('BuLong', [((.245, .022, .022), (.345, math.cos(a) * .098, math.sin(a) * .098), (math.degrees(a), 0, 0)) for a in [i * math.tau / 8 for i in range(8)]], SS), 0, False); turn(boxes('VachSon', [((.034, .030, .003), (x, 0, .131)) for x in (.268, .422)], plain('Trang', (.85, .85, .80), .5)), 0, False)
    def ang(t): u = min(1, max(0, (t - T0 - .02) / .74)); return math.tau * 22 * (min(t, T0 + .02) + .74 / 2.5 * (1 - (1 - u) ** 2.5))
    for f in range(int(SEC * FPS) + 3): spin.rotation_euler = (ang(f / FPS), 0, 0); spin.keyframe_insert('rotation_euler', frame=1 + f)
    lay('DongCo', [(0, 0), (.055, 0), (.060, .02), (.150, .03), (.235, .06), (.262, .07), (.262, .12), (.245, .125), (.245, .80), (.262, .80), (.262, .86), (.20, .90), (0, .90)], MO, .58, PY, PZ, 72); boxes('CanhMo', [((.62, .055, .009), (1.02, PY + math.cos(a) * .262, PZ + math.sin(a) * .262), (math.degrees(a), 0, 0)) for a in [i * math.tau / 34 for i in range(34)]], MO)
    bev(box('HopDau', (.24, .16, .20), (1.02, PY - .30, PZ + .10), MO), .012, 2); lay('ODo', [(.032, 0), (.075, 0), (.082, .01), (.082, .10), (.12, .11), (.12, .13), (0, .13)], MO, -.02, PY, PZ, 48)
    lay('VoBom', [(0, 0), (.16, 0), (.17, .02), (.17, .05), (.25, .07), (.285, .11), (.29, .16), (.285, .21), (.25, .25), (.15, .27), (0, .28)], MO, -.33, PY, PZ, 72); lay('Hut', [(.105, 0), (.105, 1.6)], MO, -1.95, PY, PZ, 48)
    for x in (-.40, -.62, -.665): lay('Bich', [(.10, 0), (.165, 0), (.165, .035), (.10, .035)], MO, x, PY, PZ, 48)
    lathe('Day', [(.095, 1.58), (.095, 3.4)], MO, 48, (-.20, PY, 0)); bev(box('BeMay', (3.6, .80, .30), (.2, PY, .91), WA), .02, 2); boxes('GoiDo', [((.10, .30, .24), (x, PY, 1.14)) for x in (.03, .72, 1.30)], MO)
    arc = lambda x: [(x, PY + .185 * math.cos(a), PZ + .185 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]]; tubes('LongChan', [(arc(x), None) for x in (.14, .345, .55)] + [([(.14, y, z), (.55, y, z)], None) for _, y, z in arc(0)[::2]], .0045, YEL, 8)
    # panel with the run lamp, an emergency globe, pipes, wall
    bev(box('Tu', (.17, .09, .25), (.375, .62, 1.612), GR), .006, 2); box('NhanTu', (.11, .002, .022), (.375, .574, 1.69), plain('Nhan', (.8, .8, .76), .5)); dm = [(0, .012), (.006, .011), (.0105, .0065), (.0125, 0)]
    for x, c, ks in ((.345, (.05, .95, .22), flick(9.0)), (.405, (1.0, .05, .02), [(0, 0), (T1 + .03, 0), (T1 + .05, 12), (SEC + .1, 12)])):
        m = plain('DenBao', c, .25, emit=1.0, coat=.5); at(lathe('DenBao', dm, m, 32), Matrix.Translation((x, .574, 1.62)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); knob(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', ks); at(lathe('VanhDen', [(.0125, 0), (.0165, 0), (.0165, .004), (.0125, .004)], SS, 32), Matrix.Translation((x, .575, 1.62)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    bev(box('NutDung', (.034, .012, .034), (.375, .572, 1.545), YEL), .003, 2); at(lathe('NutDo', [(0, .026), (.013, .025), (.0155, .020), (.0155, .012), (.009, .010), (.009, 0)], RED, 32), Matrix.Translation((.375, .566, 1.545)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    m = plain('DenDo', (1.0, .06, .02), .3, emit=1.0); lathe('DenKhanCap', [(0, 1.93), (.05, 1.92), (.075, 1.88), (.075, 1.80), (.06, 1.79)], m, 32, (.22, 2.75, 0)); knob(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(0, .02), (T1 + .03, .02), (T1 + .07, 26), (SEC + .1, 26)]); box('DeDen', (.14, .08, .05), (.22, 2.80, 1.765), DK); l = lamp('POINT', (.22, 2.60, 1.86), energy=0, color=(1, .10, .03), size=.05, volume=.4); knob(l.data, 'energy', [(0, 0), (T1 + .03, 0), (T1 + .07, 16), (SEC + .1, 16)]); l = lamp('POINT', (-.55, -.4, 2.3), energy=0, color=(1, .12, .04), size=.06, volume=.2); knob(l.data, 'energy', [(0, 0), (T1 + .03, 0), (T1 + .07, 1.6), (SEC + .1, 1.6)])
    tube('OngTruoc', [(-.322, .26, 0), (-.322, .26, 3.4)], .046, CL); tubes('OngSau', [([(-3, 3.7, z), (3.2, 3.7, z)], None) for z in (1.62, 1.82)], .055, GR, 20); tubes('OngSau', [([(1.45, 3.3, 0), (1.45, 3.3, 3.4)], None), ([(-1.2, 3.4, 0), (-1.2, 3.4, 3.4)], None)], .075, MO, 24)
    box('Tuong', (9, .2, 4), (0, 4.6, 1.8), WA); box('TuongChan', (9, .22, 1.35), (0, 4.59, .5), pbr('painted_concrete_02', 1.6, (.16, .30, .28), bump=.12, rough=(-.3, .8), grime=.4, coat=.2)); box('San', (9, 9, .1), (0, 1, -.05), WA); box('Tran', (9, 9, .1), (0, 1, 3.5), WA)
    m = plain('OngDen', (.92, .98, 1.0), .4, emit=1.0); at(lathe('OngDen', [(0, 0), (.013, 0), (.013, .95), (0, .95)], m, 20), Matrix.Translation((-.06, 4.40, 2.05)) @ X90); knob(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', flick(22)); box('MangDen', (1.06, .05, .05), (.415, 4.46, 2.05), plain('Mang', (.8, .8, .78), .4))
    for loc, look, E, sx, sy in (((.25, -.35, 2.7), (.0, .1, 1.3), 34, 1.2, .22), ((.45, 1.25, 2.9), (.3, 1.7, 1.3), 42, 1.2, .22), ((.2, 3.3, 2.9), (.2, 4.4, 1.4), 46, 1.2, .22), ((-1.1, -1.0, 2.5), (-.1, 0, 1.45), 9, .8, .2)):
        l = lamp('AREA', loc, look, E, 5200, sx, sy, volume=.1); knob(l.data, 'energy', flick(E))
    lamp('AREA', (-1.3, -1.3, 1.9), (-.08, 0, 1.5), 1.1, 7600, .7, .7, volume=0); lamp('AREA', (2.6, .6, 2.4), (.4, 1.6, 1.3), 1.6, 7600, .7, .7, volume=0)
    motes((0, .7, 1.6), (1.6, 2.4, 1.2), 260, (.0004, .0013), drift=.03)
    shot('push', 60, 5.6, (.03, -.95, 1.512), (.03, 0, 1.480), .10, focus=(GP.x, -.012, GP.z))
else:
    light('day', SUNNY, rot=0, elev=20, azim=-78, sun=8.0, k=4700, sky=.35, fill=.05, fog=.018, falloff=30, g=.60, leak=True, exposure=.35, soft=.6)
    N, DY, X0, XW, H, LY = 20, 3.6, 2.3, 6.6, 8.4, 76.0
    BLU = pbr('painted_concrete_02', .9, (.055, .17, .36), bump=.12, rough=(-.35, .75), grime=.40, streaks=.55, coat=.25); YEL = plain('Vang', (.72, .40, .02), .42, coat=.2, smudge=.6); RED = plain('Do', (.42, .02, .015), .4, coat=.3, smudge=.5); DK = plain('Den', (.03, .032, .035), .5, .4, smudge=.6); SS = plain('ThepBu', (.35, .35, .34), .35, .9, smudge=.6)
    FL = pbr('painted_concrete_02', 2.8, (.30, .42, .36), bump=.35, rough=(-.30, .8), grime=.45, wet=.35, puddle=.42); WA = pbr('white_plaster_02', 2.6, (.86, .88, .82), bump=.4, grime=.5, streaks=.6, moss=.12); CO = pbr('painted_concrete_02', 2.0, (.62, .63, .60), bump=.5, grime=.45, streaks=.5)
    box('San', (14, LY + 16, .3), (1, LY / 2 - 6, -.15), FL)
    for x in (.75, .87): box('VachVang', (.05, LY + 10, .004), (x, LY / 2 - 5, .002), YEL)
    # window wall on the left, plain wall on the right
    XL = -4.6; box('ChanTuong', (.35, LY + 14, 2.5), (XL - .2, LY / 2 - 5, 1.25), WA); box('DauTuong', (.35, LY + 14, H - 5.7), (XL - .2, LY / 2 - 5, (H + 5.7) / 2), WA); box('TuongPhai', (.35, LY + 14, H), (XW + .2, LY / 2 - 5, H / 2), WA); box('Tran', (13, LY + 14, .3), (1, LY / 2 - 5, H + .15), CO); box('Cuoi', (13, .3, H), (1, LY + 2, H / 2), WA)
    GL = plain('KinhBui', (.75, .80, .78), .35, alpha=.16); fr = []
    for i in range(-2, 23):
        y = i * DY - 1.8; box('Tru', (.55, .75, H), (XL + .05, y, H / 2), WA, .02); box('Tru', (.45, .6, H), (XW - .1, y, H / 2), WA, .02); box('Dam', (XW - XL, .4, .75), ((XW + XL) / 2, y, H - .38), CO, .02)
        for k in range(5): fr.append(((.05, .05, 3.2), (XL - .15, y + .4 + k * .70, 4.1)))
        for z in (2.52, 3.55, 4.6, 5.68): fr.append(((.05, 2.85, .05), (XL - .15, y + 1.8, z)))
    boxes('KhungCua', fr, DK); q = box('Kinh', (.008, LY + 10, 3.2), (XL - .15, LY / 2 - 5, 4.1), GL); q.visible_shadow = False
    # one pump, then nineteen copies
    before = set(bpy.data.objects)
    bev(box('Be', (2.0, 2.0, .34), (X0, 0, .17), CO), .02, 2); boxes('VienBe', [((2.03, .10, .05), (X0, s * .98, .345)) for s in (-1, 1)] + [((.10, 2.03, .05), (X0 + s * .98, 0, .345)) for s in (-1, 1)], YEL)
    lathe('VoBom', [(0, .34), (.86, .34), (.86, .42), (.70, .45), (.74, .62), (.74, 1.02), (.66, 1.14), (.60, 1.18), (.80, 1.20), (.80, 1.27), (.46, 1.28), (.42, 1.34), (.42, 1.60), (.50, 1.66), (.76, 1.67), (.76, 1.74), (.58, 1.75), (.56, 1.80), (.56, 3.02), (.60, 3.04), (.70, 3.05), (.70, 3.16), (.66, 3.30), (.52, 3.40), (.20, 3.45), (0, 3.46)], BLU, 96, (X0, 0, 0))
    boxes('CanhTan', [((.10, .012, 1.16), (X0 + math.cos(a) * .605, math.sin(a) * .605, 2.42), (0, 0, math.degrees(a))) for a in [k * math.tau / 44 for k in range(44)] if not -2.75 < math.atan2(math.sin(a), math.cos(a)) < -2.0], BLU)
    boxes('BuLong', [((.05, .05, .06), (X0 + math.cos(a) * r, math.sin(a) * r, z), (0, 0, math.degrees(a))) for r, z in ((.72, 1.30), (.69, 1.77), (.79, .45)) for a in [k * math.tau / 18 for k in range(18)]], SS)
    boxes('GanDe', [((.05, .30, .34), (X0 + math.cos(a) * .52, math.sin(a) * .52, 1.46), (0, 0, math.degrees(a + math.pi / 2))) for a in [k * math.tau / 8 + .2 for k in range(8)]], BLU); tubes('MocCau', [([(X0 + s * .28 + .07 * math.cos(b), 0, 3.42 + .10 * math.sin(b)) for b in [math.pi * j / 10 for j in range(11)]], None) for s in (-1, 1)], .018, DK, 10)
    bev(box('HopDien', (.36, .46, .46), (X0 + .10, -.78, 2.35), DK), .02, 2); tubes('CapDien', [([(X0 + dx, -.80, 2.12), (X0 + dx, -.84, 1.6), (X0 + dx, -1.0, .9), (X0 + dx, -1.06, .36), (X0 + dx, -1.10, .02)], None) for dx in (.02, .10, .18)], .022, DK, 10)
    def disc(name, prof, mat, x, y=0, z=.80, seg=72): o = lathe(name, prof, mat, seg); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); return o
    PR = .44; disc('OngXa', [(PR, 0), (PR, XW - X0 - .5)], BLU, X0 + .55)
    for x in (1.15, 1.30, 2.35, 2.50, 3.9): disc('MatBich', [(PR - .01, 0), (.60, 0), (.60, .055), (PR - .01, .055)], BLU, X0 + x)
    boxes('BuLongOng', [((.24, .045, .045), (X0 + x + .10, math.cos(a) * .53, .80 + math.sin(a) * .53), (math.degrees(a), 0, 0)) for x in (1.15, 2.35) for a in [k * math.tau / 16 for k in range(16)]], SS)
    disc('Van', [(PR, 0), (.52, .10), (.60, .30), (.62, .50), (.60, .70), (.52, .90), (PR, 1.0)], BLU, X0 + 1.36); lathe('CoVan', [(.24, 1.30), (.24, 1.62), (.34, 1.63), (.34, 1.69), (.12, 1.72), (.10, 2.10), (.035, 2.12), (.035, 2.55), (0, 2.55)], BLU, 40, (X0 + 1.86, 0, 0))
    tubes('VoLang', [([(X0 + 1.86 + .30 * math.cos(a), .30 * math.sin(a), 2.32) for a in [k * math.tau / 40 for k in range(41)]], None)] + [([(X0 + 1.86 + .30 * math.cos(a), .30 * math.sin(a), 2.32), (X0 + 1.86, 0, 2.30)], None) for a in (0, math.pi / 2, math.pi, 4.71)], .02, RED, 10); boxes('GiaDo', [((.12, .9, .42), (X0 + x, 0, .21)) for x in (.95, 3.1)], CO)
    parts = [o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    for k in range(1, N):
        for o in parts: c = put(o.data, o.name); c.matrix_world = Matrix.Translation((0, DY * k, 0)) @ o.matrix_world
    for k in range(N):
        o = mesh('SoMay', [(-.17, 0, -.17), (.17, 0, -.17), (.17, 0, .17), (-.17, 0, .17)], [(0, 1, 2, 3)], picture(PA + 'may%02d.png' % (k + 1), .4, coat=.2, wear=.55), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); a = math.radians(-136); o.location = (X0 + math.cos(a) * .66, DY * k + math.sin(a) * .66, 2.50); o.rotation_euler = (0, 0, a + math.pi / 2)
    # things people left: a stool, a thermos, a broom by the wall; the crane stopped over pump nine
    model('overhead_crane', (1.0, 31, 5.3), 0, .92); model('painted_wooden_stool', (-3.4, 4.6, 0), 25, 1.0); model('plastic_thermos', (-3.42, 4.62, .46), 80, 1.0); model('plastic_broom', (-4.15, 6.9, .05), 12, 1.0, tilt=(8, 0)) if False else None
    for i in range(6): bev(box('TuDien', (.55, 1.1, 2.1), (XL + .42, 9.0 + i * 1.14, 1.05), plain('TuXam', (.40, .43, .42), .45, smudge=.6)), .015, 2)
    lamp('AREA', (XL + .6, 30, 5.2), (X0, 30, 1.4), 2600, 6400, 3.0, 76, volume=.10, spec=.5); lamp('AREA', (-2.2, -6.5, 4.6), (X0, 4, 1.6), 260, 6000, 3, 2.4, volume=.05, spec=.5)
    motes((0, 9, 2.6), (8, 20, 5), 1500, (.0012, .004), drift=.05); steam_ = None
    birds((0, 34, 6.2), (3, 10, 1), 3, (.6, -5.5, .1), .22, seed=2)
    shot('truck', 24, None, (-2.7, -3.4, 1.75), (1.25, 8.0, 1.75), 1.5, ease=.08)
done(OUT, 1536, 768)
