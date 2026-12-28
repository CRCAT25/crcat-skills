# Peeling wall of the Pripyat dormitory: 4 x 3 m, 1 mm a pixel, repeats along x. Oil paint to 1.5 m, whitewash above, old plaster below both.
import sys, site
sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image
OUT = sys.argv[1]; W, H = 4096, 3072; PW, PH = 4.0, 3.0
def vn(X, Y, seed, f0=1, o=4, gain=.5):
    g = np.random.default_rng(seed); z = 0.; a = 1.; s = 0.
    for i in range(o):
        f = f0 * 2 ** i; n = int(PW * f); tb = g.random((257, n)).astype('f'); U, V = X * f, Y * f; I, J = np.floor(U).astype('i4'), np.floor(V).astype('i4'); u, v = U - I, V - J; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); i0, i1, j0, j1 = I % n, (I + 1) % n, J % 257, (J + 1) % 257
        z = z + a * ((tb[j0, i0] * (1 - u) + tb[j0, i1] * u) * (1 - v) + (tb[j1, i0] * (1 - u) + tb[j1, i1] * u) * v); s += a; a *= gain
    return z / s
def voro(X, Y, c, seed):
    g = np.random.default_rng(seed); n = int(PW * c); jx, jy, val = (g.random((257, n)).astype('f') for _ in range(3)); U, V = X * c, Y * c; I, J = np.floor(U).astype('i4'), np.floor(V).astype('i4')
    f1 = np.full(U.shape, 9., 'f'); f2 = f1.copy(); idv = np.zeros_like(f1); tx, ty = idv.copy(), idv.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            ii, jj = (I + a) % n, (J + b) % 257; dx, dy = U - (I + a + jx[jj, ii]), V - (J + b + jy[jj, ii]); d = dx * dx + dy * dy; q = d < f1
            f2 = np.where(q, f1, np.minimum(f2, d)); idv = np.where(q, val[jj, ii], idv); tx = np.where(q, dx, tx); ty = np.where(q, dy, ty); f1 = np.where(q, d, f1)
    return np.sqrt(f2) - np.sqrt(f1), idv, tx, ty
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
M = np.zeros((H, W), 'f'); T_ = M.copy(); C = M.copy(); Z = M.copy(); UP = np.zeros((H, W), bool)
for r in range(0, H, 256):
    y = (H - 1 - np.arange(r, min(r + 256, H))) * PH / H; X, Y = np.meshgrid((np.arange(W) * PW / W).astype('f'), y.astype('f')); wx, wy = .060 * (vn(X, Y, 1, 5, 5, .62) - .5) + .010 * (vn(X, Y, 21, 44, 3) - .5), .060 * (vn(X, Y, 2, 5, 5, .62) - .5) + .010 * (vn(X, Y, 22, 44, 3) - .5); up = Y > 1.5; low = vn(X, Y, 3, 1, 5, .55)
    e1, i1, tx1, ty1 = voro(X + wx, Y + wy, 13, 4); e2, i2, tx2, ty2 = voro(X + wx, Y + wy, 24, 5)
    q1 = low + .16 * (i1 - .5) + .10 * ss(Y, .25, 0) + .05 * ss(Y, 1.2, 1.5); q2 = low + .20 * (i2 - .5) + .09 * ss(Y, 2.5, 3.0)
    near1, near2 = ss(q1, .50, .615), ss(q2, .48, .60); k1, k2 = ss(q1 + .22 * (i2 - .5), .43, .60), ss(q2 + .22 * (i1 - .5), .42, .59)      # cracks open only where the paint is about to go
    m1 = ss(.615 - q1, 0, .012) * (1 - k1 * (1 - ss(e1, .004, .012 + .030 * k1))); m2 = ss(.600 - q2, 0, .012) * (1 - k2 * (1 - ss(e2, .003, .010 + .022 * k2)))      # plates curl most beside the bare patches
    M[r:r + 256] = np.where(up, m2, m1); T_[r:r + 256] = np.where(up, (tx2 + .4 * ty2) * (.03 + .60 * near2) * (.4 + i2), (tx1 + .4 * ty1) * (.03 + .85 * near1) * (.4 + i1)); C[r:r + 256] = np.where(up, (1 - ss(e2, .002, .012)) * (.12 + .88 * k2), (1 - ss(e1, .003, .016)) * (.12 + .88 * k1)); Z[r:r + 256] = low; UP[r:r + 256] = up
sh = np.zeros_like(M)
for k in range(1, 15): sh = np.maximum(sh, np.roll(M, (k // 3, k), (0, 1)) * (1 - k / 16) * .9)
sh = sh * (1 - M); hi = np.clip(M - np.roll(M, 3, 1), 0, 1) + .5 * np.clip(M - np.roll(M, 3, 0), 0, 1); im = np.zeros((H, W, 3), 'uint8'); al = np.zeros((H, W), 'f')
for r in range(0, H, 256):
    s = slice(r, r + 256); y = (H - 1 - np.arange(r, min(r + 256, H))) * PH / H; X, Y = np.meshgrid((np.arange(W) * PW / W).astype('f'), y.astype('f')); m, t, c, up, lo = M[s][..., None], T_[s][..., None], C[s][..., None], UP[s][..., None], Z[s][..., None]
    n1, n2, n3 = vn(X, Y, 11, 3, 5)[..., None], vn(X, Y, 12, 40, 4, .7)[..., None], vn(X, Y * .12, 13, 9, 4, .6)[..., None]; Y = Y[..., None]
    pl = np.array([.545, .485, .40]) * (.72 + .56 * n1) * (.80 + .40 * n2); pl = pl * (1 - .25 * ss(n1, .55, .75) * np.array([.4, .7, 1.]))
    oil = np.array([.300, .470, .465]) * (.86 + .28 * n1) * (.95 + .10 * n2); oil = np.where(np.abs(Y - 1.482) < .016 + .002 * n2, np.array([.16, .25, .30]) * (.8 + .4 * n1), oil); lime = np.array([.800, .775, .690]) * (.86 + .26 * n1) * (.94 + .12 * n2)
    p = np.where(up, lime, oil); p = p * (1 + .55 * np.clip(t, -.7, .7)) + .20 * hi[s][..., None] * np.where(up, .6, 1.); a = pl * (1 - .62 * sh[s][..., None]) * (1 - m) + p * m
    a = a * (1 - .42 * c * m); run = ss(n3, .60, .78) * ss(Y, .2, 2.6); a = a * (1 - .42 * run * np.array([.45, .60, .85])); mo = ss(n1 + .5 * ss(Y, .55, 0) + .25 * ss(Y, 2.6, 3.), .80, 1.02) * (.4 + .6 * ss(n2, .35, .6)); a = a * (1 - .72 * mo * np.array([.80, .70, .86])); dirt = ss(Y, .5, 0) * .35; a = a * (1 - dirt * np.array([.8, .85, .9]))
    im[s] = (np.clip(a, 0, 1) * 255).astype('uint8'); al[s] = M[s]
wall = Image.fromarray(im); wall.save(OUT + '/tuong86.png')
half = wall.resize((2048, 1536), Image.LANCZOS); mu = Image.open(OUT + '/tranh_tuong.png').resize((1434, 717), Image.LANCZOS); keep = Image.fromarray((al * 255).astype('uint8')).resize((2048, 1536), Image.LANCZOS); x0, y0 = 300, 36
A = np.asarray(mu.split()[3], 'f') / 255 * np.asarray(keep.crop((x0, y0, x0 + 1434, y0 + 717)), 'f') / 255 * .92; half.paste(mu.convert('RGB'), (x0, y0), Image.fromarray((A * 255).astype('uint8'))); half.save(OUT + '/tuong_tranh.png')
