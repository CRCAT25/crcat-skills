"""cine.py: the photographer's toolbox for Blender 5.3 / Eevee. Import it from a shot script:

    import sys; sys.path.insert(0, '<skill>/engine/blender')
    from cine import *

    new(seconds=4, fps=60)                       # empty file, Eevee set up, AgX, 16:9
    light('dawn', hdri=PH + '/hdri/x.hdr')       # HDRI + key sun + fog, one of the presets in LIGHT
    ...build the set (pbr, model, scatter, roots, rain, water)...
    shot('push', lens=35, fstop=2.0, eye=(4,-6,1.5), look=(0,0,1.2), travel=1.2)
    done('/path/shot.blend')                     # lens look, 8-bit textures, save

Units are metres, Z up. Everything is deterministic (seeded): the same script gives the same picture.
"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.environ.get('PH', os.path.join(os.environ.get('MTN_PROJECTS', os.path.expanduser('~/ai-video-projects')), 'assets/ph'))
R = random.Random(7)


def S(o, k, v):
    """Set a property that may be renamed between Blender versions: report instead of crash."""
    try:
        setattr(o, k, v)
        return True
    except Exception as e:
        print('SKIP %s.%s = %r (%s)' % (type(o).__name__, k, v, str(e)[:90]))
        return False


# ───────────────────────── file, render settings, grade ─────────────────────────

def new(seconds=4, fps=60, w=1920, h=1080, exposure=0.0, contrast='Medium High Contrast', samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new('World')
    sc.render.engine = 'BLENDER_EEVEE'
    r, e = sc.render, sc.eevee
    r.resolution_x, r.resolution_y, r.fps = w, h, fps
    sc.frame_start, sc.frame_end = 1, max(1, round(seconds * fps))
    r.image_settings.file_format = 'PNG'
    r.film_transparent = False
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
    S(e, 'taa_render_samples', samples)
    S(e, 'use_raytracing', True)
    rt = e.ray_tracing_options
    S(rt, 'resolution_scale', '2'); S(rt, 'trace_max_roughness', 0.45)
    S(rt, 'screen_trace_quality', 0.5); S(rt, 'screen_trace_thickness', 0.15)
    S(rt, 'use_backface_hit', True)                     # 5.2+: stops light leaking through thin walls
    S(e, 'use_fast_gi', True); S(e, 'fast_gi_quality', 0.4); S(e, 'fast_gi_step_count', 10); S(e, 'fast_gi_resolution', '2')
    S(e, 'shadow_ray_count', 2); S(e, 'shadow_step_count', 6); S(e, 'shadow_pool_size', '512')
    S(e, 'volumetric_tile_size', '4'); S(e, 'volumetric_samples', 96); S(e, 'use_volumetric_shadows', True)
    S(e, 'volumetric_shadow_samples', 24)
    S(e, 'clamp_surface_indirect', 6.0); S(e, 'clamp_volume_indirect', 3.0)
    S(e, 'bokeh_max_size', 160.0); S(e, 'use_overscan', True)
    v = sc.view_settings
    sc.display_settings.display_device = 'sRGB'
    S(v, 'view_transform', 'AgX')
    if contrast:
        S(v, 'look', 'AgX - ' + contrast)
    v.exposure = exposure
    return sc


def lens_look(bloom=0.16, threshold=1.2, size=0.55, distortion=-0.010, dispersion=0.005):
    """What glass does to a picture: highlight bloom, a trace of barrel distortion and colour fringing."""
    sc = bpy.context.scene
    ng = bpy.data.node_groups.new('Lens Look', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n = ng.nodes
    rl, gl, ld, out = (n.new(t) for t in ('CompositorNodeRLayers', 'CompositorNodeGlare', 'CompositorNodeLensdist', 'NodeGroupOutput'))
    for k, v in dict(Type='Bloom', Quality='High', Threshold=threshold, Smoothness=0.4, Strength=bloom, Size=size).items():
        gl.inputs[k].default_value = v
    for k, v in dict(Distortion=distortion, Dispersion=dispersion, Fit=True).items():
        ld.inputs[k].default_value = v
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    ng.links.new(gl.outputs['Image'], ld.inputs['Image'])
    ng.links.new(ld.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


def done(path, tex_cap=2048, data_cap=1024, lens=True):
    if lens and not bpy.context.scene.compositing_node_group:
        lens_look()
    clear_lens()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sys.path.insert(0, HERE)
    import tex8
    W = int(os.environ.get('FINAL_W') or 0); want, seen = {}, None
    if W:                                                                       # the full-size version: big textures where the camera is close
        import closeup
        want, seen = closeup.need(W, float(os.environ.get('FINAL_TEX_MB') or 700))
    tex8.convert(os.path.join(os.path.dirname(path), 'tex8_' + os.path.basename(path)[:-6]), tex_cap, data_cap, want)
    if W: print('CLOSE', {k: v for k, v in want.items() if v > data_cap}, closeup.smooth(W, seen))
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    print('SAVED', path, 'objects', len(bpy.data.objects), 'tris', sum(len(m.polygons) for m in bpy.data.meshes))


# ───────────────────────── node shorthand ─────────────────────────

class T:
    """Tiny node-graph builder: t = T(tree); x = t('ShaderNodeTexNoise', Scale=4).outputs[0]."""
    def __init__(s, tree): s.t = tree
    def __call__(s, kind, _set=None, **inp):
        n = s.t.nodes.new(kind)
        for k, v in (_set or {}).items(): setattr(n, k, v)
        for k, v in inp.items(): s.put(n, k.replace('_', ' '), v)
        return n
    def put(s, n, key, v):
        sock = n.inputs[key] if not isinstance(key, str) or key in n.inputs else n.inputs[int(key.strip(' i'))]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, c=None, clamp=False):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        s.put(n, 0, a); s.put(n, 1, b)
        if c is not None: s.put(n, 2, c)
        return n.outputs[0]
    def ramp(s, x, a, b, lo=0.0, hi=1.0, smooth=True):
        n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
        for i, v in enumerate((x, a, b, lo, hi)): s.put(n, i, v)
        return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        s.put(n, 0, f); s.put(n, 6, col(a)); s.put(n, 7, col(b))
        return n.outputs[2]
    def fmix(s, f, a, b):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'FLOAT'
        s.put(n, 0, f); s.put(n, 2, a); s.put(n, 3, b)
        return n.outputs[0]


def col(c):
    return c if not isinstance(c, (tuple, list)) or len(c) == 4 else (*c, 1.0)


def kelvin(k):
    """Linear RGB of a black body, normalised to its brightest channel."""
    t = k / 100.0
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5 * math.log(t - 10) - 305.0)
    c = [(max(0, min(255, x)) / 255) ** 2.2 for x in (r, g, b)]
    m = max(c)
    return tuple(x / m for x in c)


# ───────────────────────── light and air ─────────────────────────

# elev/azim: where the sun stands (azim 0 = +Y, 90 = +X). k: colour temperature. sun: W/m² of the key.
# sky: brightness of the HDRI as seen by the camera; fill: as seen by the set. fog: extinction per metre.
LIGHT = {
    'dawn':     dict(elev=9,  azim=60,  k=3300, sun=5.5,  sky=0.55, fill=0.45, fog=0.012, air=(0.80, 0.86, 1.0), exposure=0.35),
    'golden':   dict(elev=11, azim=60,  k=3500, sun=7.0,  sky=0.6,  fill=0.45, fog=0.004, air=(0.86, 0.90, 1.0), exposure=0.15),
    'day':      dict(elev=38, azim=140, k=5400, sun=6.0,  sky=0.9,  fill=0.8,  fog=0.0012, air=(0.80, 0.89, 1.0), exposure=0.0),
    'overcast': dict(elev=55, azim=30,  k=6800, sun=0.8,  sky=0.9,  fill=1.1,  fog=0.006, air=(0.86, 0.92, 1.0), exposure=0.35, soft=20),
    'jungle':   dict(elev=48, azim=35,  k=4900, sun=9.0,  sky=0.9,  fill=0.55, fog=0.016, air=(0.86, 0.95, 0.92), exposure=0.35),
    'storm':    dict(elev=30, azim=20,  k=7500, sun=0.35, sky=0.30, fill=0.40, fog=0.012, air=(0.62, 0.74, 0.92), exposure=0.5, soft=25),
    'moon':     dict(elev=28, azim=25,  k=8800, sun=0.55, sky=0.05, fill=0.05, fog=0.008, air=(0.50, 0.70, 1.0), exposure=0.9, soft=1.0),
}


def world(hdri=None, sky=1.0, fill=1.0, rot=0.0, tint=(1, 1, 1), leak=False, color=(0.05, 0.06, 0.08)):
    """HDRI sky. sky = brightness for the camera and mirrors, fill = light it throws on the set.
    leak=True for interiors: fill is cut to a tenth so the sky does not shine through walls."""
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear(); t = T(nt)
    bg, out = t('ShaderNodeBackground'), t('ShaderNodeOutputWorld')
    if hdri:
        co = t('ShaderNodeTexCoord'); mp = t('ShaderNodeMapping', Vector=co.outputs['Generated'])
        mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot))
        env = t('ShaderNodeTexEnvironment', dict(image=bpy.data.images.load(hdri, check_existing=True)), Vector=mp)
        t.put(bg, 'Color', t.mix(1.0, env.outputs[0], tint, 'MULTIPLY'))
    else:
        t.put(bg, 'Color', col(color))
    lp = t('ShaderNodeLightPath')
    seen = t.math('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray'])
    t.put(bg, 'Strength', t.fmix(seen, fill * (0.1 if leak else 1.0), sky))
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    S(w, 'use_sun_shadow', False)            # the key sun below makes the shadows
    S(w, 'sun_threshold', 0.0)               # do not pull a second sun out of the HDRI


def sun(elev=35, azim=60, k=5500, energy=5.0, soft=0.6, volume=1.0, name='Key'):
    l = bpy.data.lights.new(name, 'SUN'); o = put(l, name)
    l.energy = energy; l.color = kelvin(k); l.angle = math.radians(soft); S(l, 'volume_factor', volume)
    a, e = math.radians(azim), math.radians(elev)
    to = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    o.rotation_euler = to.to_track_quat('Z', 'Y').to_euler()
    S(l, 'shadow_cascade_max_distance', 120.0)
    return o


def lamp(kind, loc, look=None, energy=100, k=5500, size=1.0, size_y=None, volume=0.25, spec=1.0, angle=45, blend=0.6, name=None, color=None):
    """Area/spot/point light. volume 0.25 keeps it from glowing in fog; spec 0 for fills nobody should see."""
    l = bpy.data.lights.new(name or kind.title(), kind.upper()); o = put(l, l.name)
    l.energy = energy; l.color = color or kelvin(k); S(l, 'volume_factor', volume); S(l, 'specular_factor', spec)
    if kind.upper() == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    else:
        l.shadow_soft_size = size
        if kind.upper() == 'SPOT': l.spot_size = math.radians(angle); l.spot_blend = blend
    o.location = loc
    if look is not None: o.rotation_euler = (Vector(loc) - Vector(look)).to_track_quat('Z', 'Y').to_euler()
    return o


def fog(density=0.004, color=(0.85, 0.92, 1.0), size=(300, 300, 60), loc=(0, 0, 0), g=0.45, falloff=8.0, patchy=0.35, base=0.25):
    """Air as a box of Principled Volume (a volume on the World turns the sky black in Eevee). Denser near the
    ground (falloff = height in metres where it thins out), broken up by slow noise so light shafts have texture."""
    o = box('Air', size, (loc[0], loc[1], loc[2] + size[2] / 2 - 1))
    m = bpy.data.materials.new('Air'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    geo = t('ShaderNodeNewGeometry'); sep = t('ShaderNodeSeparateXYZ', Vector=geo.outputs['Position'])
    h = t.ramp(sep.outputs['Z'], loc[2] + falloff * 0.1, loc[2] + falloff * 2.2, 1.0, base)
    ns = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=geo.outputs['Position'], Scale=0.22, Detail=3.0)
    drive(ns.inputs['W'], 'frame/%d*0.10' % bpy.context.scene.render.fps)
    d = t.math('MULTIPLY', t.math('MULTIPLY', h, density), t.ramp(ns.outputs[0], 0.3, 0.7, 1 - patchy, 1 + patchy))
    v = t('ShaderNodeVolumePrincipled', Color=col(color), Density=d, Anisotropy=g)
    out = t('ShaderNodeOutputMaterial'); nt.links.new(v.outputs[0], out.inputs['Volume'])
    o.data.materials.append(m); o.visible_shadow = False; o.display_type = 'WIRE'
    e = bpy.context.scene.eevee
    S(e, 'use_volume_custom_range', True); S(e, 'volumetric_start', 0.3); S(e, 'volumetric_end', min(220.0, max(size)))
    return o


def light(preset, hdri=None, rot=0.0, leak=False, air=True, **over):
    p = {**LIGHT[preset], **over}
    world(hdri, p['sky'], p['fill'], rot, p.get('tint', (1, 1, 1)), leak)
    k = sun(p['elev'], p['azim'], p['k'], p['sun'], p.get('soft', 0.6), p.get('volume', 1.0))
    if air and p['fog'] > 0: fog(p['fog'], p['air'], g=p.get('g', 0.5), falloff=p.get('falloff', 8.0), patchy=p.get('patchy', 0.35), base=p.get('base', 0.25))
    bpy.context.scene.view_settings.exposure = p['exposure']
    return k


def drive(sock, expr):
    d = sock.driver_add('default_value').driver; d.type = 'SCRIPTED'; d.expression = expr


# ───────────────────────── geometry helpers ─────────────────────────

def put(data, name, coll=None):
    o = bpy.data.objects.new(name, data); (coll or bpy.context.scene.collection).objects.link(o)
    return o


def mesh(name, v, f, mat=None, smooth=False, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], [tuple(q) for q in f]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, 'f').ravel())
    o = put(me, name)
    if mat: me.materials.append(mat)
    return o


def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    v = [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    o = mesh(name, v, f, mat); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if bevel: bev(o, bevel)
    return o


def bev(o, w=0.01, seg=3):
    b = o.modifiers.new('bev', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'
    b.harden_normals = True; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def lathe(name, prof, mat=None, seg=96, loc=(0, 0, 0), sub=0):
    """Turned object from (radius, height) points: bowls, pots, bottles, a rice cooker's body."""
    v, f, uv = [], [], []; arc = [0.0]
    for a, b in zip(prof, prof[1:]): arc.append(arc[-1] + math.dist(a, b))
    arc = [x / arc[-1] for x in arc]                                       # v of the UV follows the profile's length
    for r, z in prof:
        v += [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    for j in range(len(prof) - 1):
        for i in range(seg):
            k = (i + 1) % seg; f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
            uv += [(i / seg, arc[j]), ((i + 1) / seg, arc[j]), ((i + 1) / seg, arc[j + 1]), (i / seg, arc[j + 1])]
    o = mesh(name, v, f, mat, True, uv); o.location = loc
    w = o.modifiers.new('weld', 'WELD'); w.merge_threshold = 1e-5
    if sub: s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = sub
    return o


def tube(name, pts, radius=0.02, mat=None, res=8, rad=None, smooth=True, cyclic=False):
    """Cable, pipe, root, handle: a poly/Bezier curve with a round section; rad = per-point radius factor."""
    return tubes(name, [(pts, rad)], radius, mat, res, smooth, cyclic)


def tubes(name, lines, radius=0.02, mat=None, res=6, smooth=True, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = max(1, res // 2)
    cu.resolution_u = 4; cu.use_fill_caps = True
    for pts, rad in lines:
        s = cu.splines.new('NURBS' if smooth else 'POLY'); s.points.add(len(pts) - 1)
        s.points.foreach_set('co', np.array([(*p, 1.0) for p in pts], 'f').ravel())
        if rad is not None: s.points.foreach_set('radius', np.asarray(rad, 'f'))
        if smooth: s.order_u = 4; s.use_endpoint_u = True
        s.use_cyclic_u = cyclic; s.use_smooth = True
    o = put(cu, name)
    if mat: cu.materials.append(mat)
    return o


def to_mesh(o):
    """Bake modifiers/curves into a plain mesh object (needed before scattering on it or ray casting)."""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    n = put(me, o.name + '_m'); n.matrix_world = o.matrix_world.copy(); bpy.data.objects.remove(o)
    return n


def nvec(p):
    """Vector noise that is the same in every run. mathutils' noise_vector is not: rebuilt scenes came out with other roots."""
    return Vector((noise.noise(p), noise.noise(p + Vector((31.4, 7.7, 2.9))), noise.noise(p + Vector((-11.3, 19.1, 47.2)))))


def bvh(objs):
    """One ray-cast tree in world space over several mesh objects."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F = [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); b = len(V)
        V += [o.matrix_world @ v.co for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F)


_lib = {}

def model(pid, loc=(0, 0, 0), rot=0.0, scale=1.0, pick=None, tilt=(0, 0), root=None):
    """A Poly Haven model as one parented group, sitting on its own base at loc. pick = substring of the part name, '=name' = exactly that part
    (many packs hold several variants; 'xxx_LOD1' for a tree in the distance, 'LOD0' trees are millions of points)."""
    if pid not in _lib:
        p = os.path.join(root or PH, 'models', pid, pid + '.blend')
        with bpy.data.libraries.load(p, link=False) as (a, b): b.objects = list(a.objects)
        _lib[pid] = [o for o in b.objects if o and o.type in ('MESH', 'EMPTY', 'CURVE')]
    src = [o for o in _lib[pid] if o.type != 'EMPTY' and (not pick or (o.name.split('.')[0] == pick[1:] if pick[0] == '=' else pick in o.name)) and ('LOD' not in o.name.replace('LOD0', '') or 'LOD' in (pick or ''))
           and '_geometry_nodes' not in o.name and not o.name.startswith('wdg_')]
    hold = put(None, pid); mats = []
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in src:
        chain, q = o.matrix_basis.copy(), o
        while q.parent: chain = q.parent.matrix_basis @ q.matrix_parent_inverse @ chain; q = q.parent
        mats.append(chain)
        for c in o.bound_box:
            p = chain @ Vector(c); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    off = Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    for o, mw in zip(src, mats):
        c = put(o.data, o.name); c.parent = hold; c.matrix_parent_inverse = Matrix(); c.matrix_basis = off @ mw
    hold.location = loc; hold.rotation_euler = (math.radians(tilt[0]), math.radians(tilt[1]), math.radians(rot))
    hold.scale = (scale,) * 3 if not isinstance(scale, (tuple, list)) else scale
    hold['size'] = [*(hi - lo)]
    return hold


def protos(pid, pick=None, root=None):
    """The model's variants as hidden source objects for scatter()."""
    c = bpy.data.collections.get('src_' + pid + (pick or ''))
    if c: return c
    h = model(pid, pick=pick, root=root); c = bpy.data.collections.new('src_' + pid + (pick or ''))
    for o in list(h.children):
        mw = o.matrix_basis.copy(); o.parent = None
        z = min((mw.to_3x3() @ Vector(b)).z for b in o.bound_box)
        o.matrix_basis = Matrix.Translation((0, 0, -z)) @ mw.to_3x3().to_4x4()       # each variant stands on its own origin
        for k in list(o.users_collection): k.objects.unlink(o)
        c.objects.link(o)
    bpy.data.objects.remove(h)
    return c


def scatter(points, coll, scale=(0.8, 1.2), align=None, tilt=8, seed=1, name='Scatter'):
    """Instances of the objects in coll at points: [(x,y,z)] or [(pos, normal)]. Instances share memory, so
    thousands are cheap. align = pull of the surface normal (0 upright, 1 fully along it)."""
    rr = random.Random(seed); src = list(coll.objects if isinstance(coll, bpy.types.Collection) else coll)
    keep = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(keep)
    for p in points:
        pos, nrm = (p if isinstance(p[0], (tuple, list, Vector)) else (p, (0, 0, 1)))
        o = rr.choice(src); c = bpy.data.objects.new(name, o.data); keep.objects.link(c)
        up = Vector((0, 0, 1)).lerp(Vector(nrm), 0 if align is None else align)
        if up.length < 0.05: up = Vector(nrm)
        q = up.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        e = Euler((math.radians(rr.uniform(-tilt, tilt)), math.radians(rr.uniform(-tilt, tilt)), rr.uniform(0, 6.283))).to_matrix().to_4x4()
        c.matrix_world = Matrix.Translation(pos) @ q @ e @ Matrix.Scale(rr.uniform(*scale), 4) @ o.matrix_basis
    return keep


def dye(what, mul=(1, 1, 1), sat=1.0, val=1.0):
    """Recolour scanned things without touching their files: greener grass, duller soil. what = collection, holder or list of objects."""
    L = list(what.objects) if isinstance(what, bpy.types.Collection) else list(what) if isinstance(what, (list, tuple)) else [what, *what.children]; done_ = set()
    for m in {s.material for o in L if getattr(o.data, 'materials', None) for s in o.material_slots if s.material}:
        if m.name in done_ or m.get('dyed'): continue
        done_.add(m.name); m['dyed'] = 1; nt = m.node_tree
        for b in [n for n in nt.nodes if n.type in ('BSDF_PRINCIPLED', 'BSDF_TRANSLUCENT', 'BSDF_DIFFUSE')]:
            s = b.inputs.get('Base Color') or b.inputs.get('Color')
            h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val
            x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = mul
            if s.links: nt.links.new(s.links[0].from_socket, x.inputs[0])
            else: x.inputs[0].default_value = s.default_value[:3]
            nt.links.new(x.outputs[0], h.inputs['Color']); nt.links.new(h.outputs[0], s)
    return what


def surface_points(objs, n, seed=1, up=None, where=None):
    """n random (position, normal) on mesh objects, area-weighted. up=(lo,hi) keeps normals whose z is in range."""
    rr = random.Random(seed); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); tri, area = [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); mw = o.matrix_world
        for t in me.loop_triangles:
            a, b, c = (mw @ me.vertices[i].co for i in t.vertices); nn = (b - a).cross(c - a)
            if nn.length < 1e-10: continue
            nz = nn.normalized()
            if up and not up[0] <= nz.z <= up[1]: continue
            tri.append((a, b, c, nz)); area.append(nn.length)
        e.to_mesh_clear()
    if not tri: return []
    out, tries = [], 0
    while len(out) < n and tries < n * 30:
        for a, b, c, nz in rr.choices(tri, area, k=n):
            u, v = rr.random(), rr.random()
            if u + v > 1: u, v = 1 - u, 1 - v
            p = a + (b - a) * u + (c - a) * v; tries += 1
            if where is None or where(p, nz): out.append((p, nz))
            if len(out) >= n: break
    return out


# ───────────────────────── materials ─────────────────────────

def picture(path, rough=0.3, coat=0.0, emit=None, strength=1.0, bump=0.0, wear=0.15, metal=0.0):
    """A UV-mapped picture as a surface: painted porcelain, a control panel, a shop sign. emit = image of what glows."""
    m = bpy.data.materials.new(os.path.basename(path)); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    uv = t('ShaderNodeTexCoord').outputs['UV']; im = t('ShaderNodeTexImage', dict(image=_im(path, False)), Vector=uv)
    n = t('ShaderNodeTexNoise', Vector=t('ShaderNodeTexCoord').outputs['Object'], Scale=9.0, Detail=8.0, Roughness=0.7).outputs[0]
    b = t('ShaderNodeBsdfPrincipled', Base_Color=t.mix(t.math('MULTIPLY', n, wear), im.outputs[0], (0.30, 0.26, 0.20)), Metallic=metal, Coat_Weight=coat,
          Roughness=t.math('ADD', rough, t.math('MULTIPLY', t.math('SUBTRACT', n, 0.5), 0.3), clamp=True))
    if emit:
        t.put(b, 'Emission Color', t('ShaderNodeTexImage', dict(image=_im(emit, False)), Vector=uv).outputs[0]); b.inputs['Emission Strength'].default_value = strength
    if bump: t.put(b, 'Normal', t('ShaderNodeBump', Strength=bump, Distance=0.002, Height=t('ShaderNodeRGBToBW', Color=im.outputs[0])))
    nt.links.new(b.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface'])
    return m


def _im(path, data=True):
    im = bpy.data.images.load(path, check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im


def pbr(tex, scale=1.0, tint=(1, 1, 1), bump=0.6, rough=(0.0, 1.0), metal=0.0, wet=0.0, puddle=0.0, moss=0.0, grime=0.0, lichen=0.0,
        streaks=0.0, sat=1.0, val=1.0, name=None, root=None, mossy=(0.045, 0.075, 0.016), under=None, coat=0.0, uv=False, rag=0.0):
    """Photo-scanned surface with weather painted on by where it is, in world space:
      scale    metres one texture tile covers       tint/sat/val   local colour
      grime    soot in corners and up from the ground (0..1)     streaks   rain runs down walls (0..1)
      moss     green on ledges, damp corners, low walls (0..1)   wet       darker and glossier everywhere (0..1)
      puddle   share of flat ground under still water (0..1)     under     second texture showing where paint fell off"""
    m = bpy.data.materials.new(name or tex); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    geo = t('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; oc = t('ShaderNodeTexCoord')
    sep = t('ShaderNodeSeparateXYZ', Vector=pos); nz = t('ShaderNodeSeparateXYZ', Vector=geo.outputs['Normal']).outputs['Z']
    big = t('ShaderNodeTexNoise', Vector=pos, Scale=0.55, Detail=6.0, Roughness=0.6).outputs[0]
    fine = t('ShaderNodeTexNoise', Vector=pos, Scale=6.0, Detail=6.0, Roughness=0.65).outputs[0]
    base = oc.outputs['UV'] if uv else oc.outputs['Object']

    def layer(tx, sc):
        d = os.path.join(root or PH, 'tex', tx)
        if not os.path.isdir(d): d = os.path.join(PH, '..', 'polyhaven', 'tex', tx)
        f = {k: next((os.path.join(d, n) for n in ns if os.path.exists(os.path.join(d, n))), None) for k, ns in
             dict(c=('Diffuse.jpg', 'diff.jpg'), n=('nor_gl.jpg', 'nor.jpg'), r=('Rough.jpg',), h=('Displacement.jpg',), a=('arm.jpg',)).items()}
        mp = t('ShaderNodeMapping', Vector=base); mp.inputs['Scale'].default_value = (1 / sc,) * 3

        def img(p, data):
            n = t('ShaderNodeTexImage', dict(image=_im(p, data)), Vector=mp)
            if not uv: n.projection = 'BOX'; n.projection_blend = 0.25
            return n.outputs[0]
        c = img(f['c'], False)
        if f['r']: r = img(f['r'], True)
        elif f['a']: r = t('ShaderNodeSeparateColor', Color=img(f['a'], True)).outputs[1]
        else: r = 0.8
        h = img(f['h'], True) if f['h'] else t('ShaderNodeRGBToBW', Color=c).outputs[0]
        return c, r, h
    c, r, h = layer(tex, scale)
    if under:                                                                       # flaked paint: second layer below
        c2, r2, h2 = layer(under[0], under[1]); k = under[2] if len(under) > 2 else 0.5
        mask = t.ramp(t.math('ADD', t.math('MULTIPLY', big, 0.75), t.math('MULTIPLY', fine, 0.35)), 0.80 - 0.35 * k, 0.83 - 0.35 * k)
        c = t.mix(mask, t.mix(1.0, c, tint, 'MULTIPLY'), c2); r = t.fmix(mask, r, r2)
        h = t.fmix(mask, t.math('ADD', t.math('MULTIPLY', h, 0.3), 0.7), t.math('MULTIPLY', h2, 0.4))
    else:
        c = t.mix(1.0, c, tint, 'MULTIPLY')
    hsv = t('ShaderNodeHueSaturation', Saturation=sat, Value=val, Color=c); c = hsv.outputs[0]
    c = t.mix(0.35, c, t.mix(big, (0.55, 0.55, 0.55), (1.25, 1.25, 1.25)), 'MULTIPLY')      # breaks visible tiling
    r = t.math('ADD', t.math('MULTIPLY', r, rough[1]), rough[0], clamp=True)
    wall = t.ramp(t.math('ABSOLUTE', nz), 0.35, 0.7, 1.0, 0.0)
    if streaks:
        sm = t('ShaderNodeMapping', Vector=pos); sm.inputs['Scale'].default_value = (5.0, 5.0, 0.16)
        sn = t('ShaderNodeTexNoise', Vector=sm, Scale=1.6, Detail=8.0, Roughness=0.7).outputs[0]
        k = t.math('MULTIPLY', t.math('MULTIPLY', t.ramp(sn, 0.50, 0.70), wall), t.math('MULTIPLY', t.ramp(big, 0.35, 0.6), streaks), clamp=True)
        c = t.mix(k, c, t.mix(0.85, c, (0.055, 0.050, 0.040)))
    if grime:
        ao = t('ShaderNodeAmbientOcclusion', dict(samples=8), Distance=0.5).outputs['AO']
        g = t.math('ADD', t.ramp(ao, 0.45, 0.95, 1.0, 0.0), t.math('MULTIPLY', t.ramp(sep.outputs['Z'], 0.0, 1.1, 1.0, 0.0), wall))
        g = t.math('MULTIPLY', t.math('MULTIPLY', g, t.ramp(fine, 0.25, 0.75, 0.4, 1.3)), grime, clamp=True)
        c = t.mix(g, c, t.mix(0.82, c, (0.050, 0.040, 0.028)))
    if lichen:                                                                      # pale crust in sharp-edged blotches, the skin of every old tree and wall in a wet country
        l1 = t('ShaderNodeTexNoise', Vector=pos, Scale=5.2, Detail=10.0, Roughness=0.70, Distortion=0.35).outputs[0]; l2 = t('ShaderNodeTexNoise', Vector=pos, Scale=31.0, Detail=4.0).outputs[0]
        k = t.math('MULTIPLY', t.ramp(l1, 0.64 - 0.15 * lichen, 0.70 - 0.15 * lichen), t.ramp(l2, 0.32, 0.55, 0.25, 0.70))
        c = t.mix(k, c, t.mix(l2, (0.15, 0.18, 0.135), (0.33, 0.36, 0.29))); c = t.mix(t.math('MULTIPLY', t.ramp(l1, 0.30, 0.42, 1.0, 0.0), 0.62), c, t.mix(1.0, c, (0.30, 0.30, 0.27), 'MULTIPLY'))
    if moss:
        flat = t.math('MULTIPLY', t.ramp(nz, 0.25, 0.8), 0.55)
        low = t.math('MULTIPLY', t.ramp(sep.outputs['Z'], 0.0, 2.6, 0.42, 0.0), wall)
        amt = t.math('ADD', t.math('ADD', flat, low), t.math('SUBTRACT', t.math('MULTIPLY', t.math('ADD', t.math('MULTIPLY', big, 0.65), t.math('MULTIPLY', fine, 0.35)), 1.5), 0.86))
        if rag:   # breaks the tide line of the moss into tongues and patches
            amt = t.math('ADD', amt, t.math('MULTIPLY', t.math('SUBTRACT', t('ShaderNodeTexNoise', Vector=pos, Scale=4.5, Detail=9.0, Roughness=0.72).outputs[0], 0.5), rag))
        k = t.ramp(t.math('ADD', amt, (moss - 0.5) * 0.9), 0.22, 0.42)
        mv = t('ShaderNodeTexNoise', Vector=pos, Scale=55.0, Detail=4.0).outputs[0]
        mc = t.mix(t.ramp(mv, 0.3, 0.7), tuple(x * 0.45 for x in mossy), tuple(x * 1.9 for x in mossy))
        c = t.mix(k, c, mc); r = t.fmix(k, r, 0.95); h = t.math('ADD', h, t.math('MULTIPLY', k, t.math('ADD', 0.35, t.math('MULTIPLY', mv, 0.9))))
    if wet:
        c = t.mix(wet, c, t.mix(1.0, c, (0.42, 0.42, 0.44), 'MULTIPLY')); r = t.fmix(wet * 0.85, r, t.math('MULTIPLY', r, 0.35))
    bmp = t('ShaderNodeBump', Strength=bump, Distance=0.02 * scale, Height=h)
    nrm = bmp.outputs[0]
    if puddle:
        level = t.math('ADD', t.math('MULTIPLY', big, 0.8), t.math('MULTIPLY', h, 0.2))
        k = t.math('MULTIPLY', t.ramp(level, puddle * 0.62 + 0.10, puddle * 0.62 + 0.17, 1.0, 0.0), t.ramp(nz, 0.9, 0.98))
        c = t.mix(k, c, t.mix(1.0, c, (0.20, 0.19, 0.17), 'MULTIPLY')); r = t.fmix(k, r, 0.03)
        vm = t('ShaderNodeMix', dict(data_type='VECTOR')); t.put(vm, 0, k); t.put(vm, 4, nrm); t.put(vm, 5, geo.outputs['Normal']); nrm = vm.outputs[1]
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=r, Metallic=metal, Normal=nrm, Coat_Weight=coat)
    out = t('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


def plain(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0, alpha=1.0, smudge=0.25, transmission=0.0, ior=1.5, sss=0.0, bump=0.0, bscale=200.0):
    """Clean manufactured surface (enamel, plastic, steel, glazed clay) with fingerprints in the roughness,
    because a perfectly even gloss is the first thing that reads as computer graphics."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    co = t('ShaderNodeTexCoord').outputs['Object']
    n1 = t('ShaderNodeTexNoise', Vector=co, Scale=7.0, Detail=8.0, Roughness=0.7).outputs[0]
    r = t.math('ADD', rough, t.math('MULTIPLY', t.math('SUBTRACT', n1, 0.5), smudge), clamp=True)
    c = t.mix(0.25, color, t.mix(n1, (0.7, 0.7, 0.7), (1.2, 1.2, 1.2)), 'MULTIPLY')
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=r, Metallic=metal, Coat_Weight=coat, Alpha=alpha,
          Transmission_Weight=transmission, IOR=ior, Subsurface_Weight=sss)
    if sss: b.inputs['Subsurface Radius'].default_value = (0.01, 0.006, 0.004); b.inputs['Subsurface Scale'].default_value = 1.0
    if emit: b.inputs['Emission Color'].default_value = col(color); b.inputs['Emission Strength'].default_value = emit
    if bump:
        bn = t('ShaderNodeTexNoise', Vector=co, Scale=bscale, Detail=2.0)
        t.put(b, 'Normal', t('ShaderNodeBump', Strength=bump, Distance=0.001, Height=bn.outputs[0]))
    if transmission: S(m, 'use_raytrace_refraction', True)
    if alpha < 1: S(m, 'surface_render_method', 'BLENDED')
    out = t('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


def water(name='Water', color=((0.045, 0.026, 0.011), (0.10, 0.062, 0.028)), rough=0.05, scale=1.0, chop=0.35, flow=(0.0, 0.0), rain=0.0, speed=1.0, light_=1.0):
    """River, flood, sea near the lens. Colours look far too dark in the node and that is right: most of what the
    eye sees is reflection. chop = wave height; rain 0..1 adds rings; flow = metres per second."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt); fps = bpy.context.scene.render.fps
    pos = t('ShaderNodeNewGeometry').outputs['Position']
    mp = t('ShaderNodeMapping', Vector=pos)
    for i in (0, 1):
        d = mp.inputs['Location'].driver_add('default_value', i).driver; d.expression = '%f*frame/%d' % (-flow[i], fps)
    H = 0.0
    for sc, w, sp in ((0.35, 1.0, 0.25), (1.5, 0.42, 0.6), (6.5, 0.12, 1.3), (30.0, 0.022, 2.4)):
        n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=mp, Scale=sc / scale, Detail=2.0, Distortion=0.4)
        drive(n.inputs['W'], 'frame/%d*%f' % (fps, sp * speed)); H = t.math('ADD', H, t.math('MULTIPLY', n.outputs[0], w))
    if rain:
        for i in range(3):
            v = t('ShaderNodeTexVoronoi', dict(voronoi_dimensions='2D', feature='F1'), Vector=mp, Scale=4.5 + i * 1.7, Randomness=0.9)
            ph = t.math('FRACT', t.math('ADD', t('ShaderNodeSeparateColor', Color=v.outputs['Color']).outputs[0], 0.0))
            tm = t.math('ADD', ph, 0.0); drive(tm.node.inputs[1], 'frame/%d*1.7+%f' % (fps, i * 0.37)); age = t.math('FRACT', tm)
            dd = t.math('SUBTRACT', v.outputs['Distance'], t.math('MULTIPLY', age, 0.5))
            ring = t.math('MULTIPLY', t.math('SINE', t.math('MULTIPLY', dd, 60.0)), t.ramp(t.math('ABSOLUTE', dd), 0.0, 0.10, 1.0, 0.0))
            H = t.math('ADD', H, t.math('MULTIPLY', ring, t.math('MULTIPLY', t.math('SUBTRACT', 1.0, age), 0.035 * rain)))
    big = t('ShaderNodeTexNoise', Vector=mp, Scale=0.12 / scale, Detail=5.0).outputs[0]
    c = t.mix(t.ramp(big, 0.35, 0.65), color[0], color[1])
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=rough, IOR=1.333, Specular_IOR_Level=0.5 * light_,
          Normal=t('ShaderNodeBump', Strength=chop, Distance=0.25 * scale, Height=H))
    out = t('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0], out.inputs['Surface'])
    return m


# ───────────────────────── living things, weather ─────────────────────────

def roots(objs, starts, mat, n=1, seed=1, length=9.0, step=0.09, r0=0.05, wander=0.55, fork=0.045, stick=0.6, spread=0.35, floor=0.0, name='Roots', hug=0.55, lead=None, res=6, shun=None):
    """Strangler-fig roots: walk down over real geometry from each start point, hug the wall, fall free where
    there is none, fork and thin out. The aerial-root look of a cây si on an old wall (Ta Prohm).
    lead=(x, y, z): where each root comes from, relative to its start, so it climbs over a parapet from the trunk instead of beginning in mid-air
    (or a function of the start point, to bring every root out of one crown). shun(p) -> (x, y, z): a push away from places where a thick root looks wrong, such as a window opening."""
    tree = bvh(objs); rr = random.Random(seed); lines = []

    def grow(p, d, r, left, depth, sd):
        pts, rad = [], []; k = 0; total = max(1, left / step); end = 0.10 if depth else 0.28
        while left > 0:
            w = nvec((p * 1.15) + Vector((sd * 7.1, sd * 3.3, 0))) * wander
            hit = tree.find_nearest(p, 0.9)
            tgt = Vector((w.x, w.y, -0.85 + 0.35 * w.z))
            if hit[0] is not None:
                q, nn = hit[0], hit[1]
                if (p - q).dot(nn) < 0: nn = -nn
                tgt -= nn * tgt.dot(nn)                                   # run along the surface
                if abs(nn.z) > 0.8: tgt += Vector((d.x, d.y, 0)).normalized() * 0.8 if Vector((d.x, d.y, 0)).length > 0.01 else Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0))
                want = q + nn * r * hug; p = p.lerp(want, stick)
            else:
                tgt = Vector((w.x * 0.25, w.y * 0.25, -1))                # hanging free
            if shun: tgt += Vector(shun(p))
            d = (d * 0.72 + tgt.normalized() * 0.28).normalized(); p = p + d * step
            f = 1 - k / total; pts.append(p.copy()); rad.append(r * (end + (1 - end) * f ** 0.8) * (1 + 0.22 * noise.noise(p * 3.1)))
            k += 1; left -= step
            if p.z < floor + 0.01:
                p.z = floor + 0.01; d.z = 0; left *= 0.86                 # reaches soil, runs along it and dives in
            if depth < 3 and k > 5 and rr.random() < fork * (1.3 - depth * 0.3):
                side = d.cross(hit[1] if hit[0] is not None else Vector((1, 0, 0)))
                grow(p.copy(), (d + side.normalized() * rr.choice((-1, 1)) * rr.uniform(0.5, 1.2) * (spread + 0.5)).normalized() if side.length > 0.01 else d, rad[-1] * rr.uniform(0.35, 0.68), left * rr.uniform(0.35, 0.8), depth + 1, sd + rr.random() * 9)
        if not depth and lead and pts:
            L_ = Vector(lead(pts[0]) if callable(lead) else lead) * rr.uniform(0.8, 1.2); up = Vector((0, 0, 0.10 + r)); pre = [pts[0] + L_ * (1 - i / 9) + up * math.sin(math.pi * i / 9) for i in range(9)]; rad[:0] = [rad[0] * (1.25 - 0.25 * i / 9) for i in range(9)]; pts[:0] = pre
        elif not depth: rad[:7] = [q * (0.12 + 0.88 * (i / 7) ** 0.6) for i, q in enumerate(rad[:7])]   # no sawn-off log at the start
        for i in range(min(14, len(rad) // 3)): rad[-1 - i] *= 0.14 + 0.86 * (i / 14) ** 0.7                 # a living tip is thin, never a sawn-off peg
        if len(pts) > 4: lines.append((pts, rad))
    for s in starts:
        for i in range(n):
            j = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.3, 0.3))) * spread
            grow(Vector(s) + j, Vector((j.x, j.y, -1)).normalized(), r0 * rr.uniform(0.45, 1.25), length * rr.uniform(0.6, 1.2), 0, rr.random() * 50)
    print('ROOTS', name, len(lines), 'strands')
    return tubes(name, lines, 1.0, mat, res)


def skin(objs, voxel=0.024, flutes=0.22, sides=20, smooth=3, thin=0.035, seed=1, press=None, name='Vo'):
    """One living skin over many roots, stems and limbs: every strand becomes a fluted tube and all of them are melted together, so the junctions swell like
    real strangler-fig wood instead of looking like pipes pushed through pipes. objs: curves from tubes(), roots(), strangle(), fig_crown() (removed afterwards, so tear() first).
    voxel: grain of the skin in metres (0.02-0.03 for wood seen from 4-15 m). Strands never thicker than thin stay plain tubes. press(p) -> 0..1: how flat a strand lies against a wall that runs along x.
    Returns one mesh object with the material of the first curve."""
    objs = list(objs) if isinstance(objs, (list, tuple)) else [objs]; mat = next((m for o in objs for m in o.data.materials if m), None); big, small = [], []
    for o in objs:
        M = np.array(o.matrix_world, 'f')
        for s in o.data.splines:
            n = len(s.points); co = np.empty(n * 4, 'f'); s.points.foreach_get('co', co); r = np.empty(n, 'f'); s.points.foreach_get('radius', r); r = r * o.data.bevel_depth
            co = co.reshape(-1, 4)[:, :3] @ M[:3, :3].T + M[:3, 3]; (big if r.max() > thin else small).append((co, r))
    soft = lambda q, k: [q.__setitem__(slice(1, -1), .25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:]) for _ in range(k)]

    def rings(lines, k, fl, stepk):
        V, F, nv = [], [], 0; an = np.arange(k) / k * 2 * math.pi; ca, sa = np.cos(an), np.sin(an)
        for i, (co, r) in enumerate(lines):
            co = co.astype(float).copy(); soft(co, 2); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(co, axis=0), axis=1))]
            if d[-1] < .02: continue
            m = max(5, int(d[-1] / max(.03, r.max() * stepk))); u = np.linspace(0, d[-1], m); P = np.stack([np.interp(u, d, co[:, j]) for j in range(3)], 1); soft(P, 2); R = np.maximum(np.interp(u, d, r), .0015)
            T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; N = np.cross(T_[0], (0, 1, 0) if abs(T_[0][1]) < .8 else (1, 0, 0)); N /= np.linalg.norm(N); w = seed * 5.1 + i * 3.3
            for j in range(m):
                N = N - T_[j] * N.dot(T_[j]); N /= np.linalg.norm(N) + 1e-9; B = np.cross(T_[j], N); f = np.ones(k)
                if fl:
                    s_ = u[j]; sw = 1 + .13 * noise.noise(Vector((w, 0, s_ * 1.9))) + .07 * noise.noise(Vector((w, 7, s_ * 5.2)))
                    f = np.array([sw + fl * (.62 - 2.1 * abs(noise.noise(Vector((c * 1.7 + w, q * 1.7, s_ * .55))))) + fl * .55 * noise.noise(Vector((c * 4.1, q * 4.1 + w, s_ * 1.1))) for c, q in zip(ca, sa)])
                off = (ca * f)[:, None] * N + (sa * f)[:, None] * B
                if press: off[:, 1] *= 1 - .42 * press(P[j]); off[:, 0] *= 1 + .16 * press(P[j])
                V.append(P[j] + off * R[j])
            for j in range(m - 1): a = np.arange(k) + nv + j * k; b = np.roll(a, -1); F += np.stack((a, b, b + k, a + k), 1).tolist()
            V.append(np.array([P[0] - T_[0] * R[0] * .4, P[-1] + T_[-1] * R[-1] * .6])); c0 = nv + m * k; F += [(c0, nv + (a + 1) % k, nv + a) for a in range(k)] + [(c0 + 1, nv + (m - 1) * k + a, nv + (m - 1) * k + (a + 1) % k) for a in range(k)]; nv = c0 + 2
        return np.concatenate(V).tolist(), F
    out = []
    if big:
        o = mesh(name, *rings(big, sides, flutes, .30), mat, True); md = o.modifiers.new('Lien', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.use_smooth_shade = True
        sm = o.modifiers.new('Muot', 'SMOOTH'); sm.factor = .5; sm.iterations = smooth; o = to_mesh(o); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); out.append(o)
    if small: out.append(mesh(name + 'Nho', *rings(small, 7, 0, .8), mat, True))
    for o in objs: bpy.data.objects.remove(o)
    if len(out) == 2:
        with bpy.context.temp_override(active_object=out[0], object=out[0], selected_objects=out, selected_editable_objects=out): bpy.ops.object.join()
    o = out[0]; o.name = name
    if mat and not o.data.materials: o.data.materials.append(mat)
    print('SKIN', name, len(big), 'melted', len(small), 'tubes', len(o.data.polygons), 'faces'); return o


def gnarl(o, amp=0.02, flutes=0.6, seed=1):
    """Relief in the geometry of a trunk or a big root: swellings, knots and long flutes where old roots fused, so its outline is never a clean tube.
    Turns the curve into a mesh (build it with res >= 14). amp in metres."""
    m = to_mesh(o); me = m.data; n = len(me.vertices); co = np.empty(n * 3, 'f'); no = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); co = co.reshape(-1, 3); no = no.reshape(-1, 3); s = seed * 3.7; d = np.empty(n, 'f')
    for i, (x, y, z) in enumerate(co.tolist()): d[i] = noise.noise(Vector((x * 2.6 + s, y * 2.6, z * 1.5))) + 0.45 * noise.noise(Vector((x * 7, y * 7 + s, z * 4.5))) + flutes * (abs(noise.noise(Vector((x * 11, y * 11, z * 1.1 + s)))) * -2 + 0.5) + 0.16 * noise.noise(Vector((x * 24, y * 24, z * 15)))
    me.vertices.foreach_set('co', (co + no * (d * amp)[:, None]).ravel()); me.update(); return m


def leaf_mat(name='Leaf', front=(0.045, 0.105, 0.018), back=(0.10, 0.17, 0.04), rough=0.38):
    """Waxy leaf that lights up when the sun is behind it; hue varies per leaf so foliage is never one green."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    oi = t('ShaderNodeObjectInfo'); geo = t('ShaderNodeNewGeometry')
    rnd = t.math('FRACT', t.math('ADD', oi.outputs['Random'], geo.outputs['Random Per Island']))
    c = t.mix(rnd, tuple(x * 0.62 for x in front), tuple(x * 1.5 for x in front))
    c = t.mix(t.ramp(rnd, 0.94, 0.97), c, (0.26, 0.17, 0.03))                                 # one leaf in twenty is dying
    uvx = t('ShaderNodeSeparateXYZ', Vector=t('ShaderNodeTexCoord').outputs['UV']).outputs['X']
    c = t.mix(t.ramp(t.math('ABSOLUTE', t.math('SUBTRACT', uvx, 0.5)), 0.012, 0.035, 0.55, 0.0), c, (0.16, 0.22, 0.07))   # midrib
    b = t('ShaderNodeBsdfPrincipled', Base_Color=c, Roughness=rough, Specular_IOR_Level=0.45)
    tr = t('ShaderNodeBsdfTranslucent', Color=t.mix(rnd, back, tuple(x * 1.6 for x in back)))
    mx = t('ShaderNodeMixShader', Factor=0.38); nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    out = t('ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def leaf_spray(name, mat, n=14, size=0.075, length=0.42, seed=1, droop=0.5, wide=0.42):
    """A twig with n folded, curled leaves (ficus shape: oval with a drip tip), as one mesh to scatter."""
    rr = random.Random(seed); V, F, UV = [], [], []
    for i in range(n):
        s = (i + 0.6) / n; base = Vector((0.05 * math.sin(s * 5 + seed), 0.05 * math.cos(s * 4), 0)) + Vector((s * length, 0, -droop * 0.35 * s * s * length))
        L = size * rr.uniform(0.7, 1.25) * (1 - 0.25 * s); side = 1 if i % 2 else -1
        q = (Matrix.Rotation(rr.uniform(-0.5, 0.5) + side * rr.uniform(0.5, 1.25), 4, 'Z') @ Matrix.Rotation(rr.uniform(0.05, 0.9) * droop, 4, 'Y') @ Matrix.Rotation(rr.uniform(-0.6, 0.6), 4, 'X'))
        row = 6; b = len(V)
        for j in range(row + 1):
            u = j / row; w = wide * L * (math.sin(math.pi * min(1, u ** 0.8)) ** 0.85) * (1 if u < 0.85 else 0.5) + (0.006 * L if u == 0 else 0)
            curl = -0.32 * L * u * u
            for x, k in ((-1, 0.16), (0, 0.0), (1, 0.16)): V.append(base + q @ Vector((u * L, x * w * 0.5, curl + k * w)))
        for j in range(row):
            for x in (0, 1):
                a = b + j * 3 + x; F.append((a, a + 1, a + 4, a + 3)); uu = x / 2
                UV += [(uu, j / row), (uu + 0.5, j / row), (uu + 0.5, (j + 1) / row), (uu, (j + 1) / row)]
    return mesh(name, V, F, mat, True, UV)


def rain(size=(16, 16, 10), loc=(0, 0, 0), n=9000, speed=8.5, wind=5.0, strength=1.2, color=(0.75, 0.85, 1.0), alpha=0.20, seed=3):
    """Falling streaks as thin quads that wrap around in height; motion blur does the rest."""
    rr = random.Random(seed); H = size[2]; V, F = [], []; fps = bpy.context.scene.render.fps
    lean = math.tan(math.radians(wind))
    for i in range(n):
        x, y, z = (rr.uniform(-size[0] / 2, size[0] / 2), rr.uniform(-size[1] / 2, size[1] / 2), rr.uniform(0, H * 2))
        w, l, a = rr.uniform(0.0004, 0.0009), rr.uniform(0.22, 0.45), rr.uniform(0, 3.14); dx, dy = w * math.cos(a), w * math.sin(a); b = len(V)
        V += [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + dx + lean * l, y + dy, z + l), (x - dx + lean * l, y - dy, z + l)]; F.append((b, b + 1, b + 2, b + 3))
    m = bpy.data.materials.new('Rain'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    mx = t('ShaderNodeMixShader', Factor=alpha); e = t('ShaderNodeEmission', Color=col(color), Strength=strength)
    nt.links.new(t('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); S(m, 'surface_render_method', 'BLENDED')
    o = mesh('Rain', V, F, m); o.visible_shadow = False
    fall = 'fmod(frame/%d*%f,%f)' % (fps, speed, H)                    # the mesh is twice as tall as it falls, so the wrap never shows
    o.driver_add('location', 2).driver.expression = '%f-%s' % (loc[2], fall)
    o.driver_add('location', 0).driver.expression = '%f-%f*%s' % (loc[0], lean, fall)
    o.location[1] = loc[1]
    return o


def steam(loc, height=0.45, r0=0.02, r1=0.11, density=9.0, color=(1, 1, 1), speed=0.22, g=0.55, lean=(0.05, 0.0), swirl=1.0):
    """Steam, smoke, breath: a volume whose plume widens upward and is torn apart by rising 4D noise.
    Needs light from behind or the side, otherwise steam does not show at all."""
    fps = bpy.context.scene.render.fps; w = r1 * 2.6 + max(abs(lean[0]), abs(lean[1])) * 2
    o = box('Steam', (w, w, height), (loc[0], loc[1], loc[2] + height / 2)); o.visible_shadow = False
    m = bpy.data.materials.new('Steam'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    p = t('ShaderNodeTexCoord').outputs['Object']; s = t('ShaderNodeSeparateXYZ', Vector=p)
    h = t.math('ADD', t.math('DIVIDE', s.outputs[2], height), 0.5)
    mp = t('ShaderNodeMapping', Vector=p); mp.inputs['Scale'].default_value = (1, 1, 0.55)
    mp.inputs['Location'].driver_add('default_value', 2).driver.expression = '%f*frame/%d' % (-speed * 0.55, fps)
    wob = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=mp, Scale=5.0, Detail=1.0); drive(wob.inputs['W'], 'frame/%d*0.25' % fps)
    wx, wy = (t.math('MULTIPLY', t.math('SUBTRACT', t('ShaderNodeSeparateColor', Color=wob.outputs[1]).outputs[i], 0.5), t.math('MULTIPLY', h, 0.42 * swirl * r1 / 0.11)) for i in (0, 1))
    x = t.math('SUBTRACT', t.math('ADD', s.outputs[0], wx), t.math('MULTIPLY', h, lean[0])); y = t.math('SUBTRACT', t.math('ADD', s.outputs[1], wy), t.math('MULTIPLY', h, lean[1]))
    rad = t.math('SQRT', t.math('ADD', t.math('MULTIPLY', x, x), t.math('MULTIPLY', y, y))); lim = t.fmix(t.math('POWER', h, 0.8), r0, r1)
    core = t.ramp(t.math('DIVIDE', rad, lim), 0.15, 1.0, 1.0, 0.0)
    n = t('ShaderNodeTexNoise', dict(noise_dimensions='4D'), Vector=mp, Scale=11.0, Detail=5.0, Roughness=0.6, Distortion=0.8); drive(n.inputs['W'], 'frame/%d*0.35' % fps)
    d = t.math('MULTIPLY', t.math('MULTIPLY', core, t.ramp(n.outputs[0], 0.40, 0.66)), t.math('MULTIPLY', t.ramp(h, 0.0, 0.03), t.ramp(h, 0.25, 1.0, 1.0, 0.0)))
    d = t.math('MULTIPLY', d, t.math('DIVIDE', r1, lim))                                      # same vapour through a narrower throat is thicker
    v = t('ShaderNodeVolumePrincipled', Color=col(color), Density=t.math('MULTIPLY', d, density), Anisotropy=g)
    nt.links.new(v.outputs[0], t('ShaderNodeOutputMaterial').inputs['Volume']); o.data.materials.append(m)
    return o


def splash(center, t0, r=5.0, height=9.0, n=260, drops=130, drop=(0.012, 0.045), color=(0.42, 0.47, 0.52), glow=0.0, seed=8):
    """Something heavy meets water at second t0: clots of drops thrown up in a crown, each on its own ballistic arc, tearing apart as they fly."""
    rr = random.Random(seed); sc = bpy.context.scene; fps = sc.render.fps; m = bpy.data.materials.new('Spray'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)
    mx = t('ShaderNodeAddShader'); nt.links.new(t('ShaderNodeBsdfTranslucent', Color=col(color)).outputs[0], mx.inputs[0]); nt.links.new(t('ShaderNodeBsdfDiffuse', Color=col(color)).outputs[0], mx.inputs[1])
    ad = t('ShaderNodeAddShader'); nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(t('ShaderNodeEmission', Color=col(color), Strength=glow).outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface'])
    kinds = []; oc = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.6), (0, 0, -1.6)]; fc = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    for k in range(6):
        V, F = [], []
        for i in range(drops):
            p = Vector((rr.gauss(0, .34), rr.gauss(0, .34), rr.gauss(0, .62))); q = drop[0] + (drop[1] - drop[0]) * rr.random() ** 3; b = len(V); V += [tuple(p + Vector(v) * q) for v in oc]; F += [tuple(b + j for j in f) for f in fc]
        kinds.append(mesh('Spray%d' % k, V, F, m)); kinds[-1].hide_render = kinds[-1].hide_viewport = True
    vz = math.sqrt(2 * 9.81 * height)
    for i in range(n):
        o = put(kinds[i % 6].data, 'spray'); o.visible_shadow = False; a = rr.uniform(0, 6.283); u = rr.random() ** 1.6; s0 = t0 + rr.random() ** 2 * .45; z = vz * (1 - .75 * u) * rr.uniform(.75, 1.05); out = r * (.12 + .55 * u) * rr.uniform(.7, 1.3); p0 = Vector(center) + Vector((math.cos(a), math.sin(a), 0)) * r * .3 * rr.random()
        life = 2 * z / 9.81; ks = []
        for q in range(13): h = life * q / 12; ks.append((s0 + h, p0 + Vector((math.cos(a) * out * h, math.sin(a) * out * h, z * h - 4.905 * h * h - .8)), Vector((1, 1, 1)) * (.35 + 1.5 * h / life ** .5)))
        for tt, loc, sca in ks: o.location = loc; o.scale = sca; f = tt * fps; o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)
        o.rotation_euler = (0, 0, a)


def birds(center, size=(20, 8, 8), n=60, vel=(9, 0, 1.5), span=0.42, color=(0.02, 0.02, 0.022), seed=6, beat=5.0, t0=0.0):
    """A flock that beats its wings and crosses the frame. vel = metres per second, t0 = second at which it takes off from center."""
    rr = random.Random(seed); sc = bpy.context.scene; fps = sc.render.fps; mt = plain('Bird', color, 0.7); P = []; end = sc.frame_end
    for k in range(7):
        s = span; V = [(0, .34 * s, 0), (0, -.34 * s, 0), (0, .02 * s, .05 * s), (.5 * s, .10 * s, 0), (.5 * s, -.10 * s, 0), (s, -.08 * s, 0), (-.5 * s, .10 * s, 0), (-.5 * s, -.10 * s, 0), (-s, -.08 * s, 0), (.07 * s, -.5 * s, 0), (-.07 * s, -.5 * s, 0)]
        o = mesh('Bird%d' % k, V, [(0, 2, 3), (2, 4, 3), (2, 1, 4), (3, 4, 5), (0, 6, 2), (2, 6, 7), (2, 7, 1), (6, 8, 7), (1, 9, 10)], mt); o.shape_key_add(name='B'); q = o.shape_key_add(name='Up'); q.slider_min = -1
        for i, v in enumerate(V): a = abs(v[0]) / s; q.data[i].co = (v[0] * (1 - .25 * a), v[1], v[2] + a ** 1.3 * s * .62)
        q.driver_add('value').driver.expression = 'sin(frame/%d*%f+%f)' % (fps, beat * 6.283 * rr.uniform(.85, 1.15), k * .9); o.hide_render = o.hide_viewport = True; P.append(o)
    for i in range(n):
        o = put(P[i % 7].data, 'bird'); p = Vector([center[k] + rr.gauss(0, .3) * size[k] for k in range(3)]); v = Vector(vel) + Vector((rr.gauss(0, 1.6), rr.gauss(0, 1.6), rr.gauss(0, .9)))
        a = p + v * -t0; b = p + v * (end / fps - t0); o.rotation_euler = (math.radians(rr.uniform(0, 14)), math.radians(rr.uniform(-18, 18)), math.atan2(-v.x, v.y)); keys(o, 'location', [(0, a), (end / fps, b)], ease=0)


def motes(center, size, n=400, r=(0.0004, 0.0011), color=(1, 0.95, 0.85), strength=1.0, drift=0.02, seed=5):
    """Dust hanging in a shaft of light: lit by the scene, so it only shows where the sun is."""
    rr = random.Random(seed); ico = bpy.data.meshes.new('mote'); import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.to_mesh(ico); bm.free()
    m = bpy.data.materials.new('Dust'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = T(nt)          # translucent: glows when back-lit
    mx = t('ShaderNodeAddShader'); nt.links.new(t('ShaderNodeBsdfTranslucent', Color=col(color)).outputs[0], mx.inputs[0]); nt.links.new(t('ShaderNodeBsdfDiffuse', Color=col(color)).outputs[0], mx.inputs[1])
    nt.links.new(mx.outputs[0], t('ShaderNodeOutputMaterial').inputs['Surface']); ico.materials.append(m); c = bpy.data.collections.new('Motes'); bpy.context.scene.collection.children.link(c)
    fps = bpy.context.scene.render.fps
    for i in range(n):
        o = bpy.data.objects.new('mote', ico); c.objects.link(o); o.scale = (rr.uniform(*r),) * 3; o.visible_shadow = False
        p = [center[k] + rr.uniform(-0.5, 0.5) * size[k] for k in range(3)]
        for k in range(3): o.driver_add('location', k).driver.expression = '%f+%f*sin(frame/%d*%f+%f)' % (p[k], drift * rr.uniform(0.5, 2), fps, rr.uniform(0.15, 0.6), rr.uniform(0, 6))
    return c


def clear_lens(limit=2.4, count=False):
    """A mote that floats close past the glass reads as a white ball. Takes away the dust that grows wider than
    'limit' px (of a 960 px picture) anywhere in the shot; count=True only looks. Returns [(px, second, x, y)], widest first."""
    import re; import numpy as np
    sc = bpy.context.scene; c = sc.camera; D = [o for k in bpy.data.collections if k.name.startswith('Motes') for o in k.objects]
    if not (c and D): return []
    num = re.compile(r'-?\d+\.?\d*')
    K = np.array([[[float(v) for v in num.findall(d.driver.expression)] for d in sorted(o.animation_data.drivers, key=lambda d: d.array_index)] for o in D])
    R = np.array([o.scale.x for o in D]); best = np.zeros(len(D)); at = np.zeros((len(D), 3))
    probe = bpy.data.scenes.new('probe'); probe.collection.objects.link(c)           # the camera alone: no need to evaluate the whole set
    for f in range(1, sc.frame_end + 1, 4):
        probe.frame_set(f); e = c.evaluated_get(probe.view_layers[0].depsgraph); M = np.array(e.matrix_world.inverted()); g = e.data.lens / e.data.sensor_width * 960
        Q = (K[..., 0] + K[..., 1] * np.sin(f / K[..., 2] * K[..., 3] + K[..., 4])) @ M[:3, :3].T + M[:3, 3]; d = np.maximum(-Q[:, 2], 1e-4)
        x, y = Q[:, 0] / d * g, Q[:, 1] / d * g; px = np.where((d > e.data.clip_start) & (abs(x) < 500) & (abs(y) < 290), 2 * R * g / d, 0)
        up = px > best; best[up] = px[up]; at[up] = np.stack([np.full(len(D), f / sc.render.fps), x + 480, 270 - y], 1)[up]
    bpy.data.scenes.remove(probe); bad = [i for i in np.argsort(-best) if best[i] > limit]; out = [(round(float(best[i]), 1), *(round(float(v), 2) for v in at[i])) for i in bad]
    if not count:
        for o in [D[i] for i in bad]: bpy.data.objects.remove(o)
    return out


# ───────────────────────── the camera operator ─────────────────────────

def cam(lens=35, fstop=2.8, eye=(0, -5, 1.6), look=(0, 0, 1.2), focus=None, blades=9, squeeze=1.0, sensor=36.0, roll=0.0):
    """Full-frame camera in real terms: lens in mm, f-number, focus on a point or an object."""
    c = bpy.data.cameras.new('Cam'); o = put(c, 'Cam'); c.lens = lens; c.sensor_width = sensor; c.clip_start = 0.02; c.clip_end = 5000
    tgt = put(None, 'Look'); tgt.location = look; o.location = eye
    k = o.constraints.new('TRACK_TO'); k.target = tgt; k.track_axis = 'TRACK_NEGATIVE_Z'; k.up_axis = 'UP_Y'
    f = put(None, 'Focus'); f.location = focus if focus is not None else look
    c.dof.use_dof = fstop is not None; c.dof.focus_object = f
    c.dof.aperture_fstop = fstop or 8; c.dof.aperture_blades = blades; c.dof.aperture_ratio = squeeze
    bpy.context.scene.camera = o
    return o, tgt, f


def _speeds(P, dt):
    """Speed at each mark for marks at uneven times: a monotone cubic (Fritsch-Carlson), so the move never overshoots a mark and springs back."""
    S = [(b - a) / max(h, 1e-6) for a, b, h in zip(P, P[1:], dt)]

    def end(h, k, s, r):
        m = ((2 * h + k) * s - h * r) / (h + k)
        return 0 if m * s <= 0 else (3 * s if s * r < 0 and abs(m) > 3 * abs(s) else m)
    M = [Vector([end(dt[0], dt[1], s, r) for s, r in zip(S[0], S[1])])]
    for h, k, p, n in zip(dt, dt[1:], S, S[1:]): M.append(Vector([0 if s * r <= 0 else 3 * (h + k) / ((2 * k + h) / s + (k + 2 * h) / r) for s, r in zip(p, n)]))
    return M + [Vector([end(dt[-1], dt[-2], s, r) for s, r in zip(S[-1], S[-2])])]


def keys(o, path, ks, prop=None, ease=0.12):
    """Animate through ks = [(second, value)…] at near-constant speed with a short soft start and end.
    Film dollies glide; full ease-in-out on every shot is the 3D-software look."""
    prop = prop or path; many = hasattr(getattr(o, prop), '__len__')
    fps = bpy.context.scene.render.fps; t0, t1 = ks[0][0], ks[-1][0]; n = max(2, round((t1 - t0) * 6))
    P = [Vector(v) if isinstance(v, (tuple, list, Vector)) else Vector((v, 0, 0)) for _, v in ks]; ts = [k for k, _ in ks]
    dt = [b - a for a, b in zip(ts, ts[1:])]; even = len(P) < 3 or max(dt) < 1.2 * min(dt); M = [] if even else _speeds(P, dt)

    def warp(u):                                     # trapezoid speed profile
        e = min(0.49, ease); a = 1 / (1 - e)
        return a * u * u / (2 * e) if u < e else (1 - a * (1 - u) ** 2 / (2 * e) if u > 1 - e else a * (u - e / 2))

    def at(t):
        i = next((j for j in range(len(ts) - 1) if t <= ts[j + 1]), len(ts) - 2); u = (t - ts[i]) / (ts[i + 1] - ts[i])
        if len(P) == 2: return P[0].lerp(P[1], u)
        if not even: return ((1 + 2 * u) * P[i] + u * dt[i] * M[i]) * (1 - u) ** 2 + ((3 - 2 * u) * P[i + 1] - (1 - u) * dt[i] * M[i + 1]) * u * u
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]              # Catmull-Rom through the marks
        return 0.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    for i in range(n + 1):
        u = i / n; t = t0 + (t1 - t0) * (warp(u) if ease else u); v = at(min(t1, max(t0, t)))
        setattr(o, prop, v if many else v.x); o.keyframe_insert(path, frame=1 + (t0 + (t1 - t0) * u) * fps)


def shot(move='push', lens=35, fstop=2.8, eye=(0, -5, 1.6), look=(0, 0, 1.2), travel=1.0, seconds=None, focus=None, rack=None, to=None, ease=0.12, squeeze=1.0, rack_at=(0.3, 0.65), **kw):
    """One motivated camera move. travel is in metres (degrees for orbit). Moves:
      static   locked off, the subject moves        push / pull   dolly in or out along the lens axis
      truck    sideways, parallel (+ = right)       crane         up (+) or down while the subject stays framed
      rise     straight up, look follows            orbit         arc around the subject
      reveal   truck out from behind a foreground   follow        eye and look both travel by to=(dx,dy,dz)
      drop     crane down and push at once          rack          locked off, focus travels to rack=(x,y,z)
    rack_at=(start, end) of the focus pull as fractions of the shot; keep the thing the voice is talking about sharp until the voice has said it"""
    sc = bpy.context.scene; s = seconds or (sc.frame_end - sc.frame_start + 1) / sc.render.fps
    c, tg, fo = cam(lens, fstop, eye, look, focus, squeeze=squeeze, **kw); E, L = Vector(eye), Vector(look); f = (L - E).normalized(); r = f.cross(Vector((0, 0, 1))).normalized()
    a, b, la, lb = E, E, L, L
    if move == 'push': b = E + f * travel
    elif move == 'pull': b = E - f * travel
    elif move in ('truck', 'reveal'): b = E + r * travel; lb = L + r * travel * (0.0 if move == 'reveal' else 1.0)
    elif move == 'crane': b = E + Vector((0, 0, travel))
    elif move == 'rise': b = E + Vector((0, 0, travel)); lb = L + Vector((0, 0, travel))
    elif move == 'drop': b = E + f * abs(travel) * 0.8 + Vector((0, 0, -abs(travel)))
    elif move == 'follow': b = E + Vector(to); lb = L + Vector(to)
    if move == 'orbit':
        v = E - L; pts = [(s * i / 6, L + Matrix.Rotation(math.radians(travel * i / 6), 3, 'Z') @ v) for i in range(7)]; keys(c, 'location', pts, ease=ease)
    elif b != a: keys(c, 'location', [(0, a), (s, b)], ease=ease)
    if lb != la: keys(tg, 'location', [(0, la), (s, lb)], ease=ease)
    if rack is not None: keys(fo, 'location', [(s * rack_at[0], focus or look), (s * rack_at[1], rack)], ease=0.4)
    return c, tg, fo


def pull_focus(cam_obj, fstop):
    cam_obj.data.dof.aperture_fstop = fstop
