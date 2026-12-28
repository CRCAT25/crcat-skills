#!/usr/bin/env python3
"""Maps of Hà Nội for the scene c_song, from one clear Landsat 8/9 view served by NASA GIBS (HLS L30, public domain).
  python3 -I tools/hanoi.py view.png phim3d/tex        view = lon 105.74-105.94, lat 20.94-21.14, square
Writes hn_col.jpg (land colour with the water painted out) and hn_mask.png: R = Red River and Đuống, G = lakes, B = built-up ground."""
import sys, site; sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1:3]; im = Image.open(src).convert('RGB'); N = im.size[0]; A = np.asarray(im, 'f') / 255; S = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2)), 'f') / 255; k = N / 1400
def grow(seeds, tol, box, ref=None, it=2600, test=None):
    m = np.zeros((N, N), bool); c = np.mean([S[int(y * k), int(x * k)] for x, y in (ref or seeds)], 0); ok = np.sqrt(((S - c) ** 2).sum(-1)) < tol; x0, y0, x1, y1 = [int(v * k) for v in box]; z = np.zeros_like(m); z[y0:y1, x0:x1] = True; ok = (ok if test is None else test) & z
    for x, y in seeds: m[int(y * k) - 2:int(y * k) + 3, int(x * k) - 2:int(x * k) + 3] = True
    for i in range(it):
        n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; n &= ok | m
        if (n == m).all(): break
        m = n
    return m
F = lambda m, n, mx: np.asarray(Image.fromarray((m * 255).astype('u1')).filter(ImageFilter.MaxFilter(n) if mx else ImageFilter.MinFilter(n))) > 127
o = 250; rb, rg, lu = S[..., 0] - S[..., 2], S[..., 0] - S[..., 1], S.mean(-1)                   # silt brown: far more yellow than the roofs, less red, evenly bright
silt = (rb > .112) & (rb < .20) & (rg > -.012) & (rg < .044) & (lu > .44) & (lu < .62)
riv = grow([(42, 280), (168, 301), (420, 294), (616, 336), (728, 420), (812, 546), (847, 700), (896, 840), (966, 924), (1176, 1078), (1036, 1344), (868, 511), (980, 469), (1120, 420), (1302, 483), (1372, 658)], 0, (0, 150, 1400, 1400), test=silt)
riv = F(F(riv, 3, False), 3, True); riv = F(F(riv, 9, True), 9, False)
tay = grow([(o + 280, o + 280), (o + 300, o + 360), (o + 380, o + 390), (o + 360, o + 330), (o + 295, o + 235)], .15, (o + 225, o + 195, o + 428, o + 440)); tay = F(F(tay, 7, True), 7, False)
yy, xx = np.mgrid[0:N, 0:N] / k; ell = lambda cx, cy, a, b, r=0: ((((xx - o - cx) * np.cos(r) + (yy - o - cy) * np.sin(r)) / a) ** 2 + ((-(xx - o - cx) * np.sin(r) + (yy - o - cy) * np.cos(r)) / b) ** 2) < 1
lake = tay | ell(441, 402, 13, 15, .3) | ell(537, 528, 9.5, 21, -.06) | (grow([(o + 478, o + 640), (o + 485, o + 615)], .11, (o + 455, o + 590, o + 506, o + 672))) | ell(565, 692, 12, 9)
lake &= ~riv; blur = lambda m, r: np.asarray(Image.fromarray((m * 255).astype('u1')).filter(ImageFilter.GaussianBlur(r)))
w = F(riv | lake, 5, True); land = A.copy(); f = (~w).astype('f')                         # paint the water out so no dark rim shows at the shore
for r in (6, 14, 40, 120):
    b = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(r)), 'f') / 255
    wt = b(f); av = np.stack([b(land[..., i] * f) for i in range(3)], -1) / np.maximum(wt, 1e-3)[..., None]; q = (f < .5) & (wt > .06); land[q] = av[q]; f[q] = 1
lo = b(land) if False else np.asarray(Image.fromarray((np.clip(land, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(30)), 'f') / 255
hot = np.clip((land.max(-1) - .60) / .14, 0, 1); hot = np.asarray(Image.fromarray((hot * 255).astype('u1')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)), 'f')[..., None] / 255; land = land * (1 - hot) + lo * .96 * hot     # clouds and white roofs melt away
L = land.mean(-1); grn = land[..., 1] - land[..., 0]; city = np.clip((.022 - grn) / .05 + .5, 0, 1) * (L > .16); city = blur(city > .5, 3.0) / 255.
Image.fromarray((np.clip(land, 0, 1) * 255).astype('u1')).save(out + '/hn_col.jpg', quality=93); Image.fromarray(np.stack([blur(riv, 1.5), blur(lake, 1.3), (city * 255).astype('u1')], -1)).save(out + '/hn_mask.png'); print('river', riv.mean().round(4), 'lakes', lake.mean().round(4), 'city', city.mean().round(3))
