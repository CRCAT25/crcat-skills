"""Textures for the 4K version: full size where the camera comes close, smooth relief where even that is not enough.

need(W)    looks through the camera over the shot and says how many pixels each picture needs so that one of its
           pixels is no bigger than one on screen; cine.done() then keeps those pictures larger than the usual cap
smooth(W)  a height picture whose pixels still cover more than two on screen would show as little square steps:
           it gets a cubic copy near the lens (far away the mip-mapped one stays, cubic shimmers when small)

Used by cine.done() when FINAL_W is set. By hand, on a finished file, to see what it would do:
    Blender -b in.blend --python-exit-code 3 -P closeup.py [-- w=3840]
"""
import sys
import bpy


def pictures(nt, relief=False):
    """image nodes of a material (or only those feeding a Bump height) -> repeats per unit, coordinate kind"""
    names = set()
    def up(node, seen):
        if node in seen: return
        seen.add(node)
        if node.type == 'TEX_IMAGE': names.add(node.name)
        for i in node.inputs:
            for l in i.links: up(l.from_node, seen)
    if relief:
        for n in nt.nodes:
            if n.type == 'BUMP':
                for l in n.inputs['Height'].links: up(l.from_node, set())
    else: names = {n.name for n in nt.nodes if n.type == 'TEX_IMAGE'}
    res = {}
    for k in names:
        n = nt.nodes[k]
        if not n.image or not n.image.size[0] or n.interpolation != 'Linear': continue
        rep, kind = 1.0, 'UV'; v = n.inputs['Vector'].links[0].from_socket if n.inputs['Vector'].links else None
        while v is not None:
            s = v.node; nxt = None
            if s.type == 'MAPPING':
                rep *= max(abs(x) for x in s.inputs['Scale'].default_value)
                nxt = s.inputs['Vector'].links[0].from_socket if s.inputs['Vector'].links else None
            elif s.type == 'TEX_COORD': kind = v.name
            elif s.type == 'NEW_GEOMETRY': kind = 'World'
            elif s.type not in ('UVMAP', 'ATTRIBUTE'): kind = '?'
            v = nxt
        res[k] = (max(rep, 1e-6), kind)
    return res


def look(sc, nx=56, ny=32, times=2):
    """material name -> [(distance, object scale, uv repeats per metre)] of the points the camera sees"""
    cam = sc.camera; seen = {}; cache = {}; off = []; f0, f1 = sc.frame_start, sc.frame_end
    def hide(o):
        if not o.hide_viewport: o.hide_viewport = True; off.append(o)
    for o in sc.objects:
        if o.hide_render or not o.visible_camera or o.type in ('VOLUME', 'CURVES'): hide(o)
    for q in range(times):
        sc.frame_set(round(f0 + (f1 - f0) * (q + .5) / times)); small = []
        for o in sc.objects:                                                    # not there yet: scale 0 makes every ray hit
            if not o.hide_viewport and min(abs(x) for x in o.matrix_world.to_scale()) < 1e-5: o.hide_viewport = True; small.append(o)
        dg = bpy.context.evaluated_depsgraph_get(); M = cam.matrix_world; eye = M.translation.copy()
        c = [M @ v for v in cam.data.view_frame(scene=sc)]                      # right top, right bottom, left bottom, left top
        for j in range(ny):
            for i in range(nx):
                u, v = (i + .5) / nx, (j + .5) / ny
                d = (c[3].lerp(c[0], u).lerp(c[2].lerp(c[1], u), v) - eye).normalized(); p0 = eye.copy()
                for _ in range(5):                                              # through glass, haze, dust
                    ok, p, nrm, ix, ob, mw = sc.ray_cast(dg, p0, d)
                    if not ok: break
                    key = (ob.name, ix)
                    if key not in cache:
                        me = ob.evaluated_get(dg).data; sl = ob.evaluated_get(dg).material_slots; mat = None; uvd = 0
                        if hasattr(me, 'polygons') and ix < len(me.polygons) and len(sl):
                            pl = me.polygons[ix]; mat = sl[min(pl.material_index, len(sl) - 1)].material
                            uvl = me.uv_layers.active
                            if uvl and mat:
                                li = list(pl.loop_indices); r3 = mw.to_3x3()
                                for x, y in zip(li, li[1:] + li[:1]):
                                    ln = (r3 @ (me.vertices[me.loops[x].vertex_index].co - me.vertices[me.loops[y].vertex_index].co)).length
                                    if ln > 1e-6: uvd = max(uvd, (uvl.uv[x].vector - uvl.uv[y].vector).length / ln)
                        nt = mat.node_tree if mat else None
                        cache[key] = (mat.name if nt and any(n.type == 'TEX_IMAGE' for n in nt.nodes) else None, max(abs(x) for x in mw.to_scale()), uvd)
                    mat, sca, uvd = cache[key]
                    if mat: seen.setdefault(mat, []).append(((p - eye).length, sca, uvd)); break
                    p0 = p + d * 1e-3
        for o in small: o.hide_viewport = False
    for o in off: o.hide_viewport = False
    return seen


def tile(hit, rep, kind):
    """metres that one repeat of the picture covers at this point, 0 if unknown"""
    d, sca, uvd = hit
    return sca / rep if kind in ('Object', 'Generated') else 1 / rep if kind == 'World' else 1 / (rep * uvd) if kind == 'UV' and uvd else 0


def at(xs, q): xs = sorted(xs); return xs[min(len(xs) - 1, int(len(xs) * q))]


def pixels(W):
    c = bpy.context.scene.camera.data; return W * c.lens / c.sensor_width       # screen pixels per metre, one metre away


def need(W=3840, budget=700, seen=None):
    """picture name -> pixels wanted, the most visible surfaces first, until 'budget' MB of extra memory is used"""
    sc = bpy.context.scene; fr = sc.frame_current; k = pixels(W); seen = seen or look(sc); want = []; out = {}
    for m, hits in sorted(seen.items(), key=lambda x: -len(x[1])):
        nt = bpy.data.materials[m].node_tree
        for nn, (rep, kind) in pictures(nt).items():
            s = [tile(h, rep, kind) * k / h[0] for h in hits]; s = [x for x in s if x]
            if s: want.append((nt.nodes[nn].image, at(s, .9)))
    for im, s in want:
        s = next((x for x in (256, 512, 768, 1024, 1536, 2048, 4096) if x >= s * .9), 4096); s = min(s, max(im.size))
        cost = (s * s - min(768, s) ** 2) * 4 * 1.33 / 1e6
        if s > out.get(im.name, 0) and cost <= budget: out[im.name] = s; budget -= cost
    sc.frame_set(fr); return out, seen


def smooth(W=3840, seen=None):
    sc = bpy.context.scene; fr = sc.frame_current; k = pixels(W); done = []
    for name, hits in (seen or look(sc)).items():
        nt = bpy.data.materials[name].node_tree
        for nn, (rep, kind) in pictures(nt, True).items():
            n = nt.nodes[nn]; size = max(n.image.size)
            big = [(tile(h, rep, kind) / size * k / h[0], h[0]) for h in hits]; big = [x for x in big if x[0]]       # screen pixels per picture pixel
            if not big or at([x[0] for x in big], .98) < 2.0: continue
            d1 = at([x[0] * x[1] for x in big], .5); whole = at([x[0] for x in big], .03) > 1.25                    # d1: distance where both are equal
            done.append((name, round(at([x[0] for x in big], .98), 1), 'all' if whole else 'near'))
            if whole: n.interpolation = 'Cubic'; continue
            c = nt.nodes.new('ShaderNodeTexImage'); c.image = n.image; c.interpolation = 'Cubic'; c.extension = n.extension
            c.projection = n.projection; c.projection_blend = n.projection_blend
            if n.inputs['Vector'].links: nt.links.new(n.inputs['Vector'].links[0].from_socket, c.inputs['Vector'])
            cd = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
            nt.links.new(cd.outputs['View Distance'], mr.inputs['Value'])
            for s, v in (('From Min', d1 / 2.4), ('From Max', d1 / 1.2), ('To Min', 1.0), ('To Max', 0.0)): mr.inputs[s].default_value = v
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; tos = [l.to_socket for l in n.outputs['Color'].links]
            nt.links.new(mr.outputs['Result'], mx.inputs['Factor'])
            a, b = [s for s in mx.inputs if s.type == 'RGBA'][:2]; o = next(s for s in mx.outputs if s.type == 'RGBA')
            nt.links.new(n.outputs['Color'], a); nt.links.new(c.outputs['Color'], b)
            for t in tos: nt.links.new(o, t)
    sc.frame_set(fr); return done


if __name__ == '__main__':
    W = next((int(x[2:]) for x in sys.argv if x.startswith('w=')), 3840); n, seen = need(W)
    for m, h in sorted(seen.items(), key=lambda x: -len(x[1])): print('SEEN', m, len(h), 'from', round(min(x[0] for x in h), 2), 'to', round(max(x[0] for x in h), 2), 'm')
    for im, s in n.items(): print('NEED', im, s, 'has', max(bpy.data.images[im].size))
    for x in smooth(W, seen): print('SMOOTH', *x)
