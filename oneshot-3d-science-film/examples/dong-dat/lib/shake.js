// Handheld camera: an operator's hands, not a sine wave. Smoothed value noise in several octaves (slow drift of the
// body, faster tremor of the arms), wind buffeting that grows with the gale, and jolts (a gust, a sheet slamming
// past) that kick the frame and settle with a damped spring. Deterministic in t, so a still matches the video.
import { rng } from './kit.js';

// 1D value noise with a smooth (quintic) blend; lattice values from a seeded table
function noise1(seed) {
  const r = rng(seed), N = 512, v = Float32Array.from({ length: N }, () => r() * 2 - 1);
  return (x) => {
    const i = Math.floor(x), f = x - i, u = f * f * f * (f * (f * 6 - 15) + 10);
    const a = v[((i % N) + N) % N], b = v[(((i + 1) % N) + N) % N];
    return a + (b - a) * u;
  };
}
const fbm = (n, x, oct) => { let s = 0, a = 0.5, f = 1, w = 0; for (let o = 0; o < oct; o++) { s += a * n(x * f + o * 17.3); w += a; a *= 0.5; f *= 2.07; } return s / w; };

// jolts: [[time, strength, dirX, dirY]]; level(t) 0..1 = how hard the wind is buffeting the operator
export function makeShake({ seed = 5, jolts = [], level = () => 0.2 } = {}) {
  const nY = noise1(seed), nP = noise1(seed + 1), nR = noise1(seed + 2), nX = noise1(seed + 3), nZ = noise1(seed + 4), nB = noise1(seed + 5);
  // a jolt: an instant kick, then a damped oscillation (~4 Hz, the arms catching the camera)
  const kick = (t) => {
    let y = 0, p = 0, r = 0;
    for (const [a, s, dx = 1, dy = 0.6] of jolts) {
      const d = t - a;
      if (d < 0 || d > 1.5) continue;
      const k = s * Math.exp(-d * 5) * Math.sin(d * 26 + 0.4) * Math.min(1, d * 60);
      y += k * dx * 0.03; p += k * dy * 0.025; r += k * 0.02 * (dx > 0 ? 1 : -1);
    }
    return [y, p, r];
  };
  // returns { yaw, pitch, roll (radians), off [x, y, z] metres }
  return (t) => {
    const L = level(t);
    // operator's breathing / balance drift: always there, small
    const drift = 0.006;
    // buffeting: faster and much larger in the gale, with irregular bursts (a gust envelope)
    const gust = 0.5 + 0.5 * fbm(nB, t * 0.7, 2) * 2;
    const buf = L * L * 0.035 * Math.max(0, gust);
    const yaw = drift * fbm(nY, t * 0.35, 3) + buf * fbm(nY, t * 4.3 + 50, 4);
    const pitch = drift * 0.8 * fbm(nP, t * 0.3, 3) + buf * 0.8 * fbm(nP, t * 5.1 + 50, 4);
    const roll = drift * 0.7 * fbm(nR, t * 0.25, 2) + buf * 0.6 * fbm(nR, t * 3.7 + 50, 3);
    const [jy, jp, jr] = kick(t);
    const s = 0.03 + L * 0.12;
    return { yaw: yaw + jy, pitch: pitch + jp, roll: roll + jr,
      off: [s * fbm(nX, t * 0.6, 3), s * 0.6 * fbm(nZ, t * 0.9 + 9, 3) - 0.03 * Math.abs(Math.sin(t * 3.4)) * L, s * fbm(nZ, t * 0.5, 3)] };
  };
}

// applies a shake sample to a camera aim: rotates the look point about the camera by yaw / pitch
export function shaken(pos, look, sk) {
  const d = [look[0] - pos[0], look[1] - pos[1], look[2] - pos[2]];
  const L = Math.hypot(...d), h = Math.hypot(d[0], d[2]);
  let az = Math.atan2(d[2], d[0]) + sk.yaw, el = Math.atan2(d[1], h) + sk.pitch;
  const p = pos.map((v, i) => v + sk.off[i]);
  return { pos: p, look: [p[0] + Math.cos(el) * Math.cos(az) * L, p[1] + Math.sin(el) * L, p[2] + Math.cos(el) * Math.sin(az) * L] };
}
