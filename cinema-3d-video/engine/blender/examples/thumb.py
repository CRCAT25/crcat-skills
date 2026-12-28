"""Thumbnail still: a finished set with con Vang in front and its own lens.
  blender -b out/ngo06.blend --python-exit-code 3 -P thumb.py -- out/t/ngo06.blend 4 key=value ...
keys: frame x y rot size cs(coat brightness) sit kids jaw lids neck nod tilt turn ears  ex ey ez lx ly lz lens f  key rim fill side sun  (rot 0 = the dog faces the lens that looks along +Y)"""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *

def top(o):
    while o.parent: o = o.parent
    return o


sc = bpy.context.scene; K = dict(q.split('=') for q in a[2:]); g_ = lambda k, d: float(K.get(k, d)); sc.frame_set(int(g_('frame', 99)))
at = (g_('x', -4.4), g_('y', -11.0)); hit, p, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((*at, 1.6)), Vector((0, 0, -1)))
print('SAVED ground', hit, tuple(round(v, 3) for v in p)); z = min(p.z, .12) if hit else 0
if g_('sit', 1):
    import dog as DG; exec(compile(open(__file__.rsplit('/', 1)[0] + '/ngoi.py').read(), 'ngoi.py', 'exec'), DG.__dict__); DG._down = DG._sit
rot, ears, cs = g_('rot', 22), g_('ears', .5), g_('cs', .62); col = lambda *c: tuple(tuple(v * cs for v in q) for q in c)
d, b = dog((*at, z), rot, 'Idle_2', start=int(g_('start', 5)), kids=int(g_('kids', 40)), jaw=g_('jaw', -20), lids=g_('lids', -.55), iris=g_('iris', 1), coat=col((.36, .245, .125), (.67, .485, .270)), belly=col((.53, .41, .275), (.81, .70, .53)), lie=bool(g_('sit', 1)),
           pose={'Neck1': (g_('neck', 0), 0, 0), 'Head': (g_('nod', 0), g_('tilt', 0), g_('turn', -rot)), 'Ear1.L': (0, -30 * ears, -10 * ears), 'Ear1.R': (0, 30 * ears, 10 * ears)})
r = top(d); r.scale = [q * g_('size', 1) for q in r.scale]
if not g_('sun', 0): no_sun(*[o for o in [r, *r.children_recursive] if o.type in ('MESH', 'CURVES', 'CURVE')])
E = Vector((g_('ex', -4.4), g_('ey', -12.4), g_('ez', .5))); h = Vector((*at, z + .62 * g_('size', 1))); f_ = E - h; f_.z = 0; f_.normalize(); s_ = Vector((-f_.y, f_.x, 0)) * g_('side', -1)      # f_ = towards the lens
lamp('AREA', tuple(h + f_ * .55 + s_ * 1.15 + Vector((0, 0, .85))), tuple(h), g_('key', 22), 4700, .5, .4, volume=0, spec=.45, name='DogKey')
lamp('AREA', tuple(h - f_ * 1.15 - s_ * .75 + Vector((0, 0, .9))), tuple(h), g_('rim', 60), 5200, .5, .4, volume=0, spec=.5, name='DogRim')
lamp('AREA', tuple(h + f_ * .95 - s_ * .5 + Vector((0, 0, .25))), tuple(h), g_('fill', 4), 5600, .6, .5, volume=0, spec=.1, name='DogFill')
lamp('AREA', tuple(E + Vector((0, 0, g_('cz', .12)))), tuple(h), g_('catch', 1.6), 5600, .22, .22, volume=0, spec=g_('cs2', 5), name='DogCatch')      # the light in the eyes
c, tg, fo = shot('static', g_('lens', 20), g_('f', 8), tuple(E), (g_('lx', -.3), g_('ly', 0), g_('lz', 4.0)), 0, focus=(at[0] + f_.x * .22, at[1] + f_.y * .22, z + .6))
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True); print('SAVED', OUT)
