#!/usr/bin/env python3
"""check.py: the assistant editor. Looks at every frame of a cut and reports what a viewer would feel but not name.
  check.py <video> [--json out.json] [--sheet sheet.jpg] [--edl timeline.json]
Per shot: length, camera move (push pull left right up down still), speed, frame-to-frame jitter, how much is repeated frames.
Flags: DUP repeated frames (fake 60 fps) · SHAKE · DEAD nothing moves · LONG over 8 s · FLASH under 0.7 s · TWIN looks like an earlier shot ·
SAME MOVE as the shot before · DARK / FLAT. Exit code 1 when something is flagged. Needs ffmpeg, numpy, PIL."""
import sys, json, subprocess
import numpy as np
W, H = 192, 108


def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate,width,height', '-of', 'json', p], check=True, capture_output=True).stdout)['streams'][0]
    a, b = j['r_frame_rate'].split('/'); return float(a) / float(b), j['width'], j['height']


def read(p):
    q = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=%d:%d:flags=area,format=gray' % (W, H), '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); n = W * H; out = []
    while True:
        b = q.stdout.read(n)
        if len(b) < n: break
        out.append(np.frombuffer(b, 'u1').reshape(H, W))
    return np.stack(out)


def shift(a, b):
    """Sub-pixel translation of a patch from a to b (phase correlation)."""
    h, w = a.shape; k = np.outer(np.hanning(h), np.hanning(w)); A = np.fft.rfft2((a - a.mean()) * k); B = np.fft.rfft2((b - b.mean()) * k); r = B * np.conj(A); r /= np.abs(r) + 1e-3 * np.abs(r).max() + 1e-9
    c = np.fft.irfft2(r, s=(h, w)); y, x = np.unravel_index(c.argmax(), c.shape)

    def sub(m, o, p): d = m - 2 * o + p; return 0 if abs(d) < 1e-9 else float(np.clip(.5 * (m - p) / d, -.5, .5))
    dy = y + sub(c[(y - 1) % h, x], c[y, x], c[(y + 1) % h, x]); dx = x + sub(c[y, (x - 1) % w], c[y, x], c[y, (x + 1) % w])
    return (dx - w if dx > w / 2 else dx), (dy - h if dy > h / 2 else dy)


def move(F, fps):
    """Name of the camera move: translation of the whole frame and spread of its two halves over about half a second."""
    st = max(1, int(fps * .4)); T, Z = [], []
    for i in range(0, len(F) - st, st):
        a, b = F[i].astype('f4'), F[i + st].astype('f4'); T.append(shift(a, b)); l, r = shift(a[:, :W // 2], b[:, :W // 2]), shift(a[:, W // 2:], b[:, W // 2:]); u, d = shift(a[:H // 2], b[:H // 2]), shift(a[H // 2:], b[H // 2:]); Z.append(((r[0] - l[0]) / W + (d[1] - u[1]) / H))
    if not T: return 'short', 0
    dx, dy = np.median(T, 0) * fps / st / W; z = float(np.median(Z)) * fps / st; v = max(abs(dx), abs(dy), abs(z))
    if v < .004: return 'still', v
    if abs(z) >= max(abs(dx), abs(dy)): return ('push' if z > 0 else 'pull'), v
    return (('left' if dx > 0 else 'right') if abs(dx) > abs(dy) else ('up' if dy > 0 else 'down')), v


def main(a):
    p = a[0]; opt = dict(zip(a[1::2], a[2::2])); fps, w0, h0 = probe(p); F = read(p); n = len(F); f = F.astype('i2'); d = np.array([np.abs(f[i + 1] - f[i]).mean() for i in range(n - 1)])
    s9 = F[:, :108, :].reshape(n, 27, 4, 48, 4).mean((2, 4)).reshape(n, -1).astype('f4'); s9 = (s9 - s9.mean(1, keepdims=True)) / (s9.std(1, keepdims=True) + 2); m9 = s9.shape[1]
    near = (s9[1:] * s9[:-1]).sum(1) / m9; loc = np.array([np.median(d[max(0, i - 8):i + 9]) for i in range(n - 1)]); cut = [0]
    hard = set((np.where((near < .72) & (d > 4 * loc + 2))[0] + 1).tolist()); g = max(2, int(fps * .32)); far = np.ones(n, 'f4'); far[g:n - g] = (s9[2 * g:] * s9[:n - 2 * g]).sum(1) / m9
    w = int(fps * .5); s = F[:, ::3, ::3].reshape(n, -1).astype('f4')

    def mix(i):
        """How badly the frames around i are explained by a blend of their two ends: about 0 for a cross-fade, high for a moving camera."""
        a, b = s[i - g], s[i + g]; v = b - a; q = float((v * v).mean()) + 1e-6; r = []
        for j in (i - g // 2, i, i + g // 2): m = s[j] - a; k = float((m * v).mean()) / q; r.append(float(((m - k * v) ** 2).mean()) / q)
        return max(r)
    soft = {i for i in range(g, n - g) if far[i] < .60 and far[i] == far[max(0, i - w):i + w + 1].min() and not any(abs(i - h) <= g + 1 for h in hard) and mix(i) < .14}   # cross-fades
    for i in sorted(hard | soft):
        if i - cut[-1] > fps * .3: cut.append(int(i))
    if '--edl' in opt:   # the kit's timeline.json, or a json list of start times in seconds, or of {"t": seconds}
        u = json.load(open(opt['--edl'])); u = [{'t': x['start']} for x in u['units']] if isinstance(u, dict) else u; cut = sorted({min(n - 2, int(round((x['t'] if isinstance(x, dict) else x) * fps))) for x in u} | {0}); soft = set(cut[1:])
    cut.append(n); rows, th, bad = [], [], 0
    for k in range(len(cut) - 1):
        s, e = cut[k], cut[k + 1]; x = int(fps * .28) if e - s > fps else 0; G = F[s + (x if s in soft else 0):e - (x if e in soft else 0)]; L = (e - s) / fps; dd = d[s:e - 1] if e - s > 2 else np.array([1.0]); dup = float((dd < .02).mean()); mv, v = move(G, fps); fl = []
        pairs = [shift(G[i].astype('f4'), G[i + 1].astype('f4')) for i in range(0, min(len(G) - 1, 120))]; jit = float(np.std(np.diff(np.array(pairs), axis=0))) if len(pairs) > 8 else 0.0
        m = G[len(G) // 2].astype('f4'); t = (m - m.mean()) / (m.std() + 1); st = float(m.std())
        # a still camera over moving water or leaves is alive; a frame where nothing changes is dead
        if dup > .15 and dup < .9: fl.append('DUP %d%%' % (dup * 100))
        if dup >= .9 or np.median(dd) < .05: fl.append('DEAD')
        if jit > .55 and mv != 'short': fl.append('SHAKE? %.2f' % jit)
        if L > 8: fl.append('LONG')
        if L < .7: fl.append('FLASH')
        if m.mean() < 12: fl.append('DARK')
        if st < 14: fl.append('FLAT')
        for j, u in enumerate(th):
            c = float((u * t).mean())
            if c > .86: fl.append('TWIN of %d (%.2f)' % (j + 1, c)); break
        if rows and mv == rows[-1]['move'] and mv not in ('still', 'short'): fl.append('SAME MOVE')
        th.append(t); rows.append(dict(n=k + 1, t=round(s / fps, 2), len=round(L, 2), move=mv, speed=round(float(v), 3), flags=fl)); bad += bool(fl)
    ls = [r['len'] for r in rows]; mv = {}
    for r in rows: mv[r['move']] = mv.get(r['move'], 0) + 1
    print('%s  %dx%d  %.3g fps  %.1f s  %d shots, median %.1f s, longest %.1f s' % (p.split('/')[-1], w0, h0, fps, n / fps, len(rows), np.median(ls), max(ls))); print('moves', mv, ' repeated frames %.1f%%' % (100 * float((d < .02).mean())))
    for r in rows: print('%3d %7.2f s %5.2f s  %-5s %.3f  %s' % (r['n'], r['t'], r['len'], r['move'], r['speed'], ' · '.join(r['flags'])))
    if '--json' in opt: json.dump(rows, open(opt['--json'], 'w'), indent=1)
    if '--sheet' in opt:
        import site; sys.path.append(site.getusersitepackages()); from PIL import Image, ImageDraw
        tw, th_, c = 320, int(320 * h0 / w0), 8; m = [(cut[i] + cut[i + 1]) // 2 for i in range(len(rows))]; A = Image.new('RGB', (c * (tw + 4), -(-len(m) // c) * (th_ + 4)), (24, 24, 24))
        for i, f_ in enumerate(m):
            b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % (f_ / fps), '-i', p, '-frames:v', '1', '-vf', 'scale=%d:%d' % (tw, th_), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            if len(b) == tw * th_ * 3: x, y = i % c * (tw + 4), i // c * (th_ + 4); A.paste(Image.frombytes('RGB', (tw, th_), b), (x, y)); ImageDraw.Draw(A).text((x + 5, y + 4), '%d  %s' % (i + 1, rows[i]['move']), fill=(255, 230, 120))
        A.save(opt['--sheet'], quality=88)
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
