#!/usr/bin/env python3
"""grade.py: the colourist. Measures a shot, sets its black and white point, applies a look, then lens and film texture.
  grade.py measure <clip|image> [...]                      p1 p5 p50 p95 p99 of luminance, saturation, share of crushed/clipped pixels
  grade.py apply <in> <out> --look dawn [--amount 1] [--grain 1] [--halo 1] [--vig .16] [--crf 14] [--dry]
  grade.py cube <look> <file.cube>                         just the 3D LUT of a look
One correction per shot (from up to 9 frames), never per frame, so nothing pumps. Order: correct > look > halation > vignette > grain.
Needs ffmpeg, numpy, PIL. Look maths adapted from threejs-cinematic-scenes, (c) 2026 Michael Heina, MIT licence (see references/licenses.md)."""
import sys, os, json, subprocess, tempfile
import numpy as np
np.seterr(all='ignore')                                                                  # Apple's BLAS raises false flags in float32 matmul
LUM = np.array([.2126, .7152, .0722], 'f4')
# target = where black, middle, white of the finished picture sit (0..255); shadow/high = tint of darks and lights; s = S-curve; sat
LOOKS = {
    'dawn':     dict(target=(7, 78, 232),  shadow=(.92, .985, 1.09), high=(1.045, 1.0, .93), s=.42, sat=1.10, msat=0.5),
    'day':      dict(target=(7, 100, 236), shadow=(.92, .985, 1.08), high=(1.030, 1.0, .94), s=.45, sat=1.14, msat=0.46),
    'jungle':   dict(target=(6, 84, 232),  shadow=(.90, 1.00, 1.03), high=(1.020, 1.0, .965), s=.45, sat=1.02, msat=0.40),
    'storm':    dict(target=(6, 62, 214),  shadow=(.88, 1.00, 1.08), high=(1.000, 1.0, .99), s=.42, sat=.98, msat=0.34),
    'night':    dict(target=(4, 34, 205),  shadow=(.88, 1.01, 1.03), high=(1.045, 1.0, .94), s=.36, sat=1.16, msat=.42),
    'space':    dict(target=(1, None, 240), shadow=(.94, .99, 1.05), high=(1.010, 1.0, .98), s=.30, sat=1.08),
    'neutral':  dict(target=(6, None, 236), shadow=(1, 1, 1), high=(1, 1, 1), s=.25, sat=1.04),
}


def run(*a, **k): return subprocess.run(a, check=True, capture_output=True, **k).stdout


def probe(p):
    j = json.loads(run('ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate:format=duration', '-of', 'json', p)); s = j['streams'][0]
    a, b = s['r_frame_rate'].split('/'); return s['width'], s['height'], float(a) / float(b or 1), float(j.get('format', {}).get('duration') or 0)


def frames(p, n=9, w=480):
    W, H, fps, d = probe(p); h = int(round(H * w / W / 2) * 2); out = []
    for t in ([None] if d < .2 else [d * (i + .5) / n for i in range(n)]):
        raw = run('ffmpeg', '-v', 'error', *(['-ss', '%.3f' % t] if t is not None else []), '-i', p, '-frames:v', '1', '-vf', 'scale=%d:%d:flags=area' % (w, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-')
        if raw: out.append(np.frombuffer(raw, 'u1').reshape(h, w, 3))
    return np.stack(out).astype('f4') / 255


def stats(f):
    l = f @ LUM; q = np.percentile(l, (1, 5, 50, 95, 99)) * 255; mx, mn = f.max(-1), f.min(-1); sat = np.where(mx > .02, (mx - mn) / np.maximum(mx, .02), 0)
    return dict(zip(('p1', 'p5', 'p50', 'p95', 'p99'), (round(float(x), 1) for x in q)), sat=round(float(sat.mean()), 3), crushed=round(float((l < 2 / 255).mean()), 4), clipped=round(float((f.min(-1) > 252 / 255).mean()), 4))


def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def curve(L, st, amount):
    """Levels and gamma that bring the shot to its target, held on a leash so a night stays a night."""
    lo, md, hi = L['target']; b0 = min(st['p1'] / 255, .14); w0 = max(st['p99'] / 255, .55); m0 = st['p50'] / 255; g = 1.0
    b, w = b0 * amount, 1 + (w0 - 1) * amount
    if md:
        m = np.clip((m0 - b) / (w - b), .02, .98); g = float(np.clip(np.log((md - lo) / (hi - lo)) / np.log(m), .72, 1.35)); g = 1 + (g - 1) * amount
    return b, w, g, lo / 255, hi / 255


def settle(f, L, cv, amount):
    """Contrast drives saturation up, most of all in haze and at night. Measure the graded sample and trim colour back to the look's own level."""
    if not L.get('msat'): return L
    got = stats(look(f[:, ::3, ::3].reshape(-1, 3), L, cv, amount))['sat']; k = float(np.clip(L['msat'] / max(got, .01), .50, 1.15)); print('SAT %.2f to %.2f' % (got, L['msat'])); return dict(L, sat=L['sat'] * k)


def look(c, L, cv=None, amount=1.0):
    src = c
    if cv: b, w, g, lo, hi = cv; x = (c - b) / (w - b); c = np.sign(x) * np.abs(x) ** g; c = np.where(c > .82, .82 + (1 - np.exp(-(c - .82) / .18)) * .18 / (1 - np.exp(-1.6)) * .94, c); c = lo + np.maximum(c, -.02) * (hi - lo)
    l = (c @ LUM)[..., None]
    c = c * (np.array(L['shadow'], 'f4') + (1 - np.array(L['shadow'], 'f4')) * smooth(0, .42, l)); c = c * (1 + (np.array(L['high'], 'f4') - 1) * smooth(.12, .70, l))
    c = np.clip(c, 0, 1); c = c + (c * c * (3 - 2 * c) - c) * L['s'] * amount; l = (c @ LUM)[..., None]
    k = 1 + (L['sat'] - 1) * amount * (1 - .5 * smooth(.75, 1, l)); return np.clip(l + (c - l) * k, 0, 1)


def cube(path, L, cv=None, amount=1.0, n=33):
    a = np.linspace(0, 1, n, dtype='f4'); b, g, r = np.meshgrid(a, a, a, indexing='ij'); o = look(np.stack([r, g, b], -1).reshape(-1, 3), L, cv, amount)
    with open(path, 'w') as f: f.write('LUT_3D_SIZE %d\n' % n); f.writelines('%.6f %.6f %.6f\n' % tuple(v) for v in o)


def grain_tile(path, H, amount, n=24, size=1.35):
    """n grain plates, three octaves of rounded grains, slightly coloured. Grain lives at 24 plates a second whatever the frame rate."""
    from PIL import Image, ImageFilter
    rg = np.random.default_rng(5); k = H / 1080; S = 512
    for i in range(n):
        acc = np.zeros((S, S, 3), 'f4')
        for r, w in ((.55, .5), (.95, .35), (1.7, .15)):
            for ch in range(4):
                a = Image.fromarray(np.clip(128 + 60 * np.tile(rg.standard_normal((S, S)), (3, 3))[S // 2:S // 2 + 2 * S, S // 2:S // 2 + 2 * S], 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(r * size * k))
                v = np.asarray(a, 'f4')[S // 2:S // 2 + S, S // 2:S // 2 + S]; v = (v - v.mean()) / (v.std() + 1e-6)
                if ch == 3: acc += v[..., None] * w * .9
                else: acc[..., ch] += v * w * .2
        Image.fromarray(np.clip(128 + acc * 255 * .015 * amount, 0, 255).astype('u1')).save(path % i)


def apply(src, dst, name='day', amount=1.0, grain=1.0, halo=1.0, vig=.16, crf=14, dry=False, clar=.0, sharp=.0):
    L = LOOKS[name]; f = frames(src); st = stats(f); cv = curve(L, st, amount); L = settle(f, L, cv, amount); W, H, fps, d = probe(src); tmp = tempfile.mkdtemp(); cube(tmp + '/l.cube', L, cv, amount)
    print('IN ', json.dumps(st)); print('SET', 'black %.3f white %.3f gamma %.2f' % cv[:3])
    if dry: return
    k = H / 1080; still = d < .2; grain_tile(tmp + '/g%03d.png', H, grain)
    q = (r"format=gbrp16le,lut3d='%s/l.cube':interp=tetrahedral,split[a][b];[b]scale=iw/4:ih/4:flags=area,format=gbrpf32le,"
         r"curves=all='0/0 .72/0 1/1',format=gbrp16le,gblur=sigma=%.2f:steps=3,colorchannelmixer=rr=1:gg=.42:bb=.18,scale=%d:%d:flags=bicubic[h];[a][h]blend=all_mode=screen:all_opacity=%.3f,detail_placeholder,vignette=angle=%.3f:mode=forward:eval=init,format=gbrp16le[p];"
         r"[1:v]tile_placeholder[g];[p][g]blend=all_mode=grainmerge:shortest=1") % (tmp, 7.5 * k, W, H, .22 * halo, vig * 2.4)
    nx, ny = W // 512 + 1, H // 512 + 1
    from PIL import Image
    n = 24
    for i in range(n):                                                                    # tile the plate over the frame, offset differently each time
        t = np.asarray(Image.open(tmp + '/g%03d.png' % i)); t = np.roll(t, (i * 173 % 512, i * 311 % 512), (0, 1)); Image.fromarray(np.tile(t, (ny, nx, 1))[:H, :W]).save(tmp + '/G%03d.png' % i, compress_level=1)
    q = q.replace('tile_placeholder', 'format=gbrp16le')
    # clarity (contrast between neighbours, a wide radius) and sharpness (edges, a fine one); before the grain, or the grain gets sharpened too
    # the blurred copy is held between v*1.45-.45 and v*1.45+.002, so black corners are not crushed, whites not burnt, and hard edges get no halo
    lim = lambda o: 'lutrgb=' + ':'.join(f"{c}='clip(val*1.45{o:+d},0,maxval)'" for c in 'rgb')
    q = q.replace('detail_placeholder,', '' if clar <= 0 and sharp <= 0 else "format=gbrp16le,split=5[d0][d1][d2][d3][d4];[d1]scale=iw/4:ih/4:flags=area,gblur=sigma=%.2f:steps=3,scale=%d:%d:flags=bicubic[wd];"
                  "[d2]gblur=sigma=%.2f:steps=2[fn];[wd][fn]mix=inputs=2:weights='%.3f %.3f'[bl];[d3]%s[hi];[d4]%s[lo];[bl][hi]blend=all_mode=darken[b1];[b1][lo]blend=all_mode=lighten[b2];"
                  "[d0][b2]mix=inputs=2:weights='%.3f %.3f':scale=1," % (7 * k, W, H, max(.7, k), clar, sharp, lim(131), lim(-29491), 1 + clar + sharp, -clar - sharp))
    out = ['-frames:v', '1'] if still else ['-r', '%g' % fps, '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart']
    g = ['-loop', '1', '-framerate', '24', '-i', tmp + '/G%03d.png']
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *g, '-filter_complex', '[0:v]' + q + (',format=rgb24' if still else ',fps=%g,format=yuv420p' % fps), *([] if still else ['-map', '0:a?', '-c:a', 'copy']), *out, dst], capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(2)
    print('OUT', json.dumps(stats(frames(dst))))


if __name__ == '__main__':
    a = sys.argv[1:]; opt = {}; pos = []
    while a:
        x = a.pop(0)
        if x == '--dry': opt['dry'] = True
        elif x.startswith('--'): opt[x[2:]] = a.pop(0)
        else: pos.append(x)
    if not pos: print(__doc__); sys.exit(1)
    if pos[0] == 'measure': [print(p, json.dumps(stats(frames(p)))) for p in pos[1:]]
    elif pos[0] == 'cube': cube(pos[2], LOOKS[pos[1]])
    else: apply(pos[1], pos[2], opt.get('look', 'day'), *(float(opt.get(k, v)) for k, v in (('amount', 1), ('grain', 1), ('halo', 1), ('vig', .16))), int(opt.get('crf', 14)), opt.get('dry', False), *(float(opt.get(k, 0)) for k in ('clar', 'sharp')))
