// Interpenetration check for a shot, run at build time (it prints, it never changes the shot): samples the shot and
// reports every pair that overlaps — person ↔ person, person ↔ fixed object (tree trunk, pole, parked scooter, car),
// person ↔ moving block. A clean shot prints nothing, so a scene can keep the call in and stay quiet.
//  people: (t) → [{ name, pts: [Vector3] }]  (after update(t): hips and head, world space; r is the body's radius)
//  fixed:  [{ name, x, z, r, y0 = -1, y1 = 99 }]  vertical cylinders
//  blocks: (t) → [{ name, pos, quat, half }]  boxes (falling pieces) at t
import * as THREE from 'three';

export function checkClash({ update, people, fixed = [], blocks = () => [], t0 = 0, t1, dt = 0.1, r = 0.26, log = console.error }) {
  const seen = new Set(), out = [], L = new THREE.Vector3(), Qi = new THREE.Quaternion();
  const hit = (key, t, msg) => { if (seen.has(key)) return; seen.add(key); out.push({ t, msg }); log(`clash ${t.toFixed(1)}s ${msg}`); };
  for (let t = t0; t <= t1 + 1e-6; t += dt) {
    update(t);
    const P = people(t), B = blocks(t);
    for (let i = 0; i < P.length; i++) {
      for (const p of P[i].pts) {
        for (const f of fixed) if (p.y > (f.y0 ?? -1) && p.y < (f.y1 ?? 99) && Math.hypot(p.x - f.x, p.z - f.z) < f.r + r) hit(`${P[i].name}|${f.name}`, t, `${P[i].name} ↔ ${f.name}`);
        for (const b of B) {
          L.copy(p).sub(b.pos).applyQuaternion(Qi.copy(b.quat).invert());
          if (Math.abs(L.x) < b.half[0] + r * 0.5 && Math.abs(L.y) < b.half[1] + r * 0.5 && Math.abs(L.z) < b.half[2] + r * 0.5) hit(`${P[i].name}|${b.name}`, t, `${P[i].name} ↔ ${b.name}`);
        }
        for (let j = i + 1; j < P.length; j++) for (const q of P[j].pts) if (p.distanceTo(q) < 2 * r) hit(`${P[i].name}|${P[j].name}`, t, `${P[i].name} ↔ ${P[j].name}`);
      }
    }
  }
  return out;
}
