"""Shrink every loaded image to a real 8-bit PNG before saving the scene. Call at the end of the build script:

    import tex8; tex8.convert(os.path.join(OUT, 'tex8'))

Poly Haven models ship .exr / 16-bit PNG maps. Blender loads those as 32-bit float (16–64 MB each, 100+ images),
which is what filled a 16 GB Mac. 2K colour + 1K for the other maps took the scene from 10.4 GB to 5–6 GB with
no visible change. `Image.save()` as PNG keeps 16 bits and reloads as float, so a new byte image is made instead.
"""
import os
import bpy
import numpy as np


def convert(out_dir, color_cap=2048, data_cap=1024, need=None):
    """need: picture name -> pixels it may keep although the cap is smaller (closeup.need)"""
    os.makedirs(out_dir, exist_ok=True)
    for im in list(bpy.data.images):
        if im.source != 'FILE' or im.name.lower().endswith(('.hdr', '.exr_sky')) or not im.size[0]:
            continue                                    # keep the HDRI sky as float
        cap = max(color_cap if 'diff' in im.name.lower() else data_cap, (need or {}).get(im.name, 0))
        if not im.is_float and max(im.size) <= cap:
            continue
        cs = im.colorspace_settings.name
        srgb = cs == 'sRGB'
        if max(im.size) > cap:
            im.scale(cap * im.size[0] // max(im.size), cap * im.size[1] // max(im.size))
        w, h = im.size
        px = np.empty(w * h * 4, dtype=np.float32)
        im.pixels.foreach_get(px)
        if im.is_float and srgb:                        # float buffers are linear; a byte sRGB image stores encoded values
            c = px.reshape(-1, 4)[:, :3].clip(0, 1)
            px.reshape(-1, 4)[:, :3] = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
        name = im.name
        im.name = name + '_src'
        b = bpy.data.images.new(name, w, h, alpha=True, float_buffer=False, is_data=not srgb)
        b.colorspace_settings.name = cs
        b.alpha_mode = im.alpha_mode
        b.pixels.foreach_set(px.clip(0, 1))
        b.file_format = 'PNG'
        b.filepath_raw = os.path.join(out_dir, name.replace('.', '_') + '.png')
        b.save()
        im.user_remap(b)
        bpy.data.images.remove(im)
        b.source = 'FILE'
        b.reload()
        b.colorspace_settings.name = cs
    mb = sum(i.size[0] * i.size[1] * 4 * (4 if i.is_float else 1) for i in bpy.data.images) / 1e6
    print('IMAGES %d MB' % mb)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
