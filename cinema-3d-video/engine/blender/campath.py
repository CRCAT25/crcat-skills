"""Where do world points sit in the picture while the camera moves? No rendering.
blender -b shot.blend --python-exit-code 3 -P campath.py -- "(x,y,z)" ["(x,y,z)" ...]
Prints for every point its height in a 960x540 picture and its vertical speed (px per two frames).
A good move: speed rises once, falls once, ends near 0, never changes sign."""
import bpy, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as wv
a = sys.argv[sys.argv.index('--') + 1:]; pts = [Vector(eval(p)) for p in a]
sc = bpy.context.scene; cam = sc.camera; n = sc.frame_end
print('frames', n, 'fps', sc.render.fps)
for p in pts:
    ys = []
    for f in range(1, n + 1, 2):
        sc.frame_set(f); v = wv(sc, cam, p); ys.append((v.x * 960, (1 - v.y) * 540))
    d = [(b[0] - q[0], b[1] - q[1]) for q, b in zip(ys, ys[1:])]
    print('PT', tuple(round(q, 2) for q in p)); print('  y', ' '.join('%.0f' % q[1] for q in ys[::6])); print('  vy', ' '.join('%.1f' % q[1] for q in d[::4]))
