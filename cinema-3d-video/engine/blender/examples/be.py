# The spent-fuel pool: be01 (blue and still) · be02 (down among the bundles) · be03 (boiling) · be04 (the level falls)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32); R = random.Random(9); PA = __file__.rsplit('/', 2)[0] + '/assets/paint/'; PX, PY, PZ, TOP = 3.6, 16.0, -11.0, -7.2; LEVEL = -.55
light('day', GREY, rot=0, elev=16, azim=8, sun=.5, k=5600, sky=.10, fill=.012, fog=.007, falloff=30, g=.55, leak=True, exposure=.30 if SHOT != 'be04' else .45, soft=1.2)
S(bpy.context.scene.eevee, 'volumetric_end', 60.0); BLUE = (.008, .16, 1.0)


def caustic(m, k=1.0, color=(.02, .28, 1.0), z0=-1.0, z1=6.0, scale=2.6):
    """Light wobbling off the water, added to a wall's own surface."""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs['Surface'].links); src = out.inputs['Surface'].links[0].from_socket; t = T(nt); pos = t('ShaderNodeNewGeometry').outputs['Position']; L_ = []
    ws = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=pos, Scale=.9, Detail=2.0); drive(ws.inputs['W'], 'frame/%d*0.25' % FPS); wp = t('ShaderNodeVectorMath', dict(operation='ADD'), i0=pos, i1=t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=ws.outputs[1], Scale=.8).outputs[0])
    for s_, sp in ((scale, .55), (scale * 1.7, .8)):
        v = t('ShaderNodeTexVoronoi', dict(voronoi_dimensions='4D', feature='SMOOTH_F1'), Vector=wp.outputs[0], Scale=s_, Smoothness=.35); drive(v.inputs['W'], 'frame/%d*%f' % (FPS, sp)); L_.append(t.math('POWER', t.math('MINIMUM', v.outputs['Distance'], 1.0), 4.5))
    z = t('ShaderNodeSeparateXYZ', Vector=pos).outputs['Z']; f = t.math('MULTIPLY', t.math('MULTIPLY', t.math('ADD', L_[0], L_[1]), t.ramp(z, z0, z1, 1, .05)), k); em = t('ShaderNodeEmission', Color=col(color), Strength=f); ad = t('ShaderNodeAddShader'); nt.links.new(src, ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs['Surface']); return m


def surface(name='MatNuoc', chop=.05, speed=1.0, foam=0.0):
    """Clear water seen from above: what is under it shows, the hall lies on it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); pos = t('ShaderNodeNewGeometry').outputs['Position']; h_ = 0.0
    for sc_, w_ in ((.8, 1.0), (3.2, .30), (11.0, .08)): n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=pos, Scale=sc_, Detail=2.0); drive(n.inputs['W'], 'frame/%d*%f' % (FPS, .35 * speed * sc_ ** .5)); h_ = t.math('ADD', h_, t.math('MULTIPLY', n.outputs[0], w_))
    b = t('ShaderNodeBump', Strength=1.0, Distance=chop, Height=h_); g = t('ShaderNodeBsdfGlossy', Roughness=.17 if foam else .02, Color=(1, 1, 1, 1), Normal=b.outputs[0]); fr = t('ShaderNodeFresnel', IOR=1.33, Normal=b.outputs[0]); mx = t('ShaderNodeMixShader'); nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(t('ShaderNodeBsdfTransparent', Color=(.82, .95, 1.0, 1)).outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); o_ = t('ShaderNodeOutputMaterial')
    if not foam: nt.links.new(mx.outputs[0], o_.inputs['Surface']); return m
    pp = t('ShaderNodeVectorMath', dict(operation='ADD'), i0=pos, i1=t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=t('ShaderNodeTexNoise', Vector=pos, Scale=2.2, Detail=2.0).outputs[1], Scale=.35).outputs[0]); f = 0.0; br_ = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=pp.outputs[0], Scale=13.0, Detail=4.0, Roughness=.7); drive(br_.inputs['W'], 'frame/%d*1.6' % FPS)  # lace of small bubbles
    for s_, w_ in ((8.0, .42), (19.0, .38), (47.0, .34)): v = t('ShaderNodeTexVoronoi', dict(voronoi_dimensions='4D', feature='DISTANCE_TO_EDGE'), Vector=pp.outputs[0], Scale=s_); drive(v.inputs['W'], 'frame/%d*2.2' % FPS); f = t.math('ADD', f, t.math('MULTIPLY', t.ramp(v.outputs[0], .0, .34, 1, 0), t.math('MULTIPLY', br_.outputs[0], w_ * 1.7)))
    n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=pos, Scale=1.1, Detail=5.0, Roughness=.62); drive(n.inputs['W'], 'frame/%d*.5' % FPS); f = t.math('MULTIPLY', t.math('ADD', f, .22), t.ramp(n.outputs[0], .38, .68, .06, 1), clamp=True); f = t.math('MULTIPLY', f, foam); fo = t('ShaderNodeMixShader', i0=.6); nt.links.new(t('ShaderNodeBsdfDiffuse', Color=(.8, .9, 1, 1), Normal=b.outputs[0]).outputs[0], fo.inputs[1]); nt.links.new(t('ShaderNodeBsdfTranslucent', Color=(.8, .9, 1, 1), Normal=b.outputs[0]).outputs[0], fo.inputs[2]); m2 = t('ShaderNodeMixShader'); nt.links.new(f, m2.inputs[0]); nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(fo.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], o_.inputs['Surface']); return m


WALL = caustic(pbr('painted_concrete_02', 3.2, (.80, .84, .82), bump=.5, grime=.5, streaks=.35), .055, scale=1.2); DECK = pbr('painted_concrete_02', 2.4, (.50, .60, .56), bump=.35, rough=(-.25, .8), grime=.25, wet=.2); STEEL = caustic(plain('Inox', (.42, .45, .47), .34, .75, smudge=.5), .10, z0=-8, z1=1, scale=1.6); YEL = plain('SonVang', (.75, .42, .02), .42, coat=.3, smudge=.5); DARK = plain('ThepDen', (.05, .055, .06), .5, .6, smudge=.5)
# the pool: a steel-lined pit, sheets with welded seams
for i in range(8):
    for j in range(5):
        for s in (-1, 1): bev(box('Tam', (.05, 1.98, 2.18), (s * (PX + .02), 1 + i * 2, PZ + 1.1 + j * 2.2), STEEL), .012, 1)
        if i < 4:
            for y in (-.02, PY + .02): bev(box('Tam', (1.78, .05, 2.18), (-2.7 + i * 1.8, y, PZ + 1.1 + j * 2.2), STEEL), .012, 1)
box('Vo', (.3, PY + 1, 12), (-PX - .2, PY / 2, PZ + 5.4), DARK); box('Vo', (.3, PY + 1, 12), (PX + .2, PY / 2, PZ + 5.4), DARK); box('Vo', (PX * 2 + 1, .3, 12), (0, -.2, PZ + 5.4), DARK); box('Vo', (PX * 2 + 1, .3, 12), (0, PY + .2, PZ + 5.4), DARK); box('Day', (PX * 2 + 1, PY + 1, .3), (0, PY / 2, PZ - .15), DARK)
# the hall
HX, HY0, HY1, HZ = 7.4, -9.0, 27.0, 12.0
for s in (-1, 1):
    box('San', (HX - PX, HY1 - HY0, .3), (s * (HX + PX) / 2, (HY0 + HY1) / 2, -.15), DECK); box('Tuong', (.4, HY1 - HY0, HZ), (s * (HX + .2), (HY0 + HY1) / 2, HZ / 2), WALL)
    for y in range(-6, 27, 6): box('Cot', (.7, .8, HZ), (s * (HX - .1), y, HZ / 2), WALL, .03)
    box('DamRay', (.5, HY1 - HY0, .7), (s * (HX - .45), (HY0 + HY1) / 2, 7.4), DARK, .02)
box('San', (2 * PX, -HY0, .3), (0, HY0 / 2, -.15), DECK); box('San', (2 * PX, HY1 - PY, .3), (0, (HY1 + PY) / 2, -.15), DECK); box('Tuong', (2 * HX, .4, HZ), (0, HY0 - .2, HZ / 2), WALL); box('Tran', (2 * HX + 1, HY1 - HY0, .4), (0, (HY0 + HY1) / 2, HZ + .2), WALL)
for y in range(-6, 27, 3): box('Xa', (2 * HX, .35, .8), (0, y, HZ - .4), WALL, .02)
GX, GW, GH = -1.6, 3.4, 5.4; box('TuongCuoi', (HX + GX - GW / 2, .4, HZ), ((-HX + GX - GW / 2) / 2, HY1 + .2, HZ / 2), WALL); box('TuongCuoi', (HX - GX - GW / 2, .4, HZ), ((HX + GX + GW / 2) / 2, HY1 + .2, HZ / 2), WALL); box('TuongCuoi', (GW, .4, HZ - GH), (GX, HY1 + .2, (HZ + GH) / 2), WALL); box('CanhCua', (GW * .98, .14, GH), (GX + GW * .62, HY1 - .1, GH / 2), YEL, .02)
box('SanNgoai', (60, 40, .1), (0, HY1 + 20.4, -.06), pbr('worn_asphalt', 4, bump=.5)); lamp('AREA', (GX - .3, HY1 + 1.0, GH * .62), (GX, 6, -1), 420 if SHOT != 'be04' else 700, 6000, 2.6, 4.4, volume=1.0)
# kerb, stripes, rail, warning plates
m = bpy.data.materials.new('SocVangDen'); m.use_nodes = True; nt = m.node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s_ = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeNewGeometry').outputs['Position']); q = t.math('FRACT', t.math('MULTIPLY', t.math('ADD', t.math('ADD', s_.outputs[0], s_.outputs[1]), s_.outputs[2]), 1.8)); t.put(b, 'Base Color', t.mix(t.math('GREATER_THAN', q, .5), (.70, .42, .02), (.02, .02, .02))); b.inputs['Roughness'].default_value = .5
for s in (-1, 1): box('Go', (.24, PY + .5, .22), (s * (PX + .14), PY / 2, .11), m, .02)
for y in (-.14, PY + .14): box('Go', (PX * 2 + .5, .24, .22), (0, y, .11), m, .02)
rail = []
for s in (-1, 1):
    rail += [([(s * (PX + .45), -.3, z), (s * (PX + .45), PY + .4, z)], None) for z in (.62, 1.10)] + [([(s * (PX + .45), y, 0), (s * (PX + .45), y, 1.10)], None) for y in [k * 1.62 - .3 for k in range(11)]]
rail += [([(-PX - .45, PY + .4, z), (PX + .45, PY + .4, z)], None) for z in (.62, 1.10)] + [([(x, PY + .4, 0), (x, PY + .4, 1.10)], None) for x in (-2.4, -.8, .8, 2.4)]; tubes('LanCan', rail, .024, YEL, 10)
SG = picture(PA + 'phongxa.png', .4, coat=.3, wear=.15)
for x, y, z, w, r in ((GX + GW * .62, HY1 - .20, 2.5, 1.3, 0), (4.4, HY1 - .05, 2.3, 1.1, 0), (-PX - .43, 9.0, .62, .55, 90)):
    o = mesh('BienPX', [(-w / 2, 0, -w / 2), (w / 2, 0, -w / 2), (w / 2, 0, w / 2), (-w / 2, 0, w / 2)], [(0, 1, 2, 3)], SG, uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.location = (x, y, z); o.rotation_euler = (0, 0, math.radians(r))
# the fuel bridge that spans the pool, stopped where the power left it
YB = 11.6
for y in (YB - .55, YB + .55): box('CauTruc', (2 * PX + 1.5, .16, .42), (0, y, .62), YEL, .02); tubes('LC', [([(-PX - .7, y, z), (PX + .7, y, z)], None) for z in (1.4, 1.85)] + [([(x, y, .8), (x, y, 1.85)], None) for x in (-4, -2, 0, 2, 4)], .02, YEL, 8)
box('SanCau', (2 * PX + 1.4, 1.0, .05), (0, YB, .80), DARK); box('TuDien', (.7, .5, 1.3), (2.2, YB, 1.48), plain('TuXam', (.35, .38, .38), .5, smudge=.5), .02); lathe('CanGap', [(.0, -4.4), (.09, -4.4), (.09, -1.2), (.12, -1.2), (.12, 2.6), (0, 2.6)], STEEL, 24, (-1.0, YB, 0)); box('ToiCau', (.9, .8, .6), (-1.0, YB, 2.7), YEL, .04); tubes('DayCap', [([(-1.0 + dx, YB, 3.0), (-1.0 + dx, YB, 7.6)], None) for dx in (-.1, .1)], .012, DARK, 8)
model('overhead_crane', (0, 17.5, 6.6), 0, 1.16)
# racks full of spent bundles: a square nozzle, four springs and a handle in every cell
def rack(n=6, p=.30):
    V, F, MI = [], [], []
    def q4(a, b, c, d, k): i = len(V); V.extend((a, b, c, d)); F.append((i, i + 1, i + 2, i + 3)); MI.append(k)
    def bx(x0, x1, y0, y1, z0, z1, k):
        q4((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), k); q4((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), k); q4((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), k); q4((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), k); q4((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), k)
    for i in range(n):
        for j in range(n):
            x, y = i * p, j * p; w = .012
            bx(x, x + p, y, y + w, -.9, .10, 0); bx(x, x + w, y, y + p, -.9, .10, 0); q4((x, y, -.30), (x + p, y, -.30), (x + p, y + p, -.30), (x, y + p, -.30), 1)
            a, b_ = x + .045, x + p - .035; c, d = y + .045, y + p - .035; bx(a, b_, c, c + .03, -.06, .02, 0); bx(a, b_, d - .03, d, -.06, .02, 0); bx(a, a + .03, c, d, -.06, .02, 0); bx(b_ - .03, b_, c, d, -.06, .02, 0)
            for u in range(5):
                for v in range(5): cx, cy = a + .042 + u * .032, c + .042 + v * .032; bx(cx - .009, cx + .009, cy - .009, cy + .009, -.32, -.05, 2)
            bx(x + p / 2 - .012, x + p / 2 + .018, c, d, .02, .055, 0)
    me = bpy.data.meshes.new('Gia'); me.from_pydata(V, [], F); me.polygons.foreach_set('material_index', MI); return me
RK = plain('ThepGia', (.10, .11, .12), .4, .7, smudge=.5); GLOW = plain('Sang', (.02, .30, 1.0), .8, emit=11.0); ROD = plain('Thanh', (.02, .26, 1.0), .35, emit=2.6 if SHOT != 'be04' else 1.6); me = rack()
for x_ in (RK, GLOW, ROD): me.materials.append(x_)
for i in range(4):
    for j in range(8):
        if (i, j) in ((3, 0), (0, 7), (1, 7)): continue
        o = put(me, 'Gia'); o.location = (-PX + .10 + i * 1.86, .35 + j * 1.95, TOP - .1); box('Khung', (1.80, 1.80, 2.9), (o.location.x + .9, o.location.y + .9, TOP - 2.35), RK)
BL_ = [lamp('AREA', (0, 8, TOP + .25), (0, 8, 5), 300, None, 7.0, 15.5, volume=.22, spec=.2, color=BLUE), lamp('AREA', (0, 8, LEVEL + .15), (0, 8, 9), 150, None, 7.0, 15.5, volume=.5, spec=0, color=(.03, .16, 1.0))]
# the water itself: a volume that glows where the racks are
W_ = box('KhoiNuoc', (2 * PX - .06, PY - .06, 1.0), (0, PY / 2, .5)); W_.data.transform(Matrix.Translation((0, 0, .5))) if min(v.co.z for v in W_.data.vertices) < -.1 else None; W_.visible_shadow = False
m = bpy.data.materials.new('NuocXanh'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); pz = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeNewGeometry').outputs['Position']).outputs['Z']; g = t.ramp(pz, TOP - .6, TOP + 4.2, 1, 0); g = t.math('POWER', g, 2.2); em = t.math('MULTIPLY', t.math('ADD', g, .015), .075); vv = t('ShaderNodeVolumePrincipled', Color=(.10, .42, 1.0, 1), Density=.055, Anisotropy=.3, Emission_Color=(*BLUE, 1), Emission_Strength=em); nt.links.new(vv.outputs[0], t('ShaderNodeOutputMaterial').inputs['Volume']); W_.data.materials.append(m); W_.location.z = PZ; W_.scale.z = LEVEL - PZ
MS = surface(chop=dict(be01=.03, be03=.05).get(SHOT, .10), speed=1.0 if SHOT == 'be01' else 2.6, foam=.75 if SHOT == 'be03' else 0)
for i, y in enumerate((1.6, 6.4, 13.6)): lamp('SPOT', (5.6, y, 7.2), (4.6, y + .4, 0), 0, 4000, .1, angle=70)
lamp('AREA', (0, 6, 6.2), (0, 6, 0), dict(be01=520, be02=200, be03=420, be04=700)[SHOT], 5600, 9, 20, volume=.25, spec=.3)
if SHOT == 'be01':
    sheet('Nuoc', -PX, PX, 0, PY, LEVEL, MS); motes((0, 14, 3), (10, 20, 6), 500, (.002, .005), drift=.05); shot('push', 24, None, (-1.9, -1.5, 3.3), (.5, 11, -1.3), .75, ease=.1)
elif SHOT == 'be02':
    sheet('Nuoc', -PX, PX, 0, PY, LEVEL, MS); motes((0, 7, -5), (6, 13, 5), 420, (.002, .006), color=(.5, .8, 1), drift=.08); shot('crane', 32, 4.0, (-2.5, 1.0, -2.6), (.2, 5.4, -7.6), -2.4, focus=(0, 5, -7), ease=.06)
elif SHOT == 'be03':
    V, F = grid(-PX, PX, 2.5, 13, 210, 300, lambda x, y: (x, y, 0)); o = mesh('NuocSoi', V, F, MS, True); o.location.z = LEVEL; o.visible_shadow = False; rn = random.Random(4)
    for k, (sz, st, vz) in enumerate(((.62, .16, 1.5), (.21, .075, 1.3), (.09, .022, 1.0))):
        tx = bpy.data.textures.new('Soi%d' % k, 'CLOUDS'); tx.noise_scale = sz; tx.noise_depth = 1; em_ = put(None, 'Loi%d' % k); keys(em_, 'location', [(0, (0, 0, 0)), (SEC, (.3, .2, vz * SEC))], ease=0); d_ = o.modifiers.new('soi', 'DISPLACE'); d_.texture = tx; d_.texture_coords = 'OBJECT'; d_.texture_coords_object = em_; d_.strength = st * 1.6; d_.mid_level = .5
    bm_ = surface('MatBong', chop=.02, foam=.32) if SHOT == 'be03' else MS
    if SHOT == 'be03': next(q for q in bm_.node_tree.nodes if q.type == 'FRESNEL').inputs['IOR'].default_value = 1.10
    ico = lathe('Bong', [(1.0, -.25), (.97, .0), (.86, .30), (.66, .52), (.40, .66), (.16, .72), (0, .73)], bm_, 28); ico.hide_render = True
    lamp('AREA', (0, 7, LEVEL - 1.6), (0, 7, 5), 700, None, 6.5, 11, volume=.6, spec=0, color=(.03, .28, 1.0)); lamp('AREA', (2.5, 13.5, 4.5), (0, 6, 0), 330, 6200, 2.4, 2, volume=2.6, spec=.10)
    for i in range(560):
        y = 2.9 + 8 * rn.random() ** 1.5; x = rn.uniform(-3.4, 3.4); r = rn.uniform(.018, .085) * (1 + .07 * y); o = put(ico.data, 'Bong'); o.visible_shadow = False; o.location = (x, y, LEVEL + rn.uniform(-.05, .0)); t0 = rn.uniform(-.5, SEC); 
        while t0 < SEC:
            up = rn.uniform(.10, .22); hold = rn.uniform(.05, .30)
            for tt, s in ((t0, .001), (t0 + up * .5, r * .7), (t0 + up, r), (t0 + up + hold, r * 1.12), (t0 + up + hold + .034, .001)):
                o.scale = (s, s, s * rn.uniform(.8, 1.1)); o.keyframe_insert('scale', frame=1 + tt * FPS)
            t0 += up + hold + rn.uniform(.1, .7)
    for i in range(12): splash((rn.uniform(-2.4, 2.6), rn.uniform(3.6, 7.5), LEVEL), rn.uniform(-.2, SEC - .3), r=.30, height=.42, n=10, drops=22, drop=(.0012, .0035), color=(.45, .75, 1.0), seed=i)
    for i, (x, y) in enumerate(((-1.6, 7), (1.6, 8.5), (-.6, 11))): steam((x, y, LEVEL - .1), 3.4, .55, 1.25, 2.4, (.75, .88, 1.0), speed=.9, lean=(.3, 0), swirl=2.0)
    shot('truck', 50, 2.8, (-2.4, .3, 1.15), (.4, 7.0, -.75), .55, focus=(0, 5.0, LEVEL), ease=.06)
else:
    L0, L1 = -1.2, -8.7; o = sheet('Nuoc', -PX, PX, 0, PY, L0, MS); lv = [(0, L0), (SEC, L1)]; keys(o, 'location', [(t_, (0, 0, z)) for t_, z in lv], ease=.04); keys(W_, 'scale', [(t_, (1, 1, z - PZ)) for t_, z in lv], ease=.04)
    keys(BL_[1], 'location', [(t_, (0, 8, z + .15)) for t_, z in lv], ease=.04); knob(BL_[1].data, 'energy', [(0, 150), (SEC * .55, 110), (SEC * .85, 15), (SEC, 0)]); knob(BL_[0].data, 'energy', [(0, 300), (SEC * .6, 260), (SEC * .86, 40), (SEC, 10)])
    GA = picture(PA + 'thuoc_nuoc.png', .45, wear=.25); mesh('ThuocNuoc', [(.7, PY - .035, PZ), (1.7, PY - .035, PZ), (1.7, PY - .035, 0), (.7, PY - .035, 0)], [(0, 1, 2, 3)], GA, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    es = GLOW.node_tree.nodes; bs = next(n for n in es if n.type == 'BSDF_PRINCIPLED'); knob(bs.inputs['Emission Strength'], 'default_value', [(0, 11.0), (SEC * .8, 9.0), (SEC * .95, 1.0)])
    lamp('AREA', (0, 10.5, 7), (0, 13, -8), 420, 6500, 5, 5, volume=.3); rb = next(n for n in ROD.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); knob(rb.inputs['Emission Strength'], 'default_value', [(0, 1.6), (SEC * .8, 1.4), (SEC * .95, .12)])
    for i, (x, y) in enumerate(((-2.0, 11), (2.4, 10), (-.8, 13.5))): steam((x, y, -7.4), 7.0, .7, 1.3, .40, (.8, .88, .95), speed=1.0, lean=(.3, 0), swirl=2.0)
    shot('static', 28, None, (-2.6, 1.6, 1.9), (.9, 14.4, -5.0))
for o in bpy.data.objects:
    if MS.name in [s.name for s in o.material_slots]: o.visible_shadow = False
done(OUT, 1024, 512)
