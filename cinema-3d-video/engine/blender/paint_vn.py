"""Paints the small Vietnamese things no texture library has: blue-and-white bowl, rice cooker panel, cement tile, door
number plate. python3 paint_vn.py <out_dir>. Drawn 2x, then reduced; every line wavers a little like a brush."""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = random.Random(4)
FONT = next(p for p in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/System/Library/Fonts/Helvetica.ttc') if os.path.exists(p))
font = lambda s: ImageFont.truetype(FONT, s)


def cloud(w, h, cells, seed):
    g = np.random.default_rng(seed).random((max(2, cells * h // w), cells)).astype('f4')
    return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC))


def bowl(W=4096, H=1536):
    """v 0..0.5 is the outside from foot to rim, 0.5..1 the inside. Image rows run top (v=1) to bottom (v=0)."""
    ink = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ink)
    y = lambda v: H * (1 - v)

    def ring(v, w, a=230):
        ph = R.random() * 6
        pts = [(x, y(v) + 2.2 * math.sin(x / W * 2 * math.pi * 3 + ph) + 1.2 * math.sin(x / W * 2 * math.pi * 11)) for x in range(0, W + 9, 8)]
        d.line(pts, fill=a, width=w)
    ring(.485, 16); ring(.462, 6, 200); ring(.10, 9); ring(.125, 5, 190); ring(.53, 9, 220); ring(.96, 7, 200)

    def petal(cx, cy, a, L, w, k):
        p = [(cx + math.cos(a) * L * t - math.sin(a) * s * w * math.sin(math.pi * t ** .8), cy + math.sin(a) * L * t + math.cos(a) * s * w * math.sin(math.pi * t ** .8))
             for s, ts in ((1, [i / 10 for i in range(11)]), (-1, [1 - i / 10 for i in range(11)])) for t in ts]
        d.polygon(p, fill=k)
    n = 4
    for i in range(n):
        cx, cy = W * (i + .5) / n, y(.30)
        for j in range(15):
            a = 2 * math.pi * j / 15 + R.uniform(-.06, .06); petal(cx + 24 * math.cos(a), cy + 24 * math.sin(a), a, R.uniform(92, 116), 17, R.randint(135, 235))
        for j in range(9):
            a = 2 * math.pi * j / 9 + .2; petal(cx, cy, a, 58, 12, R.randint(190, 250))
        d.ellipse((cx - 17, cy - 17, cx + 17, cy + 17), fill=255)
        for s in (-1, 1):                                                            # scrolling stem with leaves to the next flower
            st = [(cx + s * (120 + t * 380), cy + 66 * math.sin(t * math.pi * 1.6 + (0 if s > 0 else .5))) for t in [k / 24 for k in range(25)]]
            d.line(st, fill=205, width=9)
            for k in (3, 7, 11, 15, 19, 22):
                x0, y0 = st[k]; petal(x0, y0, (-1 if k % 2 else 1) * R.uniform(.7, 1.2) + (0 if s > 0 else math.pi), R.uniform(58, 88), 19, R.randint(140, 225))
    a = np.asarray(ink.filter(ImageFilter.GaussianBlur(1.6)), 'f4') / 255
    a = np.clip(a * (0.62 + 0.62 * cloud(W, H, 160, 1)) * (0.8 + 0.4 * cloud(W, H, 900, 2)), 0, 1)[..., None]   # cobalt pools and thins
    glaze = np.array([226, 228, 222], 'f4') * (1 + 0.035 * (cloud(W, H, 24, 3) - .5))[..., None]
    spec = (np.random.default_rng(5).random((H // 4, W // 4)) > .99985).astype('u1') * 255
    spec = np.asarray(Image.fromarray(spec).resize((W, H), Image.BILINEAR), 'f4')[..., None] / 255                # iron specks of a cheap kiln
    im = glaze * (1 - a) + np.array([24, 46, 118], 'f4') * a; im = im * (1 - spec * .7) + np.array([70, 50, 36], 'f4') * spec * .7
    Image.fromarray(np.clip(im, 0, 255).astype('u1')).resize((W // 2, H // 2), Image.LANCZOS).save(out + '/bowl.png')


def panel(W=1400, H=900, clock='6:00', lit='warm', save='panel'):
    im = Image.new('RGB', (W, H), (34, 35, 37)); gl = Image.new('RGB', (W, H), 0); d, g = ImageDraw.Draw(im), ImageDraw.Draw(gl)
    d.rounded_rectangle((40, 40, W - 40, H - 40), 90, outline=(120, 122, 125), width=5)
    d.rounded_rectangle((420, 110, 980, 430), 34, fill=(56, 66, 54)); g.rounded_rectangle((420, 110, 980, 430), 34, fill=(26, 34, 22))
    seg = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}

    def digit(ch, x, y, w=92, h=190, t=20):
        box = dict(a=(x + t, y, x + w - t, y + t), g=(x + t, y + h / 2 - t / 2, x + w - t, y + h / 2 + t / 2), d=(x + t, y + h - t, x + w - t, y + h),
                   f=(x, y + t, x + t, y + h / 2 - 4), b=(x + w - t, y + t, x + w, y + h / 2 - 4), e=(x, y + h / 2 + 4, x + t, y + h - t), c=(x + w - t, y + h / 2 + 4, x + w, y + h - t))
        for s in seg[ch]: d.rounded_rectangle(box[s], 6, fill=(12, 16, 10)); g.rounded_rectangle(box[s], 6, fill=0)
    x = 560
    for ch in clock:
        if ch == ':':
            for yy in (225, 305): d.ellipse((x, yy, x + 22, yy + 22), fill=(12, 16, 10)); g.ellipse((x, yy, x + 22, yy + 22), fill=0)
            x += 46
        else: digit(ch, x, 172); x += 116
    for i, (txt, name, c) in enumerate((('NẤU', 'cook', (255, 40, 20)), ('GIỮ ẤM', 'warm', (255, 120, 14)))):
        cx = 220 if i == 0 else 1180
        d.ellipse((cx - 92, 180, cx + 92, 364), fill=(62, 64, 67), outline=(150, 152, 155), width=5)
        on = name == lit; d.ellipse((cx - 17, 208, cx + 17, 242), fill=c if on else (70, 26, 20))
        if on: g.ellipse((cx - 19, 206, cx + 19, 244), fill=c)
        d.text((cx, 296), txt, font=font(40), fill=(226, 226, 222), anchor='mm')
    for i, txt in enumerate(('HẸN GIỜ', 'CHÁO', 'HẤP')):
        cx = 300 + i * 400; d.rounded_rectangle((cx - 150, 560, cx + 150, 690), 60, fill=(62, 64, 67), outline=(135, 137, 140), width=4)
        d.text((cx, 625), txt, font=font(44), fill=(226, 226, 222), anchor='mm')
    im.save(out + '/%s.png' % save); gl.save(out + '/%s_glow.png' % save)


def tile(N=1024):
    """Gạch bông: an old Hà Nội cement floor tile, four-fold symmetric, in the usual ochre, brick red and grey-green."""
    q = Image.new('RGB', (N, N), (196, 182, 150)); d = ImageDraw.Draw(q); c = N / 2
    d.polygon([(c, 0), (N, c), (c, N), (0, c)], fill=(118, 128, 112)); d.polygon([(c, 90), (N - 90, c), (c, N - 90), (90, c)], fill=(196, 182, 150))
    for k in range(8):
        a = k * math.pi / 4; L = 330 if k % 2 == 0 else 250; w = 74
        p = [(c + math.cos(a) * L * t - math.sin(a) * s * w * math.sin(math.pi * t), c + math.sin(a) * L * t + math.cos(a) * s * w * math.sin(math.pi * t)) for s, ts in ((1, np.linspace(0, 1, 24)), (-1, np.linspace(1, 0, 24))) for t in ts]
        d.polygon(p, fill=(140, 58, 40) if k % 2 == 0 else (92, 102, 92))
    d.ellipse((c - 62, c - 62, c + 62, c + 62), fill=(206, 160, 78))
    for x in (0, N):
        for y in (0, N): d.ellipse((x - 190, y - 190, x + 190, y + 190), fill=(140, 58, 40)); d.ellipse((x - 120, y - 120, x + 120, y + 120), fill=(206, 160, 78)); d.ellipse((x - 60, y - 60, x + 60, y + 60), fill=(92, 102, 92))
    q = q.filter(ImageFilter.GaussianBlur(1.5)); T = 4; big = Image.new('RGB', (N * 2, N * 2)); s = N * 2 // T
    for i in range(T):
        for j in range(T):
            t = q.resize((s, s), Image.LANCZOS); a = np.asarray(t, 'f4') * R.uniform(.86, 1.06); a[:3] *= .45; a[:, :3] *= .45; big.paste(Image.fromarray(np.clip(a, 0, 255).astype('u1')), (i * s, j * s))
    a = np.asarray(big, 'f4') * (0.78 + 0.35 * cloud(N * 2, N * 2, 60, 8))[..., None] * (0.9 + 0.2 * cloud(N * 2, N * 2, 700, 9))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(out + '/tile.png')


def plate(txt='12', alley='NGÕ 135'):
    im = Image.new('RGB', (800, 560), (18, 48, 112)); d = ImageDraw.Draw(im); d.rectangle((18, 18, 782, 542), outline=(232, 232, 226), width=10)
    d.text((400, 330), txt, font=font(300), fill=(238, 238, 232), anchor='mm'); d.text((400, 104), alley, font=font(92), fill=(238, 238, 232), anchor='mm'); im.save(out + '/plate.png')


def white_tile(N=2048, n=8):
    """Gạch men trắng: hand-set white glazed wall tiles, each a little off in tone and level. A full pbr() set."""
    d0 = os.path.join(out, '..', 'tex', 'vn_white_tile'); os.makedirs(d0, exist_ok=True); s = N // n; g = 9
    c = np.zeros((N, N, 3), 'f4') + np.array([92, 88, 80], 'f4'); h = np.zeros((N, N), 'f4') + 40; r = np.zeros((N, N), 'f4') + 215; rg = np.random.default_rng(3)
    yy, xx = np.mgrid[0:s, 0:s].astype('f4'); e = np.clip(np.minimum(np.minimum(xx, s - 1 - xx), np.minimum(yy, s - 1 - yy)) - g / 2, 0, None); m = np.clip(e / 2, 0, 1); dome = 1 - np.exp(-e / 9)
    for i in range(n):
        for j in range(n):
            t = np.array([224, 226, 218], 'f4') * rg.uniform(.90, 1.02) * (1 + rg.uniform(-.015, .015, 3)); tilt = (xx / s - .5) * rg.uniform(-9, 9) + (yy / s - .5) * rg.uniform(-9, 9); a, b = slice(i * s, i * s + s), slice(j * s, j * s + s)
            c[a, b] = c[a, b] * (1 - m[..., None]) + t * m[..., None]; h[a, b] = 40 + (150 * dome + tilt + rg.uniform(-6, 6)) * m; r[a, b] = 215 * (1 - m) + 34 * m
    dirt = np.clip(cloud(N, N, 40, 21) * .7 + cloud(N, N, 240, 22) * .5 - .62, 0, 1); c = c * (1 - dirt[..., None] * .5) + np.array([120, 104, 74], 'f4') * dirt[..., None] * .5; r += dirt * 130
    for k, v in dict(Diffuse=c, Displacement=h, Rough=r).items(): Image.fromarray(np.clip(v, 0, 255).astype('u1')).save(d0 + '/%s.jpg' % k, quality=93)


bowl(); panel(); panel(lit=None, save='panel_off'); tile(); plate(); white_tile()
