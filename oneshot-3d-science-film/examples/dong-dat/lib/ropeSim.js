// Overhead cables as Verlet ropes, simulated once at build time and played back from the record (so stills and every
// chunk of the video agree). Each rope hangs between two moving pins (pole arms, a house front) with its own slack;
// it is pushed out of moving boxes (the falling building's blocks) and the ground, and it snaps where a segment is
// stretched past `snap`: from then on the two halves hang from their own pins and whip down.
//  ropes: [{ a(t) → Vector3, b(t) → Vector3, n, slack, snap, r }]
//  boxes(t) → [{ pos, quat, half: [hx, hy, hz] }] at time t (world), ground(x, z) → height
// → { pts(i, t, out[]) → node positions (out filled with Vector3), cut(i, t) → index of the broken segment or -1,
//     events: [{ t, rope, k, pos }] }
import * as THREE from 'three';

export function simRopes({ ropes, boxes = () => [], ground = () => 0, tEnd, hz = 240, rec = 60, iters = 24, settle = 2.5 }) {
  const R = ropes.length, dt = 1 / hz, g = -9.81, F = Math.ceil(tEnd * rec) + 1;
  const S = ropes.map((rp) => {
    const n = rp.n ?? 40, A = rp.a(0), B = rp.b(0), L = A.distanceTo(B) * (rp.slack ?? 1.02) / n;
    const x = new Float32Array((n + 1) * 3), p = new Float32Array((n + 1) * 3);
    // start on a parabola with about the right sag so the settle is short
    const sag = Math.sqrt(Math.max(0, 3 / 8 * A.distanceTo(B) * (L * n - A.distanceTo(B))));
    for (let i = 0; i <= n; i++) { const u = i / n, q = A.clone().lerp(B, u); q.y -= sag * 4 * u * (1 - u); x.set([q.x, q.y, q.z], i * 3); }
    p.set(x);
    return { rp, n, L, x, p, cut: -1, tCut: Infinity, r: rp.r ?? 0.02, snap: rp.snap ?? 1.3, out: new Float32Array(F * (n + 1) * 3) };
  });
  const events = [], V = new THREE.Vector3(), Qi = new THREE.Quaternion();
  const step = (t, live) => {
    const bx = live ? boxes(t) : [];
    // a box's bounding sphere, so most nodes skip the exact test
    const bs = bx.map((b) => Math.hypot(...b.half));
    for (const s of S) {
      const { x, p, n } = s, A = s.rp.a(t), B = s.rp.b(t);
      // integrate (air drag ~1 %/step at 240 Hz is too much: keep it tiny so a cut end whips)
      for (let i = 0; i <= n; i++) {
        const o = i * 3, vx = x[o] - p[o], vy = x[o + 1] - p[o + 1], vz = x[o + 2] - p[o + 2];
        p[o] = x[o]; p[o + 1] = x[o + 1]; p[o + 2] = x[o + 2];
        const d = live ? 0.9985 : 0.97;
        x[o] += vx * d; x[o + 1] += vy * d + g * dt * dt; x[o + 2] += vz * d;
      }
      for (let it = 0; it < iters; it++) {
        // pins: the first node rides pin a unless the rope is cut at segment 0 (then it hangs from b only), likewise b
        x.set([A.x, A.y, A.z], 0); x.set([B.x, B.y, B.z], n * 3);
        for (let k = 0; k < n; k++) {
          if (k === s.cut) continue;
          const o = k * 3, q = o + 3, dx = x[q] - x[o], dy = x[q + 1] - x[o + 1], dz = x[q + 2] - x[o + 2];
          const l = Math.hypot(dx, dy, dz) || 1e-6, e = (l - s.L) / l * 0.5;
          const wa = k === 0 ? 0 : 1, wb = k === n - 1 ? 0 : 1, w = wa + wb || 1;
          x[o] += dx * e * 2 * wa / w; x[o + 1] += dy * e * 2 * wa / w; x[o + 2] += dz * e * 2 * wa / w;
          x[q] -= dx * e * 2 * wb / w; x[q + 1] -= dy * e * 2 * wb / w; x[q + 2] -= dz * e * 2 * wb / w;
        }
      }
      // collisions: boxes, then the ground (with friction so a fallen line lies still)
      for (let i = 1; i < n; i++) {
        const o = i * 3;
        V.set(x[o], x[o + 1], x[o + 2]);
        for (let j = 0; j < bx.length; j++) {
          const b = bx[j]; if (V.distanceToSquared(b.pos) > (bs[j] + s.r) ** 2) continue;
          Qi.copy(b.quat).invert(); const l = V.clone().sub(b.pos).applyQuaternion(Qi);
          const px = b.half[0] + s.r - Math.abs(l.x), py = b.half[1] + s.r - Math.abs(l.y), pz = b.half[2] + s.r - Math.abs(l.z);
          if (px <= 0 || py <= 0 || pz <= 0) continue;
          if (px < py && px < pz) l.x += Math.sign(l.x) * px; else if (py < pz) l.y += Math.sign(l.y) * py; else l.z += Math.sign(l.z) * pz;
          V.copy(l.applyQuaternion(b.quat).add(b.pos));
        }
        x[o] = V.x; x[o + 1] = V.y; x[o + 2] = V.z;
        const gy = ground(x[o], x[o + 2]) + s.r;
        if (x[o + 1] < gy) { x[o + 1] = gy; p[o] += (x[o] - p[o]) * 0.6; p[o + 2] += (x[o + 2] - p[o + 2]) * 0.6; p[o + 1] = gy; }
      }
      // snap: the worst-stretched segment past the limit breaks (power lines only once)
      if (live && s.cut < 0) {
        let worst = 0, wk = -1;
        for (let k = 0; k < n; k++) {
          const o = k * 3, q = o + 3, l = Math.hypot(x[q] - x[o], x[q + 1] - x[o + 1], x[q + 2] - x[o + 2]) / s.L;
          if (l > worst) { worst = l; wk = k; }
        }
        if (worst > s.snap) {
          s.cut = wk; s.tCut = t;
          events.push({ t, rope: S.indexOf(s), k: wk, pos: new THREE.Vector3(x[wk * 3], x[wk * 3 + 1], x[wk * 3 + 2]) });
        }
      }
      // a cut rope's free ends: release the pin so it falls from the other one
      if (s.cut === 0) { /* the a-end segment broke: node 0 still pinned, rest hangs from b */ }
    }
  };
  // settle the slack at the starting pins, then run the shot
  for (let u = 0; u < settle; u += dt) step(0, false);
  for (const s of S) s.p.set(s.x);
  let f = 0;
  const save = () => { for (const s of S) s.out.set(s.x, f * (s.n + 1) * 3); };
  save();
  const sub = Math.round(hz / rec);
  for (f = 1; f < F; f++) { for (let k = 0; k < sub; k++) step((f - 1) / rec + (k + 1) * dt, true); save(); }

  return {
    events,
    n: (i) => S[i].n,
    cut: (i, t) => (t >= S[i].tCut ? S[i].cut : -1),
    pts(i, t, out) {
      const s = S[i], x = Math.min(F - 1, Math.max(0, t * rec)), a = Math.floor(x), b = Math.min(F - 1, a + 1), k = x - a, m = (s.n + 1) * 3;
      for (let j = 0; j <= s.n; j++) {
        const oa = a * m + j * 3, ob = b * m + j * 3;
        (out[j] ??= new THREE.Vector3()).set(s.out[oa] + (s.out[ob] - s.out[oa]) * k, s.out[oa + 1] + (s.out[ob + 1] - s.out[oa + 1]) * k, s.out[oa + 2] + (s.out[ob + 2] - s.out[oa + 2]) * k);
      }
      return out;
    },
  };
}
