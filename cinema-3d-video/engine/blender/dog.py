"""Con Vàng: a realistic yellow dog that acts. Model "Labrador Dog" by kenchoo (Sketchfab, CC BY 4.0: name the author in the video description).
from dog import dog;  d, body = dog((0, 0, 0), rot=30, clip='Idle', start=0)   -> armature, body (height at the back about 0.45 m)
Clips: Attack Death Eating Gallop Gallop_Jump Idle Idle_2 Idle_2_HeadLow Jump_ToIdle Walk. rot 0 faces -Y, 90 faces +X.
lie=True lies down like a sphinx, lie='L' or 'R' sleeps curled to that side (add lids=1). coat=((dark), (light)) linear colours: their mean tints the photographed coat; None = as photographed.
pose={bone: (x, y, z) degrees or a function of the seconds} bends bones on top. Neck1/Head: +x looks up, +y tilts the head, +z turns to its own left.
Tail1/Tail2: z wags. tail = degrees the tail is carried up. jaw = -20 mouth shut, -8 a happy open mouth with the tongue, +10 a bark (number or function of the seconds). lids = how far the eyes are open (-.8 wide, 0 sleepy).
Ears hang: Ear1.L (0, -42, -14) and Ear1.R (0, 42, 14) prick them up, (0, 0, 25) / (0, 0, -25) lay them back.
then=[(clip, second it starts, clip frame it starts from, speed, blend seconds)] plays further clips after the first. blink=(sec, ...) = when it blinks (None = by itself, () = never).
All motion is worked out here and written as one action: feet stay where the clip puts them, the legs follow by two-bone IK."""
import os
from cine import *
import numpy as np
ASSET = os.path.join(os.environ.get('MTN_PROJECTS', os.path.expanduser('~/ai-video-projects')), 'assets/dog/labrador')
BIG = 1.17                       # the model is lower at the back than the size=.17 the film scripts ask for
MEAN = (.377, .250, .113)        # mean linear colour of the coat texture
HAIRS = 300000                   # strands of the full coat
PUPILS = ((.30767, .24419), (.68115, .52388))      # their centres in the photo (UV)
_P = {}


def _load():
    """The rig, the body and the whiskers; loaded once, copied for every dog (the textures stay single)."""
    if not _P:
        with bpy.data.libraries.load(ASSET + '.blend', link=False) as (a, b): b.objects = ['LabRig', 'LabBody', 'LabHair', 'LabFur']
        z = np.load(ASSET + '.npz'); _P.update(o=b.objects, z={k: z[k] for k in z.files}); b.objects[3].data.materials.append(None)
    A, B, H, F = _P['o']; C = bpy.context.scene.collection.objects; arm = A.copy(); arm.name = 'DogRig'; C.link(arm); r = [arm]
    for o, n in ((B, 'DogBody'), (H, 'DogFace_Whisker')):
        q = o.copy(); q.data = o.data.copy(); q.name = n; C.link(q); q.parent = arm; r.append(q)
        for m in q.modifiers:
            if m.type == 'ARMATURE': m.object = arm
    q = F.copy(); q.name = 'DogFace_Fur'; C.link(q); q.parent = arm; q.visible_shadow = False; _pin(q, 'Skin', r[1]); return r + [q]


def _pin(fur, k, v):
    """Sets an input of the coat's nodes: Skin (object), Keep (number of strands), Thick (radius, model units)."""
    m = fur.modifiers['Follow']; i = next(s.identifier for s in m.node_group.interface.items_tree if s.name == k and s.in_out == 'INPUT'); getattr(m.properties.inputs, i).value = v


# quaternions as arrays (..., 4), w first
def _mul(a, b):
    a, b = np.broadcast_arrays(a, b); w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0)
    return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
_inv = lambda q: q * np.array([1, -1, -1, -1.0])
_unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def _rot(q, v): v = np.broadcast_to(v, q.shape[:-1] + (3,)); c = 2 * np.cross(q[..., 1:], v); return v + q[..., :1] * c + np.cross(q[..., 1:], c)
def _arc(a, b): a, b = _unit(a), _unit(b); return _unit(np.concatenate([1 + (a * b).sum(-1, keepdims=True), np.cross(a, b)], -1))
def _mix(a, b, w): return _unit(a + (np.where((a * b).sum(-1, keepdims=True) < 0, -b, b) - a) * w)
def _ax(k, deg): deg = np.radians(np.asarray(deg, float)) / 2; q = np.zeros(deg.shape + (4,)); q[..., 0] = np.cos(deg); q[..., 1 + k] = np.sin(deg); return q
_eul = lambda r: _mul(_ax(2, r[..., 2]), _mul(_ax(1, r[..., 1]), _ax(0, r[..., 0])))      # the same XYZ order as an object's rotation_euler


def _bend(a, l1, l2, c, back):
    """Two-bone chain from a to c bending towards the direction back; a glides after the foot when the leg is too short."""
    v = c - a; d = np.linalg.norm(v, axis=-1, keepdims=True); u = v / d; over = np.maximum(0, d - (l1 + l2) * .994); a = a + u * over; d = d - over
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = np.sqrt(np.maximum(0, l1 * l1 - k * k)); s = _unit(back - (back * u).sum(-1, keepdims=True) * u)
    return a, a + u * k + s * h


SKULL = ('Head', 'Neck3.001', 'Ear1.L', 'Ear1.R')


NAP = {'Back': (0, 0, 10), 'Torso': (0, 0, 18), 'Torso2': (0, 0, 18), 'Torso3': (0, 0, 16), 'Neck1': (-34, 0, 22), 'Neck2': (-16, 0, 20), 'Neck3': (4, 0, 10), 'Head': (22, 0, 10)}


def _solve(z, t, clip, start, speed, then, pose, lie, tail, jaw):
    """Every bone's turn D and head position p (dog's own upright space, model units) at the times t."""
    old = [str(n) for n in z['names']]; bn = [str(n) for n in z['bones']]; H = z['bhead'].astype(float); par = z['bpar']; ix = {n: i for i, n in enumerate(bn)}; F = len(t); one = np.array([1.0, 0, 0, 0])
    def at(c, p, hold):
        L, Q = z['L_' + c], z['P_' + c]; n = len(L) - 1; p = np.clip(p, 0, n) if hold else p % n; i = np.minimum(p.astype(int), n - 1); w = (p - i)[:, None, None]; return _mix(L[i], L[i + 1], w), Q[i] + (Q[i + 1] - Q[i]) * w
    L, M = at(clip, np.maximum(0, start + t * 24 * speed) if start >= 0 else 0 * t, False)
    for c2, t2, f0, v2, bl in then:
        l2, m2 = at(c2, np.maximum(0, f0 + (t - t2) * 24 * v2), True); w = np.clip((t - t2) / max(bl, 1e-3), 0, 1)[:, None, None]; w = w * w * (3 - 2 * w); L, M = _mix(L, l2, w), M + (m2 - M) * w
    M = M / BIG; D = np.zeros((len(bn), F, 4)); p = np.zeros((len(bn), F, 3)); Q = {}
    if lie in ('L', 'R'): g = 1 if lie == 'L' else -1; pose = {**{b: (x, y, c * g) for b, (x, y, c) in NAP.items()}, **(pose or {})}
    if lie in ('SL', 'SR'): g = 1 if lie == 'SL' else -1; pose = {**{b: (x, y, c * g) for b, (x, y, c) in FLOP.items()}, **(pose or {})}
    for b, r in (pose or {}).items():
        A = z['axes'][old.index(b)].astype(float); E = _eul(np.array([r(q) if callable(r) else r for q in t], float)); Q[b] = _mul(_mul(A, E), _inv(A))
    for b, a in (('Tail1', .40), ('Tail2', .20), ('Tail3', .20), ('Tail4', .35), ('Tail5', .45), ('Tail6', .40)): Q[b] = _mul(_ax(0, np.full(F, tail * a)), Q.get(b, one))
    Q['Neck3.002'] = _ax(0, np.array([jaw(q) if callable(jaw) else jaw for q in t], float))
    def fk(i, l=None):
        b, k = bn[i], par[i]; l = (L[:, old.index(b)] if b in old else np.broadcast_to(one, (F, 4))) if l is None else l
        if b in Q: l = _mul(l, Q[b])
        if b in SKULL:                                             # the rig hangs skull, muzzle and ears side by side on the neck: they turn as one head, only the jaw is free
            h = ix['Head']; f = _mul(D[k], _mul(L[:, old.index('Head')], Q.get('Head', one))); p[i] = p[k] + _rot(D[k], H[h] - H[k]) + _rot(f, H[i] - H[h]); D[i] = f if b == 'Head' else _mul(f, l)
        elif k < 0: D[i] = l; p[i] = H[i] + (M[:, old.index(b)] if b in old else 0)
        else: D[i] = _mul(D[k], l); p[i] = p[k] + _rot(D[k], H[i] - H[k])
    for i in range(len(bn)): fk(i)
    if lie in ('SL', 'SR'): _flop(ix, H, D, p, Q, 1 if lie == 'SR' else -1)
    elif lie: _down(ix, H, D, p, Q, nap={'L': -1, 'R': 1}.get(lie, 0))
    else:
        for s in ('.L', '.R'):
            a, b, c = ix['FrontUpperLeg' + s], ix['FrontLowerLeg' + s], ix['IKFrontLeg' + s]; q, k = _bend(p[a], np.linalg.norm(H[b] - H[a]), np.linalg.norm(H[c] - H[b]), p[c], _rot(D[ix['Torso3']], np.array([0, 1.0, .25])))
            D[a] = _mul(_arc(_rot(D[a], H[b] - H[a]), k - q), D[a]); D[b] = _mul(_arc(_rot(D[b], H[c] - H[b]), p[c] - k), D[b]); p[a], p[b] = q, k
            a, b, g, c = ix['BackLeg' + s], ix['BackUpperLeg' + s], ix['BackLowerLeg' + s], ix['IKBackLeg' + s]; hock = p[c] - _rot(D[g], H[c] - H[g]); q, k = _bend(p[a], np.linalg.norm(H[b] - H[a]), np.linalg.norm(H[g] - H[b]), hock, _rot(D[ix['Body']], np.array([0, -1.0, .1])))
            D[a] = _mul(_arc(_rot(D[a], H[b] - H[a]), k - q), D[a]); D[b] = _mul(_arc(_rot(D[b], H[g] - H[b]), hock - k), D[b]); p[a], p[b], p[g] = q, k, hock; j = ix['Shank' + s]; D[j] = D[b]; p[j] = k + _rot(D[b], H[j] - H[b])
    return bn, par, H, D, p


FLOP = {'Neck1': (-14, 0, 9), 'Neck2': (-12, 0, 10), 'Neck3': (-6, 0, 8), 'Head': (18, 0, 0)}
FLOP_LEGS = {'FU': ((14, .54), (44, .18), (8, 14)), 'FD': ((30, .27), (62, .27), (14, -8)),              # legs of a dog on its flank, U = upper, D = lower side: (degrees towards the nose, height of the bone's end over the floor), last pair = the paw's own angles
             'HU': ((44, .60), (-46, .27), (26, .10), (44, 8)), 'HD': ((58, .29), (-30, .27), (30, .27), (46, -8))}


def _flop(ix, H, D, p, Q, g, h=.56, roll=80.0):
    """Asleep on one flank (g = 1: the right one is on the floor): every joint of the loose legs gets its own height over the floor, tail along the floor."""
    F = D.shape[1]; n = lambda a, b: np.linalg.norm(H[ix[b]] - H[ix[a]]); aim = lambda a, b, q: _arc(np.broadcast_to(H[ix[b]] - H[ix[a]], (F, 3)), q)
    S, C, c = math.sin(math.radians(roll)), math.cos(math.radians(roll)), np.array([0, -.2, 1.72]); over = lambda q: g * (q[:, 0] - c[0]) * S + (q[:, 2] - c[2]) * C + h
    def go(A, l, fwd, z):
        """End point of a bone of length l that starts at A, points fwd degrees from 'down the leg' towards the nose and ends z over the floor."""
        a = math.radians(fwd); R0 = math.hypot(S, C * math.cos(a)); b = np.arcsin(np.clip((over(A) - z) / (l * R0), -.95, .95)) - math.atan2(C * math.cos(a), S)
        return A + l * np.stack([-g * np.sin(b), -math.sin(a) * np.cos(b), -math.cos(a) * np.cos(b)], 1)
    paw = lambda fwd, low: _mul(_ax(1, np.full(F, g * float(low))), _ax(0, np.full(F, 80.0 - fwd)))
    for s in ('.L', '.R'):
        u = (s == '.L') == (g > 0); a, b, w, f = ('FrontUpperLeg' + s, 'FrontLowerLeg' + s, 'IKFrontLeg' + s, 'FF' + s)
        A = p[ix[a]] + (np.array([-g * .05, 0, 0]) if u else 0); f1, f2, f3 = FLOP_LEGS['FU' if u else 'FD']
        E = go(A, n(a, b), *f1); W = go(E, n(b, w), *f2); p[ix[a]] = A; D[ix[a]] = aim(a, b, E - A); D[ix[b]] = aim(b, w, W - E); D[ix[w]] = D[ix[f]] = paw(*f3); p[ix[b]], p[ix[w]] = E, W; p[ix[f]] = W + _rot(D[ix[f]], H[ix[f]] - H[ix[w]])
        a, b, k, c0, w, f = ('BackLeg' + s, 'BackUpperLeg' + s, 'Shank' + s, 'BackLowerLeg' + s, 'IKBackLeg' + s, 'FFB' + s); A = p[ix[a]]
        f1, f2, f3, f4 = FLOP_LEGS['HU' if u else 'HD']
        K = go(A, n(a, k), *f1); G = go(K, n(k, c0), *f2); W = go(G, n(c0, w), *f3); T = aim(a, k, K - A); D[ix[a]] = _mix(D[ix[a]], T, .75); D[ix[b]] = T; p[ix[b]] = A + _rot(T, H[ix[b]] - H[ix[a]])
        D[ix[k]] = aim(k, c0, G - K); D[ix[c0]] = aim(c0, w, W - G); D[ix[w]] = D[ix[f]] = paw(*f4); p[ix[k]], p[ix[c0]], p[ix[w]] = K, G, W; p[ix[f]] = W + _rot(D[ix[f]], H[ix[f]] - H[ix[w]])
    k = ix['Body']
    for b, x, y in zip(('Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6'), (-6, -4, -2, 0, 4, 6), (20, 18, 2, -14, -14, -9)):
        i = ix[b]; D[i] = _mul(D[k], _mul(_ax(2, np.full(F, g * float(y))), _ax(0, np.full(F, float(x))))); p[i] = p[k] + _rot(D[k], H[i] - H[k]); k = i
    R = _ax(1, np.full(F, -g * roll))
    for i in range(len(D)): D[i] = _mul(R, D[i]); p[i] = _rot(R, p[i] - c) + np.array([0, -.2, h])


def _down(ix, H, D, p, Q, drop=.93, pitch=-4.0, nap=0):
    """Lying like a sphinx: chest on the floor, forearms flat ahead, thighs folded beside the belly, heels on the floor, tail resting."""
    F = D.shape[1]; R = _ax(0, np.full(F, pitch)); c = np.array([0, -.6, 0.0]); one = np.array([1.0, 0, 0, 0])
    for i in range(len(D)): D[i] = _mul(R, D[i]); p[i] = _rot(R, p[i] - c) + c - np.array([0, 0, drop])
    def reach(a, l, z, dx):
        """The point at height z, dx to the side, l away from a, towards the front (l < 0: towards the back)."""
        v = np.zeros((F, 3)); v[:, 0] = dx; v[:, 2] = z - a[:, 2]; v[:, 1] = -np.sign(l) * np.sqrt(np.maximum(0, l * l - dx * dx - v[:, 2] ** 2)); return a + v
    n = lambda a, b: np.linalg.norm(H[ix[b]] - H[ix[a]]); aim = lambda a, b, q: _arc(np.broadcast_to(H[ix[b]] - H[ix[a]], (F, 3)), q)
    for s, o in (('.L', 1), ('.R', -1)):
        a, b, w, f = ('FrontUpperLeg' + s, 'FrontLowerLeg' + s, 'IKFrontLeg' + s, 'FF' + s); A = p[ix[a]]; E = reach(A, -n(a, b), .15, o * .05); W = reach(E, n(b, w), .215, o * (.02 if o > 0 else -.13))
        D[ix[a]] = aim(a, b, E - A); D[ix[b]] = aim(b, w, W - E); D[ix[w]] = D[ix[f]] = _ax(2, np.full(F, o * -5.0 if o > 0 else 6.0)); p[ix[b]], p[ix[w]] = E, W; p[ix[f]] = W + _rot(D[ix[f]], H[ix[f]] - H[ix[w]])
        a, b, k, g, w, f = ('BackLeg' + s, 'BackUpperLeg' + s, 'Shank' + s, 'BackLowerLeg' + s, 'IKBackLeg' + s, 'FFB' + s); A = p[ix[a]]; K = reach(A, n(a, k), .54, o * .10); G = reach(K, -n(k, g), .08, o * .02); W = reach(G, n(g, w), .19, o * .05)
        T = aim(a, k, K - A); D[ix[a]] = _mix(D[ix[a]], T, .75); D[ix[b]] = T; p[ix[b]] = A + _rot(T, H[ix[b]] - H[ix[a]]); D[ix[k]] = aim(k, g, G - K); D[ix[g]] = aim(g, w, W - G); D[ix[w]] = D[ix[f]] = _ax(2, np.full(F, o * 8.0)); p[ix[k]], p[ix[g]], p[ix[w]] = K, G, W; p[ix[f]] = W + _rot(D[ix[f]], H[ix[f]] - H[ix[w]])
    k = ix['Body']
    for b, x, y in zip(('Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6'), (-22, -9, 1, 3, 3, 2) if nap else (-2, 2, 4, 8, 10, 6), [nap * q for q in (14, 20, 24, 24, 22, 20)] if nap else (6, 8, 10, 12, 12, 12)):
        i = ix[b]; D[i] = _mul(D[k], _mul(_mul(_ax(2, np.full(F, float(y))), _ax(0, np.full(F, float(x)))), one)); p[i] = p[k] + _rot(D[k], H[i] - H[k]); k = i


def _write(arm, z, bn, par, H, D, p, f0):
    act = bpy.data.actions.new('DogAct'); ad = arm.animation_data_create(); ad.action = act; slot = act.slots.new('OBJECT', arm.name); ad.action_slot = slot; cb = act.layers.new('L').strips.new(type='KEYFRAME').channelbag(slot, ensure=True); F = D.shape[1]; fr = np.arange(F) + f0
    def curve(path, i, v):
        c = cb.fcurves.new(path, index=i)
        if np.ptp(v) < 1e-7: c.keyframe_points.add(1); c.keyframe_points[0].co = (f0, float(v[0])); return
        c.keyframe_points.add(F); c.keyframe_points.foreach_set('co', np.stack([fr, v], -1).ravel()); c.keyframe_points.foreach_set('interpolation', [1] * F); c.update()
    one = np.zeros((F, 4)); one[:, 0] = 1
    for i, b in enumerate(bn):
        R = z['brest'][i].astype(float); k = par[i]; Dk = D[k] if k >= 0 else one; B = _mul(Dk, R); q = _mul(_inv(B), _mul(D[i], R)); q *= np.cumprod(np.r_[1, np.where((q[1:] * q[:-1]).sum(-1) < 0, -1, 1)])[:, None]
        l = _rot(_inv(B), p[i] - (p[k] + _rot(Dk, H[i] - H[k]) if k >= 0 else np.broadcast_to(H[i], (F, 3)))); arm.pose.bones[b].rotation_mode = 'QUATERNION'
        if np.abs(q[:, 1:]).max() > 1e-6:
            for j in range(4): curve(f'pose.bones["{b}"].rotation_quaternion', j, q[:, j])
        if np.abs(l).max() > 1e-6:
            for j in range(3): curve(f'pose.bones["{b}"].location', j, l[:, j])


def _tint(N, L, src, g):
    """The tint g on the tan parts of the picture only: nose, lips, tongue, teeth, eyes and claws keep their colour (a dark coat darkens them a little)."""
    s = N.new('ShaderNodeSeparateColor'); L.new(src, s.inputs[0])
    def m(op, a, b, clamp=False):
        x = N.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
        for q, v in zip(x.inputs, (a, b)): L.new(v, q) if hasattr(v, 'links') else setattr(q, 'default_value', v)
        return x.outputs[0]
    k = m('MULTIPLY', m('SUBTRACT', m('DIVIDE', m('SUBTRACT', s.outputs[1], s.outputs[2]), m('MAXIMUM', s.outputs[0], .001)), .12), 6.25, True); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.clamp_result = False; L.new(k, mx.inputs[0]); o = min(1, sum(g) / 3)
    mx.inputs[6].default_value = (o, o, o, 1); mx.inputs[7].default_value = (*g, 1); u = N.new('ShaderNodeMix'); u.data_type = 'RGBA'; u.blend_type = 'MULTIPLY'; u.inputs[0].default_value = 1; u.clamp_result = False; L.new(src, u.inputs[6]); L.new(mx.outputs[2], u.inputs[7]); return u.outputs[2]


def _fur(img, g):
    """Hair: the colour of the skin picture under each root, darker at the root, lit with the normal of the skin so that thousands of strands shade as one coat."""
    m = bpy.data.materials.new('DogFur'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'uvc'; t = N.new('ShaderNodeTexImage'); t.image = img; L.new(a.outputs['Vector'], t.inputs[0]); hi = N.new('ShaderNodeHairInfo')
    r1, r2, mu = N.new('ShaderNodeMapRange'), N.new('ShaderNodeMapRange'), N.new('ShaderNodeMath'); L.new(hi.outputs['Intercept'], r1.inputs[0]); r1.inputs[3].default_value = .58; r1.inputs[4].default_value = 1.04; L.new(hi.outputs['Random'], r2.inputs[0]); r2.inputs[3].default_value = .80; r2.inputs[4].default_value = 1.18; mu.operation = 'MULTIPLY'; L.new(r1.outputs[0], mu.inputs[0]); L.new(r2.outputs[0], mu.inputs[1])
    s = N.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; L.new(_tint(N, L, t.outputs[0], g), s.inputs[0]); L.new(mu.outputs[0], s.inputs['Scale']); L.new(s.outputs[0], b.inputs['Base Color'])
    n = N.new('ShaderNodeAttribute'); n.attribute_name = 'skin_w'; ge = N.new('ShaderNodeNewGeometry'); x = N.new('ShaderNodeMix'); x.data_type = 'VECTOR'; x.inputs[0].default_value = .80
    L.new(ge.outputs['Normal'], x.inputs[4]); L.new(n.outputs['Vector'], x.inputs[5]); nz = N.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; L.new(x.outputs[1], nz.inputs[0]); L.new(nz.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .58; b.inputs['Specular IOR Level'].default_value = .16
    tr = N.new('ShaderNodeBsdfTranslucent'); L.new(s.outputs[0], tr.inputs[0]); L.new(nz.outputs[0], tr.inputs[1]); sh = N.new('ShaderNodeMixShader'); sh.inputs[0].default_value = .12; L.new(b.outputs[0], sh.inputs[1]); L.new(tr.outputs[0], sh.inputs[2]); L.new(sh.outputs[0], out.inputs[0]); return m


def _skins(body, hair, fur, coat, bump, seed):
    """The photographed coat (tinted), its hair, and wet eyes: the faces that the key 'eye turn' moves."""
    m = body.data.materials[0].copy(); m.name = 'DogCoat'; N = m.node_tree.nodes; L = m.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    for n in ('Metallic',):
        for l in list(b.inputs[n].links): L.remove(l)
        b.inputs[n].default_value = 0
    src = b.inputs['Base Color'].links[0].from_socket; g = [(a + c) / 2 / k for a, c, k in zip(coat[0], coat[1], MEAN)] if coat else (1, 1, 1); L.new(_tint(N, L, src, g), b.inputs['Base Color'])
    b.inputs['Sheen Weight'].default_value = .12; b.inputs['Sheen Roughness'].default_value = .4
    x = N.new('ShaderNodeSeparateXYZ'); L.new(N.new('ShaderNodeNewGeometry').outputs['Normal'], x.inputs[0]); r = N.new('ShaderNodeMapRange'); L.new(x.outputs[2], r.inputs[0]); L.new(r.outputs[0], b.inputs['Specular IOR Level'])      # no gloss on what looks at the floor: the wet lips shone like a silver thread
    for i, v in ((1, -.55), (2, 0), (3, .03), (4, .30)): r.inputs[i].default_value = v
    for n in N:
        if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = bump
    e = body.data.materials[0].copy(); e.name = 'DogEye'; N = e.node_tree.nodes; L = e.node_tree.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    for n in ('Metallic', 'Roughness', 'Normal'):
        for l in list(b.inputs[n].links): L.remove(l)
    src = b.inputs['Base Color'].links[0].from_socket; w = N.new('ShaderNodeVectorMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = (1.75, .95, .42); L.new(src, w.inputs[0])
    uv = N.new('ShaderNodeUVMap'); far = []                                                      # the pupil: wide and black (the photo's own is grey, with a baked highlight)
    for c in PUPILS: d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = (*c, 0); L.new(uv.outputs[0], d.inputs[0]); far.append(d)
    r = N.new('ShaderNodeMath'); r.operation = 'MINIMUM'; L.new(far[0].outputs['Value'], r.inputs[0]); L.new(far[1].outputs['Value'], r.inputs[1])
    q = N.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs[1].default_value = .0074; q.inputs[2].default_value = .0092; q.inputs[3].default_value = .10; q.inputs[4].default_value = 1; L.new(r.outputs[0], q.inputs[0])
    k = N.new('ShaderNodeVectorMath'); k.operation = 'SCALE'; L.new(w.outputs[0], k.inputs[0]); L.new(q.outputs[0], k.inputs['Scale']); L.new(k.outputs[0], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = .5; b.inputs['Coat Weight'].default_value = .42; b.inputs['Coat Roughness'].default_value = .015; b.inputs['Specular IOR Level'].default_value = 0
    M = body.data.materials; M.clear(); M.append(m); M.append(e); K = body.data.shape_keys.key_blocks; n = len(body.data.vertices); a, c = np.empty(n * 3), np.empty(n * 3); K['Basis'].data.foreach_get('co', a); K['eye turn'].data.foreach_get('co', c)
    mv = np.abs((c - a).reshape(-1, 3)).max(1) > 1e-6; body.data.polygons.foreach_set('material_index', [int(all(mv[i] for i in p.vertices)) for p in body.data.polygons]); body.data.update()
    hair.data.materials.clear(); hair.data.materials.append(bpy.data.materials.get('DogWhisk') or plain('DogWhisk', (.10, .075, .05), .45))
    s = fur.material_slots[0]; s.link = 'OBJECT'; s.material = _fur(next(n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('Image_0')), g); return m


def _alive(body, t, f0, blink, breath, seed, lids):
    """Breathing and blinking, on the model's own shape keys."""
    K = body.data.shape_keys; rnd = random.Random(seed * 77 + 5); act = bpy.data.actions.new('DogLife'); ad = K.animation_data_create(); ad.action = act; slot = act.slots.new('KEY', K.name); ad.action_slot = slot; cb = act.layers.new('L').strips.new(type='KEYFRAME').channelbag(slot, ensure=True)
    if blink is None:
        blink, q = [], rnd.uniform(.6, 2.6)
        while q < t[-1]: blink.append(q); q += rnd.uniform(1.8, 4.6)
    v = np.zeros(len(t)); K.key_blocks['eye blink'].slider_min = -1
    for q in blink: v = np.maximum(v, np.clip(np.minimum((t - q) / .07, (q + .22 - t) / .11), 0, 1))
    rate, dep = (breath if isinstance(breath, tuple) else (.38, breath)); w = dep * (.5 - .5 * np.cos(2 * np.pi * (rate * t + rnd.random())))
    for n, a in (('eye blink', lids + (1 - lids) * v * v * (3 - 2 * v)), ('breath', w)):
        c = cb.fcurves.new(f'key_blocks["{n}"].value'); c.keyframe_points.add(len(t)); c.keyframe_points.foreach_set('co', np.stack([np.arange(len(t)) + f0, a], -1).ravel()); c.keyframe_points.foreach_set('interpolation', [1] * len(t)); c.update()


def _weld(body, h):
    """Closes the texture seams of the skin (double points), so that it can be smoothed without tearing; the hair keeps its roots."""
    import bmesh
    me = body.data; n = len(me.vertices); K = me.shape_keys.key_blocks
    def get(b): a = np.empty(n * 3, np.float32); b.data.foreach_get('co', a); return a.reshape(-1, 3)
    co = get(K['Basis']); still = np.ones(n, bool)
    for b in K:
        if b.name not in ('Basis', 'breath'): still &= np.abs(get(b) - co).max(1) < 1e-6
    bm = bmesh.new(); bm.from_mesh(me); old = bm.verts.layers.int.new('old'); bm.verts.ensure_lookup_table(); to = np.arange(n)
    for v in bm.verts: v[old] = v.index
    r = bmesh.ops.find_doubles(bm, verts=[v for v in bm.verts if still[v.index]], dist=2e-5)['targetmap']
    for a, b in r.items(): to[a.index] = b.index
    bmesh.ops.weld_verts(bm, targetmap=r); bm.verts.index_update(); new = np.zeros(n, np.int32)
    for v in bm.verts: new[v[old]] = v.index
    bm.to_mesh(me); bm.free(); me.update()
    for i in range(3): d = h['i%d' % i].data; a = np.empty(len(d), np.int32); d.foreach_get('value', a); d.foreach_set('value', new[to[a]].astype(np.int32))
    return len(me.vertices)


def _groom(body, fur, trim, iron):
    """trim = hair fades out this close to the eyes (model units); iron = frames at which folds of the neck and chest are looked for: the skin is smoothed there and its hair shortened."""
    me = body.data; n = len(me.vertices); K = me.shape_keys.key_blocks; fur.data = fur.data.copy(); h = fur.data.attributes; m = len(fur.data.curves)
    def get(col, attr, k, dt=np.float32): a = np.empty(len(col) * k, dt); col.foreach_get(attr, a); return a.reshape(-1, k) if k > 1 else a
    if iron: n = _weld(body, h)
    co = get(K['Basis'].data, 'co', 3); V = np.stack([get(h['i%d' % i].data, 'value', 1, np.int32) for i in range(3)], 1); w = get(h['bw'].data, 'vector', 3); s = np.ones(m)
    if trim:
        ey = co[np.abs(get(K['eye turn'].data, 'co', 3) - co).max(1) > 1e-6]; P = (co[V] * w[..., None]).sum(1); k = np.flatnonzero(((P > ey.min(0) - trim) & (P < ey.max(0) + trim)).all(1)); d = np.concatenate([np.linalg.norm(P[q][:, None] - ey[None], axis=-1).min(1) for q in np.array_split(k, len(k) // 500 + 1)]); s[k] *= np.clip((d - .35 * trim) / (.65 * trim), 0, 1)
    if iron:
        sc = bpy.context.scene; f0 = sc.frame_current; ed = get(me.edges, 'vertices', 2, np.int32); no = get(me.vertices, 'normal', 3); dot = lambda x: (x[ed[:, 0]] * x[ed[:, 1]]).sum(1); c = np.zeros(n); rest = dot(no); own = np.zeros(n); ok = {g.index for g in body.vertex_groups if g.name.startswith(('Neck', 'Torso'))}
        for v in me.vertices: own[v.index] = sum(g.weight for g in v.groups if g.group in ok)
        for f in iron:
            sc.frame_set(f); e = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); b = np.clip((rest - dot(get(q.vertices, 'normal', 3)) - .15) / .35, 0, 1); e.to_mesh_clear()
            for j in (0, 1): np.maximum.at(c, ed[:, j], b)
        sc.frame_set(f0); c *= np.clip(own * 2.5, 0, 1)
        for i in range(7):
            x = c.copy(); k = np.ones(n)
            for j in (0, 1): (np.maximum if i < 3 else np.add).at(x, ed[:, j], c[ed[:, 1 - j]]); np.add.at(k, ed[:, j], 1)
            c = x if i < 3 else x / k
        g = body.vertex_groups.new(name='Iron'); [g.add([int(i)], float(c[i]), 'REPLACE') for i in np.flatnonzero(c > .01)]; md = body.modifiers.new('Iron', 'SMOOTH'); md.factor = .5; md.iterations = 14; md.vertex_group = 'Iron'; s *= 1 - .65 * (c[V] * w).sum(1)
    for a, kind in (('loc', 'vector'), ('radius', 'value')): x = get(h[a].data, kind, 3 if kind == 'vector' else 1); y = np.repeat(s if a == 'loc' else (s > .08) * s ** .3, 4); h[a].data.foreach_set(kind, (x * (y[:, None] if x.ndim > 1 else y)).astype(np.float32).ravel())


def dog(loc=(0, 0, 0), rot=0.0, clip='Idle', start=0, speed=1.0, size=.17, hair=1.0, pose=None, coat=None, belly=None, fps=None, seed=1, eyes=None, lie=False, lean=None, fluff=None, kids=None, shine=None, smooth=True, then=(), blink=None, tail=16, jaw=-20, breath=.4, bump=.55, lids=-.45, iris=1.0, trim=0, iron=()):
    """kids = 12,500 strands each (24 = the full coat, 6 for a dog in the background). hair, belly, eyes, lean, fluff, shine, smooth: only the old dog used them; accepted so that older scene scripts still run.
    iris = brightness of the eye's colour; trim, iron: see _groom."""
    arm, body, wh, fur = _load(); k = min(HAIRS, int((kids or 24) * 12500)); _pin(fur, 'Keep', k); _pin(fur, 'Thick', .0011 * (HAIRS / k) ** .5); z = _P['z']; sc = bpy.context.scene; fps = fps or sc.render.fps; f0 = 0; t = (np.arange(sc.frame_end + 2) - 1) / fps
    root = bpy.data.objects.new('Dog', None); sc.collection.objects.link(root); arm.parent = root; root.location = loc; root.rotation_euler = (0, 0, math.radians(rot)); root.scale = (size * BIG,) * 3
    bn, par, H, D, p = _solve(z, t, clip, start, speed, then, pose, lie, tail, jaw); _write(arm, z, bn, par, H, D, p, f0); _skins(body, wh, fur, coat, bump, seed); _alive(body, t, f0, blink, breath, seed, lids)
    if iris != 1: k = next(q for q in body.data.materials[1].node_tree.nodes if q.type == 'VECT_MATH' and q.operation == 'MULTIPLY'); k.inputs[1].default_value = [c * iris for c in k.inputs[1].default_value]; next(q for q in body.data.materials[1].node_tree.nodes if q.type == 'MAP_RANGE').inputs[3].default_value = .03 / iris
    if trim or iron: _groom(body, fur, trim, iron)
    px = body.copy(); px.name = 'DogShadow'; sc.collection.objects.link(px); px.visible_camera = px.visible_diffuse = px.visible_glossy = px.visible_transmission = False; dm = px.modifiers.new('Thin', 'DISPLACE'); dm.mid_level = 0; dm.strength = -.0055 / (size * BIG); dm.vertex_group = 'Thin'; body.visible_shadow = False
    n = bpy.data.objects.new('DogFace_Nose', None); n.empty_display_size = .1; sc.collection.objects.link(n); n.parent = arm; n.parent_type = 'BONE'; n.parent_bone = 'Head'; hb = arm.data.bones['Head']; n.location = (hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted() @ Vector((0, -2.55, 2.36))
    return arm, body
