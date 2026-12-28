# Inside the house: phong01 (the alarm), phong02 (the same room twenty years on), thang01 (the dog at the stairs), cua01 (feet under a door)
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
S_ = SHOT; old = S_ == 'phong02'; start(32); PT = __file__.rsplit('/', 2)[0] + '/assets/paint/'; rn = random.Random(5)
wood = pbr('wood_table_large', 1.2, (.46, .40, .32), bump=.4, sat=.7, rough=(.05, .85), coat=.12); green = pbr('rusty_painted_metal', .9, (.50, .74, .62), bump=.3)


def floor(x0, x1, y0, y1, s=.8, rough=.30, coat=.25):
    o = mesh('Floor', [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], None, uv=[(0, 0), ((x1 - x0) / s, 0), ((x1 - x0) / s, (y1 - y0) / s), (0, (y1 - y0) / s)]); o.data.materials.append(picture(VN + '/tile.png', rough, coat=coat, bump=.15, wear=.6 if old else .15)); box('Sub', (x1 - x0 + .6, y1 - y0 + .6, .2), ((x0 + x1) / 2, (y0 + y1) / 2, -.105), wood); return o


if S_.startswith('phong'):
    X0, X1, Y0, Y1, Z = -1.9, 1.9, -1.8, 2.9, 2.95; hx0, hx1, hz0, hz1 = -.55, .75, .98, 2.15
    if old: ks_ = light('moon', MOON, rot=140, leak=True, air=False, elev=31, azim=-15, sun=1.6, k=8200, sky=.035, fill=1.1, tint=(.60, .78, 1.45), exposure=1.3, soft=.8); ks_.data.color = (.50, .70, 1.0)
    else: light('dawn', MIST, rot=130, leak=True, air=False, elev=24, azim=-16, sun=30, k=3900, sky=.95, fill=.8, tint=(1.05, 1.0, .92), exposure=.45, soft=1.4)
    wall = pbr('white_plaster_02' if not old else 'yellow_plaster', 1.6, (.62, .80, .76) if old else (.60, .84, .82), bump=.5 if old else .3, grime=.9 if old else .15, streaks=1.0 if old else .05, moss=.35 if old else 0, under=('concrete_moss' if old else 'yellow_plaster', 1.2, .42 if old else .06)); white = pbr('white_plaster_02', 1.8, val=.55 if old else .85, grime=.9 if old else .15, bump=.5)
    wall_with_hole('Back', X0 - .3, X1 + .3, 0, Z, hx0, hx1, hz0, hz1, Y1, .22, wall)
    for x in (X0 - .11, X1 + .11): box('W', (.22, Y1 - Y0 + .6, Z), (x, (Y0 + Y1) / 2, Z / 2), wall)
    box('F', (4.4, .22, Z), (0, Y0 - .11, Z / 2), wall); (box('Ceil', (4.4, 5.4, .2), (0, .5, Z + .1), white) if not old else [box('Ceil', s, c, white) for s, c in (((4.4, 2.0 + 1.0, .2), (0, -.62, Z + .1)), ((4.4, 1.5, .2), (0, 2.36, Z + .1)), ((1.64, .75, .2), (-1.38, 1.25, Z + .1)), ((1.46, .75, .2), (1.47, 1.25, Z + .1)))]); floor(X0, X1, Y0, Y1)
    for x in (hx0 + .025, hx1 - .025, (hx0 + hx1) / 2): box('Fr', (.05, .07, hz1 - hz0), (x, Y1 + .12, (hz0 + hz1) / 2), green, .004)
    for z in (hz0 + .025, hz1 - .025): box('Fr', (hx1 - hx0, .07, .05), ((hx0 + hx1) / 2, Y1 + .121, z), green, .004)
    bars(hx0 + .02, hx1 - .02, hz0 + .02, hz1 - .02, Y1 + .175, plain('Song', (.05, .115, .095), .5), 9)
    box('Vuon', (12, 6, .1), (0, Y1 + 3.4, -.4), pbr('forest_leaves_03', 1.4, bump=.5)); box('Tuong', (12, .2, 2.7 if not old else 1.2), (0, Y1 + 4.5, .3), pbr('worn_mossy_plasterwall', 1.9, bump=.5, moss=.4)); model('tree_small_02', (-1.6, Y1 + 5.5, -.6), 40, 1.0); model('tree_small_02', (2.2, Y1 + 6.4, -.6), 130, 1.0)
    for i, (x, y, s) in enumerate(((-1.0, 2.6, 1.0), (.4, 3.0, 1.1), (1.5, 2.4, 1.0))): model('shrub_02', (x, Y1 + y, -.3 if old else -.55), 80 * i, s * (1.5 if old else 1), pick='shrub_02_' + 'abd'[i])
    # the bed: a wooden frame, a thin mattress, a sheet, a blanket thrown back, two pillows with nobody on them
    BX, BY = .22, 1.86; L_, D_ = 2.02, 1.56; box('Ged', (L_, D_, .10), (BX, BY, .33), wood, .012); box('Dau', (.05, D_, .92), (BX + L_ / 2, BY, .46), wood, .015); box('Cuoi', (.05, D_, .52), (BX - L_ / 2, BY, .26), wood, .015)
    for x in (-.94, .94):
        for y in (-.70, .70): box('chan', (.07, .07, .30), (BX + x, BY + y, .15), wood, .008)
    mt = box('Nem', (L_ - .10, D_ - .06, .13), (BX, BY, .445), plain('Nem', (.42, .36, .27) if old else (.70, .66, .58), .9), .035)
    sheet_m = pbr('white_plaster_02', .9, (.55, .47, .36) if old else (.92, .86, .78), bump=.05, rough=(.3, .7), grime=.7 if old else 0); blanket = plain('Chan', (.075, .070, .055) if old else (.10, .19, .24), .92, bump=.5, bscale=420)
    pil = []
    for y, r in ((-.36, 6), (.34, -9)):
        V, F = [], []; N = 22
        for s in (1, -1):
            for j in range(N + 1):
                for i in range(N + 1):
                    u, v = i / N * 2 - 1, j / N * 2 - 1; q = max(0, (1 - abs(u) ** 3.2) * (1 - abs(v) ** 3.2)) ** .5; dent = .032 * math.exp(-((u * 1.5) ** 2 + (v * 1.7) ** 2)) if s > 0 else 0; w_ = .006 * nvec(Vector((u * 3, v * 3, r))).x * q; V.append((u * .20 * (1 - .06 * v * v), v * .30 * (1 - .05 * u * u), s * .068 * q - dent + w_))
        for s in (0, 1):
            for j in range(N):
                for i in range(N): a_ = s * (N + 1) ** 2 + j * (N + 1) + i; F.append((a_, a_ + 1, a_ + N + 2, a_ + N + 1) if s == 0 else (a_ + N + 1, a_ + N + 2, a_ + 1, a_))
        p = mesh('Goi', V, F, plain('Goi', (.46, .40, .31) if old else (.88, .84, .76), .9, bump=.3, bscale=300), True); p.location = (BX + .72, BY + y, .565); p.rotation_euler = (0, math.radians(-7), math.radians(r)); pil.append(p); bpy.context.view_layer.update()
    V, F = grid(BX - .98, BX + .30, BY - .92, BY + .74, 72, 90, lambda x, y: (x + .05 * math.sin(y * 9) + .10 * math.sin(y * 3.1 + 1), y, .66 + .10 * math.sin(x * 7 + y * 5) + .06 * math.sin(y * 13 - x * 4) + (.16 * max(0, 1 - abs(x - BX - .1) / .2)))); drape('Chan', V, F, [mt], blanket, 85, thick=.012, stiff=8, mass=.5)
    # the mosquito net: a thin box of threads tied at four corners, tucked in on three sides, lifted where they got up
    net = bpy.data.materials.new('Man'); net.use_nodes = True; nt = net.node_tree; nt.nodes.clear(); t = T(nt); tr = t('ShaderNodeBsdfTransparent'); c_ = (.30, .27, .20) if old else (.80, .90, .88)
    df = t('ShaderNodeBsdfDiffuse', Color=col(c_)); tl = t('ShaderNodeBsdfTranslucent', Color=col(c_)); a1 = nt.nodes.new('ShaderNodeMixShader'); a1.inputs[0].default_value = .6; nt.links.new(df.outputs[0], a1.inputs[1]); nt.links.new(tl.outputs[0], a1.inputs[2]); fr = t('ShaderNodeLayerWeight', Blend=.35); q_ = t.ramp(fr.outputs['Facing'], 0, .9, .30 if old else .20, .85); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(q_, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a1.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], t('ShaderNodeOutputMaterial').inputs[0])
    try: net.surface_render_method = 'BLENDED'      # dithered threads vanish wherever the lens blurs them: the room changed when the focus moved
    except Exception: pass
    NX0, NX1, NY0, NY1, NT, NB = BX - 1.03, BX + 1.02, BY - .84, BY + .80, 1.98, .40; per = 2 * (NX1 - NX0 + NY1 - NY0)
    def rim(s):
        s = (s % 1) * per
        for ax, ay, bx, by in ((NX0, NY0, NX1, NY0), (NX1, NY0, NX1, NY1), (NX1, NY1, NX0, NY1), (NX0, NY1, NX0, NY0)):
            l = abs(bx - ax) + abs(by - ay)
            if s <= l: return ax + (bx - ax) * s / l, ay + (by - ay) * s / l, s / l
            s -= l
        return NX0, NY0, 0
    V = []; N, M = 420, 30
    for j in range(M + 1):
        for i in range(N):
            s = i / N; x, y, u = rim(s); h = j / M; sg = .16 * math.sin(math.pi * u) ** 1.0 * (1 - h) ** 2; fold = (.012 + .030 * h) * math.sin(s * per * 34 + 2 * math.sin(s * 40)) * (.5 + .5 * math.sin(s * per * 5.1 + 1)); nx = (x - BX) / 1.03; ny = (y - BY) / .82; k = max(abs(nx), abs(ny)); inn = -.05 * math.sin(math.pi * h) - (.06 * math.sin(math.pi * u) * (1 - h)); z = NT - sg - (NT - sg - NB) * h
            if abs(y - NY0) < .02 and not old: q_ = min(1, max(0, (1.0 - abs(x - BX)) / .34)); up = q_ * q_ * (3 - 2 * q_); z += up * 1.36 * h; fold *= 1 + .8 * up
            if old and y < BY and x < BX + .2: z -= .55 * (1 - h) ** 1.2 * math.exp(-((x - NX0) / .8) ** 2)
            V.append((x + (nx / k) * (fold + inn) * (abs(nx) > abs(ny) - .01), y + (ny / k) * (fold + inn) * (abs(ny) >= abs(nx) - .01), z))
    mesh('Man', V, [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(M) for i in range(N)], net, True)
    if not old: tubes('Vien', [([V[M * N + i % N] for i in range(N + 1)], None)], .0042, plain('VienMan', (.74, .62, .60), .85), 6)
    if not old: V, F = grid(NX0, NX1, NY0, NY1, 30, 24, lambda x, y: (x, y, NT - .16 * max(math.sin(math.pi * (x - NX0) / (NX1 - NX0)), 0) - .10 * math.sin(math.pi * (y - NY0) / (NY1 - NY0)))); mesh('ManTren', V, F, net, True)
    st = plain('Day', (.6, .55, .45), .8); tubes('Day', [([(x, y, NT if not (old and x < 0 and y < BY) else NT - .5), (X0 if x < BX else X1, Y0 * 0 + (y - .25 if y < BY else Y1), NT + .30)], None) for x in (NX0, NX1) for y in (NY0, NY1)], .0022, st, 6)
    # the nightstand, the phone, the glass of water
    NZ = .62; NP = (-.42, -.02); model('painted_wooden_nightstand', (*NP, 0), 0, 1.0)
    ph = put(None, 'phone'); body = box('Than', (.0755, .0085, .158), (0, 0, 0), plain('Vien', (.02, .02, .022), .25, 1.0, smudge=.4), .004); body.parent = ph
    scr = mesh('Man hinh', [(-.0345, -.0046, -.0755), (.0345, -.0046, -.0755), (.0345, -.0046, .0755), (-.0345, -.0046, .0755)], [(0, 1, 2, 3)], picture(PT + ('phone_off.png' if old else 'phone.png'), .5 if old else .06, coat=0.0, emit=None if old else PT + 'phone.png', strength=1.6, wear=.8 if old else .02), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); scr.parent = ph
    if not old:
        im = next(n for n in scr.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); mxc = [l for l in scr.data.materials[0].node_tree.links if l.to_socket == im.inputs['Base Color']]; [scr.data.materials[0].node_tree.links.remove(l) for l in mxc]; im.inputs['Base Color'].default_value = (.004, .004, .005, 1); im.inputs['Specular IOR Level'].default_value = .18
        es = im.inputs['Emission Strength']
        for q, v in ((0, 1.6), (2.58, 1.6), (2.66, 0)): es.default_value = v; es.keyframe_insert('default_value', frame=1 + q * FPS)
    B0 = Vector((NP[0] + .015, NP[1] - .09, NZ + .0815)); R0 = (-15, 0, 13); bz = lambda t: (1 if (t % .62) < .40 and t < 2.48 and not old else 0)
    move(ph, [(k / 60, B0 + Vector((.0011 * bz(k / 60) * math.sin(k * 2.9), 0, .0004 * bz(k / 60) * math.sin(k * 3.7)))) for k in range(int(SEC * 60) + 1)] if not old else [(0, B0)], [(k / 60, (R0[0], .55 * bz(k / 60) * math.sin(k * 2.9), R0[2])) for k in range(int(SEC * 60) + 1)] if not old else [(0, R0)])
    box('De', (.085, .07, .012), (B0.x - .005, B0.y + .012, NZ + .006), plain('De', (.05, .05, .055), .5), .004); o = box('DeTua', (.05, .008, .11), (B0.x - .008, B0.y + .024, NZ + .055), plain('De', (.05, .05, .055), .5), .003); o.rotation_euler = (math.radians(-15), 0, math.radians(13))
    if not old: lp = lamp('AREA', B0 + Vector((-.01, -.03, 0)), B0 + Vector((-.1, -.5, -.02)), .10, 9000, .07, .14, volume=0, spec=0, name='SangMan'); knob(lp.data, 'energy', [(0, .10), (2.58, .10), (2.66, 0)])
    glass = bpy.data.materials.new('Coc'); glass.use_nodes = True; nt = glass.node_tree; nt.nodes.clear(); t = T(nt); face = t('ShaderNodeLayerWeight', Blend=.5).outputs['Facing']      # clear walls in front of refracting water: two refracting skins cannot be seen through each other
    mx = t('ShaderNodeMixShader'); nt.links.new(t.math('ADD', .035, t.math('MULTIPLY', .75, t.math('POWER', face, 5.0))), mx.inputs[0]); nt.links.new(t('ShaderNodeBsdfTransparent', Color=t.mix(t.ramp(face, .45, 1.0), (.95, .97, .965), (.30, .36, .35))).outputs[0], mx.inputs[1]); nt.links.new(t('ShaderNodeBsdfGlossy', Roughness=.04).outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], t('ShaderNodeOutputMaterial').inputs[0]); glass.surface_render_method = 'BLENDED'
    if not old: sf = plain('ManSang', (.62, .66, .66), .9, emit=.42); w_ = mesh('ManSang', [(hx0 - .4, Y1 + .40, hz0 - .3), (hx1 + .4, Y1 + .40, hz0 - .3), (hx1 + .4, Y1 + .40, hz1 + .4), (hx0 - .4, Y1 + .40, hz1 + .4)], [(0, 3, 2, 1)], sf); w_.visible_camera = w_.visible_shadow = w_.visible_diffuse = w_.visible_glossy = w_.visible_transmission = w_.visible_volume_scatter = False      # only the probe sees it: a soft window in the water instead of a burnt one
    pr = bpy.data.lightprobes.new('CocSoi', 'SPHERE'); pr.influence_distance = .16; pr.falloff = .3; pr.clip_start = .055; put(pr, 'CocSoi').location = (NP[0] + .145, NP[1] + .02, NZ + .07); S(bpy.context.scene.eevee, 'gi_cubemap_resolution', '512')
    lathe('Coc', [(0, 0), (.030, 0), (.033, .004), (.036, .105), (.0345, .105), (.0315, .010), (0, .008)], glass, 64, (NP[0] + .145, NP[1] + .02, NZ))
    vg = glass.copy(); next(x for x in vg.node_tree.nodes if x.type == 'MATH' and x.operation == 'ADD').inputs[0].default_value = .42; lathe('CocVanh', [(.0344, .1046), (.0352, .1058), (.0361, .1048), (.0352, .1040), (.0344, .1046)], vg, 64, (NP[0] + .145, NP[1] + .02, NZ))
    if not old: lathe('NuocCoc', [(0, .009), (.0312, .010), (.0333, .062), (0, .062)], plain('NuocCoc', (.92, .96, .96), .02, transmission=1.0, ior=1.33), 48, (NP[0] + .145, NP[1] + .02, NZ))
    def kep(m, cap):      # no refraction or reflection brighter than cap: the window in the water stays a window, not a burnt block
        nt = m.node_tree; t = T(nt); o_ = next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'); src = next((x for x in nt.nodes if x.type == 'BSDF_GLOSSY'), None) or o_.inputs['Surface'].links[0].from_node
        ends = [l.to_socket for l in nt.links if l.from_node == src]; c_ = t('ShaderNodeVectorMath', dict(operation='MINIMUM')); nt.links.new(t('ShaderNodeShaderToRGB', Shader=src.outputs[0]).outputs[0], c_.inputs[0]); c_.inputs[1].default_value = (cap, cap * .97, cap * .90); e_ = t('ShaderNodeEmission', Color=c_.outputs[0])
        for q in ends: nt.links.new(e_.outputs[0], q)
    if not old:
        for m_, c_ in ((bpy.data.materials['NuocCoc'], .34), (glass, .45), (vg, .7)): kep(m_, c_)
    kx, ky = NP[0] - .14, NP[1] + .06; box('Sach', (.14, .20, .022), (kx, ky, NZ + .011), plain('BiaSach', (.30, .07, .05), .6), .002, (0, 0, 8)); box('Sach', (.13, .19, .018), (kx + .004, ky, NZ + .031), plain('BiaSach2', (.08, .16, .20), .6), .002, (0, 0, -5))
    W = ((hx0 + hx1) / 2, Y1 + (.32 if old else -.03), (hz0 + hz1) / 2); lamp('AREA', W, (.1, .8, .7), 60 if not old else 8.0, 6400 if not old else 16000, 1.25, 1.1, volume=.05, name='Sky'); lamp('AREA', (1.4, -1.3, 2.3), (0, .8, .7), 7 if not old else 1.3, 4600 if not old else 16000, 1.6, 1.2, volume=0, spec=0, name='Bounce'); lamp('AREA', (-1.5, -1.2, 1.6), (NP[0], NP[1], .7), 2.2 if not old else .55, 6000 if not old else 16000, .7, .5, volume=0, spec=.5, name='MatBan')
    motes((0, 1.0, 1.3), (3.0, 3.6, 1.6), 160 if old else 420, strength=.25 if old else 1.0); fog(.008 if old else .0055, (.92, .95, 1), (3.78, 4.98, 2.93), (0, .66, 1.0), g=.55, falloff=30, patchy=.5, base=1)
    if old:
        mt_ = pbr('white_plaster_02', .8, (1.0, .95, .84), bump=.6, grime=.25); mv_ = pbr('white_plaster_02', .35, (.70, .61, .50), bump=1.2, grime=.5); S1, T1 = crumble('Tran', (BX - .30, BY - .55), (.95, .70, .035), Z + .0, .54, 2.33, mt_, (6, 5), 4, burst=.8); S2, T2 = crumble('Tran2', (BX + .30, BY - .30), (.45, .40, .03), Z + .0, .56, 2.62, mt_, (4, 3), 9, burst=.7)
        def an(o, t, hide): o.hide_render = hide; o.keyframe_insert('hide_render', frame=int(t * 60) + 1)
        for S0, t0 in ((S1, 2.33), (S2, 2.62)):      # the whole slabs only keep the light out until they let go; what falls is the plaster below
            for o in S0: an(o, t0, False); an(o, t0 + 1 / 60, True)
        bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get(); H_ = {}
        def cao(x, y):
            hit, p, *_ = bpy.context.scene.ray_cast(dg_, Vector((x, y, .98)), Vector((0, 0, -1)), distance=2); return p.z if hit and p.z > .4 else .55
        def vua(name, c, size, t0, n, seed, burst=.8, tilt=12, fill=.60):
            """Ceiling plaster: thin ragged flakes, painted on one side, each landing on what is really under it and on the flakes before it."""
            rn = random.Random(seed); (w, d, th), (nx, ny) = size, n
            for q in rn.sample(range(nx * ny), nx * ny):
                i, j = q % nx, q // nx; mx, my = ((i + .5 + rn.uniform(-.25, .25)) / nx - .5) * w, ((j + .5 + rn.uniform(-.25, .25)) / ny - .5) * d; m_ = rn.randint(6, 9); a0 = rn.uniform(0, 6.28); h = th * rn.uniform(.55, 1.25); s_ = fill * rn.uniform(.6, 1.35)
                ring = [(w / nx * s_ * r * math.cos(a0 + k * 6.283 / m_), d / ny * s_ * r * math.sin(a0 + k * 6.283 / m_)) for k, r in enumerate([rn.uniform(.68, 1.2) for _ in range(m_)])]; low = [(x * rn.uniform(.78, .97), y * rn.uniform(.78, .97)) for x, y in ring]
                v = Vector((mx * 1.5 + rn.gauss(0, .32), my * 1.5 + rn.gauss(0, .32), rn.uniform(.3, 1.4))) * burst; hit = v.z / 4.9; fx, fy = c[0] + mx + v.x * hit, c[1] + my + v.y * hit
                if not (BX - .90 < fx < BX + .80 and BY - .72 < fy < BY + .70): continue
                o = mesh(name, [(x, y, -h / 2) for x, y in ring] + [(x, y, h / 2) for x, y in low], [tuple(range(m_ - 1, -1, -1)), tuple(range(m_, 2 * m_))] + [(k, (k + 1) % m_, m_ + (k + 1) % m_, m_ + k) for k in range(m_)], mt_); o.data.materials.append(mv_)
                for p in o.data.polygons: p.material_index = 0 if p.index == 0 else 1
                z0_ = cao(fx, fy)
                if z0_ > .62 or max(abs(cao(fx + a, fy + b) - z0_) for a, b in ((.05, 0), (-.05, 0), (0, .05), (0, -.05))) > .035 and th > .012: bpy.data.objects.remove(o); continue      # nothing balances on a fold
                key = (round(fx / .10), round(fy / .10)); z1 = z0_ + H_.get(key, 0) + h * .5; H_[key] = H_.get(key, 0) + h * .7 * min(1, s_ / .5); T_ = t0 + math.sqrt(2 * (Z - z1) / 9.81); w0 = Vector([rn.uniform(-150, 150) for _ in range(3)]); r1 = w0 * (T_ - t0); w1 = Vector([rn.uniform(-240, 240) for _ in range(3)]); r2 = r1 + w1 * hit; r2 = Vector((round(r2.x / 180) * 180 + rn.gauss(0, tilt), round(r2.y / 180) * 180 + rn.gauss(0, tilt), r2.z)); P = []; R_ = []
                for k in range(int(t0 * 60), int(SEC * 60) + 2, 1 if th > .012 else 2):
                    t_ = k / 60; u = t_ - T_
                    if t_ <= t0: p = Vector((c[0] + mx, c[1] + my, Z)); r = Vector((0, 0, 0))
                    elif u <= 0: p = Vector((c[0] + mx, c[1] + my, Z - 4.905 * (t_ - t0) ** 2)); r = w0 * (t_ - t0)
                    else: u2 = min(u, hit); p = Vector((c[0] + mx + v.x * u2, c[1] + my + v.y * u2, max(z1, z1 + v.z * u - 4.9 * u * u))); r = r1 + (r2 - r1) * (u2 / hit)
                    P.append((t_, p)); R_.append((t_, r))
                move(o, P, R_); an(o, 0, True); an(o, t0 + 1 / 60, False)
        vua('Vua', (BX - .30, BY - .50), (.98, .72, .020), 2.33, (8, 6), 4); vua('Vua2', (BX + .28, BY - .30), (.50, .42, .018), 2.62, (5, 4), 9, .7); vua('VuaNho', (BX - .22, BY - .45), (1.15, .80, .010), 2.35, (14, 9), 31, 1.0, 25, .26)
        billow((BX - .15, BY - .45, .56), (2.7, 1.9, 1.35), T1, 1.8, seed=1); d_ = lamp('AREA', (BX - 1.3, BY - 1.9, 2.3), (BX - .1, BY - .3, .75), 3.0, 14000, 1.3, 1.0, volume=1.5, spec=0, name='SangBui'); d_.data.diffuse_factor = .2; knob(d_.data, 'energy', [(0, 0), (T1, 0), (T1 + .5, 2.4)])
        lamp('SPOT', (BX - .9, BY - 1.1, Z + 2.6), (BX - .05, BY - .42, .5), 330, 14000, .10, volume=.5, angle=60, name='LoThung'); tubes('Thep', [([(BX - .8 + .0, BY - .85 + .16 * k, Z - .02), (BX - .3, BY - .85 + .16 * k + .01, Z - .035), (BX + .2, BY - .85 + .16 * k, Z - .02)], None) for k in range(5)], .005, pbr('rust_coarse_01', .4), 6)
        scatter([(x, y, .56 if BX - .9 < x < BX + .5 else 0) for x, y in ((rn.uniform(X0, X1), rn.uniform(.9, 2.6)) for _ in range(120))], [box('vun', (.05, .035, .018), (0, 0, -9), mt_, .004), box('vun', (.025, .03, .014), (0, 0, -9), mt_, .003)], (.4, 1.5), tilt=40, name='Vun')
        ls = leaf_spray('DayLeo', leaf_mat(), 7, .055, .22, 4, .7); ls.location = (0, 0, -9); P_ = []
        for k in range(60):
            x = rn.choice((hx0, hx1)) + rn.gauss(0, .28); z = hz1 + rn.uniform(-.1, .2)
            for i in range(rn.randint(4, 14)): P_.append(((x + .05 * math.sin(i + k), Y1 - .02 - rn.uniform(0, .05), z - i * .085), (rn.uniform(-.4, .4), -1, .3)))
        scatter(P_, [ls], (.8, 1.7), align=.7, tilt=30, name='LeoVao'); model('fern_02', (hx0 + .25, Y1 + .02, hz0), 20, .5); model('fern_02', (hx1 - .2, Y1 + .02, hz0), 120, .4)
        scatter([(NP[0] + rn.uniform(-.2, .2), NP[1] + rn.uniform(-.2, .2), NZ + .002) for _ in range(60)], [box('vun', (.012, .009, .005), (0, 0, -9), mt_, .001)], (.3, 1.6), tilt=40, name='VunBan')
    shot('static', 42, 5.6, (-.12, -.98, .835), (-.06, 1.2, .735), 0, focus=tuple(B0 + Vector((0, -.01, .0))), rack=(BX - .2, BY - .9, .60), rack_at=(.76, 1)) if not old else shot('static', 42, 4.0, (-.12, -.98, .835), (-.06, 1.2, .735), 0, focus=tuple(B0 + Vector((0, -.01, .0))), rack=(BX - .2, BY - .6, .60))
elif S_ == 'thang03':                   # the same stairs twenty years on; same camera as thang01
    light('dawn', MIST, rot=20, leak=True, air=False, elev=20, azim=60, sun=0, sky=.5, fill=.55, exposure=1.0); SX, RUN, RISE = .62, .265, .168; WY0, WY1 = .10, .98; rg = np.random.default_rng(3); EYE = (-1.72, .20)
    from mathutils.kdtree import KDTree; from sets import chunk
    stair = lambda x: np.clip((np.asarray(x) - SX + .03) / RUN, 0, 14) * RISE
    paint = pbr('yellow_plaster', 1.6, (1.10, 1.0, .80), bump=.5, grime=.35, streaks=.35, sat=.72); under = pbr('plastered_wall_03', 1.3, (.88, .93, .69), bump=.9, grime=.35, streaks=.4, sat=.08)
    MOLD, MOSS, LIME, DIRT = (.018, .019, .015), (.040, .066, .014), (.40, .45, .38), (.085, .068, .046)
    def aged(m, lime=False):
        if lime: m = stain(m, 'voi', LIME, amount=.5, noise_=.6)
        return stain(stain(m, 'moc', MOLD, .9, amount=.93, noise_=.8), 'reu', MOSS, .95, amount=.95, noise_=.9)
    paint, under = aged(paint), aged(under, True)

    def old_wall(name, P, us, vs, cell, foot, seed, gone=.10):
        """Paint as a real skin over plaster: whole plates have fallen, the rims curl off the wall. P(u, v, out) -> x, y, z."""
        r = np.random.default_rng(seed); U, V = np.meshgrid(us, vs, indexing='ij'); n = int((us[-1] - us[0]) * (vs[-1] - vs[0]) / cell ** 2)
        s = np.stack([r.uniform(us[0] - .1, us[-1] + .1, n), r.uniform(vs[0] - .1, vs[-1] + .1, n)], 1); f = fb(s[:, 0] * 1.05, s[:, 1] * 1.05, seed=seed, o=3) + .16 * r.standard_normal(n) - .30 * ss(s[:, 1] - foot(s[:, 0]), .45, .0) * -1 > gone
        a = U + .018 * fb(U * 14, V * 14, seed=seed + 1); b = V + .018 * fb(U * 14, V * 14, seed=seed + 2); D = []
        for q in (f, ~f):
            k = KDTree(int(q.sum())); [k.insert((x, y, 0), i) for i, (x, y) in enumerate(s[q])]; k.balance(); D.append(np.fromiter((k.find((x, y, 0))[2] for x, y in zip(a.ravel().tolist(), b.ravel().tolist())), 'f', a.size).reshape(a.shape))
        m = (D[0] - D[1]) / 2; h = V - foot(U)
        mask = lambda U, V, h: (np.clip(ss(fb(U * 6.5, V * .45, seed=seed + 5) + .3 * gn(U * 1.1, seed=seed), -.05, .5) * ss(h, .12, 1.1) + ss(fb(U * 2.2, V * 2.2, seed=seed + 6), .15, .7) * .55, 0, 1), np.clip(ss(.42 + .34 * fb(U * 2.6, V * .8, seed=seed + 7) - h, -.12, .34) + .5 * ss(fb(U * 5, V * 5, seed=seed + 8), .35, .8), 0, 1))
        gu, gv = np.gradient(m, us, vs); g2 = np.maximum(gu ** 2 + gv ** 2, .05); lim = .9 * np.maximum(np.gradient(us)[:, None], np.gradient(vs)[None]); k = np.where(m < 0, -m / g2, 0); du, dv = np.clip(k * gu, -lim, lim), np.clip(k * gv, -lim, lim)
        e = np.maximum(m, 0); lift = .0035 + .030 * ss(fb(U * 3.4, V * 3.4, seed=seed + 3), -.1, .75) * np.exp(-e / .022) + .006 * ss(fb(U * 6, V * 6, seed=seed + 4), .1, .6) * np.exp(-e / .06) + .0015 * fb(U * 22, V * 22, seed=seed)
        X, Y, Z = P(U + du, V + dv, lift); q = np.array(quads(*U.shape)); q = q[(m.ravel()[q] > 0).any(1)]; idx = np.unique(q); back = np.zeros(U.size, 'i'); back[idx] = np.arange(len(idx))
        o = mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3)[idx].tolist(), back[q].tolist(), paint, True); mo, re = mask(U, V, h); rim = np.exp(-e / .010); paintv(o, 'moc', np.clip(mo + .35 * rim, 0, 1).ravel()[idx]); paintv(o, 'reu', re.ravel()[idx])
        U, V = U[::2, ::2], V[::2, ::2]; p = field(name + 'Vua', *P(U, V, .0010 * fb(U * 9, V * 9, seed=seed + 9) - .010 * ss(fb(U * 3, V * 3, seed=seed + 11), .45, .6)), under); mo, re = mask(U, V, V - foot(U)); paintv(p, 'moc', mo.ravel()); paintv(p, 'reu', re.ravel()); paintv(p, 'voi', ss(fb(U * 3.1, V * 3.1, seed=seed + 12), .0, .25).ravel()); return o

    grow_ = lambda a, b, c, s0, s1: np.concatenate([np.arange(a, b, s0), b + (c - b) * np.linspace(0, 1, int((c - b) / ((s0 + s1) / 2))) ** 1.25])
    old_wall('Hong', lambda u, v, o: (u, 1.05 - o, v), grow_(-.95, 1.5, 5.5, .0055, .016), grow_(0, 1.35, 3.6, .0055, .014), .075, stair, 21, .0)
    old_wall('Phai', lambda u, v, o: (5.5 - o, u, v), np.arange(-3.4, 1.05, .016), np.arange(0, 3.7, .016), .11, lambda u: np.where(np.asarray(u) > .05, 2.35, 0.), 44, -.14)
    for s, c in (((8.4, .2, 5.5), (1.4, 1.17, 2.75)), ((.2, 5, 5.5), (-2.7, -1.2, 2.75)), ((.2, 5, 5.5), (5.62, -1.2, 2.75)), ((8.4, .2, 5.5), (1.4, -3.5, 2.75))): box('Tuong', s, c, under)
    white = pbr('white_plaster_02', 1.4, (.66, .62, .53), bump=.7, grime=.95, streaks=.6, moss=.35, sat=.7); [box('Tran', s, c, white) for s, c in (((3.6, 1.55, .2), (-.9, .52, 2.95)), ((3.6, 1.9, .2), (-.9, -2.75, 2.95)), ((1.15, 1.6, .2), (-2.13, -1.02, 2.95)), ((1.0, 1.6, .2), (.40, -1.02, 2.95)))]; box('San2', (5, 3.3, .2), (3.4, -1.85, 2.95), white)

    # the floor: the same cement tiles under dirt, a wet patch below the hole in the roof
    fx, fy = np.linspace(-2.6, 5.5, 330), np.linspace(-3.4, 1.05, 182); X, Y = np.meshgrid(fx, fy, indexing='ij'); near_ = np.exp(-(1.05 - Y) / .35) + np.exp(-np.abs(X - SX) / .22) * ((Y > .05) & (X < SX + .1)) + .55 * np.exp(-np.abs(WY0 - Y) / .16) * (X > SX) * (Y < WY0 + .1)
    q = np.array(quads(*X.shape))[:, ::-1]; uv = np.stack([(X.ravel()[q] + 2.6) / .8, (Y.ravel()[q] + 3.4) / .8], -1); fl = mesh('Floor', np.stack([X, Y, X * 0], -1).reshape(-1, 3).tolist(), q.tolist(), None, uv=uv.reshape(-1, 2))
    nz = fb(X * 2.3, Y * 2.3, seed=2); wet_ = ss(np.exp(-((X - .50) / .55) ** 2 - ((Y + .14) / .20) ** 2) + .30 * nz, .42, .60)
    fm = stain(picture(VN + '/tile.png', .60, bump=.2, wear=.75), 'bui', DIRT, .95, amount=.92, noise_=1.0); fm = stain(fm, 'reu', MOSS, .95, amount=.9, noise_=1.0); fm = stain(fm, 'cu', (.56, .50, .40), None, 'MULTIPLY'); paintv(fl, 'cu', np.clip(.80 + .5 * fb(X * 1.1, Y * 1.1, seed=31), .45, 1).ravel()); fm = stain(fm, 'uot', (.34, .33, .30), .05, 'MULTIPLY'); fl.data.materials.append(fm)
    paintv(fl, 'bui', np.clip(ss(nz + .9 * near_ + .22, -.10, .70) * (1 - .75 * wet_), 0, 1).ravel()); paintv(fl, 'reu', (ss(fb(X * 3.1, Y * 3.1, seed=8) + .7 * near_, .35, .95) * .8 * (1 - wet_)).ravel()); paintv(fl, 'uot', wet_.ravel())

    # treads with worn, chipped noses; the second one has lost its wall side
    ter = pbr('terrazzo_tiles', 1.0, (.62, .56, .47), bump=.5, rough=(.15, .8), grime=.85, sat=.7); ter = stain(stain(ter, 'bui', DIRT, .95, amount=.9, noise_=1.0), 'reu', MOSS, .95, amount=.95, noise_=1.0); ris = stain(pbr('white_plaster_02', 1.2, (.60, .56, .47), bump=.8, grime=.9, streaks=.8, sat=.7), 'reu', MOSS, .95, amount=.95, noise_=1.0)
    ris = stain(ris, 'moc', (.05, .042, .032), .9, amount=.8, noise_=.9); core = pbr('concrete_floor_damaged_01', .7, (.72, .56, .46), bump=1.4, grime=.6, moss=.2); BR = 1
    def tread(i, y0, y1, rag=0.):
        s = np.linspace(0, 1, 150); a = np.linspace(0, math.pi / 2, 5); r = .009; prof = [(RUN + .02, 0), (RUN * .75, 0), (RUN * .5, 0), (RUN * .28, 0), (.03, 0)] + [(r - r * math.sin(q), -r + r * math.cos(q)) for q in a] + [(0, -.022), (.004, -.035), (.05, -.035)]; px, pz = np.array(prof).T
        S_y, PX = np.meshgrid(s, px, indexing='ij'); PZ = np.broadcast_to(pz, PX.shape); Y = y0 + S_y * (y1 - y0 + rag * fb(PX * 14, seed=i + 3)); lip = np.exp(-PX / .03); ch = .030 * ss(fb(Y * 7, i * 3.7, seed=4), .30, .62) + .004 * fb(Y * 40, i * 2.1, seed=6)
        Xq = SX - .03 + RUN * i + PX + ch * lip; Z = RISE * (i + 1) + PZ - .30 * ch * lip * (PZ > -.02) - .005 * np.exp(-((Y - .50) / .20) ** 2 - PX / .12) + .0007 * fb(Y * 30, PX * 30, seed=i); Z[0] = Z[-1] = np.minimum(Z[1], RISE * (i + 1) - .012)
        o = field('Bac', Xq, Y, Z, ter); wall_ = np.exp(-(1.0 - Y) / .20) + .5 * np.exp(-(Y - .10) / .06); n_ = fb(Y * 5, PX * 5 + i * 5, seed=9); paintv(o, 'bui', np.clip(ss(.55 * n_ + .9 * wall_ + PX * 2.6, .15, .95), 0, 1).ravel()); paintv(o, 'reu', np.clip(ss(fb(Y * 4, PX * 6 + i * 3, seed=12) + .9 * wall_ + .12, .05, .6) + .5 * ss(-PZ, .01, .03), 0, 1).ravel()); return o
    for i in range(14):
        tread(i, WY0, WY1) if i != BR else tread(i, WY0, .53, .075)
        yy, zz = np.meshgrid(np.linspace(WY0, WY1, 70), np.linspace(0, 1, 14), indexing='ij'); xx = SX + RUN * i + .004 - .0025 * fb(yy * 8, zz * 2 + i, seed=5); o = field('BacF', xx, yy, RISE * i - .02 + zz * RISE, ris, True); paintv(o, 'moc', np.clip(ss(fb(yy * 11, zz * .5 + i * 2, seed=26), .0, .55) * ss(zz, .1, .9) + .6 * ss(fb(yy * 3, zz + i * 5, seed=27), .1, .6), 0, 1).ravel()); paintv(o, 'reu', np.clip(ss(.8 - zz + .9 * fb(yy * 5, zz * 1.4 + i * 3, seed=15), .35, 1.0) + .6 * ss(fb(yy * 9, zz * .5 + i, seed=16), .1, .6), 0, 1).ravel())
    X, Y = np.meshgrid(np.linspace(SX + RUN * BR - .012, SX + RUN * (BR + 1) + .01, 46), np.linspace(.44, WY1, 80), indexing='ij'); field('Loi', X, Y, RISE * (BR + 1) - .030 + .013 * fb(X * 22, Y * 22, seed=3) - .11 * ss(SX + RUN * BR + .05 + .04 * fb(Y * 9, seed=5) - X, .0, .05), core, True); box('LoiB', (.2, .86, .13), (SX + RUN * (BR + .5) + .06, .54, RISE * BR + .05), core)
    bp = [(-.13, -.15), (-.01, -.17), (.12, -.13), (.14, -.02), (.08, .03), (.09, .09), (.01, .13), (-.05, .10), (-.13, .15)]; n = len(bp); bk = mesh('Vo', [(x, y, z) for z in (-.018, .018) for x, y in bp], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], ter); bev(bk, .004, 2); bk.location = (SX - .12, .78, .115); bk.rotation_euler = (math.radians(12), math.radians(-24), math.radians(24)); paintv(bk, 'bui', [.8, .6, .9, .5, .7, .8, 1., .8, .9] * 2); paintv(bk, 'reu', [.4, .1, .2, .5, .5, .5, .7, .9, 1.] * 2); VN_ = [chunk('Vun%d' % k, k, ((0, (.17, .15, .125)), (.15, (.22, .115, .07))), sub=4, planes=7, freq=5) for k in range(3)]
    for o in VN_: o.hide_render = True
    scatter([(SX - .02 - abs(rn.gauss(0, .09)), .74 + rn.gauss(0, .13), .05) for _ in range(22)] + [(SX + rn.uniform(.02, .24), rn.uniform(.56, .95), RISE + .025) for _ in range(16)], VN_, (.006, .021), tilt=90, name='VunBac')
    mesh('Bung', [(SX, WY0 + .01, 0), (SX + 14 * RUN, WY0 + .01, 14 * RISE), (SX + 14 * RUN, WY0 + .01, 0)], [(0, 2, 1)], white)

    # rail: the post leans, the first bars have rusted through
    iron = pbr('rusty_metal_04', .5, (.50, .36, .28), bump=.5, rough=(.2, .8)); wd = pbr('wood_table_large', 1.2, (.20, .185, .165), bump=1.3, sat=.3, rough=(.35, .7), grime=.8, moss=.45); LX, LY = 7.0, 8.5
    post = lathe('Tru', [(0, 0), (.045, 0), (.045, .10), (.028, .14), (.034, .5), (.028, .84), (.045, .88), (.045, .93), (.030, .97), (.040, 1.02), (.022, 1.06), (0, 1.07)], wd, 48, (SX + .03, WY0 + .05, 0)); post.rotation_euler = (math.radians(LY), math.radians(-LX), 0)
    hr = [(SX + .02 + RUN * i, WY0 + .05 + .010 * math.sin(i * 1.7), RISE * i + .90 - (.035 if i in (4, 5) else 0)) for i in range(15)]; tubes('Tay', [([(SX + .03 - .88 * math.sin(math.radians(LX)), WY0 + .05 - .88 * math.sin(math.radians(LY)), .87), (SX + .13, WY0 - .02, .93), (SX + .30, WY0 + .03, 1.03)] + hr[2:], None)], .024, wd, 12, False)
    tubes('Con', [([(SX + RUN * (i + .5) + d, WY0 + .05, RISE * (i + 1)), (SX + RUN * (i + .5) + d + rn.gauss(0, .012), WY0 + .05 + rn.gauss(0, .014), RISE * (i + .5) + .5), (SX + RUN * (i + .5) + d, WY0 + .05, RISE * (i + .5) + .90 + d * .63)], None) for i in range(14) for d in (-.066, .066) if (i, d > 0) not in ((0, False), (0, True), (1, True), (4, False), (7, True))] + [([(SX + RUN * .5 + .066, WY0 + .05, RISE), (SX + RUN * .5 + .03, WY0 + .02, RISE + .30), (SX + RUN * .5 - .10, WY0 - .10, RISE + .52)], None)], .0065, iron, 6)

    # earth and leaves drifted into the corners
    soil_ = stain(pbr('forest_ground_04', .9, (.62, .54, .44), bump=1.2, sat=.8), 'reu', MOSS, .95, amount=.95, noise_=1.2)
    gz = lambda x, y: (.125 * np.exp(-(1.05 - y) / (.17 + .06 * gn(x * 1.8, seed=3))) * (.75 + .5 * gn(x * 1.3, seed=4)) + .075 * np.exp(-np.abs(SX - x) / .085) * (x < SX) * ss(y, .02, .22) + .10 * np.exp(-((x - SX) ** 2 + (y - 1.0) ** 2) / .05) + .05 * np.exp(-np.abs(WY0 - y) / .07) * (x > SX)) + .012 * fb(x * 7, y * 7, seed=5) - .024
    X, Y = np.meshgrid(np.linspace(-1.2, SX + .01, 200), np.linspace(-.2, 1.05, 140), indexing='ij'); Z = gz(X, Y); g0 = field('Dat', X, Y, Z, soil_, True); paintv(g0, 'reu', ss(fb(X * 4, Y * 4, seed=17), -.1, .45).ravel()); G_ = [g0]
    for i in range(14):
        if i == BR: continue
        X, Y = np.meshgrid(np.linspace(SX + RUN * i + .0, SX + RUN * (i + 1) + .006, 30), np.linspace(WY0 + .01, 1.05, 90), indexing='ij'); b = (SX + RUN * (i + 1) - X); Z = RISE * (i + 1) + (.052 * np.exp(-b / (.050 + .030 * gn(Y * 4, i * 2.2, seed=6))) * (.75 + .8 * gn(Y * 3, i * 3.1, seed=7)) + .075 * np.exp(-(1.05 - Y) / .10) * (.8 + .5 * gn(X * 7, i, seed=8))) + .007 * fb(X * 12, Y * 12, seed=i) - .021
        o = field('DatB', X, Y, Z, soil_, True); paintv(o, 'reu', ss(fb(X * 6, Y * 6, seed=18 + i), -.15, .4).ravel()); G_.append(o)
    bpy.context.view_layer.update()
    MC = ((.012, .024, .005), (.055, .105, .018), (.085, .12, .022)); above = lambda s: (lambda x, y, z, nz: np.where((nz > .25) & (fb(x * 6, y * 6, seed=s) > -.05), 1., 0.) * np.where(x < SX, np.where(z > .003, 1., 0.), 1.))
    for k, o in enumerate(G_[:8]): blades(o, 60000 if k == 0 else 16000, EYE, above(20 + k), h=(.004, .013), w=.0011, col=MC, far=1.6, lean=.7, wind=0, up=.5, seed=k, name='Reu%d' % k)
    lf = leaf_mat('LaKho', (.21, .115, .045), (.34, .20, .08), .55); KH = [leaf_spray('Kho%d' % i, lf, 3, .065, .10, i + 2, .25) for i in range(4)]
    for o in KH: o.hide_render = True; o.data.transform(Matrix.Diagonal((1, 1, .45, 1)))
    P_ = []
    for _ in range(520):
        x, y = rn.uniform(-1.1, SX - .02), 1.04 - abs(rn.gauss(0, .17)) if rn.random() < .75 else rn.uniform(-.6, 1.0)
        if not (.18 < x < .56 and .20 < y < .50): P_.append((x, y, max(0, float(gz(np.array(x), np.array(y)))) + .008))
    for _ in range(430): i = min(13, int(rn.expovariate(.28))); y = 1.02 - abs(rn.gauss(0, .22)) if rn.random() < .6 else rn.uniform(.14, 1.0); b = abs(rn.gauss(0, .07)); P_.append((SX + RUN * (i + 1) - .02 - min(b, .2), max(.13, y), RISE * (i + 1) + .012 + .03 * math.exp(-b / .05)))
    P_ += [(rn.uniform(-.2, 5), rn.uniform(-2.6, .05), .008) for _ in range(190)]
    scatter(P_, KH, (.42, .95), tilt=22, name='LaRung')
    fk = []                                                                     # plates of paint that came down
    for k in range(5):
        n = 9; a = np.sort(rg.uniform(0, 6.283, n)); r = rg.uniform(.018, .045, n); V = [(0, 0, 0)] + [(q * math.cos(b), q * math.sin(b), 5 * q * q * abs(math.cos(b + k))) for q, b in zip(r, a)]; o = mesh('Manh%d' % k, V, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], paint, True); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .002; o = to_mesh(o); o.hide_render = True; fk.append(o)
    scatter([(x, y, max(0, float(gz(np.array(x), np.array(y)))) + .006) for x, y in ((rn.uniform(-1.0, SX - .03), 1.03 - abs(rn.gauss(0, .16))) for _ in range(150))] + [(SX + RUN * (i + rn.uniform(.1, .9)), 1.0 - abs(rn.gauss(0, .12)), RISE * (i + 1) + .02) for i in (0, 2, 3, 4, 5, 6) for _ in range(9)], fk, (.5, 1.3), tilt=16, name='ManhSon')

    # ferns in the corners, creeper from the roof down the wall and off the landing
    fr = dye(protos('fern_02'), (.95, 1.05, .70), 1.0, 1.25); scatter([(-.02, .93, .07), (.30, .95, .09), (.55, .90, .10), (SX + .20, .92, RISE + .03), (SX + RUN * 3 - .04, .93, RISE * 3 + .03), (SX + RUN * 5 - .05, .90, RISE * 5 + .03), (SX + RUN * 7 - .05, .25, RISE * 7 + .02), (SX + .25, .02, .02), (SX + .8, .0, .02), (1.9, -.05, .02), (3.0, -.1, .02), (4.6, -1.0, 0), (5.1, -1.7, 0), (5.2, -.7, 0)], fr, (.26, .52), tilt=14, seed=5, name='DuongXi'); scatter([(SX + RUN * (i + 1) - rn.uniform(.03, .14), 1.03 - abs(rn.gauss(0, .13)), RISE * (i + 1) + .02) for i in range(2, 13) for _ in range(4)] + [(rn.uniform(-.7, .55), 1.03 - abs(rn.gauss(0, .08)), .10) for _ in range(9)] + [(SX + RUN * i + rn.uniform(0, .2), WY0 + .02, RISE * i + .02) for i in (2, 4, 5, 8, 9)], dye(protos('grass_medium_01', 'LOD0'), (.95, 1.15, .6), 1.0, 1.5), (.18, .42), tilt=18, seed=6, name='CoBac')
    vm = plain('DayLeo', (.085, .062, .038), .9); lv = leaf_mat('LaLeo', (.040, .090, .017), (.11, .20, .045)); LS = [leaf_spray('Leo%d' % i, lv, 7, .046, .20, i, .7) for i in range(3)]; L_, P_ = [], []
    for o in LS: o.hide_render = True
    for k in range(15):
        x = 1.05 + 3.3 * (k + rn.random()) / 15; z = 3.5; stop = float(stair(x)) + rn.uniform(.15, 1.0); p = []; h_ = rn.uniform(-.3, .3)
        while z > stop: h_ += rn.gauss(0, .16); h_ *= .93; x += h_ * .05; z -= .05; p.append((x, 1.036 - .008 * rn.random(), z)); P_ += [((x + rn.gauss(0, .03), 1.02, z), (rn.gauss(0, .5), -1, .25))] if rn.random() < .75 else []
        if len(p) > 2: L_.append((p, None))
    for k in range(26):
        x = rn.uniform(.95, 4.6); y = -.20 - rn.uniform(0, .10); z = 2.86; ln = rn.uniform(.35, 1.45); ph_ = rn.uniform(0, 6); p = [(x + .05 * math.sin(ph_ + q * 1.3), y + .03 * math.cos(ph_ + q), z - ln * q / 12) for q in range(13)]; L_.append((p, None)); P_ += [(q, (rn.gauss(0, 1), rn.gauss(0, 1), -.4)) for q in p[1:] for _ in range(2) if rn.random() < .8]
    tubes('Leo', L_, .0032, vm, 5); scatter(P_, LS, (.6, 1.35), align=.75, tilt=32, name='LaLeo')

    # the slippers, split and full of earth
    dep = slippers((.37, .34, 0), -84, gap=.115); rub = stain(pbr('white_plaster_02', .35, (.50, .40, .22), bump=.8, grime=.95, sat=.75, rough=(.2, .8)), 'x', (0, 0, 0)); bpy.context.view_layer.update()
    for q, g in enumerate(dep.children):
        for o in g.children: o.data.materials.clear(); o.data.materials.append(rub if not o.name.startswith('lo') else plain('LoBan', (.05, .04, .028), .95))
        s = -1 if q == 0 else 1; T0, R0 = np.meshgrid(np.linspace(0, 2 * math.pi, 60), np.linspace(0, 1, 16), indexing='ij'); yy = .120 * np.sin(T0) * R0 - .006; u = (yy + .13) / .26; w = (.036 + .013 * u - .010 * np.exp(-((u - .42) / .16) ** 2)) * np.abs(np.cos(T0)) ** .62; xx = np.sign(np.cos(T0)) * w * R0 * .94 - .006 * u * -s
        o = field('DatDep', xx, yy, .0215 + (.019 if q else .013) * (1 - R0 ** 3) * (.75 + .7 * gn(xx * 25, yy * 18, seed=q + 3)) * ss(yy, *((-.115, -.02) if q else (-.035, .03))) - .0025 * R0 - .004 * (1 - ss(yy, *((-.12, -.06) if q else (-.05, .0)))), soil_); o.parent = g; paintv(o, 'reu', ss(gn(xx * 20, yy * 20, seed=q + 9), -.4, .2).ravel()); bpy.context.view_layer.update()
        blades(o, 16000 if q else 9000, (.1, .3), lambda x, y, z, nz: np.where(z > .0265, 1., 0.), h=(.0022, .0065), w=.0006, col=MC, far=9, lean=.7, wind=0, up=.5, seed=50 + q, name='ReuDep%d' % q)
    g = dep.children[1]; ribs = [o for o in g.children if o.name.startswith('quai')]; ribs[-1].rotation_euler = (math.radians(-24), math.radians(6), math.radians(11)); c = g.matrix_world @ Vector((.004, -.045, .034)); scatter([tuple(c)], fr, (.13, .13), tilt=5, seed=2, name='CayDep')

    # one leaf comes down through the light
    la = leaf_spray('LaRoi', leaf_mat('LaRoi', (.44, .27, .085), (.62, .42, .15), .5), 1, .115, 0, 3, .25, .50); c = np.zeros(len(la.data.vertices) * 3, 'f'); la.data.vertices.foreach_get('co', c); la.data.transform(Matrix.Translation([-v for v in c.reshape(-1, 3).mean(0)]))
    def fall(t):
        k = max(0, 1.70 - t); q = min(1, k / .40); w = q * q * (3 - 2 * q); a = 2 * math.pi * (1.70 - k) / 1.05
        return (.385 + .075 * math.sin(a) * w - .12 * k, .195 + .07 * math.cos(a * .9) * w - .04 * k, .017 + .74 * k + .022 * math.sin(2 * a) * w), (34 * math.cos(a) * w + 4, 30 * math.sin(a + .5) * w - 3, 60 - 95 * k)
    bake(la, fall, 60)

    A_, D_ = Vector((.50, .40, .05)), Vector((-1.30, -1.55, 2.95)); lamp('SPOT', A_ + D_ * 2.6, A_, 3500, 5000, .07, volume=13.5, spec=.8, angle=11, blend=.45, name='Nang'); c = A_ + D_ * 1.02
    for k in range(11): a = k / 11 * 6.283; box('Khoet', (.55, .40, .05), (c.x + .56 * math.cos(a), c.y + .50 * math.sin(a), 3.06 + .012 * k), white, rot=(0, 0, math.degrees(a) + 90 + rn.uniform(-25, 25)))
    scatter([(c.x + rn.gauss(0, .26), c.y + rn.gauss(0, .22), 3.02) for _ in range(9)], LS, (.8, 1.5), tilt=40, name='LaMai')
    lamp('AREA', (3.4, .45, 5.3), (1.0, .5, .3), 420, 6300, 1.6, 1.0, volume=.25, spec=.5, name='TroiMai'); lamp('AREA', (-1.2, -2.7, 1.55), (.1, .6, .3), 62, 5200, 1.0, 1.4, volume=.05, spec=.4, name='CuaSau'); lamp('AREA', (4.2, -2.9, 2.0), (5.4, -.6, .8), 26, 6000, 1.0, 1.0, volume=.1, spec=.2, name='CuoiNha')
    motes((.35, .1, .7), (1.1, 1.0, 1.4), 150, r=(.0003, .0008), strength=.6); fog(.030, (.95, .96, .93), (8, 4.4, 5.4), (1.4, -1.2, 1.0), g=.35, falloff=40, patchy=.5, base=1)
    shot('push', 30, 3.2, (-1.72, .20, .50), (.9, .60, .62), .18, focus=(.37, .34, .03)); bpy.context.scene.render.use_motion_blur = False
    if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')
elif S_ in ('thang01', 'thang02'):      # 01 from behind the dog up the stairs, 02 its face seen from the stairs
    light('dawn', MIST, rot=20, leak=True, air=False, elev=20, azim=60, sun=0, sky=.5, fill=.45, exposure=1.0); ter = pbr('terrazzo_tiles', 1.0, (.80, .72, .64), bump=.15, rough=(-.2, .8), grime=.25, coat=.2); wall = pbr('yellow_plaster', 1.6, (.94, .90, .78), bump=.35, grime=.3, streaks=.1, under=('white_plaster_02', 1.4, .12)); white = pbr('white_plaster_02', 1.8, val=.9)
    floor(-2.6, 5.5, -3.4, 1.05, rough=.55, coat=0); dull = ter.copy(); [S(x.inputs[k], 'default_value', 0) for x in dull.node_tree.nodes if x.type == 'BSDF_PRINCIPLED' for k in ('Specular IOR Level', 'Coat Weight')]; SX, RUN, RISE = .62, .265, .168; WY0, WY1 = .10, .98
    for i in range(14): box('Bac', (RUN + .03, WY1 - WY0, .035), (SX + RUN * (i + .5) - .015, (WY0 + WY1) / 2, RISE * (i + 1) - .0175), ter if S_ == 'thang02' else dull, .006); box('BacF', (RUN, WY1 - WY0, RISE), (SX + RUN * (i + .5) + .005, (WY0 + WY1) / 2, RISE * (i + .5) - .02), white)
    mesh('Bung', [(SX, WY0 + .01, 0), (SX + 14 * RUN, WY0 + .01, 14 * RISE), (SX + 14 * RUN, WY0 + .01, 0)], [(0, 2, 1)], white); box('Hong', (8.4, .2, 5.5), (1.4, 1.15, 2.75), wall); box('Trai', (.2, 5, 5.5), (-2.7, -1.2, 2.75), wall); box('Phai', (.2, 5, 5.5), (5.6, -1.2, 2.75), wall); box('Sau', (8.4, .2, 5.5), (1.4, -3.5, 2.75), wall); box('Tran', (3.6, 5, .2), (-.9, -1.2, 2.95), white); box('Tran2', (8.4, 5, .2), (1.4, -1.2, 5.6), white); box('San2', (5, 1.4 + 1.9, .2), (3.4, -1.85, 2.95), white)
    iron = plain('SatLan', (.05, .055, .05), .45); hr = [(SX + .02 + RUN * i, WY0 + .05, RISE * i + .90) for i in range(15)]; tubes('Tay', [([(SX + .02, WY0 + .05, .88)] + hr[1:], None)], .024, wood, 12, False)
    tubes('Con', [([(SX + RUN * (i + .5) + d, WY0 + .05, RISE * (i + 1)), (SX + RUN * (i + .5) + d, WY0 + .05, RISE * (i + .5) + .90 + d * .63)], None) for i in range(14) for d in (-.066, .066)], .0065, iron, 6); lathe('Tru', [(0, 0), (.045, 0), (.045, .10), (.028, .14), (.034, .5), (.028, .84), (.045, .88), (.045, .93), (.030, .97), (.040, 1.02), (.022, 1.06), (0, 1.07)], wood, 48, (SX + .03, WY0 + .05, 0))
    B = S_ == 'thang02'; up_ = lambda t, a, b: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, (t - a) / (b - a)))); tw = lambda t, a, w=.07: math.exp(-((t - a) / w) ** 2); slippers((.37, .34, 0), -84, gap=.115)
    ear = lambda k: (lambda t: (0, -k * (6 * up_(t, .12, .46) - 6 * tw(t, 1.52)), k * 8)) if B else (lambda t: (0, -k * (10 + 26 * tw(t, .55 if k > 0 else 1.05)), 0))
    d, b = dog((-.25, .52, 0), 90, 'Idle_2', start=12, lie=True, kids=60 if B else 44, lids=float(os.environ.get('MAT_LID', '-1.0')) if B else -.45, iris=float(os.environ.get('MAT_IRIS', '1.0')) if B else 1, trim=.065 if B else 0, coat=((.36, .245, .125), (.67, .485, .270)), belly=((.53, .41, .275), (.81, .70, .53)), blink=(.98,) if B else (), pose={'Head': (lambda t: (-6 + 20 * up_(t, .25, .80), 11 * up_(t, 1.15, 1.60), 0)) if B else (3, 0, 0), 'Neck1': (4, 0, 0), 'Ear1.L': ear(1), 'Ear1.R': ear(-1)})
    lamp('AREA', (3.4, .55, 5.1), (.6, .45, .3), 95 if B else 260, 6600, 1.3, .8, volume=.35, name='TrenLau'); lamp('AREA', (-1.2, -2.7, 1.55), (-.1, .5, .22), 66 if B else 34, 3900, .8, 1.3, volume=.10, spec=.5, name='CuaSau')
    dg_ = [o for o in bpy.data.objects if o == b or o.name.startswith('DogFace')]
    if B: lamp('AREA', (-1.9, 1.0, 1.5), (0, .5, .3), 26, 6800, .7, .7, volume=0, spec=.3, name='Vien'); mat_ = lamp('AREA', (1.30, .17, .93), (.13, .52, .36), 55, 6000, .21, .21, volume=0, spec=1.0, name='DomMat'); mat_.data.diffuse_factor = 0; mat_.data.use_shadow = False; link_light(mat_, dg_, only=True)
    model('plastic_monobloc_chair_01', (-1.75, .55, 0), 150, .95, pick=None); model('potted_plant_01', (-2.2, -.6, 0), 40, .75); motes((.8, .2, 1.3), (3, 2, 2.4), 420); fog(.011, (.95, .95, .95), (8, 4.4, 5.4), (1.4, -1.2, 1.0), g=.6, falloff=40, patchy=.5, base=1)
    shot('push', 90, 3.2, (1.36, .42, .74), (.07, .505, .30), .06, focus=(.13, .52, .34)) if B else shot('push', 30, 3.2, (-1.72, .20, .50), (.9, .60, .62), .18, focus=(.02, .52, .36))
else:
    light('dawn', MIST, leak=True, air=False, sun=0, sky=.2, fill=.10, exposure=.5); GAP = .045; wall = pbr('yellow_plaster', 1.6, (.94, .90, .78), bump=.35, grime=.3, under=('white_plaster_02', 1.4, .12)); floor(-2.5, 2.5, -2.6, 2.6, rough=.16)
    wall_with_hole('Tuong', -2.6, 2.6, 0, 2.9, -.45, .45, 0, 2.1, 0, .16, wall); lf = pbr('rusty_painted_metal', .8, (.42, .62, .54), bump=.35)
    for x in (-.47, .47): box('Khung', (.05, .20, 2.12), (x, .08, 1.06), lf, .005)
    box('Canh', (.888, .04, 2.05), (0, .10, 1.025 + GAP), lf, .004)
    for z, h in ((.42, .56), (1.40, 1.05)):
        for x in (-.21, .21): box('Pano', (.30, .056, h), (x, .10, z), lf, .016); box('PanoT', (.24, .066, h - .08), (x, .10, z), lf, .010)
    for y in (-2.7, 2.7): box('W', (5.4, .2, 2.9), (0, y, 1.45), wall)
    for x in (-2.6, 2.6): box('W', (.2, 5.4, 2.9), (x, 0, 1.45), wall)
    box('T', (5.4, 5.4, .2), (0, 0, 3.0), wall); d, b = dog((-1.05, .46, 0), 90, 'Walk', start=3, kids=18); root = d
    while root.parent: root = root.parent
    move(root, [(0, (-.72, .46, 0)), (SEC, (-.72 + .62 * SEC, .46, 0))]); lamp('SPOT', (.25, 2.45, .34), (0, 0, .02), 340, 4300, .05, volume=.35, spec=0, angle=110, name='BenKia'); lamp('AREA', (0, 1.3, 2.7), (0, .8, 0), 16, 4600, 2.6, 1.4, volume=0, spec=.1, name='TranKia'); lamp('AREA', (-1.9, -2.0, 1.9), (0, 0, .5), 60, 7500, 1.2, 1.2, volume=0, spec=.5, name='Lanh')
    slippers((.62, -.20, 0), 160, color=(.42, .30, .12)); motes((0, -.5, .3), (2, 1.4, .8), 160); fog(.016, (.95, .95, .95), (5, 5, 2.8), (0, 0, 1.0), g=.6, falloff=40, patchy=.4, base=1)
    shot('static', 45, 2.8, (-.10, -1.30, .085), (.03, 0, .12), 0, focus=(0, .02, .02))
if S_ in ('thang01', 'cua01'): bpy.context.scene.render.use_motion_blur = False
done(OUT, 1536, 768)
