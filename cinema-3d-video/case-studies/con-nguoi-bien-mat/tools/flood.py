"""Water runs over any ground: shallow-water equations in numpy (HLL fluxes, hydrostatic reconstruction, MUSCL + Heun), then a surface mesh, a foam film, drops and floating things for Blender.
python3 tools/flood.py [--look]     writes blender/cache/de04_{water.npy, drops.npz, float.json} + de04_foam/0001.jpg ... ; --look = a contact sheet seen from above"""
import json, os, sys, time
import numpy as np
from PIL import Image
E = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, E + '/blender')
import bed04 as B
G = 9.81; DX = .16; X0, X1, Y0, Y1 = -24.0, 24.0, -50.0, 56.0; PRE, LEN, FPS = 2.05, 4.30, 60; MAN = .032
x = np.arange(X0 + DX / 2, X1, DX, 'f'); y = np.arange(Y0 + DX / 2, Y1, DX, 'f'); X, Y = np.meshgrid(x, y); Z = B.bed(X, Y, True).astype('f')
h = np.where(Y > 21.0 + .5 * np.sin(X * 1.3), np.maximum(0, B.RIVER - Z), 0).astype('f'); u = np.zeros_like(h); v = np.zeros_like(h)


def half(q):
    d = np.diff(q, axis=1); a, b = d[:, 1:], d[:, :-1]; s = np.zeros_like(q); s[:, 1:-1] = np.where(a * b > 0, np.where(np.abs(a) < np.abs(b), a, b), 0) * .5; return s


def sweep(h, u, v, z):
    """Change of (h, h u, h v) per second from the fluxes along axis 1."""
    n = h + z; sh, sn, su, sv = half(h), half(n), half(u), half(v); hL, hR = (h + sh)[:, :-1], (h - sh)[:, 1:]; zL, zR = (n + sn)[:, :-1] - hL, (n - sn)[:, 1:] - hR; uL, uR, vL, vR = (u + su)[:, :-1], (u - su)[:, 1:], (v + sv)[:, :-1], (v - sv)[:, 1:]
    zs = np.maximum(zL, zR); a, b = np.maximum(0, hL + zL - zs), np.maximum(0, hR + zR - zs); ca, cb = np.sqrt(G * a), np.sqrt(G * b); s0 = np.minimum(0, np.minimum(uL - ca, uR - cb)); s1 = np.maximum(0, np.maximum(uL + ca, uR + cb)); w = 1 / (s1 - s0 + 1e-6)
    qa, qb = a * uL, b * uR; F = (s1 * qa - s0 * qb + s0 * s1 * (b - a)) * w; M = (s1 * (qa * uL + .5 * G * a * a) - s0 * (qb * uR + .5 * G * b * b) + s0 * s1 * (qb - qa)) * w; V = np.where(F > 0, vL, vR) * F
    ML, MR = M + .5 * G * (hL * hL - a * a), M + .5 * G * (hR * hR - b * b); dh, dm, dv = np.zeros_like(h), np.zeros_like(h), np.zeros_like(h)
    dh[:, 1:-1] = (F[:, :-1] - F[:, 1:]) / DX; dv[:, 1:-1] = (V[:, :-1] - V[:, 1:]) / DX; dm[:, 1:-1] = (MR[:, :-1] - ML[:, 1:]) / DX - .5 * G * (hL[:, 1:] + hR[:, :-1]) * (zL[:, 1:] - zR[:, :-1]) / DX; return dh, dm, dv


def rate(h, u, v):
    a, m, n = sweep(h, u, v, Z); c, p, q = sweep(h.T, v.T, u.T, Z.T); return a + c.T, m + q.T, n + p.T


def clean(h, hu, hv, dt):
    h = np.maximum(h, 0); k = h > .004; hh = np.where(k, h, 1); u, v = np.where(k, hu / hh, 0), np.where(k, hv / hh, 0); s = np.hypot(u, v); f = 1 / (1 + dt * G * MAN ** 2 * s / np.maximum(hh, .02) ** 1.333); lim = np.minimum(1, 14 / (s + 1e-6)); return h, u * f * lim, v * f * lim


def edges(h, u, v):
    for q in (h, u, v): q[0] = q[1]; q[:, 0] = q[:, 1]; q[:, -1] = q[:, -2]
    h[-8:] = np.maximum(0, B.RIVER - Z[-8:]); u[-8:] = 0; v[-8:] = 0


def field(n, beta, seed):
    r = np.random.default_rng(seed); f = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n))); f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * f ** -beta * (f > 1.5 / n)).real; return (a / a.std()).astype('f')


def take(A, i, j):
    """A at the broken row i, column j; wraps round."""
    a, b = np.floor(i), np.floor(j); p, q = (i - a).astype('f'), (j - b).astype('f'); a, b = a.astype(int), b.astype(int); n, m = A.shape; a0, a1, b0, b1 = a % n, (a + 1) % n, b % m, (b + 1) % m; return (A[a0, b0] * (1 - q) + A[a0, b1] * q) * (1 - p) + (A[a1, b0] * (1 - q) + A[a1, b1] * q) * p


def cubic(A, i, j):
    """Sharper than take(): foam keeps its streaks while it travels. Clamped to its neighbours, so no rings."""
    a, b = np.floor(i), np.floor(j); p, q = (i - a).astype('f'), (j - b).astype('f'); a, b = a.astype(int), b.astype(int); n, m = A.shape; w = lambda t: (-.5 * t + t * t - .5 * t ** 3, 1 - 2.5 * t * t + 1.5 * t ** 3, .5 * t + 2 * t * t - 1.5 * t ** 3, -.5 * t * t + .5 * t ** 3)
    I = [np.clip(a + k, 0, n - 1) for k in (-1, 0, 1, 2)]; J = [np.clip(b + k, 0, m - 1) for k in (-1, 0, 1, 2)]; P, Q = w(p), w(q); s = sum(P[r] * sum(Q[c] * A[I[r], J[c]] for c in range(4)) for r in range(4)); near = [A[I[r], J[c]] for r in (1, 2) for c in (1, 2)]; return np.clip(s, np.minimum.reduce(near), np.maximum.reduce(near))


OUT = E + '/blender/cache'; os.makedirs(OUT + '/de04_foam', exist_ok=True); N = int(LEN * FPS) + 1
cx = slice(int((-13 - X0) / DX), int((13 - X0) / DX) + 1); cy = slice(int((-48 - Y0) / DX), int((44 - Y0) / DX) + 1); xs, ys = x[cx], y[cy]; XS, YS = np.meshgrid(xs, ys); ZS = B.bed(XS, YS, True).astype('f'); SH = XS.shape; water = np.zeros((N,) + SH, 'f')
fx = np.arange(xs[0] - DX / 2 + .04, xs[-1] + DX / 2, .08, 'f'); fy = np.arange(ys[0] - DX / 2 + .04, ys[-1] + DX / 2, .08, 'f'); FX, FY = np.meshgrid(fx, fy); foam = np.zeros(FX.shape, 'f'); fine, big = field(1024, .55, 2), field(1024, 1.1, 3); waves = field(1024, 1.5, 5)
on = lambda A: take(A[cy, cx], np.clip((FY - ys[0]) / DX, 0, SH[0] - 1.001), np.clip((FX - xs[0]) / DX, 0, SH[1] - 1.001))
rng = np.random.default_rng(11); wetat = np.where(h > .02, -99., 99.).astype('f'); D = []; fronts = []; PH = 1.1; off = [np.zeros((2,) + X.shape, 'f') for _ in (0, 1)]; bits = []; tracks = []; looks = []
t = 0.0; frame = -int(PRE * FPS); clock = time.time()
wallnear = np.zeros_like(Z, bool)
for a_, b_ in ((0, 1), (0, -1), (1, 0), (-1, 0)): wallnear |= (np.roll(Z, (a_, b_), (0, 1)) > 8) & (Z < 8)
while frame < N:
    goal = PRE + frame / FPS
    while t < goal - 1e-6:
        s = float((np.hypot(u, v) + np.sqrt(G * h)).max()); dt = min(.44 * DX / max(s, 1), goal - t); a, m, n = rate(h, u, v); h1, u1, v1 = clean(h + dt * a, h * u + dt * m, h * v + dt * n, dt); edges(h1, u1, v1); a, m, n = rate(h1, u1, v1); u0, v0 = u, v
        h, u, v = clean(.5 * (h + h1 + dt * a), .5 * (h * u + h1 * u1 + dt * m), .5 * (h * v + h1 * v1 + dt * n), .5 * dt); edges(h, u, v); t += dt
    wet = h > .02; new = wet & (wetat > 90); wetat[new] = t; sp = np.hypot(u, v); age = np.where(wet, t - wetat, 0); dt = 1 / FPS
    # foam: born where the front rolls, where the stream is braked, along walls; it rides with the water
    div = np.zeros_like(h); div[1:-1, 1:-1] = (u[1:-1, 2:] - u[1:-1, :-2] + v[2:, 1:-1] - v[:-2, 1:-1]) / (2 * DX); src = 9.0 * (age < .30) * (sp > 1.5) + 2.6 * np.clip(-div / 2.5 - .25, 0, 2) + 2.2 * wallnear * np.clip(sp / 4, 0, 1.4) + .55 * np.clip(sp / 7 - .45, 0, 1) + 1.6 * np.clip(sp / np.sqrt(G * h + .05) - 1.7, 0, 1) * (h < .5); src = np.where(wet, src, 0).astype('f')
    U_, V_, H_, S_ = on(u), on(v), on(h), on(src); g = take(fine, FY / .08 * .9 + t * 21, FX / .08 * .9) + .8 * take(big, FY / .08 * .8 - t * 9, FX / .08 * .8); foam = cubic(foam, (FY - V_ * dt - fy[0]) / .08, (FX - U_ * dt - fx[0]) / .08); foam = np.clip(foam * np.exp(-dt / 1.25) + dt * S_ * 2.6 * np.clip(g * .7 + .1, 0, 2.2), 0, 1.35) * (H_ > .01)
    for i in (0, 1):
        ph = (t / PH + i * .5) % 1
        if ph < dt / PH: off[i][:] = 0
        off[i][0] += u * dt; off[i][1] += v * dt
    if frame >= 0:
        W_ = [1 - abs(2 * ((t / PH + i * .5) % 1) - 1) for i in (0, 1)]; w_ = 0
        for i in (0, 1): px, py = X - off[i][0], Y - off[i][1]; w_ = w_ + W_[i] * (.62 * take(waves, py / .058 + 311 * i, px / .058) + .38 * take(waves, py / .023 + 77, px / .023 + 211 * i))
        amp = (.030 + .024 * np.clip(sp, 0, 9)) * B.ss(h, .03, .7) * (1 - .8 * B.ss(Y, 26, 36)); roll = np.exp(-age / .35) * (sp > 1) * B.ss(h, .02, .16); lvl = Z + h + w_ / np.sqrt(sum(q * q for q in W_)) * amp + roll * (.10 + .10 * np.abs(w_)); lvl = np.where(wet, lvl, -99.)
        k = B.ss(Y, 38, 43); k = np.maximum(k, B.ss(np.abs(X), 10.5, 12.6) * B.ss(Y, 26, 28)); lvl = np.where(wet, lvl * (1 - k) + (B.RIVER + .02 * w_) * k, lvl); far = lvl.copy()
        for _ in range(3):
            for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(far, d, ax); far = np.where(far < -50, r, far)
        water[frame] = np.where(wet, lvl, np.minimum(Z - .08, np.where(far > -50, far, 99)))[cy, cx]; Image.fromarray((np.clip(foam, 0, 1)[::-1] * 255).astype('u1')).save(OUT + '/de04_foam/%04d.jpg' % (frame + 1), quality=92)
        c = wet[:, 130:170].any(1); fronts.append(float(y[np.argmax(c)]))
        if '--look' in sys.argv and frame % 30 == 0: looks.append((frame / FPS, h.copy(), foam.copy(), sp.copy()))
    # drops: from the rolling front, from walls that are hit, from the torn water in the breach
    front = np.argwhere((age < .22) & wet & (sp > 2.2) & (np.abs(X) < 13)); wallh = np.argwhere(wallnear & wet & (sp > 1.2) & (h > .15) & (np.abs(X) < 13)); torn = np.argwhere(wet & (div < -2.2) & (h > .3) & (Y < 25) & (np.abs(X) < 11))
    for c, n, up, side in ((front, 26, (.4, 2.6), .7), (wallh, 14, (1.0, 4.6), .9), (torn, 12, (.5, 3.0), .8)):
        if len(c):
            for i, j in c[rng.integers(0, len(c), n)]: r = float(np.exp(rng.normal(-4.35, .55))); vz = rng.uniform(*up) * (.5 + .5 * min(1.6, sp[i, j] / 5)); D.append((t - PRE, x[j] + rng.uniform(-.08, .08), y[i] + rng.uniform(-.08, .08), Z[i, j] + h[i, j] * rng.uniform(.6, 1.0), u[i, j] * rng.uniform(.8, 1.2) + rng.normal(0, side), v[i, j] * rng.uniform(.8, 1.2) + rng.normal(0, side), vz, min(r, .045)))
    # things that float: they join the head of the wave and drift with it
    if frame >= -40 and len(bits) < 46 and len(front) and rng.random() < .30: i, j = front[rng.integers(0, len(front))]; bits.append(dict(p=[float(x[j]), float(y[i])], a=float(rng.uniform(0, 360)), w=float(rng.normal(0, 60)), at=frame)); tracks.append([])
    for b, tr in zip(bits, tracks):
        i, j = int((b['p'][1] - Y0) / DX), int((b['p'][0] - X0) / DX); i, j = min(max(i, 1), len(y) - 2), min(max(j, 1), len(x) - 2); q = [b['p'][0] + float(u[i, j]) * .93 * dt, b['p'][1] + float(v[i, j]) * .93 * dt]; a_, b_ = int((q[1] - Y0) / DX), int((q[0] - X0) / DX)
        if 0 < a_ < len(y) - 1 and 0 < b_ < len(x) - 1 and Z[a_, b_] < 8 and Z[i, b_] < 8: b['p'] = q
        elif 0 < a_ < len(y) - 1 and Z[a_, j] < 8: b['p'][1] = q[1]
        b['a'] += b['w'] * dt; L_ = Z + h; w5 = slice(max(i - 2, 0), i + 3), slice(max(j - 2, 0), j + 3); lev = L_[w5][Z[w5] < 8]; z_ = float(lev.mean()) if len(lev) else 0; gx, gy = float((L_[i, j + 1] - L_[i, j - 1]) / (2 * DX)), float((L_[i + 1, j] - L_[i - 1, j]) / (2 * DX)); tr.append([round(q_, 4) for q_ in (b['p'][0], b['p'][1], z_, b['a'], float(np.clip(gx, -.6, .6)), float(np.clip(gy, -.6, .6)), float(sp[i, j]))])
    frame += 1
    if frame % 60 == 0: print('t %.2f  %.0f s  h %.2f  v %.1f  front %.1f' % (t, time.time() - clock, h[(Z < 3) & (Y < 4)].max(), sp.max(), fronts[-1] if fronts else 99), flush=True)
np.save(OUT + '/de04_water.npy', water); np.savez(OUT + '/de04_drops.npz', d=np.array(D, 'f')); json.dump(dict(x=[float(q) for q in xs], y=[float(q) for q in ys], front=fronts, bits=[dict(at=b['at'], track=q) for b, q in zip(bits, tracks)]), open(OUT + '/de04_float.json', 'w')); print('drops', len(D), 'bits', len(bits), water.shape, 'z', water.min(), water.max())
if looks:
    T_ = []
    for s, a, f, q in looks[:9]:
        im = np.stack([.18 + .5 * np.clip(q[cy, cx] / 9, 0, 1), .15 + .16 * np.clip(a[cy, cx], 0, 4), .10 + .2 * np.clip(a[cy, cx], 0, 4)], -1); im[a[cy, cx] < .02] = (.05, .16, .05); im[ZS > 8] = (.4, .4, .4); im = np.asarray(Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).resize((326, 1150))).astype('f') / 255; k = np.clip(f, 0, 1)[:1150, :326, None]; k = np.pad(k, ((0, 1150 - k.shape[0]), (0, 326 - k.shape[1]), (0, 0))); T_.append((im * (1 - k) + k)[::-1])
    Image.fromarray((np.concatenate(T_, 1) * 255).astype('u1')).save(sys.argv[sys.argv.index('--look') + 1])
