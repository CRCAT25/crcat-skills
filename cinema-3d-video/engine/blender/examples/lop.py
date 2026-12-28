# Two cities between two rocks: lop01 (Hà Nội and New York pressed into one thin layer of ground). blender -b -P lop.py -- blender/out/lop01.blend 4.52
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
start(32); R = random.Random(7); HERE = __file__.rsplit('/', 1)[0]; src_ = open(HERE + '/dat.py').read(); exec(src_[src_.index('soil = lambda'):src_.index('def over')])
light('day', SUNNY, rot=182 - 236, elev=34, azim=236, sun=8.5, k=4700, sky=.75, fill=.5, fog=0, air=False, exposure=.10, soft=.8)
NF = int(SEC * 60) + 2; tt = np.arange(NF + 60) / 60.0
G = np.interp(tt, [0, .70, 1.10, 1.50, 1.80, 1.98, 2.20, 2.42, 2.62, 2.80, 3.10, 9], [34, 34, 27, 20.8, 16.6, 15.0, 10.0, 4.6, 1.5, .62, .40, .36]); ker = np.hanning(15); G = np.convolve(np.pad(G, 7, 'edge'), ker / ker.sum(), 'valid'); gap = lambda t: np.interp(t, tt, G)

# ---- what the rock does to a building: every point sinks with the roof, floors slide out of line
ng = bpy.data.node_groups.new('Ep', 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = T(ng); gi, go = t('NodeGroupInput'), t('NodeGroupOutput')
gp = t('ShaderNodeValue'); knob(gp.outputs[0], 'default_value', [(f / 60, float(gap(f / 60))) for f in range(NF)]); at = lambda n: t('GeometryNodeInputNamedAttribute', dict(data_type='FLOAT'), Name=n).outputs[0]
pos = t('GeometryNodeInputPosition').outputs[0]; sp = t('ShaderNodeSeparateXYZ', Vector=pos); x_, y_, z_ = sp.outputs[0], sp.outputs[1], sp.outputs[2]; H_, S_ = at('cao'), at('hat'); g_ = t.math('MINIMUM', gp.outputs[0], H_); cr = t.math('SUBTRACT', 1.0, t.math('DIVIDE', g_, H_), clamp=True); u_ = t.math('DIVIDE', z_, H_)
def wob(k): return t.math('SUBTRACT', t('ShaderNodeTexNoise', dict(noise_dimensions='2D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('MULTIPLY', u_, 5.5), Y=t.math('ADD', t.math('MULTIPLY', S_, 3.7), k)).outputs[0], Scale=1.0, Detail=1.0).outputs[0], .5)
n3 = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeTexNoise', Vector=pos, Scale=1.3, Detail=2.0).outputs[1]); am = t.math('MULTIPLY', t.math('POWER', cr, .6), 3.4); jit = lambda i, k: t.math('MULTIPLY', t.math('MULTIPLY', t.math('SUBTRACT', n3.outputs[i], .5), cr), k)
X2 = t.math('ADD', t.math('ADD', x_, t.math('MULTIPLY', am, wob(0.0))), jit(0, 1.6)); Y2 = t.math('MAXIMUM', t.math('ADD', t.math('ADD', y_, t.math('MULTIPLY', am, wob(40.0))), jit(1, 1.6)), .42); Z2 = t.math('MAXIMUM', t.math('MINIMUM', t.math('ADD', t.math('MULTIPLY', g_, u_), jit(2, 1.4)), t.math('SUBTRACT', gp.outputs[0], .02)), t.math('MINIMUM', z_, 0.0))
sn = t('GeometryNodeSetPosition', Geometry=gi.outputs[0], Position=t('ShaderNodeCombineXYZ', X=X2, Y=Y2, Z=Z2).outputs[0]); ng.links.new(sn.outputs[0], go.inputs[0])
def press(o):
    v = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', v); z = v[2::3]; paintv(o, 'cao', z * 0 + max(float(z.max()), .05)); paintv(o, 'hat', z * 0 + R.random() * 50); m = o.modifiers.new('Ep', 'NODES'); m.node_group = ng; return o
def stand(src, x, y, s=1.0, rot=0):
    me = src.data.copy(); me.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4) @ src.matrix_world); o = bpy.data.objects.new('Nha', me); bpy.context.scene.collection.objects.link(o); return press(o)

# ---- buildings
def facade(name, wall, glass, sx, sz, fw=.55, fh=.60, rough=.8, gr=.10, metal=0.0):
    m = plain(name, wall, rough); nt = m.node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); q = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeAttribute', dict(attribute_name='uvw')).outputs['Vector']); a, z = t.math('DIVIDE', q.outputs[0], sx), t.math('DIVIDE', q.outputs[1], sz)
    inn = lambda v, w: t.math('LESS_THAN', t.math('ABSOLUTE', t.math('SUBTRACT', t.math('FRACT', v), .5)), w / 2); w = t.math('MULTIPLY', inn(a, fw), inn(z, fh)); rn = t('ShaderNodeTexWhiteNoise', dict(noise_dimensions='3D'), Vector=t('ShaderNodeCombineXYZ', X=t.math('FLOOR', a), Y=t.math('FLOOR', z), Z=q.outputs[2]).outputs[0]).outputs[0]
    gn_ = t('ShaderNodeTexNoise', Vector=t('ShaderNodeNewGeometry').outputs['Position'], Scale=.8, Detail=5.0).outputs[0]; wc = t.mix(t.ramp(gn_, .3, .7), tuple(c * .72 for c in wall), wall); t.put(b, 'Base Color', t.mix(w, wc, t.mix(rn, tuple(c * .35 for c in glass), glass))); t.put(b, 'Roughness', t.fmix(w, rough, gr)); t.put(b, 'Metallic', t.math('MULTIPLY', w, metal)); return m
def tower(tiers, mat, x, y, rot=0, cap=None):
    V, F, Q, n0 = [], [], [], 0; sd = R.random() * 20
    for w0, d0, z0, w1, d1, z1 in tiers:
        n = max(2, int((z1 - z0) / .3) + 1); k = np.linspace(0, 1, n)[:, None]; s = np.linspace(-.5, .5, 5)[None]; W_, D_ = w0 + (w1 - w0) * k, d0 + (d1 - d0) * k; Z_ = np.broadcast_to(z0 + (z1 - z0) * k, (n, 5))
        for i in range(4):
            a = s * (D_ if i % 2 else W_); f = np.broadcast_to((W_ if i % 2 else D_) / 2, a.shape); X, Y = ((a, -f), (f, a), (-a, f), (-f, -a))[i]; V.append(np.stack([X, Y, Z_], -1).reshape(-1, 3)); Q.append(np.stack([a + i * 40, Z_, Z_ * 0 + sd], -1).reshape(-1, 3)); F += [tuple(n0 + j for j in f_) for f_ in quads(n, 5)]; n0 += n * 5
        X, Y = np.meshgrid(np.array([-.5, .5]) * w1, np.array([-.5, .5]) * d1); V.append(np.stack([X, Y, X * 0 + z1], -1).reshape(-1, 3)); Q.append(np.zeros((4, 3))); F += [tuple(n0 + j for j in f_) for f_ in quads(2, 2)]; n0 += 4
    v = np.concatenate(V); r = math.radians(rot); v = np.stack([x + v[:, 0] * math.cos(r) - v[:, 1] * math.sin(r), y + v[:, 0] * math.sin(r) + v[:, 1] * math.cos(r), v[:, 2]], -1); o = mesh('Thap', v.tolist(), F, mat, False); a = o.data.attributes.new('uvw', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.concatenate(Q).astype('f').ravel()); return press(o)
B_ = lambda w, d, z0, z1: (w, d, z0, w, d, z1)
stone, brick, glass, grey, dark, white = facade('DaVoi', (.50, .43, .33), (.07, .09, .11), .30, .42), facade('Gach', (.30, .115, .065), (.10, .12, .14), .36, .46, .42, .55), facade('Kinh', (.05, .07, .09), (.34, .52, .66), .34, .40, .90, .86, .4, .06, .55), facade('BeTong', (.34, .34, .33), (.10, .14, .17), .34, .40, .62, .55), facade('KinhToi', (.03, .035, .04), (.11, .16, .20), .30, .38, .86, .80, .4, .06, .5), facade('Trang', (.70, .69, .66), (.06, .08, .10), .42, .42, .62, .62)
steel = plain('Thep', (.55, .56, .57), .30, metal=.9)
# New York
tower([B_(5.0, 3.4, 0, 1.0), B_(4.2, 2.8, 1.0, 2.6), B_(3.3, 2.2, 2.6, 8.4), B_(2.7, 1.9, 8.4, 9.9), B_(2.1, 1.5, 9.9, 10.7)], stone, 10.6, 8.6); tower([(.95, .95, 10.7, .80, .80, 11.9), (.60, .60, 11.9, .30, .30, 12.5), (.12, .12, 12.5, .05, .05, 14.4)], steel, 10.6, 8.6)
tower([B_(3.2, 3.2, 0, 1.6), B_(2.5, 2.5, 1.6, 7.4), B_(2.1, 2.1, 7.4, 8.9)], white, 18.0, 9.6); tower([(2.0, 2.0, 8.9, 1.75, 1.75, 9.6), (1.75, 1.75, 9.6, 1.25, 1.25, 10.3), (1.25, 1.25, 10.3, .70, .70, 10.9), (.70, .70, 10.9, .25, .25, 11.6), (.10, .10, 11.6, .03, .03, 13.2)], steel, 18.0, 9.6)
tower([B_(3.1, 3.1, 0, 1.3), (3.1, 3.1, 1.3, 2.1, 2.1, 13.0)], glass, 23.2, 14.0); tower([(.6, .6, 13.0, .5, .5, 13.3), (.10, .10, 13.3, .04, .04, 16.2)], steel, 23.2, 14.0); tower([B_(1.25, 1.25, 0, 12.2)], white, 6.4, 15.0)
for i in range(30):
    x, y = 3.8 + (i % 10) * 2.45 + R.uniform(-.3, .3), (3.0, 12.4, 19.0)[i // 10] + R.uniform(-.5, .5); h = (R.uniform(1.9, 4.4), R.uniform(3.6, 8.2), R.uniform(5, 10.5))[i // 10]; w, d = R.uniform(1.6, 2.25), R.uniform(1.7, 2.6)
    if i < 10 and 13.2 < x < 16.4: continue
    if i // 10 == 1 and min(abs(x - q) for q in (10.6, 18.0, 23.2)) < 2.2: continue
    tower([B_(w, d, 0, h * .7), B_(w * .8, d * .8, h * .7, h)] if i % 3 else [B_(w, d, 0, h)], (brick, stone, grey, brick, dark, stone, white, glass)[R.randrange(8)] if i >= 10 else (brick, stone, brick, grey)[i % 4], x, y)
    if i < 20 and i % 2: tw = lathe('BonNuoc', [(0, h + .30), (.20, h + .30), (.20, h + .72), (.23, h + .72), (.01, h + .98)], plain('GoBon', (.20, .12, .07), .85), 14, (x + .3, y, 0)); press(to_mesh(tw) or tw)
vd = plain('DongXanh', (.20, .42, .35), .72, bump=.2); X0, Y0 = 14.9, 2.9; tower([B_(1.9, 1.9, 0, .30), (1.35, 1.35, .30, 1.05, 1.05, 1.75), B_(1.25, 1.25, 1.75, 1.92)], stone, X0, Y0)
def lady():
    a = np.arange(48) * 2 * math.pi / 48; prof = [(.40, 0), (.41, .15), (.37, .60), (.33, 1.05), (.27, 1.42), (.30, 1.72), (.28, 1.92), (.12, 2.03), (.09, 2.12)]; V = [(r * (1 + (.10 if z < 1.5 else .03) * math.sin(q * 9 + z * 1.2)) * math.cos(q), r * .78 * (1 + (.10 if z < 1.5 else .03) * math.sin(q * 9 + z * 1.2)) * math.sin(q), z) for r, z in prof for q in a]; F = [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(len(prof) - 1) for j in range(48)]; mesh('Ao', V, F, vd, True)
    lathe('Dau', [(.001, 2.06), (.10, 2.10), (.145, 2.24), (.13, 2.38), (.06, 2.46), (.001, 2.48)], vd, 24); tube('Tay', [(-.24, 0, 1.80), (-.34, -.02, 2.10), (-.36, -.02, 2.50), (-.36, -.02, 2.86)], .075, vd); lathe('Duoc', [(.03, 2.84), (.05, 2.98), (.13, 3.06), (.13, 3.10), (.02, 3.12)], vd, 20, (-.36, -.02, 0)); lathe('Lua', [(.001, 3.10), (.09, 3.18), (.07, 3.30), (.001, 3.46)], plain('Vang', (.75, .48, .12), .25, metal=.9), 16, (-.36, -.02, 0)); tube('TayTrai', [(.24, 0, 1.80), (.33, -.08, 1.52), (.24, -.22, 1.38)], .07, vd); box('Bia', (.26, .07, .40), (.20, -.27, 1.48), vd, .01, (12, 0, 14))
    for i in range(7): q = math.radians(-66 + i * 22); tube('Tia%d' % i, [(math.sin(q) * .13, -.02, 2.36 + math.cos(q) * .06), (math.sin(q) * .40, -.02, 2.38 + math.cos(q) * .34)], .017, vd, rad=[1.0, .15])
ld = stand(fuse(lady, 'TuDo'), X0, Y0, 1.28); v = np.empty(len(ld.data.vertices) * 3, 'f'); ld.data.vertices.foreach_get('co', v); v[2::3] += 1.92; ld.data.vertices.foreach_set('co', v); ld.data.attributes['cao'].data.foreach_set('value', v[2::3] * 0 + float(v[2::3].max()))
# Hà Nội
KN = [fuse(lambda f=f, w=w, p=p, s=s, d=d: tube_house(age=.22, w=w, d=8.0, floors=f, paint=p, seed=s + 3, number=False, tank=True, tex='yellow_plaster' if s % 2 == 0 else 'white_plaster_02'), 'Ong%d' % s) for s, (f, w, p, d) in enumerate(((4, 4.0, (1.0, .84, .52), 0), (6, 4.2, (.66, .82, .76), 0), (3, 4.6, (1.0, .72, .56), 0), (5, 4.0, (.90, .90, .90), 0), (7, 4.4, (.98, .88, .66), 0)))]
x = -25.6; i = 0
while x < -3.2:
    if -11.6 < x < -8.0: x += .3; continue
    s = R.uniform(.38, .43); stand(KN[(0, 3, 1, 2, 4, 0, 1, 3, 2, 4)[i % 10]], x, 2.2 + R.uniform(-.15, .2), s); x += 4.45 * s; i += 1
for j, y in enumerate((8.6, 14.0)):
    x = -26 + j * .7
    while x < -3.0: s = R.uniform(.46, .60) + j * .10; stand(KN[(1, 4, 3, 4, 1, 0)[R.randrange(6)]], x, y + R.uniform(-.5, .5), s, R.uniform(-2, 2)); x += 4.5 * s
tower([(2.6, 1.9, 0, 2.3, 1.6, 11.6)], glass, -19.4, 20.5, 8); tower([(2.0, 1.7, 0, 1.8, 1.5, 9.2)], glass, -15.9, 21.0, 8); tower([B_(2.2, 2.2, 0, 8.4), B_(1.5, 1.5, 8.4, 10.1)], grey, -6.6, 20.0)
def rua():                                                                                              # Tháp Rùa
    st = pbr('worn_mossy_plasterwall', 2.4, (1.15, 1.08, .94), moss=.25); hole = plain('Toi', (.012, .011, .010), .95); z = .35; box('Dao', (4.6, 3.4, .35), (0, 0, .17), pbr('rock_pitted_mossy', 1.6, (.9, .9, .85)), .06)
    for (w, d, h, na, aw, ah) in ((3.1, 2.2, 1.25, 3, .56, .84), (2.35, 1.6, 1.0, 3, .40, .62), (1.5, 1.1, .85, 1, .36, .50)):
        box('Tang', (w, d, h), (0, 0, z + h / 2), st, .02); box('Mai', (w + .24, d + .24, .10), (0, 0, z + h), st, .03); box('Go', (w + .12, d + .12, .07), (0, 0, z + .05), st, .02)
        for sx, sy, W_, n in ((0, -1, w, na), (-1, 0, d, 2 if na > 1 else 1), (1, 0, d, 2 if na > 1 else 1)):
            for i in range(n):
                c_ = (i - (n - 1) / 2) * W_ / n * .92; pts = [(-aw / 2, .12), (aw / 2, .12)] + [(aw / 2 * math.cos(q), ah - aw / 2 + .12 + aw / 2 * math.sin(q) * 1.15) for q in np.linspace(0, math.pi, 13)]; P_ = [((c_ + a, -d / 2 - .012, z + b) if sy else (sx * (w / 2 + .012), c_ + a, z + b)) for a, b in pts]; mesh('Vom', P_, [tuple(range(len(P_)))], hole, False)
        z += h + .06
    w, d = 1.75, 1.35; mesh('Noc', [(-w / 2, -d / 2, z + .10), (w / 2, -d / 2, z + .10), (w / 2, d / 2, z + .10), (-w / 2, d / 2, z + .10), (-.34, 0, z + .62), (.34, 0, z + .62)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)], st, False)
stand(fuse(rua, 'ThapRua'), -9.6, 2.5, 1.12)
tr = light_tree(); lit_up(tr, .5, (.80, 1.0, .58), 1.0, 1.2)
for x, s in ((-12.0, .30), (-7.1, .34), (-3.9, .26), (-18.6, .24), (-22.8, .26), (4.4, .22), (8.0, .24), (12.6, .30), (17.6, .30), (21.8, .24)):
    for q in list(tr.objects): stand(q, x, 1.35 + R.uniform(-.1, .25), s, R.uniform(0, 360))

# ---- the two rocks
X, Z = np.meshgrid(np.arange(-46, 46.1, .28), np.linspace(-17, 0, 130)); De = -Z + .30 * fb(X * .06, Z * .3, seed=4); C, r_ = layers(De, [(0, (.36, .315, .25), .10), (1.1, (.24, .165, .10), -.06), (1.9, (.30, .25, .19), .06), (3.6, (.155, .105, .065), -.05), (4.3, (.27, .185, .115), .08), (6.6, (.19, .15, .115), -.03), (7.8, (.30, .20, .12), .07), (10.4, (.16, .11, .075), -.06), (12, (.25, .18, .12), .03), (40, (.25, .18, .12), .03)])
tint(field('Duoi', X, -r_ * 1.6 - .16 * fb(X * .35, Z * 1.6, seed=2) - .05 * gn(X * 2.2, Z * 4.0, seed=6), Z, soil(3.4, bump=1.3)), (C.mean(-1, keepdims=True) * .16 + C * .84) * .88)
ys = np.concatenate([np.linspace(0, 30, 40), np.geomspace(32, 1400, 26)]); Xa, Ya = np.meshgrid(np.concatenate([[-1500, -600, -250, -110, -66], np.arange(-46, 46.1, 1.2), [66, 110, 250, 600, 1500]]), ys); field('San', Xa, Ya, .03 * fb(Xa * .3, Ya * .3, seed=8) * (Ya < 40) - .02, pbr('concrete_floor_damaged_01', 5.0, (2.1, 2.1, 2.05), bump=.7))
E_ = put(None, 'Tren'); X, Z = np.meshgrid(np.arange(-46, 46.1, .28), np.linspace(0, 30, 200)); De = Z + .35 * fb(X * .05, Z * .25, seed=14); C, r_ = layers(De, [(0, (.33, .175, .080), .06), (1.6, (.22, .125, .070), -.05), (2.5, (.36, .265, .165), .08), (4.4, (.165, .120, .085), -.06), (5.4, (.30, .175, .090), .05), (7.6, (.35, .30, .23), .09), (9.3, (.20, .125, .075), -.05), (11, (.30, .19, .11), .04), (15, (.18, .13, .09), -.04), (17, (.32, .24, .16), .06), (60, (.32, .24, .16), .06)])
f1 = tint(field('TrenMat', X, -r_ * 1.6 - .18 * fb(X * .35, Z * 1.6, seed=22) - .05 * gn(X * 2.2, Z * 4.0, seed=26), Z, soil(3.4, bump=1.3)), (C.mean(-1, keepdims=True) * .16 + C * .84) * .88)
# its underside, torn out of the ground: lumps, hanging roots, crumbs that keep falling
def under(name, x):
    X, Y = np.meshgrid(x, np.concatenate([np.linspace(-.1, 8, 42), np.linspace(8.3, 124, 250)])); lim = 96 + 12 * fb(X * .035, X * 0, seed=41) + 5 * gn(X * .22, Y * .05, seed=42); n_ = fb(X * .10, Y * .10, seed=43); k_ = ss(Y, 1.0, 9)
    z = .22 * np.abs(fb(X * .3, Y * .3, seed=31)) + .10 * np.abs(gn(X * 1.5, Y * 1.5, seed=32)) - k_ * (1.5 * ss(n_, -.05, .55) + .55 * np.abs(fb(X * .42, Y * .42, seed=44)) + .16 * gn(X * 1.4, Y * 1.4, seed=45)) + 26 * ss(Y - lim, -4, 14) ** 1.3
    a = ss(fb(X * .16, Y * .12, seed=46), -.35, .35)[..., None]; b = ss(fb(X * .5, Y * .5, seed=47), .12, .40)[..., None]; C = (np.array((.44, .255, .140)) * a + np.array((.235, .150, .095)) * (1 - a)) * (1 - b) + np.array((.40, .345, .27)) * b
    return tint(field(name, X, Y, z, soil(3.0, bump=1.6), True), C * (1 + .25 * gn(X * 2.1, Y * 2.1, seed=48))[..., None])
f2 = under('TrenDuoi', np.arange(-46, 46.1, .4)); f3, f4 = under('TrenTrai', np.arange(-124, -45.9, 1.0)), under('TrenPhai', np.arange(46, 124.1, 1.0)); rh = random.Random(12); Rt = []; tex_ = pbr('brown_mud_03', 1.2, (.80, .62, .46), bump=1.0)
for i in range(190):
    y = 3 + 88 * rh.random() ** .8; x = rh.uniform(-.62, .62) * (43 + y); p = Vector((x, y, .5)); d = Vector((rh.gauss(0, .5), rh.gauss(0, .5), -1)); n = rh.randint(7, 15); r0 = rh.uniform(.025, .085) * (.6 + y / 90); q = [p.copy()]
    for k in range(n): d = (d + Vector((rh.gauss(0, .42), rh.gauss(0, .42), -.22))).normalized(); p = p + d * (.16 + .0055 * y); q.append(p.copy())
    Rt.append((q, [r0 * (1 - k / (n + 1)) ** .8 for k in range(n + 1)]))
f5 = tubes('ReTreo', Rt, 1.0, tex_, 6)
for o in (f1, f2, f3, f4, f5): o.parent = E_
f3.visible_shadow = f4.visible_shadow = f5.visible_shadow = False; bake(E_, lambda t_: ((0, 0, float(gap(t_))), (0, 0, 0)), 60)
def crumb(i, t):
    rn = random.Random(i * 31 + 5); t0 = rn.uniform(-1.2, 2.3); y = 4 + 80 * rn.random(); x = rn.uniform(-.6, .6) * (43 + y); u = t - t0; z = float(gap(max(t0, 0))) - .8 - 4.9 * u * u; return (x + .3 * u, y, z), (.3, 0, -9.8 * u), (.03 + .10 * rn.random() ** 2) * (.6 + y / 80) if u > 0 and z > .2 else 0
drops('DatRoi', crumb, 520, tex_, 60, .010)
up_l = lamp('AREA', (0, 26, 1.5), (0, 26, 30), 0, 4300, 90, 80, volume=0, spec=0); knob(up_l.data, 'energy', [(0, 26000), (2.1, 26000), (2.45, 0)]); link_light(up_l, [f2, f3, f4, f5], only=True)

# ---- what is left of both: a seam of rubble
xs = np.concatenate([np.arange(-46, -14, .5), np.arange(-14, 6, .12), np.arange(6, 46.1, .5)]); q = np.linspace(0, 1, 9)[:, None]; XX = np.broadcast_to(xs, (9, len(xs))); base_ = -.045 - .09 * fb(XX * 1.6, q * 1.4, seed=5) - .05 * gn(XX * 6, q * 5, seed=6); V_ = np.empty((NF, 9, len(xs), 3), 'f'); up_ = np.interp(tt[:NF], [0, 2.02, 2.30, 2.50, 9], [0, 0, 1.1, 3.0, 3.0]); wv = .75 + .5 * fb(xs * .35, xs * 0, seed=9)
for f in range(NF): V_[f, ..., 0] = XX; V_[f, ..., 1] = base_; V_[f, ..., 2] = np.minimum(up_[f] * wv, gap(f / 60) + .03) * q - .01
sm = pbr('concrete_floor_damaged_01', .9, (1.5, 1.45, 1.4), bump=1.6); nt = sm.node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); vo = t('ShaderNodeTexVoronoi', Vector=t('ShaderNodeNewGeometry').outputs['Position'], Scale=9.0); rc = t('ShaderNodeSeparateXYZ', Vector=vo.outputs['Color']); s0 = b.inputs['Base Color'].links[0].from_socket
t.put(b, 'Base Color', t.mix(t.math('MULTIPLY', t.ramp(vo.outputs['Distance'], .30, .42, 1.0, 0.0), t.math('GREATER_THAN', rc.outputs[0], .55)), s0, t.mix(t.math('GREATER_THAN', rc.outputs[1], .72), (.36, .35, .33), (.40, .13, .07)))); cached('Vun', V_.reshape(NF, -1, 3), quads(9, len(xs)), sm, 60)
O_ = np.array([(a * k, b * j, c * l) for k in (-1, 1) for j in (-1, 1) for l in (-1, 1) for a, b, c in ((1, .62, .62), (.62, 1, .62), (.62, .62, 1))], 'f'); rq = np.random.RandomState(5)
def _cv():
    q = lambda k, j, l: (((k > 0) * 4 + (j > 0) * 2 + (l > 0)) * 3); F = [tuple(q(k, j, l) + i for i in ((0, 1, 2) if k * j * l > 0 else (0, 2, 1))) for k in (-1, 1) for j in (-1, 1) for l in (-1, 1)]
    ring = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for s_ in (-1, 1): r_ = ring if s_ > 0 else ring[::-1]; F += [tuple(q(s_, a, b) for a, b in r_), tuple(q(b, s_, a) + 1 for a, b in r_), tuple(q(a, b, s_) + 2 for a, b in r_)]
    for a in (-1, 1):
        for b in (-1, 1):
            w = 1 if a * b > 0 else -1; o = lambda l: l[::w]; F += [o((q(a, b, -1), q(a, b, -1) + 1, q(a, b, 1) + 1, q(a, b, 1))), o((q(-1, a, b) + 1, q(-1, a, b) + 2, q(1, a, b) + 2, q(1, a, b) + 1)), o((q(b, -1, a) + 2, q(b, -1, a), q(b, 1, a), q(b, 1, a) + 2))]
    return F
CV = _cv()
def chips(name, n, mat, kind):
    ax = rq.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; sp = rq.uniform(-9, 9, n); ph = rq.uniform(0, 6.28, n); siz = (.018 + .14 * rq.random((n, 1)) ** 2.4 if kind else .03 + .17 * rq.random((n, 1)) ** 1.6) * rq.uniform(.5, 1.15, (n, 3)); L_ = O_[None] * siz[:, None] * rq.uniform(.7, 1.2, (n, len(O_), 1)); A_ = np.empty((NF, n, len(O_), 3), 'f')
    side = rq.random(n) < .5; x0 = np.where(side, rq.uniform(-26, -3, n), rq.uniform(3, 26, n)); t0 = 1.95 + rq.random(n) ** .7 * .85; z0 = (1 - .75 * rq.random(n) ** 2) * gap(t0) * .97; v0 = np.stack([rq.normal(0, 1.6, n), -rq.uniform(1.0, 7.5, n), rq.uniform(-1.0, 4.5, n)], -1)
    if kind: x0 = np.where(rq.random(n) < .75, rq.uniform(-12, 3, n), rq.uniform(-26, 26, n)); zq = rq.uniform(.06, .94, n); t0 = rq.uniform(2.25, 2.7, n); y0 = rq.uniform(-.13, .015, n)
    for f in range(NF):
        t_ = f / 60; d = np.maximum(t_ - t0, 0); an = ph + (0 if kind else 1) * sp * d; c_, s_ = np.cos(an)[:, None, None], np.sin(an)[:, None, None]; k_ = ax[:, None]; R_ = L_ * c_ + np.cross(np.broadcast_to(k_, L_.shape), L_) * s_ + k_ * (L_ * k_).sum(-1, keepdims=True) * (1 - c_)
        p = np.stack([x0, y0, zq * gap(t_)], -1) if kind else np.stack([x0, .25 + 0 * x0, z0], -1) + v0 * d[:, None] + np.array((0, 0, -4.9)) * d[:, None] ** 2; A_[f] = p[:, None] + R_ * (np.clip((t_ - t0) / .12, 0, 1) if kind else (t_ > t0) * 1.0)[:, None, None]
    n8 = len(O_); return cached(name, A_.reshape(NF, -1, 3), [tuple(i * n8 + j for j in f_) for i in range(n) for f_ in CV], mat, 60, False)
mc, mb, mg, md = pbr('concrete_floor_damaged_01', .45, (3.4, 3.7, 4.6), bump=1.4), pbr('red_laterite_soil_stones', .40, (2.0, 1.9, 2.0), bump=1.2), plain('VunKinh', (.20, .27, .28), .15, coat=.5), pbr('brown_mud_03', .40, (1.8, 1.75, 1.7), bump=1.4)
for i, (m, a, b_) in enumerate(((mc, 420, 900), (mb, 160, 300), (mg, 60, 90), (md, 260, 900))): chips('Roi%d' % i, a, m, 0); chips('Ket%d' % i, b_, m, 1)
box('BuiVo', (64, 7.0, 7.0), (0, -3.3, 1.9), None); du = bpy.data.materials.new('BuiEp'); du.use_nodes = True; nt = du.node_tree; nt.nodes.clear(); t = T(nt); ou = t('ShaderNodeOutputMaterial'); ps_ = t('ShaderNodeNewGeometry').outputs['Position']; q = t('ShaderNodeSeparateXYZ', Vector=ps_)
tm = t('ShaderNodeValue'); knob(tm.outputs[0], 'default_value', [(f / 60, f / 60) for f in range(0, NF, 2)]); ag = t.math('SUBTRACT', tm.outputs[0], 2.16); mv = t('ShaderNodeCombineXYZ', X=q.outputs[0], Y=t.math('ADD', q.outputs[1], t.math('MULTIPLY', ag, 2.2)), Z=t.math('SUBTRACT', q.outputs[2], t.math('MULTIPLY', ag, .9)))
no = t('ShaderNodeTexNoise', Vector=mv, Scale=.42, Detail=5.0, Roughness=.62, Distortion=.4).outputs[0]; rch = t.ramp(ag, 0, .75, .5, 5.2); dn = t.math('MULTIPLY', t.ramp(t.math('ADD', no, t.math('MULTIPLY', t.math('DIVIDE', t('ShaderNodeVectorMath', dict(operation='LENGTH'), Vector=t('ShaderNodeCombineXYZ', X=0, Y=q.outputs[1], Z=t.math('MULTIPLY', t.math('SUBTRACT', q.outputs[2], t.math('MULTIPLY', ag, .7)), .95)).outputs[0]).outputs['Value'], rch), -.34)), .20, .52, 0, 1), t.math('MULTIPLY', t.ramp(ag, 0, .22, 0, 1), t.ramp(ag, .45, 1.25, 1, 0)))
t.put(ou, 'Volume', t('ShaderNodeVolumePrincipled', Color=(.66, .57, .47, 1), Density=t.math('MULTIPLY', dn, 1.1), Anisotropy=.25).outputs[0]); bv = bpy.data.objects['BuiVo']; bv.data.materials.clear(); bv.data.materials.append(du); bv.visible_shadow = False

# ---- names on the rock
fn = bpy.data.fonts.load(HERE.rsplit('/', 2)[0] + '/../assets/fonts/BeVietnamPro-ExtraBold.ttf'); cm = plain('Chu', (.92, .86, .72), .45, emit=.10)
knob(next(n for n in cm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'], 'default_value', [(0, 1.0), (2.28, 1.0), (2.50, 0.0)])
for tx, x, t0 in (('HÀ NỘI', -13.6, .30), ('NEW YORK', 13.4, 1.10)):
    cu = bpy.data.curves.new(tx, 'FONT'); cu.body = tx; cu.font = fn; cu.size = 3.0; cu.extrude = .22; cu.bevel_depth = .03; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = bpy.data.objects.new(tx, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(cm); o.rotation_euler = (math.radians(90), 0, 0); o.location = (x, -.62, -3.1); keys(o, 'scale', [(0, (.001,) * 3), (t0, (.001,) * 3), (t0 + .02, (.86, .86, .05)), (t0 + .22, (1, 1, 1)), (2.50, (1, 1, 1)), (2.52, (.001,) * 3)], ease=0)
haze(520, 24, (.60, .64, .68), [(0, 5.0), (SEC, 1.0)], z0=0, to=(34, 236), base=.05, patch=.3, strength=.42, size=80)
c, tg, fo = shot('static', 32, None, (0, -42, 5), (0, 4, 5)); fz = lambda t_: float(ss(t_, 2.30, SEC + .12)); dist = lambda t_: math.exp(math.log(43 - .9 * t_) * (1 - fz(t_)) + math.log(6.2) * fz(t_)); lz = lambda t_: 5.0 + (.17 - 5.0) * float(ss(t_, 1.45, 3.35)); cxx = lambda t_: -.2 - 5.4 * float(ss(t_, 2.2, SEC))
bake(tg, lambda t_: ((cxx(t_), 0, lz(t_)), (0, 0, 0)), 60); bake(c, lambda t_: ((cxx(t_) + 1.4 - .5 * t_, -dist(t_), lz(t_) + .02 + dist(t_) * .045 * (1 if t_ > 0 else 1)), (0, 0, 0)), 60)
done(OUT, 1536, 768)
