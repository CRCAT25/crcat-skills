// 14 s: a Hà Nội street of tube houses in midday light (photo materials, a real sky). The ground shakes harder and
// harder; people brace, then run. The transformer on the pole arcs blue-white; at 5.5 s the ground floor of the
// four-storey phở shop gives way and its whole front bay topples into the street (Rapier, simulated at build time),
// tearing down the overhead lines, which snap, whip down and spit sparks on the asphalt. The bay shatters on the road,
// a wall of dust rolls toward the camera. Handheld from the far pavement, backing away.
import * as THREE from 'three';
import { rng, softPoints, smooth } from '../lib/kit.js';
import * as Q from '../lib/quake.js';
import { camPath } from '../lib/cam.js';
import { makeShake, shaken } from '../lib/shake.js';
import { makeFolk } from '../lib/quakeFolk.js';
import { checkClash } from '../lib/clash.js';
import { pbr, boxUV, sky } from '../lib/pbr.js';
import { streetMats, makeHouse, mergeStatic, pieceMesh } from '../lib/tubeHouse.js';
import { collapse } from '../lib/collapseSim.js';
import { simRopes } from '../lib/ropeSim.js';
import { makePuffs } from '../lib/puffs.js';

const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const hsh = (x) => { const s = Math.sin(x * 127.1) * 43758.5453; return s - Math.floor(s); };
// ground height: road at 0, pavements and plots at 0.15
const GND = (x) => (Math.abs(x) > 4.02 ? 0.15 : 0);

export async function build({ renderer, W, H, dur = 14, opt = {} }) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(46, W / H, 0.05, 3000);
  const SK = await sky(renderer, scene, 'kloofendal_48d_partly_cloudy_puresky', { aim: [-0.75, 0.35], envI: 1 });
  const env = SK.env, sun = SK.sun.clone().normalize();
  // no scene.fog: with it three draws the photo sky black
  const M = Q.mats(env), MS = await streetMats(env);
  const [asph, pave, conc] = await Promise.all([
    pbr('asphalt_02', { env, size: 4, tint: 0xd8d8d8 }), pbr('brick_pavement', { env, size: 1.6 }), pbr('dirty_concrete', { env, size: 2.5 }),
  ]);

  const tF = 5.5, TEND = dur;
  const dl = new THREE.DirectionalLight(new THREE.Color(1, 0.93, 0.82), 3.0);
  dl.target.position.set(2, 0, -14); dl.position.copy(sun).multiplyScalar(90).add(dl.target.position);
  dl.castShadow = true; dl.shadow.mapSize.set(4096, 4096); dl.shadow.bias = -0.0004; dl.shadow.normalBias = 0.03;
  Object.assign(dl.shadow.camera, { left: -36, right: 36, top: 36, bottom: -36, near: 1, far: 220 });
  scene.add(dl, dl.target, new THREE.HemisphereLight(0xc4d0e0, 0x6a5c4c, 0.35));

  // ---------- ground: road, pavements with kerbs, the plots under the houses ----------
  const slab = (mat, sx, sy, sz, x, y, z) => {
    const g = new THREE.BoxGeometry(sx, sy, sz).translate(x, y, z); boxUV(g);
    const m = new THREE.Mesh(g, mat); m.receiveShadow = true; scene.add(m); return m;
  };
  slab(asph, 8.1, 0.2, 170, 0, -0.1, -40);
  for (const s of [-1, 1]) {
    slab(pave, 2.4, 0.15, 170, s * 5.3, 0.075, -40);
    slab(conc, 0.16, 0.17, 170, s * 4.08, 0.085, -40);
    slab(conc, 30, 0.15, 170, s * 21.5, 0.075, -40);
  }
  {
    const gs = []; for (let z = 30; z > -120; z -= 6) gs.push(new THREE.BoxGeometry(0.12, 0.006, 3).translate(0, 0.003, z));
    const m = new THREE.Mesh(Q.mergeList(gs), new THREE.MeshStandardMaterial({ color: 0xd8d4c8, roughness: 0.7, envMap: env }));
    m.receiveShadow = true; scene.add(m);
  }

  // ---------- the houses: right row facing −x, left row facing +x, a row across the far end ----------
  const R = rng(23), right = [], left = [], far = [];
  const pickSign = () => { let s; do s = Math.floor(R() * 10); while (s === 2); return s; };
  const house = (list, w, place, seed, o = {}) => {
    const h = makeHouse(MS, { w, D: 14, floors: 3 + Math.floor(R() * 4), seed, place, facade: Math.floor(R() * 9), sign: pickSign(), detail: place.z > -40 ? 1 : 0, ...o });
    list.push(h); return h;
  };
  let z = 14, n = 0;
  for (const w of [4.0, 3.6, 4.2, 3.8, 4.0, 4.0]) { z -= w; house(right, w, { x: 6.5, z, ry: -Math.PI / 2, y: 0.15 }, 100 + n++); }
  const CH = makeHouse(MS, { w: 4.4, D: 14, floors: 4, seed: 77, place: { x: 6.5, z: -14, ry: -Math.PI / 2, y: 0.15 }, facade: 1, sign: 2, split: true, detail: 1, flag: true });
  right.push(CH); z = -14;
  while (z > -92) { const w = 3.4 + R() * 1.2; z -= w; house(right, w, { x: 6.5, z, ry: -Math.PI / 2, y: 0.15 }, 100 + n++); }
  z = 14;
  while (z > -92) { const w = 3.4 + R() * 1.2; house(left, w, { x: -6.5, z, ry: Math.PI / 2, y: 0.15 }, 200 + n++); z -= w; }
  for (let x = -12; x < 12; x += 4.2) house(far, 4.2, { x, z: -96, ry: 0, y: 0.15 }, 300 + n++, { detail: 0 });
  const rightG = mergeStatic(MS, right), leftG = mergeStatic(MS, left), farG = mergeStatic(MS, far);
  scene.add(rightG, leftG, farG);
  // the rows rock on their own (the ground motion reaches them a beat apart)
  const jit = (t, s) => { const e = smooth(0.5, 4.5, t) * (1 - 0.5 * smooth(10, 14, t)); return e * (0.035 * Math.sin(t * 8.3 + s) + 0.018 * Math.sin(t * 13.7 + 2 * s)); };

  // ---------- the collapse ----------
  const hq = new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), -Math.PI / 2);
  const toW = (h, x, y, zz) => V3(x, y, zz).applyMatrix4(h.Mh);
  const qOf = (h) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(h.Mh));
  const pieces = CH.pieces.map((p) => ({ pos: p.c.clone().applyMatrix4(CH.Mh), quat: hq.clone(), half: p.half, part: p.part, kind: p.kind }));
  const statics = [
    { pos: V3(0, -0.5, -30), quat: new THREE.Quaternion(), half: [60, 0.5, 90], hard: true },
    { pos: V3(5.3, 0.075, -30), quat: new THREE.Quaternion(), half: [1.2, 0.075, 90], hard: true },
    { pos: V3(-5.3, 0.075, -30), quat: new THREE.Quaternion(), half: [1.2, 0.075, 90], hard: true },
    { pos: V3(21.5, 0.075, -30), quat: new THREE.Quaternion(), half: [15, 0.075, 90], hard: true },
  ];
  const hbox = (h, hard, sh = 0.15) => ({ pos: toW(h, h.w / 2, h.H / 2, -h.D / 2), quat: qOf(h), half: [h.w / 2 - sh, h.H / 2 + 0.5, h.D / 2], hard });
  for (const h of [...right, ...left]) { if (h === CH) continue; const c = toW(h, h.w / 2, 0, 0); if (c.z > -40 && c.z < 10) statics.push(hbox(h, true)); }
  // the bay's real extent (its slab dips under the floor line, its back wall sits past the split): hinge on its back-bottom edge
  const UB = CH.pieces.filter((p) => p.part === "U1"), U1y = Math.min(...UB.map((p) => p.c.y - p.half[1])), U1z = Math.min(...UB.map((p) => p.c.z - p.half[2]));
  {
    const z0 = U1z - 0.12, d = (CH.D + z0) / 2;
    statics.push({ pos: toW(CH, CH.w / 2, CH.H / 2, z0 - d), quat: hq.clone(), half: [CH.w / 2, CH.H / 2 + 0.5, d], hard: false });
  }
  const pivot = toW(CH, CH.w / 2, U1y, U1z);
  const accel = (t) => [3.2 * Math.sin(t * 8.2) + 1.4 * Math.sin(t * 13.1 + 1), 1.1 * Math.sin(t * 6.3 + 2)];
  const col = await collapse({ pieces, statics, pivot, axis: V3(0, 0, 1), tF, tEnd: TEND, accel, seed: 9, gfKick: V3(-2.5, 1, 0) });
  const tRel = col.tRel ?? tF + 1, tImp = col.tImp ?? tF + 2;
  console.error(`q_pho2 collapse tRel ${tRel?.toFixed(2)} tImp ${tImp?.toFixed(2)}, sun ${sun.toArray().map((v) => v.toFixed(2))}`);
  const PM = CH.pieces.map((p) => { const m = pieceMesh(MS, p); scene.add(m); return m; });
  const P_ = V3(), Q_ = new THREE.Quaternion();
  const poseW = (i, t, P, Qq) => { col.pose(i, t, P, Qq); if (t < tF) P.x += jit(t, 0) * (1 - smooth(tF - 0.4, tF, t)); };

  // ---------- poles: two carrying the simulated span, two beyond ----------
  const PH = 9, POLES = [[4.5, -3], [4.5, -22], [4.5, -41], [4.5, 17]];
  const poles = POLES.map(([x, zz], k) => { const p = Q.makePole(M, { h: PH, seed: 40 + k }); p.group.position.set(x, 0.15, zz); scene.add(p.group); return p; });
  const pm4 = new THREE.Matrix4(), pq = new THREE.Quaternion(), pe = new THREE.Euler();
  const poleXf = (k, t, out = new THREE.Matrix4()) => {
    const e = smooth(0.8, 4.5, t) * (1 - 0.4 * smooth(10, 14, t)) + 0.15;
    let rz = e * (0.03 * Math.sin(t * 5.4 + k * 1.7) + 0.015 * Math.sin(t * 10.3 + 1 + k));
    const rx = e * (0.025 * Math.sin(t * 4.7 + 2 + k) + 0.01 * Math.sin(t * 9.1 + k));
    if (k === 0) rz -= 0.07 * smooth(tF + 0.3, tF + 1.6, t); // the house drops yank it over
    pe.set(rx, 0, rz); pq.setFromEuler(pe);
    return out.compose(V3(POLES[k][0], 0.15, POLES[k][1]), pq, V3(1, 1, 1));
  };
  const polePt = (k, t, lx, ly, lz = 0) => V3(lx, ly, lz).applyMatrix4(poleXf(k, t, pm4));

  // ---------- overhead lines: Verlet ropes pushed by the falling bay ----------
  const front = CH.pieces.map((p, i) => ({ p, i })).filter(({ p }) => p.part === 'U1' && p.kind === 'wall' && p.c.z > -0.25);
  const nearest = (y, xs) => front.reduce((b, f) => { const d = Math.abs(f.p.c.y - y) + Math.abs(f.p.c.x - xs); return !b || d < b.d ? { ...f, d } : b; }, null);
  const att = [nearest(9.6, 0.6), nearest(12.8, 3.8)];
  const attPt = (a, t) => { poseW(a.i, t, P_, Q_); return V3(0, 0, 0.13).applyQuaternion(Q_).add(P_); };
  const ropes = [];
  for (const lx of [-0.75, -0.25, 0.25, 0.75]) ropes.push({ a: (t) => polePt(0, t, lx, PH - 0.55), b: (t) => polePt(1, t, lx, PH - 0.55), n: 48, slack: 1.02, snap: 1.15, r: 0.014, kind: 'power' });
  for (let k = 0; k < 6; k++) { const lx = -0.7 + k * 0.28; ropes.push({ a: (t) => polePt(0, t, lx, PH - 1.55), b: (t) => polePt(1, t, lx, PH - 1.55), n: 48, slack: 1.035 + 0.01 * (k % 3), snap: 1.3, r: 0.009, kind: 'tel' }); }
  for (const [j, a] of att.entries()) ropes.push({ a: (t) => polePt(0, t, 0.6 - 1.2 * j, PH - 1.6), b: (t) => attPt(a, t), n: 30, slack: 1.03, snap: 1.22, r: 0.008, kind: 'drop' });
  const big = CH.pieces.map((p, i) => i).filter((i) => CH.pieces[i].part === 'U1' && Math.max(...CH.pieces[i].half) > 0.45);
  const RS = simRopes({
    ropes, tEnd: TEND, ground: (x) => GND(x),
    boxes: (t) => (t < tF ? [] : big.map((i) => { const P = V3(), Qq = new THREE.Quaternion(); col.pose(i, t, P, Qq); return { pos: P, quat: Qq, half: CH.pieces[i].half }; })),
  });
  console.log(`q_pho2 snaps ${RS.events.map((e) => `${e.rope}@${e.t.toFixed(2)}`).join(' ')}`);
  const cableMat = M.cable, ropeBuf = ropes.map(() => []);
  const cables = new THREE.Mesh(new THREE.BufferGeometry(), cableMat); cables.castShadow = true; scene.add(cables);
  const tube = (pts, r, seg) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, r, 5, false);
  const span = (A, B, sag, r) => { const pts = []; for (let i = 0; i <= 14; i++) { const u = i / 14, q = A.clone().lerp(B, u); q.y -= sag * 4 * u * (1 - u); pts.push(q); } return tube(pts, r, 28); };
  const OUTER = [[0, 3], [1, 2]];
  const buildCables = (t) => {
    const gs = [];
    ropes.forEach((rp, i) => {
      const pts = RS.pts(i, t, ropeBuf[i]), c = RS.cut(i, t);
      if (c < 0) gs.push(tube(pts, rp.r, rp.n * 2));
      else { if (c >= 1) gs.push(tube(pts.slice(0, c + 1), rp.r, (c + 1) * 2)); if (rp.n - c - 1 >= 1) gs.push(tube(pts.slice(c + 1), rp.r, (rp.n - c) * 2)); }
    });
    // the spans beyond, and the next poles' lines
    for (const [a, b] of OUTER) {
      for (const lx of [-0.75, -0.25, 0.25, 0.75]) gs.push(span(polePt(a, t, lx, PH - 0.55), polePt(b, t, lx, PH - 0.55), 0.45, 0.014));
      for (let k = 0; k < 6; k++) { const lx = -0.7 + k * 0.28; gs.push(span(polePt(a, t, lx, PH - 1.55), polePt(b, t, lx, PH - 1.55), 0.7 + 0.12 * (k % 3), 0.009)); }
    }
    cables.geometry.dispose(); cables.geometry = Q.mergeList(gs.map((g) => g.index ? g.toNonIndexed() : g));
  };
  // a tangle of telecom bundles on the left side (a static pole across the street)
  {
    const lp = Q.makePole(M, { h: 8.4, seed: 51 }); lp.group.position.set(-4.5, 0.15, -12); lp.group.rotation.y = Math.PI; scene.add(lp.group);
    const gs = [...Q.cablesBetween(V3(-4.5, 7.2, -12), V3(-4.5, 7.4, 8), { n: 10, sag: 0.8, seed: 3, spread: 0.6 }), ...Q.cablesBetween(V3(-4.5, 7.2, -12), V3(-4.5, 7.0, -34), { n: 10, sag: 0.8, seed: 4, spread: 0.6 })];
    const m = new THREE.Mesh(Q.mergeList(gs), cableMat); m.castShadow = true; scene.add(m);
  }

  // ---------- arcs and sparks ----------
  const TR = [0.12, PH - 2.55, 0.36];
  const ARCS = [[4.2, 0.4, { tr: 1 }], [4.62, 0.3, { tr: 1 }]];
  for (const e of RS.events) if (ropes[e.rope].kind !== 'tel') ARCS.push([e.t, 0.3, { p: e.pos.clone() }]);
  // a snapped power line lies on the road and keeps spitting at its broken end
  for (const e of RS.events) {
    if (ropes[e.rope].kind !== 'power') continue;
    const pts = RS.pts(e.rope, e.t + 1.2, []), a = pts[e.k], b = pts[Math.min(pts.length - 1, e.k + 1)], end = (a.y < b.y ? a : b).clone();
    end.y = GND(end.x) + 0.03;
    for (const d of [1.2, 2.3, 3.6, 4.4]) if (e.t + d < TEND) ARCS.push([e.t + d, 0.45, { p: end }]);
  }
  const arcAt = (o, t) => (o.tr ? polePt(0, t, ...TR) : o.p);
  const arcI = (t) => { let s = 0; for (const [a, d] of ARCS) { const u = t - a; if (u >= 0 && u <= d) s += (0.35 + 0.65 * hsh(Math.floor(t * 60) + a * 7)) * Math.pow(1 - u / d, 0.5); } return Math.min(1.2, s); };
  const arcL = new THREE.PointLight(0xbcd6ff, 0, 30, 2); scene.add(arcL);
  const glow = softPoints({ count: 1, sizeAtten: true, additive: true, place: () => ({ p: [0, -100, 0], s: 0.6, c: [0.75, 0.85, 1] }) });
  scene.add(glow);
  const RK = rng(61), spk = [];
  for (const [a, d, o] of ARCS) {
    const N = o.tr ? 140 : 70;
    for (let i = 0; i < N; i++) {
      const sa = a + RK() * d * 0.8, th = RK() * Math.PI * 2, sp = 1.5 + RK() * 4.5, up = o.tr ? RK() * 2 - 0.3 : RK() * 2.6;
      spk.push({ a: sa, o: arcAt(o, sa).clone(), v: V3(Math.cos(th) * sp, up, Math.sin(th) * sp), life: 0.35 + RK() * 0.9 });
    }
  }
  const sparks = softPoints({ count: spk.length, sizeAtten: true, additive: true, place: () => ({ p: [0, -100, 0], s: 0.035, c: [0, 0, 0] }) });
  scene.add(sparks);

  // ---------- debris: the bay's burst, glass, plaster spall while it shakes ----------
  const RD = rng(71), G = -9.81;
  // the house fronts stop what flies at them (|x| > 6.3 is solid, but for the phở bay's open gap, whose side walls are
  // the neighbours'): stepped at 120 Hz, a chunk that runs into a wall bounces back off it with a third of its speed.
  // segs: [{ u, x, z, vx, vz }] — the flight's straight pieces in plan; flyXZ(c, u) → [x, z] along it
  const WALL = 6.3, open = (x, z) => x > 0 && z > -14.2 && z < -9.4, solid = (x, z) => Math.abs(x) > WALL && !open(x, z);
  const flyXZ = (c, u) => { let k = c.segs.length - 1; while (k > 0 && c.segs[k].u > u) k--; const S = c.segs[k], w = u - S.u; return [S.x + S.vx * w, S.z + S.vz * w]; };
  const fly = (o, v, td, s) => {
    if (solid(o.x, o.z)) o.x = Math.sign(o.x) * (WALL - 0.05);
    const segs = [{ u: 0, x: o.x, z: o.z, vx: v.x, vz: v.z }];
    let u = 0, x = o.x, y = o.y, zz = o.z;
    while (u < 6) {
      u += 1 / 120; const S = segs[segs.length - 1], w = u - S.u, nx = S.x + S.vx * w, nz = S.z + S.vz * w;
      if (solid(nx, nz)) {
        // hit: which face — a front if it came from the street side, else a gap's side wall
        const fx = Math.abs(x) <= WALL, e = 0.12 * s;
        if (fx) segs.push({ u, x: Math.sign(nx) * (WALL - e), z: zz, vx: -S.vx * 0.35, vz: S.vz * 0.6 });
        else segs.push({ u, x, z: zz > -11.8 ? -9.4 - e : -14.2 + e, vx: S.vx * 0.6, vz: -S.vz * 0.35 });
        [x, zz] = flyXZ({ segs }, u);
      } else { x = nx; zz = nz; }
      y = o.y + v.y * u + 0.5 * G * u * u; if (y < GND(x) + s * 0.3 && v.y + G * u < 0) break;
    }
    const L = segs[segs.length - 1];
    return { o, v, td, s, segs, vL: [L.vx, L.vz], uL: u, L: V3(x, GND(x) + s * 0.3, zz), vb: Math.min(1.8, 0.22 * Math.abs(v.y + G * u)), ax: V3(RD() - 0.5, RD() - 0.5, RD() - 0.5).normalize(), w: 4 + RD() * 10, ph: RD() * 6 };
  };
  const C = V3(); { let k = 0; CH.pieces.forEach((p, i) => { if (p.part !== 'U1') return; col.pose(i, tImp, P_, Q_); C.add(P_); k++; }); C.multiplyScalar(1 / k); }
  const U1 = CH.pieces.map((p, i) => i).filter((i) => CH.pieces[i].part === 'U1');
  const burst = [], glassF = [], spall = [];
  for (let k = 0; k < 520; k++) {
    const i = U1[Math.floor(RD() * U1.length)], td = tImp + RD() * 0.5, h = CH.pieces[i].half;
    col.pose(i, td, P_, Q_);
    const o = V3((RD() - 0.5) * 2 * h[0], (RD() - 0.5) * 2 * h[1], (RD() - 0.5) * 2 * h[2]).applyQuaternion(Q_).add(P_); o.y = Math.max(o.y, 0.2);
    const d = V3(o.x - C.x, 0, o.z - C.z); if (d.lengthSq() < 0.01) d.set(RD() - 0.5, 0, RD() - 0.5); d.normalize();
    const sp = 1.5 + RD() * RD() * 7;
    burst.push(fly(o, V3(d.x * sp + (RD() - 0.5) * 2, 1 + RD() * 4.5, d.z * sp + (RD() - 0.5) * 2), td, 0.5 + RD() * 1.1));
  }
  // the ground-floor front's own crumbs when it gives way
  for (let k = 0; k < 90; k++) {
    const o = V3(6.2 + RD() * 0.4, 0.4 + RD() * 3.2, -14 + RD() * 4.4);
    burst.push(fly(o, V3(-1 - RD() * 3, RD() * 1.5, (RD() - 0.5) * 2), tF + RD() * 0.4, 0.4 + RD() * 0.7));
  }
  const glassP = CH.pieces.map((p, i) => i).filter((i) => CH.pieces[i].kind === 'glass');
  for (let k = 0; k < 180; k++) {
    const i = glassP[Math.floor(RD() * glassP.length)], td = (k < 40 ? tRel : tImp) + RD() * 0.3;
    col.pose(i, td, P_, Q_);
    const o = V3((RD() - 0.5) * 1.6, (RD() - 0.5) * 2.2, 0).applyQuaternion(Q_).add(P_); o.y = Math.max(o.y, 0.2);
    glassF.push(fly(o, V3((RD() - 0.5) * 5 - 1.5, RD() * 3, (RD() - 0.5) * 5), td, 0.5 + RD() * 0.8));
  }
  for (let k = 0; k < 70; k++) {
    const s = RD() < 0.6 ? 1 : -1, zz = -30 + RD() * 34, td = 2.5 + RD() * 3;
    if (s > 0 && zz > -14.2 && zz < -9.4) continue;
    const o = V3(s * (6.3 - RD() * 0.5), 4 + RD() * 10, zz);
    spall.push(fly(o, V3(-s * (0.3 + RD()), 0, (RD() - 0.5) * 0.4), td, 0.6 + RD() * 0.8));
  }
  // each chunk comes to rest with its own lowest point on the ground (its resting turn, its own shape and size)
  const seat = (geo, list) => {
    const pa = geo.attributes.position, v = V3(), q = new THREE.Quaternion();
    for (const c of list) {
      q.setFromAxisAngle(c.ax, c.ph + c.w * (c.uL + 0.15)); let lo = Infinity;
      for (let i = 0; i < pa.count; i++) lo = Math.min(lo, v.fromBufferAttribute(pa, i).applyQuaternion(q).y);
      c.L.y = GND(c.L.x) - lo * c.s; c.vb = Math.min(c.vb, 0.9);
    }
    return list;
  };
  const inst = (geo, mat, list) => { seat(geo, list); const m = new THREE.InstancedMesh(geo, mat, list.length); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return { m, list }; };
  const cg = [Q.chunkGeo(1, 0.34, 0.22, 0.28), Q.chunkGeo(2, 0.24, 0.17, 0.3), Q.chunkGeo(3, 0.5, 0.3, 0.42)].map((g) => boxUV(g));
  const DEB = [
    inst(cg[0], MS.conc, burst.filter((_, k) => k % 3 === 0)), inst(cg[1], MS.brick, burst.filter((_, k) => k % 3 === 1)), inst(cg[2], MS.facade[1], burst.filter((_, k) => k % 3 === 2)),
    inst(new THREE.BoxGeometry(0.16, 0.006, 0.12), MS.glass, glassF), inst(boxUV(new THREE.BoxGeometry(0.3, 0.025, 0.22)), MS.facade[0], spall),
  ];
  const dm4 = new THREE.Matrix4(), dq = new THREE.Quaternion(), dv = V3(), dsc = V3();
  // contact shade under every chunk once it lies on the road (the dust light is too flat for its own shadow to show)
  const blobT = (() => {
    const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), gr = x.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(0.45, 'rgba(0,0,0,0.7)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(cv);
  })();
  const BLOB = DEB.slice(0, 3).flatMap(({ list }, j) => list.map((c) => ({ c, r: [0.75, 0.65, 1.0][j] * c.s })));
  const blobM = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ map: blobT, color: 0x000000, transparent: true, opacity: 0.85, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), BLOB.length);
  blobM.frustumCulled = false; blobM.renderOrder = 1; scene.add(blobM);
  const debAt = (c, t) => {
    const u = t - c.td;
    if (u < 0) return false;
    if (u < c.uL) { const [x, z] = flyXZ(c, u); dv.set(x, c.o.y + c.v.y * u + 0.5 * G * u * u, z); }
    else { const w = u - c.uL, sl = (1 - Math.exp(-w * 5)) * 0.06; dv.set(c.L.x + c.vL[0] * sl, c.L.y + Math.max(0, c.vb * w - 4.9 * w * w), c.L.z + c.vL[1] * sl); }
    dq.setFromAxisAngle(c.ax, c.ph + c.w * (u < c.uL ? u : c.uL + 0.15 * (1 - Math.exp(-(u - c.uL) * 6))));
    return true;
  };

  // ---------- dust ----------
  const RP = rng(81), puffs = [];
  for (let k = 0; k < 18; k++) puffs.push({ o: [6.0 - RP() * 0.8, 0.5 + RP() * 3, -14 + RP() * 4.4], v: [-2.5 - RP() * 2, 0.4 + RP(), (RP() - 0.5) * 2], t0: tF + RP() * 0.5, s0: 1.2, s1: 4 + RP() * 2, a: 0.5, life: 5, dark: 0.35 });
  for (let ts = tRel - 0.3; ts < tImp; ts += 0.07) for (let j = 0; j < 3; j++) {
    const i = big[Math.floor(RP() * big.length)]; col.pose(i, ts, P_, Q_);
    puffs.push({ o: [P_.x, P_.y, P_.z], v: [(RP() - 0.5), 0.3, (RP() - 0.5)], t0: ts, s0: 0.8, s1: 3, a: 0.22, life: 3, rise: 0.1, dark: 0.25 });
  }
  U1.forEach((i, k) => {
    if (k % 2) return; col.pose(i, tImp + 0.05, P_, Q_);
    const d = V3(P_.x - C.x, 0, P_.z - C.z).normalize(), sp = 3 + RP() * 5;
    puffs.push({ o: [P_.x, Math.max(0.5, P_.y), P_.z], v: [d.x * sp, 1 + RP() * 3, d.z * sp], t0: tImp + RP() * 0.25, s0: 1.5, s1: 5 + RP() * 3, a: 0.55, k: 1.4, life: 7, rise: 0.3, dark: 0.4 });
  });
  // the gravity current: a low, dense front that rolls down the street toward the camera
  for (let k = 0; k < 40; k++) puffs.push({ o: [C.x + (RP() - 0.5) * 9, 0.8 + RP() * 1.5, C.z + (RP() - 0.5) * 6], v: [(RP() - 0.5) * 3, 0.3 + RP() * 0.6, 3 + RP() * 2.5], t0: tImp + 0.1 + RP() * 0.6, s0: 2, s1: 7 + RP() * 4, a: 0.26, k: 0.32, life: 8, rise: 0.12, dark: 0.45 });
  for (const c of spall) if (RP() < 0.4) puffs.push({ o: [c.o.x, c.o.y, c.o.z], v: [c.v.x, -0.5, 0], t0: c.td, s0: 0.3, s1: 1.4, a: 0.25, life: 2.5, rise: 0.05, dark: 0.2 });
  const DP = makePuffs({ list: puffs, sun, sunCol: [1.15, 1.05, 0.92], amb: [0.5, 0.49, 0.47], fogD: 0.002 });
  scene.add(DP.mesh);

  // ---------- trees, scooters, cars ----------
  // on the curb side of the sidewalk (balconies reach 1 m out of the fronts at ±6.5), crowns kept out of the balconies,
  // the shop signs and the cable run the way the city prunes them
  const side = (sg) => [
    { min: [sg > 0 ? 3.6 : -5.2, 5.9, -99], max: [sg > 0 ? 5.2 : -3.6, 99, 99] },
    { min: [sg > 0 ? 5.3 : -99, 3.5, -99], max: [sg > 0 ? 99 : -5.3, 99, 99] },
    { min: [sg > 0 ? 6.1 : -99, 2.1, -99], max: [sg > 0 ? 99 : -6.1, 3.6, 99] },
  ];
  const trees = [[-4.75, 2.5, 1.2], [-4.75, -24, 1.15], [-4.75, -38, 1.15], [-4.75, -52, 1.1], [4.75, -30, 1.15], [4.75, -46, 1.1]].map(([x, zz, s], k) => {
    const T = Q.makeStreetTree(M, { seed: 90 + k, trunkH: 3.0, r0: 0.19, nLeaf: 42000, leafS: 0.12, spread: 0.42, toward: V3(-Math.sign(x) * 0.9, 0, 0), plateR: 0.52, clip: Q.crownClip(side(Math.sign(x)), V3(x, 0.15, zz), s) });
    T.group.position.set(x, 0.15, zz); T.group.scale.setScalar(s); scene.add(T.group); return T;
  });
  const folk = makeFolk(scene, { seed: 13, env }), D = folk.D;
  const scoot = [];
  const RV = rng(91);
  for (const [x, zz] of [[5.2, 2.2], [5.2, 1.0], [5.2, -0.2], [5.2, -5.6], [5.2, -6.8], [5.2, -8.0], [5.2, -16.5], [5.2, -17.7], [5.2, -25.5], [5.2, -26.7],
    [-5.2, -1.5], [-5.2, -2.7], [-5.2, -8.4], [-5.2, -9.6], [-5.2, -18.5], [-5.2, -19.8], [-5.2, -29]]) {
    const S = D.scooter({ rider: null }); S.root.position.set(x, 0.15, zz);
    const ry = (x > 0 ? -1 : 1) * Math.PI / 2 + (RV() - 0.5) * 0.3; S.root.rotation.y = ry;
    S.root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    scoot.push({ S, ry, tip: RV() < 0.45 ? 2.2 + RV() * 4 : Infinity, dir: RV() < 0.5 ? 1 : -1 });
  }
  const cars = [[-2.4, -22, 0], [-2.5, -30, 0], [2.2, -40, Math.PI]];
  for (const [x, zz, ry] of cars) {
    const Cr = D.car({}); Cr.root.position.set(x, 0, zz); Cr.root.rotation.y = ry;
    Cr.root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  }

  // ---------- people ----------
  const Y = (x) => GND(x);
  const RUN = [];
  // everyone runs on the road (the sidewalks are full of parked scooters, poles and trunks), on lanes far enough apart
  // that no two meet: right side x 2.6–3.7 towards the camera (a faster one never behind a slower one in its lane), left x −3.8 away from it (clear of the parked cars)
  // the camera rolls on an ordinary street: everyone is already walking, crossing or standing about (calm.dir null),
  // stops dead when the shaking is felt, turns to the way out, braces, then runs
  [[3.7, -19, 1.4, 3.8, [0, 1]], [2.6, -22.5, 1.7, 4.2, [0, -1]], [3.3, -26, 1.2, 3.6, null], [3.6, -7.2, 2.2, 3.8, [0.08, -1]], [3.0, -4.0, 2.6, 4.2, [0, -1]]].forEach(([x, zz, t0, v, dir], i) =>
    RUN.push(folk.run({ a: [x, zz], b: [x - 0.2, zz + 10], y: Y }, { t0, v, cover: i % 2 === 0, stop: 17 - zz, calm: { dir } })));
  [[-3.8, -4, 1.6, [0, -1]], [-3.85, -6.5, 2.0, [0, 1]], [-3.8, -12, 1.8, [0, -1]], [-3.85, -16, 2.4, null]].forEach(([x, zz, t0, dir], i) =>
    RUN.push(folk.run({ a: [x, zz], b: [x, zz - 10], y: Y }, { t0, v: 3.2 + 0.4 * (i % 2), cover: i % 2 === 1, calm: { dir } })));
  [[1.4, -18, 2.0, [1, 0.15]], [-0.6, -26, 2.3, [0, -1]], [2.0, -30, 2.6, [-1, -0.1]], [0.2, -15, 3.2, null]].forEach(([x, zz, t0, dir]) =>
    RUN.push(folk.run({ a: [x, zz], b: [x * 0.6, zz + 10], y: Y }, { t0, v: 4.2, calm: { dir } })));
  // two out of the phở shop as the ground floor goes: through the gap between the parked scooters, then down the road
  RUN.push(folk.run({ a: [6.2, -12.2], via: [[2.6, -11.0]], b: [2.3, -2.0], y: Y }, { t0: tF - 1.0, v: 4.6, cover: true, calm: {} }));
  RUN.push(folk.run({ a: [6.0, -10.6], via: [[3.6, -9.8]], b: [3.4, -0.5], y: Y }, { t0: tF - 0.8, v: 4.3, calm: {} }));
  // anyone a moving block reaches (chest-high box test against every falling piece) goes down where it hit them
  {
    const L = V3(), Qi = new THREE.Quaternion(), P0 = V3();
    for (const F of RUN) {
      for (let t = tF; t < TEND && !F.down; t += 1 / 30) {
        const [x, z] = F.at(t);
        for (let i = 0; i < CH.pieces.length && !F.down; i++) {
          col.pose(i, t, P_, Q_); col.pose(i, t - 0.06, P0, Qi);
          if (P_.distanceTo(P0) < 0.08) continue;
          const h = CH.pieces[i].half; L.set(x, Y(x) + 1.0, z).sub(P_).applyQuaternion(Qi.copy(Q_).invert());
          if (Math.abs(L.x) < h[0] + 0.3 && Math.abs(L.y) < h[1] + 0.7 && Math.abs(L.z) < h[2] + 0.3) F.down = { t, yaw: 0 };
        }
      }
      if (F.down) console.error('struck', F.at(F.down.t).map((v) => v.toFixed(1)).join(','), F.down.t.toFixed(2));
    }
  }
  folk.duck(-6.1, -5.2, 0.6, { y: 0.15, t0: 2.6, calm: {} }); folk.duck(-5.9, -21, -0.4, { y: 0.15, t0: 3.0, calm: {} });
  folk.stand(-5.7, -33, 2.4, { y: 0.15, cover: 3.2, calm: {} });

  // ---------- camera ----------
  const path = camPath([
    // walking in on the PHỞ house so its bay fills a third of the frame when it goes, then backing off from the cloud
    [0, [-3, 1.65, 6], [5.5, 6, -11], 46], [4, [-3.2, 1.62, 1], [6, 6.5, -14], 44], [5.5, [-3.3, 1.6, -1], [5.5, 7, -16], 46],
    [6.6, [-3.4, 1.6, -1.6], [4.5, 6.5, -16], 48], [7.6, [-3.7, 1.55, -0.6], [2.5, 3.5, -15], 50], [10, [-4.3, 1.6, 4.5], [1, 3, -13], 50], [14, [-4.6, 1.65, 9], [0, 3.5, -13], 50],
  ]);
  const shake = makeShake({ seed: 31, level: (t) => 0.1 + 0.8 * smooth(0.6, 4.5, t) - 0.4 * smooth(10, 13, t), jolts: [[tF, 1.2, 1, 0.6], [tImp, 2.2, -1, 1]] });

  // ---------- nothing passes through anything: people against each other, trunks, poles, parked bikes, cars, blocks ----------
  {
    const fixed = [
      ...trees.map((T, k) => ({ name: `tree${k}`, x: T.group.position.x, z: T.group.position.z, r: 0.3 })),
      ...[...POLES, [-4.5, -12]].map(([x, zz], k) => ({ name: `pole${k}`, x, z: zz, r: 0.2 })),
      ...scoot.flatMap((s, k) => [-0.55, 0.55].map((o) => ({ name: `scooter${k}`, x: s.S.root.position.x + Math.sin(s.ry) * o, z: s.S.root.position.z + Math.cos(s.ry) * o, r: 0.3 }))),
      ...cars.flatMap((c, k) => [-1.4, 0, 1.4].map((o) => ({ name: `car${k}`, x: c[0], z: c[1] + o, r: 0.85 }))),
    ];
    const H0 = V3(), Hq = new THREE.Quaternion();
    checkClash({
      update: (t) => folk.update(t), people: (t = 0) => [...folk.pts(), { name: 'camera', pts: [V3(...path(t).pos)] }], fixed, t1: TEND,
      blocks: (t) => (t < tF ? [] : CH.pieces.map((p, i) => { col.pose(i, t, H0, Hq); return { name: `block${i}`, pos: H0.clone(), quat: Hq.clone(), half: p.half }; })),
    });
  }

  const update = (t) => {
    rightG.position.x = jit(t, 0); leftG.position.x = jit(t, 2.1); farG.position.z = jit(t, 4) * 0.6;
    PM.forEach((m, i) => { poseW(i, t, m.position, m.quaternion); });
    poles.forEach((p, k) => { poleXf(k, t, pm4); p.group.position.setFromMatrixPosition(pm4); p.group.quaternion.setFromRotationMatrix(pm4); p.group.updateMatrixWorld(true); });
    buildCables(t);
    const e = smooth(0.8, 4.5, t);
    trees.forEach((T, k) => { T.group.rotation.z = e * (0.025 * Math.sin(t * 4.1 + k) + 0.012 * Math.sin(t * 9.3 + k * 2)); T.group.rotation.x = e * 0.02 * Math.sin(t * 3.7 + k * 3); });
    for (const s of scoot) {
      const k = smooth(s.tip, s.tip + 0.45, t), roll = s.dir * 1.32 * k * k + (1 - k) * e * 0.04 * Math.sin(t * 7 + s.ry * 9);
      s.S.root.rotation.set(0, s.ry, roll); s.S.root.position.y = 0.15 + 0.12 * Math.sin(Math.abs(roll));
    }
    folk.update(t); folk.dust.value = 0.5 * smooth(tImp, tImp + 4, t);
    for (const { m, list } of DEB) {
      list.forEach((c, i) => { if (debAt(c, t)) { dsc.setScalar(c.s); dm4.compose(dv, dq, dsc); } else dm4.makeScale(0, 0, 0); m.setMatrixAt(i, dm4); });
      m.instanceMatrix.needsUpdate = true;
    }
    BLOB.forEach(({ c, r }, i) => {
      const k = smooth(c.uL, c.uL + 0.25, t - c.td) * r;
      if (k > 0) { dsc.set(k, 1, k); dm4.compose(dv.set(c.L.x, GND(c.L.x) + 0.004, c.L.z), dq.identity(), dsc); } else dm4.makeScale(0, 0, 0);
      blobM.setMatrixAt(i, dm4);
    });
    blobM.instanceMatrix.needsUpdate = true;
    DP.u.uT.value = t;

    const I = arcI(t);
    let src = null;
    for (const [a, d, o] of ARCS) if (t >= a && t <= a + d) { src = arcAt(o, t); break; }
    arcL.intensity = I * 60; if (src) arcL.position.copy(src);
    const gp = glow.geometry.attributes.position, gc = glow.geometry.attributes.color;
    if (src && I > 0) { gp.setXYZ(0, src.x, src.y, src.z); gc.setXYZ(0, 1.2 * I, 1.5 * I, 1.9 * I); } else { gp.setXYZ(0, 0, -100, 0); gc.setXYZ(0, 0, 0, 0); }
    gp.needsUpdate = gc.needsUpdate = true;
    const sp = sparks.geometry.attributes.position, sc = sparks.geometry.attributes.color;
    for (let i = 0; i < sp.count; i++) {
      const s = spk[i], u = t - s.a;
      if (u < 0 || u > s.life) { sp.setXYZ(i, 0, -100, 0); sc.setXYZ(i, 0, 0, 0); continue; }
      const x = s.o.x + s.v.x * u * (1 - 0.3 * u), zz = s.o.z + s.v.z * u * (1 - 0.3 * u), k = 1 - u / s.life;
      sp.setXYZ(i, x, Math.max(GND(x) + 0.02, s.o.y + s.v.y * u - 4.9 * u * u), zz);
      sc.setXYZ(i, 6 * k, (4 + 2 * k) * k, 2.5 * k * k * k);
    }
    sp.needsUpdate = sc.needsUpdate = true;

    const c = path(t), sh = shake(t), sk = shaken(c.pos, c.look, sh);
    camera.position.set(...sk.pos); camera.lookAt(...sk.look); camera.fov = c.fov; camera.updateProjectionMatrix();
    camera.rotateZ(sh.roll); camera.updateMatrixWorld();
    const us = H / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)));
    for (const pt of [glow, sparks]) { pt.material.uniforms.uScale.value = us; pt.material.uniforms.uTime.value = t; }
  };
  return {
    scene, camera, update, mb: !opt.still,
    grade: (t) => ({
      exposure: 1.0, contrast: 1.08, sat: 0.97, lift: [0.012, 0.012, 0.014], gain: [1.02, 1.0, 0.97], vignette: 0.32,
      chroma: 0, grain: 0.015, sharp: 0.3, bloom: 0.3, bloomThreshold: 2.5, bloomRadius: 0.5, hdrMax: 30,
      flash: [0.75, 0.85, 1.0, Math.min(0.012, arcI(t) * 0.01)],
    }),
    dispose() { env.dispose(); scene.traverse((o) => { o.geometry?.dispose?.(); }); },
  };
}
