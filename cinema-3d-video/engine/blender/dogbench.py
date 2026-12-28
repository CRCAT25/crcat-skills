"""The dog alone on a grey card: judge a coat, a pose or a new dog.py before a scene costs you minutes.
   b.sh build dogbench.py out/dog_<view>.blend 3     view = facea faceb facec | bodya bodyb bodyc | liep lies
   b.sh still out/dog_<view>.blend 60 4              ~8 s, 2-4 GB; not beside a 1080p render
env DOG=<other dog.py>  POSE="{'Head': (12, 0, 0)}"  LEAN=1.7  KIDS=30"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sets import *
import importlib.util as iu
E_ = os.environ; sp_ = iu.spec_from_file_location('dogtest', E_.get('DOG') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dog.py')); DD = iu.module_from_spec(sp_); sp_.loader.exec_module(DD); print('DOGFILE', DD.__file__)
V_ = SHOT.split('_')[-1]; W_, K_ = V_[:-1], V_[-1]; LIE = W_ == 'lie'; PZ = eval(E_.get('POSE', '{}'))
start(16); light('day', GREY, rot=20, leak=True, air=False, elev=30, azim=-30, sun=0 if LIE else .4, sky=.3, fill=.3, exposure=.5)
box('San', (30, 30, .1), (0, 0, -.05), plain('Gr', (.20, .17, .14), .8)); wl = plain('Wl', (.32, .30, .24), .9)
box('Tuong', (.1, 30, 8), (6, 0, 4), wl) if LIE else box('Tuong', (30, .1, 8), (0, 9 if W_ == 'body' else 2.2, 4), wl)
kw = dict(coat=((.36, .245, .125), (.67, .485, .270)), belly=((.53, .41, .275), (.81, .70, .53)), blink=(.5,), kids=int(E_.get('KIDS', 30)), lean=float(E_.get('LEAN', 1.7)), pose=PZ); kw.update(eval(E_.get('EXTRA', '{}'))); CL = kw.pop('clip', 'Idle'); ST_ = kw.pop('start', 10)
if LIE:
    a, b = DD.dog((-.25, .52, 0), 90, 'Idle_2', start=12, lie=kw.pop('lie', True), **kw)
    lamp('AREA', (-.9, -2.4, 1.5), (-.1, .5, .2), 60, 4300, .7, .9, volume=0); lamp('AREA', (1.9, 1.6, 2.4), (0, .5, .2), 14, 6500, 1.0, 1.0, volume=0)
    if K_ == 'q': lamp('AREA', (.4, -2.2, 1.6), (-.2, .5, .2), 60, 5200, 1.2, 1.2, volume=0); shot('static', 50, 8, (.25, -1.75, .50), (-.22, .52, .20), seconds=SEC, focus=(-.2, .42, .2))
    elif K_ == 'p': shot('static', 62, 5.6, (1.62, .50, 1.13), (.14, .47, .18), seconds=SEC, focus=(.10, .52, .33))
    else: shot('static', 34, 5.6, (-1.55, .16, .52), (.9, .62, .52), seconds=SEC, focus=(.05, .52, .33))
else:
    a, b = DD.dog((0, 0, 0), 0, CL, start=ST_, **kw)
    lamp('AREA', (-1.3, -1.5, 1.5), (0, -.3, .35), 34, 5600, .9, 1.2, volume=0); lamp('AREA', (1.6, -.9, .9), (0, -.2, .35), 8, 4200, .7, .7, volume=0); lamp('AREA', (.6, 1.4, 1.3), (0, -.1, .35), 22, 6500, .5, .5, volume=0)
    if W_ == 'body':
        L_ = Vector((0, .02, .30)); v_ = {'a': (1.15, -1.75, .22), 'b': (2.15, -.05, .12), 'c': (.95, 1.85, .30)}[K_]; shot('static', 62, 8, tuple(L_ + Vector(v_)), tuple(L_), seconds=SEC, focus=(0, 0, .35))
    else:
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n_ = next(o for o in bpy.data.objects if o.name.startswith('DogFace_Nose')).evaluated_get(dg)
        L_ = (n_.matrix_world.translation if n_.type == 'EMPTY' else sum((n_.matrix_world @ v.co for v in n_.data.vertices), Vector()) / len(n_.data.vertices)) + Vector((0, .055, .03)); v_ = {'a': (.42, -.95, .10), 'b': (-.05, -1.0, .06), 'c': (.95, -.55, .10)}[K_]
        shot('static', 85, 5.6, tuple(L_ + Vector(v_)), tuple(L_), seconds=SEC, focus=tuple(L_ + Vector((0, -.01, 0))))
done(OUT, 1536, 768)
