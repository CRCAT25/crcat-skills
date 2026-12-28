import bpy, sys, json
out, fr, pct, spec = sys.argv[sys.argv.index('--') + 1:]
sp = json.loads(spec); s = bpy.context.scene; s.frame_set(int(fr)); r = s.render
r.resolution_percentage = int(pct); s.eevee.taa_render_samples = sp.get('n', 8)
b = sp.get('b')
if b: r.use_border, r.use_crop_to_border = True, True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = b
for k, v in sp.get('mats', {}).items():
    for m in bpy.data.materials:
        if m.name.split('.')[0] == k:
            for n in m.node_tree.nodes:
                for (t, i), val in [((q.split('.')[0], int(q.split('.')[1])), z) for q, z in v.items()]:
                    if n.type == t: n.inputs[i].default_value = val
for p in bpy.data.particles:
    if 'len' in sp: p.hair_length *= sp['len']
    if 'rs' in sp: p.radius_scale *= sp['rs']
r.image_settings.file_format = 'PNG'; r.filepath = out; bpy.ops.render.render(write_still=True); print('SNAP', out)
