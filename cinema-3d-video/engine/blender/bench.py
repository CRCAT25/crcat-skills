# What does quality cost on this scene? Renders one frame with several settings, prints seconds and the error against the best one.
#   guard.sh 8 blender -b x.blend -P bench.py -- <percent> <frame> <out dir>
import bpy, sys, os, time
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; r = sc.render; e = sc.eevee; D = a[2]; os.makedirs(D, exist_ok=True); sc.frame_set(int(a[1])); ref = None
base = int(a[0])
for name, pct, spp, tile, vs in (('best', base, 64, '8', 64), ('s32', base, 32, '8', 64), ('s24', base, 24, '8', 64), ('s16', base, 16, '8', 64), ('s24 fog16', base, 24, '16', 48), ('s32 at 67%', round(base * .667), 32, '8', 64), ('s24 at 50%', round(base * .5), 24, '8', 64)):
    r.resolution_percentage = pct; e.taa_render_samples = spp; e.volumetric_tile_size = tile; e.volumetric_samples = vs; p = os.path.join(D, name.replace(' ', '_').replace('%', '') + '.png'); r.filepath = p
    if name == 'best': bpy.ops.render.render()                                              # first one pays for shaders and textures
    t = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t
    im = bpy.data.images.load(p); im.scale(960, 540); v = np.empty(960 * 540 * 4, 'f4'); im.pixels.foreach_get(v); v = v.reshape(-1, 4)[:, :3]; ref = v if ref is None else ref
    print('BENCH %-12s %5.1f s   error %.4f' % (name, t, float(np.abs(v - ref).mean())), flush=True)
