// Close-range detail for the town street, for shots where the camera stands on the pavement: textured asphalt with
// lane paint, patches, cracks and puddles; tiled pavements and kerbs; shop signboards with Vietnamese lettering;
// air-conditioner units, window grilles, electricity meters and goods inside the open shops. Everything is drawn on
// canvases once (no image files) and fogged like the plain (makePlain's propU / PROP_FOG).
// Facade pieces are children of the house meshes of a breakable addTown, so they come down with the house.
import * as THREE from 'three';
import { rng } from './kit.js';
import { ROAD_Z } from './plain.js';

// MeshStandardMaterial with the plain's distance fog
// matte by default: painted walls, cloth, skin and leaves in midday sun have no broad sheen; low roughness on
// non-metals read as plastic toys. Only real metal/glass/water keep their shine.
const MATTE_GLSL = /* glsl */ `
  float mtH(vec3 p){ return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
  float mtN(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(mtH(i), mtH(i + vec3(1,0,0)), f.x), mix(mtH(i + vec3(0,1,0)), mtH(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(mtH(i + vec3(0,0,1)), mtH(i + vec3(1,0,1)), f.x), mix(mtH(i + vec3(0,1,1)), mtH(i + vec3(1,1,1)), f.x), f.y), f.z); }`;
export function fogMat(C, o) {
  // physical: clear-coated paint / piano-black trim (MeshPhysicalMaterial), kept glossy like the metals
  // cloth: a person's clothes and hair — creases and weave drawn in the body part's own space (they move with the
  // limb), and C.dustU.value (0…1) settles the street's dust on them after a collapse
  const { physical, cloth, ...oo } = o; o = oo;
  const metal = physical || (o.metalness || 0) >= 0.3 || (o.roughness ?? 1) < 0.15;
  const m = new (physical ? THREE.MeshPhysicalMaterial : THREE.MeshStandardMaterial)(metal ? o : { ...o, roughness: Math.max(o.roughness ?? 1, 0.9) });
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, C.propU);
    if (cloth) sh.uniforms.uDust = C.dustU ??= { value: 0 };
    sh.vertexShader = 'varying vec3 vWP, vOP;\n' + sh.vertexShader.replace('#include <project_vertex>',
      '#include <project_vertex>\n vOP = transformed;\n#ifdef USE_INSTANCING\n vWP = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;\n#else\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz;\n#endif');
    // grime and grit: a faint mottle at 0.3 m and 4 cm breaks up flat vertex colours
    const grit = cloth ? `
 float fo = mtN(vOP * vec3(9.0, 22.0, 9.0)), fr = 1.0 - abs(2.0 * mtN(vOP * vec3(14.0, 34.0, 14.0) + 3.1) - 1.0);
 // broad folds, the thin dark line of each crease, and the weave
 diffuseColor.rgb *= (0.84 + 0.24 * fo) * (1.0 - 0.32 * smoothstep(0.78, 0.97, fr)) * (0.95 + 0.08 * mtN(vOP * 260.0));
 diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.6, 0.56, 0.5), uDust * (0.35 + 0.65 * mtN(vWP * 7.0)));` :
      metal ? '' : '\n diffuseColor.rgb *= 0.9 + 0.12 * mtN(vWP * 3.0) + 0.08 * mtN(vWP * 25.0);';
    sh.fragmentShader = 'varying vec3 vWP, vOP;\n' + (cloth ? 'uniform float uDust;\n' : '') + C.PROP_HEAD + '\n' + MATTE_GLSL + '\n' + sh.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>' + grit)
      .replace('#include <fog_fragment>', C.PROP_FOG);
  };
  m.customProgramCacheKey = () => (cloth ? 'fogMatCloth' : 'fogMat');
  return m;
}

const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, rx = 1, ry = 1, srgb = true) => {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 16;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
// speckle noise over a canvas region
const speckle = (x, r, w, h, n, a, dark = true) => {
  for (let i = 0; i < n; i++) {
    const v = Math.floor(r() * 255);
    x.fillStyle = dark ? `rgba(${v},${v},${v},${a * r()})` : `rgba(255,255,255,${a * r()})`;
    const s = 1 + r() * 2.5; x.fillRect(r() * w, r() * h, s, s);
  }
};
const blotch = (x, r, w, h, n, col, rmin, rmax) => {
  for (let i = 0; i < n; i++) {
    const cx = r() * w, cy = r() * h, R = rmin + r() * (rmax - rmin);
    const g = x.createRadialGradient(cx, cy, 0, cx, cy, R);
    g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)');
    x.fillStyle = g; x.beginPath(); x.ellipse(cx, cy, R, R * (0.4 + r() * 0.6), r() * 3, 0, 7); x.fill();
  }
};
const crack = (x, r, x0, y0, len, w) => {
  x.strokeStyle = `rgba(10,10,10,${0.5 + r() * 0.4})`; x.lineWidth = w; x.beginPath(); x.moveTo(x0, y0);
  let px = x0, py = y0, a = r() * 6.28;
  for (let i = 0; i < len; i++) { a += (r() - 0.5) * 1.1; px += Math.cos(a) * 6; py += Math.sin(a) * 6; x.lineTo(px, py); if (r() < 0.06) crack(x, r, px, py, len * 0.3, w * 0.6); }
  x.stroke();
};

// ---------- asphalt: one 48 m × 10 m tile, 40 px per metre ----------
function asphalt(seed) {
  const r = rng(seed), PX = 40, w = 48 * PX, h = 10 * PX;
  const [c, x] = canvas(w, h), [cr, xr] = canvas(w / 4, h / 4);
  x.fillStyle = '#3b3b3a'; x.fillRect(0, 0, w, h);
  blotch(x, r, w, h, 260, 'rgba(70,68,64,0.35)', 20, 140);       // older, greyer seal
  blotch(x, r, w, h, 120, 'rgba(18,18,18,0.35)', 15, 90);        // oil and tyre wear
  // patched trenches: darker rectangles of newer asphalt
  for (let i = 0; i < 7; i++) { x.fillStyle = `rgba(22,22,22,${0.5 + r() * 0.3})`; x.fillRect(r() * w, r() * h, 60 + r() * 220, 30 + r() * 120); }
  speckle(x, r, w, h, 90000, 0.35); speckle(x, r, w, h, 25000, 0.12, false);
  for (let i = 0; i < 40; i++) crack(x, r, r() * w, r() * h, 10 + r() * 40, 1 + r() * 1.6);
  // paint: a dashed centre line, solid edge lines, worn
  x.fillStyle = 'rgba(225,222,205,0.85)';
  for (let s = 0; s < w; s += 6 * PX) x.fillRect(s, h / 2 - 0.08 * PX, 3 * PX, 0.16 * PX);
  for (const y of [0.45 * PX, h - 0.6 * PX]) x.fillRect(0, y, w, 0.15 * PX);
  x.globalCompositeOperation = 'destination-out'; speckle(x, r, w, h, 30000, 0.35); x.globalCompositeOperation = 'source-over';
  x.fillStyle = 'rgba(59,59,58,0.5)'; for (let i = 0; i < 3000; i++) x.fillRect(r() * w, r() * h, 2 + r() * 6, 1 + r() * 3);
  // roughness: puddles in the dips and along the kerbs are mirror-smooth
  xr.fillStyle = '#e0e0e0'; xr.fillRect(0, 0, w / 4, h / 4);
  blotch(xr, r, w / 4, h / 4, 70, 'rgba(30,30,30,0.95)', 5, 40);
  for (const y of [2, h / 4 - 4]) { xr.fillStyle = 'rgba(40,40,40,0.8)'; xr.fillRect(0, y - 3, w / 4, 6); }
  return { map: tex(c), rough: tex(cr, 1, 1, false) };
}

// ---------- pavement tiles (0.4 m squares, cracked, mossy at the joints) ----------
function paving(seed) {
  const r = rng(seed), PX = 64, w = 8 * PX, h = 3 * PX;
  const [c, x] = canvas(w, h);
  const T = 0.4 * PX;
  for (let i = 0; i < w / T; i++) for (let j = 0; j < h / T; j++) {
    const v = 120 + r() * 50, t = r() < 0.15 ? [v * 0.9, v * 0.6, v * 0.5] : [v, v * 0.97, v * 0.92];
    x.fillStyle = `rgb(${t.map(Math.floor)})`; x.fillRect(i * T + 1, j * T + 1, T - 2, T - 2);
  }
  x.strokeStyle = 'rgba(30,34,26,0.8)'; x.lineWidth = 2;
  for (let i = 0; i <= w / T; i++) { x.beginPath(); x.moveTo(i * T, 0); x.lineTo(i * T, h); x.stroke(); }
  for (let j = 0; j <= h / T; j++) { x.beginPath(); x.moveTo(0, j * T); x.lineTo(w, j * T); x.stroke(); }
  blotch(x, r, w, h, 40, 'rgba(25,25,20,0.35)', 10, 50);
  speckle(x, r, w, h, 15000, 0.25);
  for (let i = 0; i < 12; i++) crack(x, r, r() * w, r() * h, 5 + r() * 10, 1);
  return tex(c);
}

// ---------- signboards ----------
const SHOPS = [
  ['TẠP HÓA', 'THU HÀ'], ['PHỞ BÒ', 'NAM ĐỊNH'], ['SỬA XE MÁY', 'VÁ VỎ - THAY NHỚT'], ['CƠM TẤM', 'BA GHIỀN'], ['NHÀ THUỐC', 'MINH CHÂU'],
  ['VẬT LIỆU XÂY DỰNG', 'HOÀNG PHÁT'], ['CAFE', 'GIÓ CHIỀU'], ['TIỆM VÀNG', 'KIM THÀNH'], ['ĐIỆN THOẠI', 'SIM - THẺ - PHỤ KIỆN'],
  ['BÚN BÒ HUẾ', 'O XUÂN'], ['GẠO CÁC LOẠI', 'ĐẠI LÝ CẤP 1'], ['HỚT TÓC', 'NAM - NỮ'], ['ĐIỆN NƯỚC', 'THÀNH CÔNG'], ['NHÀ SÁCH', 'TUỔI HỌC TRÒ'],
  ['BÁNH MÌ', 'HÒA MÃ'], ['QUẦN ÁO', 'THỜI TRANG TRẺ EM'], ['PHÂN BÓN', 'THUỐC BVTV'], ['MAY ĐO', 'CHỊ HAI'], ['NHA KHOA', 'TÂM ĐỨC'], ['KARAOKE', 'BẠN BÈ'],
];
const BG = [['#c4161c', '#fff', '#ffd200'], ['#0d4fa3', '#fff', '#ffe36e'], ['#ffd200', '#c4161c', '#0d4fa3'], ['#11793b', '#fff', '#ffe36e'],
  ['#f2f0e8', '#c4161c', '#0d4fa3'], ['#e85d0c', '#fff', '#fff3c4'], ['#1b1b1b', '#ffd200', '#fff'], ['#7a1fa2', '#fff', '#ffe36e']];
function signTex(r, i, wm) {
  const PX = 160, w = Math.round(wm * PX), h = Math.round(0.9 * PX);
  const [c, x] = canvas(w, h);
  const [bg, fg, ac] = BG[Math.floor(r() * BG.length)], [a, b] = SHOPS[i % SHOPS.length];
  x.fillStyle = bg; x.fillRect(0, 0, w, h);
  // a lighter band, a border, a round logo
  x.fillStyle = 'rgba(255,255,255,0.12)'; x.fillRect(0, 0, w, h * 0.35);
  x.strokeStyle = ac; x.lineWidth = 5; x.strokeRect(6, 6, w - 12, h - 12);
  const lg = h * 0.32; x.fillStyle = ac; x.beginPath(); x.arc(h * 0.55, h / 2, lg, 0, 7); x.fill();
  x.fillStyle = bg; x.font = `900 ${lg * 1.1}px Arial`; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(a[0], h * 0.55, h / 2 + 2);
  const cx = (w + h * 1.1) / 2, maxW = w - h * 1.3;
  x.fillStyle = fg; x.font = `900 ${h * 0.42}px Arial`;
  const s1 = Math.min(1, maxW / x.measureText(a).width); x.save(); x.translate(cx, h * 0.36); x.scale(s1, 1); x.fillText(a, 0, 0); x.restore();
  x.fillStyle = ac; x.font = `700 ${h * 0.22}px Arial`;
  const s2 = Math.min(1, maxW / x.measureText(b).width); x.save(); x.translate(cx, h * 0.74); x.scale(s2, 1); x.fillText(b, 0, 0); x.restore();
  // sun-faded, rain streaked, rusty screws at the corners
  blotch(x, r, w, h, 8, 'rgba(255,255,255,0.12)', 20, 80);
  for (let k = 0; k < 60; k++) { x.fillStyle = `rgba(40,25,10,${0.1 + r() * 0.2})`; x.fillRect(r() * w, h * 0.6 + r() * h * 0.4, 1 + r() * 2, 10 + r() * 30); }
  speckle(x, r, w, h, 2500, 0.18);
  return tex(c);
}

// ---------- air-conditioner unit, meter box, window grille, shop goods ----------
function acTex() {
  const [c, x] = canvas(256, 180);
  x.fillStyle = '#d9d8d2'; x.fillRect(0, 0, 256, 180);
  x.fillStyle = '#2a2a2a'; x.beginPath(); x.arc(100, 90, 70, 0, 7); x.fill();
  x.strokeStyle = '#bdbcb5'; x.lineWidth = 3;
  for (let k = 25; k < 76; k += 10) { x.beginPath(); x.arc(100, 90, k, 0, 7); x.stroke(); }
  x.beginPath(); x.moveTo(30, 90); x.lineTo(170, 90); x.moveTo(100, 20); x.lineTo(100, 160); x.stroke();
  for (let y = 25; y < 160; y += 8) { x.fillStyle = '#9d9c96'; x.fillRect(190, y, 55, 3); }
  const g = x.createLinearGradient(0, 0, 0, 180); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(60,40,20,0.35)');
  x.fillStyle = g; x.fillRect(0, 0, 256, 180);
  return tex(c);
}
function goodsTex(r) {
  const [c, x] = canvas(1024, 640);
  x.fillStyle = '#2b241c'; x.fillRect(0, 0, 1024, 640);
  const C = ['#c4161c', '#ffd200', '#0d4fa3', '#11793b', '#f2f0e8', '#e85d0c', '#7a1fa2', '#6b4b2a', '#2a9fd6', '#f5a3b8'];
  const pick = () => C[Math.floor(r() * C.length)];
  // shelves: rows of packets, cans and bottles, each with a label band and a highlight
  for (let sh = 0; sh < 6; sh++) {
    const y = 40 + sh * 78;
    x.fillStyle = '#6a5640'; x.fillRect(0, y + 66, 1024, 7);
    for (let px = 6; px < 1018;) {
      const k = r(), bw = k < 0.4 ? 9 + r() * 8 : 14 + r() * 26, bh = k < 0.4 ? 30 + r() * 30 : 20 + r() * 40, col = pick();
      const run = 1 + Math.floor(r() * 5);   // the same product repeated, like a real shelf
      for (let j = 0; j < run && px < 1018; j++) {
        x.fillStyle = col;
        if (k < 0.4) { x.fillRect(px + 2, y + 66 - bh, bw - 4, bh); x.fillRect(px + bw / 2 - 2, y + 66 - bh - 8, 4, 8); }   // bottle
        else x.fillRect(px, y + 66 - bh, bw, bh);
        x.fillStyle = 'rgba(255,255,255,0.75)'; x.fillRect(px + 2, y + 66 - bh * 0.6, bw - 4, Math.max(3, bh * 0.18));
        x.fillStyle = 'rgba(255,255,255,0.3)'; x.fillRect(px + 2, y + 66 - bh + 2, 2, bh - 4);
        px += bw + 1;
      }
      px += 2 + r() * 4;
    }
  }
  // strings of snack packets hanging from the top, sacks of rice on the floor
  for (let i = 0; i < 14; i++) { const hx = r() * 1024; x.strokeStyle = '#222'; x.beginPath(); x.moveTo(hx, 0); x.lineTo(hx, 70); x.stroke();
    for (let j = 0; j < 6; j++) { x.fillStyle = pick(); x.fillRect(hx - 7, 6 + j * 11, 14, 10); } }
  for (let i = 0; i < 9; i++) { const sx = r() * 980; x.fillStyle = r() < 0.5 ? '#e8e2cf' : '#d9c79a'; x.beginPath(); x.ellipse(sx, 600, 40, 38, 0, 0, 7); x.fill();
    x.fillStyle = '#c4161c'; x.fillRect(sx - 20, 585, 40, 8); }
  speckle(x, r, 1024, 640, 6000, 0.15);
  // a warm bulb and its pool of light
  const g = x.createRadialGradient(512, 60, 10, 512, 120, 640); g.addColorStop(0, 'rgba(255,220,150,0.5)'); g.addColorStop(1, 'rgba(0,0,0,0.35)');
  x.fillStyle = g; x.fillRect(0, 0, 1024, 640);
  return tex(c);
}
// ---------- goods set out in front of a grocery: a stepped wooden stand, drink cases, a chest freezer, snack strings ----------
// Products are instanced (bottles: clear body + coloured label + cap; cans; boxes; packets), coloured per product
// run like a real shelf; all of it is a child of the house mesh, so it goes down with the house.
const lathe = (prof, n = 12) => new THREE.LatheGeometry(prof.map(([x, y]) => new THREE.Vector2(x, y)), n);
// printed packaging, tinted per product by the instance colour: a pale panel, a brand oval, bands and lines of text
function packTex() {
  const [c, x] = canvas(256, 256), r = rng(77);
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, 256, 256);
  for (let q = 0; q < 4; q++) {
    const ox = (q % 2) * 128, oy = Math.floor(q / 2) * 128;
    x.fillStyle = '#8a8a8a'; x.fillRect(ox, oy + 80 + q * 4, 128, 22 + q * 3);
    x.fillStyle = '#f4f4f4'; x.beginPath(); x.ellipse(ox + 64, oy + 46, 40 - q * 4, 22, 0, 0, 6.283); x.fill();
    x.fillStyle = '#3a3a3a'; x.font = `bold ${16 + q * 2}px Arial`; x.textAlign = 'center';
    x.fillText(['OISHI', 'VINA', 'HẢO', 'LAVIE'][q], ox + 64, oy + 52);
    x.fillStyle = '#5a5a5a';
    for (let l = 0; l < 3; l++) x.fillRect(ox + 16, oy + 108 + l * 6, 40 + r() * 60, 2);
  }
  return tex(c);
}
function goodsKit(C) {
  const G = {
    bottle: lathe([[0, 0], [0.034, 0], [0.036, 0.012], [0.036, 0.16], [0.03, 0.2], [0.014, 0.235], [0.013, 0.25], [0, 0.25]]),
    label: new THREE.CylinderGeometry(0.0375, 0.0375, 0.07, 12, 1, true).translate(0, 0.1, 0),
    cap: new THREE.CylinderGeometry(0.015, 0.015, 0.02, 8).translate(0, 0.258, 0),
    can: lathe([[0, 0], [0.028, 0], [0.033, 0.01], [0.033, 0.11], [0.027, 0.122], [0, 0.122]], 14),
    box: new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0),
    packet: new THREE.BoxGeometry(1, 1, 0.16, 2, 3, 1).translate(0, 0.5, 0),
    sack: new THREE.CapsuleGeometry(0.42, 0.3, 4, 10).scale(1, 0.75, 0.62).translate(0, 0.38, 0),
  };
  const M = {
    clear: fogMat(C, { color: 0xb8c8cc, roughness: 0.12, metalness: 0.1, transparent: true, opacity: 0.55 }),
    tint: fogMat(C, { color: 0xffffff, roughness: 0.45, map: packTex() }),
    flat: fogMat(C, { color: 0xffffff, roughness: 0.45 }),
    shiny: fogMat(C, { color: 0xffffff, roughness: 0.22, metalness: 0.6 }),
    wood: fogMat(C, { color: 0x6b4a30, roughness: 0.85 }),
    white: fogMat(C, { color: 0xd8d8d2, roughness: 0.4 }),
    plastic: fogMat(C, { color: 0xffffff, roughness: 0.3, transparent: true, opacity: 0.85 }),
  };
  return { G, M };
}
const PROD = ['#c4161c', '#ffd200', '#0d4fa3', '#11793b', '#f2f0e8', '#e85d0c', '#7a1fa2', '#6b4b2a', '#2a9fd6', '#f5a3b8', '#1b1b1b', '#d9c79a'];
function stockShop(K, h, r, add, shallow = false) {
  const { G, M } = K, lists = {};
  const put = (type, mat, m, col) => { const k = type + '|' + mat; (lists[k] ||= { type, mat, items: [] }).items.push([m, col]); };
  const mx = (x, y, z, sx = 1, sy = 1, sz = 1, ry = 0, rz = 0) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, rz)), new THREE.Vector3(sx, sy, sz));
  const col = (hex, v = 0.85 + r() * 0.3) => new THREE.Color(hex).multiplyScalar(v);
  const W = h.W, side = r() < 0.5 ? -1 : 1, sw = Math.min(W * 0.48, 2.2), sx0 = side * (W / 2 - 0.25 - sw / 2);
  const y0 = 0.17;   // the pavement under the house's base
  // a stepped stand: three shelves going back to the shop front, products in runs on each
  // (shallow: the shop the lens stands beside, so the stand keeps to a hand's depth off the shutter)
  const D = shallow ? 0.13 : 0.3;
  for (let k = 0; k < 3; k++) {
    const sy = y0 + 0.42 + k * 0.36, sz = (shallow ? 0.36 : 1.0) - k * D;
    add(new THREE.BoxGeometry(sw, 0.03, D), M.wood, sx0, sy, sz);
    add(new THREE.BoxGeometry(sw, sy - y0, 0.02), M.wood, sx0, (sy + y0) / 2, sz + D / 2);
    for (let x = sx0 - sw / 2 + 0.04; x < sx0 + sw / 2 - 0.05;) {
      const t = r(), hex = PROD[Math.floor(r() * PROD.length)], run = 2 + Math.floor(r() * 6);
      for (let j = 0; j < run && x < sx0 + sw / 2 - 0.05; j++) {
        const lean = (r() - 0.5) * 0.06, ry = (r() - 0.5) * 0.4;
        if (t < 0.35) {
          for (const dz of shallow ? [0] : [-0.07, 0.07]) {
            put('bottle', 'clear', mx(x, sy + 0.015, sz + dz, 1, 1, 1, ry, lean), col('#ffffff', 1));
            put('label', 'tint', mx(x, sy + 0.015, sz + dz, 1, 1, 1, ry, lean), col(hex));
            put('cap', 'flat', mx(x, sy + 0.015, sz + dz, 1, 1, 1, ry, lean), col(r() < 0.5 ? '#0d4fa3' : '#f2f0e8'));
          }
          x += 0.078;
        } else if (t < 0.55) {
          for (const dz of shallow ? [0] : [-0.08, 0, 0.08]) put('can', 'shiny', mx(x, sy + 0.015, sz + dz, 1, 1, 1, ry), col(hex));
          x += 0.07;
        } else if (t < 0.85) {
          const bw = 0.08 + r() * 0.12, bh = 0.1 + r() * 0.18;
          put('box', 'tint', mx(x + bw / 2, sy + 0.015, sz, bw, bh, D * 0.75, ry * 0.3), col(hex)); x += bw + 0.01;
        } else {
          const bw = 0.12 + r() * 0.08;
          put('packet', 'tint', mx(x + bw / 2, sy + 0.015, sz, bw, bw * 1.4, 1, 0, 0.25), col(hex)); x += bw * 0.8;
        }
      }
      x += 0.01 + r() * 0.03;
    }
  }
  // the other side: cases of bottled water in shrink-wrap, stacked, and a chest freezer
  const cx0 = -side * (W / 2 - 0.6);
  if (!shallow) for (let i = 0; i < 2 + Math.floor(r() * 3); i++) for (let j = 0; j < 2 + Math.floor(r() * 3); j++) {
    const x = cx0 + side * i * 0.42, y = y0 + j * 0.27, z = 0.45 + (r() - 0.5) * 0.04;
    if (r() < 0.55) put('box', 'plastic', mx(x, y, z, 0.4, 0.26, 0.27, (r() - 0.5) * 0.08), col('#cfe6ef', 1));
    else put('box', 'tint', mx(x, y, z, 0.42, 0.26, 0.3, (r() - 0.5) * 0.08), col(['#b8925e', '#a87f4c', '#c9a36a'][Math.floor(r() * 3)]));
  }
  if (W > 4.2 && !shallow) {
    const fx = -side * (W / 2 - 1.95);
    add(new THREE.BoxGeometry(0.95, 0.82, 0.6).translate(0, 0.41, 0), M.white, fx, y0, 0.5);
    add(new THREE.BoxGeometry(0.97, 0.06, 0.62), M.clear, fx, y0 + 0.85, 0.5);
    add(new THREE.BoxGeometry(0.6, 0.18, 0.005), M.tint, fx, y0 + 0.55, 0.805).material = M.tint;
  }
  // snack strings hung from the eave: long strips of sachets swaying in the gust
  for (let i = 0; i < 4 + Math.floor(r() * 5); i++) {
    const x = (r() - 0.5) * (W - 0.6), hex = PROD[Math.floor(r() * PROD.length)];
    for (let j = 0; j < 8; j++) put('packet', 'tint', mx(x, 2.75 - j * 0.15, shallow ? 0.1 : 0.25, 0.1, 0.135, 1, (r() - 0.5) * 0.3, (r() - 0.5) * 0.2), col(hex));
  }
  // rice sacks on the pavement
  if (!shallow) for (let i = 0; i < Math.floor(r() * 4); i++) put('sack', 'flat', mx(sx0 + (r() - 0.5) * sw, y0, 1.35 + r() * 0.2, 0.42, 0.5, 0.4, r()), col(r() < 0.5 ? '#cfc9b6' : '#bfae86', 0.8));
  for (const { type, mat, items } of Object.values(lists)) {
    const im = new THREE.InstancedMesh(G[type], M[mat], items.length);
    items.forEach(([m, c], i) => { im.setMatrixAt(i, m); im.setColorAt(i, c); });
    im.castShadow = mat !== 'clear'; im.receiveShadow = true; h.mesh.add(im);
  }
}
// a vertical light-box sign hung out from the facade, lettered top to bottom, both faces
function blade(r, i) {
  const [c, x] = canvas(160, 560);
  const [bg, fg, ac] = BG[Math.floor(r() * BG.length)], word = SHOPS[i % SHOPS.length][0].replace(/ /g, '');
  x.fillStyle = bg; x.fillRect(0, 0, 160, 560); x.strokeStyle = ac; x.lineWidth = 6; x.strokeRect(5, 5, 150, 550);
  const n = Math.min(word.length, 8), step = 520 / n;
  x.fillStyle = fg; x.font = `900 ${Math.min(96, step * 0.95)}px Arial`; x.textAlign = 'center'; x.textBaseline = 'middle';
  for (let k = 0; k < n; k++) x.fillText(word[k], 80, 22 + step * (k + 0.5));
  speckle(x, r, 160, 560, 900, 0.18);
  return tex(c);
}

// adds the street detail along the town of addTown T; near: [x0, x1] = the stretch that gets the facade detail
export function addStreet(C, T, { seed = 3, near = [-120, 260], close = [0, 0] } = {}) {
  const r = rng(seed), group = new THREE.Group(); C.scene.add(group);
  const A = asphalt(seed), road = new THREE.Mesh(new THREE.PlaneGeometry(520, 10), fogMat(C, { map: A.map, roughnessMap: A.rough, roughness: 1, metalness: 0 }));
  A.map.repeat.set(520 / 48, 1); A.rough.repeat.set(520 / 48, 1);
  road.rotation.x = -Math.PI / 2; road.position.set(0, 0.27, ROAD_Z); road.receiveShadow = true; group.add(road);
  const P = paving(seed + 1);
  P.repeat.set(520 / 8, 1);
  const pmat = fogMat(C, { map: P, roughness: 0.85 }), kmat = fogMat(C, { color: 0x8c8a84, roughness: 0.9 });
  for (const sd of [-1, 1]) {
    const pv = new THREE.Mesh(new THREE.PlaneGeometry(520, 3), pmat);
    pv.rotation.x = -Math.PI / 2; pv.position.set(0, 0.42, ROAD_Z + sd * 6.5); pv.receiveShadow = true; group.add(pv);
    const kb = new THREE.Mesh(new THREE.BoxGeometry(520, 0.17, 0.2), kmat);
    kb.position.set(0, 0.34, ROAD_Z + sd * 5.0); kb.receiveShadow = true; group.add(kb);
  }
  // signboards: textured fronts that follow the instanced boards (pose(p) copies the vortex pose each frame)
  const signs = new Map();
  let si = Math.floor(r() * 20);
  for (const p of T.items) if (p.kind === 'sign' && p.x > near[0] - 150 && p.x < near[1]) {
    const h = T.houses.find((hh) => !hh.back && Math.abs(hh.x - p.x) < 0.5 && Math.abs(hh.z - p.z) < 1.5);
    const w = h ? h.W - 0.3 : 4;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.9), fogMat(C, { map: signTex(r, si++, w), roughness: 0.6, side: THREE.DoubleSide }));
    m.castShadow = true; group.add(m); signs.set(p, m);
  }
  const o = new THREE.Object3D();
  const pose = (p, q) => {
    const m = signs.get(p); if (!m) return;
    o.position.set(q.x, q.y, q.z); o.rotation.set(q.rx || 0, q.ry || 0, q.rz || 0, 'YXZ'); o.updateMatrix();
    m.matrixAutoUpdate = false; m.matrix.copy(o.matrix).multiply(new THREE.Matrix4().makeTranslation(0, 0, 0.045));
  };
  // facade pieces, in house space (front at z = 0 facing +z, floors 3.4 m), children of the house meshes
  const acG = new THREE.BoxGeometry(0.85, 0.6, 0.32), acM = fogMat(C, { map: acTex(), roughness: 0.6 }), boxM = fogMat(C, { color: 0xbfbdb5, roughness: 0.7 });
  const grM = fogMat(C, { color: 0x1c1c1c, roughness: 0.5, metalness: 0.4 });
  const goods = [0, 1, 2].map(() => fogMat(C, { map: goodsTex(r), roughness: 0.9, emissive: 0x2a2014, emissiveIntensity: 1 }));
  const GK = goodsKit(C);
  for (const h of T.houses) {
    if (h.back || !h.mesh || h.x < near[0] || h.x > near[1]) continue;
    const floors = Math.round((h.H - 0.3) / 3.4), add = (g, m, x, y, z, ry = 0) => {
      const k = new THREE.Mesh(g, m); k.position.set(x, y, z); k.rotation.y = ry; k.castShadow = true; k.receiveShadow = true; h.mesh.add(k); return k;
    };
    // an open shop front: shelves of goods under a warm bulb, over the shop opening the facade shader draws
    if (r() < 0.7) { add(new THREE.PlaneGeometry(Math.min(h.W - 0.6, 4.4), 2.75), goods[Math.floor(r() * 3)], 0, 1.4, 0.05); stockShop(GK, h, r, add, h.x + h.W / 2 > close[0] && h.x - h.W / 2 < close[1]); }
    // AC condensers on the upper floors, their pipes running up the wall
    for (let f = 1; f < floors; f++) if (r() < 0.6) {
      const ax = (r() < 0.5 ? -1 : 1) * (h.W / 2 - 0.6);
      add(acG, acM, ax, f * 3.4 + 2.75, 0.2);
      add(new THREE.CylinderGeometry(0.025, 0.025, 1.2, 5), boxM, ax + 0.5, f * 3.4 + 2.2, 0.06);
    }
    // a blade sign hung out from the corner of the facade on a bracket, at the first floor
    if (r() < 0.55) {
      const bx = (r() < 0.5 ? -1 : 1) * (h.W / 2 - 0.25), bm = fogMat(C, { map: blade(r, si++), roughness: 0.5, side: THREE.DoubleSide, emissive: 0xffffff, emissiveIntensity: 0.12 });
      bm.emissiveMap = bm.map;
      add(new THREE.BoxGeometry(0.08, 2.1, 0.62), [bm, bm, boxM, boxM, boxM, boxM], bx, 5.2, 0.42);   // lettered faces look along the street
      add(new THREE.BoxGeometry(0.04, 0.04, 0.9), grM, bx, 6.3, 0.45);
    }
    // the electricity meter box by the door, a tangle of drop cables to the nearest pole
    add(new THREE.BoxGeometry(0.4, 0.55, 0.15), boxM, h.W / 2 - 0.35, 2.4, 0.1);
    // iron grilles over the upper windows (vertical bars)
    for (let f = 1; f < floors; f++) {
      const gw = 1.6 + r() * 1.0;
      for (let bx = -gw / 2; bx <= gw / 2; bx += 0.2) add(new THREE.BoxGeometry(0.035, 1.7, 0.035), grM, bx, f * 3.4 + 1.75, 0.08);
      add(new THREE.BoxGeometry(gw, 0.03, 0.03), grM, 0, f * 3.4 + 1.2, 0.08); add(new THREE.BoxGeometry(gw, 0.03, 0.03), grM, 0, f * 3.4 + 2.3, 0.08);
    }
  }
  return { group, signs, pose };
}
