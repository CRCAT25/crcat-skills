# The kitchen: bep01-bep08, bep11, bep12. blender -b -P bep.py -- blender/out/bep02.blend 3
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
S_ = SHOT; night = S_ == 'bep04'; dusk = False; flood = S_ in ('bep07', 'bep08'); meal = S_ in ('bep11', 'bep12'); start(32)
if dusk: light('dawn', MIST, rot=20, leak=True, air=False, elev=4, azim=-23, sun=0, k=3700, sky=.22, fill=.30, tint=(.75, .88, 1.15), exposure=.55)
elif night: light('moon', MOON, rot=140, leak=True, air=False, elev=34, azim=-28, sun=1.6, k=9500, sky=.14, fill=.32, exposure=.85, soft=.8)
elif flood: light('overcast', GREY, rot=20, leak=True, air=False, elev=40, azim=-23, sun=0, sky=.55, fill=.7, exposure=.55)
else: light('dawn', MIST, rot=20, leak=True, air=False, elev=21, azim=-23, sun=dict(bep11=11.5, bep12=11).get(S_, 32), k=4300 if S_ != 'bep12' else 3400, sky=1.05, fill=0.9, tint=(1.08, 1.0, .88), exposure=0.32, soft=1.4)
plaster = pbr('yellow_plaster', 1.6, (.98, .94, .84), bump=.35, grime=.25, streaks=.15, under=('white_plaster_02', 1.4, .18))
tiles = pbr('vn_white_tile', .88, bump=.35, grime=.4)
wood = pbr('wood_table_large', 1.3, (.52, .53, .45), bump=.45, sat=.6, rough=(.05, .85), coat=.08); green = pbr('rusty_painted_metal', .9, (.50, .74, .62), bump=.3); iron = plain('BarsPaint', (.05, .115, .095), .42)
conc = pbr('painted_concrete_02', 1.5, bump=.4, grime=.3); steel = plain('Inox', (.66, .65, .62), .22, 1.0, smudge=.55); black = plain('Black', (.02, .02, .022), .35)

X0, X1, Y0, Y1, Z = -1.75, 1.55, -3.4, 1.65, 2.95; hx0, hx1, hz0, hz1 = -1.22, .16, 1.10, 2.22; T_ = .22; hm = (hx0 + hx1) / 2
wall_with_hole('Back', X0 - .3, X1 + .3, 0, Z, hx0, hx1, hz0, hz1, Y1, T_, plaster)
box('L', (T_, Y1 - Y0 + .6, Z), (X0 - T_ / 2, (Y0 + Y1) / 2, Z / 2), plaster); box('R', (T_, Y1 - Y0 + .6, Z), (X1 + T_ / 2, (Y0 + Y1) / 2, Z / 2), plaster)
DX0, DX1 = -.62, .30                                                        # the doorway to the alley, behind the camera in most shots
if S_ == 'bep07':
    wall_with_hole('Front', X0 - .3, X1 + .3, 0, Z, DX0, DX1, 0.0, 2.12, Y0 - T_, T_, plaster)
    for x in (DX0 + .03, DX1 - .03): box('jamb', (.06, .10, 2.12), (x, Y0 - .05, 1.06), green, .004)
    box('lintel', (DX1 - DX0, .10, .06), ((DX0 + DX1) / 2, Y0 - .05, 2.09), green, .004); box('Bac', (DX1 - DX0, T_, .05), ((DX0 + DX1) / 2, Y0 - T_ / 2, .012), pbr('terrazzo_tiles', .9, bump=.2, grime=.4), .008)
    g = put(None, 'canh'); g.location = (DX0 + .05, Y0 - .02, 0); g.rotation_euler = (0, 0, math.radians(84))
    for q in [box('leaf', (.80, .035, 2.03), (.41, 0, 1.05), green, .004), box('p1', (.60, .045, .78), (.41, 0, .56), green, .012), box('p2', (.60, .045, .78), (.41, 0, 1.50), green, .012)]: q.parent = g
    box('Ngo', (9, .2, 3.2), (0, Y0 - 2.7, 1.6), pbr('worn_mossy_plasterwall', 1.8, bump=.5, wet=.6)); box('NgoSan', (9, 2.6, .1), (0, Y0 - T_ - 1.3, -.06), conc); model('potted_plant_01', (.62, Y0 - 2.2, 0), 40, .9)
    lamp('AREA', (0, Y0 - 1.3, 3.4), (0, Y0 - 1.3, 0), 420, 7600, 2.4, 1.6, volume=.1, name='AlleySky')
else: box('Front', (X1 - X0 + .6, T_, Z), (0, Y0 - T_ / 2, Z / 2), plaster)
box('Ceil', (4.2, 6, .2), (0, -.9, Z + .1), pbr('white_plaster_02', 2.0, val=.8, grime=.3))
fl = mesh('Floor', [(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], [(0, 1, 2, 3)], None, uv=[(0, 0), ((X1 - X0) / .8, 0), ((X1 - X0) / .8, (Y1 - Y0) / .8), (0, (Y1 - Y0) / .8)])
fl.data.materials.append(picture(VN + '/tile.png', .32, coat=.25, bump=.15)); box('Sub', (4.4, 6, .2), (0, -.9, -.105), conc)
P_ = lambda x0, x1, z0, z1: box('Tile', (x1 - x0, .012, z1 - z0), ((x0 + x1) / 2, Y1 - .006, (z0 + z1) / 2), tiles)
P_(X0, hx0 - .05, .8, 1.55); P_(hx1 + .05, X1, .8, 1.55); P_(hx0 - .05, hx1 + .05, .8, hz0 - .03); box('TileL', (.012, 2.3, .75), (X0 + .006, Y1 - 1.15, 1.175), tiles)
# window: the left half keeps its bars, the right half is the one somebody forgot to close
fw = .055
for x in (hx0 + fw / 2, hx1 - fw / 2, hm): box('Fr', (fw, .07, hz1 - hz0), (x, Y1 + .12, (hz0 + hz1) / 2), green, .004)
for z in (hz0 + fw / 2, hz1 - fw / 2): box('Fr', (hx1 - hx0, .07, fw), (hm, Y1 + .121, z), green, .004)
bars(hx0 + .02, hm, hz0 + .02, hz1 - .02, Y1 + .175, iron, 5)
for s, x, an in ((-1, hx0, 168), (1, hx1, 150)):
    g = put(None, 'shut'); g.location = (x, Y1 + T_ + .01, 0); g.rotation_euler = (0, 0, math.radians(-s * an))
    for q in [box('st', (.05, .035, hz1 - hz0), (-s * k, 0, (hz0 + hz1) / 2), green, .003) for k in (.03, .62)] + [box('rl', (.6, .035, .06), (-s * .325, 0, z), green, .003) for z in (hz0 + .03, (hz0 + hz1) / 2, hz1 - .03)] + \
             [box('lv', (.56, .045, .008), (-s * .325, 0, hz0 + .09 + i * .046), green, .002, (38, 0, 0)) for i in range(22)]: q.parent = g
box('Sill', (hx1 - hx0 + .16, .30, .05), (hm, Y1 + .10, hz0 - .025), pbr('terrazzo_tiles', .9, bump=.2, grime=.3), .008)
# outside: a strip of garden, the wall of the next plot, a neighbour's gable, leaves against the sky
old = pbr('worn_mossy_plasterwall', 1.9, bump=.5, moss=.35, streaks=.4)
box('GardenSoil', (12, 6.5, .1), (0, Y1 + 3.6, -.05), pbr('forest_leaves_03', 1.4, bump=.5)); box('GardenWall', (12, .18, 1.95), (0, 6.3, .97), old); box('Cap', (12, .26, .06), (0, 6.3, 1.97), conc, .01)
box('NhaBen', (9, 5, 2.7), (-5.2, 14.5, 1.35), pbr('yellow_plaster', 2.0, (.80, .92, .86), bump=.4, grime=.5, streaks=.6, under=('white_plaster_02', 1.4, .3)))
for s in (-1, 1): box('Mai', (9.6, 3.3, .10), (-5.2, 14.5 + s * 1.5, 3.25), pbr('clay_roof_tiles_02', 1.6, bump=.6), 0, (-s * 24, 0, 0))
for i, (x, y, z, s) in enumerate(((-1.55, 5.3, -.1, 1.15), (.10, 5.6, -.2, 1.05), (1.7, 5.0, -.1, 1.2))): model('shrub_02', (x, y, z), 70 * i, s, pick='shrub_02_' + 'abd'[i])
model('tree_small_02', (-5.6, 9.4, 0), 40, 1.0); model('tree_small_02', (1.6, 8.2, 0), 130, .8); model('fern_02', (-.55, 4.4, 0), 10, 1.3); model('fern_02', (.55, 4.2, 0), 80, 1.2)
model('potted_plant_01', (hx0 + .16, Y1 + .10, hz0), 40, .30)
CT = .86
if S_ != 'bep08':
    box('Counter', (X1 - X0, .60, .06), ((X0 + X1) / 2, Y1 - .30, .83), pbr('terrazzo_tiles', 1.1, (.8, .82, .8), bump=.2, rough=(-.15, .8), grime=.25), .008)
    box('CounterF', (X1 - X0, .05, .80), ((X0 + X1) / 2, Y1 - .56, .40), tiles)
    box('Stove', (.68, .38, .075), (-1.02, Y1 - .29, CT + .05), steel, .012); box('MatKinh', (.66, .33, .012), (-1.02, Y1 - .265, CT + .092), plain('KinhBep', (.012, .012, .014), .10, coat=.6, smudge=.4), .005)
    for x in (-1.20, -.84):
        lathe('burn', [(0, .012), (.030, .012), (.036, .006), (.050, .004), (.052, 0)], black, 48, (x, Y1 - .27, CT + .098))
        tubes('grate', [([(x + math.cos(q) * .035, Y1 - .27 + math.sin(q) * .035, CT + .122), (x + math.cos(q) * .115, Y1 - .27 + math.sin(q) * .115, CT + .122), (x + math.cos(q) * .125, Y1 - .27 + math.sin(q) * .125, CT + .099)], None) for q in (.785, 2.356, 3.927, 5.498)], .005, black, 6, False)
        k = lathe('knob', [(0, .02), (.017, .02), (.020, .015), (.021, 0)], black, 36, (x, Y1 - .48, CT + .052)); k.rotation_euler = (math.pi / 2, 0, 0)
    model('pot_enamel_01', (-1.20, Y1 - .27, CT + .126), 25, 1.15)
    for i in bpy.data.images:                                    # the stock pot is painted with flames, it reads as a burning stove
        if i.name.startswith('pot_enamel_01_diff'): i.filepath = os.path.join(PH, 'vn', 'pot_enamel_plain_diff.jpg'); i.reload()
    model('vintage_electric_kettle', (1.10, Y1 - .26, CT), 200, .85)
    model('plastic_thermos', (.62, Y1 - .20, CT), 160, 1.12); model('small_lpg_tank', (1.18, .72, 0), 30, 1.0); model('plastic_broom', (-1.52, .25, 0), 80, 1.0, tilt=(-6, 0))
model('wooden_cutting_board', (.36, Y1 - .055, CT + .005), 0, .95, tilt=(81, 0)); model('wall_clock', (.88, Y1 - .035, 2.02), 0, 1.0)
# table
TX, TY, TZ = .12, -.42, .755; bamboo = pbr('worn_planks', .5, (.95, .72, .42), bump=.1, rough=(0, .7))
if S_ != 'bep08':
    box('Top', (1.34, .80, .036), (TX, TY, TZ - .018), wood, .006)
    for x in (-.60, .60):
        for y in (-.33, .33): box('leg', (.05, .05, TZ - .036), (TX + x, TY + y, (TZ - .036) / 2), wood, .004)
    for y in (-.33, .33): box('rail', (1.2, .024, .075), (TX, TY + y, TZ - .075), wood, .003)

CK_ = (-.20, -.24, TZ); spill = S_ in ('bep05', 'bep06')
if spill:
    nc, vent = rice_cooker((.30, -1.34, .128), 35, led='off', lid=112); nc.rotation_euler = (math.radians(88), math.radians(4), math.radians(35)); bpy.context.view_layer.update()
    if S_ == 'bep05':      # nồi nằm nghiêng, miệng quay về con Vàng; bị liếm nên lắc rồi trôi dần ra xa
        from mathutils import Matrix; nc.rotation_mode = 'QUATERNION'
        for t, x, r in ((0, 0, 0), (.3, .004, 1.4), (.62, .003, -.6), (.95, .008, 1.7), (1.3, .007, -.3), (1.65, .012, 1.5), (2.0, .011, -.5), (2.35, .013, .9), (2.7, .013, -.25), (3.0, .013, .1), (3.3, .013, 0)):
            nc.location = (.30 + x, -1.34 + .135 * math.radians(r), .128); nc.rotation_quaternion = (Matrix.Rotation(math.radians(-75), 3, 'Z') @ Matrix.Rotation(math.radians(88), 3, 'X') @ Matrix.Rotation(math.radians(90 + r), 3, 'Z')).to_quaternion()
            for k in ('location', 'rotation_quaternion'): nc.keyframe_insert(k, frame=1 + t * FPS)
        bpy.context.view_layer.update()
elif S_ == 'bep08': nc = None
else:
    led = dict(bep02=[(0, 'cook')], bep01=[(0, 'cook'), (1.55, None), (1.60, 'warm')], bep04='off', bep11=[(0, 'cook'), (2.58, None), (2.63, 'warm')], bep07='off').get(S_, [(0, 'warm')])
    lcd = dict(bep04=[(0, 0)], bep07=[(0, 0)]).get(S_, [(0, 1)])
    nc, vent = rice_cooker(CK_, 24, led=led, lcd=lcd, glow=2.2 if dusk or night else 5.0)
    if meal: steam(tuple(vent), .56, .016, .13, density=9 if S_ == 'bep11' else 13, lean=(.09, -.03), swirl=1.7)
    elif S_ == 'bep02': steam(tuple(vent), .60, .016, .13, density=9, lean=(.10, -.03), swirl=1.7)
    elif S_ in ('bep01', 'bep02', 'bep03'): steam(tuple(vent), .62, .016, .10, density=13 if not dusk else 9, lean=(.10, -.03))

BOWLS = ((.24, -.62, 15), (.40, -.46, 140), (.52, -.66, 230), (.62, -.40, 310))
if S_ == 'bep08': pass
elif meal:
    SEAT = ((.02, -.72, 20), (.42, -.73, 130), (.62, -.20, 240), (.20, -.10, 330))
    for i, (x, y, r) in enumerate(SEAT): rice_bowl((x, y, TZ), r, 1300, .8 + .2 * (i % 3), i + 1); steam((x, y, TZ + .058), .26, .034, .085, density=5 if S_ == 'bep11' else 7, lean=(.03 + .012 * i, -.012 * i), swirl=2.2)
    for i, (x, y, r) in enumerate(SEAT):
        s = 1 if y < -.4 else -1; chopsticks((x + .085 * s, y - .02 * s, TZ + .0035), (x + .10 * s, y + .215 * s, TZ + .0035), bamboo)
    # the dishes: water spinach with garlic, caramel pork and eggs, sour soup, fish sauce with chilli
    rn = random.Random(5); px, py = .345, -.42; plate((px, py, TZ), .098); gl = plain('RauMuong', (.035, .115, .018), .22, coat=.35, smudge=.3); L = []
    for i in range(130):
        q = rn.uniform(0, 6.28); d = .062 * rn.random() ** .6; x, y = px + math.cos(q) * d, py + math.sin(q) * d; h = TZ + .010 + .030 * (1 - (d / .07) ** 2) * rn.random(); an = rn.uniform(0, 6.28); l = rn.uniform(.02, .035)
        L.append(([(x - math.cos(an) * l, y - math.sin(an) * l, h - .003), (x + rn.uniform(-.005, .005), y + rn.uniform(-.005, .005), h + rn.uniform(.002, .009)), (x + math.cos(an) * l, y + math.sin(an) * l, h - .004)], None))
    tubes('Cong', L, .0024, gl, 6); lf = leaf_spray('RauLa', leaf_mat('RauLa', (.022, .075, .012), (.05, .11, .02), .25), 7, .036, .07, 3, .9, .30); lf.location = (0, 0, -9)
    scatter([((px + math.cos(q) * d, py + math.sin(q) * d, TZ + .016 + .024 * (1 - (d / .075) ** 2)), (math.cos(q) * .5, math.sin(q) * .5, 1)) for q, d in ((rn.uniform(0, 6.28), .070 * rn.random() ** .5) for _ in range(46))], [lf], (.7, 1.1), align=.8, tilt=30, name='RauLaS')
    scatter([(px + rn.uniform(-.05, .05), py + rn.uniform(-.05, .05), TZ + .036 + rn.uniform(0, .006)) for _ in range(26)], [box('Toi', (.006, .004, .003), (0, 0, -9), plain('Toi', (.72, .60, .34), .4, sss=.3), .001)], (.7, 1.3), tilt=60, name='ToiS')
    kx, ky = .115, -.415; bowl((kx, ky, TZ), 40, r=.082, h=.060); sauce = plain('NuocKho', (.10, .026, .006), .07, coat=1.0, smudge=.1); lathe('Nuoc', [(0, .038), (.0735, .038)], sauce, 64, (kx, ky, TZ)); meat = plain('ThitKho', (.21, .062, .018), .16, coat=.9, sss=.12, bump=.6, bscale=120); fat = plain('Mo', (.52, .27, .10), .14, coat=.9, sss=.4)
    for i in range(9):
        q = i * 2.4; d = .012 + .040 * (i / 9) ** .6; g = put(None, 'mieng'); g.location = (kx + math.cos(q) * d, ky + math.sin(q) * d, TZ + .044 + .004 * rn.random()); g.rotation_euler = (rn.uniform(-.35, .35), rn.uniform(-.35, .35), rn.uniform(0, 6.3))
        for k, (dz, th, m) in enumerate(((-.0075, .011, meat), (0, .005, fat), (.006, .008, meat), (.0115, .003, fat))): b = box('t', (.026, .023, th), (0, 0, dz), m, .003); b.parent = g
    for x, y in ((.045, .012), (-.048, -.010), (-.006, .050)):
        o = lathe('Trung', [(0, -.021), (.010, -.0185), (.017, -.012), (.0195, -.002), (.0185, .008), (.013, .018), (.006, .0235), (0, .0245)], plain('Trung', (.40, .185, .055), .22, coat=.7, sss=.2), 48, (kx + x, ky + y, TZ + .046), sub=1); o.rotation_euler = (1.4, 0, x * 50)
    cx, cy = .545, -.47; bowl((cx, cy, TZ), 0, r=.090, h=.068); lathe('Canh', [(0, .050), (.083, .050)], plain('Canh', (.42, .25, .075), .05, coat=1, smudge=.05), 64, (cx, cy, TZ)); red = plain('CaChua', (.52, .045, .012), .18, coat=.8, sss=.2)
    for i in range(6): o = lathe('cc', [(0, 0), (.015, .001), (.019, .006), (.015, .013), (0, .015)], red, 32, (cx + rn.uniform(-.05, .05), cy + rn.uniform(-.05, .05), TZ + .046), sub=1); o.rotation_euler = (rn.uniform(-.6, .6), rn.uniform(-.6, .6), 0)
    scatter([(cx + rn.uniform(-.055, .055), cy + rn.uniform(-.055, .055), TZ + .0515) for _ in range(42)], [lathe('Hanh', [(.0022, 0), (.0032, 0), (.0032, .0018), (.0022, .0018), (.0022, 0)], plain('HanhLa', (.10, .26, .035), .3), 20, (0, 0, -9))], (.7, 1.3), tilt=25, name='HanhS')
    mx, my = .30, -.555; lathe('Chen', [(0, .003), (.018, .003), (.019, 0), (.022, 0), (.035, .012), (.040, .022), (.0385, .022), (.030, .010), (0, .007)], bpy.data.materials['bowl.png'], 64, (mx, my, TZ), sub=1); lathe('Mam', [(0, .015), (.034, .015)], plain('Mam', (.26, .085, .012), .05, coat=1, smudge=.05), 48, (mx, my, TZ))
    scatter([(mx + rn.uniform(-.02, .02), my + rn.uniform(-.02, .02), TZ + .0158) for _ in range(14)], [lathe('Ot', [(.0018, 0), (.0034, 0), (.0034, .0016), (.0018, .0016), (.0018, 0)], red, 20, (0, 0, -9))], (.7, 1.2), tilt=20, name='OtS')
else:
    for x, y, r in BOWLS: bowl((x, y, TZ), r, True)
    chopsticks((.05, -.735, TZ + .0035), (.285, -.722, TZ + .0035), bamboo); chopsticks((.045, -.708, TZ + .0035), (.28, -.690, TZ + .0035), bamboo)
    model('food_lime_01', (.66, -.16, TZ), 20, .95); model('food_lime_01', (.72, -.20, TZ), 120, .9); model('yellow_onion', (.58, -.13, TZ), 60, .9)
if meal:
    for x, y, r in ((.62, -1.16, 65), (-.98, .02, 5), (1.16, -.10, 65)): model('painted_wooden_stool', (x, y, 0), r, .85)
elif S_ != 'bep08':
    if S_ != 'bep07': model('painted_wooden_stool', (-.92, -.70, 0), 20, .85); model('painted_wooden_stool', (1.12, -.45, 0), 65, .85)

if S_ == 'bep11': bs_ = next(n for n in wood.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); bs_.inputs['Specular IOR Level'].default_value = .3; bs_.inputs['Coat Weight'].default_value = .02; nt_ = wood.node_tree; mt_ = nt_.nodes.new('ShaderNodeVectorMath'); mt_.operation = 'MULTIPLY'; mt_.inputs[1].default_value = (1.06, .88, .72); nt_.links.new(bs_.inputs[0].links[0].from_socket, mt_.inputs[0]); nt_.links.new(mt_.outputs[0], bs_.inputs[0])
if S_ == 'bep12':      # seen this flat, table and floor mirrored the burnt window
    for m_, s_ in ((wood, .12), (fl.data.materials[0], .25)):
        for x in m_.node_tree.nodes:
            if x.type == 'BSDF_PRINCIPLED': x.inputs['Specular IOR Level'].default_value = s_; x.inputs['Coat Weight'].default_value = 0

# light through the window, a whisper of bounce
if not flood: motes((0, .2, 1.3), (2.4, 2.4, 1.4), 60 if dusk or night else 500, strength=.3 if dusk or night else 1.0)
W = ((hx0 + hx1) / 2, Y1 + .30, (hz0 + hz1) / 2 + .05)
if dusk: lamp('AREA', W, (.1, -.6, .7), 26, 10500, 1.3, 1.0, volume=1.0, name='Sky'); lamp('AREA', (-1.3, -1.5, 1.5), CK_, 1.6, 8500, .9, .6, volume=0, spec=.7, name='Rim'); lamp('AREA', (.9, .9, 1.7), (-.2, -.24, .9), 3.0, 3000, .4, .3, volume=1.0, name='HoiNuoc')
elif night:
    lamp('AREA', W, (.1, -.6, .7), 8.0, 10500, 1.3, 1.0, volume=.1, name='Sky')      # the city has been dark since pho02: moonlight only
elif flood: lamp('AREA', W, (.1, -.6, .3), 60, 7200, 1.3, 1.0, volume=.06, name='Sky'); lamp('AREA', (1.0, -2.4, 2.4), (0, 0, .6), 9, 6500, 1.8, 1.4, volume=0, spec=0, name='Bounce')
else: lamp('AREA', W, (.1, -.6, .7), 60, 6200, 1.3, 1.0, volume=.06, name='Sky'); lamp('AREA', (1.2, -2.6, 2.2), (0, 0, .8), 9, 4300, 1.8, 1.4, volume=0, spec=0, name='Bounce')
if meal:      # the bars of the window must not fall on the steam: it gets a shadowless lamp of its own from behind
    k_ = bpy.data.objects['Key'].data; k_.volume_factor = 0; k_.specular_factor = .4 if S_ == 'bep11' else .15
    h_ = lamp('AREA', (.40, 2.70, 2.50), (.1, -.4, .95), 95 if S_ == 'bep11' else 130, 5200, .8, .5, volume=1.0, spec=0, name='HoiNuoc'); h_.data.diffuse_factor = 0; h_.data.use_shadow = False
if S_ == 'bep02':      # same for the first shot: sunlight on the steam printed the window bars on it like on a sheet of card
    bpy.data.objects['Key'].data.volume_factor = 0
    h_ = lamp('AREA', (.40, 2.70, 2.50), (.1, -.4, .95), 130, 5200, .8, .5, volume=1.0, spec=0, name='HoiNuoc'); h_.data.diffuse_factor = 0; h_.data.use_shadow = False
fog(.0055 if not (dusk or night) else .004, (.92, .95, 1), (X1 - X0 - .02, Y1 - Y0 + .30, Z - .02), ((X0 + X1) / 2, (Y0 + Y1) / 2 + .14, 1.0), g=.55, falloff=30, patchy=.5, base=1)

if S_ == 'bep01': shot('push', 85, 2.0, (.34, -1.46, .985), (-.150, -.325, .885), .05, focus=(-.147, -.357, .872))
elif S_ in ('bep02', 'bep11'): shot('push', 35, 2.0, (1.0, -1.90, 1.13), (.04, .10, .955), .26, focus=(.40, -.50, TZ + .04), rack=(-.18, -.36, TZ + .12))
elif S_ == 'bep03': shot('truck', 50, 2.0, (.16, -1.62, .985), (.36, -.50, .80), .34, focus=(.40, -.57, TZ + .045))
elif S_ == 'bep04': shot('pull', 50, 2.0, (.44, -1.42, 1.0), (-.12, .02, .90), .34, focus=(-.147, -.357, .872))
elif S_ in ('bep05', 'bep06'):
    if S_ == 'bep05':      # cơm nguội đổ ra, ăn gần hết: chỉ còn mấy cục nhỏ và hạt lẻ vương quanh miệng nồi
        import bmesh; RX, RY = .045, -1.535; rn = random.Random(2); nen_ = plain('ComNenThiu', (.86, .82, .70), .75, sss=.2); cuc = []; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); bv_ = [v.co.copy() for v in bm.verts]; bf_ = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
        for i in range(46):
            q = i / 45; r = (.027 - .019 * q ** .5) * rn.uniform(.75, 1.25); a = rn.uniform(0, 6.283); d_ = .03 + .23 * q ** .8 * rn.uniform(.6, 1.1); k = Vector((i * 7.3, i * 3.1, 0))
            c_ = Vector((RX + d_ * math.cos(a) * 1.25 - .10 * q, RY + d_ * math.sin(a) * .62 - .02 * q, r * .25))
            cuc.append(mesh('Cuc', [c_ + Vector((v.x, v.y, v.z * .68)) * r * (1 + .34 * nvec(v * 1.5 + k).x + .14 * nvec(v * 4.5 + k).x) for v in bv_], bf_, nen_, True))
        bpy.context.view_layer.update(); pts = [p for p in surface_points(cuc, 9000, 3, up=(-.25, 1)) if p[0][2] > .0012]; pts += [((RX - .05 + rn.gauss(0, .15), RY - .01 + rn.gauss(0, .075), .0012), (0, 0, 1)) for _ in range(900)]
        rice(pts, name='ComThiu', color=(.90, .87, .76), size=1.12); no_ = lambda t: (lambda s: s * s * (3 - 2 * s))(min(1, max(0, (t - 2.65) / .5)))      # no_: ăn xong, ngẩng mặt về phía máy
        dog((-.295, -1.40, 0), 86, 'Eating', start=8, speed=.75, kids=22, iron=(1, 30, 52, 75, 100, 125, 150, 180, 220, 260), lids=-.6, blink=(3.4,), then=[('Idle', 2.85, 5, 1, .5)], pose=dict(Neck1=lambda t: (10 * (1 - no_(t)), 0, 0), Neck2=lambda t: (-22 * (1 - no_(t)), 0, 0), Neck3=lambda t: (28 * (1 - no_(t)), 0, -8 * no_(t)), Head=lambda t: (20 - 14 * no_(t), 0, -22 * no_(t))), jaw=lambda t: -14 + 7 * math.sin(t * 11) if t < 2.6 else -19 + 13 * max(0, math.sin((t - 2.95) * 9)) ** 1.5, coat=((.36, .245, .125), (.67, .485, .270)), belly=((.53, .41, .275), (.81, .70, .53)))
        lamp('AREA', (1.15, -2.05, 1.25), (-.45, -1.74, .28), 34, 4900, .5, .4, volume=0, spec=.45, name='MatLong'); lamp('AREA', (-1.25, -.75, 1.35), (-.66, -1.70, .36), 40, 4900, .7, .5, volume=0, spec=.4, name='VienLong'); lamp('AREA', (.05, -3.1, 1.1), (-.62, -1.72, .30), 4, 5200, .9, .7, volume=0, spec=.1, name='BuLong')
        shot('push', 35, 4.5, (.34, -3.02, .30), (0, -1.40, .27), .22, focus=(-.05, -1.45, .2))
    else:
        fl_ = ground('ComDo', -.42, .34, -2.12, -1.50, 60, lambda x, y: -.004 + .022 * math.exp(-(((x + .06) / .13) ** 2 + ((y + 1.80) / .10) ** 2)) * (1 + .8 * nvec(Vector((x * 14, y * 14, 0))).x), plain('ComNenThiu', (.80, .75, .60), .75, sss=.2))
        pts = [p for p in surface_points([fl_], 9000, 3, up=(-.1, 1)) if p[0][2] > .0008]; rn = random.Random(2); pts += [((-.06 + rn.gauss(0, .17), -1.80 + rn.gauss(0, .12), .001), (0, 0, 1)) for _ in range(420)]
        rice(pts, name='ComThiu', color=(.86, .81, .66))
        D0 = 1.95; up_ = lambda t: (lambda s: s * s * (3 - 2 * s))(min(1, max(0, (t - .62) / .42)))
        d, b = dog((-.20, 1.22, CT + .06), 180, 'Idle', start=10, kids=26, then=[('Gallop_Jump', D0 - .30, 4, .97, .14), ('Gallop_Jump', D0 + .04, 12.5, .52, .06)], pose={'Neck1': lambda t: (-26 * (1 - up_(t)), 0, 0), 'Head': lambda t: (-10 + 22 * up_(t), 0, 34 * (1 - up_(t)))}, coat=((.32, .21, .105), (.62, .44, .235)), belly=((.47, .36, .235), (.75, .63, .46))); root = d; dg_ = [o for o in bpy.data.objects if o == b or o.name.startswith(('DogShadow', 'DogFace'))]; no_sun(*dg_); sc_ = lamp('AREA', W, (.1, -.6, .7), 60, 6200, 1.3, 1.0, volume=0, name='SkyCho'); link_light(bpy.data.objects['Sky'], dg_); link_light(sc_, dg_, only=True); knob(sc_.data, 'energy', [(0, 60), (D0 - .02, 60), (D0 + .14, 6), (D0 + .22, 0)]); bpy.data.objects['Key'].data.volume_factor = .4; lamp('AREA', (-.95, -1.0, 1.55), (-.3, 1.15, 1.12), 44, 4600, .9, .7, volume=0, spec=.3, name='MatLong'); lamp('AREA', (.9, 2.9, 2.6), (-.2, 1.2, 1.25), 85, 4300, 1.0, .8, volume=0, spec=.2, name='VienLong'); knob(bpy.data.objects['VienLong'].data, 'energy', [(0, 85), (D0 + .12, 85), (D0 + .40, 26)])
        while root.parent: root = root.parent
        ks = [(0, (-.17, 1.34, CT)), (D0 - .10, (-.17, 1.34, CT)), (D0 - .04, (-.17, 1.355, CT + .02))] + [(D0 + q / 60, (-.17 - .05 * q / 60, 1.40 + 3.0 * q / 60, max(0, CT + .06 + 2.2 * q / 60 - 4.905 * (q / 60) ** 2))) for q in range(0, 49, 3)]      # a thrown body: over the sill in one arc, down into the garden
        move(root, ks, [(0, (0, 0, 172)), (D0 - .15, (0, 0, 178)), (D0, (-8, 0, 180)), (D0 + .22, (0, 0, 180)), (D0 + .50, (15, 0, 180)), (D0 + .70, (20, 0, 180))]); shot('static', 35, 2.8, (.62, -.95, 1.22), (-.22, 1.3, 1.24), 0, focus=(-.17, 1.1, 1.15))
elif S_ == 'bep07':
    sheet('Nuoc', X0, X1, Y0 - 2.4, Y1, 0, water('NuocLu', ((.085, .052, .026), (.13, .085, .045)), .04, .25, .30, (0, .22), speed=1.6), tilt=.075, ks=[(0, -.004), (SEC, .034)])
    slippers((-.30, -2.55, .012), 200, color=(.42, .30, .12)); shot('push', 32, 2.8, (-1.12, -.15, .17), (-.22, -3.2, .42), .16, focus=(-.30, -2.55, .03))
elif S_ == 'bep08':
    WZ = 1.02; sheet('Nuoc', X0, X1, Y0, Y1 + 5, WZ, water('NuocLu', ((.075, .047, .024), (.12, .078, .042)), .04, .30, .34, (.05, -.06), speed=1.3)); box('Nen', (3.2, 5, .02), (0, -.9, WZ - .4), plain('Toi', (.03, .02, .012), .9))
    nc, vent = rice_cooker((0, 0, 0), 0, led='off'); fps = FPS
    rock = lambda o, p, r, dx, amp, ph, w=1.0: move(o, [(t / 6, (p[0] + dx[0] * t / 6, p[1] + dx[1] * t / 6, p[2] + amp * math.sin(w * t / 6 * 2.1 + ph))) for t in range(int(SEC * 6) + 2)], [(t / 6, (r[0] + 5 * math.sin(w * t / 6 * 1.7 + ph), r[1] + 4 * math.sin(w * t / 6 * 2.0 + ph * 2), r[2] + 7 * t / 6)) for t in range(int(SEC * 6) + 2)])
    rock(nc, (-.10, -.46, WZ - .115), (7, -9, 20), (.055, -.035), .008, 0)
    s1 = model('painted_wooden_stool', (0, 0, 0), 0, .85); rock(s1, (-.95, .25, WZ - .13), (82, 12, 30), (.03, -.02), .010, 1.4); s2 = model('painted_wooden_stool', (0, 0, 0), 0, .85); rock(s2, (.95, .62, WZ - .16), (96, -20, 130), (-.03, -.03), .010, 2.6)
    th = model('plastic_thermos', (0, 0, 0), 0, 1.12); rock(th, (.62, -.10, WZ - .015), (84, 0, 60), (.02, -.05), .008, 4.0); lm = model('food_lime_01', (0, 0, 0), 0, .95); rock(lm, (.34, -.72, WZ - .035), (0, 0, 0), (.05, -.02), .005, 1.0); on = model('yellow_onion', (0, 0, 0), 0, .9); rock(on, (.22, -.20, WZ - .045), (20, 0, 0), (.04, -.02), .005, 2.0)
    br = model('plastic_broom', (0, 0, 0), 0, 1.0); rock(br, (-.75, -.45, WZ - .02), (88, 0, -48), (.03, .01), .006, 3.0); rn = random.Random(8); lf = leaf_spray('LaTroi', leaf_mat('LaTroi', (.10, .075, .02), (.14, .10, .03), .4), 1, .05, .03, 2, .1, .3)
    lf.location = (0, 0, -9); scatter([(rn.uniform(-1.6, 1.4), rn.uniform(-1.4, 1.3), WZ + .002) for _ in range(70)], [lf], (.5, 1.2), tilt=6, name='LaTroiS')
    rain((6, 6, 8), (0, 6.2, 0), 3200, wind=.8, strength=1.0, alpha=.25); shot('truck', 28, 2.8, (.55, -1.72, WZ + .24), (-.12, .10, WZ + .06), -.22, focus=(-.08, -.52, WZ + .02))
elif S_ == 'bep12':
    muot = lambda s: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, s))); ng_ = lambda t, a, b: muot((t - a) / .40) - muot((t - b) / .45)      # nghiêng đầu từ giây a tới giây b
    chu = lambda t: ng_(t, 2.1, 3.8) + ng_(t, 7.1, 8.9)      # lúc chú ý: ngậm miệng, vểnh tai
    d_, b_ = dog((-.74, -.98, 0), 57, 'Idle_2', start=5, kids=22, lids=-.8, tail=2, jaw=lambda t: (-2 + 3 * math.sin(t * 19)) * (1 - chu(t)) - 20 * chu(t), blink=(1.5, 4.6, 4.95, 7.1, 9.9), coat=((.36, .245, .125), (.67, .485, .270)), belly=((.53, .41, .275), (.81, .70, .53)), pose=dict(Tail1=lambda t: (0, 0, 30 * math.sin(t * 13)), Tail2=lambda t: (0, 0, 18 * math.sin(t * 13 - .5)), Tail3=lambda t: (0, 0, 14 * math.sin(t * 13 - 1.0)), Neck3=(8, 0, 0), Head=lambda t: (12 - 4 * ng_(t, 2.2, 3.7), 9 * ng_(t, 2.2, 3.7) - 15 * ng_(t, 7.2, 8.9), 2 + 26 * ng_(t, 2.2, 3.7)), **{'Ear1.L': lambda t: (0, -30 * chu(t), -10 * chu(t)), 'Ear1.R': lambda t: (0, 30 * chu(t), 10 * chu(t))}))
    dg_ = [o for o in bpy.data.objects if o == b_ or o.name.startswith(('DogShadow', 'DogFace'))]; mt_ = lamp('AREA', (.75, -2.0, 1.35), (-.42, -1.2, .5), 6, 6000, .30, .22, volume=0, spec=1.0, name='DomMat'); mt_.data.diffuse_factor = 0; link_light(mt_, dg_, only=True)
    lamp('AREA', (-.10, -2.65, 1.05), (-.50, -1.12, .42), 36, 4700, .6, .5, volume=0, spec=.35, name='MatLong'); lamp('AREA', (-1.45, -.10, 1.75), (-.62, -1.05, .50), 34, 5200, .5, .4, volume=0, spec=.5, name='VienLong'); lamp('AREA', (.45, -2.25, .70), (-.55, -1.10, .45), 10, 4300, .9, .7, volume=0, spec=.2, name='BuLong')
    for x in ('BuLong', 'Bounce'): bpy.data.objects[x].data.use_shadow = False
    for x in ('MatLong', 'VienLong', 'Sky', 'Key'): S(bpy.data.objects[x].data, 'shadow_maximum_resolution', .002)      # the 4K shadow pool overflowed
    S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')      # at 4K as fine as 4 at 1080p, a quarter of the memory
    shot('pull', 35, 4.0, (.98, -2.14, 1.16), (-.15, -.60, .55), .42, focus=(-.26, -1.10, .52))
if S_ in ('bep05', 'bep06', 'bep12'): bpy.context.scene.render.use_motion_blur = False                       # fur three times over is what fills the memory
done(OUT, 1536, 768)