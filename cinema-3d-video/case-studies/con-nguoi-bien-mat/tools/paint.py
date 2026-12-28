"""Painted surfaces for this video's sets -> assets/paint/*.png (phone, shop signs, scale bar, marker plate)."""
import sys, os
import site; sys.path.append(site.getusersitepackages())
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'paint'); os.makedirs(OUT, exist_ok=True)
F = lambda s, b=False, th=False: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc', s, index=(1 if b else 7 if th else 0))
def ct(d, cx, y, t, f, c): w = d.textlength(t, font=f); d.text((cx - w / 2, y), t, font=f, fill=c)

W, H = 720, 1500
im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)
for y in range(H):
    q = y / H; d.line([(0, y), (W, y)], fill=(int(10 + 60 * q), int(16 + 34 * q), int(44 + 30 * q)))
sun = Image.new('RGB', (W, H)); sd = ImageDraw.Draw(sun); sd.ellipse((60, 1120, 660, 1720), fill=(255, 140, 50)); im = Image.blend(im, Image.composite(sun, im, sun.convert('L').filter(ImageFilter.GaussianBlur(10))).filter(ImageFilter.GaussianBlur(90)), .8); d = ImageDraw.Draw(im)
ct(d, W / 2, 170, 'Báo thức', F(54), (255, 214, 160)); ct(d, W / 2, 250, '06:00', F(236, th=True), (255, 255, 255)); ct(d, W / 2, 540, 'Dậy nấu cơm', F(54), (235, 235, 245))
d.rounded_rectangle((90, 1010, 630, 1150), 70, fill=(255, 150, 40)); ct(d, W / 2, 1046, 'Báo lại', F(58, True), (30, 15, 0)); d.rounded_rectangle((90, 1190, 630, 1330), 70, fill=(70, 70, 86)); ct(d, W / 2, 1226, 'Dừng', F(58, True), (255, 255, 255))
im.save(OUT + '/phone.png'); Image.new('RGB', (64, 128), (5, 5, 7)).save(OUT + '/phone_off.png')


# stencilled advert found on every alley wall in Ha Noi (black = paint; digits left unreadable on purpose)
im = Image.new('L', (1400, 420), 255); d = ImageDraw.Draw(im)
def fit_(t, w, y, h):
    s = 10
    while d.textlength(t, font=ImageFont.truetype(BOLD_, s + 2)) < w and s < h: s += 2
    f = ImageFont.truetype(BOLD_, s); d.text(((1400 - d.textlength(t, font=f)) / 2, y), t, font=f, fill=0)
BOLD_ = '/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
fit_('KHOAN CẮT BÊ TÔNG', 1300, 10, 210); fit_('ĐT: 09•• ••• •••', 1000, 230, 170); im.convert('RGB').save(OUT + '/khoan.png')


# shop boards for the crossroads: invented, generic names, no phone numbers
SHOPS = [('tapho', 'TẠP HÓA', 'Bánh kẹo · Nước ngọt · Gia vị', (190, 24, 24), (255, 236, 60)), ('com', 'CƠM BÌNH DÂN', 'Sáng · Trưa · Tối', (20, 92, 52), (255, 255, 255)), ('pho', 'PHỞ BÒ', 'Tái · Chín · Nạm · Gầu', (226, 178, 20), (176, 16, 16)), ('cattoc', 'CẮT TÓC NAM', 'Gội đầu · Cạo mặt', (24, 52, 128), (255, 255, 255)), ('suaxe', 'SỬA XE MÁY', 'Thay dầu · Vá săm', (238, 238, 232), (190, 20, 20)),
         ('thuoc', 'NHÀ THUỐC', 'Bán thuốc theo đơn', (0, 116, 74), (255, 255, 255)), ('caphe', 'CÀ PHÊ', 'Nâu đá · Đen đá · Bạc xỉu', (58, 34, 20), (240, 205, 140)), ('giat', 'GIẶT LÀ', 'Lấy ngay trong ngày', (28, 128, 176), (255, 255, 255)), ('banhmi', 'BÁNH MÌ', 'Pa tê · Trứng · Xúc xích', (232, 96, 20), (255, 250, 220)), ('may', 'MAY ĐO', 'Áo dài · Quần âu', (120, 24, 70), (255, 232, 210))]
for k, t1, t2, bg, fg in SHOPS:
    im = Image.new('RGB', (1500, 320), bg); d = ImageDraw.Draw(im); s = 200
    while d.textlength(t1, font=ImageFont.truetype(BOLD_, s)) > 1300: s -= 4
    ct(d, 750, 100 - s * .56 + 6, t1, ImageFont.truetype(BOLD_, s), fg); ct(d, 750, 232, t2, ImageFont.truetype(BOLD_, 62), fg); d.rectangle((8, 8, 1491, 311), outline=fg, width=6); im.save(OUT + '/bien_%s.png' % k)

# the depth gauge on the fuel pool wall (metres of water left) and a radiation plate without words
im = Image.new('RGB', (400, 4400), (226, 224, 214)); d = ImageDraw.Draw(im)
for k in range(110):
    y = 4400 - k * 40; w_ = 190 if k % 10 == 0 else 120 if k % 5 == 0 else 70; d.rectangle((0, y - (7 if k % 10 == 0 else 4), w_, y), fill=(20, 20, 22))
    if k % 10 == 0 and k: ct(d, 290, y - 8, str(k // 10), ImageFont.truetype(BOLD_, 210), (176, 18, 18) if k // 10 < 5 else (20, 20, 22))
im.save(OUT + '/thuoc_nuoc.png')
im = Image.new('RGB', (900, 900), (246, 196, 12)); d = ImageDraw.Draw(im); d.rectangle((24, 24, 875, 875), outline=(16, 16, 16), width=22)
for k in range(3): d.pieslice((140, 140, 760, 760), 60 + k * 120, 120 + k * 120, fill=(16, 16, 16))
d.ellipse((450 - 104, 450 - 104, 450 + 104, 450 + 104), fill=(246, 196, 12)); d.ellipse((450 - 66, 450 - 66, 450 + 66, 450 + 66), fill=(16, 16, 16)); im.save(OUT + '/phongxa.png')
# pump numbers for Yen So
for k in range(1, 21):
    im = Image.new('RGB', (400, 400), (238, 236, 226)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 385, 385), outline=(18, 40, 96), width=10); d.text((200, 200), str(k), font=ImageFont.truetype(BOLD_, 270 if k < 10 else 230), fill=(18, 40, 96), anchor='mm'); im.save(OUT + '/may%02d.png' % k)


# ---- dial of the cooling-water pressure gauge (0..16 bar over 270 degrees)
import math, random
def dial():
    S = 1536; im = Image.new('RGB', (S, S), (236, 234, 224)); d = ImageDraw.Draw(im); c = S / 2
    at = lambda v, r: (c + r * math.sin(math.radians(-135 + 270 * v / 16)), c - r * math.cos(math.radians(-135 + 270 * v / 16)))
    arc = lambda a, b, r, w, col: d.arc((c - r, c - r, c + r, c + r), -225 + 270 * a / 16, -225 + 270 * b / 16, fill=col, width=w)
    arc(0, 4, 640, 46, (186, 24, 18)); arc(4, 10, 640, 46, (214, 160, 20)); arc(10, 16, 640, 46, (30, 120, 60))
    for k in range(161):
        v = k / 10; big = k % 20 == 0; mid = k % 10 == 0
        if k % 2 and not mid: continue
        d.line([at(v, 588), at(v, 470 if big else 515 if mid else 552)], fill=(18, 18, 20), width=15 if big else 9 if mid else 5)
    f = ImageFont.truetype(BOLD_, 150)
    for v in range(0, 17, 2): d.text(at(v, 378), str(v), font=f, fill=(18, 18, 20), anchor='mm')
    d.text((c, c + 330), 'bar', font=ImageFont.truetype(BOLD_, 130), fill=(18, 18, 20), anchor='mm'); d.text((c, c + 560), 'P-101', font=ImageFont.truetype(BOLD_, 64), fill=(60, 60, 64), anchor='mm')
    im.save(OUT + '/dongho.png')
dial()

# ---- a blue-and-white bowl of the Le court, unrolled the way lathe() lays its picture:
# u runs round the bowl, v (bottom to top of the picture) follows the profile: foot, outside wall, lip, inside wall, centre
def bat_le(W=4096, H=1536, seed=7):
    R = random.Random(seed); np_ = __import__('numpy'); ink = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ink)
    def brush(pts, w, a=235, taper=(.25, .25)):
        """One stroke of a loaded brush: thick in the middle, dry at the end."""
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            q = i / max(1, n - 1); k = min(1, q / max(1e-3, taper[0]), (1 - q) / max(1e-3, taper[1])); r = max(.8, w / 2 * (.25 + .75 * k)); aa = int(a * (.72 + .28 * math.sin(i * .09 + x * .01)))
            for X in (x, x - W, x + W): d.ellipse((X - r, y - r, X + r, y + r), fill=aa)
    def curve(p0, p1, p2, p3, n=120): return [((1 - t) ** 3 * p0[0] + 3 * t * (1 - t) ** 2 * p1[0] + 3 * t * t * (1 - t) * p2[0] + t ** 3 * p3[0], (1 - t) ** 3 * p0[1] + 3 * t * (1 - t) ** 2 * p1[1] + 3 * t * t * (1 - t) * p2[1] + t ** 3 * p3[1]) for t in [i / n for i in range(n + 1)]]
    def poly(pts, a):
        for s in (-W, 0, W): d.polygon([(x + s, y) for x, y in pts], fill=a)
    def ring(y, w, a=225):
        pts = [(x, y + 2.2 * math.sin(x * math.tau / W * 3 + y) + 1.4 * math.sin(x * math.tau / W * 11 + y * 2)) for x in range(0, W + 1, 5)]; brush(pts, w, a, (.0, .0))
    V = lambda v: H * (1 - v)                                                      # profile coordinate to picture row
    def leaf(x, y, ang, L, wd, a=165):
        c, s = math.cos(ang), math.sin(ang); up = []; dn = []
        for i in range(25):
            t = i / 24; w = wd * math.sin(math.pi * t ** .8) * (1 + .22 * math.sin(t * 21)); px = L * t; up.append((x + c * px - s * w, y + s * px + c * w)); dn.append((x + c * px + s * w, y + s * px - c * w))
        poly(up + dn[::-1], a); brush(up, 6, 235); brush(dn, 6, 235); brush([(x + c * L * i / 40, y + s * L * i / 40) for i in range(38)], 5, 240)
        for k in range(1, 6):
            t = k / 6.5; bx, by = x + c * L * t, y + s * L * t; w = wd * math.sin(math.pi * t ** .8) * .75
            for sg in (-1, 1): brush([(bx + c * w * .5 * j / 14 - sg * s * w * j / 14, by + s * w * .5 * j / 14 + sg * c * w * j / 14) for j in range(15)], 4, 225)
    def flower(x, y, r):
        for ring_, (n, rr, a) in enumerate(((11, 1.0, 120), (8, .70, 165), (6, .42, 215))):
            for k in range(n):
                b = math.tau * k / n + ring_ * .35 + R.uniform(-.06, .06); L = r * rr * R.uniform(.92, 1.08); wd = L * math.tau / n * .52; pts = []
                for i in range(33):
                    t = i / 32; q = -1 + 2 * t; rad = L * (1 - .20 * abs(q) ** 2.4 + .07 * math.cos(q * 9.4)); pts.append((x + math.cos(b + q * wd / L) * rad, y + math.sin(b + q * wd / L) * rad))
                poly([(x + math.cos(b) * r * .1, y + math.sin(b) * r * .1)] + pts, a); brush(pts, 7, 245); brush([(x + math.cos(b) * L * t, y + math.sin(b) * L * t) for t in [.25 + .55 * j / 16 for j in range(17)]], 4, 220)
        for k in range(26): b = R.uniform(0, math.tau); q = r * .17 * R.random() ** .5; X, Y = x + q * math.cos(b), y + q * math.sin(b); d.ellipse((X - 5, Y - 5, X + 5, Y + 5), fill=250)
    # outside: lotus panels above the foot, a peony scroll round the wall, key lines
    ring(V(.150), 9); ring(V(.166), 5); ring(V(.262), 5); ring(V(.276), 10); ring(V(.462), 9); ring(V(.476), 5)
    N = 22
    for k in range(N):
        x0 = W * (k + .5) / N; w = W / N * .43; y0, y1 = V(.172), V(.255)
        for s_, wd, a in ((1.0, 9, 240), (.74, 5, 225)): brush([(x0 - w * s_, y0)] + curve((x0 - w * s_, y0), (x0 - w * s_, y0 + (y1 - y0) * .9), (x0 - w * .35 * s_, y1 + 4), (x0, y0 + (y1 - y0) * (.4 + .6 * s_)), 60) + curve((x0, y0 + (y1 - y0) * (.4 + .6 * s_)), (x0 + w * .35 * s_, y1 + 4), (x0 + w * s_, y0 + (y1 - y0) * .9), (x0 + w * s_, y0), 60), wd, a, (.02, .02))
        brush(curve((x0, y0 - 6), (x0 - w * .5, y0 - 34), (x0 + w * .5, y0 - 62), (x0, y0 - 84), 40), 11, 210)
    mid = V(.369); A = (V(.276) - V(.462)) * .27; n = 5
    stem = lambda x: mid + A * math.sin(x * math.tau * n / W)
    brush([(x, stem(x)) for x in range(0, W + 1, 3)], 11, 240, (0, 0))
    for k in range(2 * n):
        x = W * (k + .5) / (2 * n); sg = 1 if k % 2 == 0 else -1; yc = stem(x) - sg * A * 1.55
        brush(curve((x - W / (4 * n) * .8, stem(x - W / (4 * n) * .8)), (x - 60, yc + sg * 120), (x - 20, yc + sg * 60), (x, yc), 60), 9, 235, (.05, .3)); flower(x, yc, 104)
        for dx, ang, L in ((-168, .5, 150), (150, 2.5, 150), (-60, 1.35, 110), (92, 1.8, 104)): leaf(x + dx, stem(x + dx), sg * ang if dx < 0 else sg * ang, L, 34)
    # inside: a band of scroll under the lip and a flower medallion in the bottom (rows near the centre are squeezed to a point)
    ring(V(.545), 9); ring(V(.560), 5); ring(V(.640), 5)
    for k in range(34):
        x = W * k / 34; brush(curve((x, V(.572)), (x + 40, V(.632)), (x + 86, V(.632)), (x + 78, V(.600)), 50) + curve((x + 78, V(.600)), (x + 70, V(.584)), (x + 46, V(.592)), (x + 54, V(.606)), 30), 9, 230)
    ring(V(.800), 9); ring(V(.814), 5)
    for k in range(16):
        x = W * (k + .5) / 16; wd = W / 32 * .86; poly([(x - wd, V(.93))] + curve((x - wd, V(.93)), (x - wd, V(.85)), (x - wd * .3, V(.835)), (x, V(.832)), 30) + curve((x, V(.832)), (x + wd * .3, V(.835)), (x + wd, V(.85)), (x + wd, V(.93)), 30), 130 if k % 2 else 175); brush(curve((x - wd, V(.93)), (x - wd, V(.85)), (x - wd * .3, V(.835)), (x, V(.832)), 60) + curve((x, V(.832)), (x + wd * .3, V(.835)), (x + wd, V(.85)), (x + wd, V(.93)), 60), 8, 240, (.03, .03))
    # cobalt sinks into the glaze: soft edge, dark pools, faint halo; the body is warm grey-white with a fine crackle
    rs = np_.random.RandomState(3)
    def noise(sx, sy): a = Image.fromarray((rs.rand(sy, sx) * 255).astype('uint8')).resize((W, H), Image.BICUBIC); return np_.asarray(a, 'f') / 255
    k = np_.asarray(ink.filter(ImageFilter.GaussianBlur(1.6)), 'f') / 255; halo = np_.asarray(ink.filter(ImageFilter.GaussianBlur(16)), 'f') / 255
    grain = .62 + .55 * (.55 * noise(60, 24) + .30 * noise(400, 150) + .15 * noise(1600, 600)); tone = noise(24, 10); body = np_.stack([218 + 14 * tone, 214 + 14 * tone, 198 + 13 * tone], -1)
    cob = np_.array([26, 40, 92], 'f'); dark = np_.array([12, 16, 34], 'f'); q = np_.clip(k * grain, 0, 1)[..., None]; pool = np_.clip((k * grain - .72) * 2.6, 0, 1)[..., None]
    out = body * (1 - q) + (cob * (1 - pool) + dark * pool) * q; out = out * (1 - .16 * halo[..., None]) + np_.array([96, 116, 160], 'f') * .16 * halo[..., None]
    cr = Image.new('L', (W, H), 0); cd = ImageDraw.Draw(cr)                          # crackle: short random walks that branch
    for i in range(900):
        x, y, a_ = R.uniform(0, W), R.uniform(0, H), R.uniform(0, math.tau)
        for j in range(R.randint(6, 26)):
            a_ += R.uniform(-.55, .55); x2, y2 = x + 13 * math.cos(a_), y + 13 * math.sin(a_); cd.line((x, y, x2, y2), fill=R.randint(60, 150), width=1); x, y = x2, y2
    c_ = np_.asarray(cr.filter(ImageFilter.GaussianBlur(.7)), 'f')[..., None] / 255; out = out * (1 - .38 * c_) + np_.array([92, 72, 48], 'f') * .38 * c_
    Image.fromarray(np_.clip(out, 0, 255).astype('uint8')).save(OUT + '/bat_le.png')
bat_le()

# ---- photo scale: 10 cm in centimetre blocks
im = Image.new('RGB', (2000, 300), (244, 244, 240)); d = ImageDraw.Draw(im)
for k in range(10):
    if k % 2 == 0: d.rectangle((k * 200, 0, k * 200 + 199, 150), fill=(14, 14, 16))
d.rectangle((0, 0, 1999, 299), outline=(14, 14, 16), width=6); d.text((60, 170), '0', font=ImageFont.truetype(BOLD_, 110), fill=(14, 14, 16)); d.text((1690, 170), '10 cm', font=ImageFont.truetype(BOLD_, 110), fill=(14, 14, 16)); im.save(OUT + '/thuoc10.png')
