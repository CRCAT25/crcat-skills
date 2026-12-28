"""Set-building helpers proven on whole videos: sky, haze, dust, fire, water, roads, woods, ruins, strata. Used from <ep>/blender/<set>.py:
    import sys; sys.path.insert(0, ENGINE); from sets import *
    blender -b -P <set>.py -- blender/out/<shot>.blend [seconds]   the shot's name (SHOT) is the file's name, SEC its length, OUT its path."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dog import *
from vn import *
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; SHOT = os.path.basename(OUT)[:-6]; SEC = float(a[1]) if len(a) > 1 else 4.0
HD = PH + '/hdri/'; MIST, SUNNY, GREY, DAWN, MOON, MORN = (HD + n + '_puresky.hdr' for n in ('kloofendal_misty_morning', 'kloofendal_48d_partly_cloudy', 'overcast_soil', 'qwantani_dawn', 'qwantani_moonrise', 'qwantani_morning'))
FPS = 60
EPB = os.path.abspath(OUT).split('/blender/')[0] + '/blender' if '/blender/' in os.path.abspath(OUT) else os.path.dirname(os.path.abspath(OUT))      # <ep>/blender: caches live in its cache/ folder


def start(samples=32): new(SEC, FPS, samples=samples)


def knob(o, prop, ks, ease=0.0):
    """Key a single number on anything: knob(lamp.data, 'energy', [(0, 10), (1.2, 0)]). Steps when two keys share a time."""
    for t, v in ks: setattr(o, prop, v); o.keyframe_insert(prop, frame=1 + t * FPS)


def move(o, ks, rot=None):
    """Positions (and turns, in degrees) through marks: move(o, [(0, (x, y, z)), (2, (...))], [(0, (0, 0, 0)), ...])."""
    for t, p in ks: o.location = p; o.keyframe_insert('location', frame=1 + t * FPS)
    for t, r in rot or []: o.rotation_euler = [math.radians(x) for x in r]; o.keyframe_insert('rotation_euler', frame=1 + t * FPS)


def ground(name, x0, x1, y0, y1, n, f, mat, uv=1.0):
    """A height field z = f(x, y), about n cells along x, smooth-shaded."""
    m = max(2, round(n * (y1 - y0) / (x1 - x0))); V = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m) for j in range(m + 1) for i in range(n + 1)]
    V = [(x, y, f(x, y)) for x, y in V]; w = n + 1
    return mesh(name, V, [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(m) for i in range(n)], mat, True)


def sheet(name, x0, x1, y0, y1, z, mat, tilt=0.0, ks=None):
    """A water plane; tilt (metres of fall over its length in y) makes its edge creep; ks = [(second, z)...]."""
    o = mesh(name, [(x0, y0, tilt / 2), (x1, y0, tilt / 2), (x1, y1, -tilt / 2), (x0, y1, -tilt / 2)], [(0, 1, 2, 3)], mat); o.location.z = z
    if ks: keys(o, 'location', [(t, (0, 0, q)) for t, q in ks], ease=.1)
    return o


def muddy(ob, z=.03, soft=.02, color=(.10, .068, .036), specks=.45):
    """Dried mud on a thing: solid below z (its own metres), specks above."""
    ob.data = ob.data.copy(); m = ob.data.materials[0].copy(); ob.data.materials[0] = m; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); t = T(nt)
    tc = t('ShaderNodeTexCoord').outputs['Object']; sp_ = t('ShaderNodeSeparateXYZ'); nt.links.new(tc, sp_.inputs[0]); nz = t('ShaderNodeTexNoise', Scale=26.0, Detail=6.0); nt.links.new(tc, nz.inputs['Vector']); n2 = t('ShaderNodeTexNoise', Scale=95.0, Detail=4.0); nt.links.new(tc, n2.inputs['Vector'])
    def math_(op, a, c=None, clamp=False):
        q = nt.nodes.new('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp
        for i, v in enumerate((a, c)):
            if v is None: continue
            if hasattr(v, 'links'): nt.links.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    line = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', nz.outputs[0], .5), .09), z); low = math_('DIVIDE', math_('SUBTRACT', line, sp_.outputs[2]), soft, True); spk = math_('MULTIPLY', math_('SUBTRACT', n2.outputs[0], 1 - specks), 9.0, True); f = math_('MAXIMUM', low, math_('MULTIPLY', spk, .85), True)
    for sock, val in (('Base Color', (*color, 1)), ('Roughness', .75)):
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(f, mx.inputs[0]); s = b.inputs[sock]
        if s.links: nt.links.new(s.links[0].from_socket, mx.inputs[6])
        else: mx.inputs[6].default_value = s.default_value if sock == 'Base Color' else (s.default_value,) * 3 + (1,)
        mx.inputs[7].default_value = val if sock == 'Base Color' else (val, val, val, 1); nt.links.new(mx.outputs[2], s)
    return ob


def link_light(lamp, obs, only=False):
    """This lamp leaves the things in obs alone, or with only=True lights nothing else (their shadows stay as they were)."""
    c = lamp.light_linking.receiver_collection
    if not c: c = bpy.data.collections.new('Nhan_' + lamp.name); lamp.light_linking.receiver_collection = c
    for o in obs: c.objects.link(o)
    for q in c.collection_objects: q.light_linking.link_state = 'INCLUDE' if only else 'EXCLUDE'


def no_sun(*obs):
    """Take the hard sun off these things (fur under a hard sun turns to speckles); light them with soft lamps instead."""
    for s in [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']: link_light(s, obs)


def murk(color=(.16, .125, .05), reach=1.6, power=1.5, strength=1.0):
    """Cloudy water: every material sinks into one colour with distance from the lens (call it last, before done)."""
    for m in [m for m in bpy.data.materials if m.use_nodes and m.name != 'Air']:
        nt = m.node_tree; out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.inputs['Surface'].links), None)
        if not out: continue
        src = out.inputs['Surface'].links[0].from_socket; t = T(nt); cd = t('ShaderNodeCameraData'); q = nt.nodes.new('ShaderNodeMath'); q.operation = 'DIVIDE'; nt.links.new(cd.outputs['View Distance'], q.inputs[0]); q.inputs[1].default_value = reach
        p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; nt.links.new(q.outputs[0], p.inputs[0]); p.inputs[1].default_value = power; e = nt.nodes.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = -1.0; nt.links.new(p.outputs[0], e.inputs[0])
        x = nt.nodes.new('ShaderNodeMath'); x.operation = 'EXPONENT'; nt.links.new(e.outputs[0], x.inputs[0]); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
        mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(x.outputs[0], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(src, mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])


def drape(name, verts, faces, hit, mat, frames=90, pins=None, stiff=8.0, mass=.25, thick=.006, wind=None):
    """Real cloth: let a flat mesh fall over the objects in hit, freeze it, smooth it. pins = vertex numbers that stay put."""
    sc = bpy.context.scene; o = mesh(name, verts, faces, mat, True)
    for h in hit: h.modifiers.new('va', 'COLLISION'); h.collision.thickness_outer = thick; h.collision.use_culling = False; h.collision.cloth_friction = 25; h.collision.damping = .6
    if pins: g = o.vertex_groups.new(name='pin'); g.add(pins, 1.0, 'REPLACE')
    c = o.modifiers.new('vai', 'CLOTH'); c.settings.quality = 12; c.collision_settings.collision_quality = 6; c.settings.mass = mass; c.settings.tension_stiffness = c.settings.compression_stiffness = c.settings.shear_stiffness = stiff; c.settings.bending_stiffness = stiff * .02; c.settings.air_damping = 2.0
    c.collision_settings.distance_min = thick; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = thick * .7
    if pins: c.settings.vertex_group_mass = 'pin'
    c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; sc.frame_set(1)
    for h in hit:
        for m in [m for m in h.modifiers if m.type == 'COLLISION']: h.modifiers.remove(m)
    for p in me.polygons: p.use_smooth = True
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = 1
    return o


def grid(x0, x1, y0, y1, n, m, f):
    """Vertices and faces of a sheet: f(x, y) -> (x, y, z)."""
    V = [f(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / m) for j in range(m + 1) for i in range(n + 1)]
    return V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]


def puff(loc, t0, r=.8, density=2.0, color=(.75, .70, .62), life=3.0, flat=.6, rise=.25, seed=0):
    """A burst of dust at t0 seconds: a ball of torn volume that swells, thins and drifts."""
    o = box('Bui', (2.6, 2.6, 2.6), loc); o.visible_shadow = False; m = bpy.data.materials.new('Bui'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t('ShaderNodeTexCoord').outputs['Object']
    n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=p, Scale=1.7, Detail=6.0, Roughness=.62, Distortion=.6); drive(n.inputs['W'], '%f+frame/%d*0.30' % (seed * 7.3, FPS)); ln = t('ShaderNodeVectorMath', dict(operation='LENGTH')); nt.links.new(p, ln.inputs[0])
    rad = t.math('ADD', ln.outputs['Value'], t.math('MULTIPLY', t.math('SUBTRACT', n.outputs[0], .5), 1.5)); d = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(rad, .25, 1.0, 1.0, 0.0), t.ramp(ln.outputs['Value'], .70, 1.22, 1.0, 0.0)), t.ramp(n.outputs[0], .30, .62)); k = t('ShaderNodeValue'); den = t.math('MULTIPLY', d, k.outputs[0])
    v = t('ShaderNodeVolumePrincipled', Color=col(color), Density=den, Anisotropy=.35); nt.links.new(v.outputs[0], t('ShaderNodeOutputMaterial').inputs['Volume']); o.data.materials.append(m)
    for q, s, a in ((0, .0, 0), (.02, .10, 6), (.12, .38, 3.2), (.35, .68, 1.5), (.8, .92, .75), (life, 1.25, 0)):
        k.outputs[0].default_value = density * a; k.outputs[0].keyframe_insert('default_value', frame=1 + (t0 + q) * FPS); o.scale = (max(.001, r * s), max(.001, r * s), max(.001, r * s * flat)); o.keyframe_insert('scale', frame=1 + (t0 + q) * FPS); o.location = (loc[0], loc[1], loc[2] + rise * s); o.keyframe_insert('location', frame=1 + (t0 + q) * FPS)
    return o


def billow(base, size, t0, density=2.6, color=(.75, .70, .62), life=4.0, scale=2.4, seed=0, warp=.55, thin=.45, delay=0):
    """Dust rolling out over a surface from t0 seconds: ONE still box (base = middle of its floor, size in metres) in which a torn, noisy front spreads and thins.
    Better than several puff()s, which read as grey balls. Give it its own soft lamp (volume > 1) or only the part in the sun shows."""
    (sx, sy, sz) = size; o = box('Bui', size, (base[0], base[1], base[2] + sz / 2)); o.visible_shadow = False; m = bpy.data.materials.new('BuiLan'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); p = t('ShaderNodeTexCoord').outputs['Object']
    def vec(op, a, b):
        n = t('ShaderNodeVectorMath', dict(operation=op)); nt.links.new(a, n.inputs[0])
        if hasattr(b, 'links'): nt.links.new(b, n.inputs[1])
        elif b is not None: n.inputs[1].default_value = b
        return n.outputs['Value' if op == 'LENGTH' else 'Vector']
    big = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=p, Scale=scale * .55, Detail=3.0, Roughness=.55); drive(big.inputs['W'], '%f+frame/%d*0.22' % (seed * 5.1, FPS))
    fine = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=p, Scale=scale * 1.9, Detail=7.0, Roughness=.62, Distortion=.4); drive(fine.inputs['W'], '%f+frame/%d*0.45' % (seed * 3.7 + 9, FPS))
    q = vec('ADD', p, (0, 0, sz / 2)); q = vec('ADD', q, vec('MULTIPLY', vec('SUBTRACT', big.outputs['Color'], (.5, .5, .5)), (warp * 2, warp * 2, warp * 1.6))); r = vec('LENGTH', vec('MULTIPLY', q, (2.25 / sx, 2.25 / sy, 1.12 / sz)), None)
    g = t('ShaderNodeValue'); k = t('ShaderNodeValue'); e = vec('MULTIPLY', p, (2 / sx, 2 / sy, 2 / sz)); s = t('ShaderNodeSeparateXYZ'); nt.links.new(e, s.inputs[0]); edge = t.math('MAXIMUM', t.math('ABSOLUTE', s.outputs[0], 0), t.math('MAXIMUM', t.math('ABSOLUTE', s.outputs[1], 0), s.outputs[2]))
    d = t.math('MULTIPLY', t.ramp(t.math('DIVIDE', r, g.outputs[0]), .35, 1.0, 1.0, 0.0), t.math('MULTIPLY', t.ramp(fine.outputs[0], .36, .66), t.ramp(edge, .78, .99, 1.0, 0.0)))
    v = t('ShaderNodeVolumePrincipled', Color=col(color), Density=t.math('MULTIPLY', d, k.outputs[0]), Anisotropy=.3); nt.links.new(v.outputs[0], t('ShaderNodeOutputMaterial').inputs['Volume']); o.data.materials.append(m)
    for x, a, b in ((0, .02, 0), (.05, .16, 3.4), (.18, .40, 3.0), (.45, .66, 2.0), (1.0, .86, 1.25), (2.0, 1.0, thin * 1.6), (life, 1.12, thin)):
        f = 1 + (t0 + delay + x) * FPS; g.outputs[0].default_value = a; g.outputs[0].keyframe_insert('default_value', frame=f); k.outputs[0].default_value = density * b; k.outputs[0].keyframe_insert('default_value', frame=f)
    return o


def crumble(name, c, size, z0, z1, t0, mat, n=(5, 4), seed=1, spin=(18, -10), burst=1.0, back=None, rest=None):
    """A slab lets go at t0 seconds from height z0, turns a little, lands at z1 and breaks into shards. Returns (shards, landing time)."""
    rn = random.Random(seed); (w, d, th), (nx, ny) = size, n; J = [[((i / nx - .5 + (rn.uniform(-.3, .3) / nx if 0 < i < nx else rn.uniform(-.5, .1) / nx * (1 if i else -1))) * w, (j / ny - .5 + (rn.uniform(-.3, .3) / ny if 0 < j < ny else rn.uniform(-.5, .1) / ny * (1 if j else -1))) * d) for i in range(nx + 1)] for j in range(ny + 1)]
    fall = math.sqrt(2 * (z0 - z1) / 9.81); T1 = t0 + fall; out = []
    for j in range(ny):
        for i in range(nx):
            q = [J[j][i], J[j][i + 1], J[j + 1][i + 1], J[j + 1][i]]; m = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4); V = [((p[0] - m[0]), (p[1] - m[1]), z) for z in (-th / 2, th / 2) for p in q]
            o = mesh(name, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat); bev(o, th * .12, 1); v = Vector((m[0] * 1.6 + rn.gauss(0, .35), m[1] * 1.6 + rn.gauss(0, .35), rn.uniform(.4, 1.5))) * burst; w_ = Vector([rn.uniform(-260, 260) for _ in range(3)]); P = []; R_ = []
            sx, sy = (math.radians(a) for a in spin); base = Vector((c[0] + m[0], c[1] + m[1], 0)); zr = (rest(base.x, base.y) if rest else z1) + th * rn.uniform(.5, 1.3); g0 = None
            for k in range(0, int(SEC * 30) + 2):
                t = k / 30
                if t <= t0: p = Vector((base.x, base.y, z0)); r = Vector((0, 0, 0))
                elif t <= T1: u = (t - t0) / fall; p = Vector((base.x, base.y, z0 - .5 * 9.81 * (t - t0) ** 2 + (m[1] * math.sin(sx * u) - m[0] * math.sin(sy * u)))); r = Vector((spin[0] * u, spin[1] * u, 0))
                else:
                    u = t - T1; z = zr + v.z * u - 4.9 * u * u; hit = v.z / 4.9; u2 = min(u, hit); p = Vector((base.x + v.x * u2, base.y + v.y * u2, max(zr, z))); r = Vector((spin[0], spin[1], 0)) + w_ * u2
                    if u >= hit: r = Vector([round(a / 180) * 180 + (a - round(a / 180) * 180) * .15 for a in r[:2]] + [r.z])
                P.append((t, p)); R_.append((t, r))
            move(o, P, R_); out.append(o)
    return out, T1


def starry(center=(0, 1, .6), tilt=60.0, strength=1.0, fill=.02, tint=(1, 1, 1)):
    """The real Milky Way (NASA star map) as the sky: its bright heart sits in direction center, the band leans tilt degrees from the horizon."""
    world(PH.rsplit('/', 1)[0] + '/nasa/milkyway_2020_4k.exr', strength, fill, 0, tint); v = lambda ra, de: Vector((math.cos(math.radians(de)) * math.cos(math.radians(ra)), math.cos(math.radians(de)) * math.sin(math.radians(ra)), math.sin(math.radians(de))))
    G, N_ = v(266.4, -28.9), v(192.86, 27.13); N_ = (N_ - G * N_.dot(G)).normalized(); g = Vector(center).normalized(); side = g.cross(Vector((0, 0, 1))).normalized(); up = side.cross(g).normalized(); a_ = math.radians(tilt); n = (up * math.cos(a_) + side * math.sin(a_)).normalized()
    I = Matrix((G, N_, G.cross(N_))).transposed(); W_ = Matrix((g, n, g.cross(n))).transposed(); R_ = I @ W_.transposed()
    nt = bpy.context.scene.world.node_tree; next(q for q in nt.nodes if q.type == 'MAPPING').inputs['Rotation'].default_value = R_.to_euler('XYZ')
    env = next(q for q in nt.nodes if q.type == 'TEX_ENVIRONMENT'); ends = [k.to_socket for k in env.outputs[0].links]; t = T(nt); d = t('ShaderNodeTexCoord').outputs['Generated']; c = t('ShaderNodeGamma', Color=env.outputs[0], Gamma=1.95).outputs[0]; lum = t('ShaderNodeRGBToBW', Color=c).outputs[0]; grey = t('ShaderNodeCombineXYZ', X=t.math('MULTIPLY', lum, .88), Y=t.math('MULTIPLY', lum, .97), Z=t.math('MULTIPLY', lum, 1.18)).outputs[0]; c = t.mix(.38, c, grey); fb = t.ramp(t('ShaderNodeTexNoise', Vector=d, Scale=120.0, Detail=6.0, Roughness=.6).outputs[0], .30, .70, .80, 1.25); c = t.mix(1.0, c, t('ShaderNodeCombineXYZ', X=fb, Y=fb, Z=fb).outputs[0], 'MULTIPLY'); add = []
    for sc, r_, gain, pw, wt in ((80.0, .070, 26.0, 6.0, 0), (190.0, .105, 14.0, 3.6, 0), (380.0, .20, 9.0, 1.7, 1)):
        vo = t('ShaderNodeTexVoronoi', Vector=d, Scale=sc); q = t('ShaderNodeSeparateXYZ', Vector=vo.outputs['Color']); k = t.math('MULTIPLY', t.ramp(vo.outputs['Distance'], r_ * .35, r_, 1, 0, True), t.math('MULTIPLY', t.math('POWER', q.outputs['X'], pw), gain)); k = t.math('MULTIPLY', k, t.ramp(lum, .01, .30, .10, 1.0)) if wt else k; add.append(t.mix(1.0, t.mix(q.outputs['Y'], (1.0, .80, .62), (.72, .84, 1.0)), t('ShaderNodeCombineXYZ', X=k, Y=k, Z=k).outputs[0], 'MULTIPLY'))
    for a_ in add: c = t.mix(1.0, c, a_, 'ADD')
    for s_ in ends: nt.links.new(c, s_)


def washing(x0, x1, y, z, n=6, seed=1, line=True):
    """Clothes on a line along x: shirts, trousers and a towel, each with its own hang and folds."""
    rn = random.Random(seed); C = [(.62, .63, .60), (.07, .12, .22), (.45, .08, .07), (.62, .50, .26), (.16, .28, .22), (.55, .38, .40), (.05, .05, .06), (.30, .42, .52)]; out = []
    if line: tubes('DayPhoi', [([(x0 - .15 + (x1 - x0 + .3) * i / 12, y, z + .03 - .05 * math.sin(math.pi * i / 12)) for i in range(13)], None)], .003, plain('DayPhoi', (.10, .22, .32), .6), 6)
    for k in range(n):
        cx = x0 + (x1 - x0) * (k + .5) / n + rn.uniform(-.05, .05); kind = rn.choice('aaaqk'); W_, H_ = (.36, .66) if kind == 'a' else (.20, .92) if kind == 'q' else (.24, .80); a_ = rn.uniform(0, 9); N = 28; V = []; F = []; sc = rn.uniform(.82, 1.05)
        inside = lambda u, w: (abs(u) < .52 or (w < .34 and abs(u) < 1.0 - .5 * w and w > .12 * abs(u))) and not (w < .07 and abs(u) < .20) if kind == 'a' else (w < .42 or abs(u) > .07) if kind == 'q' else True
        for j in range(N + 1):
            for i in range(N + 1): u, w = i / N * 2 - 1, j / N; V.append((cx + u * W_ * sc * (1 - .10 * w), y + .035 * w * math.sin(u * 7 + a_) + .02 * math.sin(u * 15 + a_ * 2 + w * 3) * w + .012 * math.sin(w * 9 + a_), z - w * H_ * sc))
        for j in range(N):
            for i in range(N):
                if inside((i + .5) / N * 2 - 1, (j + .5) / N): q = j * (N + 1) + i; F.append((q, q + 1, q + N + 2, q + N + 1))
        o = mesh('AoQuan', V, F, plain('Vai%d' % rn.randrange(99), C[rn.randrange(len(C))], .9, bump=.3, bscale=300), True); out.append(o)
    return out


def decal(name, pic, x, z, w, h, y, tint=(.10, .12, .35), wear=.5):
    """Stencil paint on a wall facing -Y: the dark part of the picture stays, the rest is clear."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); uv = t('ShaderNodeTexCoord').outputs['UV']; im = t('ShaderNodeTexImage', dict(image=bpy.data.images.load(pic, check_existing=True)), Vector=uv)
    n = t('ShaderNodeTexNoise', Vector=t('ShaderNodeTexCoord').outputs['Object'], Scale=11.0, Detail=8.0, Roughness=.7).outputs[0]; k = t.math('MULTIPLY', t.math('SUBTRACT', 1.0, t('ShaderNodeRGBToBW', Color=im.outputs[0])), t.ramp(n, wear - .12, wear + .12, .85, .1))
    b = t('ShaderNodeBsdfPrincipled', Base_Color=col(tint), Roughness=.8, Alpha=k); nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface'])
    return mesh(name, [(x, y, z), (x + w, y, z), (x + w, y, z + h), (x, y, z + h)], [(0, 1, 2, 3)], m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])


def bob(o, amp=.02, turn=3.0, drift=(0, 0), period=2.6, phase=0.0):
    """Something afloat: rises, tips and drifts."""
    p = o.location.copy(); r = o.rotation_euler.copy()
    for i in range(int(SEC * 6) + 2):
        t = i / 6; w_ = 6.283 * t / period + phase; o.location = p + Vector((drift[0] * t, drift[1] * t, amp * math.sin(w_))); o.rotation_euler = (r[0] + math.radians(turn) * math.sin(w_ * .9 + 1), r[1] + math.radians(turn) * math.cos(w_ * 1.1), r[2] + math.radians(turn * 1.2) * math.sin(w_ * .37))
        o.keyframe_insert('location', frame=1 + t * FPS); o.keyframe_insert('rotation_euler', frame=1 + t * FPS)


def haze(reach=140.0, h=6.0, color=(.55, .63, .72), eye=12.0, z0=0.0, to=None, glow=(1.0, .62, .34), p=5.0, base=.15, patch=.5, strength=1.0, size=70.0, far=1600, top=900, look=None):
    """Mist over a whole city, worked out inside every surface instead of in a volume, so it reaches to the horizon and costs nothing.
    reach = metres of ground mist until things sink; h = its thickness; eye = lens height, a number or [(second, z)...]; to = (elev, azim) of the sun: the mist glows (glow) that way; strength may be [(second, value)...]. Call it last, before done."""
    g = bpy.data.node_groups.new('Suong', 'ShaderNodeTree'); g.interface.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); t = T(g); gi, go = t('NodeGroupInput'), t('NodeGroupOutput')
    geo = t('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; d = t('ShaderNodeCameraData').outputs['View Distance']; z = t('ShaderNodeSeparateXYZ', Vector=pos).outputs['Z']; zc = t('ShaderNodeValue'); st = t('ShaderNodeValue')
    for n, v in ((zc, eye), (st, strength)):
        if isinstance(v, (int, float)): n.outputs[0].default_value = v
        else: knob(n.outputs[0], 'default_value', v)
    E = lambda q: t.math('EXPONENT', t.math('DIVIDE', t.math('SUBTRACT', z0, t.math('MAXIMUM', q, z0)), h)); up_ = t.math('SUBTRACT', z, zc.outputs[0]); dz = t.math('MULTIPLY', t.math('MAXIMUM', t.math('ABSOLUTE', up_), .06), t.math('SUBTRACT', t.math('MULTIPLY', t.math('GREATER_THAN', up_, 0.0), 2.0), 1.0)); zq = t.math('ADD', zc.outputs[0], dz)
    col_ = t.math('MULTIPLY', t.math('DIVIDE', t.math('SUBTRACT', E(zc.outputs[0]), E(zq)), dz), h); ns = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=pos, Scale=1 / size, Detail=4.0, Roughness=.55); drive(ns.inputs['W'], 'frame/%d*0.03' % FPS)
    I = t.math('MULTIPLY', t.math('DIVIDE', d, reach), t.math('ADD', base, t.math('MULTIPLY', t.math('MAXIMUM', col_, 0.0), t.ramp(ns.outputs[0], .36, .64, 1 - patch, 1 + patch)))); f = t.math('SUBTRACT', 1.0, t.math('EXPONENT', t.math('MULTIPLY', I, -1.0)))
    c = col(color)
    if to:
        el, az = (math.radians(q) for q in to); v = t('ShaderNodeVectorMath', dict(operation='DOT_PRODUCT'), i0=geo.outputs['Incoming'], i1=(-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))); c = t.mix(t.math('POWER', t.math('MAXIMUM', v.outputs['Value'], 0.0), p), color, glow)
    em = t('ShaderNodeEmission', Color=c, Strength=st.outputs[0]); mx = t('ShaderNodeMixShader'); g.links.new(f, mx.inputs[0]); g.links.new(gi.outputs[0], mx.inputs[1]); g.links.new(em.outputs[0], mx.inputs[2]); g.links.new(mx.outputs[0], go.inputs[0])
    n = 96; V = [(far * math.cos(i / n * 6.2832), far * math.sin(i / n * 6.2832), q) for q in (-30, 0, top * .1, top * .3, top) for i in range(n)]; rm = bpy.data.materials.new('ChanTroi'); rm.use_nodes = True; nt = rm.node_tree; nt.nodes.clear(); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(tr.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs['Surface']); rm.surface_render_method = 'BLENDED'
    o = mesh('ChanTroi', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(4) for i in range(n)], rm, True); o.visible_shadow = False; o.visible_diffuse = o.visible_glossy = False
    for m in [m for m in bpy.data.materials if m.use_nodes and m.name != 'Air']:
        nt = m.node_tree; out = next((q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL' and q.inputs['Surface'].links), None)
        if not out: continue
        src = out.inputs['Surface'].links[0].from_socket; k = nt.nodes.new('ShaderNodeGroup'); k.node_tree = g; nt.links.new(src, k.inputs[0]); nt.links.new(k.outputs[0], out.inputs['Surface'])
        if m == rm:
            q = T(nt); fz = q('ShaderNodeSeparateXYZ', Vector=q('ShaderNodeNewGeometry').outputs['Position']).outputs['Z']; mq = q('ShaderNodeMixShader'); nt.links.new(q.ramp(fz, 0, top * .96, 0, 1, True), mq.inputs[0]); nt.links.new(k.outputs[0], mq.inputs[1]); nt.links.new(tr.outputs[0], mq.inputs[2]); nt.links.new(mq.outputs[0], out.inputs['Surface'])
    return g


def rod(pts, rad, seg=14, ridge=0.0, seed=0, flat=1.0):
    """Vertices and faces of a round bar along pts (rad: one number or one per point), always the same count, so growth stages can be morphed."""
    P_ = [Vector(p) for p in pts]; n = len(P_); rr = rad if hasattr(rad, '__len__') else [rad] * n; V = []; nm = None
    for i, p in enumerate(P_):
        d = (P_[min(n - 1, i + 1)] - P_[max(0, i - 1)]).normalized(); nm = (nm - d * nm.dot(d)).normalized() if nm else d.orthogonal().normalized(); b = d.cross(nm)
        for k in range(seg):
            a = 6.28318 * k / seg; q = 1 + (ridge * noise.noise(Vector((math.cos(a) * 2.2 + seed, math.sin(a) * 2.2, i * .16))) if ridge else 0); V.append(p + (nm * math.cos(a) + b * math.sin(a) * flat) * rr[i] * q)
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    return V, F + [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]


def morph(name, stages, F, at, mat=None, rate=30, smooth=True):
    """One mesh living through several shapes: stages = lists of vertices, at(t) = which stage at second t (1.5 = halfway between 1 and 2)."""
    o = mesh(name, stages[0], F, mat, smooth); o.shape_key_add(name='0'); K = []
    for i, V in enumerate(stages[1:]): k = o.shape_key_add(name=str(i + 1)); k.data.foreach_set('co', np.array([tuple(v) for v in V], 'f').ravel()); k.value = 0; K.append(k)
    for f in range(int(SEC * rate) + 2):
        s = at(f / rate)
        for i, k in enumerate(K): k.value = max(0.0, 1 - abs(s - i - 1)); k.keyframe_insert('value', frame=1 + f / rate * FPS)
    return o


def bake(o, fn, rate=30, scale=False):
    """Hand-animated physics: fn(t) -> (position, (rx, ry, rz) in degrees[, scale]) sampled at rate per second."""
    for f in range(int(SEC * rate) + 2):
        q = fn(f / rate); o.location = q[0]; o.rotation_euler = [math.radians(a) for a in q[1]]; o.keyframe_insert('location', frame=1 + f / rate * FPS); o.keyframe_insert('rotation_euler', frame=1 + f / rate * FPS)
        if scale: o.scale = (q[2],) * 3 if isinstance(q[2], (int, float)) else q[2]; o.keyframe_insert('scale', frame=1 + f / rate * FPS)
    return o


def paintv(o, name, vals):
    """A number per vertex (0..1) that stain() can use as a mask: rust runs, droppings, moss in a crack."""
    a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(vals, 'f')); return o


def stain(m, name, color, rough=None, mode='MIX', amount=1.0, new=True, noise_=0.0):
    """Paint color on a finished material wherever the vertex mask 'name' says so. rough also changes the shine there."""
    if new: m = m.copy()
    nt = m.node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); f = t('ShaderNodeAttribute', dict(attribute_name=name)).outputs['Fac']
    if noise_: f = t.math('MULTIPLY', f, t.math('ADD', 1 - noise_ * .5, t.math('MULTIPLY', t.math('SUBTRACT', t('ShaderNodeTexNoise', Vector=t('ShaderNodeTexCoord').outputs['Object'], Scale=90.0, Detail=6.0, Roughness=.7).outputs[0], .5), noise_ * 2.4)), clamp=True)
    f = t.math('MULTIPLY', f, amount, clamp=True); s = b.inputs['Base Color']; src = s.links[0].from_socket if s.links else tuple(s.default_value)[:3]; nt.links.new(t.mix(f, src, color, mode), s)
    if rough is not None: s = b.inputs['Roughness']; src = s.links[0].from_socket if s.links else s.default_value; nt.links.new(t.fmix(f, src, rough), s)
    return m


def ico(name, r=1.0, sub=2, rough=0.0, seed=0, mat=None, flat=(1, 1, 1), freq=1.6):
    """A pebble, a seed, a clot: a ball dented by noise."""
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new(name)
    for v in bm.verts: p = v.co.copy(); v.co = Vector((p.x * flat[0], p.y * flat[1], p.z * flat[2])) * r * (1 + rough * noise.noise(p * freq + Vector((seed * 3.7, seed, 0))))
    bm.to_mesh(me); bm.free(); o = put(me, name); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if mat: me.materials.append(mat)
    return o


bark = lambda **k: pbr('japanese_camphor_bark', .55, **{**dict(tint=(.31, .285, .24), bump=1.0, moss=.55, sat=.55, grime=.3), **k})


def giant(x, y, r=.8, h=16, seed=1, mat=None, fins=6):
    """A forest giant: a fluted trunk on plank buttresses."""
    rr = random.Random(seed); A_ = [rr.uniform(0, 6.283) for _ in range(fins)]; n, m = 96, 60; V = []; ph = rr.uniform(0, 9); lx, ly = rr.uniform(-.06, .06), rr.uniform(-.06, .06)
    for j in range(m + 1):
        z = h * (j / m) ** 1.7
        for i in range(n):
            a = i / n * 6.2832; fin = max(math.exp(-((math.atan2(math.sin(a - b), math.cos(a - b)) / .16) ** 2)) for b in A_); w_ = r * (1 - .035 * z) * (1 + .10 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z * .35 + ph)))) + fin * r * 2.0 * math.exp(-z / (.95 * r + .3)); V.append((x + lx * z + w_ * math.cos(a), y + ly * z + w_ * math.sin(a), z - .3))
    return mesh('DaiThu', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], mat, True)


def backwoods(y0=22, y1=75, n=70, seed=5, s=(2.4, 4.2), x=70, z=-.4):
    """A wall of trees behind everything, so no picture ends in an empty horizon."""
    rn = random.Random(seed)
    D_ = [y0 + (y1 - y0) * (i / n) ** .8 for i in range(n)]; woods([(rn.uniform(-x, x) * (.45 + .55 * d_ / y1), d_, z) for d_ in D_], s, 42, (0, -6), seed)


def stilts(base, feet, mat, r=.14, seed=1, name='CotRe', bow=.35):
    """Thick roots that leave a tree's foot and reach down to given points: what holds a strangler up once the house under it has gone."""
    rn = random.Random(seed); L = []
    for k, f in enumerate(feet):
        a_, b_ = Vector(base), Vector(f); s = Vector((rn.gauss(0, .16), rn.gauss(0, .16), 0)); n = 34; r_ = r * rn.uniform(.6, 1.2); pts = []; rad = []
        for i in range(n + 1): u = i / n; h_ = u ** 1.9; q = Vector((a_.x + s.x + (b_.x - a_.x - s.x) * (1 - (1 - u) ** 2.2), a_.y + s.y + (b_.y - a_.y - s.y) * (1 - (1 - u) ** 2.2), a_.z + (b_.z - a_.z) * h_)); q += nvec(q * .8 + Vector((k * 3.7, seed, 0))) * bow * math.sin(math.pi * u); pts.append(q); rad.append(r_ * (1.35 - .55 * u + .35 * max(0, u - .85) / .15) * (1 + .10 * noise.noise(q * 2.2)))
        L.append((pts, rad))
    return tubes(name, L, 1.0, mat, 10)


def cached(name, frames, F, mat=None, rate=30, smooth=True):
    """One mesh with a shape for every step of a simulation, streamed from disk: frames = array (steps, vertices, 3) or a .pc2 path written elsewhere (then F = (faces, first shape))."""
    import struct
    if isinstance(frames, str): path = frames; F, first = F
    else:
        A_ = np.asarray(frames, 'f'); d_ = EPB + '/cache'; os.makedirs(d_, exist_ok=True); path = '%s/%s_%s.pc2' % (d_, SHOT, name); first = A_[0]
        with open(path, 'wb') as h: h.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, A_.shape[1], 0.0, 1.0, A_.shape[0])); h.write(A_.tobytes())
    o = mesh(name, [tuple(v) for v in first], F, mat, smooth); m = o.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = path; m.play_mode = 'SCENE'; m.frame_start = 1; m.frame_scale = rate / FPS; m.interpolation = 'LINEAR'; return o


OCTA = ([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])


def drops(name, fn, n, mat, rate=30, stretch=.018):
    """Flying drops as one cached mesh: fn(i, t) -> (position, velocity, radius); radius 0 hides a drop between two lives. Drops stretch along their flight."""
    S_ = int(SEC * rate) + 2; A_ = np.zeros((S_, n * 6, 3), 'f'); oc = np.array(OCTA[0], 'f')
    for s in range(S_):
        for i in range(n):
            p, v, r = fn(i, s / rate); p = np.array(p, 'f')
            if r <= 0: A_[s, i * 6:i * 6 + 6] = p; continue
            v = np.array(v, 'f'); A_[s, i * 6:i * 6 + 6] = p + oc * r + np.outer(oc @ v / (np.linalg.norm(v) + 1e-6), v) * stretch * min(1.0, r / .01)
    o = cached(name, A_, [tuple(i * 6 + k for k in f) for i in range(n) for f in OCTA[1]], mat, rate); o.visible_shadow = False; return o


def twins(objs, x, y, rot=0, z=0.0, s=1.0):
    """The same house again somewhere else, sharing its meshes."""
    bpy.context.view_layer.update(); M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(s, 4); out = []
    for o in objs:
        if o.type not in ('MESH', 'CURVE'): continue
        c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = None; c.matrix_world = M_ @ o.matrix_world; c.hide_render = False; out.append(c)
    return out


def tufts(gd, n, seed=1, where=None, s=(.8, 1.6), hue=(.95, 1.15, .62), pick='LOD1', name='Co', tilt=14, val=1.9, up=.75):
    """Grass on a mesh, coloured like grass that grew in our light. Its blades are lit like the ground they stand on (up), or they turn into black stars under a grey sky. pick LOD2 for anything past 15 m."""
    src = protos('grass_medium_01', pick)
    if not src.get('dyed'): lit_up(src, up, hue, 1.0, val); src['dyed'] = 1
    return scatter(surface_points([gd], n, seed, None, where), [o for o in src.objects if 'tiny' not in o.name and 'geonodes' not in o.name], s, .35, tilt, seed, name)


def deep(nt):
    """Every BSDF of a material, also the ones scanned plants hide inside node groups."""
    for q in list(nt.nodes):
        if q.type in ('BSDF_PRINCIPLED', 'BSDF_TRANSLUCENT', 'BSDF_DIFFUSE'): yield nt, q
        elif q.type == 'GROUP' and q.node_tree: yield from deep(q.node_tree)


def lit_up(src, up=.75, mul=None, sat=1.0, val=1.0):
    """Leaf cards borrow the normal of the ground; mul/sat/val recolour them as dye() does, but reach into groups."""
    for m in {s.material for o in (src.objects if hasattr(src, 'objects') else src) for s in o.material_slots if s.material}:
        for nt, b in list(deep(m.node_tree)):
            t = T(nt); g = t('ShaderNodeNewGeometry').outputs['Normal']; v = t('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=t('ShaderNodeVectorMath', dict(operation='ADD'), i0=t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=g, Scale=1 - up), i1=(0, 0, up))); nt.links.new(v.outputs[0], b.inputs['Normal'])
            if mul:
                s = b.inputs.get('Base Color') or b.inputs.get('Color'); x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = mul; h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val
                if s.links: nt.links.new(s.links[0].from_socket, x.inputs[0])
                else: x.inputs[0].default_value = s.default_value[:3]
                nt.links.new(x.outputs[0], h.inputs['Color']); nt.links.new(h.outputs[0], s)


def light_tree(tris=(9000, 17000), name='cay_nhe'):
    """tree_small_02 is half a million triangles; a street needs 150 of them. A thinned trunk and fewer, larger leaves: tris = (wood, leaves). Kept in assets/ph/cache."""
    c = bpy.data.collections.get('src_' + name)
    if c: return c
    f = PH + '/cache/' + name + '.blend'; os.makedirs(PH + '/cache', exist_ok=True)
    if not os.path.exists(f):
        import bmesh; o = list(protos('tree_small_02', 'small_02_LOD1').objects)[0]; me = o.data.copy(); me.transform(o.matrix_basis); slot = np.zeros(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', slot); names = [m.name.lower() if m else '' for m in me.materials]; ls = next((i for i, n_ in enumerate(names) if 'lea' in n_), int(np.argmax(np.bincount(slot)))); print('LIGHT TREE', names, np.bincount(slot), 'leaf slot', ls); parts = []
        for leaf in (False, True):
            q = me.copy(); bm = bmesh.new(); bm.from_mesh(q); bmesh.ops.delete(bm, geom=[x for x in bm.faces if (x.material_index == ls) != leaf], context='FACES'); bm.to_mesh(q); bm.free(); w = bpy.data.objects.new('p%d' % leaf, q); bpy.context.collection.objects.link(w); nt_ = sum(len(x.vertices) - 2 for x in q.polygons)
            if not leaf: d = w.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris[0] / nt_); bpy.context.view_layer.update(); w.data = bpy.data.meshes.new_from_object(w.evaluated_get(bpy.context.evaluated_depsgraph_get())); w.modifiers.clear()
            else:
                n = len(q.vertices); p = np.zeros(n * 3, 'f'); q.vertices.foreach_get('co', p); p = p.reshape(-1, 3); e_ = np.zeros(len(q.edges) * 2, 'i'); q.edges.foreach_get('vertices', e_); a_, b_ = e_.reshape(-1, 2).T; lb = np.arange(n)
                for _ in range(80): m_ = np.minimum(lb[a_], lb[b_]); np.minimum.at(lb, a_, m_); np.minimum.at(lb, b_, m_)
                ids, inv, cnt = np.unique(lb, return_inverse=True, return_counts=True); cen = np.stack([np.bincount(inv, p[:, k]) for k in range(3)], 1) / cnt[:, None]; r_ = min(1, tris[1] / nt_); p = cen[inv] + (p - cen[inv]) * min(3.4, r_ ** -.5); q.vertices.foreach_set('co', p.ravel()); kp = np.random.RandomState(4).rand(len(ids)) < r_; bm = bmesh.new(); bm.from_mesh(q); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~kp[inv])[0]], context='VERTS'); bm.to_mesh(q); bm.free(); print('LIGHT TREE leaves', len(ids), 'kept', int(kp.sum()))
            parts.append(w)
        bpy.ops.object.select_all(action='DESELECT'); [w.select_set(True) for w in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); q = bpy.context.view_layer.objects.active; q.name = 'CayNhe'; print('LIGHT TREE tris', sum(len(x.vertices) - 2 for x in q.data.polygons)); os.makedirs(os.path.dirname(f), exist_ok=True); bpy.data.libraries.write(f, {q}, path_remap='ABSOLUTE'); bpy.data.objects.remove(q)
    with bpy.data.libraries.load(f, link=False) as (a, b): b.objects = ['CayNhe']
    c = bpy.data.collections.new('src_' + name); c.objects.link(b.objects[0]); return c


def woods(at, s=(1.2, 2.0), near=40, eye=(0, 0), seed=5, name='Rung'):
    """Trees by the hundred: at = [(x, y, z)]. A middle version (110k triangles) nearer than `near` metres to the eye, the light one behind it."""
    a_ = [p for p in at if math.hypot(p[0] - eye[0], p[1] - eye[1]) < near]; b_ = [p for p in at if p not in a_]
    if a_: scatter(a_, light_tree((18000, 90000), 'cay_vua'), s, None, 4, seed, name)
    if b_: scatter(b_, light_tree(), s, None, 4, seed + 1, name + 'Xa')


# ── numpy noise and fields: whole surfaces at once ──
_rg = np.random.RandomState(11); _PT = _rg.permutation(256); _GT = _rg.normal(size=(256, 3)).astype('f'); _GT /= np.linalg.norm(_GT, axis=1)[:, None]


def gn(x, y=0.0, z=0.0, seed=0):
    """Smooth 3D noise, about -1..1, on arrays of any (broadcastable) shape."""
    x, y, z = np.broadcast_arrays(np.asarray(x, 'f') + seed * 17.3, np.asarray(y, 'f') + seed * 5.1, np.asarray(z, 'f')); out = np.zeros(x.shape, 'f'); I = [np.floor(q).astype(int) for q in (x, y, z)]; f = [q - i for q, i in zip((x, y, z), I)]; u = [q * q * q * (q * (q * 6 - 15) + 10) for q in f]
    for a_ in (0, 1):
        for b_ in (0, 1):
            for c_ in (0, 1):
                g = _GT[_PT[(_PT[(_PT[(I[0] + a_) & 255] + I[1] + b_) & 255] + I[2] + c_) & 255]]; w = (u[0] if a_ else 1 - u[0]) * (u[1] if b_ else 1 - u[1]) * (u[2] if c_ else 1 - u[2])
                out += w * (g[..., 0] * (f[0] - a_) + g[..., 1] * (f[1] - b_) + g[..., 2] * (f[2] - c_))
    return out * 1.6


def fb(x, y=0.0, z=0.0, o=4, seed=0, gain=.5): return sum(gn(np.asarray(x) * 2 ** i, np.asarray(y) * 2 ** i, np.asarray(z) * 2 ** i, seed + i) * gain ** i for i in range(o))


def ss(x, a_, b_): q = np.clip((np.asarray(x, 'f') - a_) / (b_ - a_), 0, 1); return q * q * (3 - 2 * q)


def quads(m, n): i = np.arange(m * n).reshape(m, n); return np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()


def field(name, X, Y, Z, mat, flip=False):
    """A surface from three equal 2D arrays."""
    X, Y, Z = np.broadcast_arrays(X, Y, Z); F = quads(*X.shape); return mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(), [f[::-1] for f in F] if flip else F, mat, True)


def fuse(make, name):
    """A whole house squeezed into one mesh: a city of them then costs one object each. Comes back hidden; give it to twins()."""
    old = set(bpy.data.objects); make(); bpy.context.view_layer.update(); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH']; bpy.ops.object.select_all(action='DESELECT')
    for o in ms: w = o.matrix_world.copy(); o.parent = None; o.modifiers.clear(); o.data = o.data.copy(); o.data.transform(w); o.matrix_world = Matrix(); o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; o.hide_render = o.hide_viewport = True
    for q in list(bpy.data.objects):
        if q not in old and q != o: bpy.data.objects.remove(q)
    return o


def blades(gd, n, near, keep=None, h=(.07, .20), w=.0036, col=((.016, .034, .007), (.075, .125, .026), (.19, .18, .07)), far=3.2, lean=.5, wind=.3, up=.72, seed=1, name='CoLa', grow=.72, p=1.75, wet=.0):
    """A meadow as ONE mesh: n real blades (3 triangles each) grown on gd, dense and fine at the camera (near = its x, y), fewer and larger with distance, so 300k of them look like a field and cost less than 5000 tufts.
    keep(x, y, z, nz) -> bool or 0..1 array says where grass may grow (between 0 and 1: thinner and shorter, for a soft edge). col = base, tip, dry tip. Bends in the wind in the shader."""
    rg = np.random.default_rng(seed); me = gd.data; me.calc_loop_triangles(); V = np.zeros(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', V); M = np.array(gd.matrix_world, 'f'); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    F = np.zeros(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', F); F = F.reshape(-1, 3); a, b, c = (V[F[:, i]] for i in range(3)); N = np.cross(b - a, c - a); ar = np.linalg.norm(N, axis=1) + 1e-12; N = N / ar[:, None]; N[N[:, 2] < 0] *= -1
    m = (a + b + c) / 3; d = np.hypot(m[:, 0] - near[0], m[:, 1] - near[1]); wt = ar * np.minimum(1, (far / np.maximum(d, .01)) ** p)
    if keep: wt = wt * (np.maximum.reduce([np.asarray(keep(q[:, 0], q[:, 1], q[:, 2], N[:, 2]), 'f') for q in (m, a, b, c)]) > 0)
    i = np.searchsorted(np.cumsum(wt), rg.random(n) * wt.sum()).clip(0, len(F) - 1); r1, r2 = np.sqrt(rg.random(n)), rg.random(n); P = a[i] * (1 - r1)[:, None] + b[i] * (r1 * (1 - r2))[:, None] + c[i] * (r1 * r2)[:, None]; G = N[i]
    kp = np.ones(n)
    if keep: kp = np.asarray(keep(P[:, 0], P[:, 1], P[:, 2], G[:, 2]), 'f'); ok = rg.random(n) < kp; P, G, kp = P[ok], G[ok], kp[ok]
    n = len(P); s = np.maximum(1, np.hypot(P[:, 0] - near[0], P[:, 1] - near[1]) / far) ** grow; cl = .5 + .5 * np.clip(gn(P[:, 0] * 1.7, P[:, 1] * 1.7, seed=seed) * 1.6 + .6 * gn(P[:, 0] * .4, P[:, 1] * .4, seed=seed + 5), -1, 1)
    hh = rg.uniform(h[0], h[1], n) * (.45 + .85 * cl) * s * (.30 + .70 * kp); ww = w * s * rg.uniform(.7, 1.3, n); an = rg.uniform(0, 6.2832, n); an = an + .8 * np.sin(cl * 9 - an); D = np.stack([np.cos(an), np.sin(an), an * 0], 1); S = np.stack([-np.sin(an), np.cos(an), an * 0], 1); le = lean * rg.uniform(.2, 1.3, n)
    U = G * .4 + np.array([0, 0, .6]); U /= np.linalg.norm(U, axis=1)[:, None]; k = hh[:, None]; mid = P + U * k * .56 + D * k * (le * .32)[:, None]; tip = P + U * k * (1 - .28 * le)[:, None] + D * k * le[:, None]; sw = S * ww[:, None]
    Q = np.stack([P - U * .02 - sw, P - U * .02 + sw, mid - sw * .8, mid + sw * .8, tip], 1).reshape(-1, 3).astype('f'); T_ = (np.arange(n)[:, None, None] * 5 + np.array([[0, 1, 3], [0, 3, 2], [2, 3, 4]])).reshape(-1).astype('i')
    o = bpy.data.meshes.new(name); o.vertices.add(n * 5); o.vertices.foreach_set('co', Q.ravel()); o.loops.add(n * 9); o.loops.foreach_set('vertex_index', T_); o.polygons.add(n * 3); o.polygons.foreach_set('loop_start', np.arange(n * 3, dtype='i') * 3); o.update(calc_edges=True); ob = put(o, name)
    for nm, v in (('cao', np.tile(np.array([0, 0, .56, .56, 1], 'f'), n)), ('ngau', np.repeat(np.clip(.55 * rg.random(n) + .45 * (1 - cl), 0, 1), 5)), ('dai', np.repeat(hh, 5))): paintv(ob, nm, v)
    at = o.attributes.new('phap', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.repeat(G, 5, 0).astype('f').ravel())
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); t = T(nt); A = lambda q: t('ShaderNodeAttribute', dict(attribute_name=q)); y = A('cao').outputs['Fac']; q = A('ngau').outputs['Fac']; g = t('ShaderNodeNewGeometry').outputs['Normal']
    sc = lambda v, f: t('ShaderNodeVectorMath', dict(operation='SCALE'), i0=v, Scale=f); nn = t('ShaderNodeVectorMath', dict(operation='NORMALIZE'), i0=t('ShaderNodeVectorMath', dict(operation='ADD'), i0=sc(g, 1 - up), i1=sc(A('phap').outputs['Vector'], up)))
    cc = t.mix(t.math('POWER', y, 1.1), col[0], t.mix(t.ramp(q, .55, .95), col[1], col[2])); cc = t.mix(1.0, cc, t('ShaderNodeCombineColor', None, Red=t.ramp(q, 0, 1, .75, 1.25, False), Green=t.ramp(q, 0, 1, .82, 1.15, False), Blue=.95), 'MULTIPLY')
    pb = t('ShaderNodeBsdfPrincipled', None, Base_Color=cc, Roughness=.62 - .25 * wet, Normal=nn); pb.inputs['Specular IOR Level'].default_value = .06 + .25 * wet; tr = t('ShaderNodeBsdfTranslucent', None, Color=cc, Normal=nn); mx = t('ShaderNodeMixShader', None, i0=.30, i1=pb, i2=tr); out = t('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    if wind:
        x = t('ShaderNodeSeparateXYZ', None, i0=t('ShaderNodeNewGeometry').outputs['Position']); f = t('ShaderNodeValue'); drive(f.outputs[0], 'frame/%d' % FPS); f = f.outputs[0]; ph = t.math('ADD', t.math('MULTIPLY', x.outputs[0], .9), t.math('MULTIPLY', x.outputs[1], .55)); wv = lambda a_, b_, k_: t.math('MULTIPLY', t.math('SINE', t.math('ADD', t.math('MULTIPLY', f, a_), t.math('ADD', t.math('MULTIPLY', ph, b_), t.math('MULTIPLY', q, 2.2)))), k_)
        amp = t.math('MULTIPLY', t.math('MULTIPLY', t.math('POWER', y, 1.8), A('dai').outputs['Fac']), wind); go = t.math('MULTIPLY', t.math('ADD', t.math('ADD', wv(2.3, 1.0, .55), wv(5.1, 2.6, .28)), .35), amp); v = t('ShaderNodeCombineXYZ', None, X=go, Y=t.math('MULTIPLY', go, .45), Z=t.math('MULTIPLY', go, -.18)); vd = t('ShaderNodeVectorDisplacement', dict(space='WORLD')); nt.links.new(v.outputs[0], vd.inputs[0]); vd.inputs['Midlevel'].default_value = 0; nt.links.new(vd.outputs[0], out.inputs['Displacement']); mt.displacement_method = 'DISPLACEMENT'
    o.materials.append(mt); return ob


# ground cut open: strata, broken slabs, bones
soil = lambda s, **k: pbr('brown_mud_dry', s, (1, 1, 1), sat=.30, **k)      # near grey: tint() gives it the colour of each layer

def tint(o, rgb, name='mau'):
    """The colour of the ground, point by point (linear albedo)."""
    a = o.data.attributes.new(name, 'FLOAT_COLOR', 'POINT'); c = np.ones((len(o.data.vertices), 4), 'f'); c[:, :3] = np.clip(rgb, .012, 1).reshape(-1, 3) * 6.2; a.data.foreach_set('color', c.ravel())
    nt = o.data.materials[0].node_tree; t = T(nt); b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); s = b.inputs['Base Color'].links[0].from_socket
    t.put(b, 'Base Color', t.mix(1.0, s, t('ShaderNodeAttribute', dict(attribute_name=name)).outputs['Color'], 'MULTIPLY')); return o

def layers(D, L):
    """Beds of earth: L = [(where it starts, colour, how far it sticks out)] along D -> colours, relief."""
    dk, ck, rk = [], [], []
    for (a, c, r), nx in zip(L, L[1:]): g = min(.003, (nx[0] - a) * .3); dk += [a + g, nx[0] - g]; ck += [c, c]; rk += [r, r]
    return np.stack([np.interp(D, dk, [c[i] for c in ck]) for i in range(3)], -1), np.interp(D, dk, rk)

def over(C, m, c): return C * (1 - m[..., None]) + np.array(c) * m[..., None]

def chunk(name, seed, cols, sub=5, flat=(1, 1, 1), planes=11, rough=.05, freq=9.0):
    """A broken lump of radius 1: flat faces, sharp edges, stones of other colours inside. cols = [(threshold, colour)], the first one is the paste."""
    o = ico(name, 1, sub, 0, seed, soil(.05, bump=.5)); rs = np.random.RandomState(seed); n = len(o.data.vertices); V = np.empty(n * 3); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); V /= np.linalg.norm(V, axis=1)[:, None]
    N = rs.normal(size=(planes, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; h = rs.uniform(.58, .98, planes); r = np.minimum(1.12, (h / np.maximum(V @ N.T, .05)).min(1)); s = seed * 3.1
    V *= (r * (1 + rough * fb(V[:, 0] * 4 + s, V[:, 1] * 4, V[:, 2] * 4, 4, seed)))[:, None]; C = np.array(cols[0][1]) * (1 + .3 * fb(V[:, 0] * 3 + s, V[:, 1] * 3, V[:, 2] * 3, 4, seed + 1))[:, None]
    for i, (th, c) in enumerate(cols[1:]): C = over(C, ss(gn(V[:, 0] * freq + s, V[:, 1] * freq, V[:, 2] * freq, seed + 7 + i), th, th + .08), c)
    V *= np.array(flat); o.data.vertices.foreach_set('co', V.ravel()); o.data.update(); o.data.set_sharp_from_angle(angle=math.radians(28)); return tint(o, C)

def lay(src, loc, rot=(0, 0, 0), s=1.0, mat=None):
    """One more copy of a hidden object."""
    c = src.copy(); bpy.context.scene.collection.objects.link(c); c.hide_render = c.hide_viewport = False; c.location = loc; c.rotation_euler = [math.radians(a) for a in rot]; c.scale = (s,) * 3 if isinstance(s, (int, float)) else s
    if mat: c.material_slots[0].link = 'OBJECT'; c.material_slots[0].material = mat
    return c

def bone(name, shafts, knobs, mat, vox=.0007):
    """Shafts and knobs melted into one bone. shafts = [(points, radii)], knobs = [(place, radius, flattening)]."""
    def make():
        for pts, rad in shafts: to_mesh(tubes('x', [(pts, rad)], 1.0, mat, 6))
        for p, r_, f in knobs: k = ico('k', r_, 3, .06, 3, mat, f); k.location = p
    o = fuse(make, name); o.hide_viewport = False
    for ty, kw in (('REMESH', dict(mode='VOXEL', voxel_size=vox, use_smooth_shade=True)), ('SMOOTH', dict(iterations=7, factor=.5))):
        m = o.modifiers.new(ty, ty)
        for a, b in kw.items(): setattr(m, a, b)
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; o.hide_render = o.hide_viewport = True; return o
