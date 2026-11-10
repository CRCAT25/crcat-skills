// Small-scale detail helpers: value noise, smooth vertex deformation with an `ao` (baked occlusion / shading)
// attribute, and a moulded 20 L HDPE water can. Callers multiply `ao` into their vertex colours.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { smooth, clamp } from './kit.js';

const fr = (x) => x - Math.floor(x);
const h3 = (i, j, k, s) => fr(Math.sin(i * 127.1 + j * 311.7 + k * 74.7 + s * 19.19) * 43758.5453);
// trilinear value noise in [0, 1]
export function vnoise(x, y, z, s = 0) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z);
  let u = x - i, v = y - j, w = z - k; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w);
  const L = (a, b, t) => a + (b - a) * t;
  const c = (a, b, c2) => h3(i + a, j + b, k + c2, s);
  return L(L(L(c(0, 0, 0), c(1, 0, 0), u), L(c(0, 1, 0), c(1, 1, 0), u), v), L(L(c(0, 0, 1), c(1, 0, 1), u), L(c(0, 1, 1), c(1, 1, 1), u), v), w);
}

// prepare a geometry for smooth deformation: position only, welded so the normals stay smooth across seams
export function weld(g, merge = true) {
  let o = g.index ? g : g;
  for (const a of Object.keys(o.attributes)) if (a !== 'position') o.deleteAttribute(a);
  if (merge) o = mergeVertices(o, 1e-5);
  o.computeVertexNormals();
  return o;
}
const _p = new THREE.Vector3(), _n = new THREE.Vector3();
// fn(p, n) moves p in place (n is the current normal); normals are recomputed afterwards
export function deform(g, fn) {
  const P = g.attributes.position, N = g.attributes.normal;
  for (let i = 0; i < P.count; i++) { _p.fromBufferAttribute(P, i); _n.fromBufferAttribute(N, i); fn(_p, _n); P.setXYZ(i, _p.x, _p.y, _p.z); }
  P.needsUpdate = true; g.computeVertexNormals(); return g;
}
// fn(p, n) → shading factor, multiplied into any existing `ao`
export function bakeAO(g, fn) {
  const P = g.attributes.position, N = g.attributes.normal, old = g.attributes.ao, a = new Float32Array(P.count);
  for (let i = 0; i < P.count; i++) { _p.fromBufferAttribute(P, i); _n.fromBufferAttribute(N, i); a[i] = (old ? old.getX(i) : 1) * fn(_p, _n); }
  g.setAttribute('ao', new THREE.BufferAttribute(a, 1)); return g;
}
const flat = (g) => { if (!g.attributes.ao) bakeAO(g, () => 1); return g.index ? g.toNonIndexed() : g; };

// ---------- 20 L HDPE water can ----------
// x long (0.27), z thick (0.17), y up, origin at the centre of the base. The handle bar runs along x on top.
export const CAN = { L: 0.27, T: 0.17, H: 0.30, top: 0.37, grip: [-0.045, 0.352, 0] };
const canCache = new Map();
export function jerryCanGeo({ seed = 1, fill = 0 } = {}) {
  const key = seed + ':' + fill; if (canCache.has(key)) return canCache.get(key);
  const { L, T, H } = CAN, hx = L / 2, hz = T / 2, hy = H / 2;
  // body: a soft box, faces bowed out by the water, a recessed label panel on both broad faces, two moulded
  // girth grooves, a shoulder that rolls into the top, and a few dents from being dropped
  const body = weld(new RoundedBoxGeometry(L, H, T, 7, 0.034).translate(0, hy, 0));
  const dent = [0, 1, 2].map((k) => ({ x: (vnoise(seed, k, 1) - 0.5) * L * 0.8, y: 0.05 + vnoise(k, seed, 2) * 0.2, s: Math.sign(vnoise(k, 3, seed) - 0.5) || 1, a: 0.002 + 0.004 * vnoise(seed, 5, k) }));
  const panel = (x, y) => smooth(0.095, 0.082, Math.abs(x)) * smooth(0.045, 0.058, y) * smooth(0.235, 0.222, y);
  const groove = (y) => Math.exp(-(((y - 0.028) / 0.0045) ** 2)) + Math.exp(-(((y - 0.262) / 0.0045) ** 2));
  deform(body, (p) => {
    const bx = 1 - (p.x / hx) ** 2, by = 1 - ((p.y - hy) / hy) ** 2, face = smooth(hz * 0.6, hz * 0.95, Math.abs(p.z));
    p.z += Math.sign(p.z) * (0.006 * Math.max(0, bx) * Math.max(0, by) * face - 0.0035 * panel(p.x, p.y) * face);
    const gr = 0.0028 * groove(p.y), r = Math.hypot(p.x / hx, p.z / hz) || 1;
    p.x -= gr * p.x / (hx * r); p.z -= gr * p.z / (hz * r);
    for (const d of dent) if (Math.sign(p.z) === d.s) p.z -= d.s * d.a * Math.exp(-(((p.x - d.x) / 0.03) ** 2 + ((p.y - d.y) / 0.035) ** 2)) * face;
  });
  bakeAO(body, (p, n) => {
    let a = 1 - 0.32 * Math.exp(-p.y / 0.012);                                        // contact with the ground
    a *= 1 - 0.22 * groove(p.y);                                                      // grooves
    const pm = panel(p.x, p.y); a *= 1 - 0.5 * pm * (1 - pm) * smooth(hz * 0.6, hz, Math.abs(p.z));   // panel edge
    a *= 1 - 0.14 * smooth(H - 0.02, H, p.y) * smooth(0.02, -0.11, Math.abs(p.x + 0.045) - 0.07);     // under the handle
    a *= 0.93 + 0.1 * vnoise(p.x * 60, p.y * 60, p.z * 60, seed);                     // scuffs
    if (fill > 0 && p.y < fill * H) a *= 0.86;                                       // water seen through the plastic
    return a;
  });
  const parts = [flat(body)];
  // handle: two posts out of the top and an oval bar with finger ridges underneath
  for (const px of [0.035, -0.125]) {
    const g = weld(new RoundedBoxGeometry(0.034, 0.07, 0.05, 3, 0.013).translate(px, H + 0.02, 0));
    bakeAO(g, (p) => 1 - 0.25 * smooth(H + 0.02, H, p.y)); parts.push(flat(g));
  }
  const bar = weld(new THREE.CapsuleGeometry(0.017, 0.15, 6, 16).rotateZ(Math.PI / 2).scale(1, 1, 1.18).translate(CAN.grip[0], CAN.grip[1], 0));
  deform(bar, (p) => { if (p.y < CAN.grip[1]) p.y += 0.0035 * Math.max(0, Math.sin((p.x - CAN.grip[0]) * 105)) * smooth(0.07, 0.05, Math.abs(p.x - CAN.grip[0])); });
  bakeAO(bar, (p) => 0.86 + 0.14 * smooth(CAN.grip[1] - 0.017, CAN.grip[1] + 0.01, p.y)); parts.push(flat(bar));
  // web between the bar and the body, under the middle of the handle
  const web = weld(new RoundedBoxGeometry(0.1, 0.03, 0.014, 2, 0.006).translate(CAN.grip[0], H + 0.012, 0));
  bakeAO(web, () => 0.8); parts.push(flat(web));
  // spout: a boss on the shoulder, a threaded neck; air vent at the back corner
  const boss = weld(new RoundedBoxGeometry(0.07, 0.02, 0.07, 2, 0.008).translate(0.088, H - 0.004, 0)); bakeAO(boss, () => 0.95); parts.push(flat(boss));
  const neck = weld(new THREE.CylinderGeometry(0.024, 0.026, 0.03, 20, 4, true).translate(0.088, H + 0.02, 0));
  deform(neck, (p) => { const r = Math.hypot(p.x - 0.088, p.z), k = 1 + 0.07 * Math.max(0, Math.sin((p.y - H) * 520)); p.x = 0.088 + (p.x - 0.088) * k; p.z *= k; void r; });
  bakeAO(neck, () => 0.8); parts.push(flat(neck));
  const vent = weld(new THREE.CylinderGeometry(0.009, 0.01, 0.01, 12).translate(-0.118, H + 0.004, 0.05), false); bakeAO(vent, () => 0.85); parts.push(flat(vent));
  const bodyG = mergeGeometries(parts); for (const g of parts) g.dispose();
  // cap: knurled skirt, flat top, tamper ring below
  const capParts = [];
  const skirt = weld(new THREE.CylinderGeometry(0.031, 0.032, 0.026, 56, 2, true).translate(0.088, H + 0.044, 0));
  deform(skirt, (p) => { const a = Math.atan2(p.z, p.x - 0.088), k = 1 + 0.06 * Math.max(0, Math.cos(a * 28)) ** 2; p.x = 0.088 + (p.x - 0.088) * k; p.z *= k; });
  bakeAO(skirt, (p) => 0.85 + 0.15 * clamp(Math.cos(Math.atan2(p.z, p.x - 0.088) * 28))); capParts.push(flat(skirt));
  const lid = weld(new THREE.CircleGeometry(0.031, 28).rotateX(-Math.PI / 2).translate(0.088, H + 0.057, 0), false); bakeAO(lid, () => 1); capParts.push(flat(lid));
  const ring = weld(new THREE.TorusGeometry(0.029, 0.0035, 6, 28).rotateX(Math.PI / 2).translate(0.088, H + 0.029, 0)); bakeAO(ring, () => 0.75); capParts.push(flat(ring));
  const capG = mergeGeometries(capParts); for (const g of capParts) g.dispose();
  const out = { body: bodyG, cap: capG }; canCache.set(key, out); return out;
}
// a stand-alone can (for scenes): ao goes into a grey vertex colour, the hue into the material
const matCache = new WeakMap();
export function jerryCanMesh(C, fogMat, { color = 0x2a62b8, capColor = 0xd8333a, seed = 1, fill = 0 } = {}) {
  const { body, cap } = jerryCanGeo({ seed, fill });
  for (const g of [body, cap]) if (!g.attributes.color) {
    const a = g.attributes.ao, c = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) c[i * 3] = c[i * 3 + 1] = c[i * 3 + 2] = a.getX(i);
    g.setAttribute('color', new THREE.BufferAttribute(c, 3));
  }
  let M = matCache.get(C); if (!M) matCache.set(C, M = new Map());
  const mat = (hex, r) => { const k = hex + ':' + r; if (!M.has(k)) M.set(k, fogMat(C, { color: hex, vertexColors: true, roughness: r })); return M.get(k); };
  const g = new THREE.Group();
  const b = new THREE.Mesh(body, mat(color, 0.55)), c = new THREE.Mesh(cap, mat(capColor, 0.5));
  b.castShadow = c.castShadow = true; b.receiveShadow = true; g.add(b, c);
  return g;
}
