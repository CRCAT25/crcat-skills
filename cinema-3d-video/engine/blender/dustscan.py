"""Dust that floats close past the lens reads as white balls. New blends are cleaned by cine.done(); this does it for a blend that exists.
blender -b shot.blend --python-exit-code 3 -P dustscan.py            only looks
blender -b shot.blend --python-exit-code 3 -P dustscan.py -- --fix   takes the wide motes away and saves"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cine
fix = '--fix' in sys.argv
n = sum(len(k.objects) for k in bpy.data.collections if k.name.startswith('Motes'))
r = cine.clear_lens(count=not fix)
print('DUST', os.path.basename(bpy.data.filepath)[:-6], n, 'over', len(r), 'big', [q for q in r if q[0] > 5][:5])
if fix and r: bpy.ops.wm.save_mainfile(compress=True); print('FIXED')
