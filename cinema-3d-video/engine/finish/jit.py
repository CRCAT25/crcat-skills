"""Camera motion of a finished clip, measured. Use it on every SHAKE? flag of check.py.
python3 -I jit.py <video> <start second> <number of frames at 30 fps>
Line 2: dx,dy per 1/30 s in pixels of a 480 px wide picture. A sign change in the middle of a move = a lurch.
Zeros while the camera moves only mean that the measure locked on a card or a still foreground."""
import sys, site, subprocess
sys.path.append(site.getusersitepackages())
import numpy as np
f, t0, n = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
W, H = 480, 270
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', f, '-an', '-vf', 'fps=30,scale=%d:%d,format=gray' % (W, H), '-frames:v', str(n), '-f', 'rawvideo', '-'], capture_output=True).stdout
a = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(float)
win = np.outer(np.hanning(H), np.hanning(W))
def shift(p, q):
    P = np.fft.fft2((p - p.mean()) * win); Q = np.fft.fft2((q - q.mean()) * win)
    R = Q * np.conj(P); R /= np.abs(R) + 1e-6
    r = np.fft.fftshift(np.abs(np.fft.ifft2(R)))
    y, x = np.unravel_index(r.argmax(), r.shape)
    def sub(v, i, m):
        if i < 1 or i > m - 2: return 0
        a0, b0, c0 = v[i - 1], v[i], v[i + 1]
        d = a0 - 2 * b0 + c0
        return 0 if d == 0 else .5 * (a0 - c0) / d
    return x - W // 2 + sub(r[y], x, W), y - H // 2 + sub(r[:, x], y, H), r.max()
out = [shift(a[i], a[i + 1]) for i in range(len(a) - 1)]
print(len(a))
print(' '.join('%.1f,%.1f' % (x, y) for x, y, _ in out))
print('peak', ' '.join('%.2f' % p for _, _, p in out[::6]))
