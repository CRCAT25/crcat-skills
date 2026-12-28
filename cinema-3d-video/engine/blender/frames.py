# Stills or a stretch of frames of a .blend.
#   blender -b x.blend -P frames.py -- still <percent> <frame> [...]            still_NNNN.png beside the .blend
#   blender -b x.blend -P frames.py -- seq <percent> <first> <last> <step> <dir>   JPEG 95 frames, skips the ones already there
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; r = sc.render; r.resolution_percentage = int(a[1])
if os.environ.get('SAMPLES'): sc.eevee.taa_render_samples = int(os.environ['SAMPLES'])   # quick previews
if a[0] == 'still':
    for f in a[2:]:
        t = time.time(); sc.frame_set(int(f)); r.filepath = os.path.join(os.path.dirname(bpy.data.filepath), 'still_%04d.png' % int(f)); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t, 1), 's')
else:
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 95; os.makedirs(a[5], exist_ok=True); fs = range(int(a[2]), int(a[3]) + 1, int(a[4])); t = time.time()
    for i, f in enumerate(fs):
        p = os.path.join(a[5], '%05d.jpg' % i)
        if os.path.exists(p): continue
        sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)
    print('FRAME', len(fs), 'frames', round(time.time() - t), 's')
