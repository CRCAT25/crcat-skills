"""A yellow Vietnamese village dog. Body and clips: Shiba Inu by Quaternius (CC0), smoothed, with real hair.
from dog import dog;  d = dog((0, 0, 0), rot=30, clip='Idle', start=0)   -> armature (height at the back about 0.42 m)
Clips: Attack Death Eating Gallop Gallop_Jump Idle Idle_2 Idle_2_HeadLow Jump_ToIdle Walk. pose={bone: (x, y, z) degrees} bends bones on top.
lie=True lies down like a sphinx; fluff .32 = the short coat of a chó ta, 1.0 = a fluffy Shiba; lean 1.7 = a wiry chó ta, 0 = the plump Shiba.
pose values may be functions of time: {'Head': lambda t: (x, y, z)}. Neck1/Head: +x looks up, +y tilts the head, +z turns to its own left. Tail1/Tail2: z wags.
then=[(clip, second it starts, clip frame it starts from, speed, blend seconds)] plays further clips after the first. blink=(sec, ...) = when it blinks (None = by itself, () = never).
rot 0 faces -Y, 90 faces +X. A negative start freezes the first pose: use Idle first and then=[...] instead."""
import os
from cine import *
GLB = os.path.join(os.environ.get('MTN_PROJECTS', os.path.expanduser('~/ai-video-projects')), 'assets/dog/raw/shiba.glb')


def _ramp(N, L, src, c):
    """Colour over the body: 0 = the darker back, .35 = the coat, 1 = the light belly."""
    r = N.new('ShaderNodeValToRGB'); q = r.color_ramp.elements; q[0].position, q[1].position = 0, 1; q[0].color, q[1].color = (*c[0], 1), (*c[2], 1); q.new(.35).color = (*c[1], 1); L.new(src, r.inputs[0]); return r.outputs[0]


def _coat(name, coat, belly, rough=.5, shine=1.0, follow=.88, through=.15, back=.66):
    """Hair takes its light from the body under it (n_col = world normal of the skin): the dog keeps its form instead of breaking into blotches."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']; dark = lambda c: tuple(v * back for v in c)
    h = N.new('ShaderNodeHairInfo'); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; at = N.new('ShaderNodeHueSaturation'); w = N.new('ShaderNodeVertexColor'); w.layer_name = 'c_col'
    for i in (0, 1): L.new(_ramp(N, L, w.outputs[0], (dark(coat[i]), coat[i], belly[i])), mx.inputs[6 + i])
    L.new(h.outputs['Intercept'], mx.inputs[0]); L.new(mx.outputs[2], at.inputs['Color'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs[3].default_value = .9; mr.inputs[4].default_value = 1.1; L.new(h.outputs['Random'], mr.inputs[0]); L.new(mr.outputs[0], at.inputs['Value'])
    L.new(at.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1 - (1 - rough) * min(1, shine * 2); b.inputs['Specular IOR Level'].default_value = .28 * shine
    b.inputs['Transmission Weight'].default_value = 0; b.inputs['Sheen Weight'].default_value = .15 * shine
    vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'n_col'; de = N.new('ShaderNodeVectorMath'); de.operation = 'MULTIPLY_ADD'; L.new(vc.outputs[0], de.inputs[0]); de.inputs[1].default_value = (2, 2, 2); de.inputs[2].default_value = (-1, -1, -1)
    ge = N.new('ShaderNodeNewGeometry'); mm = N.new('ShaderNodeMix'); mm.data_type = 'VECTOR'; mm.inputs[0].default_value = follow; L.new(ge.outputs['Normal'], mm.inputs[4]); L.new(de.outputs[0], mm.inputs[5])
    no = N.new('ShaderNodeVectorMath'); no.operation = 'NORMALIZE'; L.new(mm.outputs[1], no.inputs[0]); L.new(no.outputs[0], b.inputs['Normal'])
    tr = N.new('ShaderNodeBsdfTranslucent'); L.new(no.outputs[0], tr.inputs['Normal']); ms = N.new('ShaderNodeMixShader'); ms.inputs[0].default_value = through; L.new(at.outputs[0], tr.inputs['Color']); L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


def _skin(name, coat, belly, back=.78):
    m = plain(name, coat[0], .8); N = m.node_tree.nodes; L = m.node_tree.links; mid = lambda c, k=1: tuple((.28 * x + .72 * y) * k for x, y in zip(*c)); w = N.new('ShaderNodeVertexColor'); w.layer_name = 'c_col'
    L.new(_ramp(N, L, w.outputs[0], (mid(coat, back), mid(coat), mid(belly))), next(n for n in N if n.type == 'BSDF_PRINCIPLED').inputs['Base Color']); return m


def _body_maps(body, light):
    """Two byte-colour layers that hair can read: n_col = world normal of the deformed skin, c_col = where the coat is dark, normal or light."""
    me = body.data; n = len(me.vertices); near = [[] for _ in range(n)]
    for a, b in (e.vertices for e in me.edges): near[a].append(b); near[b].append(a)
    w = [0.0] * n; cnt = [0] * n
    for p in me.polygons:
        for v in p.vertices: w[v] += p.material_index in light; cnt[v] += 1
    w = [x / max(1, c) for x, c in zip(w, cnt)]
    for _ in range(3): w = [.45 * w[i] + .55 * sum(w[j] for j in near[i]) / max(1, len(near[i])) for i in range(n)]
    up = (body.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1))).normalized(); ss_ = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - .35) / .6)))
    at = me.attributes.new('b_w', 'FLOAT', 'POINT')
    for i, v in enumerate(me.vertices): at.data[i].value = min(1, max(0, .35 + .65 * w[i] - .35 * ss_(v.normal.dot(up)) * (1 - w[i])))
    for c in ('n_col', 'c_col'): me.color_attributes.new(c, 'BYTE_COLOR', 'CORNER')
    ng = bpy.data.node_groups.new('BodyMaps', 'GeometryNodeTree'); G, K = ng.nodes, ng.links
    for io in ('INPUT', 'OUTPUT'): ng.interface.new_socket('Geometry', in_out=io, socket_type='NodeSocketGeometry')
    gi, go = G.new('NodeGroupInput'), G.new('NodeGroupOutput'); so = G.new('GeometryNodeSelfObject'); oi = G.new('GeometryNodeObjectInfo'); oi.transform_space = 'ORIGINAL'; K.new(so.outputs[0], oi.inputs['Object'])
    td = G.new('FunctionNodeTransformDirection'); K.new(G.new('GeometryNodeInputNormal').outputs[0], td.inputs['Direction']); K.new(oi.outputs['Transform'], td.inputs['Transform']); nz = G.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; K.new(td.outputs[0], nz.inputs[0])
    ma = G.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'; K.new(nz.outputs[0], ma.inputs[0]); ma.inputs[1].default_value = ma.inputs[2].default_value = (.5, .5, .5)
    na = G.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs[0].default_value = 'b_w'; prev = gi.outputs[0]
    for name, src in (('n_col', ma.outputs[0]), ('c_col', na.outputs[0])):
        st = G.new('GeometryNodeStoreNamedAttribute'); st.data_type = 'BYTE_COLOR'; st.domain = 'CORNER'; st.inputs['Name'].default_value = name; K.new(prev, st.inputs[0]); K.new(src, next(x for x in st.inputs if x.name == 'Value' and x.enabled)); prev = st.outputs[0]
    K.new(prev, go.inputs[0]); body.modifiers.new('BodyMaps', 'NODES').node_group = ng


def _face(body, names, fps, blinks):
    """Round wet eyes under lids that blink, and a moulded nose, laid over the flat patches of the low-poly head; they ride on the skin they cover."""
    me = body.data; gi = {g.index: g.name for g in body.vertex_groups}; arm = next(m.object for m in body.modifiers if m.type == 'ARMATURE'); U = Vector((0, -1, 0)); B0 = body.matrix_basis.copy(); rad = math.radians

    def patch(mats, ok):
        ps = [p for p in me.polygons if names[p.material_index] in mats and ok(p.center)]; vs = {v for p in ps for v in p.vertices}; w = {}
        for v in vs:
            for g in me.vertices[v].groups: w[gi[g.group]] = w.get(gi[g.group], 0) + g.weight / len(vs)
        return sum((me.vertices[v].co for v in vs), Vector()) / len(vs), sum((p.normal * p.area for p in ps), Vector()).normalized(), w

    def axes(g): s = U.cross(g).normalized(); return s, g.cross(s).normalized(), g

    def part(name, V, F, mat, at, w, col=None):
        m = bpy.data.meshes.new(name); m.from_pydata(V, [], F); m.materials.append(mat); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
        for p in m.polygons: p.use_smooth = True
        if col:
            a = m.color_attributes.new('iris', 'FLOAT_COLOR', 'POINT')
            for i, c in enumerate(col): a.data[i].color = (*c, 1)
        for b, x in w.items(): o.vertex_groups.new(name=b).add(range(len(V)), x, 'REPLACE')
        o.parent = body.parent; o.matrix_parent_inverse = body.matrix_parent_inverse.copy(); o.matrix_basis = B0 @ Matrix.Translation(at); o.modifiers.new('Arm', 'ARMATURE').object = arm; o.visible_shadow = False; return o

    def ball(rings, seg, f):
        n = len(rings); V = [f(0, 0)] + [f(a, 2 * math.pi * j / seg) for a in rings for j in range(seg)] + [f(math.pi, 0)]; q = lambda i, j: 1 + i * seg + j % seg
        return V, [(0, q(0, j), q(0, j + 1)) for j in range(seg)] + [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(n - 1) for j in range(seg)] + [(len(V) - 1, q(n - 1, j + 1), q(n - 1, j)) for j in range(seg)]
    mix = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b)); ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    wet = plain('DogEyeball', (.02, .01, .005), .07); N = wet.node_tree.nodes; pb = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); vc = N.new('ShaderNodeVertexColor'); vc.layer_name = 'iris'
    for l in list(pb.inputs['Base Color'].links): wet.node_tree.links.remove(l)
    wet.node_tree.links.new(vc.outputs[0], pb.inputs['Base Color']); lid = plain('DogLid', (.080, .052, .031), .65)
    R = .00062; rings = [rad(a) for a in (3, 6, 9, 12, 14, 16, 18, 21, 25, 30, 34, 37, 39, 41, 44, 50, 60, 75, 95, 120, 150)]
    for side in (-1, 1):
        c, n, w = patch(('Eyes_Black', 'Eyes_Pupil'), lambda q: q.x * side > 0); s, u, g = axes((n + Vector((0, 0, -.5))).normalized()); at = c - n * (R - .00021)
        dirn = lambda a, f: g * math.cos(a) + (s * math.cos(f) + u * math.sin(f)) * math.sin(a); V, F = ball(rings, 36, lambda a, f: dirn(a, f) * R)
        tone = lambda a: mix(mix((.003, .002, .0015), mix((.150, .062, .018), (.075, .030, .009), ss(a, 18, 38)), ss(a, 13.5, 17)), (.010, .006, .004), ss(a, 37, 42)); col = [tone(0)] + [tone(math.degrees(a)) for a in rings for _ in range(36)] + [tone(180)]
        part('DogFace_Eye', V, F, wet, at, w, col)
        for up_, a0, a1 in ((True, 25, 150), (False, -33, -140)):
            rows = [(a0, .985), (a0, 1.075)] + [(a0 + (a1 - a0) * i / 12, 1.075) for i in range(1, 13)]; K = 24; dl = lambda a, b: (g * math.cos(a) + u * math.sin(a)) * math.cos(b) + s * math.sin(b)
            V = [dl(rad(a), rad(-90 + 180 * j / K)) * R * k for a, k in rows for j in range(K + 1)]; F = [(i * (K + 1) + j, i * (K + 1) + j + 1, (i + 1) * (K + 1) + j + 1, (i + 1) * (K + 1) + j)[::1 if up_ else -1] for i in range(len(rows) - 1) for j in range(K)]
            o = part('DogFace_Lid', V, F, lid, at, w)
            if up_:
                o.rotation_mode = 'QUATERNION'
                for t in blinks:
                    for dt, k in ((0, 0), (.075, 1), (.115, 1), (.24, 0)): o.matrix_basis = B0 @ Matrix.Translation(at) @ Matrix.Rotation(rad(56 * k), 4, s); o.keyframe_insert('rotation_quaternion', frame=1 + (t + dt) * fps)
    # the nose: broad on top, a groove down the middle, two comma-shaped nostrils
    c, n, w = patch(('Black',), lambda q: abs(q.x) < .0013 and q.z < -.0225); s, u, g = axes(n); hole = plain('DogNoseWet', (.017, .013, .012), .36); N, L = hole.node_tree.nodes, hole.node_tree.links; pb = next(q for q in N if q.type == 'BSDF_PRINCIPLED')
    tc = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 11000; bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .35; bm.inputs['Distance'].default_value = .0006; L.new(tc.outputs['Object'], vo.inputs['Vector']); L.new(vo.outputs['Distance'], bm.inputs['Height']); L.new(bm.outputs[0], pb.inputs['Normal'])

    def nose(a, f):
        x, y, z = math.sin(a) * math.cos(f), math.sin(a) * math.sin(f), math.cos(a); k = 1.0; dip = lambda px, py, pz, r, d: d * math.exp(-((abs(x) - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2) / (2 * r * r))
        k -= dip(.46, -.10, .88, .12, .42) + dip(.68, -.22, .70, .10, .30) + dip(.84, -.30, .45, .09, .18) + .08 * math.exp(-(x / .06) ** 2) * ss(-y, -.35, .1)
        return s * (x * k * (.86 + .15 * y) * .00124) + u * (y * k * .00086) + g * (z * k * .92 * .00086)
    V, F = ball([math.pi * i / 44 for i in range(1, 44)], 72, nose); part('DogFace_Nose', V, F, hole, c - g * .00028, w); me.materials.append(hole); names.append('Black')
    for p in me.polygons:
        if names[p.material_index] == 'Black' and abs(p.center.x) < .0013 and p.center.z < -.0225: p.material_index = len(names) - 1

    # the mouth: a dark lip from under the nose down, then back along both cheeks to a corner that turns up; it lies on the subdivided skin and rides on its weights
    am = next(m for m in body.modifiers if m.type == 'ARMATURE'); am.show_viewport = False; bpy.context.view_layer.update(); ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); tm = ev.to_mesh()
    bv = BVHTree.FromPolygons([v.co.copy() for v in tm.vertices], [tuple(p.vertices) for p in tm.polygons]); ev.to_mesh_clear(); am.show_viewport = True; lip = plain('DogLip', (.020, .013, .011), .58)
    curve = lambda s, ks: next(a[1] + (b[1] - a[1]) * ss(s, a[0], b[0]) for a, b in zip(ks, ks[1:]) if s <= b[0] + 1e-9)

    def lipline(rows):
        P = []
        for o_, d_, r_ in rows:
            h, q, *_ = bv.ray_cast(Vector(o_), Vector(d_).normalized())
            if h: P.append((h + q * .000145, q, r_))
        V, F, W = [], [], []
        for i, (p, q, r_) in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]).normalized(); a = t.cross(q).normalized(); V += [p + a * math.cos(2 * math.pi * j / 10) * r_ + q * math.sin(2 * math.pi * j / 10) * min(r_, .00010) for j in range(10)]
            nb = sorted(((v.co - p).length_squared, v.index) for v in me.vertices)[:4]; k_ = [1 / (d + 1e-9) for d, _ in nb]; row = {}
            for k, (_, vi) in zip(k_, nb):
                for g_ in me.vertices[vi].groups: row[gi[g_.group]] = row.get(gi[g_.group], 0) + g_.weight * k / sum(k_)
            W.append(row)
        for i in range(len(P) - 1): F += [(i * 10 + j, i * 10 + (j + 1) % 10, i * 10 + 10 + (j + 1) % 10, i * 10 + 10 + j) for j in range(10)]
        F += [tuple(range(9, -1, -1)), tuple(range((len(P) - 1) * 10, len(P) * 10))]; o = part('DogFace_Mouth', [Vector(v) for v in V], F, lip, Vector(), {})
        for i, row in enumerate(W):
            for b, x in row.items(): (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add(range(i * 10, i * 10 + 10), x, 'REPLACE')
    ym = ((0, -.02432), (.25, -.02410), (.5, -.02396), (.72, -.02400), (.88, -.02424), (1, -.02462)); rm = ((0, .00008), (.3, .00014), (.75, .00014), (1, .00007))
    for side in (-1, 1): lipline([((0, curve(s_, ym), -.0222 + .0019 * max(0, s_ - .6) / .4), (side * math.sin(rad(min(90, 150 * s_))), 0, -math.cos(rad(min(90, 150 * s_)))), curve(s_, rm)) for s_ in (i / 48 for i in range(49))])
    lipline([((0, -.02495 + .00066 * i / 10, -.05), (0, 0, 1), .00006) for i in range(11)])


def _village(me):
    """From a round Shiba puppy to a chó ta: slimmer cheeks, a longer muzzle, pricked ears."""
    ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
    for v in me.vertices:
        x, y, z = v.co; t = max(0, (-z - .0203) / .0040); up_ = max(0, -y - .0285) if z < -.0145 else 0
        x *= 1 - .26 * math.exp(-((z + .0190) / .0021) ** 2) * ss(y, -.0274, -.0258) - .10 * min(1, t)
        v.co = (x * (1 - .10 * min(1, up_ / .0025)), y - .40 * up_, z - .0014 * min(1.1, t) ** 1.2 + .50 * up_)


def _lean(body, k=1.0, waist=1.0):
    """The model is a plump Shiba; a chó ta is wiry: thinner legs, neck and tail, a waist. Works on the welded mesh along its normals (local axes: x side, -y up, -z forward)."""
    ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); me = body.data; gi = {g.index: g.name for g in body.vertex_groups}; mv = []
    for v in me.vertices:
        w = {gi[g.group]: g.weight for g in v.groups}; T = sum(w.values()) or 1; s = lambda *n: sum(x for q, x in w.items() if q.startswith(n)) / T; x, y, z = v.co; h = -y
        legs = (1 - ss(h, .0088, .0135)) * (.45 + .55 * ss(h, .0006, .0026)); neck = min(1, s('Neck') + .45 * s('Torso3')) * ss(h, .0118, .0150); torso = s('Torso', 'Body') * (1 - legs)
        d = max(.00034 * legs, .00095 * neck, .00036 * torso, .00030 * s('Tail')); tuck = .0016 * math.exp(-((z - .0040) / .0042) ** 2) * ss(v.normal.y, .15, .8) * ss(h, .0080, .0100) * (1 - ss(h, .0135, .0155)) * (1 - ss(abs(x), .0022, .0036))
        mv.append(v.co - v.normal * d * k - Vector((0, tuck * k * waist, 0)))
    for v, c in zip(me.vertices, mv): v.co = c


def _lie(arm, act, d):
    """Lying like a sphinx: the chest on the floor, forelegs out in front, hind legs folded. Head, ears, tail keep the clip's motion."""
    legs = ('Body', 'FrontShoulder', 'FrontUpperLeg', 'FrontLowerLeg', 'BackShoulder', 'BackLeg', 'BackUpperLeg', 'BackLowerLeg', 'IK', 'FF')
    for la in act.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in [f for f in cb.fcurves if any('"' + n in f.data_path for n in legs)]: cb.fcurves.remove(fc)
    bpy.context.view_layer.update(); W = arm.matrix_world.copy(); R0 = arm.parent
    while R0.parent: R0 = R0.parent
    k = R0.scale[0] / .17; L = R0.matrix_world.inverted() @ W                        # work in the dog's own upright space, metres at size .17
    up = Matrix.Scale(.17, 4) @ L; rest = {b.name: up @ b.bone.matrix_local for b in arm.pose.bones}; H = {n: m.translation.copy() for n, m in rest.items()}
    for b in arm.pose.bones:
        if any(b.name.startswith(n) for n in legs): b.matrix_basis = Matrix()

    def put_(name, head, ang=0.0):
        bpy.context.view_layer.update(); arm.pose.bones[name].matrix = up.inverted() @ (Matrix.Translation(head) @ Matrix.Rotation(ang, 4, 'X') @ Matrix.Translation(-H[name]) @ rest[name])
    turn = lambda a0, b0, a1, b1: math.atan2(b1.z - a1.z, b1.y - a1.y) - math.atan2(b0.z - a0.z, b0.y - a0.y)
    dn = Vector((0, 0, -d)); put_('Body', H['Body'] + dn)
    for s in ('.L', '.R'):
        x = H['FrontUpperLeg' + s].x; a0, b0, c0 = H['FrontUpperLeg' + s], H['FrontLowerLeg' + s], H['IKFrontLeg' + s]; l1, l2 = (b0 - a0).length, (c0 - b0).length
        a1 = a0 + dn; b1 = a1 + Vector((0, .82, -.57)) * l1; q = (b1.z - .020) / l2; c1 = b1 + Vector((0, -math.sqrt(1 - q * q), -q)) * l2; c1.x = x * 1.15
        put_('FrontUpperLeg' + s, a1, turn(a0, b0, a1, b1)); put_('FrontLowerLeg' + s, b1, turn(b0, c0, b1, c1)); g = turn(c0, H['FF' + s], c1, c1 + Vector((0, -1, -.12)))
        put_('IKFrontLeg' + s, c1, g); put_('FF' + s, c1 + Matrix.Rotation(g, 3, 'X') @ (H['FF' + s] - c0), g)
        a0, b0, c0, e0 = H['BackLeg' + s], H['BackUpperLeg' + s], H['BackLowerLeg' + s], H['IKBackLeg' + s]; l1, l2, l3 = (b0 - a0).length, (c0 - b0).length, (e0 - c0).length
        out = Vector((.022 if a0.x > 0 else -.022, 0, 0)); a1 = a0 + dn; b1 = a1 + Vector((0, -.80, -.60)) * l1 + out; q = max(-1, min(1, (b1.z - .030) / l2)); c1 = b1 + Vector((0, math.sqrt(1 - q * q), -q)) * l2; e1 = c1 + Vector((0, -.97, -.24)) * l3
        put_('BackLeg' + s, a1, turn(a0, b0, a1, b1)); put_('BackUpperLeg' + s, b1, turn(b0, c0, b1, c1)); put_('BackLowerLeg' + s, c1, turn(c0, e0, c1, e1)); g = turn(e0, H['FFB' + s], e1, e1 + Vector((0, -1, -.12)))
        put_('IKBackLeg' + s, e1, g); put_('FFB' + s, e1 + Matrix.Rotation(g, 3, 'X') @ (H['FFB' + s] - e0), g)


def dog(loc=(0, 0, 0), rot=0.0, clip='Idle', start=0, speed=1.0, size=.17, hair=1.0, pose=None, coat=((.30, .20, .105), (.60, .43, .24)), belly=((.44, .33, .21), (.72, .60, .43)), fps=None, seed=1, eyes=.0007, lie=False, lean=1.7, fluff=.32, kids=80, shine=.0, smooth=True, then=(), blink=None):
    """then: further clips laid over the first, [(clip, second it starts, clip frame it starts from, speed, seconds of blend)]; the last one holds."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=GLB); new_ = [o for o in bpy.data.objects if o not in old]
    arm = next(o for o in new_ if o.type == 'ARMATURE'); body = next(o for o in new_ if o.type == 'MESH' and len(o.data.vertices) > 1000)
    for o in new_:
        if o not in (arm, body) and o.type != 'EMPTY' or o.name.endswith('_end'): bpy.data.objects.remove(o)
    root = bpy.data.objects.new('Dog', None); bpy.context.scene.collection.objects.link(root)
    top = arm
    while top.parent: top = top.parent
    top.parent = root; root.location = loc; root.rotation_euler = (0, 0, math.radians(rot)); root.scale = (size,) * 3
    # clip
    fps = fps or bpy.context.scene.render.fps; act = next(a for a in bpy.data.actions if a.name.split('.')[0].endswith('|' + clip) or a.name.split('.')[0] == clip)
    ad = arm.animation_data or arm.animation_data_create(); ad.action = None
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    st = ad.nla_tracks.new().strips.new(clip, 1, act); k = fps / 24 / speed; st.scale = k; st.repeat = 40; st.frame_start = 1 - start * k; st.frame_end = st.frame_start + (act.frame_range[1] - act.frame_range[0]) * k * 40
    for c2, at, f0, v2, bl in then:
        a2 = next(a for a in bpy.data.actions if a.name.split('.')[0].endswith('|' + c2) or a.name.split('.')[0] == c2); k2 = fps / 24 / v2
        s2 = ad.nla_tracks.new().strips.new(c2, int(2 + at * fps), a2); s2.action_frame_start = f0; s2.scale = k2; s2.frame_start = 1 + at * fps
        s2.frame_end = s2.frame_start + (a2.frame_range[1] - f0) * k2; s2.extrapolation = 'HOLD_FORWARD'; s2.blend_type = 'REPLACE'; s2.use_auto_blend = False; s2.blend_in = bl * fps
    if lie: _lie(arm, act, lie if lie is not True else .172 + .0065 * lean)
    for b, r in (pose or {}).items():
        p = arm.pose.bones[b]; c = p.constraints.new('TRANSFORM') if False else None
        dr = bpy.data.objects.new('Bend_' + b, None)
        bpy.context.scene.collection.objects.link(dr); dr.rotation_euler = [math.radians(v) for v in r] if not callable(r) else (0, 0, 0)
        c = p.constraints.new('COPY_ROTATION'); c.target = dr; c.mix_mode = 'AFTER'; c.owner_space = 'LOCAL'; c.target_space = 'WORLD'   # an object without a parent has no rotation in LOCAL space
        if callable(r):
            for f in range(1, bpy.context.scene.frame_end + 2): dr.rotation_euler = [math.radians(v) for v in r((f - 1) / fps)]; dr.keyframe_insert('rotation_euler', frame=f)
    _village(body.data)
    # smooth body: weld split normals first, then subdivide after the armature
    bpy.context.view_layer.objects.active = body; bpy.ops.object.select_all(action='DESELECT'); body.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
    if lean: _lean(body, lean, 0 if lie else 1)
    try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception: pass
    for p in body.data.polygons: p.use_smooth = True
    s = body.modifiers.new('Sub', 'SUBSURF'); s.levels = s.render_levels = 2
    # materials: fur skin, light fur, wet nose, eyes
    M = body.data.materials; names = [m.name.split('.')[0] for m in M]
    fur = lite = _skin('DogSkin', coat, belly); nose = plain('DogNose', (.012, .010, .009), .5, bump=.4, bscale=60); eye = plain('DogEye', (.014, .007, .003), .30)
    for m_, v_ in ((nose, .3), (eye, .14)): next(n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value = v_
    for i, nme in enumerate(names): M[i] = {'Main': fur, 'Main_Light': lite, 'Black': nose, 'Eyes_Black': eye, 'Eyes_Pupil': eye, 'Eyes_White': eye}.get(nme, fur)
    bpy.context.view_layer.update(); r_ = random.Random(seed * 7 + start); _face(body, names, fps, blink if blink is not None else [t_ for t_ in (r_.uniform(.8, 2.0) + 3.1 * i + r_.uniform(-.5, .5) for i in range(12)) if t_ * fps < bpy.context.scene.frame_end])
    # hair groups by material; the coat lies back toward the tail
    mi = lambda nme: [i for i, x in enumerate(names) if x == nme]; mid = lambda c: (tuple(.45 * a + .55 * b for a, b in zip(*c)), c[1]); _body_maps(body, mi('Main_Light')); CO, CF = _coat('Coat', coat, belly, shine=shine), _coat('CoatFace', mid(coat), mid(belly), shine=shine)
    for tag, mat_i, mt, n in (('Fur', mi('Main'), CO, 15000), ('Belly', mi('Main_Light'), CO, 7000), ('Face', mi('Main'), CF, 5000), ('Muzzle', mi('Main_Light'), CF, 5000)):
        face_ = tag in ('Face', 'Muzzle')
        vg = body.vertex_groups.new(name=tag); ln = body.vertex_groups.new(name=tag + 'Len'); vs = {v for p in body.data.polygons if p.material_index in mat_i for v in p.vertices}
        zs = [v.co for v in body.data.vertices]
        face = [body.data.vertices[v].co.copy() for p in body.data.polygons if names[p.material_index] in ('Black', 'Eyes_Black', 'Eyes_Pupil', 'Eyes_White') for v in p.vertices]
        near = lambda v: min(((v.co - q).length for q in face), default=9)
        gi = {g.index: g.name for g in body.vertex_groups}; hd = lambda v: sum(g.weight for g in body.data.vertices[v].groups if gi[g.group] in ('Head', 'Neck3'))
        for v in vs: vg.add([v], 0.0 if near(body.data.vertices[v]) < eyes * (.85 if face_ else 1) else (min(1, hd(v) * 1.4) if face_ else max(0, 1 - hd(v) * 1.2)), 'REPLACE')
        for v in body.data.vertices:
            w = {gi[g.group]: g.weight for g in v.groups}; head = sum(w.get(b, 0) for b in ('Head', 'Ear1.L', 'Ear2.L', 'Ear3.L', 'Ear4.L', 'Ear1.R', 'Ear2.R', 'Ear3.R', 'Ear4.R')); leg = sum(x for k_, x in w.items() if 'LowerLeg' in k_ or 'FF' in k_ or 'IK' in k_); tail = sum(w.get(b, 0) for b in ('Tail1', 'Tail2', 'Tail3')); neck = sum(w.get(b, 0) for b in ('Neck1', 'Neck2', 'Neck3', 'Torso3'))
            ln.add([v.index], max(.12, .16 if near(v) < eyes * 3 else 0, min(1, .55 - .36 * head - .36 * leg + (.16 - .10 * min(1, lean)) * tail + (.16 - .12 * min(1, lean)) * neck)), 'REPLACE')
        body.data.materials.append(mt); mod = body.modifiers.new(tag, 'PARTICLE_SYSTEM'); ps = mod.particle_system; S = ps.settings; ps.seed = seed
        S.type = 'HAIR'; S.count = int(n * hair); S.hair_length = .034 * fluff; S.hair_step = 4 if kids > 40 else 3; S.render_step = 3; S.display_step = 3; S.emit_from = 'FACE'; S.use_modifier_stack = True; S.use_even_distribution = True
        S.normal_factor = .0060 if face_ else .0075 * (.55 if fluff < .7 else 1); back = body.matrix_world.to_3x3().inverted() @ (root.matrix_world.to_3x3() @ Vector((0, 1, -.12))); back.normalize(); S.object_align_factor = back * (.0022 if face_ else .0066); S.factor_random = .003; S.tangent_factor = .0
        S.child_radius = .010; S.child_type = 'INTERPOLATED'; S.rendered_child_count = kids; S.child_percent = 2 if hasattr(S, 'child_percent') else 0; S.clump_factor = .10 * fluff; S.clump_shape = -.1; S.roughness_1 = .0006 * fluff; S.roughness_2 = .0010 * fluff; S.roughness_endpoint = .0012 * fluff
        S.root_radius = .9; S.tip_radius = .1; S.radius_scale = .00042 * (.55 + .45 * fluff) * max(1, (80 / kids) ** .5 * .85); S.material = len(body.data.materials)
        ps.vertex_group_density = tag; ps.vertex_group_length = tag + 'Len'
    # shadows come from a slightly thinner copy without hair: smooth shading instead of speckles, and no shadow maps of a million hairs
    if smooth:
        px = body.copy(); px.name = 'DogShadow'; bpy.context.scene.collection.objects.link(px)
        for m_ in [m_ for m_ in px.modifiers if m_.type in ('PARTICLE_SYSTEM', 'NODES')]: px.modifiers.remove(m_)
        dm = px.modifiers.new('Thin', 'DISPLACE'); dm.mid_level = 0; dm.strength = -.004 / max(1e-6, body.matrix_world.to_scale()[0]); body.visible_shadow = False
    return arm, body
