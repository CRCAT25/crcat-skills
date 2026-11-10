// People and vehicles for the new district (khuPho): Vietnamese city people in a 2020s heatwave.
// Outfits: sun-protection jackets (hood + visor, matching cape-skirt), polos, school uniforms, office wear, tank tops,
// workers in hi-vis vests, delivery riders. Hats, masks, sunglasses, umbrellas, fans, bottles, iced drinks, bags.
// Figures use townLife's joint convention (root at the feet facing +z → hips → torso → head; arms {sh,el,hd};
// legs {hp,kn,an}). Every part hung on a joint is merged into one vertex-coloured mesh per joint and finish
// (matte cloth / skin / gloss), so a figure is ~30 draw calls instead of ~90.
// Poses are pure functions of time, so render chunks join without a jump.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { fogMat } from './streetKit.js';
import { rng, smooth, clamp, lerp } from './kit.js';
import { weld, deform, bakeAO, vnoise, jerryCanGeo } from './detailKit.js';

const TAU = Math.PI * 2;
const mod = (a, n) => ((a % n) + n) % n;
const SKIN = [0xa87458, 0x9a6648, 0xb6825f, 0x8a5a40, 0xa06c50, 0xbc8c6c];
const HAIR = [0x0f0c0b, 0x17110d, 0x241912, 0x2e2018, 0x3a2a20];
const PASTEL = [0xf6c6d4, 0xbfe6d8, 0xd2c6ef, 0xf4f4f0, 0xbcdcf4, 0xf8dcb4, 0xe8b8e0, 0xc8ecf2];
const BRIGHT = [0xd8333a, 0x2a62c8, 0x1f9a6a, 0xf2b81c, 0xee6a2c, 0x7a3fb8, 0x16a3b8, 0xe84a8a, 0x23324e, 0x8ab82e, 0xf4f2ec, 0x30343c];
const PANTS = [0x23262e, 0x343a48, 0x1a1a1c, 0x4a4236, 0x6e6658, 0x34486c, 0x58688a, 0xc8bca4, 0x6a5a48];
const VEH = [0xd8282e, 0xf2f0ea, 0x1e1e22, 0x2a5ab8, 0x8ab4d8, 0xc8a06a, 0x5ab89a, 0xe86a9a, 0xa8acb0, 0x3a4a3a];

export function makeDan(C, { seed = 7 } = {}) {
  const r = rng(seed), group = new THREE.Group(); C.scene.add(group);
  const pick = (a) => a[Math.floor(r() * a.length)];
  const R = (a, b) => a + (b - a) * r();

  // ---------- materials ----------
  const mats = new Map();
  const mat = (o) => { const k = JSON.stringify(o); if (!mats.has(k)) mats.set(k, fogMat(C, o)); return mats.get(k); };
  const FIN = { m: { vertexColors: true, roughness: 0.82 }, s: { vertexColors: true, roughness: 0.5 }, g: { vertexColors: true, roughness: 0.22, metalness: 0.05 },
    k: { vertexColors: true, roughness: 0.35, metalness: 0.75 }, d: { vertexColors: true, roughness: 0.82, side: THREE.DoubleSide },
    // w: a person's matte parts (clothes, hair): woven cloth's soft sheen at grazing angles, so folds and shoulders read
    w: { vertexColors: true, physical: true, cloth: true, roughness: 0.85, sheen: 0.8, sheenRoughness: 0.55, sheenColor: 0xd8d4cc } };
  const glassM = mat({ color: 0x1c2a36, roughness: 0.06, metalness: 0.9 });
  const lampM = mat({ color: 0xfff6e0, emissive: 0xfff2d8, emissiveIntensity: 0.8, roughness: 0.2 });
  const tailM = mat({ color: 0xd01818, emissive: 0xc01010, emissiveIntensity: 0.5, roughness: 0.3 });
  // car finishes that reflect the district's sky (C.env from khuPho): p clear-coated paint, b piano-black trim,
  // c chrome, q tinted glass. Built lazily and kept out of mat()'s JSON key (the env texture would be serialised).
  const GLOSS = {
    p: { vertexColors: true, physical: true, roughness: 0.36, metalness: 0.12, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 1.0 },
    b: { vertexColors: true, physical: true, roughness: 0.15, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.03, envMapIntensity: 0.9 },
    c: { vertexColors: true, roughness: 0.14, metalness: 1, envMapIntensity: 1.1 },
    q: { color: 0x0d1218, physical: true, roughness: 0.03, metalness: 0, envMapIntensity: 1.5, specularIntensity: 1 },
  };
  const glossM = {};
  const gloss = (k) => (glossM[k] ??= fogMat(C, { ...GLOSS[k], envMap: C.carEnv ?? C.env ?? null }));

  // ---------- geometry ----------
  const RB = (w, h, d, rad, seg = 2) => new RoundedBoxGeometry(w, h, d, seg, rad);
  const lathe = (pts, seg = 16) => new THREE.LatheGeometry(pts.map(([q, y]) => new THREE.Vector2(Math.max(q, 0.0005), y)), seg);
  const limbG = (r0, r1, len, bulge = 1.07, seg = 12) => {
    const pts = [];
    for (let i = 0; i <= 4; i++) { const a = (i / 4) * Math.PI / 2; pts.push([r1 * Math.sin(a), -len - r1 * 0.7 * Math.cos(a)]); }
    for (let i = 1; i < 6; i++) { const k = i / 6; pts.push([lerp(r1, r0, k) * (1 + (bulge - 1) * Math.sin(Math.PI * Math.pow(k, 0.8))), -len * (1 - k)]); }
    for (let i = 0; i <= 4; i++) { const a = (i / 4) * Math.PI / 2; pts.push([r0 * Math.cos(a), r0 * 0.7 * Math.sin(a)]); }
    return lathe(pts, seg);
  };
  // an open tube (sleeve, trouser leg, hem) from radius a at the top to b at the bottom
  const tubeG = (a, b, len, seg = 14) => new THREE.CylinderGeometry(a, b, len, seg, 1, true).translate(0, -len / 2, 0);
  const G = {
    pelvis: lathe([[0, -0.11], [0.08, -0.1], [0.135, -0.06], [0.15, 0], [0.14, 0.05], [0.126, 0.08], [0, 0.085]], 18),
    torso: lathe([[0, -0.01], [0.128, 0], [0.12, 0.08], [0.116, 0.14], [0.13, 0.25], [0.15, 0.36], [0.158, 0.43], [0.148, 0.49], [0.112, 0.535], [0.06, 0.56], [0, 0.565]], 22),
    torsoF: lathe([[0, -0.01], [0.13, 0], [0.118, 0.08], [0.108, 0.16], [0.125, 0.27], [0.142, 0.35], [0.146, 0.42], [0.136, 0.49], [0.104, 0.535], [0.056, 0.56], [0, 0.565]], 22),
    hem: tubeG(0.132, 0.15, 0.13, 20), longHem: tubeG(0.14, 0.2, 0.36, 20),
    collar: new THREE.TorusGeometry(0.058, 0.016, 6, 16, Math.PI * 1.5).rotateX(Math.PI / 2).rotateY(Math.PI * 0.75 + Math.PI),
    neck: new THREE.CylinderGeometry(0.042, 0.047, 0.11, 12),
    head: new THREE.SphereGeometry(0.1, 24, 16), jaw: new THREE.SphereGeometry(0.07, 16, 10),
    nose: new THREE.SphereGeometry(0.018, 8, 6), ear: new THREE.SphereGeometry(0.022, 8, 6),
    sclera: new THREE.SphereGeometry(0.014, 10, 8), iris: new THREE.SphereGeometry(0.0085, 8, 6),
    brow: RB(0.034, 0.008, 0.012, 0.003, 1), mouth: RB(0.03, 0.006, 0.01, 0.002, 1),
    mask: RB(0.14, 0.08, 0.07, 0.03), shades: RB(0.042, 0.022, 0.012, 0.006, 1), bridge: new THREE.BoxGeometry(0.03, 0.005, 0.005),
    hair: new THREE.SphereGeometry(0.108, 22, 12, 0, TAU, 0, Math.PI * 0.56), fringe: new THREE.SphereGeometry(0.06, 12, 8, 0, TAU, 0, Math.PI * 0.5),
    long: new THREE.CapsuleGeometry(0.085, 0.22, 4, 12), tail: new THREE.CapsuleGeometry(0.03, 0.16, 4, 8), bun: new THREE.SphereGeometry(0.045, 12, 8),
    nonla: new THREE.ConeGeometry(0.26, 0.16, 28, 1, true), band: new THREE.TorusGeometry(0.085, 0.004, 4, 20).rotateX(Math.PI / 2),
    helmet: new THREE.SphereGeometry(0.127, 20, 10, 0, TAU, 0, Math.PI * 0.55), visor: RB(0.17, 0.012, 0.075, 0.005, 1), strap: new THREE.TorusGeometry(0.09, 0.004, 4, 14, Math.PI).rotateY(Math.PI / 2),
    bucket: new THREE.CylinderGeometry(0.1, 0.112, 0.08, 18), brim: new THREE.CylinderGeometry(0.16, 0.18, 0.01, 22),
    cap: new THREE.SphereGeometry(0.11, 18, 8, 0, TAU, 0, Math.PI * 0.5), bill: RB(0.15, 0.01, 0.1, 0.004, 1),
    hard: new THREE.SphereGeometry(0.122, 18, 8, 0, TAU, 0, Math.PI * 0.52), hardBrim: new THREE.CylinderGeometry(0.15, 0.15, 0.012, 20),
    hood: new THREE.SphereGeometry(0.128, 18, 12, Math.PI * 0.18, Math.PI * 1.64, 0, Math.PI * 0.62), hoodVisor: new THREE.SphereGeometry(0.13, 16, 4, Math.PI * 1.25, Math.PI * 0.5, Math.PI * 0.42, Math.PI * 0.1),
    delt: new THREE.SphereGeometry(0.056, 12, 8),
    upper: limbG(0.046, 0.037, 0.26), fore: limbG(0.039, 0.029, 0.23),
    sleeve: tubeG(0.062, 0.056, 0.13), longSleeve: limbG(0.058, 0.045, 0.26, 1.02), longFore: limbG(0.048, 0.04, 0.22, 1.0), cuff: tubeG(0.045, 0.045, 0.02),
    palm: RB(0.034, 0.085, 0.072, 0.014, 1), thumb: new THREE.CapsuleGeometry(0.011, 0.03, 3, 6),
    thigh: limbG(0.078, 0.052, 0.4), shin: limbG(0.056, 0.036, 0.39, 1.1),
    pantThigh: limbG(0.092, 0.068, 0.4, 1.02), pantShin: limbG(0.07, 0.06, 0.39, 1.0), shorts: tubeG(0.09, 0.084, 0.2),
    skirtK: tubeG(0.15, 0.22, 0.48, 22), skirtL: tubeG(0.15, 0.27, 0.86, 24),
    shoe: RB(0.09, 0.07, 0.25, 0.028), sole: RB(0.094, 0.018, 0.255, 0.007, 1), foot: RB(0.074, 0.04, 0.215, 0.018), strapS: RB(0.08, 0.012, 0.03, 0.005, 1),
    pack: RB(0.27, 0.34, 0.13, 0.05), packStrap: RB(0.03, 0.34, 0.02, 0.008, 1),
    vestBand: tubeG(0.158, 0.158, 0.03, 20),
    stick: new THREE.CylinderGeometry(0.008, 0.008, 1, 6).translate(0, 0.5, 0),
    canopy: new THREE.ConeGeometry(0.52, 0.2, 16, 1, true), fan: new THREE.CircleGeometry(0.11, 16, 0, Math.PI), bottle: new THREE.CylinderGeometry(0.03, 0.03, 0.2, 10),
    cup: new THREE.CylinderGeometry(0.045, 0.034, 0.13, 12), lid: new THREE.SphereGeometry(0.046, 12, 6, 0, TAU, 0, Math.PI / 2), straw: new THREE.CylinderGeometry(0.004, 0.004, 0.12, 5),
    can: RB(0.17, 0.32, 0.25, 0.03), canCap: new THREE.CylinderGeometry(0.025, 0.025, 0.04, 10), canGrip: RB(0.04, 0.03, 0.12, 0.012, 1),
    bag: new THREE.SphereGeometry(0.11, 12, 10), phone: RB(0.072, 0.145, 0.009, 0.006, 1), tote: RB(0.3, 0.3, 0.06, 0.02, 1),
  };
  for (const k in G) if (G[k].index) G[k] = G[k].toNonIndexed();
  for (const k in G) { G[k].deleteAttribute('uv'); if (!G[k].attributes.normal) G[k].computeVertexNormals(); }
  // ---------- small detail: baked shading (`ao`, multiplied into the vertex colour by put) ----------
  // hair with strands: a denser cap, grooves running from the crown to the hairline
  G.hair = (() => {
    const g = weld(new THREE.SphereGeometry(0.108, 72, 18, 0, TAU, 0, Math.PI * 0.56));
    const st = (p) => Math.atan2(p.x, p.z) * 46 + 3 * vnoise(p.x * 40, p.y * 40, p.z * 40, 3);
    deform(g, (p) => { const k = 1 + 0.018 * Math.sin(st(p)) * smooth(0.105, 0.04, p.y); p.x *= k; p.z *= k; });
    bakeAO(g, (p) => (0.82 + 0.18 * (0.5 + 0.5 * Math.sin(st(p)))) * (0.9 + 0.1 * smooth(0.0, 0.08, p.y)));
    return g.toNonIndexed();
  })();
  // one smooth head: the lower front of the sphere is drawn into cheeks and a chin, so there is no crease at the jaw
  G.head = weld(new THREE.SphereGeometry(0.1, 40, 28));
  deform(G.head, (p) => {
    const lo = smooth(0.0, -0.1, p.y), fr = smooth(-0.02, 0.07, p.z);
    p.x *= 1 - 0.17 * lo; p.y -= 0.022 * lo; p.z += 0.018 * lo * fr;
    p.z += 0.004 * Math.exp(-(((p.y + 0.01) / 0.02) ** 2)) * Math.exp(-(((Math.abs(p.x) - 0.045) / 0.02) ** 2)) * fr;   // cheekbones
  });
  // face: eye sockets, the cheek under the eye, the shadow under the chin
  bakeAO(G.head, (p) => {
    let a = 1;
    for (const sd of [-1, 1]) a *= 1 - 0.3 * Math.exp(-(((p.x - sd * 0.036) / 0.022) ** 2 + ((p.y - 0.012) / 0.016) ** 2)) * smooth(0.05, 0.09, p.z);
    return a * (1 - 0.12 * smooth(0.02, -0.09, p.z)) * (1 - 0.25 * smooth(-0.08, -0.125, p.y));
  });
  G.head = G.head.toNonIndexed();
  bakeAO(G.jaw, (p) => 1 - 0.3 * smooth(-0.02, -0.068, p.y));
  bakeAO(G.neck, (p) => 0.78 + 0.22 * smooth(0.055, 0.0, p.y));
  // clothes: side seams, waist creases, darker under the arms; trousers creased at the knee, bunched at the ankle
  const cloth = (p, n) => 1 - 0.1 * Math.abs(n.x) ** 6;
  for (const k of ['torso', 'torsoF']) bakeAO(G[k], (p, n) => cloth(p, n)
    * (1 - 0.13 * Math.max(0, Math.sin(p.y * 140 + p.x * 30 + 2 * vnoise(p.x * 25, p.y * 8, p.z * 25, 5))) * smooth(0.2, 0.06, p.y))
    * (1 - 0.18 * smooth(0.36, 0.47, p.y) * Math.abs(n.x) ** 3) * (0.94 + 0.06 * vnoise(p.x * 30, p.y * 30, p.z * 30, 9)));
  for (const k of ['longSleeve', 'longFore', 'pantThigh', 'pantShin', 'shorts', 'sleeve']) {
    G[k].computeBoundingBox(); const lo = G[k].boundingBox.min.y;
    bakeAO(G[k], (p, n) => (1 - 0.15 * Math.max(0, Math.sin(p.y * 120 + p.x * 40 + 3 * vnoise(p.x * 20, p.y * 6, p.z * 20, 2))) * clamp(smooth(lo + 0.09, lo + 0.01, p.y) + smooth(-0.06, 0, p.y)))
      * (1 + 0.07 * Math.exp(-((p.x / 0.007) ** 2)) * Math.max(0, n.z)) * cloth(p, n) * (0.95 + 0.05 * vnoise(p.x * 30, p.y * 30, p.z * 30, 4)));
  }
  bakeAO(G.pelvis, (p, n) => cloth(p, n) * (1 - 0.15 * smooth(-0.06, -0.1, p.y)));
  bakeAO(G.shoe, (p) => 1 - 0.25 * smooth(-0.02, -0.035, p.y));
  bakeAO(G.palm, (p) => 1 - 0.15 * smooth(-0.02, -0.042, p.y));
  bakeAO(G.longHem, (p) => 1 - 0.12 * Math.max(0, Math.sin(Math.atan2(p.x, p.z) * 9)) * smooth(-0.1, -0.36, p.y));
  bakeAO(G.skirtL, (p) => 1 - 0.14 * Math.max(0, Math.sin(Math.atan2(p.x, p.z) * 11)) * smooth(-0.2, -0.86, p.y));
  bakeAO(G.skirtK, (p) => 1 - 0.14 * Math.max(0, Math.sin(Math.atan2(p.x, p.z) * 12)) * smooth(-0.1, -0.48, p.y));
  Object.assign(G, {
    finger: new THREE.CapsuleGeometry(0.0085, 0.022, 3, 8).toNonIndexed(), nail: new THREE.SphereGeometry(0.006, 6, 4).toNonIndexed(),
    lid: new THREE.SphereGeometry(0.0152, 12, 6, 0, TAU, 0, Math.PI * 0.5).toNonIndexed(), lash: RB(0.03, 0.0035, 0.006, 0.0015, 1).toNonIndexed(),
    lipU: RB(0.032, 0.008, 0.012, 0.0035, 2).toNonIndexed(), lipL: RB(0.027, 0.009, 0.012, 0.004, 2).toNonIndexed(), lipLine: RB(0.034, 0.0025, 0.004, 0.001, 1).toNonIndexed(),
    ala: new THREE.SphereGeometry(0.009, 8, 6).toNonIndexed(), noseBr: new THREE.CapsuleGeometry(0.008, 0.03, 3, 8).toNonIndexed(),
    btn: new THREE.CylinderGeometry(0.0055, 0.0055, 0.003, 10).rotateX(Math.PI / 2).toNonIndexed(), seam: RB(0.02, 0.044, 0.003, 0.001, 1).toNonIndexed(),
    zip: RB(0.009, 0.044, 0.004, 0.001, 1).toNonIndexed(), pocket: RB(0.052, 0.058, 0.004, 0.002, 1).toNonIndexed(),
    rib: new THREE.TorusGeometry(0.062, 0.007, 6, 20).rotateX(Math.PI / 2).toNonIndexed(), buckle: RB(0.04, 0.03, 0.008, 0.003, 1).toNonIndexed(),
    lace: RB(0.05, 0.005, 0.008, 0.002, 1).toNonIndexed(), stripe: RB(0.004, 0.018, 0.13, 0.002, 1).toNonIndexed(), heel: RB(0.07, 0.03, 0.05, 0.008, 1).toNonIndexed(),
  });
  for (const k of ['finger', 'nail', 'lid', 'lash', 'lipU', 'lipL', 'lipLine', 'ala', 'noseBr', 'btn', 'seam', 'zip', 'pocket', 'rib', 'buckle', 'lace', 'stripe', 'heel']) G[k].deleteAttribute('uv');
  bakeAO(G.pocket, (p) => 1 - 0.3 * smooth(0.02, 0.029, p.y));
  // the radius of the torso lathe at height y (for things sewn on its front)
  const TP = { m: [[0.128, 0], [0.12, 0.08], [0.116, 0.14], [0.13, 0.25], [0.15, 0.36], [0.158, 0.43], [0.148, 0.49], [0.112, 0.535]], f: [[0.13, 0], [0.118, 0.08], [0.108, 0.16], [0.125, 0.27], [0.142, 0.35], [0.146, 0.42], [0.136, 0.49], [0.104, 0.535]] };
  const rAt = (pts, y) => { for (let i = 1; i < pts.length; i++) if (y <= pts[i][1]) return lerp(pts[i - 1][0], pts[i][0], (y - pts[i - 1][1]) / (pts[i][1] - pts[i - 1][1])); return pts[pts.length - 1][0]; };
  const CANG = [1, 2, 3, 4].map((seed) => jerryCanGeo({ seed }));

  // ---------- part buckets: everything hung on one joint with one finish becomes one mesh ----------
  const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(), tmpE = new THREE.Euler(), tmpC = new THREE.Color();
  let buckets = null, inPerson = false;
  const put = (joint, g, fin, hex, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1, rx = 0, ry = 0, rz = 0) => {
    tmpQ.setFromEuler(tmpE.set(rx, ry, rz)); tmpM.compose(new THREE.Vector3(x, y, z), tmpQ, new THREE.Vector3(sx, sy, sz));
    let geo = g.index ? g.toNonIndexed() : g.clone();
    const ao = geo.attributes.ao;
    for (const a of Object.keys(geo.attributes)) if (a !== 'position' && a !== 'normal') geo.deleteAttribute(a);
    if (!geo.attributes.normal) geo.computeVertexNormals();
    geo.applyMatrix4(tmpM);
    tmpC.setHex(hex); const n = geo.attributes.position.count, col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const a = ao ? ao.getX(i) : 1; col[i * 3] = tmpC.r * a; col[i * 3 + 1] = tmpC.g * a; col[i * 3 + 2] = tmpC.b * a; }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    if (inPerson && fin === 'm') fin = 'w';
    let b = buckets.get(joint); if (!b) buckets.set(joint, b = {});
    (b[fin] ??= []).push(geo);
  };
  const flush = (shadow = true) => {
    for (const [joint, b] of buckets) for (const fin in b) {
      const m = new THREE.Mesh(mergeGeometries(b[fin]), GLOSS[fin] ? gloss(fin) : mat(FIN[fin])); m.castShadow = shadow; m.receiveShadow = false; joint.add(m);
      for (const g of b[fin]) g.dispose();
    }
    buckets = null;
  };
  const joint = (parent, x, y, z) => { const j = new THREE.Group(); j.position.set(x, y, z); parent.add(j); return j; };
  const shade = (hex, k) => { tmpC.setHex(hex).offsetHSL(0, 0, k); return tmpC.getHex(); };

  // ---------- one person ----------
  const KINDS = ['sunjacket', 'sunjacket', 'polo', 'polo', 'student', 'office', 'tank', 'worker', 'delivery', 'tee', 'tee', 'kid'];
  function person(o = {}) {
    o = { ...o };
    let kind = !o.kind || o.kind === 'auto' ? pick(KINDS) : o.kind;
    const kid = kind === 'kid';
    const fem = o.fem ?? (kind === 'tank' || kind === 'worker' ? false : kind === 'sunjacket' ? r() < 0.85 : r() < 0.5);
    const s = kid ? R(0.6, 0.72) : (fem ? R(0.88, 0.96) : R(0.94, 1.04));
    const skin = o.skin ?? pick(SKIN), hair = pick(HAIR);
    const bulk = kind === 'tank' ? R(1.02, 1.12) : R(0.94, 1.04);
    // clothes
    let top, bottom, sleeve = 'short', legs = 'pants', hem = 'tuck', collar = false, shoes = pick(['sneaker', 'sneaker', 'sandal', 'shoe']), hat = o.hat, mask = o.mask, cape = false;
    const color = o.color;
    if (kind === 'sunjacket') { top = color ?? pick(PASTEL); sleeve = 'long'; hem = 'long'; bottom = fem ? (r() < 0.55 ? (cape = true, top) : pick(PANTS)) : pick(PANTS); legs = fem && cape ? 'skirtL' : 'pants'; hat = hat ?? (r() < 0.5 ? 'hood' : pick(['hood', 'nonla', 'bucket', 'cap'])); mask = mask ?? r() < 0.7; }
    else if (kind === 'polo') { top = color ?? pick(BRIGHT); collar = true; bottom = pick(PANTS); legs = !fem && r() < 0.3 ? 'shorts' : 'pants'; hem = r() < 0.5 ? 'tuck' : 'out'; }
    else if (kind === 'tee') { top = color ?? pick([...BRIGHT, ...PASTEL]); bottom = pick(PANTS); legs = r() < 0.4 ? 'shorts' : fem && r() < 0.4 ? 'skirtK' : 'pants'; hem = 'out'; }
    else if (kind === 'student') { top = 0xf6f6f2; collar = true; bottom = 0x1f2a48; legs = fem ? (r() < 0.6 ? 'skirtK' : 'pants') : 'pants'; o.backpack ??= true; shoes = 'sneaker'; }
    else if (kind === 'office') { top = color ?? pick([0xe8eef8, 0xf4f2ee, 0xc8d8ec, 0xf0e0e4, 0xdde8dc]); sleeve = r() < 0.6 ? 'long' : 'short'; collar = true; bottom = pick([0x23262e, 0x343a48, 0x4a4236, 0x2a3040]); legs = fem && r() < 0.5 ? 'skirtK' : 'pants'; shoes = 'shoe'; }
    else if (kind === 'tank') { top = color ?? pick([0xf2f2ee, 0xe8e4da, 0x8a9aa8, 0x3a3e46]); sleeve = 'none'; bottom = pick([0x34486c, 0x4a4a52, 0x6a5a48, 0x2a2a2c]); legs = 'shorts'; hem = 'out'; shoes = 'sandal'; }
    else if (kind === 'worker') { top = pick([0x3a5a8a, 0x5a6a5a, 0x8a8a8a]); sleeve = 'long'; bottom = 0x2a3a5a; hat = hat ?? 'hard'; shoes = 'shoe'; o.vest = true; }
    else if (kind === 'delivery') { top = color ?? pick([0x1fae5a, 0x1fae5a, 0xee6a1c, 0x1f9a3a]); sleeve = 'long'; bottom = pick(PANTS); hat = hat ?? 'helmet'; o.helmetHex = top; hem = 'out'; }
    else { top = color ?? pick([...BRIGHT, ...PASTEL]); bottom = pick([0x2a62c8, 0x23262e, 0xd8333a, 0x34486c]); legs = r() < 0.6 ? 'shorts' : fem ? 'skirtK' : 'pants'; hem = 'out'; shoes = pick(['sneaker', 'sandal']); }
    if (hat === undefined || hat === 'auto') hat = kid ? (r() < 0.3 ? 'cap' : 'none') : pick(['none', 'none', 'none', 'nonla', 'bucket', 'cap', 'helmet']);
    if (mask === undefined || mask === 'auto') mask = !kid && r() < 0.25;
    const glasses = o.glasses ?? (!kid && hat !== 'hood' && r() < 0.18);
    const hairStyle = fem ? pick(['long', 'long', 'tail', 'bun', 'bob']) : pick(['short', 'short', 'part', 'buzz']);

    buckets = new Map(); inPerson = true;
    const root = new THREE.Group(); root.scale.setScalar(s); group.add(root);
    const hips = joint(root, 0, 0.95, 0);
    put(hips, G.pelvis, 'm', bottom, 0, 0, 0, fem ? 1.04 : 1, 1, 0.74);
    if (o.vest || kind === 'office' && hem === 'tuck') { put(hips, G.band, 'g', 0x1c1a18, 0, 0.065, 0, 1.6, 1, 1.15); put(hips, G.buckle, 'k', 0xa8acb4, 0, 0.065, 0.1); }
    const torso = joint(hips, 0, 0.05, 0), wide = (fem ? 0.9 : 0.98) * bulk;
    put(torso, fem ? G.torsoF : G.torso, 'm', top, 0, 0, 0, wide, 1, 0.68 * bulk);
    if (hem === 'out') put(torso, G.hem, 'm', top, 0, 0.04, 0, wide, 1, 0.7 * bulk);
    if (hem === 'long') put(torso, G.longHem, 'm', top, 0, 0.06, 0, wide, 1, 0.74 * bulk);
    if (sleeve === 'none') {   // tank top: the skin shows at the shoulders and the neck
      put(torso, G.torso, 's', skin, 0, 0.012, 0, wide * 0.97, 1, 0.66 * bulk);
      put(torso, fem ? G.torsoF : G.torso, 'm', top, 0, -0.02, 0, wide * 1.005, 0.88, 0.685 * bulk);
    }
    if (collar) put(torso, G.collar, 'm', shade(top, -0.04), 0, 0.535, 0.004, 1.15, 1, 0.95);
    // things sewn on the front of the top follow the torso's surface
    const tp = fem ? TP.f : TP.m, zf = (y, x = 0) => 0.68 * bulk * Math.sqrt(Math.max(0, rAt(tp, y) ** 2 - (x / wide) ** 2));
    const tilt = (y) => -Math.atan2(zf(y + 0.01) - zf(y - 0.01), 0.02);
    const onFront = (g, fin, hex, x, y, sx = 1, sy = 1, out = 0.0015) => put(torso, g, fin, hex, x, y, zf(y, x) + out, sx, sy, 1, tilt(y), Math.asin(clamp(x / (rAt(tp, y) * wide) * 0.8, -1, 1)) * 0.6);
    if ((kind === 'polo' || kind === 'office' || kind === 'student')) {   // placket and buttons
      const yl = kind === 'polo' ? 0.4 : 0.07, pl = shade(top, -0.035), bh = kind === 'polo' ? shade(top, -0.12) : 0xf4f2ee;
      for (let y = yl + 0.022; y < 0.52; y += 0.042) onFront(G.seam, 'm', pl, 0, y);
      for (let y = 0.5; y > yl + 0.02; y -= kind === 'polo' ? 0.045 : 0.075) onFront(G.btn, 'g', bh, 0, y, 1, 1, 0.004);
    }
    if (kind === 'office' || kind === 'student') onFront(G.pocket, 'm', shade(top, -0.025), 0.065 * wide, 0.41);
    if (kind === 'tee' || kind === 'kid' || kind === 'tank') put(torso, G.rib, 'm', shade(top, -0.06), 0, 0.532, 0.004, kind === 'tank' ? 1.25 : 1.05, 1, 0.92);
    if (kind === 'sunjacket') { for (let y = 0.1; y < 0.54; y += 0.042) onFront(G.zip, 'm', shade(top, -0.14), 0, y); onFront(G.buckle, 'k', 0xb8bcc4, 0.008, 0.5, 0.35, 0.8, 0.005); }
    if (o.vest) {
      put(torso, fem ? G.torsoF : G.torso, 'm', 0xff6a10, 0, 0.02, 0, wide * 1.05, 0.9, 0.72 * bulk);
      for (const y of [0.22, 0.32]) put(torso, G.vestBand, 'g', 0xe8eef0, 0, y, 0, wide * 0.9, 1, 0.78 * bulk);
    }
    if (o.backpack) {
      const bp = pick([0x23324e, 0xd8333a, 0x2a62c8, 0x1f9a6a, 0x30343c, 0xe84a8a]);
      put(torso, G.pack, 'm', bp, 0, 0.3, -0.155 * bulk); put(torso, RB(0.2, 0.14, 0.05, 0.02), 'm', shade(bp, -0.06), 0, 0.22, -0.23 * bulk);
      for (const sd of [-1, 1]) put(torso, G.packStrap, 'm', shade(bp, -0.08), sd * 0.08, 0.32, 0.1 * bulk, 1, 1, 1, -0.1);
    }
    put(torso, G.neck, 's', skin, 0, 0.58, 0.005);
    if (hat === 'hood') put(torso, G.longHem, 'm', top, 0, 0.6, -0.01, 0.42, 0.3, 0.42);   // the hood's gather at the nape
    const head = joint(torso, 0, 0.61, 0.008);
    put(head, G.head, 's', skin, 0, 0.1, 0, 0.86, 1.06, 0.97);
    put(head, G.nose, 's', shade(skin, -0.03), 0, 0.086, 0.093, 0.75, 1.25, 0.9, -0.35);
    if (!mask) {
      for (const sd of [-1, 1]) put(head, G.ala, 's', shade(skin, -0.05), sd * 0.0125, 0.077, 0.09);
      const lip = fem ? 0x9a5a50 : shade(skin, -0.1);
      put(head, G.lipU, 's', lip, 0, 0.05, 0.091, 0.9, 0.8, 1, -0.25); put(head, G.lipL, 's', shade(lip, 0.04), 0, 0.0415, 0.089, 0.9, 0.85, 1, 0.3);
      put(head, G.lipLine, 'm', shade(lip, -0.3), 0, 0.0457, 0.0945, 0.8, 0.7, 1);
    }
    for (const sd of [-1, 1]) {
      put(head, G.ear, 's', skin, sd * 0.086, 0.1, -0.004, 0.45, 1, 0.75);
      if (!glasses) {
        put(head, G.sclera, 'g', 0xe8e2d8, sd * 0.031, 0.112, 0.078, 1.1, 0.75, 0.6); put(head, G.iris, 'g', 0x120c0a, sd * 0.031, 0.112, 0.086, 1, 1, 0.6);
        put(head, G.lid, 's', shade(skin, -0.04), sd * 0.031, 0.1135, 0.078, 1.12, 0.62, 0.68, -0.35);   // upper lid over the top of the eye
        put(head, G.lash, 'm', 0x140e0c, sd * 0.031, 0.1165, 0.0868, fem ? 1.05 : 0.95, fem ? 1.3 : 1, 1, 0, 0, sd * -0.12);
      }
      put(head, G.brow, 'm', hair, sd * 0.032, 0.134, 0.087, 1, 0.65, 0.8, 0, 0, sd * -0.1);
      if (glasses) put(head, G.shades, 'g', 0x14181e, sd * 0.032, 0.112, 0.09);
    }
    if (glasses) put(head, G.bridge, 'g', 0x14181e, 0, 0.116, 0.094);
    if (mask) { const mh = kind === 'sunjacket' ? top : pick([0xeef2f6, 0x6a8ac8, 0x2a2e36, 0xe8b8c8, 0xd8e8f0]); put(head, G.mask, 'm', mh, 0, 0.048, 0.06, 0.92, 1, 1); for (const sd of [-1, 1]) put(head, G.strapS, 'm', mh, sd * 0.07, 0.08, 0.0, 0.2, 1, 3, 0, Math.PI / 2); }
    // hair under the hat
    const hairCap = (scale = 1) => put(head, G.hair, 'g', hair, 0, 0.112, -0.012, 0.93 * scale, 1.06 * scale, 1.05 * scale, -0.42);
    if (hat === 'none' || hat === 'cap' || hat === 'bucket') {
      if (hairStyle === 'buzz') put(head, G.hair, 'm', hair, 0, 0.108, -0.006, 0.9, 1.0, 1.0, -0.38); else hairCap();
      if (hairStyle === 'part') put(head, G.fringe, 'g', hair, 0.03, 0.19, 0.055, 1.2, 0.6, 0.9, 0.5, 0, -0.3);
      if (hairStyle === 'short') put(head, G.fringe, 'g', hair, 0, 0.185, 0.05, 1.3, 0.5, 0.9, 0.45);
      if (hairStyle === 'long') { put(head, G.long, 'g', hair, 0, -0.03, -0.06, 1.0, 1.05, 0.44); for (const sd of [-1, 1]) put(head, G.tail, 'g', hair, sd * 0.07, 0.04, 0.0, 0.9, 1.1, 0.8); }
      if (hairStyle === 'bob') put(head, G.long, 'g', hair, 0, 0.05, -0.03, 1.08, 0.6, 0.62);
      if (hairStyle === 'tail') put(head, G.tail, 'g', hair, 0, 0.05, -0.12, 1, 1, 1, 0.35);
      if (hairStyle === 'bun' && hat === 'none') put(head, G.bun, 'g', hair, 0, 0.18, -0.085);
    } else if (fem && hat !== 'hood') put(head, G.long, 'g', hair, 0, -0.03, -0.06, 1.0, 0.85, 0.44);
    if (hat === 'nonla') { hairCap(0.97); put(head, G.nonla, 'd', 0xe6d6ac, 0, 0.24, 0); put(head, G.band, 'm', 0xc85a6a, 0, 0.2, 0, 1.15, 1, 1.15); }
    else if (hat === 'helmet') { const hh = o.helmetHex ?? pick([0xd8282e, 0xf2f2ee, 0x2a5ab8, 0x1e1e22, 0xf2c41c, 0xe86a9a, 0x8ab4d8]); put(head, G.helmet, 'g', hh, 0, 0.11, -0.005, 1, 1, 1, -0.12); put(head, G.visor, 'g', 0x1e2226, 0, 0.152, 0.118); put(head, G.strap, 'm', 0x1e1e1e, 0, 0.07, 0.0, 1, 1, 1); }
    else if (hat === 'bucket') { const bh = pick([0xf2ead8, 0x2a3040, 0xe8c8a0, 0x7a9a6a, 0xd8e2ec]); put(head, G.bucket, 'm', bh, 0, 0.2, -0.008); put(head, G.brim, 'd', bh, 0, 0.162, -0.008, 1, 1, 1, -0.05); }
    else if (hat === 'cap') { const ch = pick([0x23324e, 0xd8333a, 0xf4f2ec, 0x1e1e22, 0x2a62c8, 0xe8c040]), back = r() < 0.25; put(head, G.cap, 'm', ch, 0, 0.13, -0.004, 0.95, 0.98, 1); put(head, G.bill, 'm', ch, 0, 0.142, back ? -0.13 : 0.12, 1, 1, 1, back ? 0.1 : -0.1); }
    else if (hat === 'hard') { put(head, G.hard, 'g', 0xf2c41c, 0, 0.13, 0, 1, 1, 1); put(head, G.hardBrim, 'g', 0xf2c41c, 0, 0.135, 0.01, 1, 1, 1.05); }
    else if (hat === 'hood') { put(head, G.hood, 'm', top, 0, 0.11, -0.012, 0.96, 1.04, 1.04, -0.1); put(head, G.hoodVisor, 'd', top, 0, 0.13, 0.0, 1.0, 1, 1.2); if (fem) put(head, G.long, 'm', top, 0, -0.02, -0.075, 1.05, 0.7, 0.5); }

    const arm = (sd) => {
      const sh = joint(torso, sd * 0.172 * wide, 0.47, 0);
      if (sleeve !== 'none') put(sh, G.delt, 'm', top, 0, -0.01, 0, 1.02, 1, 0.92); else put(sh, G.delt, 's', skin, 0, -0.01, 0, 0.92, 0.92, 0.85);
      put(sh, G.upper, 's', skin, 0, 0, 0, bulk, 1, bulk);
      if (sleeve === 'short') put(sh, G.sleeve, 'm', top, 0, 0.01, 0, bulk, 1, 0.92 * bulk);
      if (sleeve === 'long') put(sh, G.longSleeve, 'm', top, 0, 0, 0, bulk, 1, bulk);
      const el = joint(sh, 0, -0.28, 0);
      put(el, G.fore, 's', skin, 0, 0, 0, bulk, 1, bulk);
      if (sleeve === 'long') { put(el, G.longFore, 'm', top, 0, 0, 0, bulk, 1, bulk); if (kind === 'sunjacket') put(el, G.cuff, 'm', top, 0, -0.22, 0, 1.15, 1, 1.1); }
      const hd = joint(el, 0, -0.255, 0);
      put(hd, G.palm, 's', skin, 0, -0.04, 0.005);
      put(hd, G.thumb, 's', skin, sd * 0.004, -0.03, 0.04, 1, 1, 1, 0.5, 0, 0);
      return { sh, el, hd };
    };
    const shoeHex = shoes === 'sneaker' ? pick([0xf4f2ee, 0xf4f2ee, 0x1e1e22, 0xd8dce4, 0xe8c8b0]) : shoes === 'shoe' ? pick([0x1c1714, 0x3a2a20, 0x23262e]) : pick([0x2a5aa0, 0x1a1a1a, 0xc03030, 0x8a6a4a, 0xe8e4dc]);
    const leg = (sd) => {
      const hp = joint(hips, sd * 0.085, -0.03, 0);
      const bare = legs !== 'pants';
      put(hp, G.thigh, 's', skin, 0, 0, 0);
      if (!bare) put(hp, G.pantThigh, 'm', bottom, 0, 0, 0);
      if (legs === 'shorts') put(hp, G.shorts, 'm', bottom, 0, 0.02, 0);
      const kn = joint(hp, 0, -0.42, 0);
      put(kn, G.shin, 's', skin, 0, 0, 0);
      if (!bare) put(kn, G.pantShin, 'm', bottom, 0, 0, 0);
      const an = joint(kn, 0, -0.42, 0);
      if (shoes === 'sandal') { put(an, G.sole, 'm', shoeHex, 0, -0.07, 0.05); put(an, G.foot, 's', skin, 0, -0.047, 0.045); put(an, G.strapS, 'm', shoeHex, 0, -0.035, 0.09); }
      else {
        put(an, G.shoe, shoes === 'shoe' ? 'g' : 'm', shoeHex, 0, -0.04, 0.05); put(an, G.sole, 'm', shoes === 'sneaker' ? 0xf4f2ee : 0x141414, 0, -0.072, 0.05);
        if (shoes === 'sneaker') {
          const lc = shoeHex === 0x1e1e22 ? 0xe8e8e4 : shade(shoeHex, -0.1);
          for (let k = 0; k < 4; k++) put(an, G.lace, 'm', lc, 0, -0.004 - 0.003 * k, 0.065 + 0.022 * k, 1, 1, 1, 0.25);
          for (const sx of [-1, 1]) put(an, G.stripe, 'm', shoeHex === 0xf4f2ee ? 0x2a3040 : 0xf4f2ee, sx * 0.0455, -0.04, 0.03, 1, 1, 1, 0.08);
          put(an, G.heel, 'm', shade(shoeHex, -0.08), 0, -0.035, -0.07, 1.25, 1, 0.3);
          put(an, G.sole, 'm', shade(shoeHex, -0.04), 0, -0.058, 0.155, 0.95, 1.4, 0.18);   // toe cap
        } else put(an, G.heel, 'g', 0x141414, 0, -0.078, -0.035, 1.25, 1, 1);
      }
      return { hp, kn, an };
    };
    const F = { root, hips, torso, head, arms: [arm(1), arm(-1)], legs: [leg(1), leg(-1)], s, ph: r() * TAU, look: r() * 20, kind, fem, kid, prop: null, skirt: null };
    // skirts hang from the hips but must follow the legs: a knee skirt moves with the hips; the long cape-skirt
    // gets its own joint so a walk can sway it and a ride can drape it
    if (legs === 'skirtK') put(hips, G.skirtK, 'm', bottom, 0, 0.06, 0, 1.0, 1, 0.82);
    if (legs === 'skirtL') { F.skirt = joint(hips, 0, 0.07, 0); put(F.skirt, G.skirtL, 'm', bottom, 0, 0, 0, 1.0, 1, 0.8); }
    // hand-held prop
    const hold = o.hold === 'auto' || o.hold === undefined ? (kid ? 'none' : pick(['none', 'none', 'none', 'umbrella', 'fan', 'bottle', 'bag', 'phone', 'cup'])) : o.hold;
    if (hold && hold !== 'none') {
      const hd = F.arms[1].hd, P = joint(hd, 0, -0.07, 0.03); F.prop = P; P.userData.kind = hold;
      if (hold === 'umbrella') { const uh = pick([0xd8333a, 0x2a62c8, 0xf2b81c, 0xe84a8a, 0x1f9a6a, 0x7a3fb8, 0xf4f2ec, 0x23324e]);
        put(P, G.stick, 'k', 0x6a6a6e, 0, -0.08, 0, 1.2, 1.0, 1.2); put(P, G.canopy, 'd', uh, 0, 0.98, 0, 1.0, 1.1, 1.0); put(P, G.canopy, 'd', shade(uh, 0.08), 0, 0.985, 0, 0.55, 0.62, 0.55); put(P, G.bun, 'g', 0x2a2a2a, 0, -0.08, 0, 0.35, 0.6, 0.35); }
      else if (hold === 'fan') { const fh = pick([0xd8333a, 0xf2b81c, 0x2a62c8, 0xe84a8a, 0xf4f2ec]); put(P, G.fan, 'd', fh, 0, 0.0, 0.05, 1, 1, 1, 0, Math.PI / 2, 0); put(P, G.stick, 'm', 0x8a6a3a, 0, -0.06, 0, 1.4, 0.12, 1.4); }
      else if (hold === 'bottle') { put(P, G.bottle, 'g', 0xbfe0f0, 0, 0.02, 0); put(P, G.bun, 'g', 0x2a62c8, 0, 0.125, 0, 0.6, 0.4, 0.6); }
      else if (hold === 'cup') { put(P, G.cup, 'g', pick([0x9a6a3a, 0xc89060, 0xe0c8a0, 0x6a8a3a, 0xe8a0b0]), 0, 0.02, 0); put(P, G.lid, 'g', 0xf0f0f0, 0, 0.085, 0, 1, 0.5, 1); put(P, G.straw, 'm', pick([0xd8333a, 0x2a2a2a, 0x1f9a6a]), 0.012, 0.15, 0, 1, 1, 1, 0, 0, 0.15); }
      else if (hold === 'bag') { const bh = pick([0xf4f2ee, 0xe8a0b0, 0xd8333a, 0x6ab0e0, 0xf2e070]); if (r() < 0.5) put(P, G.bag, 'm', bh, 0, -0.14, 0, 0.9, 1.1, 0.7); else put(P, G.tote, 'm', pick([0xe8dcc0, 0x23324e, 0x7a9a6a]), 0, -0.2, 0); }
      else if (hold === 'phone') put(P, G.phone, 'g', 0x16181c, 0, 0.0, 0.02);
      else if (hold === 'can') {   // a 20 L HDPE water can hanging from the hand by its handle (long side forward)
        const ch = o.canColor ?? pick([0x3a74c8, 0x3a74c8, 0xe6e8e2, 0x3a8a4a, 0xf2c21c]), cg = CANG[Math.floor(F.ph * 7) % CANG.length];
        put(P, cg.body, 'm', ch, 0, -0.355, -0.045, 1, 1, 1, 0, Math.PI / 2, 0); put(P, cg.cap, 'm', ch === 0xe6e8e2 ? 0x2a62b8 : 0xd8333a, 0, -0.355, -0.045, 1, 1, 1, 0, Math.PI / 2, 0);
      }
    }
    // fingers: two segments each, curled toward the palm (tight round a handle)
    F.arms.forEach((A, i) => {
      const sd = i ? -1 : 1, c = i === 1 && hold && hold !== 'none' && hold !== 'bag' ? 1.25 : 0.45;
      [-0.024, -0.008, 0.008, 0.024].forEach((z, j) => {
        const L1 = [0.026, 0.03, 0.029, 0.023][j], L2 = L1 * 0.78, a1 = -sd * c * 0.55, a2 = -sd * c * 1.35;
        let x = 0, y = -0.08;
        put(A.hd, G.finger, 's', skin, x + Math.sin(a1) * L1 / 2, y - Math.cos(a1) * L1 / 2, z, 1, L1 / 0.039, 1, 0, 0, a1);
        x += Math.sin(a1) * L1; y -= Math.cos(a1) * L1;
        put(A.hd, G.finger, 's', skin, x + Math.sin(a2) * L2 / 2, y - Math.cos(a2) * L2 / 2, z, 0.92, L2 / 0.039, 0.92, 0, 0, a2);
      });
    });
    flush(); inPerson = false;
    F.J = [hips, torso, head, ...F.arms.flatMap((A) => [A.sh, A.el, A.hd]), ...F.legs.flatMap((L) => [L.hp, L.kn, L.an])];
    if (F.skirt) F.J.push(F.skirt);
    if (F.prop) F.J.push(F.prop);
    return F;
  }

  // ---------- poses ----------
  const rest = (F) => { for (const j of F.J) j.rotation.set(0, 0, 0); F.hips.position.set(0, 0.95, 0); };
  const glance = (F, t) => 0.55 * Math.sin(t * 0.37 + F.look) * smooth(0.2, 0.7, Math.sin(t * 0.21 + F.look * 2));
  // world-up for a held prop: undo the arm chain's x rotation (good enough: the arms swing in their own plane)
  const upright = (F, i = 1, extra = 0) => { if (!F.prop) return; const A = F.arms[i]; F.prop.rotation.x = -(F.torso.rotation.x + A.sh.rotation.x + A.el.rotation.x + A.hd.rotation.x) + extra; F.prop.rotation.z = -A.sh.rotation.z * 0.8; };
  // the hand-pose that each prop wants (right arm)
  function propArm(F, t) {
    const k = F.prop?.userData.kind; if (!k) return false;
    const A = F.arms[1];
    if (k === 'umbrella') { A.sh.rotation.set(-0.45, 0, 0.12); A.el.rotation.x = -1.55; upright(F, 1, -0.12); return true; }
    if (k === 'fan') { const w = Math.sin(t * 9 + F.ph); A.sh.rotation.set(-0.35, 0, 0.25); A.el.rotation.set(-2.0 + 0.12 * w, 0.0, 0); A.hd.rotation.set(0, 0, 0.5 * w); upright(F, 1); return true; }
    if (k === 'phone') { A.sh.rotation.set(-0.55, 0, 0.05); A.el.rotation.x = -1.45; A.hd.rotation.x = 0.3; F.head.rotation.x = Math.max(F.head.rotation.x, 0.35); return true; }
    if (k === 'can') { A.sh.rotation.set(0.05 * Math.sin(t * 1.3 + F.ph), 0, -0.2); A.el.rotation.x = -0.05; A.hd.rotation.set(0, 0, 0); F.torso.rotation.z -= 0.06; upright(F); return true; }
    if (k === 'cup' || k === 'bottle') { A.sh.rotation.set(-0.25, 0, 0.08); A.el.rotation.x = -1.25; upright(F); return true; }
    return false;   // a bag just hangs and swings with the walk
  }
  function walk(F, d, v, t, o = {}) {
    o = { lean: 0, ...o };
    const k = clamp((v / F.s - 1.7) / 2.6), stride = lerp(1.35, 2.5, k) * F.s * (o.stride ?? 1), p = F.ph + TAU * d / stride;
    const amp = clamp(v / 1.3 / F.s, 0, 1.2) ** 0.7 * lerp(0.4, 0.9, k) * (o.stride ?? 1) ** 0.5, K = lerp(0.62, 1.6, k);
    F.hips.position.y = 0.95 - lerp(0.028, 0.08, k) - lerp(0.02, 0.06, k) * Math.cos(2 * p) * amp;
    F.hips.rotation.set(0, -0.1 * amp * Math.sin(p), 0.035 * amp * Math.cos(p));
    F.torso.rotation.set(0.04 + 0.28 * k + o.lean, 0.14 * amp * Math.sin(p) * (1 + k), -0.035 * amp * Math.cos(p));
    F.head.rotation.set(-0.04 - 0.2 * k, -0.12 * amp * Math.sin(p) + (o.look ?? glance(F, t)), 0);
    F.legs.forEach((L, i) => {
      const q = p + i * Math.PI;
      L.hp.rotation.x = -amp * Math.sin(q) - 0.08 * k;
      L.kn.rotation.x = 0.1 * amp + K * amp * Math.max(0, Math.cos(q + 0.25)) ** 1.5;
      L.an.rotation.x = -0.28 * amp * Math.sin(q + 0.6);
    });
    if (F.skirt) F.skirt.rotation.set(0.05 * amp * Math.sin(2 * p), 0, 0.03 * Math.cos(p));
    if (!o.arms) F.arms.forEach((A, i) => {
      const q = p + i * Math.PI;
      A.sh.rotation.set(0.85 * amp * Math.sin(q) * (1 + 0.3 * k), 0, (i ? -1 : 1) * 0.07);
      A.el.rotation.x = -(0.22 + 1.0 * k) * (0.6 + 0.4 * amp) - 0.18 * amp * (1 - Math.sin(q)) * 0.5;
    });
    if (!o.arms) propArm(F, t);
  }
  function idle(F, t, o = {}) {
    const w = Math.sin(t * 0.6 + F.ph);
    F.hips.position.y = 0.95 - 0.012 + 0.006 * Math.sin(t * 1.4 + F.ph); F.hips.rotation.z = 0.03 * w; F.torso.rotation.z = -0.025 * w;
    F.legs[0].hp.rotation.z = -0.03 + 0.03 * w; F.legs[1].hp.rotation.z = 0.03 + 0.03 * w;
    F.legs[0].kn.rotation.x = 0.05 + 0.05 * Math.max(0, w); F.legs[1].kn.rotation.x = 0.05 + 0.05 * Math.max(0, -w);
    F.head.rotation.y = o.look ?? glance(F, t);
    F.arms[0].sh.rotation.set(0.05, 0, 0.1); F.arms[0].el.rotation.x = -0.25; F.arms[1].sh.rotation.set(0.05, 0, -0.1); F.arms[1].el.rotation.x = -0.25;
    if (!o.noProp) propArm(F, t);
  }
  function squat(F, t) {
    F.hips.position.set(0, 0.34, -0.2);
    F.torso.rotation.x = 0.55 + 0.04 * Math.sin(t * 1.3 + F.ph);
    F.legs.forEach((L, i) => { L.hp.rotation.set(-1.9, 0, (i ? -1 : 1) * 0.28); L.kn.rotation.x = 2.3; L.an.rotation.x = -0.4; });
    if (F.skirt) F.skirt.rotation.x = -1.2;
  }
  function sit(F, t, h = 0.46) {
    F.hips.position.set(0, h, 0);
    F.torso.rotation.x = 0.1 + 0.03 * Math.sin(t * 1.1 + F.ph);
    F.legs.forEach((L, i) => { L.hp.rotation.set(-1.5, 0, (i ? -1 : 1) * 0.12); L.kn.rotation.x = 1.5; L.an.rotation.x = -0.05; });
    if (F.skirt) F.skirt.rotation.x = -1.0;
    F.arms.forEach((A, i) => { A.sh.rotation.set(-0.5, 0, (i ? -1 : 1) * 0.1); A.el.rotation.x = -0.6; });
  }
  // seated on a scooter: the root is the scooter's origin (feet line), hips over the seat, feet on the floorboard / pegs
  function ride(F, onBack = false) {
    rest(F);
    if (!onBack) {
      F.hips.position.set(0, 0.8 / F.s, -0.16 / F.s);
      F.torso.rotation.x = 0.16;
      F.legs.forEach((L, i) => { L.hp.rotation.set(-1.38, 0, (i ? -1 : 1) * 0.16); L.kn.rotation.x = 1.25; L.an.rotation.x = 0.1; });
      F.arms.forEach((A, i) => { A.sh.rotation.set(-0.95, 0, (i ? -1 : 1) * 0.2); A.el.rotation.set(-0.45, 0, 0); });
    } else {
      F.hips.position.set(0, 0.84 / F.s, -0.6 / F.s);
      F.torso.rotation.x = 0.04;
      F.legs.forEach((L, i) => { L.hp.rotation.set(-1.25, 0, (i ? -1 : 1) * 0.22); L.kn.rotation.x = 1.55; L.an.rotation.x = 0.2; });
      F.arms.forEach((A, i) => { A.sh.rotation.set(-0.35, 0, (i ? -1 : 1) * 0.12); A.el.rotation.x = -0.9; });
    }
    if (F.skirt) { F.skirt.rotation.x = -1.15; F.skirt.scale.set(1.15, 0.62, 1.1); }
  }

  // ---------- vehicles ----------
  const wheelG = (rad, w) => {
    const g = new THREE.Group(); buckets = new Map();
    put(g, new THREE.TorusGeometry(rad * 0.8, rad * 0.22, 10, 26).rotateY(Math.PI / 2).toNonIndexed(), 'm', 0x18181a);
    put(g, new THREE.CylinderGeometry(rad * 0.62, rad * 0.62, w * 0.7, 20).rotateZ(Math.PI / 2).toNonIndexed(), 'k', 0x9a9ea4);
    for (let i = 0; i < 5; i++) put(g, new THREE.BoxGeometry(w * 0.74, rad * 0.95, rad * 0.12).toNonIndexed(), 'k', 0xc8ccd0, 0, 0, 0, 1, 1, 1, i * TAU / 5);
    put(g, new THREE.CylinderGeometry(rad * 0.18, rad * 0.18, w * 0.9, 12).rotateZ(Math.PI / 2).toNonIndexed(), 'k', 0x6a6e74);
    return g;
  };
  const strip = (g) => { g.deleteAttribute('uv'); return g.index ? g.toNonIndexed() : g; };
  function scooter(o = {}) {
    const hex = o.color ?? pick(VEH), root = new THREE.Group(); group.add(root);
    const body = new THREE.Group(); root.add(body); buckets = new Map();
    const dk = 0x1c1c1e, trim = 0x8a8e94;
    // floorboard, front apron (leg shield) and front cowl
    put(body, strip(RB(0.36, 0.06, 0.62, 0.025)), 'm', dk, 0, 0.3, 0.12);
    put(body, strip(RB(0.42, 0.62, 0.12, 0.05, 3)), 'g', hex, 0, 0.62, 0.5, 1, 1, 1, -0.3);
    put(body, strip(RB(0.3, 0.3, 0.36, 0.1, 3)), 'g', hex, 0, 0.78, 0.6, 1, 1, 1, -0.3);
    put(body, strip(new THREE.SphereGeometry(0.17, 16, 10)), 'g', hex, 0, 0.42, 0.66, 0.85, 1.25, 1);       // front mudguard / fork cover
    // rear body: a long rounded hull under the seat
    put(body, strip(new THREE.SphereGeometry(0.3, 22, 14)), 'g', hex, 0, 0.52, -0.42, 0.68, 0.62, 1.55);
    put(body, strip(RB(0.38, 0.08, 0.5, 0.03)), 'g', shade(hex, -0.05), 0, 0.33, -0.18);
    put(body, strip(RB(0.34, 0.11, 0.78, 0.05, 3)), 'm', 0x2a2422, 0, 0.74, -0.36);   // seat
    put(body, strip(RB(0.3, 0.04, 0.12, 0.015)), 'k', trim, 0, 0.73, -0.82);          // grab rail
    put(body, strip(RB(0.16, 0.1, 0.04, 0.012)), 'm', 0xf2f2ee, 0, 0.48, -0.88);       // plate
    put(body, strip(new THREE.CylinderGeometry(0.035, 0.04, 0.42, 10)), 'k', trim, -0.13, 0.33, -0.62, 1, 1, 1, Math.PI / 2 - 0.15);   // exhaust
    // steering: column, handlebar, grips, mirrors
    const bars = joint(body, 0, 0, 0.58);
    put(bars, strip(new THREE.CylinderGeometry(0.03, 0.03, 0.45, 10)), 'k', trim, 0, 0.82, 0, 1, 1, 1, -0.3);
    put(bars, strip(RB(0.6, 0.06, 0.08, 0.025)), 'g', hex, 0, 1.03, -0.07);
    for (const sd of [-1, 1]) {
      put(bars, strip(new THREE.CylinderGeometry(0.02, 0.02, 0.1, 8)), 'm', dk, sd * 0.33, 1.03, -0.07, 1, 1, 1, 0, 0, Math.PI / 2);
      put(bars, strip(new THREE.CylinderGeometry(0.006, 0.006, 0.22, 5)), 'k', trim, sd * 0.2, 1.13, -0.05, 1, 1, 1, 0, 0, -sd * 0.3);
      put(bars, strip(RB(0.1, 0.06, 0.015, 0.012)), 'k', 0x2a2e34, sd * 0.24, 1.24, -0.05);
    }
    put(bars, strip(new THREE.SphereGeometry(0.06, 12, 8)), 'g', 0xf6f2e6, 0, 0.98, 0.06, 1.3, 0.75, 0.7);
    if (o.delivery) { const bh = o.boxHex ?? pick([0x1fae5a, 0xee6a1c, 0xd8282e]);
      put(body, strip(RB(0.46, 0.42, 0.44, 0.04)), 'm', bh, 0, 1.03, -0.68); put(body, strip(RB(0.47, 0.06, 0.45, 0.02)), 'm', 0xf4f2ee, 0, 1.12, -0.68); }
    flush();
    const tl = new THREE.Mesh(RB(0.14, 0.05, 0.03, 0.012), tailM); tl.position.set(0, 0.62, -0.88); body.add(tl);
    const hl = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), lampM); hl.position.set(0, 0.98, 0.075); hl.scale.set(1.2, 0.7, 0.4); bars.add(hl);
    const wheels = [0.66, -0.58].map((z) => { const w = wheelG(0.25, 0.1); flush(); w.position.set(0, 0.25, z); body.add(w); return w; });
    const S = { root, body, bars, wheels, rider: null, pillion: null };
    if (o.rider !== null && o.rider !== false) {
      const Rf = o.rider && o.rider.root ? o.rider : person({ hat: 'helmet', hold: 'none', ...(o.delivery ? { kind: 'delivery' } : {}), ...(o.person ?? {}) });
      root.add(Rf.root); Rf.root.position.set(0, 0, 0); ride(Rf, false); S.rider = Rf;
    }
    if (o.pillion) {
      const Pf = o.pillion.root ? o.pillion : person({ hat: r() < 0.7 ? 'helmet' : 'nonla', hold: 'none', kind: r() < 0.5 ? 'sunjacket' : 'auto', ...(o.pillionPerson ?? {}) });
      if (Pf.kind === 'kid' || Pf.kind === 'delivery') {}
      root.add(Pf.root); Pf.root.position.set(0, 0, 0); ride(Pf, true); S.pillion = Pf;
    }
    return S;
  }
  // ---------- cars ----------
  // Vietnamese plates (white, black border, "51K-123.45"): one atlas of 16, each car takes a cell
  let plateT = null, plateM = null;
  const plateAtlas = () => {
    if (plateT) return plateT;
    const c = document.createElement('canvas'); c.width = 512; c.height = 512;
    const x = c.getContext('2d'), q = rng(99), n = () => Math.floor(q() * 10);
    const PRE = ['30', '29', '51', '43', '92', '77', '59', '36', '75', '65'], SER = 'ABCDEFGHKL';
    for (let i = 0; i < 16; i++) {
      const cx = (i % 2) * 256, cy = Math.floor(i / 2) * 64;
      x.fillStyle = '#f2f2ee'; x.fillRect(cx + 3, cy + 3, 250, 58);
      x.strokeStyle = '#151515'; x.lineWidth = 4; x.strokeRect(cx + 8, cy + 8, 240, 48);
      x.fillStyle = '#121212'; x.font = 'bold 40px Arial, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle';
      x.fillText(`${PRE[Math.floor(q() * PRE.length)]}${SER[Math.floor(q() * SER.length)]}-${n()}${n()}${n()}.${n()}${n()}`, cx + 128, cy + 34, 226);
    }
    plateT = new THREE.CanvasTexture(c); plateT.colorSpace = THREE.SRGBColorSpace; plateT.anisotropy = 8;
    return plateT;
  };
  const plate = (parent, i, x, y, z, ry = 0, bend = null) => {
    if (bend) ({ x, y, z } = bend(new THREE.Vector3(x, y, z), false));
    const g = new THREE.PlaneGeometry(0.52, 0.12), uv = g.attributes.uv, cx = (i % 2) / 2, cy = 1 - (Math.floor(i / 2) + 1) / 8;
    for (let k = 0; k < uv.count; k++) uv.setXY(k, cx + uv.getX(k) * 0.5, cy + uv.getY(k) / 8);
    plateM ??= fogMat(C, { map: plateAtlas(), roughness: 0.5 });
    const m = new THREE.Mesh(g, plateM); m.position.set(x, y, z); m.rotation.y = ry; parent.add(m);
  };
  // alloy wheel: rounded tyre, rim barrel, brake disc behind five twin spokes, hub, lug nuts. Outer face at +x
  const carWheel = (rw, tw, sp) => {
    const g = new THREE.Group(); buckets = new Map();
    const rr = rw * 0.66, h = tw / 2;
    const tp = [[rr * 0.98, -h * 0.86], [rw * 0.9, -h], [rw * 0.985, -h * 0.84], [rw, -h * 0.5], [rw, h * 0.5], [rw * 0.985, h * 0.84], [rw * 0.9, h], [rr * 0.98, h * 0.86]];
    put(g, lathe(tp, 40).rotateZ(-Math.PI / 2), 'd', 0x17171a);                                                     // tyre
    put(g, new THREE.CylinderGeometry(rr, rr, tw * 0.86, 32, 1, true).rotateZ(Math.PI / 2), 'd', 0x2a2c30);         // barrel
    put(g, new THREE.CylinderGeometry(rr * 0.97, rr * 0.97, 0.01, 32).rotateZ(Math.PI / 2), 'm', 0x141518, -h * 0.1); // dark back
    put(g, new THREE.CylinderGeometry(rr * 0.8, rr * 0.8, 0.016, 32).rotateZ(Math.PI / 2), 'k', 0x80838a, h * 0.15);  // brake disc
    put(g, new THREE.TorusGeometry(rr * 0.97, 0.013, 6, 40).rotateY(Math.PI / 2), 'c', 0xe2e4e8, h * 0.8);             // rim lip
    for (let i = 0; i < 5; i++) for (const d of [-0.12, 0.12])
      put(g, new THREE.BoxGeometry(0.028, rr * 0.8, 0.03).translate(0, rr * 0.52, 0), 'k', sp, h * 0.66, 0, 0, 1, 1, 1, i * TAU / 5 + d);
    put(g, new THREE.CylinderGeometry(rr * 0.22, rr * 0.27, 0.05, 20).rotateZ(-Math.PI / 2), 'k', sp, h * 0.66);       // hub
    put(g, new THREE.CylinderGeometry(rr * 0.1, rr * 0.1, 0.012, 16).rotateZ(Math.PI / 2), 'b', 0x1a1b1e, h * 0.66 + 0.03);  // centre cap
    for (let i = 0; i < 5; i++) { const a = i * TAU / 5 + 0.63;
      put(g, new THREE.CylinderGeometry(0.009, 0.009, 0.02, 6).rotateZ(Math.PI / 2), 'c', 0xd4d6da, h * 0.66 + 0.02, Math.cos(a) * rr * 0.17, Math.sin(a) * rr * 0.17); }
    return g;
  };
  // pearl white (kept below pure white so it never blows out in the noon sun), black, silvers, deep red, navy,
  // champagne, teal, burnt orange, olive
  const CARPAL = [0xcfcfcb, 0xcfcfcb, 0xcfcfcb, 0x141518, 0x141518, 0xa2a6ac, 0x6c7176, 0x8e1418, 0x1b2d5c, 0xa88e6a, 0x1a5862, 0xb8501a, 0x3c4838];
  // L/W length/width, rw wheel radius, tw tyre width, wb wheelbase, y0 sill, belt beltline, roof, hood (front top),
  // cowl (screen base z), aT/cT (roof front/back z), cB (rear glass foot z); deck: a sedan boot
  const CARS = {
    hatch: { L: 3.95, W: 1.72, rw: 0.31, tw: 0.2, wb: 2.5, y0: 0.2, belt: 0.98, roof: 1.48, hood: 0.84, cowl: 0.9, aT: 0.15, cT: -1.42, cB: -1.82 },
    sedan: { L: 4.52, W: 1.78, rw: 0.32, tw: 0.21, wb: 2.7, y0: 0.2, belt: 0.95, roof: 1.45, hood: 0.82, cowl: 1.0, aT: 0.2, cT: -1.0, cB: -1.62, deck: true },
    cuv: { L: 4.32, W: 1.82, rw: 0.34, tw: 0.22, wb: 2.62, y0: 0.24, belt: 1.05, roof: 1.6, hood: 0.96, cowl: 0.98, aT: 0.15, cT: -1.62, cB: -2.04 },
    suv: { L: 4.68, W: 1.88, rw: 0.37, tw: 0.24, wb: 2.8, y0: 0.27, belt: 1.12, roof: 1.76, hood: 1.04, cowl: 1.14, aT: 0.32, cT: -2.0, cB: -2.24 },
  };
  let amberM = null;
  // turn a surface inside out (seen from within: wheel-well liners)
  const inward = (g) => { g = g.index ? g.toNonIndexed() : g; for (const k of ['position', 'normal']) { const a = g.attributes[k].array; for (let i = 0; i < a.length; i += 9) for (let j = 0; j < 3; j++) { const t = a[i + 3 + j]; a[i + 3 + j] = a[i + 6 + j]; a[i + 6 + j] = t; } } const n = g.attributes.normal.array; for (let i = 0; i < n.length; i++) n[i] = -n[i]; return g; };
  // smooth normals for an extruded shell: the flat side caps (ExtrudeGeometry group 0) keep their face normal, the
  // rest is averaged across edges under `ang` so bevels and crowned panels shade round
  const crease = (g, ang = 0.7) => {
    const P = g.attributes.position.array, n = P.length / 9, F = new Float32Array(n * 3), cap = new Uint8Array(n);
    for (const gr of g.groups) if (gr.materialIndex === 0) for (let f = gr.start / 3; f < (gr.start + gr.count) / 3 && f < n; f++) cap[f] = 1;
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
    for (let f = 0; f < n; f++) { a.fromArray(P, f * 9); b.fromArray(P, f * 9 + 3).sub(a); c.fromArray(P, f * 9 + 6).sub(a); b.cross(c).normalize().toArray(F, f * 3); }
    const key = (i) => `${Math.round(P[i] * 2e3)},${Math.round(P[i + 1] * 2e3)},${Math.round(P[i + 2] * 2e3)}`, M = new Map();
    for (let v = 0; v < n * 3; v++) { const f = (v / 3) | 0; if (cap[f]) continue; const k = key(v * 3); let l = M.get(k); if (!l) M.set(k, l = []); l.push(f); }
    const N = new Float32Array(P.length), cs = Math.cos(ang);
    for (let v = 0; v < n * 3; v++) {
      const f = (v / 3) | 0; let x = F[f * 3], y = F[f * 3 + 1], z = F[f * 3 + 2];
      if (!cap[f]) { let sx = 0, sy = 0, sz = 0;
        for (const h of M.get(key(v * 3))) if (F[h * 3] * x + F[h * 3 + 1] * y + F[h * 3 + 2] * z > cs) { sx += F[h * 3]; sy += F[h * 3 + 1]; sz += F[h * 3 + 2]; }
        const l = Math.hypot(sx, sy, sz); if (l > 1e-6) { x = sx / l; y = sy / l; z = sz / l; } }
      N[v * 3] = x; N[v * 3 + 1] = y; N[v * 3 + 2] = z;
    }
    g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
  };
  function car(o = {}) {
    // one draw from the shared stream (as before), the rest from the car's own, so the street's other picks stay put
    const rc = rng(Math.floor(r() * 4294967295) + 1), pc = (a) => a[Math.floor(rc() * a.length)];
    const v = o.variant ?? pc(['hatch', 'sedan', 'sedan', 'cuv', 'cuv', 'suv']), S = CARS[v];
    const { L, W, rw, tw, wb, y0, belt, roof, hood, cowl, aT, cT, cB } = S;
    const hex = o.color ?? pc(CARPAL), tall = v === 'cuv' || v === 'suv', BLK = 0x111214, SEAM = 0x0b0b0d;
    const twoTone = tall && hex !== 0x141518 && rc() < 0.5, roofHex = twoTone ? BLK : hex, roofFin = twoTone ? 'b' : 'p';
    const root = new THREE.Group(); group.add(root);
    const body = new THREE.Group(); root.add(body); buckets = new Map();
    const BEV = 0.08, zf = L / 2, zr = -L / 2, wc = wb / 2, ra = rw + 0.07, hw = W / 2;   // ra: the arch as seen (after the bevel)
    // side silhouettes (z forward, y up), extruded across the width with a soft bevel (which grows the outline by bev)
    const side = (pts, w, bev, steps = 1) => {
      const sh = new THREE.Shape(pts.map(([z, y]) => new THREE.Vector2(z, y)));
      return new THREE.ExtrudeGeometry(sh, { depth: w - 2 * bev, steps, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 5, curveSegments: 8 })
        .translate(0, 0, -(w - 2 * bev) / 2).rotateY(-Math.PI / 2);
    };
    // the body is built flat-sided, then bent: nose and tail rounded in plan, the nose top rolled back, hood and boot
    // crowned; the glasshouse (gl) leans in (tumblehome), its screens wrap round and its roof crowns
    const bend = (q, gl) => {
      const u = Math.min((q.x / hw) ** 2, 1);
      if (gl) { const k = clamp((q.y - belt) / (roof - belt));
        q.z += -0.07 * u * smooth(aT - 0.15, cowl + 0.05, q.z) + 0.06 * u * smooth(cT + 0.15, cB - 0.05, q.z);
        q.x *= 1 - 0.06 * k; q.y += 0.035 * (1 - u) * k; }
      else q.y += 0.035 * (1 - u) * smooth(belt - 0.35, belt, q.y);
      q.z += -0.14 * u * smooth(zf - 0.45, zf + 0.08, q.z) - 0.07 * smooth(hood - 0.4, hood, q.y) * smooth(zf - 0.6, zf + 0.08, q.z)
        + 0.11 * u * smooth(zr + 0.45, zr - 0.08, q.z) + 0.03 * smooth(belt - 0.45, belt, q.y) * smooth(zr + 0.5, zr - 0.08, q.z);
      return q;
    };
    const _q = new THREE.Vector3(), _M = new THREE.Matrix4(), _Q = new THREE.Quaternion(), _E = new THREE.Euler(), _S = new THREE.Vector3();
    const bent = (g, gl, x = 0, y = 0, z = 0, sx = 1, sy = 1, sz = 1, rx = 0, ry = 0, rz = 0) => {
      g = g.index ? g.toNonIndexed() : g;
      g.applyMatrix4(_M.compose(_q.set(x, y, z), _Q.setFromEuler(_E.set(rx, ry, rz)), _S.set(sx, sy, sz)));
      const A = g.attributes.position; for (let i = 0; i < A.count; i++) { bend(_q.fromBufferAttribute(A, i), gl); A.setXYZ(i, _q.x, _q.y, _q.z); }
      return g;
    };
    const bput = (g, fin, hex, ...t) => put(body, bent(g, false, ...t), fin, hex);
    const gput = (g, fin, hex, ...t) => put(body, bent(g, true, ...t), fin, hex);
    const arch = (zc) => { const p = []; for (let i = 0; i <= 16; i++) { const a = Math.PI * (1 - i / 16); p.push([zc + (ra + BEV) * Math.cos(a), rw + (ra + BEV) * Math.sin(a)]); } return p; };
    const seg = (fin, hex, w, th, a, b, x) => {   // a thin bar on the body side from a=[z,y] to b=[z,y]
      const dz = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dz, dy);
      bput(RB(w, len, th, Math.min(w, th) * 0.45, 1), fin, hex, x, (a[1] + b[1]) / 2, (a[0] + b[0]) / 2, 1, 1, 1, Math.atan2(dz, dy));
    };
    // ---- shell ----
    const lower = [[zr + 0.1, y0 + 0.06], [zr + 0.25, y0], [-wc - ra - BEV, y0], ...arch(-wc), [-wc + ra + BEV, y0], [wc - ra - BEV, y0], ...arch(wc), [wc + ra + BEV, y0],
      [zf - 0.28, y0], [zf - 0.08, y0 + 0.1], [zf - 0.01, y0 + 0.3], [zf, hood - 0.16], [zf - 0.06, hood - 0.05], [zf - 0.3, hood], [cowl, belt - 0.03],
      ...(S.deck ? [[cB, belt + 0.02], [zr + 0.14, belt + 0.06], [zr + 0.03, belt + 0.03]] : [[cB, belt]]),
      [zr, belt - 0.12], [zr - 0.02, y0 + 0.4], [zr + 0.02, y0 + 0.15]];
    put(body, crease(bent(side(lower, W, BEV, 14), false)), 'p', hex);
    // glasshouse: black frit frame, tinted glass, roof panel
    const gh = [[cowl + 0.02, belt - 0.05], [aT, roof - 0.04], [cT, roof - 0.04], [cB - 0.02, belt - 0.05]];
    put(body, crease(bent(side([[cowl + 0.06, belt - 0.07], [aT + 0.01, roof - 0.005], [cT - 0.02, roof - 0.005], [cB - 0.06, belt - 0.07]], W * 0.85, 0.03, 10), true)), 'b', BLK);
    const glass = new THREE.Mesh(crease(bent(side(gh, W * 0.86, 0.03, 10), true)), gloss('q')); glass.castShadow = true; body.add(glass);
    put(body, crease(bent(side([[aT + 0.06, roof], [cT - 0.04, roof], [cT - 0.1, roof - 0.07], [aT + 0.12, roof - 0.07]], W * 0.88, 0.035, 10), true)), roofFin, roofHex);
    const bz = lerp(aT, cT, 0.42) + 0.05, xs = W * 0.43;
    for (const sd of [-1, 1]) {
      const X = sd * xs, Xo = sd * (W / 2 + 0.003);
      // pillars: A (body or black), B (piano black), C (body) or a black D on the SUV
      gput(side([[cowl + 0.05, belt - 0.04], [cowl - 0.06, belt - 0.04], [aT - 0.07, roof - 0.02], [aT + 0.04, roof - 0.02]], 0.045, 0.015), roofFin, roofHex, X);
      gput(side([[bz + 0.07, belt - 0.04], [bz - 0.07, belt - 0.04], [bz - 0.11, roof - 0.03], [bz + 0.03, roof - 0.03]], 0.045, 0.015), 'b', BLK, X);
      if (v === 'suv') gput(side([[cT + 0.16, roof - 0.03], [cT, roof - 0.03], [cB - 0.02, belt - 0.04], [cB + 0.2, belt - 0.04]], 0.045, 0.015), 'b', BLK, X);
      else gput(side([[cT + (v === 'sedan' ? 0.22 : 0.34), roof - 0.03], [cT, roof - 0.03], [cB - 0.02, belt - 0.04], [cB + (v === 'sedan' ? 0.3 : 0.5), belt - 0.04]], 0.045, 0.015), 'p', hex, X);
      // door shut lines, a shoulder crease, chrome handles
      seg('m', SEAM, 0.006, 0.01, [wc - ra - 0.04, y0 + 0.02], [cowl - 0.02, belt - 0.02], Xo);
      seg('m', SEAM, 0.006, 0.01, [bz + 0.05, y0 + 0.02], [bz + 0.07, belt - 0.02], Xo);
      seg('m', SEAM, 0.006, 0.01, [-wc + ra + 0.06, y0 + 0.14], [S.deck ? cB + 0.32 : cT + 0.12, belt - 0.02], Xo);
      bput(RB(0.012, 0.016, wb + 0.5, 0.005, 1), 'p', shade(hex, hex === 0x141518 ? 0.06 : -0.07), Xo, belt - 0.2, 0.05);
      for (const z of [bz + 0.32, bz - 0.5]) bput(RB(0.03, 0.032, 0.17, 0.013, 2), 'c', 0xd8dade, sd * (W / 2 + 0.01), belt - 0.09, z);
      // mirrors: black arm + body (or black) cap with an amber repeater
      bput(RB(0.06, 0.05, 0.12, 0.02), 'b', BLK, sd * (W / 2 + 0.02), belt + 0.04, cowl - 0.2);
      bput(RB(0.17, 0.11, 0.15, 0.045, 3), roofFin, roofHex, sd * (W / 2 + 0.12), belt + 0.1, cowl - 0.22);
      // black arch cladding and sill on the crossovers; wheel-well liners on all
      if (tall) {
        for (const zc of [wc, -wc]) put(body, new THREE.TorusGeometry(ra + 0.025, 0.045, 6, 22, Math.PI).rotateY(Math.PI / 2), 'm', 0x1c1d20, sd * (W / 2 - 0.025), rw, zc);
        bput(RB(0.05, 0.11, wb - 2 * ra - 0.06, 0.02), 'm', 0x1c1d20, sd * (W / 2 + 0.005), y0 + 0.02, 0);
      }
    }
    for (const zc of [wc, -wc]) put(body, inward(new THREE.CylinderGeometry(ra, ra, W - 0.12, 22, 1, true, 0, Math.PI).rotateZ(Math.PI / 2)), 'd', 0x0a0a0b, 0, rw, zc);
    // wipers, shark fin, roof rails, spoiler
    for (const x of [-0.42, 0.18]) bput(RB(0.56, 0.014, 0.022, 0.006, 1), 'm', BLK, x, belt + 0.0, cowl - 0.05, 1, 1, 1, 0, 0.12, 0.04);
    bput(RB(0.06, 0.07, 0.17, 0.028), 'b', BLK, 0, roof + 0.05, cT + 0.25);
    if (tall) for (const sd of [-1, 1]) {
      bput(RB(0.035, 0.035, (aT - cT) * 0.86, 0.014), 'k', 0xb4b8be, sd * W * 0.37, roof + 0.075, (aT + cT) / 2 - 0.05);
      for (const z of [aT - 0.12, cT + 0.12]) bput(RB(0.05, 0.05, 0.1, 0.018), 'k', 0x3a3c40, sd * W * 0.37, roof + 0.04, z);
    }
    if (v === 'hatch' || v === 'cuv') bput(RB(W * 0.74, 0.035, 0.2, 0.015), roofFin, roofHex, 0, roof + 0.01, cT - 0.06);
    if (v === 'sedan') bput(RB(W * 0.7, 0.025, 0.06, 0.012), 'p', hex, 0, belt + 0.1, zr + 0.12);
    // ---- front ----
    const FZ = zf + BEV - 0.01;
    if (v === 'suv') {   // tall upright grille with slats
      bput(RB(W * 0.52, 0.3, 0.06, 0.03), 'b', 0x0c0d0f, 0, hood - 0.3, FZ - 0.02);
      for (let i = 0; i < 5; i++) bput(RB(W * 0.5, 0.014, 0.03, 0.006, 1), i % 2 ? 'b' : 'c', i % 2 ? 0x2a2c30 : 0xc8cace, 0, hood - 0.42 + i * 0.06, FZ + 0.015);
    } else {
      bput(RB(W * 0.4, 0.1, 0.05, 0.03), 'b', 0x0c0d0f, 0, hood - 0.2, FZ - 0.01);
      bput(RB(W * 0.4, 0.014, 0.03, 0.006, 1), 'c', 0xd0d2d6, 0, hood - 0.14, FZ + 0.02);
    }
    bput(RB(W * 0.6, 0.15, 0.05, 0.04), 'm', 0x0d0d0f, 0, y0 + 0.17, FZ - 0.03);                       // lower intake
    for (let i = 0; i < 2; i++) bput(RB(W * 0.58, 0.012, 0.03, 0.005, 1), 'b', 0x26282c, 0, y0 + 0.13 + i * 0.07, FZ);
    for (const sd of [-1, 1]) {
      bput(RB(0.38, 0.12, 0.08, 0.035), 'b', 0x0e0f12, sd * W * 0.33, hood - 0.14, FZ - 0.005);   // lamp housing
      for (const k of [0.06, 0.15]) bput(new THREE.SphereGeometry(0.036, 14, 10), 'c', 0xf0f2f4, sd * W * (0.33 - 0.06 + k * 0.5), hood - 0.15, FZ + 0.03, 1, 1, 0.5);
      bput(RB(0.1, 0.06, 0.03, 0.02), 'c', 0xc8cacc, sd * W * 0.36, y0 + 0.2, FZ - 0.04);              // fog lamp bezel
    }
    flush();
    if (!amberM) amberM = mat({ color: 0xffa52a, emissive: 0xff8a12, emissiveIntensity: 0.35, roughness: 0.3 });
    const lit = (g, m, x, y, z, ry = 0) => body.add(new THREE.Mesh(bent(g, false, x, y, z, 1, 1, 1, 0, ry), m));
    for (const sd of [-1, 1]) {
      lit(RB(0.34, 0.016, 0.02, 0.007, 1), lampM, sd * W * 0.33, hood - 0.09, FZ + 0.03);            // LED daytime strip
      lit(RB(0.012, 0.012, 0.09, 0.005, 1), amberM, sd * (W / 2 + 0.205), belt + 0.07, cowl - 0.2);             // mirror repeater
    }
    if (v === 'suv' || v === 'cuv') lit(RB(W * 0.36, 0.012, 0.02, 0.005, 1), lampM, 0, hood - 0.08, FZ + 0.01); // light bar across the nose
    plate(body, Math.floor(rc() * 16), 0, y0 + 0.27, FZ + 0.03, 0, bend);
    // ---- rear ----
    const RZ = zr - BEV - 0.02, ty = S.deck ? belt - 0.08 : belt - 0.14;
    for (const sd of [-1, 1]) {
      lit(RB(0.4, 0.12, 0.06, 0.035), tailM, sd * W * 0.35, ty, RZ + 0.02);
      lit(RB(0.03, 0.1, 0.24, 0.014), tailM, sd * (W / 2 + 0.004), ty, zr + 0.14);                          // lamp wrapping onto the flank
    }
    if (v !== 'hatch') lit(RB(W * 0.48, 0.022, 0.03, 0.01), tailM, 0, ty + 0.02, RZ - 0.005);                     // light bar
    buckets = new Map();
    bput(RB(W * 0.86, 0.1, 0.1, 0.03), 'm', 0x15161a, 0, y0 + 0.0, zr + 0.14);                          // diffuser
    bput(RB(W * 0.78, 0.13, 0.05, 0.03), 'm', 0x16171a, 0, y0 + 0.12, RZ + 0.03);                       // black lower valance
    for (const sd of [-1, 1]) bput(RB(0.48, 0.17, 0.05, 0.04), 'b', 0x0b0b0d, sd * W * 0.35, ty, RZ + 0.035);   // lamp surrounds
    bput(RB(W * 0.9, 0.01, 0.02, 0.004, 1), 'm', SEAM, 0, y0 + 0.3, RZ + 0.05);                          // bumper line
    if (S.deck) {   // boot lid shut lines
      bput(RB(W * 0.36, 0.008, 0.02, 0.003, 1), 'm', SEAM, 0, ty - 0.09, RZ + 0.045);
      for (const sd of [-1, 1]) bput(RB(0.008, belt - ty + 0.09, 0.02, 0.003, 1), 'm', SEAM, sd * W * 0.18, (belt + ty - 0.09) / 2, RZ + 0.045);
    } else bput(RB(W * 0.5, 0.008, 0.02, 0.003, 1), 'm', SEAM, 0, ty - 0.1, RZ + 0.045);
    for (const sd of [-1, 1]) bput(RB(0.12, 0.025, 0.02, 0.008, 1), 'm', 0x8a1010, sd * W * 0.38, y0 + 0.14, zr - 0.07);   // reflectors
    if (!S.deck) bput(RB(0.34, 0.014, 0.022, 0.006, 1), 'm', BLK, 0.06, belt + 0.12, cB - 0.04, 1, 1, 1, 0.5, 0, 0.2);     // rear wiper
    flush();
    plate(body, Math.floor(rc() * 16), 0, S.deck ? belt - 0.28 : y0 + 0.44, RZ + 0.0, Math.PI, bend);
    // ---- wheels (and calipers, which do not turn) ----
    const sp = pc([0xd2d5da, 0xd2d5da, 0x3a3c40, 0x9a9ea4]), cal = rc() < 0.35 ? pc([0xc81e1e, 0xd8a01c]) : 0x3a3c40;
    buckets = new Map();
    for (const sd of [-1, 1]) for (const zc of [wc, -wc])
      put(body, RB(0.04, 0.13, 0.09, 0.015), 'g', cal, sd * (W / 2 - 0.07 - tw * 0.4), rw + rw * 0.4, zc - 0.07);
    flush();
    const wheels = [[-1, wc], [1, wc], [-1, -wc], [1, -wc]].map(([sd, z]) => {
      const w = carWheel(rw, tw, sp); flush(); w.position.set(sd * (W / 2 - 0.07 - tw / 2), rw, z); w.scale.x = sd; body.add(w); return w; });
    return { root, body, wheels, rw };
  }

  // ---------- actors ----------
  const actors = [];
  const yOf = (path, x, z) => (typeof path.y === 'function' ? path.y(x, z) : path.y ?? 0);
  // walks a→b at speed v, U-turns, loops forever
  function walker(path, o = {}) {
    const F = o.F ?? person(o.person ?? {});
    const [ax, az] = path.a, [bx, bz] = path.b, L = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / L, uz = (bz - az) / L;
    const v = o.v ?? R(1.0, 1.45) * F.s, off = o.off ?? r() * 2 * L, wob = o.wobble ?? 0.2;
    const A = { F, fn: (t) => {
      const sp = v * t + off, m = Math.floor(sp / L), u = mod(sp, L), fwd = m % 2 === 0, d = fwd ? u : L - u;
      rest(F); walk(F, sp, v, t, { lean: o.lean ?? 0 });
      const side = wob * Math.sin(0.4 * t + F.ph), x = ax + ux * d - uz * side, z = az + uz * d + ux * side;
      const yaw = Math.atan2(fwd ? ux : -ux, fwd ? uz : -uz), turn = 1 - smooth(0, 1.0, u);
      F.root.position.set(x, yOf(path, x, z), z); F.root.rotation.y = yaw + turn * 1.3;
    } };
    actors.push(A); return A;
  }
  // a scooter or car along a lane a→b at speed v; it wraps around and shrinks away at the two ends
  function rider(path, o = {}) {
    const veh = o.kind === 'car' ? car(o) : scooter(o);
    const [ax, az] = path.a, [bx, bz] = path.b, L = Math.hypot(bx - ax, bz - az), ux = (bx - ax) / L, uz = (bz - az) / L;
    const v = o.v ?? (o.kind === 'car' ? R(7, 10) : R(5, 8.5)), off = o.off ?? r() * L, yaw = Math.atan2(ux, uz), fadeL = o.fade ?? 6;
    const A = { F: { root: veh.root }, veh, fn: (t) => {
      const d = mod(off + v * t, L), x = ax + ux * d, z = az + uz * d, f = Math.max(0.001, smooth(0, fadeL, d) * (1 - smooth(L - fadeL, L, d)));
      const tilt = o.kind === 'car' ? 0 : 0.035 * Math.sin(0.5 * t + off);
      veh.root.position.set(x, yOf(path, x, z), z); veh.root.rotation.set(0, yaw, tilt, 'YXZ'); veh.root.scale.setScalar(f);
      veh.wheels.forEach((w) => { w.rotation.x = d / (veh.rw ?? 0.25); });
      if (veh.bars) veh.bars.rotation.y = 0.04 * Math.sin(0.7 * t + off);
      for (const [P, back] of [[veh.rider, false], [veh.pillion, true]]) if (P) { ride(P, back); P.head.rotation.y = back ? 0.35 * Math.sin(t * 0.6 + P.ph) : 0.08 * Math.sin(t * 0.4 + P.ph); }
    } };
    actors.push(A); return A;
  }
  // somebody standing (or sitting) in place doing a small thing
  function stander(x, z, ry = 0, o = {}) {
    const act = o.act ?? pick(['idle', 'fan', 'drink', 'phone', 'wipe', 'talk']);
    const pp = { ...(o.person ?? {}) };
    if (pp.hold === undefined) pp.hold = act === 'fan' ? 'fan' : act === 'drink' ? pick(['cup', 'bottle']) : act === 'phone' ? 'phone' : act === 'umbrella' ? 'umbrella' : 'none';
    const F = o.F ?? person(pp), y = o.y ?? 0.42;
    const A = { F, fn: (t) => {
      rest(F);
      if (act === 'sit') { sit(F, t, o.seat ?? 0.46); propArm(F, t); }
      else idle(F, t, { noProp: act === 'drink' || act === 'wipe' || act === 'talk' });
      const A1 = F.arms[1], A0 = F.arms[0];
      if (act === 'drink') {
        const u = mod(t * 0.22 + F.ph, 1), sip = smooth(0.55, 0.68, u) * (1 - smooth(0.82, 0.95, u));
        A1.sh.rotation.set(-0.25 - 0.85 * sip, 0, 0.08 + 0.25 * sip); A1.el.rotation.x = -1.25 - 0.85 * sip; F.head.rotation.x = -0.25 * sip; upright(F, 1, 0.9 * sip);
      } else if (act === 'wipe') {
        const u = mod(t * 0.2 + F.ph, 1), wp = smooth(0.4, 0.5, u) * (1 - smooth(0.7, 0.8, u));
        A0.sh.rotation.set(-0.2 - 1.9 * wp, 0, -0.35 * wp); A0.el.rotation.x = -0.4 - 1.5 * wp; F.head.rotation.x = 0.15 - 0.2 * wp;
      } else if (act === 'talk') {
        const g = Math.sin(t * 2.3 + F.ph), g2 = Math.sin(t * 1.7 + F.ph * 2);
        A1.sh.rotation.set(-0.5 - 0.2 * g, 0, 0.15); A1.el.rotation.x = -1.1 - 0.3 * g2; A1.hd.rotation.z = 0.3 * g;
        F.head.rotation.set(0.05 * Math.sin(t * 3.1 + F.ph), (o.lookAt ?? 0) + 0.15 * g2, 0.05 * g);
      }
      F.root.position.set(x, y, z); F.root.rotation.y = ry;
    } };
    actors.push(A); return A;
  }

  const camV = new THREE.Vector3();
  function update(t, cam) {
    if (cam) camV.copy(cam.position ?? cam);
    for (const A of actors) {
      A.fn(t);
      if (cam) { const p = A.F.root.position; A.F.root.visible = Math.hypot(p.x - camV.x, p.z - camV.z) < 180; }
    }
  }
  function dispose() {
    C.scene.remove(group); group.traverse((o) => { if (o.geometry) o.geometry.dispose(); });
    for (const k in glossM) glossM[k].dispose(); plateM?.dispose(); plateT?.dispose(); amberM?.dispose();
  }
  return { group, person, walk, idle, sit, squat, rest, ride, scooter, car, walker, rider, stander, update, dispose, actors };
}
