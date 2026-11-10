// A building front tearing off, simulated once with Rapier at build time and played back from the record, so every
// frame (and every separately rendered chunk) sees the same collapse.
//  · before tF everything stands (the scene sways it);
//  · at tF the ground-floor front ('gf': columns, shutter, sign) gives way, kicked toward the street, and the bay
//    above ('U1') becomes one rigid body hinged on its back-bottom edge, so it rotates out over the street;
//  · past `release` radians the hinge lets go, the bay flies free; once it has turned past `shatterAngle` and strikes the
//    ground or a hard collider it shatters into its wall blocks and slabs, each leaving with the velocity it had at its spot (v + ω × r).
// The ground shaking acts as a tilt of gravity (the pseudo-force of the accelerating ground).
import * as THREE from 'three';
import RAPIER from '/node_modules/@dimforge/rapier3d-compat/dist/rapier.mjs';
import { rng } from './kit.js';

let ready = null;
const init = () => (ready ??= RAPIER.init());

// pieces: [{ pos: Vector3, quat: Quaternion, half: [hx, hy, hz], part: 'U1'|'gf', kind }]  world, intact
// statics: [{ pos, quat, half, hard }]  hard ones (ground, the buildings across) shatter the bay on contact
export async function collapse({ pieces, statics, pivot, axis, tF, tEnd, release = 0.6, shatterAngle = 1.15, accel = () => [0, 0], seed = 3, hz = 120, gfKick = new THREE.Vector3(), density = 1.9 }) {
  await init();
  const R = rng(seed), world = new RAPIER.World({ x: 0, y: -9.81, z: 0 }), dt = 1 / 240;
  world.timestep = dt;
  const hard = new Set();
  for (const s of statics) {
    const b = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(s.pos.x, s.pos.y, s.pos.z).setRotation(s.quat));
    const c = world.createCollider(RAPIER.ColliderDesc.cuboid(...s.half).setFriction(0.8).setRestitution(0.05), b);
    if (s.hard) hard.add(c.handle);
  }
  const N = pieces.length, F = Math.ceil((tEnd - tF) * hz) + 1, rec = new Float32Array(N * F * 7);
  // per piece: which body carries it and its offset in that body (local pos/quat)
  const carrier = pieces.map(() => null);
  // collision groups (membership << 16 | filter): the ground-floor front that gave way never props up the bay, which
  // would otherwise sit on its broken columns; everything else meets everything
  const G_ALL = 0xffffffff, G_GF = (0x0002 << 16) | (0xffff & ~0x0004), G_BAY = (0x0004 << 16) | (0xffff & ~0x0002);
  const col = (h, b, lp, lq, p, g = G_ALL) => world.createCollider(RAPIER.ColliderDesc.cuboid(Math.max(0.02, h[0]), Math.max(0.02, h[1]), Math.max(0.02, h[2]))
    .setTranslation(lp.x, lp.y, lp.z).setRotation(lq).setDensity(p.kind === 'glass' ? 0.4 : density).setFriction(0.7).setRestitution(0.08).setCollisionGroups(g), b);

  // ground-floor front: loose bodies, kicked out and tumbling
  pieces.forEach((p, i) => {
    if (p.part !== 'gf') return;
    const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(p.pos.x, p.pos.y, p.pos.z).setRotation(p.quat)
      .setLinvel(gfKick.x * (0.6 + 0.8 * R()), gfKick.y * R(), gfKick.z * (0.6 + 0.8 * R())).setAngvel({ x: (R() - 0.5) * 2, y: (R() - 0.5), z: (R() - 0.5) * 2 }));
    col(p.half, b, new THREE.Vector3(), new THREE.Quaternion(), p, G_GF);
    carrier[i] = { b, lp: new THREE.Vector3(), lq: new THREE.Quaternion() };
  });
  // the bay: one body at the hinge, its blocks as colliders
  const bay = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(pivot.x, pivot.y, pivot.z).setAngularDamping(0.05).setCanSleep(false));
  const bayCols = [];
  pieces.forEach((p, i) => {
    if (p.part !== 'U1') return;
    const lp = p.pos.clone().sub(pivot), lq = p.quat.clone();
    bayCols.push(col(p.half, bay, lp, lq, p, G_BAY));
    carrier[i] = { b: bay, lp, lq };
  });
  const anchor = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(pivot.x, pivot.y, pivot.z));
  let hinge = world.createImpulseJoint(RAPIER.JointData.revolute({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 }, axis), anchor, bay, true);
  // a nudge so it starts to go even where the columns still touch (positive about the house's x: the top goes out)
  bay.setAngvel(axis.clone().multiplyScalar(0.25), true);

  const P = new THREE.Vector3(), Q = new THREE.Quaternion(), BQ = new THREE.Quaternion(), q0 = new THREE.Quaternion();
  let tRel = null, tImp = null, f = 0, t = tF, shattered = false;
  const write = () => {
    for (let i = 0; i < N; i++) {
      const c = carrier[i], o = (i * F + f) * 7;
      if (!c) { rec.set([pieces[i].pos.x, pieces[i].pos.y, pieces[i].pos.z, pieces[i].quat.x, pieces[i].quat.y, pieces[i].quat.z, pieces[i].quat.w], o); continue; }
      const tr = c.b.translation(), ro = c.b.rotation(); BQ.set(ro.x, ro.y, ro.z, ro.w);
      P.copy(c.lp).applyQuaternion(BQ).add(tr); Q.copy(BQ).multiply(c.lq);
      rec.set([P.x, P.y, P.z, Q.x, Q.y, Q.z, Q.w], o);
    }
  };
  const shatter = () => {
    shattered = true;
    const lv = bay.linvel(), av = bay.angvel(), tr = bay.translation(), ro = bay.rotation(); BQ.set(ro.x, ro.y, ro.z, ro.w);
    const W = new THREE.Vector3(av.x, av.y, av.z), com = bay.worldCom ? bay.worldCom() : tr, C = new THREE.Vector3(com.x, com.y, com.z);
    pieces.forEach((p, i) => {
      const c = carrier[i]; if (!c || c.b !== bay) return;
      P.copy(c.lp).applyQuaternion(BQ).add(tr); Q.copy(BQ).multiply(c.lq);
      const v = new THREE.Vector3().crossVectors(W, P.clone().sub(C)).add(lv);
      // the joints between blocks break with a jolt: some scatter, cracking open the bay
      v.x += (R() - 0.5) * 2.2; v.y += R() * 1.6; v.z += (R() - 0.5) * 2.2;
      const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(P.x, P.y, P.z).setRotation(Q).setLinvel(v.x, v.y, v.z)
        .setAngvel({ x: W.x + (R() - 0.5) * 3, y: W.y + (R() - 0.5) * 3, z: W.z + (R() - 0.5) * 3 }).setLinearDamping(0.02).setAngularDamping(0.2));
      col(p.half, b, new THREE.Vector3(), new THREE.Quaternion(), p);
      carrier[i] = { b, lp: new THREE.Vector3(), lq: new THREE.Quaternion() };
    });
    world.removeRigidBody(bay);
  };
  const angle = () => { const r = bay.rotation(); BQ.set(r.x, r.y, r.z, r.w); return 2 * Math.acos(Math.min(1, Math.abs(BQ.dot(q0)))); };
  const struck = () => {
    let hit = false;
    for (const c of bayCols) {
      world.contactPairsWith(c, (o) => { if (!hit && hard.has(o.handle)) world.contactPair(c, o, (m) => { if (m.numContacts() > 0) hit = true; }); });
      if (hit) return true;
    }
    return false;
  };

  write();
  const sub = Math.round(1 / (hz * dt));
  for (f = 1; f < F; f++) {
    for (let s = 0; s < sub; s++) {
      t += dt;
      const [ax, az] = accel(t); world.gravity = { x: -ax, y: -9.81, z: -az };
      world.step();
      if (hinge && angle() > release) { world.removeImpulseJoint(hinge, true); hinge = null; tRel = t; }
      if (!shattered && !hinge && ((angle() > shatterAngle && struck()) || t > tRel + 2.5)) { shatter(); tImp = t; }
    }
    write();
  }
  world.free();

  // playback: pose(i, t) → position + quaternion (slerped between recorded frames)
  const qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
  return {
    tF, tRel, tImp, hz, F, N,
    pose(i, tt, outP, outQ) {
      const x = Math.min(F - 1, Math.max(0, (tt - tF) * hz)), a = Math.floor(x), b = Math.min(F - 1, a + 1), k = x - a;
      const oa = (i * F + a) * 7, ob = (i * F + b) * 7;
      outP.set(rec[oa] + (rec[ob] - rec[oa]) * k, rec[oa + 1] + (rec[ob + 1] - rec[oa + 1]) * k, rec[oa + 2] + (rec[ob + 2] - rec[oa + 2]) * k);
      qa.set(rec[oa + 3], rec[oa + 4], rec[oa + 5], rec[oa + 6]); qb.set(rec[ob + 3], rec[ob + 4], rec[ob + 5], rec[ob + 6]);
      outQ.slerpQuaternions(qa, qb, k);
    },
    // speed of a piece at t (for dust and sparks on impact)
    speed(i, tt) {
      const x = Math.min(F - 2, Math.max(0, (tt - tF) * hz)), a = Math.floor(x), oa = (i * F + a) * 7, ob = oa + 7;
      return Math.hypot(rec[ob] - rec[oa], rec[ob + 1] - rec[oa + 1], rec[ob + 2] - rec[oa + 2]) * hz;
    },
  };
}
