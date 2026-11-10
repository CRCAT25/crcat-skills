// Smooth camera paths: Catmull-Rom through keys [t, pos[3], look[3], fov], velocity zero at the first and last key
// so a shot starts and settles without a jolt, and never stops between keys. Tangents are limited per component
// (monotone, Fritsch–Carlson) so a fast descent never overshoots a key, e.g. below street level.
const hermite = (p0, p1, m0, m1, u) => {
  const u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * p1 + (u3 - u2) * m1;
};

export function camPath(keys) {
  const n = keys.length;
  const field = (k, i) => (k === 0 ? keys[i][1] : k === 1 ? keys[i][2] : [keys[i][3]]);
  // tangents in value per second
  const tan = (k, i, c) => {
    if (i === 0 || i === n - 1) return 0;
    const d0 = (field(k, i)[c] - field(k, i - 1)[c]) / (keys[i][0] - keys[i - 1][0]);
    const d1 = (field(k, i + 1)[c] - field(k, i)[c]) / (keys[i + 1][0] - keys[i][0]);
    if (d0 * d1 <= 0) return 0;
    const m = (field(k, i + 1)[c] - field(k, i - 1)[c]) / (keys[i + 1][0] - keys[i - 1][0]);
    return Math.sign(m) * Math.min(Math.abs(m), 3 * Math.abs(d0), 3 * Math.abs(d1));
  };
  return (t) => {
    if (t <= keys[0][0]) return { pos: keys[0][1], look: keys[0][2], fov: keys[0][3] };
    if (t >= keys[n - 1][0]) return { pos: keys[n - 1][1], look: keys[n - 1][2], fov: keys[n - 1][3] };
    let i = 0;
    while (t > keys[i + 1][0]) i++;
    const t0 = keys[i][0], h = keys[i + 1][0] - t0, u = (t - t0) / h;
    const at = (k, len) => Array.from({ length: len }, (_, c) => hermite(field(k, i)[c], field(k, i + 1)[c], tan(k, i, c) * h, tan(k, i + 1, c) * h, u));
    return { pos: at(0, 3), look: at(1, 3), fov: at(2, 1)[0] };
  };
}
