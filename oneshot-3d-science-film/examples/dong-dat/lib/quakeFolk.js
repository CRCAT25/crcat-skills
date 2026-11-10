// Residents caught in the quake: dan.js figures (Vietnamese city people, jointed, poses as pure functions of time)
// in panic poses, for the quake scenes that use the plain three.js scene fog instead of the plain's own.
//  calm  — (o.calm on any of them) walking, crossing or standing about until the quake is felt, then a blended stop and turn
//  run   — braced and swaying on the spot until t0, then running a→b (and on past b), some with both arms over the head
//  duck  — squatting with the arms wrapped over the head, rocking with the ground
//  brace — standing, feet wide, arms out for balance, looking up
//  down  — (run's o.down = { t, yaw }) struck by debris: they pitch forward onto the ground, lie face down, one arm out,
//          and only stir weakly (legs straight; seated on the ground by the posed body's lowest point)
// Seen at mid distance only: the faces are never the subject.
import * as THREE from 'three';
import { makeDan } from './dan.js';
import { smooth, clamp } from './kit.js';

export function makeFolk(scene, { seed = 7, env = null } = {}) {
  // dust: C.dustU.value 0…1 greys every person's clothes (set it as the collapse's dust settles)
  const C = { scene, env, propU: {}, PROP_HEAD: '', PROP_FOG: '#include <fog_fragment>', dustU: { value: 0 } };
  const D = makeDan(C, { seed });
  const acts = [], all = [], box = new THREE.Box3();
  D.group.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  const cast = (F) => F.root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  const opts = (o) => ({ hat: 'auto', mask: false, ...(o.person ?? {}), hold: 'none' });

  // arms over the head: upper arms raised forward-up, forearms folded back over the crown
  const cover = (F, k = 1) => F.arms.forEach((A, i) => {
    A.sh.rotation.set(-2.55 * k, 0, (i ? -1 : 1) * 0.35 * k); A.el.rotation.set(-1.75 * k, 0, 0); A.hd.rotation.set(0, 0, 0);
  });
  const sway = (F, t, k) => {
    F.hips.rotation.z = 0.06 * k * Math.sin(t * 5.3 + F.ph); F.torso.rotation.z = -0.08 * k * Math.sin(t * 5.3 + F.ph + 0.6);
    F.hips.position.x = 0.05 * k * Math.sin(t * 4.1 + F.ph);
  };
  const brace = (F, t, k = 1) => {
    D.rest(F);
    F.hips.position.y = 0.9; // feet planted wide: leg 0 hangs at +x, so a positive z swings its foot outward
    F.legs[0].hp.rotation.z = 0.11; F.legs[1].hp.rotation.z = -0.11;
    F.legs.forEach((L) => { L.kn.rotation.x = 0.25; L.hp.rotation.x = -0.12; L.an.rotation.x = -0.1; });
    // hands half out and forward, elbows bent, grabbing at the air (not a T: arms never go level)
    F.arms.forEach((A, i) => { A.sh.rotation.set(-0.55 - 0.15 * Math.sin(t * 4.7 + F.ph + i), 0, (i ? -1 : 1) * 0.42); A.el.rotation.x = -1.0; });
    F.torso.rotation.x = 0.15; F.head.rotation.x = -0.35;
    sway(F, t, k);
  };

  // pose A blended into pose B by k (joint angles and hips lerped): no pose ever snaps from one frame to the next
  const mix = (F, A, B, k) => {
    A(); if (k <= 0) return;
    const r = F.J.map((j) => j.rotation.toArray()), h = F.hips.position.toArray();
    B(); if (k >= 1) return;
    F.J.forEach((j, i) => { const a = r[i]; j.rotation.set(a[0] + (j.rotation.x - a[0]) * k, a[1] + (j.rotation.y - a[1]) * k, a[2] + (j.rotation.z - a[2]) * k); });
    F.hips.position.set(h[0] + (F.hips.position.x - h[0]) * k, h[1] + (F.hips.position.y - h[1]) * k, h[2] + (F.hips.position.z - h[2]) * k);
  };
  const turn = (a, b, k) => a + (Math.atan2(Math.sin(b - a), Math.cos(b - a))) * k;
  // the street before the quake is felt (o.calm = { tq, dir: [dx, dz], v }): people already on their way or standing
  // about as the camera rolls; at tq they stop dead, turn to where they will flee and brace
  const calmOf = (F, o, t0) => o.calm ? { tq: Math.min(o.calm.tq ?? 0.9 + 0.6 * ((F.ph * 3) % 1), t0 - 0.3), dir: o.calm.dir ?? null, v: o.calm.v ?? 1.25 + 0.2 * ((F.ph * 5) % 1) } : null;
  const idle = (F, t) => { D.rest(F); D.idle(F, t, { noProp: true }); };

  // face down on the ground, k = 0 → upright, 1 → flat; u = time since landing (the weak stirring)
  const lie = (F, k, u) => {
    D.rest(F);
    F.root.rotation.x = Math.PI / 2 * k;
    // legs nearly straight along the ground (bent knees lifted the shins into the air: read as a body stuck head-first)
    F.legs.forEach((L, i) => { L.hp.rotation.set(-0.08 * k * i, 0, (i ? -1 : 1) * 0.12 * k); L.kn.rotation.x = 0.08 * k + 0.12 * k * i; L.an.rotation.x = 1.1 * k; });
    const w = u > 0 ? 0.12 * Math.exp(-u / 4) * Math.sin(u * 2.1 + F.ph) : 0;
    F.arms[0].sh.rotation.set(-2.7 * k + w, 0, 0.25 * k); F.arms[0].el.rotation.x = -0.3 * k;
    F.arms[1].sh.rotation.set(-0.3 * k, 0, -0.35 * k); F.arms[1].el.rotation.x = -1.2 * k - w;
    F.head.rotation.set(-0.25 * k, 1.1 * k, 0); F.torso.rotation.x = 0.05 * k;
  };
  // path: { a: [x, z], via: [[x, z], …], b: [x, z], y(x, z) } — a polyline, run on past b along its last leg;
  // the heading looks ahead and behind along it, so corners are rounded
  function run(path, o = {}) {
    const F = D.person(opts(o)); cast(F); all.push(F); F.name = `run${all.length}`; F.root.rotation.order = 'YXZ';
    const P = [path.a, ...(path.via ?? []), path.b], seg = [];
    for (let i = 0, s0 = 0; i < P.length - 1; i++) { const l = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); seg.push({ s0, l, p: P[i], u: [(P[i + 1][0] - P[i][0]) / l, (P[i + 1][1] - P[i][1]) / l] }); s0 += l; }
    const along = (d) => { let k = 0; while (k < seg.length - 1 && d > seg[k].s0 + seg[k].l) k++; const S = seg[k], e = Math.max(0, d) - S.s0; return [S.p[0] + S.u[0] * e, S.p[1] + S.u[1] * e]; };
    const head = (d) => { const p = along(d + 0.9), q = along(d - 0.9); return Math.atan2(p[0] - q[0], p[1] - q[1]); };
    const [ax, az] = path.a;
    const v = o.v ?? 3.4 + 1.2 * ((F.ph * 7) % 1), t0 = o.t0 ?? 0, cov = o.cover ?? false, y = path.y ?? (() => 0);
    // a stumbling start: the speed builds over the first second
    const dist = (t) => { const u = Math.max(0, t - t0); return v * (u - (1 - Math.exp(-u * 1.5)) / 1.5); };
    const at = (t) => along(dist(t));
    F.at = at; F.down = o.down ?? null;
    const C = calmOf(F, o, t0), face = o.face ?? head(0);
    // strolling (dir) arrives at a exactly at tq; without dir they stand about at a
    const sYaw = C?.dir ? Math.atan2(C.dir[0], C.dir[1]) : face + 0.6 * Math.sin(F.ph * 4);
    const calm = (t) => {
      if (C.dir) { const s = C.v * (t - C.tq), cx = ax + C.dir[0] * s, cz = az + C.dir[1] * s; D.rest(F); D.walk(F, C.v * t, C.v, t); return [cx, cz]; }
      idle(F, t); return [ax, az];
    };
    F.at0 = (t) => (C && t < C.tq && C.dir ? [ax + C.dir[0] * C.v * (t - C.tq), az + C.dir[1] * C.v * (t - C.tq)] : at(t));
    acts.push((t) => {
      const u = t - t0;
      if (F.down && t >= F.down.t) {
        // thrown forward a little as they go down, then still
        const td = t - F.down.t, fall = Math.min(1, (td / 0.55) ** 2), [x0, z0] = at(F.down.t), yw = head(dist(F.down.t)) + (F.down.yaw ?? 0);
        const slide = 0.6 * (1 - Math.exp(-td * 4)), x = x0 + Math.sin(yw) * slide, z = z0 + Math.cos(yw) * slide;
        const bump = td > 0.55 ? 0.04 * Math.exp(-(td - 0.55) * 9) * Math.abs(Math.sin((td - 0.55) * 20)) : 0;
        lie(F, fall, td - 0.55);
        F.root.rotation.x += bump;
        // rest on the ground by the body's real lowest point (head, helmet, hands, toes), never a fixed lift
        F.root.position.set(x, y(x, z), z); F.root.rotation.y = yw; F.root.rotation.z = 0; F.root.visible = true;
        F.root.updateMatrixWorld(true); box.setFromObject(F.root);
        F.root.position.y += Math.max(0, y(x, z) + 0.004 - box.min.y); return;
      }
      // the whole root rotation is set every frame: a pitch left over from a later (lying) frame laid upright runners
      // flat and half into the road whenever frames were posed out of order (clash check, stills, render chunks)
      if (u < 0) {
        if (C && t < C.tq) {
          const [cx, cz] = calm(t);
          F.root.position.set(cx, y(cx, cz), cz); F.root.rotation.set(0, sYaw, 0);
        } else {
          // stop dead over 0.35 s, turn toward the way out over 0.7 s
          const k = C ? smooth(C.tq, C.tq + 0.35, t) : 1;
          mix(F, () => (C ? calm(C.tq) : null), () => brace(F, t, (o.shake ?? 1) * k), k);
          F.root.position.set(ax, y(ax, az), az); F.root.rotation.set(0, C ? turn(sYaw, face, smooth(C.tq, C.tq + 0.7, t)) : face, 0);
        }
        F.root.updateMatrixWorld(true); box.setFromObject(F.root); F.root.position.y += Math.max(0, F.root.position.y - box.min.y);
        F.root.visible = true; return;
      }
      const d = dist(t), [x, z] = along(d);
      D.rest(F); D.walk(F, d, v * smooth(0, 1, u) + 0.5, t, { lean: 0.12, arms: cov, look: o.look ?? 0 });
      if (cov) cover(F);
      F.root.position.set(x, y(x, z), z); F.root.rotation.set(0, head(d) + 0.05 * Math.sin(t * 3 + F.ph), 0);
      // the stride's lowest toe on the road, never through it
      F.root.updateMatrixWorld(true); box.setFromObject(F.root);
      F.root.position.y += Math.max(0, y(x, z) - box.min.y);
      F.root.visible = o.stop == null || d < o.stop;
    });
    return F;
  }
  function duck(x, z, ry = 0, o = {}) {
    const F = D.person(opts(o)); cast(F); all.push(F); F.name = `duck${all.length}`; const y = o.y ?? 0;
    const C = calmOf(F, o, o.t0 ?? 0.9);
    acts.push((t) => {
      // o.calm: standing about until the quake is felt; o.t0: braced on their feet (arms going up over the head) until they drop at t0
      if (o.t0 != null && t < o.t0) {
        const k = C ? smooth(C.tq, C.tq + 0.35, t) : 1;
        mix(F, () => idle(F, t), () => { brace(F, t, k); cover(F, smooth(o.t0 - 0.9, o.t0, t)); }, k);
        F.root.position.set(x, y, z); F.root.rotation.set(0, ry, 0); return;
      }
      D.rest(F); D.squat(F, t); cover(F); F.head.rotation.x = 0.5;
      // o.tight: folded right down, hands clasped on the back of the neck, elbows by the ears (seen up close indoors)
      if (o.tight) F.arms.forEach((A, i) => { A.sh.rotation.set(-1.75, 0, (i ? -1 : 1) * 0.55); A.el.rotation.set(-2.35, 0, 0); });
      if (o.t0 != null) F.hips.position.y += 0.5 * Math.exp(-(t - o.t0) * 9);
      F.torso.rotation.x = (o.tight ? 1.05 : 0.75) + 0.06 * Math.sin(t * 6.1 + F.ph); F.root.rotation.z = 0.04 * Math.sin(t * 5.2 + F.ph);
      F.root.position.set(x, y, z); F.root.rotation.y = ry;
    });
    return F;
  }
  function stand(x, z, ry = 0, o = {}) {
    const F = D.person(opts(o)); cast(F); all.push(F); F.name = `stand${all.length}`; const y = o.y ?? 0;
    const C = calmOf(F, o, o.cover ?? 9);
    acts.push((t) => {
      const k = C ? smooth(C.tq, C.tq + 0.35, t) : 1;
      mix(F, () => idle(F, t), () => { brace(F, t, (o.shake ?? 1) * k); if (o.cover) cover(F, smooth(o.cover, o.cover + 0.5, t)); }, k);
      F.root.position.set(x, y, z); F.root.rotation.y = ry;
    });
    return F;
  }
  const update = (t) => { for (const a of acts) a(t); };
  // hips and head of everyone on screen, world space (for lib/clash.js)
  const pts = () => all.filter((F) => F.root.visible).map((F) => { F.root.updateMatrixWorld(true); return { name: F.name, pts: [F.hips.getWorldPosition(new THREE.Vector3()), F.head.getWorldPosition(new THREE.Vector3())] }; });
  return { D, run, duck, stand, update, all, pts, dust: C.dustU, group: D.group, dispose: D.dispose, clamp };
}
