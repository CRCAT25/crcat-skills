"""Ground of de04 in plain numpy, shared by the simulation (tools/flood.py) and the Blender scene: a street with kerbs, house fronts, the dyke with a breach, the river bed."""
import random
import numpy as np


def ss(x, a, b): q = np.clip((np.asarray(x, 'f') - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)


WIDTHS = (4.0, 4.0, 4.0, 5.2, 3.6); FRONT = 4.5; RIVER = 4.9; END = .8
TREES = [(-3.72, -9.5, .17), (3.70, -20.5, .20), (-3.75, -33.0, .16)]; POLES = [(3.85, -5.2), (3.85, -33.5)]


def lots(seed=4):
    """[(side, y centre, width, setback, kind)] on both sides, with a lane between two houses now and then."""
    r = random.Random(seed); L = []
    for s in (-1, 1):
        y = END
        while y > -62:
            k = r.choice([q for q in range(5) if not L or q != L[-1][4]]); w = WIDTHS[k]; L.append((s, y - w / 2, w, r.uniform(0, .35), k)); y -= w + .02
            if r.random() < .16: y -= 1.3
    return L


def wob(y, k): return sum(a * np.sin(np.asarray(y, 'f') * f + p + k * 1.7) for f, p, a in ((.21, .3, .8), (.57, 1.9, .40), (1.37, 4.1, .22), (3.1, .7, .10)))


def breach(x, y):
    """1 where the dyke is gone, 0 where it stands."""
    x, y = np.asarray(x, 'f'), np.asarray(y, 'f'); hw = 9.6 + np.where(x < 0, wob(y, 1), wob(y, 5)) + .8 * ss(y, 24, 40) - 1.2 * ss(y, 12, 6); return ss(np.abs(x), hw, hw - 2.0)


def bed(x, y, walls=False):
    x, y = np.asarray(x, 'f'), np.asarray(y, 'f'); a = np.abs(x)
    d = np.interp(y, (4.5, 6.2, 20.0, 21.0, 26.5, 27.5, 37.5, 60), (0, .35, 5.7, 5.85, 5.85, 5.7, 1.5, 1.5)); lump = sum(q * np.sin((x * np.cos(a_) + y * np.sin(a_)) * f + p + .8 * np.sin(y * f * .37 + x * .21 + a_ * 5)) for f, a_, p, q in ((.62, .5, .4, .16), (.83, 1.9, 2.2, .15), (1.17, 3.7, 1.1, .12), (1.9, 5.2, 4.0, .08), (2.7, 1.1, 5.5, .06), (3.9, 2.6, .3, .04)))
    c = np.interp(y, (4.0, 8, 13, 18, 24, 36, 60), (0, -.35, -.6, -.2, .7, 1.4, 1.5)) + lump * ss(y, 5, 9); b = breach(x, y); z = d * (1 - b) + c * b
    st = -.05 * np.minimum(a / 3.3, 1) ** 2 + .13 * ss(a, 3.30, 3.36); z = np.where(y < 4.5, st * ss(y, 2.6, .8), z)
    if walls:
        for s, yc, w, back, k in lots(): z = np.where((x * s > FRONT + back) & (x * s < FRONT + back + 8) & (np.abs(y - yc) < w / 2 + .02), 9.0, z)
        for tx, ty, r in TREES + [(px, py, .16) for px, py in POLES]: z = np.where((x - tx) ** 2 + (y - ty) ** 2 < max(r, .15) ** 2, 9.0, z)
    return z
