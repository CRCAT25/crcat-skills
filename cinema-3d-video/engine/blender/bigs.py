import bpy, sys
from collections import defaultdict
g = defaultdict(list); dg = bpy.context.evaluated_depsgraph_get(); tot = 0
for i in dg.object_instances:
    o = i.object
    if o.type not in ('MESH', 'CURVE'): continue
    try: me = o.to_mesh()
    except Exception: continue
    n = sum(max(0, p.loop_total - 2) for p in me.polygons) if len(me.polygons) < 3000 else len(me.loops) - 2 * len(me.polygons)
    g[(o.type, o.name.split('.')[0], n)].append((round(i.matrix_world.translation.x, 1), round(i.matrix_world.translation.y, 1))); tot += n; o.to_mesh_clear()
print('BIG total', tot)
for (ty, n, t), l in sorted(g.items(), key=lambda kv: -kv[0][2] * len(kv[1]))[:16]: print('BIG', ty, n, t, len(l), l[:5])
