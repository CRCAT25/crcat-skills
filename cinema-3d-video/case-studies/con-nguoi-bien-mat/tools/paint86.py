# Pictures for the Pripyat dormitory: wall calendar of 1986, letter cubes, striped mattress, children's mural
import sys, os, math, calendar, random, site
sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OUT = sys.argv[1]; F = '/System/Library/Fonts/Supplemental/'
def font(names, s):
    for n in names:
        try: return ImageFont.truetype(F + n, s)
        except OSError: pass
    raise SystemExit('no font ' + str(names))
def noise(w, h, cells, seed, o=5):
    g = np.random.default_rng(seed); z = np.zeros((h, w), 'f'); a = 1.
    for i in range(o):
        c = cells * 2 ** i; m = Image.fromarray((g.random((max(2, int(c * h / w) + 2), c + 2)) * 255).astype('uint8')).resize((w, h), Image.BICUBIC); z += a * np.asarray(m, 'f') / 255; a *= .55
    return (z - z.min()) / (z.max() - z.min())
def age(im, seed, yellow=.55, stain=.6):
    """Forty wet winters: yellowed, washed out, brown tide marks, foxing, mould from below."""
    w, h = im.size; a = np.asarray(im.convert('RGB'), 'f') / 255; n1, n2, n3 = noise(w, h, 3, seed), noise(w, h, 9, seed + 1), noise(w, h, 60, seed + 2, 3)
    a = a * .80 + .13; a = a * (1 - yellow * np.array([.02, .10, .30]) * (.6 + .8 * n1[..., None])); ed = np.abs(n1 - .52); ring = np.exp(-(ed / .010) ** 2) * (n2 > .35); wet = np.clip((n1 - .52) / .05, 0, 1)
    a = a * (1 - stain * .28 * wet[..., None] * np.array([.35, .62, 1.])); a = a * (1 - stain * .50 * ring[..., None] * np.array([.5, .75, 1.]))
    yy = np.linspace(0, 1, h)[:, None]; mo = np.clip((yy + .55 * n2 - 1.12) / .22, 0, 1); a = a * (1 - mo[..., None] * np.array([.72, .66, .74])); fo = (n3 > .80) * np.clip((n2 - .45) * 4, 0, 1); a = a * (1 - .35 * fo[..., None] * np.array([.4, .7, 1.]))
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))

# calendar 1400 x 2000
W, H = 1400, 2000; im = Image.new('RGB', (W, H), (236, 228, 206)); d = ImageDraw.Draw(im); red, ink, cream = (186, 30, 24), (38, 36, 40), (240, 231, 208)
d.rectangle((0, 0, W, 640), fill=red)
cx, cy = W / 2, 640
for i in range(-9, 10, 2):
    a0, a1 = math.radians(-90 + (i - .5) * 9.2), math.radians(-90 + (i + .5) * 9.2); d.polygon([(cx, cy), (cx + 1500 * math.cos(a0), cy + 1500 * math.sin(a0)), (cx + 1500 * math.cos(a1), cy + 1500 * math.sin(a1))], fill=(206, 52, 34))
d.rectangle((0, 640, W, H), fill=(236, 228, 206))
f = font(['Arial Black.ttf', 'Arial Bold.ttf'], 470); t = '1986'; b = d.textbbox((0, 0), t, font=f); s = (W - 120) / (b[2] - b[0]); f = font(['Arial Black.ttf', 'Arial Bold.ttf'], int(470 * s)); b = d.textbbox((0, 0), t, font=f)
d.text(((W - b[2] + b[0]) / 2 - b[0], 330 - (b[3] - b[1]) / 2 - b[1]), t, font=f, fill=cream)
MO = 'ЯНВАРЬ ФЕВРАЛЬ МАРТ АПРЕЛЬ МАЙ ИЮНЬ ИЮЛЬ АВГУСТ СЕНТЯБРЬ ОКТЯБРЬ НОЯБРЬ ДЕКАБРЬ'.split(); fm, fd = font(['Arial Bold.ttf'], 40), font(['Arial Narrow Bold.ttf', 'Arial Bold.ttf'], 35); R = random.Random(4); pen = Image.new('L', (W, H), 0); pd = ImageDraw.Draw(pen)
for m in range(12):
    x0, y0 = 60 + (m % 3) * 440, 690 + (m // 3) * 322; d.text((x0 + 200, y0), MO[m], font=fm, fill=red, anchor='ma'); d.line((x0, y0 + 50, x0 + 400, y0 + 50), fill=red, width=3)
    for r, wk in enumerate(calendar.Calendar(0).monthdayscalendar(1986, m + 1)):
        for c, day in enumerate(wk):
            if not day: continue
            x, y = x0 + 30 + c * 56, y0 + 62 + r * 40; d.text((x, y), str(day), font=fd, fill=red if c > 4 else ink, anchor='ma')
            if (m, day) < (3, 27):
                j = lambda: R.uniform(-4, 4); q = R.randint(120, 215); pd.line((x - 20 + j(), y + 32 + j(), x + 20 + j(), y + 2 + j()), fill=q, width=5)
                if m == 3: pd.line((x - 20 + j(), y + 2 + j(), x + 20 + j(), y + 32 + j()), fill=q, width=5)
pen = pen.filter(ImageFilter.GaussianBlur(.8)); im = Image.composite(Image.new('RGB', (W, H), (40, 62, 150)), im, pen)
im = age(im, 5)
# fold marks
a = np.asarray(im, 'f'); yy, xx = np.mgrid[0:H, 0:W]
for u, p in ((yy, H * .5), (xx, W * .5), (yy, H * .25), (yy, H * .75)): k = np.exp(-((u - p - 6 * (noise(W, H, 6, 40, 2) - .5)) / 3.2) ** 2); a = a * (1 - .0 * k[..., None]) + 34 * k[..., None]
Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(OUT + '/lich1986.png')

# letter cubes: 3 x 2 faces, 512 px each
C = Image.new('RGB', (1536, 1024)); d = ImageDraw.Draw(C); f = font(['Arial Black.ttf', 'Arial Bold.ttf'], 330)
for i, (ch, bg, fg) in enumerate(zip('АБВМИР', ((196, 52, 36), (40, 92, 150), (222, 170, 40), (58, 128, 70), (224, 214, 190), (200, 92, 36)), ((240, 230, 205), (240, 230, 205), (170, 34, 26), (240, 230, 205), (30, 70, 140), (240, 230, 205)))):
    x, y = i % 3 * 512, i // 3 * 512; d.rectangle((x, y, x + 512, y + 512), fill=(196, 168, 120)); d.rectangle((x + 26, y + 26, x + 486, y + 486), fill=bg); d.text((x + 256, y + 262), ch, font=f, fill=fg, anchor='mm')
age(C, 9, .3, .4).save(OUT + '/khoi_chu.png')

# mattress ticking: grey-blue and rust stripes, big brown rot stains
M = Image.new('RGB', (1024, 2048), (202, 194, 176)); d = ImageDraw.Draw(M)
for x in range(0, 1024, 64): d.rectangle((x, 0, x + 13, 2048), fill=(84, 100, 128)); d.rectangle((x + 24, 0, x + 27, 2048), fill=(84, 100, 128)); d.rectangle((x + 44, 0, x + 47, 2048), fill=(150, 78, 62))
M = age(M, 12, .7, 1.); a = np.asarray(M, 'f') / 255; k = np.clip((noise(1024, 2048, 3, 77) - .50) / .16, 0, 1)[..., None]; k2 = np.clip((noise(1024, 2048, 6, 78) - .60) / .1, 0, 1)[..., None]; a = a * (1 - k * np.array([.36, .50, .66])) * (1 - .55 * k2 * np.array([.8, .8, .9])); Image.fromarray((a * 255).astype('uint8')).save(OUT + '/nem_soc.png')

# mural on the end wall: sun, clouds, hills, birch and a rainbow, painted by a kindergarten teacher; alpha = where paint still holds
W, H = 2400, 1200; im = Image.new('RGB', (W, H), (150, 190, 200)); d = ImageDraw.Draw(im); d.ellipse((-300, 780, 1500, 2100), fill=(112, 150, 84)); d.ellipse((900, 860, 3000, 2300), fill=(92, 134, 78))
for i, c in enumerate(((196, 70, 56), (222, 140, 60), (226, 196, 84), (110, 160, 96), (80, 130, 176))): r = 900 - i * 46; d.ellipse((1500 - r, 1000 - r, 1500 + r, 1000 + r), outline=c, width=46)
d.ellipse((900, 860, 3000, 2300), fill=(92, 134, 78)); d.rectangle((0, 1130, W, H), fill=(92, 134, 78)); d.ellipse((-300, 780, 1500, 2100), fill=(112, 150, 84))
sx, sy = 520, 380
for i in range(16): a0 = i * math.tau / 16; d.polygon([(sx + 215 * math.cos(a0 - .12), sy + 215 * math.sin(a0 - .12)), (sx + 330 * math.cos(a0), sy + 330 * math.sin(a0)), (sx + 215 * math.cos(a0 + .12), sy + 215 * math.sin(a0 + .12))], fill=(226, 160, 50))
d.ellipse((sx - 190, sy - 190, sx + 190, sy + 190), fill=(232, 186, 66)); [d.ellipse((sx + q - 22, sy - 58, sx + q + 22, sy - 4), fill=(70, 50, 40)) for q in (-70, 70)]; d.arc((sx - 100, sy - 70, sx + 100, sy + 100), 25, 155, fill=(170, 60, 44), width=16)
for x, y in ((1050, 170), (1960, 240), (2250, 120)): [d.ellipse((x + a_ - r, y + b_ - r, x + a_ + r, y + b_ + r), fill=(224, 226, 218)) for a_, b_, r in ((-80, 14, 50), (0, -16, 74), (84, 10, 54))]
rr = random.Random(3)
for i in range(34):
    x, y = rr.uniform(40, 2350), rr.uniform(1010, 1160); c = rr.choice(((206, 70, 60), (232, 200, 90), (230, 226, 214), (190, 110, 160))); [d.ellipse((x + 20 * math.cos(q) - 13, y + 20 * math.sin(q) - 13, x + 20 * math.cos(q) + 13, y + 20 * math.sin(q) + 13), fill=c) for q in np.linspace(0, 5.03, 5)]; d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(232, 180, 60)); d.line((x, y + 20, x, y + 70), fill=(60, 100, 50), width=6)
im = age(im, 21, .35, .7); n = noise(W, H, 5, 31, 7); al = np.clip((.66 - n) / .025, 0, 1); im.putalpha(Image.fromarray((al * 255).astype('uint8'))); im.save(OUT + '/tranh_tuong.png')
