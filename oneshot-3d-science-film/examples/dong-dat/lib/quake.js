// The earthquake street kit (Tập 7 "Động đất 9,5"): a Vietnamese street of yellow tube houses torn open by the quake.
// Everything procedural, no image files: per-house facade canvases (weathered plaster, X shear cracks with the brick
// showing through, spalled concrete bands with rusted rebar), window joinery and louvred shutters, balconies with iron
// railings, shop signs and roll-up doors; the road split along a jagged chasm whose walls show the strata (tar,
// gravel base, sand, damp clay) with broken pipes gushing mud water and severed roots; poles with tangled cables;
// thousands of bricks, tiles and concrete chunks in the air; backlit dust billows, sky dome and screen-space god rays.
// Units are metres. Street along -z, centre x = 0; houses face the street from x = ±HX.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { rng, rockGeo, softPoints, clamp, smooth, fsQuad } from './kit.js';
import * as KP from './kpTex.js';
import { treeKinds, leafAtlas } from './e04_trees.js';

export const HX = 5.6, ROAD = 4.0;
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, w | 0); c.height = Math.max(1, h | 0); return [c, c.getContext('2d')]; };
const tex = (c, srgb = true) => {
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
};
const cache = new Map();
const once = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };

// normal map from a grey height canvas (white = high); wraps at the borders
export function nrmTex(hc, k = 2) {
  const w = hc.width, h = hc.height, src = hc.getContext('2d').getImageData(0, 0, w, h).data;
  const [c, x] = cv(w, h), out = x.createImageData(w, h), d = out.data;
  const H = (i, j) => src[(((j + h) % h) * w + ((i + w) % w)) * 4] / 255;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const dx = (H(i + 1, j) - H(i - 1, j)) * k, dy = (H(i, j + 1) - H(i, j - 1)) * k;
    const l = Math.hypot(dx, dy, 1), o = (j * w + i) * 4;
    d[o] = (0.5 - 0.5 * dx / l) * 255; d[o + 1] = (0.5 + 0.5 * dy / l) * 255; d[o + 2] = (0.5 + 0.5 / l) * 255; d[o + 3] = 255;
  }
  x.putImageData(out, 0, 0);
  return tex(c, false);
}

// smooth 1D noise in [-1, 1] and its fbm
export function n1(seed = 1) {
  const r = rng(seed), T = new Float32Array(512); for (let i = 0; i < 512; i++) T[i] = r() * 2 - 1;
  const f = (x) => { const i = Math.floor(x), u = x - i, s = u * u * (3 - 2 * u); return T[i & 511] * (1 - s) + T[(i + 1) & 511] * s; };
  f.fbm = (x, o = 4) => { let a = 0, w = 0.5, s = 1, n = 0; for (let k = 0; k < o; k++) { a += w * f(x * s + k * 31.7); n += w; w *= 0.5; s *= 2.03; } return a / n; };
  return f;
}
// 2D value noise in [-1, 1]
export function n2(seed = 1) {
  const r = rng(seed), P = new Float32Array(256 * 256); for (let i = 0; i < P.length; i++) P[i] = r() * 2 - 1;
  const g = (i, j) => P[(j & 255) * 256 + (i & 255)];
  const f = (x, y) => {
    const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, su = u * u * (3 - 2 * u), sv = v * v * (3 - 2 * v);
    return (g(i, j) * (1 - su) + g(i + 1, j) * su) * (1 - sv) + (g(i, j + 1) * (1 - su) + g(i + 1, j + 1) * su) * sv;
  };
  f.fbm = (x, y, o = 4) => { let a = 0, w = 0.5, s = 1, n = 0; for (let k = 0; k < o; k++) { a += w * f(x * s + k * 17.3, y * s - k * 9.1); n += w; w *= 0.5; s *= 2.03; } return a / n; };
  return f;
}

// a jagged crack polyline in metres: start (x, y), heading a, length L; returns [[x, y, width], ...]
function crackPts(r, x, y, a, L, w0, step = 0.035) {
  const pts = [[x, y, w0]], n = Math.max(2, Math.round(L / step));
  for (let i = 1; i <= n; i++) {
    a += (r() - 0.5) * 0.9; x += Math.cos(a) * step; y += Math.sin(a) * step;
    pts.push([x, y, w0 * (1 - 0.8 * i / n) * (0.7 + 0.6 * r())]);
  }
  return pts;
}

// ---------- shared textures ----------
// a strip of chasm wall: 2 m wide, 3.6 m deep (v = depth); layers by depth
export const STRATA = { W: 2, D: 3.6 };
export const strataTex = () => once('strata', () => {
  const PW = 1024, PH = 1840, kx = PW / STRATA.W, ky = PH / STRATA.D, r = rng(41);
  const [c, x] = cv(PW, PH), [hc, hx] = cv(PW, PH), [rc, rx] = cv(PW, PH);
  // tileable wavy boundaries: sums of sines with whole periods over the strip width
  const wav = (d, amp, s) => (px) => d + amp * (Math.sin(px / PW * 6.283 * 2 + s) * 0.5 + Math.sin(px / PW * 6.283 * 5 + s * 2.1) * 0.3 + Math.sin(px / PW * 6.283 * 11 + s * 3.7) * 0.2);
  const B = [wav(0.085, 0.004, 1), wav(0.10, 0.004, 2), wav(0.38, 0.025, 3), wav(0.62, 0.05, 4), wav(1.45, 0.12, 5)];
  const layer = (px, py) => { const d = py / ky; let k = 0; while (k < B.length && d > B[k](px)) k++; return k; };
  // base colours per layer: tar, tack coat, gravel base, sand fill, brown clay, dark alluvial clay
  const COL = [[30, 29, 28], [44, 40, 36], [112, 106, 96], [150, 128, 96], [104, 72, 48], [70, 55, 42]];
  const img = x.createImageData(PW, PH), d = img.data, him = hx.createImageData(PW, PH), hd = him.data, rim = rx.createImageData(PW, PH), rd = rim.data;
  const nz = n2(9);
  for (let j = 0; j < PH; j++) for (let i = 0; i < PW; i++) {
    const L = layer(i, j), o = (j * PW + i) * 4, dep = j / ky;
    const m = nz.fbm(i / 60, j / 60, 4), f = 0.85 + 0.25 * m + (r() - 0.5) * 0.18;
    // damp darkening below 0.6 m and a seep that runs down in streaks
    const wet = smooth(0.5, 2.2, dep) * (0.75 + 0.25 * nz(i / 9, j / 220));
    const k = f * (1 - 0.35 * wet);
    d[o] = COL[L][0] * k; d[o + 1] = COL[L][1] * k; d[o + 2] = COL[L][2] * k; d[o + 3] = 255;
    const hh = [150, 120, 120, 110, 120, 110][L] + m * 40 + (r() - 0.5) * 30; hd[o] = hd[o + 1] = hd[o + 2] = hh; hd[o + 3] = 255;
    const ro = [215, 200, 230, 235, 200, 170][L] - wet * 120; rd[o] = rd[o + 1] = rd[o + 2] = ro; rd[o + 3] = 255;
  }
  x.putImageData(img, 0, 0); hx.putImageData(him, 0, 0); rx.putImageData(rim, 0, 0);
  // stones: tar aggregate (small, light), base gravel (dense, angular), a few cobbles in the clay
  const stone = (px, py, s, col, hi = 230) => {
    const n = 6 + (r() * 4 | 0), a0 = r() * 6.28, pts = [];
    for (let q = 0; q < n; q++) { const a = a0 + q / n * 6.283, rr = s * (0.6 + 0.5 * r()); pts.push([px + Math.cos(a) * rr * 1.2, py + Math.sin(a) * rr * 0.85]); }
    const path = (g) => { g.beginPath(); pts.forEach(([u, v], q) => q ? g.lineTo(u, v) : g.moveTo(u, v)); g.closePath(); };
    x.fillStyle = `rgba(0,0,0,0.35)`; x.save(); x.translate(1.5, 2); path(x); x.fill(); x.restore();
    x.fillStyle = col; path(x); x.fill();
    const g = x.createLinearGradient(px, py - s, px, py + s); g.addColorStop(0, 'rgba(255,255,255,0.22)'); g.addColorStop(1, 'rgba(0,0,0,0.25)'); x.fillStyle = g; path(x); x.fill();
    hx.fillStyle = `rgb(${hi},${hi},${hi})`; path(hx); hx.fill();
  };
  const grey = () => { const v = 110 + r() * 90 | 0, w = (r() - 0.5) * 20; return `rgb(${v + w},${v + w * 0.5},${v - w * 0.3})`; };
  for (let i = 0; i < 1400; i++) { const px = r() * PW, py = r() * 0.08 * ky; stone(px, py, 1.5 + r() * 4, grey(), 210); }
  for (let i = 0; i < 2600; i++) { const px = r() * PW, py = (0.1 + r() * 0.28) * ky; stone(px, py, 3 + r() * 11, grey()); }
  for (let i = 0; i < 900; i++) { const px = r() * PW, py = (0.38 + r() * 0.25) * ky; stone(px, py, 1 + r() * 3, `rgba(${170 + r() * 50},${150 + r() * 40},${110 + r() * 40},0.8)`, 170); }
  for (let i = 0; i < 160; i++) { const px = r() * PW, py = (0.65 + r() * 2.8) * ky; stone(px, py, 5 + r() * 22, `rgb(${90 + r() * 50},${80 + r() * 40},${66 + r() * 30})`, 220); }
  // root threads and worm holes in the clay
  for (let i = 0; i < 120; i++) {
    let px = r() * PW, py = (0.5 + r() * 1.6) * ky, a = 1.2 + (r() - 0.5) * 1.6; const w = 1 + r() * 4;
    x.strokeStyle = `rgba(${40 + r() * 30},${26 + r() * 20},${14},0.85)`; x.lineWidth = w; x.beginPath(); x.moveTo(px, py);
    hx.strokeStyle = '#d0d0d0'; hx.lineWidth = w; hx.beginPath(); hx.moveTo(px, py);
    for (let k = 0; k < 20 + r() * 40; k++) { a += (r() - 0.5) * 0.5; px += Math.cos(a) * 6; py += Math.sin(a) * 6; x.lineTo(px, py); hx.lineTo(px, py); }
    x.stroke(); hx.stroke();
  }
  for (let i = 0; i < 700; i++) { const px = r() * PW, py = (0.6 + r() * 3) * ky, s = 1 + r() * 3; x.fillStyle = 'rgba(20,12,8,0.6)'; x.beginPath(); x.arc(px, py, s, 0, 7); x.fill(); hx.fillStyle = '#202020'; hx.beginPath(); hx.arc(px, py, s, 0, 7); hx.fill(); }
  // shear fissures running down the clay
  for (let i = 0; i < 30; i++) {
    let px = r() * PW, py = (0.6 + r() * 1.5) * ky; x.strokeStyle = 'rgba(15,10,6,0.7)'; hx.strokeStyle = '#000'; x.lineWidth = hx.lineWidth = 1 + r() * 2;
    x.beginPath(); hx.beginPath(); x.moveTo(px, py); hx.moveTo(px, py);
    for (let k = 0; k < 30; k++) { px += (r() - 0.5) * 8; py += 4 + r() * 6; x.lineTo(px, py); hx.lineTo(px, py); }
    x.stroke(); hx.stroke();
  }
  const map = tex(c), nrm = nrmTex(hc, 4), rough = tex(rc, false);
  for (const t of [map, nrm, rough]) t.repeat.set(1 / STRATA.W, -1 / STRATA.D);   // v = depth grows downward
  return { map, nrm, rough };
});

// wet asphalt: roughness map with puddles (dark = glossy). 10 m tile.
export const wetTex = () => once('wet', () => {
  const S = 1024, [c, x] = cv(S, S), r = rng(77), nz = n2(13), img = x.createImageData(S, S), d = img.data;
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    const u = i / S, v = j / S;
    // tileable: noise on a torus
    const a = u * 6.283, b = v * 6.283, m = nz.fbm(Math.cos(a) * 1.6 + 7, Math.sin(a) * 1.6 + Math.cos(b) * 1.6 + Math.sin(b) * 0.9, 5);
    const pud = smooth(0.12, 0.2, m), damp = smooth(-0.15, 0.12, m);
    const ro = 0.82 - 0.4 * damp - 0.36 * pud + (r() - 0.5) * 0.012, o = (j * S + i) * 4;
    d[o] = d[o + 1] = d[o + 2] = clamp(ro) * 255; d[o + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  const t = tex(c, false); t.repeat.set(1 / 10, 1 / 10); return t;
});

// rusted iron: orange-brown blotches over dark scale. 0.5 m tile
export const rustTex = () => once('rust', () => {
  const S = 512, [c, x] = cv(S, S), r = rng(19), nz = n2(4), img = x.createImageData(S, S), d = img.data;
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    const a = i / S * 6.283, b = j / S * 6.283, m = nz.fbm(Math.cos(a) * 2 + 3, Math.sin(a) * 2 + Math.cos(b) * 2 + Math.sin(b), 5);
    const k = smooth(-0.2, 0.3, m), o = (j * S + i) * 4, n = (r() - 0.5) * 18;
    d[o] = 60 + 110 * k + n; d[o + 1] = 40 + 52 * k + n * 0.6; d[o + 2] = 30 + 18 * k + n * 0.3; d[o + 3] = 255;
  }
  x.putImageData(img, 0, 0);
  const t = tex(c); t.repeat.set(2, 2); return t;
});

// corrugated roll-up door
export const shutterTex = () => once('shutter', () => {
  const S = 512, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(23), n = 12, h = S / n;
  for (let j = 0; j < n; j++) {
    const g = x.createLinearGradient(0, j * h, 0, j * h + h);
    g.addColorStop(0, '#9aa2a6'); g.addColorStop(0.45, '#c8ced0'); g.addColorStop(0.8, '#7d8488'); g.addColorStop(1, '#3e4245');
    x.fillStyle = g; x.fillRect(0, j * h, S, h);
    const gh = hx.createLinearGradient(0, j * h, 0, j * h + h); gh.addColorStop(0, '#444'); gh.addColorStop(0.5, '#fff'); gh.addColorStop(1, '#222'); hx.fillStyle = gh; hx.fillRect(0, j * h, S, h);
  }
  for (let i = 0; i < 70; i++) { const px = r() * S, len = 30 + r() * 300, g = x.createLinearGradient(0, 0, 0, len); g.addColorStop(0, `rgba(90,60,35,${0.2 + 0.3 * r()})`); g.addColorStop(1, 'rgba(90,60,35,0)'); x.fillStyle = g; x.fillRect(px, r() * S, 2 + r() * 8, len); }
  for (let i = 0; i < 4000; i++) { x.fillStyle = `rgba(${r() < 0.5 ? '40,30,20' : '230,230,230'},${0.15 * r()})`; x.fillRect(r() * S, r() * S, 1 + r() * 3, 1 + r() * 2); }
  const map = tex(c), nrm = nrmTex(hc, 3); map.repeat.set(1, 1 / 0.9); nrm.repeat.copy(map.repeat); return { map, nrm };
});

// rippling water normal
export const rippleTex = () => once('ripple', () => {
  const S = 256, [hc, hx] = cv(S, S), nz = n2(31), img = hx.createImageData(S, S), d = img.data;
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    const a = i / S * 6.283, b = j / S * 6.283, m = nz.fbm(Math.cos(a) * 3 + 1, Math.sin(a) * 3 + Math.cos(b) * 3 + Math.sin(b) * 2, 4), o = (j * S + i) * 4;
    d[o] = d[o + 1] = d[o + 2] = 128 + 120 * m; d[o + 3] = 255;
  }
  hx.putImageData(img, 0, 0);
  const t = nrmTex(hc, 3); t.repeat.set(1 / 1.5, 1 / 1.5); return t;
});

// soft puff for dust billows: fbm blob, white, alpha in the alpha channel
export const puffTex = () => once('puff', () => {
  const S = 256, [c, x] = cv(S, S), nz = n2(55), img = x.createImageData(S, S), d = img.data;
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
    const u = i / S * 2 - 1, v = j / S * 2 - 1, rr = Math.hypot(u, v), m = nz.fbm(u * 2.2 + 5, v * 2.2 + 5, 5);
    const a = clamp((1 - rr) * 1.6 + m * 0.9 - 0.35) * smooth(1, 0.7, rr), o = (j * S + i) * 4;
    d[o] = d[o + 1] = d[o + 2] = 255; d[o + 3] = a * 255;
  }
  x.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); return t;
});

// ---------- materials ----------
export function mats(env) {
  const std = (o) => new THREE.MeshStandardMaterial({ envMap: env, envMapIntensity: 0.6, ...o });
  const B = KP.brick(), RT = KP.rooftile(), LV = KP.louvre(), SL = KP.slats(), PV = KP.pavers();
  const S = strataTex(), SH = shutterTex();
  return {
    std,
    brick: std({ map: B.map, normalMap: B.nrm, roughness: 0.9, color: 0xd8c8c0 }),
    tile: std({ map: RT.map, normalMap: RT.nrm, roughness: 0.75 }),
    concrete: std({ map: KP.plaster().map, color: 0x9a948a, roughness: 0.92 }),
    plasterK: (hex) => std({ map: KP.plaster().map, normalMap: KP.plaster().nrm, color: hex, roughness: 0.9 }),
    iron: std({ color: 0x1c211f, roughness: 0.5, metalness: 0.6 }),
    rust: std({ map: rustTex(), roughness: 0.85, metalness: 0.3 }),
    pvc: std({ color: 0xc9c6bc, roughness: 0.45 }),
    wood: std({ map: SL.map, color: 0x9a7a5a, roughness: 0.8 }),
    louvre: (hex) => std({ map: LV.map, normalMap: LV.nrm, color: hex, roughness: 0.7 }),
    glass: std({ color: 0x0c1012, roughness: 0.04, metalness: 0.1, envMapIntensity: 1.4 }),
    dark: std({ color: 0x0b0908, roughness: 1 }),
    steel: std({ color: 0xbfc3c4, roughness: 0.3, metalness: 1, envMapIntensity: 1.0 }),
    acBody: std({ color: 0xd9d6cc, roughness: 0.55 }),
    shutter: std({ map: SH.map, normalMap: SH.nrm, roughness: 0.45, metalness: 0.55, color: 0xb8b4ac }),
    pavers: std({ map: PV.map, normalMap: PV.nrm, roughness: 0.85 }),
    wall: std({ map: S.map, normalMap: S.nrm, normalScale: new THREE.Vector2(1.4, 1.4), roughnessMap: S.rough, roughness: 1, vertexColors: true }),
    cable: std({ color: 0x0c0c0c, roughness: 0.55 }),
    pole: std({ map: KP.plaster().map, color: 0x8d8a84, roughness: 0.85 }),
    soil: std({ color: 0x5a4130, roughness: 0.95 }),
    bark: std({ map: KP.bark().map, normalMap: KP.bark().nrm, roughness: 0.9, color: 0x9a8a7a }),
  };
}

// ---------- the facade canvas ----------
// draws a weathered plaster facade (w x H metres, P px/m) with the openings left plain (they are cut from the mesh),
// X shear cracks between them, spalls showing the brick, a grey slab band at each floor; returns {map, nrm}
function facadeTex({ w, H, P, ops, floors, FH0, FH, paint, r, crack = 1 }) {
  const PW = Math.round(w * P), PH = Math.round(H * P);
  const [c, x] = cv(PW, PH), [hc, hx] = cv(PW, PH);
  const X = (u) => (u + w / 2) * P, Y = (y) => (H - y) * P;
  const nz = n2(Math.floor(r() * 1000));
  // plaster base: paint colour, mottled fading, fine grain
  x.fillStyle = paint; x.fillRect(0, 0, PW, PH); hx.fillStyle = '#c8c8c8'; hx.fillRect(0, 0, PW, PH);
  {
    const img = x.getImageData(0, 0, PW, PH), d = img.data, him = hx.getImageData(0, 0, PW, PH), hd = him.data;
    for (let j = 0; j < PH; j++) for (let i = 0; i < PW; i++) {
      const u = i / P, v = j / P, m = nz.fbm(u * 0.9, v * 0.9, 5), g = nz(u * 9 + 40, v * 9), o = (j * PW + i) * 4, gr = (r() - 0.5) * 16;
      const fade = 1 + 0.12 * m + 0.05 * g;
      d[o] = d[o] * fade + gr; d[o + 1] = d[o + 1] * fade + gr; d[o + 2] = d[o + 2] * (fade - 0.04 * m) + gr;
      hd[o] = hd[o + 1] = hd[o + 2] = 200 + 30 * g + gr;
    }
    x.putImageData(img, 0, 0); hx.putImageData(him, 0, 0);
  }
  // floor bands: grey concrete slab edges with a dark drip line under them
  for (let f = 1; f <= floors; f++) {
    const y = FH0 + (f - 1) * FH;
    x.fillStyle = 'rgba(0,0,0,0.12)'; x.fillRect(0, Y(y + 0.02), PW, 0.04 * P);
  }
  // grime: splash zone at the bottom, rain streaks under sills and parapet, black mould at the top
  let g = x.createLinearGradient(0, Y(1.2), 0, Y(0)); g.addColorStop(0, 'rgba(60,50,35,0)'); g.addColorStop(1, 'rgba(60,50,35,0.55)'); x.fillStyle = g; x.fillRect(0, Y(1.2), PW, 1.2 * P);
  g = x.createLinearGradient(0, 0, 0, 0.8 * P); g.addColorStop(0, 'rgba(30,32,26,0.6)'); g.addColorStop(1, 'rgba(30,32,26,0)'); x.fillStyle = g; x.fillRect(0, 0, PW, 0.8 * P);
  const streak = (u, y, len, wd, a) => { const gg = x.createLinearGradient(0, Y(y), 0, Y(y - len)); gg.addColorStop(0, `rgba(40,38,30,${a})`); gg.addColorStop(1, 'rgba(40,38,30,0)'); x.fillStyle = gg; x.fillRect(X(u), Y(y), wd * P, len * P); };
  for (const o of ops) if (o.kind !== 'shop') for (let k = 0; k < 10; k++) streak(o.x0 + r() * (o.x1 - o.x0), o.y0, 0.4 + r() * 1.6, 0.01 + r() * 0.05, 0.12 + r() * 0.25);
  for (let k = 0; k < w * 14; k++) streak(-w / 2 + r() * w, H - 0.1, 0.5 + r() * 3, 0.01 + r() * 0.06, 0.1 + r() * 0.2);
  // repaint patches and peeling flakes
  for (let k = 0; k < w * 3; k++) { const u = -w / 2 + r() * w, y = r() * H, s = 0.1 + r() * 0.5; x.fillStyle = `rgba(255,250,230,${0.05 + 0.08 * r()})`; x.fillRect(X(u), Y(y), s * P, s * 0.6 * P); }
  // the brick behind the plaster, drawn inside a clip path
  const brickFill = (path) => {
    x.save(); path(x); x.clip();
    const bw = 0.22 * P, bh = 0.065 * P, mj = Math.max(1, 0.01 * P);
    x.fillStyle = '#a89c88'; x.fillRect(0, 0, PW, PH);
    for (let j = 0; j * (bh + mj) < PH; j++) for (let i = -1; i * (bw + mj) < PW; i++) {
      const px = i * (bw + mj) + (j % 2) * bw / 2, py = j * (bh + mj);
      const l = 32 + r() * 16, hu = 8 + r() * 14; x.fillStyle = `hsl(${hu},${50 + r() * 20}%,${l}%)`; x.fillRect(px, py, bw, bh);
      if (r() < 0.25) { x.fillStyle = 'rgba(30,15,8,0.3)'; x.fillRect(px + r() * bw * 0.5, py, bw * 0.4 * r(), bh); }
    }
    x.restore();
    hx.save(); path(hx); hx.clip(); hx.fillStyle = '#505050'; hx.fillRect(0, 0, PW, PH);
    for (let j = 0; j * (bh + mj) < PH; j++) for (let i = -1; i * (bw + mj) < PW; i++) { const px = i * (bw + mj) + (j % 2) * bw / 2, py = j * (bh + mj); hx.fillStyle = '#909090'; hx.fillRect(px, py, bw, bh); }
    hx.restore();
    // the broken plaster edge: dark inner shadow and a pale lip
    x.save(); path(x); x.strokeStyle = 'rgba(25,18,10,0.55)'; x.lineWidth = Math.max(2, 0.025 * P); x.stroke(); x.restore();
    x.save(); x.translate(-1, -1); path(x); x.strokeStyle = 'rgba(255,245,220,0.35)'; x.lineWidth = Math.max(1, 0.008 * P); x.stroke(); x.restore();
    hx.save(); path(hx); hx.strokeStyle = '#ffffff'; hx.lineWidth = Math.max(1, 0.012 * P); hx.stroke(); hx.restore();
  };
  const blob = (u, y, rx, ry) => { const n = 14, a0 = r() * 6.28, pts = []; for (let q = 0; q < n; q++) { const a = a0 + q / n * 6.283, k = 0.55 + 0.6 * r(); pts.push([X(u + Math.cos(a) * rx * k), Y(y + Math.sin(a) * ry * k)]); } return (gx) => { gx.beginPath(); pts.forEach(([a, b], q) => q ? gx.lineTo(a, b) : gx.moveTo(a, b)); gx.closePath(); }; };
  // crack network: diagonals from the corners of the openings (shear X), plus a few long ones across the facade
  const cracks = [];
  if (crack > 0) {
    for (const o of ops) {
      if (o.kind === 'shop') continue;
      for (const [cx, cy, dir] of [[o.x0, o.y1, 1], [o.x1, o.y1, 1], [o.x0, o.y0, -1], [o.x1, o.y0, -1]]) {
        if (r() > 0.75 * crack) continue;
        const side = cx === o.x0 ? -1 : 1, a = Math.atan2(dir, side) + (r() - 0.5) * 0.5;
        cracks.push(crackPts(r, cx, cy, a, 0.8 + r() * 2.4, 0.012 + r() * 0.012));
      }
    }
    const nBig = Math.round((1 + r() * 2) * crack);
    for (let k = 0; k < nBig; k++) {
      const u = -w / 2 + r() * w, y = FH0 + r() * (H - FH0 - 1), a = (r() < 0.5 ? 0.8 : 2.35) + (r() - 0.5) * 0.4;
      cracks.push(crackPts(r, u, y, a, 2 + r() * 4, 0.02 + r() * 0.015));
      cracks.push(crackPts(r, u, y, a + Math.PI, 1.5 + r() * 3, 0.018 + r() * 0.012));
      // the X: the other diagonal through the same point
      cracks.push(crackPts(r, u, y, Math.PI - a, 1.5 + r() * 3, 0.016 + r() * 0.01));
      cracks.push(crackPts(r, u, y, -a, 1.5 + r() * 3, 0.016 + r() * 0.01));
    }
    // spalls along the cracks (drawn first, cracks over them)
    for (const pts of cracks) for (let k = 0; k < pts.length; k += 12) if (r() < 0.22 * crack) {
      const [u, y] = pts[k], s = 0.12 + r() * 0.45; brickFill(blob(u, y, s, s * (0.5 + 0.5 * r())));
    }
    // concrete bands where a crack crosses a floor: grey, spalled, rebar showing
    for (let f = 1; f <= floors; f++) if (r() < 0.6 * crack) {
      const y = FH0 + (f - 1) * FH, u = -w / 2 + r() * w, L = 0.3 + r() * 0.9;
      const p = blob(u, y - 0.05, L / 2, 0.12);
      x.save(); p(x); x.clip(); x.fillStyle = '#8c8880'; x.fillRect(0, 0, PW, PH);
      for (let q = 0; q < 1500 * L; q++) { const v = 90 + r() * 90 | 0; x.fillStyle = `rgba(${v},${v - 4},${v - 10},0.6)`; x.fillRect(X(u - L / 2) + r() * L * P, Y(y + 0.1) + r() * 0.3 * P, 1 + r() * 3, 1 + r() * 3); }
      for (const dy of [0.05, -0.08]) { x.strokeStyle = '#5a2e14'; x.lineWidth = Math.max(2, 0.012 * P); x.beginPath(); x.moveTo(X(u - L / 2), Y(y + dy)); x.lineTo(X(u + L / 2), Y(y + dy + (r() - 0.5) * 0.02)); x.stroke(); x.strokeStyle = 'rgba(210,120,60,0.6)'; x.lineWidth = Math.max(1, 0.004 * P); x.stroke(); }
      x.restore();
      x.save(); p(x); x.strokeStyle = 'rgba(25,18,10,0.6)'; x.lineWidth = Math.max(2, 0.02 * P); x.stroke(); x.restore();
      hx.save(); p(hx); hx.fillStyle = '#606060'; hx.fill(); hx.restore();
    }
    // the cracks: dark core, a lighter chipped lip on one side; height = 0 along them
    for (const pts of cracks) {
      for (let i = 1; i < pts.length; i++) {
        const [a, b, wd] = pts[i - 1], [cc, dd] = pts[i], lw = Math.max(1, wd * P);
        x.strokeStyle = 'rgba(255,240,215,0.25)'; x.lineWidth = lw * 2.2; x.beginPath(); x.moveTo(X(a) + 1, Y(b) + 1); x.lineTo(X(cc) + 1, Y(dd) + 1); x.stroke();
        x.strokeStyle = 'rgba(18,12,8,0.92)'; x.lineWidth = lw; x.beginPath(); x.moveTo(X(a), Y(b)); x.lineTo(X(cc), Y(dd)); x.stroke();
        hx.strokeStyle = '#000'; hx.lineWidth = lw * 1.4; hx.beginPath(); hx.moveTo(X(a), Y(b)); hx.lineTo(X(cc), Y(dd)); hx.stroke();
      }
      // hairline branches
      for (let k = 4; k < pts.length; k += 9) if (r() < 0.5) {
        const [u, y] = pts[k], br = crackPts(r, u, y, r() * 6.28, 0.15 + r() * 0.5, 0.004, 0.02);
        x.strokeStyle = 'rgba(30,20,12,0.7)'; x.lineWidth = Math.max(1, 0.004 * P); x.beginPath(); br.forEach(([a, b], q) => q ? x.lineTo(X(a), Y(b)) : x.moveTo(X(a), Y(b))); x.stroke();
      }
    }
  }
  // dust settled on everything
  for (let k = 0; k < PW * PH / 120; k++) { x.fillStyle = `rgba(200,190,170,${0.05 * r()})`; x.fillRect(r() * PW, r() * PH, 1 + r() * 3, 1 + r() * 3); }
  const map = tex(c), nrm = nrmTex(hc, 3.5);
  for (const t of [map, nrm]) { t.repeat.set(1 / w, 1 / H); t.offset.set(0.5, 0); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; }
  return { map, nrm };
}

// ---------- geometry helpers ----------
const box = (w, h, d, x = 0, y = 0, z = 0) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); return g; };
// box with UVs in metres on every face (so tiled textures keep their scale)
function mbox(w, h, d, x = 0, y = 0, z = 0) {
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv, n = g.attributes.normal;
  for (let i = 0; i < uv.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i));
    const su = ax > 0.5 ? d : w, sv = ay > 0.5 ? d : h;
    uv.setXY(i, uv.getX(i) * su, uv.getY(i) * sv);
  }
  g.translate(x, y, z); return g;
}
export const mergeList = (gs) => merge(gs);
const merge = (gs) => { const ok = gs.filter(Boolean).map((g) => g.index ? g.toNonIndexed() : g); for (const g of ok) { if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); } return mergeGeometries(ok, false); };
// a tube along points with a constant radius
const tubeG = (pts, rad, seg = 24, rs = 6) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), seg, rad, rs, false);
// add per-vertex colour (needed when merging into a vertexColors material)
const tint = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(c, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };

// bent rebar bars sticking out of a broken concrete face: origin o, outward dir d, bend toward b
function rebars(r, o, d, b, n = 5, spread = 0.25) {
  const gs = [], side = V3().crossVectors(d, b).normalize();
  for (let i = 0; i < n; i++) {
    const p0 = o.clone().addScaledVector(side, (i / Math.max(1, n - 1) - 0.5) * spread).addScaledVector(b, (r() - 0.5) * 0.06);
    const L = 0.25 + r() * 0.6, bend = 0.2 + r() * 0.9, pts = [p0.clone().addScaledVector(d, -0.05)];
    for (let k = 1; k <= 5; k++) { const s = k / 5, q = p0.clone().addScaledVector(d, L * s).addScaledVector(b, L * bend * s * s).addScaledVector(side, (r() - 0.5) * 0.05 * s); pts.push(q); }
    gs.push(tubeG(pts, 0.006 + r() * 0.003, 16, 5));
  }
  return gs;
}

// ---------- a tube house ----------
// local frame: x across the front (centred), y up, z out of the facade toward the street; the facade at z = 0.
// Returns { group (pivot at the base of the facade), H, spawns: [Vector3 local points where debris breaks off] }
export function makeHouse(M, { w = 4, floors = 4, seed = 1, paint = '#d8b04c', P = 150, detail = 1, roof = 'flat', depth = 12, crack = 1, sign = 0, shutterCol = 0x2f6b5e } = {}) {
  const r = rng(seed * 7919 + 13), FH0 = 3.8, FH = 3.3, H = FH0 + (floors - 1) * FH + 1.0;
  const G = new THREE.Group(), spawns = [];
  // openings: shop on the ground floor; per upper floor a balcony door + window, or one/two windows
  const ops = [], bal = [];
  ops.push({ x0: -w / 2 + 0.28, x1: w / 2 - 0.28, y0: 0.15, y1: 3.0, kind: 'shop' });
  for (let f = 1; f < floors; f++) {
    const y = FH0 + (f - 1) * FH, t = r();
    if (t < 0.55) {
      const dw = 1.1 + r() * 0.3, dx = w > 3.9 ? -w / 2 + 0.5 + dw / 2 + r() * 0.3 : 0;
      ops.push({ x0: dx - dw / 2, x1: dx + dw / 2, y0: y + 0.05, y1: y + 2.45, kind: 'door' });
      if (w > 3.9) ops.push({ x0: dx + dw / 2 + 0.45, x1: Math.min(w / 2 - 0.35, dx + dw / 2 + 1.65), y0: y + 0.95, y1: y + 2.35, kind: 'win' });
      bal.push({ f, y, full: r() < 0.7 });
    } else if (w > 3.6 && t < 0.8) {
      const ww = 1.1; for (const c of [-w / 4, w / 4]) ops.push({ x0: c - ww / 2, x1: c + ww / 2, y0: y + 0.9, y1: y + 2.3, kind: 'win' });
    } else {
      const ww = Math.min(w - 1.2, 2.2); ops.push({ x0: -ww / 2, x1: ww / 2, y0: y + 0.9, y1: y + 2.35, kind: 'win' });
    }
  }
  // the facade: a plate with the openings cut out, its canvas texture in metres
  const shape = new THREE.Shape(); shape.moveTo(-w / 2, 0); shape.lineTo(w / 2, 0); shape.lineTo(w / 2, H); shape.lineTo(-w / 2, H); shape.closePath();
  for (const o of ops) { const h = new THREE.Path(); h.moveTo(o.x0, o.y0); h.lineTo(o.x0, o.y1); h.lineTo(o.x1, o.y1); h.lineTo(o.x1, o.y0); h.closePath(); shape.holes.push(h); }
  const F = facadeTex({ w, H, P, ops, floors, FH0, FH, paint, r, crack });
  const facM = M.std({ map: F.map, normalMap: F.nrm, normalScale: new THREE.Vector2(1.2, 1.2), roughness: 0.92 });
  const fac = new THREE.Mesh(new THREE.ShapeGeometry(shape), facM); fac.castShadow = fac.receiveShadow = true; G.add(fac);
  // reveals: plaster returns into each opening, and a dark interior behind
  const pc = new THREE.Color(paint).multiplyScalar(0.8), revM = M.plasterK(pc), rev = [], inner = [];
  for (const o of ops) {
    const dz = o.kind === 'shop' ? 0.35 : 0.22, ow = o.x1 - o.x0, oh = o.y1 - o.y0, cx = (o.x0 + o.x1) / 2, cy = (o.y0 + o.y1) / 2;
    rev.push(mbox(ow, 0.02, dz, cx, o.y1 + 0.01, -dz / 2), mbox(ow, 0.02, dz, cx, o.y0 - 0.01, -dz / 2), mbox(0.02, oh, dz, o.x0 - 0.01, cy, -dz / 2), mbox(0.02, oh, dz, o.x1 + 0.01, cy, -dz / 2));
    inner.push(box(ow, oh, 0.02, cx, cy, -(o.kind === 'shop' ? 2.5 : 1.5)));
    // window sills: a concrete ledge that sticks out
    if (o.kind === 'win') rev.push(mbox(ow + 0.12, 0.06, 0.12, cx, o.y0 - 0.03, 0.04));
  }
  const revMesh = new THREE.Mesh(merge(rev), revM); revMesh.castShadow = revMesh.receiveShadow = true; G.add(revMesh);
  // interior: dark rooms with a hint of side walls (a box open toward the street)
  for (const o of ops) {
    const deep = o.kind === 'shop' ? 2.5 : 1.5, ow = o.x1 - o.x0, oh = o.y1 - o.y0, cx = (o.x0 + o.x1) / 2, cy = (o.y0 + o.y1) / 2;
    const room = new THREE.Mesh(new THREE.BoxGeometry(ow + 0.6, oh + 0.4, deep), M.std({ color: 0x15110d, roughness: 1, side: THREE.BackSide }));
    room.position.set(cx, cy, -deep / 2 - 0.2); room.receiveShadow = true; G.add(room);
  }
  // floor cornices
  const corn = [];
  for (let f = 1; f <= floors; f++) { const y = f === floors ? H - 1.0 : FH0 + (f - 1) * FH; corn.push(mbox(w + 0.06, 0.16, 0.12, 0, y - 0.1, 0.06)); }
  corn.push(mbox(w + 0.1, 0.12, 0.3, 0, H + 0.06, -0.1));   // parapet cap
  const cornMesh = new THREE.Mesh(merge(corn), M.plasterK(new THREE.Color(paint).multiplyScalar(1.05))); cornMesh.castShadow = cornMesh.receiveShadow = true; G.add(cornMesh);
  // side walls: bare brick (typical of tube houses: only the front is rendered)
  for (const s of [-1, 1]) {
    const sw = new THREE.Mesh(mbox(0.2, H, depth, s * (w / 2 - 0.1), H / 2, -depth / 2 - 0.01), M.brick); sw.castShadow = sw.receiveShadow = true; G.add(sw);
  }
  // roof: flat slab with a stainless water tank, or a pitched tile roof over the top floor
  const top = H - 1.0;
  G.add(Object.assign(new THREE.Mesh(mbox(w, 0.2, depth, 0, top, -depth / 2), M.concrete), { castShadow: true, receiveShadow: true }));
  if (roof === 'tile') {
    const rl = 3.4, rh = 1.7, ang = Math.atan2(rh, rl), len = Math.hypot(rl, rh) + 0.5;
    const pl = new THREE.Mesh(mbox(w + 0.3, 0.05, len), M.tile); pl.rotation.x = -ang; pl.position.set(0, H - 0.2 + rh / 2, -rl / 2 + 0.2); pl.castShadow = pl.receiveShadow = true; G.add(pl);
    for (let k = 0; k < 18; k++) spawns.push(V3(-w / 2 + r() * w, H - 0.1 + r() * rh, -r() * rl));
  } else if (detail > 0) {
    const tank = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 1.6, 24), M.steel); tank.rotation.z = Math.PI / 2; tank.position.set((r() - 0.5) * (w - 1.8), H + 0.7, -2.5 - r() * 3); tank.castShadow = true; G.add(tank);
  }
  // ground floor: roll-up door partly down, a sign board above
  {
    const o = ops[0], ow = o.x1 - o.x0, drop = (0.3 + 0.6 * r()) * (o.y1 - o.y0);
    const sg = new THREE.PlaneGeometry(ow, drop, 24, 8), p = sg.attributes.position, uv = sg.attributes.uv;
    for (let i = 0; i < p.count; i++) { const px = p.getX(i), py = p.getY(i); p.setZ(i, 0.05 * Math.sin(px * 3.1 + seed) * Math.exp(-((py + drop * 0.2) ** 2) * 3) * (r() * 0.5 + 0.5)); uv.setXY(i, uv.getX(i) * ow, uv.getY(i) * drop); }
    sg.computeVertexNormals();
    const sh = new THREE.Mesh(sg, M.shutter); sh.position.set(0, o.y1 - drop / 2, -0.12); sh.castShadow = sh.receiveShadow = true; G.add(sh);
    G.add(Object.assign(new THREE.Mesh(box(ow, 0.05, 0.08, 0, o.y1 - drop, -0.1), M.iron), { castShadow: true }));
    // sign: a board across the front between the shop and the first floor, one end dropped
    const SA = KP.signAtlas(), [u0, v0, u1, v1] = SA.rect(Math.max(0, sign)), sgw = w - 0.2, sgh = 0.68;
    const pg = new THREE.PlaneGeometry(sgw, sgh), pu = pg.attributes.uv;
    for (let i = 0; i < pu.count; i++) pu.setXY(i, u0 + pu.getX(i) * (u1 - u0), v0 + pu.getY(i) * (v1 - v0));
    const board = new THREE.Group(), face = new THREE.Mesh(pg, M.std({ map: SA.tex, roughness: 0.6 }));
    face.position.z = 0.031; board.add(face, new THREE.Mesh(box(sgw, sgh, 0.06), M.iron));
    board.position.set(0, 3.38, 0.12); board.rotation.z = (r() - 0.5) * 0.16 * crack; board.traverse((m) => { m.castShadow = true; });
    if (sign >= 0) G.add(board);
  }
  // windows and doors: wooden frames, glass (some broken out), louvred shutters swung open at odd angles
  const frames = [], glass = [];
  const shCol = new THREE.Color(shutterCol).offsetHSL((r() - 0.5) * 0.05, 0, (r() - 0.5) * 0.1), louM = M.louvre(shCol);
  for (const o of ops) {
    if (o.kind === 'shop') continue;
    const ow = o.x1 - o.x0, oh = o.y1 - o.y0, cx = (o.x0 + o.x1) / 2, cy = (o.y0 + o.y1) / 2, fz = -0.14, t = 0.06;
    frames.push(box(ow, t, t, cx, o.y1 - t / 2, fz), box(ow, t, t, cx, o.y0 + t / 2, fz), box(t, oh, t, o.x0 + t / 2, cy, fz), box(t, oh, t, o.x1 - t / 2, cy, fz), box(0.05, oh, 0.05, cx, cy, fz));
    if (o.kind === 'win') frames.push(box(ow, 0.04, 0.05, cx, o.y0 + oh * 0.62, fz));
    for (const s of [-1, 1]) if (r() < 0.75) glass.push(box(ow / 2 - 0.08, oh - 0.1, 0.006, cx + s * ow / 4, cy, fz));
    if (detail > 0) for (const s of [-1, 1]) {
      if (r() < 0.12) continue;   // one leaf torn off
      const lw = ow / 2, hinge = new THREE.Group(), leaf = new THREE.Mesh(mbox(lw, oh - 0.04, 0.035, s * lw / 2, 0, 0), louM);
      leaf.castShadow = true; hinge.add(leaf);
      hinge.position.set(s > 0 ? o.x1 : o.x0, cy, 0.02);
      const open = 0.25 + r() * 2.6;   // radians outward
      hinge.rotation.y = s > 0 ? -Math.PI + open : Math.PI - open;
      if (r() < 0.2 * crack) { hinge.rotation.z = s * (0.2 + r() * 0.4); hinge.position.y -= 0.15; }   // hanging off one hinge
      G.add(hinge);
    }
  }
  if (frames.length) { const fm = new THREE.Mesh(merge(frames), M.wood); fm.castShadow = fm.receiveShadow = true; G.add(fm); }
  if (glass.length) G.add(new THREE.Mesh(merge(glass), M.glass));
  // balconies: slab, iron railing (some bent), and rebar where a corner broke off
  const rail = [], slabs = [], bars = [];
  for (const b of bal) {
    const y = b.y, bw = w - 0.1, bd = 0.85, broken = r() < 0.45 * crack, cut = broken ? 0.4 + r() * 0.8 : 0, sx = r() < 0.5 ? -1 : 1;
    slabs.push(mbox(bw - cut, 0.14, bd, -sx * cut / 2, y - 0.07, bd / 2));
    slabs.push(mbox(bw - cut, 0.1, 0.06, -sx * cut / 2, y - 0.18, bd - 0.03));   // edge beam drip
    if (broken) bars.push(...rebars(r, V3(sx * (bw / 2 - cut), y - 0.07, bd / 2), V3(sx, 0, 0), V3(0, -1, 0.3).normalize(), 5, 0.6));
    if (detail > 0) {
      const x0 = -bw / 2 + 0.05 + (sx < 0 ? cut : 0), x1 = bw / 2 - 0.05 - (sx > 0 ? cut : 0), z = bd - 0.05, bend = r() < 0.4 * crack ? (r() - 0.5) * 0.5 : 0;
      const seg = [];
      seg.push(box(x1 - x0, 0.045, 0.045, (x0 + x1) / 2, y + 1.0, z), box(x1 - x0, 0.03, 0.03, (x0 + x1) / 2, y + 0.12, z));
      for (let px = x0; px <= x1; px += 0.11) seg.push(box(0.016, 0.88, 0.016, px, y + 0.56, z));
      for (const ex of [x0, x1]) seg.push(box(0.03, 0.03, bd - 0.1, ex, y + 1.0, z / 2 + 0.02));
      const rg = merge(seg);
      if (bend) { const p = rg.attributes.position; for (let i = 0; i < p.count; i++) { const h = clamp((p.getY(i) - y) / 1.0); p.setZ(i, p.getZ(i) + bend * h * h * Math.sin((p.getX(i) - x0) / (x1 - x0) * Math.PI)); } rg.computeVertexNormals(); }
      rail.push(rg);
    }
    for (let k = 0; k < 8; k++) spawns.push(V3(-w / 2 + r() * w, y + r() * 1.0, bd * r()));
  }
  if (slabs.length) { const sm = new THREE.Mesh(merge(slabs), M.concrete); sm.castShadow = sm.receiveShadow = true; G.add(sm); }
  if (rail.length) { const rm = new THREE.Mesh(merge(rail), M.iron); rm.castShadow = true; G.add(rm); }
  // parapet: broken in one place with rebar sticking up
  if (r() < 0.7 * crack) {
    const u = (r() - 0.5) * (w - 1.2);
    bars.push(...rebars(r, V3(u, H - 0.35, 0.02), V3(0, 1, 0), V3(0, 0, 1), 4, 0.5));
    for (let k = 0; k < 14; k++) spawns.push(V3(u + (r() - 0.5) * 1.2, H - r() * 0.8, 0.1));
  }
  if (bars.length) { const bm = new THREE.Mesh(merge(bars), M.rust); bm.castShadow = true; G.add(bm); }
  // AC units on the facade
  if (detail > 0) for (let f = 1; f < floors; f++) if (r() < 0.55) {
    const y = FH0 + (f - 1) * FH + 2.75, u = (r() < 0.5 ? -1 : 1) * (w / 2 - 0.55), ac = new THREE.Group();
    const body = new THREE.Mesh(box(0.8, 0.55, 0.28), M.acBody), fan = new THREE.Mesh(new THREE.CircleGeometry(0.2, 24), M.dark);
    fan.position.set(-0.12, 0, 0.142); ac.add(body, fan, new THREE.Mesh(box(0.04, 0.04, 0.36, -0.3, -0.3, -0.04), M.rust), new THREE.Mesh(box(0.04, 0.04, 0.36, 0.3, -0.3, -0.04), M.rust));
    ac.position.set(u, y, 0.2); ac.rotation.z = (r() - 0.5) * 0.2 * crack; ac.traverse((m) => { m.castShadow = true; });
    G.add(ac);
  }
  // spawn points all over the upper facade (plaster, brick) for the falling debris
  for (let k = 0; k < 40; k++) spawns.push(V3(-w / 2 + r() * w, FH0 + r() * (H - FH0), 0.05));
  return { group: G, H, w, spawns };
}

// ---------- the split road ----------
// chasm centre c(z), half-gap g(z), depth dp(z); builds both road halves, the chasm walls, the muddy water and the
// rubble wedged inside. Each half is its own group (so the halves can be pulled apart while the scene plays).
export function makeRoad(M, { c, g, dp, z0 = 10, z1 = -70, env, seed = 3 } = {}) {
  const r = rng(seed), A = KP.asphalt(), jag = [n1(seed + 1), n1(seed + 2)], hz = n2(seed + 5);
  // z samples, fine near the camera
  const zs = []; for (let z = z0; z > z1; z -= 0.035 + Math.max(0, z0 - z) * 0.006) zs.push(z); zs.push(z1);
  // per-side edge: the gap plus a ragged tear
  const edge = (z, s) => c(z) + s * (g(z) + Math.max(0, 0.07 * jag[(s + 1) / 2].fbm(z * 1.3, 4) + 0.03 * jag[(s + 1) / 2](z * 9) + 0.02)) ;
  // road surface height: slabs dip toward the chasm and heave in places; small cracked steps
  const dropAt = (z) => 0.12 + 0.35 * smooth(0.1, 1.2, g(z));
  const hgt = (x, z, s, e) => {
    const d = Math.abs(x - e), dip = -dropAt(z) * Math.exp(-d / 0.9) * (0.7 + 0.3 * hz(z * 0.3, s * 5));
    return dip + 0.05 * hz.fbm(x * 0.4, z * 0.4, 3) + 0.06 * Math.max(0, hz(x * 0.25 + 9, z * 0.15)) - 0.02;
  };
  // road material: asphalt + wet puddles; a world-space overlay darkens the secondary cracks
  const ov = roadOverlay({ c, g, edge, z0, z1: Math.max(z1, -40), seed });
  const uOvK = { value: 1 };
  const roadM = M.std({ map: A.map, normalMap: A.nrm, normalScale: new THREE.Vector2(0.35, 0.35), roughness: 1, roughnessMap: wetTex(), envMapIntensity: 1.1 });
  roadM.onBeforeCompile = (sh) => {
    sh.uniforms.tOv = { value: ov.tex }; sh.uniforms.uOv = { value: ov.rect }; sh.uniforms.uOvK = uOvK;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp; uniform sampler2D tOv; uniform vec4 uOv; uniform float uOvK;')
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        vec2 ouv = (vWp.xz - uOv.xy) / (uOv.zw - uOv.xy);
        vec4 ovc = (ouv.x > 0.0 && ouv.x < 1.0 && ouv.y > 0.0 && ouv.y < 1.0) ? texture2D(tOv, ouv) : vec4(1.0);
        ovc = mix(vec4(1.0), ovc, uOvK);
        diffuseColor.rgb *= ovc.rgb;
        roughnessFactor = mix(roughnessFactor, 0.9, 1.0 - ovc.a);
        // wet: darker where glossy
        diffuseColor.rgb *= mix(0.42, 1.0, smoothstep(0.08, 0.75, roughnessFactor));`);
  };
  const halves = [];
  for (const s of [-1, 1]) {
    const grp = new THREE.Group();
    // surface grid: across from the torn edge to the kerb
    const NU = 46, pos = [], uv = [], idx = [], top = [];
    zs.forEach((z, j) => {
      const e = edge(z, s), outer = s * ROAD;
      for (let i = 0; i <= NU; i++) {
        const u = Math.pow(i / NU, 1.7), x = e + (outer - e) * u, y = hgt(x, z, s, e);
        pos.push(x, y, z); uv.push(x, -z);
        if (i === 0) top.push([x, y, z]);
      }
      if (j > 0) for (let i = 0; i < NU; i++) { const a = (j - 1) * (NU + 1) + i, b = a + NU + 1; s > 0 ? idx.push(a, a + 1, b, a + 1, b + 1, b) : idx.push(a, b, a + 1, a + 1, b, b + 1); }
    });
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); sg.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); sg.setIndex(idx); sg.computeVertexNormals();
    const surf = new THREE.Mesh(sg, roadM); surf.receiveShadow = true; surf.castShadow = true; grp.add(surf);
    // the chasm wall under this edge: rows going down; the asphalt lip overhangs the gravel slightly
    const D = [0, 0.085, 0.095, 0.2, 0.38, 0.6, 0.85, 1.1, 1.4, 1.7, 2.0, 2.4, 2.8, 3.2, 3.6], wp = [], wu = [], wc = [], wi = [], wn = n2(seed + 9 + s);
    top.forEach(([x0, y0, z], j) => {
      const dep = dp(z), gap = g(z);
      D.forEach((d0, k) => {
        const d = Math.min(d0, dep), inward = -s * (d > 0.09 ? 0.03 : 0) + s * 0.0;
        // walls lean toward each other with depth and are lumpy; layers below the tar crumble back more
        const lump = d > 0.09 ? 0.09 * wn.fbm(z * 1.6, d * 1.6, 4) * smooth(0.08, 0.4, d) : 0;
        const x = x0 + inward - s * Math.min(gap * 0.85, d * 0.22) - s * lump;
        wp.push(x, y0 - d, z); wu.push(-z, d);
        const ao = 1 - 0.75 * smooth(0, 2.4, d) - 0.25 * smooth(0, 0.5, 0.5 - gap);
        wc.push(ao, ao, ao);
      });
      if (j > 0) { const n = D.length; for (let k = 0; k < n - 1; k++) { const a = (j - 1) * n + k, b = a + n; s > 0 ? wi.push(a, b, a + 1, a + 1, b, b + 1) : wi.push(a, a + 1, b, a + 1, b + 1, b); } }
    });
    const wg = new THREE.BufferGeometry(); wg.setAttribute('position', new THREE.Float32BufferAttribute(wp, 3)); wg.setAttribute('uv', new THREE.Float32BufferAttribute(wu, 2)); wg.setAttribute('color', new THREE.Float32BufferAttribute(wc, 3)); wg.setIndex(wi); wg.computeVertexNormals();
    const wall = new THREE.Mesh(wg, M.wall); wall.receiveShadow = true; wall.castShadow = true; grp.add(wall);
    // closing the gap (open(k) below): each row slides toward the centre line, the surface stretches from the kerb
    const sF = new Float32Array(pos.length / 3), sD = new Float32Array(pos.length / 3), wD = new Float32Array(wp.length / 3);
    zs.forEach((z, j) => { const e = edge(z, s), outer = s * ROAD; for (let i = 0; i <= NU; i++) { const v = j * (NU + 1) + i; sF[v] = (outer - pos[v * 3]) / (outer - e); sD[v] = e - c(z); } });
    top.forEach(([, , z], j) => D.forEach((_, k) => { wD[j * D.length + k] = edge(z, s) - c(z); }));
    halves.push({ grp, s, top, surf, wall, sP: Float32Array.from(pos), sF, sD, wP: Float32Array.from(wp), wD });
  }
  // muddy water at the bottom: a ribbon between the walls, glossy, rippling
  const wpos = [], wuv = [], widx = [];
  zs.forEach((z, j) => {
    const lv = -Math.min(2.6, dp(z) * 0.78) + 0.05 * Math.sin(z * 0.2);
    const xa = c(z) - g(z) * 1.2 - 0.4, xb = c(z) + g(z) * 1.2 + 0.4;
    wpos.push(xa, lv, z, xb, lv, z); wuv.push(xa, -z, xb, -z);
    if (j > 0) { const a = (j - 1) * 2; widx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  });
  const wgeo = new THREE.BufferGeometry(); wgeo.setAttribute('position', new THREE.Float32BufferAttribute(wpos, 3)); wgeo.setAttribute('uv', new THREE.Float32BufferAttribute(wuv, 2)); wgeo.setIndex(widx); wgeo.computeVertexNormals();
  const water = new THREE.Mesh(wgeo, M.std({ color: 0x2a1e12, roughness: 0.22, normalMap: rippleTex(), normalScale: new THREE.Vector2(0.6, 0.6), envMapIntensity: 0.45 }));
  water.receiveShadow = true;
  // rubble wedged in the gap: asphalt slab pieces and stones
  const rub = [], rr = rng(seed + 33);
  for (let k = 0; k < 140; k++) {
    const z = z0 - 2 - rr() * Math.min(40, z0 - z1 - 4), gg = g(z); if (gg < 0.15) continue;
    const d = 0.3 + rr() * Math.min(2.4, dp(z) * 0.85), s = 0.06 + rr() * Math.min(0.35, gg * 0.4);
    const geo = chunkGeo(100 + k, 1.6, 0.6 + rr() * 0.6, 1.2);
    const m = new THREE.Matrix4().compose(V3(c(z) + (rr() - 0.5) * gg * 0.8, -d, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rr() * 3, rr() * 3, rr() * 3)), V3(s, s, s));
    geo.applyMatrix4(m); tint(geo, rr() < 0.4 ? [0.16, 0.16, 0.15] : [0.45 + rr() * 0.2, 0.4 + rr() * 0.15, 0.33]); rub.push(geo);
  }
  const rubble = new THREE.Mesh(merge(rub), M.std({ vertexColors: true, roughness: 0.9 })); rubble.castShadow = rubble.receiveShadow = true;
  // k = 0: the road whole (the tear closed to a seam, flat); k = 1: torn open as built
  let lastK = 1;
  const open = (k) => {
    if (Math.abs(k - lastK) < 1e-4) return; lastK = k;
    for (const h of halves) {
      const a = h.surf.geometry.attributes.position, w = h.wall.geometry.attributes.position, sh = 1 - k;
      for (let v = 0; v < a.count; v++) a.setXYZ(v, h.sP[v * 3] - h.sD[v] * h.sF[v] * sh, h.sP[v * 3 + 1] * (0.15 + 0.85 * k) - 0.02 * sh, h.sP[v * 3 + 2]);
      for (let v = 0; v < w.count; v++) { const d = h.wP[v * 3 + 1]; w.setXYZ(v, h.wP[v * 3] - h.wD[v] * sh, d * (0.15 + 0.85 * k), h.wP[v * 3 + 2]); }
      a.needsUpdate = w.needsUpdate = true; h.surf.geometry.computeVertexNormals();
    }
    water.visible = rubble.visible = k > 0.15; uOvK.value = smooth(0, 0.5, k);
  };
  return { halves, water, rubble, edge, hgt, zs, open };
}

// world-space overlay over the near road: secondary cracks fanning out from the chasm, lane paint, dust
function roadOverlay({ c, g, edge, z0, z1, seed }) {
  const PXM = 70, x0 = -ROAD, x1 = ROAD, W = Math.round((x1 - x0) * PXM), Hh = Math.round((z0 - z1) * PXM);
  const [cn, x] = cv(W, Hh), r = rng(seed + 50);
  x.fillStyle = 'rgba(255,255,255,1)'; x.fillRect(0, 0, W, Hh);
  // canvas u = x, v = z (top row = z1 .. bottom = z0 after flipY: uv.y = (z - z1)/(z0 - z1)); flipY maps v=1 to the top
  const PX = (wx) => (wx - x0) * PXM, PZ = (wz) => (1 - (wz - z1) / (z0 - z1)) * Hh;
  // lane paint: worn white dashes in the middle and edge lines (multiplied, so brighter than the asphalt: alpha trick
  // is not available for brightening; paint is pale grey times a 1.6 lift baked into the overlay range below)
  // dust and grit along the torn edges
  for (const s of [-1, 1]) for (let z = z0; z > z1; z -= 0.03) {
    const e = edge(z, s);
    for (let k = 0; k < 3; k++) { const d = Math.pow(r(), 2) * 0.9; x.fillStyle = `rgba(${150 + r() * 60},${140 + r() * 50},${120 + r() * 40},${0.25 + 0.5 * r()})`; const sz = 1 + r() * 4; x.fillRect(PX(e + s * d) - sz / 2, PZ(z) - sz / 2, sz, sz); }
  }
  // secondary cracks: from the edge outward at a slant, branching
  const crack = (wx, wz, a, L, w0) => {
    let px = wx, pz = wz; x.strokeStyle = 'rgba(8,7,6,0.95)'; x.lineCap = 'round';
    const n = Math.round(L / 0.03);
    for (let i = 0; i < n; i++) {
      a += (r() - 0.5) * 0.7; const nx = px + Math.cos(a) * 0.03, nz = pz + Math.sin(a) * 0.03;
      x.lineWidth = Math.max(1, w0 * PXM * (1 - i / n)); x.beginPath(); x.moveTo(PX(px), PZ(pz)); x.lineTo(PX(nx), PZ(nz)); x.stroke();
      if (r() < 0.04) crack(nx, nz, a + (r() < 0.5 ? 0.8 : -0.8), L * (0.2 + 0.3 * r()), w0 * 0.5);
      px = nx; pz = nz; if (Math.abs(px) > ROAD) break;
    }
  };
  for (const s of [-1, 1]) for (let z = z0; z > z1; z -= 0.5 + r() * 1.5) {
    if (g(z) < 0.05) continue;
    const e = edge(z, s), a = (s > 0 ? 0 : Math.PI) + (r() - 0.5) * 1.6;
    crack(e, z, a, 0.6 + r() * 3.5 * Math.min(1, g(z)), 0.012 + r() * 0.02);
  }
  // alligator cracking near the edge where the slab bent down
  for (const s of [-1, 1]) for (let k = 0; k < 900; k++) {
    const z = z0 - r() * (z0 - z1), e = edge(z, s), d = Math.pow(r(), 1.5) * 0.9 * Math.min(1, g(z) + 0.2);
    let px = e + s * d, pz = z, a = r() * 6.28; x.strokeStyle = 'rgba(12,10,9,0.8)'; x.lineWidth = 1.2; x.beginPath(); x.moveTo(PX(px), PZ(pz));
    for (let i = 0; i < 4; i++) { a += (r() - 0.5) * 2; px += Math.cos(a) * 0.05; pz += Math.sin(a) * 0.05; x.lineTo(PX(px), PZ(pz)); } x.stroke();
  }
  const t = new THREE.CanvasTexture(cn); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
  return { tex: t, rect: new THREE.Vector4(x0, z1, x1, z0) };
}

// ---------- broken pipes across the chasm, the water gushing out ----------
export function makePipes(M, { c, g, edge, hgt, list }) {
  const G = new THREE.Group(), jets = [];
  for (const p of list) {
    const { z, d, rad, kind, slip = [0, 0.12, 0.25] } = p;
    for (const s of [-1, 1]) {
      const e = edge(z, s), y0 = hgt(e, z, s, e) - d, stick = 0.15 + 0.35 * Math.random();
      const L = 1.2 + stick, geo = new THREE.CylinderGeometry(rad, rad, L, 20, 12, true), pp = geo.attributes.position, jr = rng(Math.round(z * 100) + s);
      // jagged broken end at +y (toward the chasm)
      for (let i = 0; i < pp.count; i++) if (pp.getY(i) > L / 2 - 1e-4) pp.setY(i, pp.getY(i) - jr() * rad * 2.2);
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, kind === 'pvc' ? M.pvc : M.rust); m.material = m.material.clone(); m.material.side = THREE.DoubleSide;
      // axis along x pointing into the gap; the far half slipped (fault offset)
      const o = s > 0 ? slip : [0, 0, 0];
      m.rotation.z = s > 0 ? Math.PI / 2 : -Math.PI / 2;
      m.position.set(e + s * (L / 2 - stick) * -1 + o[0], y0 + o[1], z + o[2]);
      m.castShadow = true; G.add(m);
      if (p.jet === s) jets.push({ o: V3(e - s * stick, y0 + o[1], z + o[2]), dir: V3(-s, 0.15, (Math.random() - 0.5) * 0.3).normalize(), rad, v: p.v || 2.6 });
    }
  }
  // the gush: a falling ribbon of particles, muddy, plus a splash ring at the water
  const N = 2600, per = Math.ceil(N / Math.max(1, jets.length)), seeds = [];
  const pts = softPoints({
    count: N, sizeAtten: true, additive: false, depthWrite: false,
    place: (i) => { const r = Math.random(); seeds.push([r, Math.random(), Math.random(), Math.random()]); return { p: [0, -50, 0], s: 0.02 + 0.05 * Math.random(), c: [0.32, 0.24, 0.16] }; },
  });
  const pos = pts.geometry.attributes.position;
  const update = (t, water = -2.0) => {
    for (let i = 0; i < N; i++) {
      const J = jets[Math.floor(i / per) % jets.length]; if (!J) continue;
      const [a, b, cc, dd] = seeds[i], life = 1.1, u = ((t * 0.9 + a * life) % life), sp = J.v * (0.8 + 0.4 * b);
      const spread = J.rad * 0.8;
      let x = J.o.x + J.dir.x * sp * u + (cc - 0.5) * spread * (1 + 3 * u), y = J.o.y + J.dir.y * sp * u - 4.9 * u * u + (dd - 0.5) * spread, z = J.o.z + J.dir.z * sp * u + (b - 0.5) * spread * (1 + 2 * u);
      if (y < water) { const k = (y - water); y = water + Math.abs(Math.sin((a + b) * 40)) * 0.25 * Math.exp(k * 2); }
      pos.setXYZ(i, x, y, z);
    }
    pos.needsUpdate = true;
  };
  G.add(pts);
  return { group: G, jets, update, pts };
}

// severed roots hanging out of the chasm walls (tubes), and a root ball
export function makeRoots(M, { c, g, edge, hgt, z0, z1, n = 80, seed = 8 }) {
  const r = rng(seed), gs = [];
  for (let k = 0; k < n; k++) {
    const z = z0 - r() * (z0 - z1), s = r() < 0.5 ? -1 : 1, gg = g(z); if (gg < 0.2) continue;
    const e = edge(z, s), d = 0.45 + r() * 1.4, y0 = hgt(e, z, s, e) - d, x0 = e - s * Math.min(gg * 0.85, d * 0.22) + s * 0.05;
    const L = 0.15 + r() * 0.7, pts = [V3(x0 + s * 0.1, y0, z)];
    let p = V3(x0, y0, z), dir = V3(-s, -0.2 - r() * 0.8, (r() - 0.5) * 0.6).normalize();
    for (let i = 1; i <= 6; i++) { dir.add(V3((r() - 0.5) * 0.4, -0.25, (r() - 0.5) * 0.4)).normalize(); p = p.clone().addScaledVector(dir, L / 6); pts.push(p); }
    const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 18, 0.004 + r() * 0.016, 5, false);
    // taper toward the tip
    const pp = geo.attributes.position, nr = 6;
    for (let i = 0; i < pp.count; i++) { const seg = Math.floor(i / nr) / 18, ci = Math.floor(i / nr), cp = new THREE.CatmullRomCurve3(pts).getPointAt(Math.min(1, seg)); const q = V3(pp.getX(i), pp.getY(i), pp.getZ(i)).sub(cp).multiplyScalar(1 - 0.85 * seg).add(cp); pp.setXYZ(i, q.x, q.y, q.z); void ci; }
    gs.push(geo);
  }
  const m = new THREE.Mesh(merge(gs), M.std({ color: 0x4a3322, roughness: 0.9 })); m.castShadow = true;
  return m;
}

// ---------- concrete power pole with crossarms and a tangle of cables ----------
export function makePole(M, { h = 9, seed = 1 } = {}) {
  const G = new THREE.Group(), r = rng(seed);
  const p = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.2, h, 16), M.pole); p.position.y = h / 2; p.castShadow = p.receiveShadow = true; G.add(p);
  for (const y of [h - 0.6, h - 1.6]) { const a = new THREE.Mesh(box(1.6, 0.1, 0.1), M.iron); a.position.y = y; a.castShadow = true; G.add(a); }
  // a box transformer and coiled cable bundles hanging on the pole
  const t = new THREE.Mesh(box(0.5, 0.7, 0.35), M.std({ color: 0x6f7470, roughness: 0.6, metalness: 0.4 })); t.position.set(0, h - 3, 0.3); t.castShadow = true; G.add(t);
  const coils = [];
  for (let k = 0; k < 3; k++) { const tor = new THREE.TorusGeometry(0.28 + r() * 0.15, 0.012, 6, 40); tor.rotateY(r() * 3); tor.translate(0.15, h - 3.8 - k * 0.3, 0.25); coils.push(tor); }
  G.add(Object.assign(new THREE.Mesh(merge(coils), M.cable), { castShadow: true }));
  return { group: G, top: h - 0.6 };
}
// sagging cables between two points (world): n wires, random sag, a few slack loops
export function cablesBetween(a, b, { n = 12, sag = 0.6, seed = 1, spread = 0.5 } = {}) {
  const r = rng(seed), gs = [];
  for (let k = 0; k < n; k++) {
    const oa = V3((r() - 0.5) * spread, (r() - 0.5) * spread * 0.8, (r() - 0.5) * spread), ob = V3((r() - 0.5) * spread, (r() - 0.5) * spread * 0.8, (r() - 0.5) * spread);
    const pa = a.clone().add(oa), pb = b.clone().add(ob), s = sag * (0.6 + r() * 1.2), pts = [];
    for (let i = 0; i <= 16; i++) { const u = i / 16, q = pa.clone().lerp(pb, u); q.y -= s * 4 * u * (1 - u); pts.push(q); }
    gs.push(tubeG(pts, 0.006 + r() * 0.01, 48, 4));
  }
  return gs;
}

// ---------- instanced debris in the air ----------
// pieces leave the spawn points with a push toward the street, tumble and fall; each loops on its own phase so there
// are always some in the air. slow < 1 is slow motion.
export function makeDebris(M, { spawns, counts = { brick: 420, tile: 240, chunk: 260, flake: 160, splinter: 60 }, slow = 0.5, seed = 4, ground = () => 0, fall = 2.6 }) {
  const r = rng(seed), G = new THREE.Group(), sets = [];
  const brickG = chunkGeo(seed + 1, 0.22, 0.065, 0.105), PL = KP.plaster(), BR = KP.brick();
  const tm = (o) => M.std({ map: PL.map, normalMap: PL.nrm, roughness: 0.95, ...o });
  const tileG = (() => { const g = new THREE.CylinderGeometry(0.11, 0.1, 0.32, 10, 1, true, 0, Math.PI * 0.9); return g; })();
  const chunkG = chunkGeo(seed + 5, 0.24, 0.15, 0.2);
  const flakeG = chunkGeo(seed + 6, 0.12, 0.014, 0.09);
  const splG = new THREE.BoxGeometry(0.5, 0.025, 0.04);
  const defs = [
    ['brick', brickG, tm({ map: BR.map }), () => new THREE.Color(1, 1, 1).multiplyScalar(0.55 + 0.3 * r()), 1],
    ['tile', tileG, tm({ map: KP.rooftile().map, side: THREE.DoubleSide, roughness: 0.8 }), () => new THREE.Color(1, 1, 1).multiplyScalar(0.5 + 0.3 * r()), 1],
    ['chunk', chunkG, tm({}), () => r() < 0.25 ? new THREE.Color(0xa88a48).offsetHSL(0, -0.1, -0.1 * r()) : new THREE.Color().setHSL(0.08, 0.05, 0.2 + r() * 0.12), 1.2],
    ['flake', flakeG, tm({}), () => r() < 0.6 ? new THREE.Color(0x9c7e40).offsetHSL(0, 0, (r() - 0.5) * 0.1) : new THREE.Color(0x6a655c), 0.8],
    ['splinter', splG, M.std({ roughness: 0.8 }), () => new THREE.Color().setHSL(0.08, 0.45, 0.25 + r() * 0.12), 1],
  ];
  for (const [k, geo, mat, col, scl] of defs) {
    const N = counts[k] || 0; if (!N) continue;
    const im = new THREE.InstancedMesh(geo, mat, N); im.castShadow = true; im.frustumCulled = false;
    const P = [];
    for (let i = 0; i < N; i++) {
      const sp = spawns[Math.floor(r() * spawns.length)];
      P.push({ o: sp.p.clone(), v: sp.out.clone().multiplyScalar(0.3 + r() * 1.5).add(V3((r() - 0.5) * 0.8, r() * 1.4, (r() - 0.5) * 0.8)), ax: V3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(), w: 2 + r() * 9, ph: r(), s: scl * (0.6 + r() * 0.8) });
      im.setColorAt(i, col());
    }
    im.instanceColor.needsUpdate = true; G.add(im); sets.push({ im, P });
  }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = V3(), p = V3();
  const update = (t) => {
    for (const { im, P } of sets) {
      for (let i = 0; i < P.length; i++) {
        const D = P[i], u = ((t * slow / fall + D.ph) % 1) * fall;
        p.copy(D.o).addScaledVector(D.v, u); p.y -= 4.9 * u * u;
        const gy = ground(p.x, p.z);
        if (p.y < gy) { sc.setScalar(0); } else sc.setScalar(D.s);
        q.setFromAxisAngle(D.ax, D.w * u + D.ph * 20);
        m4.compose(p, q, sc); im.setMatrixAt(i, m4);
      }
      im.instanceMatrix.needsUpdate = true;
    }
  };
  return { group: G, update };
}

// a broken concrete / plaster chunk: a subdivided box, its corners knocked off and faces chipped, flat-shaded so the
// fracture faces read sharp; box uvs keep the plaster grain on it
export function chunkGeo(seed, sx = 1, sy = 0.6, sz = 0.8) {
  const r = rng(seed), nz = n2(seed + 300);
  let g = new THREE.BoxGeometry(sx, sy, sz, 6, 4, 6);
  const p = g.attributes.position, v = V3();
  // a few random cutting planes shear off corners
  const cuts = []; for (let k = 0; k < 4; k++) { const d = V3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(); cuts.push([d, 0.25 + r() * 0.2]); }
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    for (const [d, o] of cuts) { const h = v.x / sx * d.x + v.y / sy * d.y + v.z / sz * d.z - o; if (h > 0) v.addScaledVector(d, -h * Math.min(sx, sy, sz) * 1.6); }
    v.multiplyScalar(1 + 0.1 * nz(v.x / sx * 3 + v.y / sy * 2, v.z / sz * 3) + 0.04 * nz(v.x / sx * 11 + 40, v.y / sy * 7 + v.z / sz * 11));
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g = g.toNonIndexed(); g.computeVertexNormals();
  return g;
}

// static rubble heaped at the foot of the houses and on the road: bricks, concrete chunks (some still painted), plaster
// flakes, all sitting in a mound of grey-ochre powder
export function makeRubble(M, { spots, n = 1600, seed = 6, ground = () => 0 }) {
  const r = rng(seed), brickG = chunkGeo(seed + 1, 0.22, 0.065, 0.105);
  const chunkGs = [0, 1, 2, 3].map((k) => chunkGeo(seed + 10 + k, 0.3, 0.13 + 0.05 * k, 0.24));
  const flakeG = chunkGeo(seed + 20, 0.16, 0.025, 0.12);
  const G = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const PL = KP.plaster();
  const sets = [
    [brickG, n, () => new THREE.Color().setHSL((8 + r() * 14) / 360, 0.45 + r() * 0.15, 0.22 + r() * 0.1), 1],
    ...chunkGs.map((g) => [g, Math.round(n * 0.12), () => r() < 0.25 ? new THREE.Color(0xa88c4e).offsetHSL(0, -0.15 * r(), -0.12 * r()) : new THREE.Color().setHSL(0.08, 0.05, 0.22 + r() * 0.14), 0.5 + r() * 0.7]),
    [flakeG, Math.round(n * 0.5), () => r() < 0.5 ? new THREE.Color(0xa8874a).offsetHSL(0, -0.1, (r() - 0.5) * 0.1) : new THREE.Color(0x7c766c), 1],
  ];
  for (const [geo, N, col, scl] of sets) {
    const im = new THREE.InstancedMesh(geo, M.std({ map: PL.map, normalMap: PL.nrm, roughness: 0.93, flatShading: true }), N); im.castShadow = im.receiveShadow = true;
    for (let i = 0; i < N; i++) {
      const s = spots[Math.floor(r() * spots.length)], a = r() * 6.28, rr = Math.pow(r(), 1.3) * s.r, x = s.x + Math.cos(a) * rr, z = s.z + Math.sin(a) * rr * 1.6;
      const heap = s.h * (1 - rr / s.r) * (0.4 + 0.6 * r());
      e.set(r() * 3, r() * 3, r() * 3); q.setFromEuler(e); const k = scl * (0.6 + r() * 0.8);
      m4.compose(V3(x, ground(x, z) + heap + 0.02, z), q, V3(k, k, k)); im.setMatrixAt(i, m4); im.setColorAt(i, col());
    }
    im.instanceColor.needsUpdate = true; G.add(im);
  }
  // powder mounds under the heaps
  const mounds = [], nz = n2(seed + 40);
  for (const s of spots) {
    const geo = new THREE.CircleGeometry(1, 28, 0, Math.PI * 2); geo.rotateX(-Math.PI / 2);
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const lx = p.getX(i), lz = p.getZ(i), d = Math.hypot(lx, lz), rad = 1 + 0.25 * nz(Math.atan2(lz, lx) * 2 + s.x, s.z);
      const x = s.x + lx * s.r * 1.15 * rad, z = s.z + lz * s.r * 1.6 * 1.15 * rad;
      p.setXYZ(i, x, ground(x, z) + 0.01 + s.h * 0.75 * Math.pow(Math.max(0, 1 - d), 1.6) * (0.8 + 0.4 * nz(x * 3, z * 3)), z);
    }
    geo.computeVertexNormals(); mounds.push(geo);
  }
  const mound = new THREE.Mesh(merge(mounds), M.std({ map: PL.map, color: 0x8a7a62, roughness: 1 }));
  mound.receiveShadow = true; G.add(mound);
  return G;
}

// ---------- the uprooted tree ----------
export function makeTree(M, { kind = 0, scale = 0.6, dust = 0.35 } = {}) {
  const K = treeKinds()[kind], G = new THREE.Group();
  const wood = new THREE.Mesh(K.wood, M.bark); wood.castShadow = true; wood.scale.setScalar(scale);
  const leafC = new THREE.Color(1, 1, 1).lerp(new THREE.Color(0.75, 0.72, 0.62), dust);
  const leaf = new THREE.Mesh(K.leaf, M.std({ map: leafAtlas(), vertexColors: true, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.75, color: leafC }));
  leaf.castShadow = true; leaf.scale.setScalar(scale);
  G.add(wood, leaf);
  // root plate: a slab of soil torn up with the roots, roots fanning out of it
  const r = rng(71), plate = new THREE.Mesh(rockGeo({ radius: 1, detail: 3, seed: 21, amp: 0.3, freq: 1.8, stretch: [1.25, 0.5, 1.25] }), M.soil);
  plate.position.y = -0.35; plate.castShadow = true; G.add(plate);
  const rs = [];
  for (let k = 0; k < 40; k++) {
    const a = r() * 6.28, d = V3(Math.cos(a), -0.3 - r() * 0.6, Math.sin(a)).normalize(), pts = [V3(0, -0.3, 0)];
    let p = V3(0, -0.3, 0); const L = 0.6 + r() * 1.4;
    for (let i = 1; i <= 6; i++) { d.add(V3((r() - 0.5) * 0.5, -0.1, (r() - 0.5) * 0.5)).normalize(); p = p.clone().addScaledVector(d, L / 6); pts.push(p); }
    rs.push(tubeG(pts, 0.015 + r() * 0.04, 16, 6));
  }
  G.add(Object.assign(new THREE.Mesh(merge(rs), M.bark), { castShadow: true }));
  return G;
}

// ---------- a close-up street tree (bàng / sấu): branching bark trunk, thousands of leaves, torn-up root plate ----------
// built upright with its base at the origin; tip it over with the group's rotation (the plate comes up with it).
// tapered tube along pts, uvs in metres (u around, v along) so the bark tiles at its real size
function taperTube(pts, r0, r1, seg = 16, rs = 10, wob = null) {
  const cu = new THREE.CatmullRomCurve3(pts), g = new THREE.TubeGeometry(cu, seg, 1, rs, false), p = g.attributes.position, uv = g.attributes.uv;
  const len = cu.getLength(), q = V3(), cp = V3();
  for (let i = 0; i <= seg; i++) {
    const t = i / seg, rad = r0 + (r1 - r0) * t; cu.getPointAt(t, cp);
    for (let j = 0; j <= rs; j++) {
      const k = i * (rs + 1) + j, a = j / rs * 6.283;
      const bump = wob ? 1 + wob(t, a) : 1;
      q.fromBufferAttribute(p, k).sub(cp).multiplyScalar(rad * bump).add(cp); p.setXYZ(k, q.x, q.y, q.z);
      uv.setXY(k, j / rs * 6.283 * rad, t * len);
    }
  }
  g.computeVertexNormals(); return { g, cu };
}
// a leaf on transparent: glossy dark green oval with a midrib and veins; 4 shades across the atlas
const streetLeafTex = () => once('streetLeaf', () => {
  const S = 128, [c, x] = cv(S * 4, S), r = rng(91);
  const cols = [['#3f5a26', '#2c4219'], ['#4d6a2c', '#33491c'], ['#5c6e2e', '#3c4a1e'], ['#7a7a34', '#545424']];
  cols.forEach(([a, b], k) => {
    x.save(); x.translate(k * S + S / 2, S / 2);
    const gr = x.createLinearGradient(-S * 0.45, 0, S * 0.45, 0); gr.addColorStop(0, b); gr.addColorStop(0.5, a); gr.addColorStop(1, b);
    x.fillStyle = gr; x.beginPath(); x.moveTo(-S * 0.47, 0);
    x.bezierCurveTo(-S * 0.2, -S * 0.36, S * 0.25, -S * 0.3, S * 0.47, 0); x.bezierCurveTo(S * 0.25, S * 0.3, -S * 0.2, S * 0.36, -S * 0.47, 0); x.fill();
    x.strokeStyle = 'rgba(190,200,140,0.5)'; x.lineWidth = 2; x.beginPath(); x.moveTo(-S * 0.47, 0); x.lineTo(S * 0.44, 0); x.stroke();
    x.lineWidth = 1; x.strokeStyle = 'rgba(160,170,110,0.3)';
    for (let i = -3; i <= 3; i++) if (i) { const u = i * S * 0.1; x.beginPath(); x.moveTo(u, 0); x.lineTo(u + S * 0.08, -S * 0.2); x.moveTo(u, 0); x.lineTo(u + S * 0.08, S * 0.2); x.stroke(); }
    for (let i = 0; i < 6; i++) { x.fillStyle = `rgba(120,90,40,${0.15 + 0.2 * r()})`; x.beginPath(); x.arc((r() - 0.5) * S * 0.6, (r() - 0.5) * S * 0.25, 2 + r() * 5, 0, 6.3); x.fill(); }
    x.restore();
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
});
// keep-out boxes for a tree's crown (balconies, signs, the cable run): clip(p) pushes a tree-local point out of the
// world-space boxes along the shortest way and returns the push (0 when it was clear), so the crown grows round them
// the way a pruned street tree does.  boxes: [{ min: [x, y, z], max: [x, y, z] }], pos/s: where the tree stands
export const crownClip = (boxes, pos, s = 1) => (p) => {
  const w = p.clone().multiplyScalar(s).add(pos), w0 = w.clone();
  for (const b of boxes) {
    const pen = [0, 1, 2].map((a) => { const lo = w.getComponent(a) - b.min[a], hi = b.max[a] - w.getComponent(a); return lo < hi ? -lo : hi; });
    if (pen.some((v, a) => w.getComponent(a) <= b.min[a] || w.getComponent(a) >= b.max[a])) continue;
    const a = [0, 1, 2].reduce((m, k) => (Math.abs(pen[k]) < Math.abs(pen[m]) ? k : m), 0);
    w.setComponent(a, w.getComponent(a) + pen[a] * 1.02);
  }
  const d = w.distanceTo(w0); p.copy(w.sub(pos).multiplyScalar(1 / s)); return d;
};
// toward: a bias added to the main limbs' directions (a street tree leans out over the road, away from the houses)
export function makeStreetTree(M, { seed = 5, trunkH = 3.2, r0 = 0.2, nLeaf = 9000, leafS = 0.2, dust = 0.3, plateR = 1.05, clip = null, spread = 0.45, toward = null } = {}) {
  const r = rng(seed), G = new THREE.Group(), wood = [], tips = [], nz = n2(seed + 7);
  const barkW = (t, a) => 0.06 * nz(a * 2.2, t * 9) + 0.03 * nz(a * 6, t * 30);
  // trunk with a flare at the foot, then limbs that split three times
  const tp = [V3(0, -0.4, 0)]; let p = V3(0, -0.4, 0), d = V3(0, 1, 0);
  for (let i = 1; i <= 6; i++) { d.add(V3((r() - 0.5) * 0.12, 0, (r() - 0.5) * 0.12)).normalize(); p = p.clone().addScaledVector(d, (trunkH + 0.4) / 6); tp.push(p); }
  const T = taperTube(tp, r0, r0 * 0.7, 24, 18, (t, a) => barkW(t, a) + 0.5 * Math.pow(Math.max(0, 1 - t * 4), 2) * (0.6 + 0.4 * Math.sin(a * 5)));
  wood.push(T.g);
  const branch = (o, dir, len, rad, depth) => {
    const pts = [o.clone()]; let q = o.clone(); const dd = dir.clone();
    for (let i = 1; i <= 5; i++) {
      dd.add(V3((r() - 0.5) * 0.3, 0.05 - 0.06 * (3 - depth), (r() - 0.5) * 0.3)).normalize(); q = q.clone().addScaledVector(dd, len / 5);
      // a limb that runs into a keep-out box is turned back along the push (pruned limbs grow on that way)
      if (clip) { const q0 = q.clone(); if (clip(q) > 0) dd.add(q.clone().sub(q0).normalize().multiplyScalar(1.5)).normalize(); }
      pts.push(q);
    }
    const B = taperTube(pts, rad, rad * 0.62, depth > 1 ? 12 : 6, depth > 1 ? 10 : 6, depth > 1 ? barkW : null); wood.push(B.g);
    if (depth === 0) { for (let i = 1; i <= 5; i++) tips.push(B.cu.getPointAt(i / 5)); return; }
    const n = 2 + (r() < 0.6 ? 1 : 0);
    for (let k = 0; k < n; k++) {
      const t = 0.55 + 0.45 * r(), at = B.cu.getPointAt(t), nd = dd.clone().add(V3(r() - 0.5, (r() - 0.2) * 0.6, r() - 0.5).multiplyScalar(1.5)).normalize();
      branch(at, nd, len * (0.6 + 0.2 * r()), rad * 0.62 * (1 - 0.3 * t) + 0.004, depth - 1);
    }
  };
  const top = tp[tp.length - 1];
  for (let k = 0; k < 4; k++) { const a = k / 4 * 6.283 + r(); branch(top.clone().add(V3(0, -0.3 * r(), 0)), V3(Math.cos(a), 0.9 + 0.5 * r(), Math.sin(a)).add(toward ?? V3()).normalize(), 1.7 + r() * 0.5, r0 * 0.5, 3); }
  const barkM = M.std({ map: KP.bark().map, normalMap: KP.bark().nrm, normalScale: new THREE.Vector2(1.6, 1.6), roughness: 0.95, color: 0x6a5c4e });
  const W = new THREE.Mesh(merge(wood), barkM); W.castShadow = W.receiveShadow = true; G.add(W);
  // leaves: instanced cards in clusters along the twigs, facing loosely up/out
  const lg = new THREE.PlaneGeometry(leafS, leafS * 0.55); lg.translate(leafS * 0.45, 0, 0);
  const lm = M.std({ map: streetLeafTex(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.55, envMapIntensity: 0.4 });
  // atlas cell per instance through a uv offset attribute
  const cell = new Float32Array(nLeaf);
  lm.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float aCell;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvMapUv = vec2((uv.x + aCell) * 0.25, uv.y);');
  };
  const L = new THREE.InstancedMesh(lg, lm, nLeaf); L.castShadow = true; L.receiveShadow = true;
  const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), e = new THREE.Euler(), dc = new THREE.Color(0.66, 0.6, 0.5);
  for (let i = 0; i < nLeaf; i++) {
    // a leaf that lands in a keep-out box is drawn again (never flattened onto the box face)
    let pos;
    for (let k = 0; k < 8; k++) {
      const tpn = tips[Math.floor(r() * tips.length)], rr = spread * Math.cbrt(r());
      pos = tpn.clone().add(V3((r() - 0.5) * 2, (r() - 0.3) * 1.4, (r() - 0.5) * 2).normalize().multiplyScalar(rr));
      if (!clip || clip(pos.clone()) === 0) break;
      if (k === 7) pos.set(0, -50, 0);
    }
    // loosely up/out but every way tilted, so a crown seen from below or the side is never all leaf edges
    e.set(-0.8 + (r() - 0.5) * 2.4, r() * 6.283, (r() - 0.5) * 1.6); qq.setFromEuler(e);
    const s = 0.7 + 0.6 * r(); m4.compose(pos, qq, V3(s, s, s)); L.setMatrixAt(i, m4);
    cell[i] = Math.floor(r() * r() * 4);
    L.setColorAt(i, new THREE.Color(1, 1, 1).lerp(dc, dust * (0.5 + r())).multiplyScalar(0.8 + 0.4 * r()));
  }
  lg.setAttribute('aCell', new THREE.InstancedBufferAttribute(cell, 1));
  G.add(L);
  // root plate: the slab of earth that came up with the roots, pavers still on its top face
  const pg = new THREE.CylinderGeometry(plateR, plateR * 0.75, 0.75, 40, 6, false), pp = pg.attributes.position, v = V3();
  for (let i = 0; i < pp.count; i++) {
    v.fromBufferAttribute(pp, i); const a = Math.atan2(v.z, v.x), rr = Math.hypot(v.x, v.z);
    const k = 1 + 0.18 * nz(a * 3, 4) + 0.06 * nz(a * 11, v.y * 6);
    const sag = v.y < 0 ? 0.25 * (1 - rr / plateR) + 0.12 * nz(v.x * 4, v.z * 4) : 0;
    v.x *= k; v.z *= k; v.y = v.y - 0.375 - sag + (v.y > 0.3 ? 0.04 * nz(v.x * 3, v.z * 3) : 0);
    pp.setXYZ(i, v.x, v.y, v.z);
  }
  pg.computeVertexNormals();
  const soilCol = []; for (let i = 0; i < pp.count; i++) { const n = 0.75 + 0.25 * nz(pp.getX(i) * 7 + 3, pp.getY(i) * 7 + pp.getZ(i) * 5); soilCol.push(0.34 * n, 0.24 * n, 0.17 * n); }
  pg.setAttribute('color', new THREE.Float32BufferAttribute(soilCol, 3));
  const plate = new THREE.Mesh(pg, M.std({ vertexColors: true, roughness: 1, map: KP.plaster().map })); plate.castShadow = plate.receiveShadow = true; G.add(plate);
  // pavers riding on the plate, some cracked off at angles
  const pv = [];
  for (let gx = -3; gx <= 3; gx++) for (let gz = -3; gz <= 3; gz++) {
    const x = gx * 0.3 + (r() - 0.5) * 0.03, z = gz * 0.3 + (r() - 0.5) * 0.03; if (Math.hypot(x, z) > plateR * 0.95 || Math.hypot(x, z) < r0 * 1.6 || r() < 0.15) continue;
    const b = new THREE.BoxGeometry(0.29, 0.06, 0.29); b.rotateX((r() - 0.5) * 0.25); b.rotateZ((r() - 0.5) * 0.25); b.translate(x, 0.03 + r() * 0.03, z); pv.push(b);
  }
  if (pv.length) { const pm = new THREE.Mesh(merge(pv), M.pavers); pm.castShadow = pm.receiveShadow = true; G.add(pm); }
  // roots: thick ones out of the plate's rim (snapped short), fine ones hanging from the underside
  const rts = [];
  for (let k = 0; k < 22; k++) {
    const a = r() * 6.283, o = V3(Math.cos(a) * plateR * 0.85, -0.25 - r() * 0.35, Math.sin(a) * plateR * 0.85), dd = V3(Math.cos(a), -0.4 - r() * 0.5, Math.sin(a)).normalize();
    const pts = [o.clone().multiplyScalar(0.8)]; let q = o.clone();
    for (let i = 1; i <= 5; i++) { dd.add(V3((r() - 0.5) * 0.5, -0.1, (r() - 0.5) * 0.5)).normalize(); q = q.clone().addScaledVector(dd, (0.25 + r() * 0.6) / 5); pts.push(q); }
    rts.push(taperTube(pts, 0.03 + r() * 0.04, 0.012, 10, 6).g);
  }
  for (let k = 0; k < 140; k++) {
    const a = r() * 6.283, rr = Math.sqrt(r()) * plateR * 0.8, o = V3(Math.cos(a) * rr, -0.75 - 0.2 * (1 - rr / plateR), Math.sin(a) * rr);
    const pts = [o.clone().add(V3(0, 0.15, 0))]; let q = o.clone(); const dd = V3((r() - 0.5) * 0.6, -1, (r() - 0.5) * 0.6).normalize();
    for (let i = 1; i <= 5; i++) { dd.add(V3((r() - 0.5) * 0.7, -0.2, (r() - 0.5) * 0.7)).normalize(); q = q.clone().addScaledVector(dd, (0.15 + r() * 0.5) / 5); pts.push(q); }
    rts.push(taperTube(pts, 0.006 + r() * 0.014, 0.002, 8, 4).g);
  }
  const RM = new THREE.Mesh(merge(rts), M.std({ map: KP.bark().map, color: 0x5a4434, roughness: 0.9 })); RM.castShadow = true; G.add(RM);
  // clods of earth stuck among the roots
  const cl = [];
  for (let k = 0; k < 40; k++) { const g2 = chunkGeo(400 + k, 0.12, 0.09, 0.1), a = r() * 6.283, rr = Math.sqrt(r()) * plateR; g2.translate(Math.cos(a) * rr, -0.8 - r() * 0.3, Math.sin(a) * rr); cl.push(tint(g2, [0.3, 0.21, 0.15])); }
  G.add(Object.assign(new THREE.Mesh(merge(cl), M.std({ vertexColors: true, roughness: 1 })), { castShadow: true }));
  return { group: G, plateR };
}

// ---------- sky dome: dark dusty sky with a low sun glowing through ----------
export function makeSky({ sun, occ = false } = {}) {
  const u = { uSun: { value: sun.clone() }, uOcc: { value: occ ? 1 : 0 }, uT: { value: 0 } };
  const m = new THREE.ShaderMaterial({
    uniforms: u, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: /* glsl */ `varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix * modelViewMatrix * vec4(position,1.0); gl_Position = p.xyww; }`,
    fragmentShader: /* glsl */ `
      varying vec3 vD; uniform vec3 uSun; uniform float uOcc, uT;
      float h(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7))) * 43758.5453); }
      float n(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
        return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),
                   mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
      float fbm(vec3 p){ float a=0.0, w=0.5; for(int i=0;i<6;i++){ a+=w*n(p); p*=2.03; w*=0.5; } return a; }
      void main(){
        vec3 d = normalize(vD); float cs = max(dot(d, uSun), 0.0), el = d.y;
        // dust billows: big slow fbm, darker where thick
        float cl = fbm(d * 3.0 + vec3(uT * 0.01, 0.0, uT * 0.004));
        float thick = smoothstep(0.35, 0.75, cl);
        vec3 zen = vec3(0.045, 0.042, 0.04), hor = vec3(0.30, 0.22, 0.14);
        vec3 col = mix(hor, zen, smoothstep(-0.02, 0.45, el));
        // glow around the sun, filtered by dust (warm, broad) and a tight core
        float glow = pow(cs, 6.0) * 1.6 + pow(cs, 40.0) * 3.0 + pow(cs, 600.0) * 30.0;
        col += vec3(1.0, 0.62, 0.30) * glow * (1.0 - 0.75 * thick);
        col *= 1.0 - 0.45 * thick * smoothstep(0.0, 0.3, el);
        // lit edges of the billows near the sun
        col += vec3(1.0, 0.6, 0.3) * pow(cs, 8.0) * smoothstep(0.45, 0.6, cl) * (1.0 - smoothstep(0.6, 0.8, cl)) * 1.5;
        if (uOcc > 0.5) { col = vec3(1.0, 0.7, 0.4) * (pow(cs, 10.0) * 1.2 + pow(cs, 150.0) * 6.0) * (1.0 - 0.6 * thick); }
        gl_FragColor = vec4(col, 1.0);
      }`,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), m); mesh.frustumCulled = false; mesh.renderOrder = -10;
  return { mesh, u };
}

// ---------- backlit dust billows (instanced camera-facing quads) ----------
export function makeBillows({ list, sun, sunCol = [1, 0.7, 0.42], amb = [0.12, 0.11, 0.1], fogD = 0.03 }) {
  const N = list.length, g = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1));
  const aP = new Float32Array(N * 4), aS = new Float32Array(N * 4);
  list.forEach((b, i) => { aP.set([b.x, b.y, b.z, b.s], i * 4); aS.set([b.a, b.rot || 0, b.ph || 0, b.dark || 0], i * 4); });
  g.setAttribute('aP', new THREE.InstancedBufferAttribute(aP, 4)); g.setAttribute('aS', new THREE.InstancedBufferAttribute(aS, 4)); g.instanceCount = N;
  const u = { tP: { value: puffTex() }, uSun: { value: sun.clone() }, uSunC: { value: new THREE.Vector3(...sunCol) }, uAmb: { value: new THREE.Vector3(...amb) }, uT: { value: 0 }, uFog: { value: fogD }, uK: { value: 1 } };
  const m = new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false,
    vertexShader: /* glsl */ `
      attribute vec4 aP, aS; uniform float uT; varying vec2 vUv; varying float vA, vPh, vZ, vDk; varying vec3 vW;
      void main(){
        vec3 c = aP.xyz + vec3(0.25 * sin(uT * 0.3 + aS.z * 6.0), 0.12 * uT, 0.2 * cos(uT * 0.23 + aS.z * 5.0));
        float s = aP.w * (1.0 + 0.05 * uT);
        vec4 mv = viewMatrix * vec4(c, 1.0);
        float a = aS.y + uT * 0.05 * (aS.z - 0.5); mat2 R = mat2(cos(a), sin(a), -sin(a), cos(a));
        mv.xy += R * position.xy * s;
        vUv = uv; vA = aS.x; vPh = aS.z; vZ = -mv.z; vW = c; vDk = aS.w;
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */ `
      uniform sampler2D tP; uniform vec3 uSun, uSunC, uAmb; uniform float uFog, uK; varying vec2 vUv; varying float vA, vPh, vZ, vDk; varying vec3 vW;
      void main(){
        float a = texture2D(tP, vUv).a * vA * uK;
        if (a < 0.003) discard;
        vec3 v = normalize(vW - cameraPosition);
        float cs = dot(v, uSun), g = 0.65;
        float hg = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * cs, 1.5) / 12.566;
        vec3 col = uAmb * (1.0 - 0.5 * vDk) + uSunC * hg * 3.2 * (1.0 - 0.6 * vDk) * (0.5 + 0.5 * (1.0 - a));
        float f = 1.0 - exp(-uFog * vZ);
        gl_FragColor = vec4(col, a * (1.0 - 0.4 * f));
      }`,
  });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 5;
  return { mesh, u };
}

// ---------- screen-space god rays ----------
// occlusion: the scene in black over the bright sun disc at 1/3 res, then a radial blur toward the sun's screen point,
// added over the frame. call render(r, scene, cam, target, hide) from the scene's draw().
export function makeRays(W, H, { sun, samples = 72, k = 0.9, col = [1, 0.66, 0.36] } = {}) {
  const w = Math.round(W / 3), h = Math.round(H / 3);
  const rtO = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType }), rtR = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType });
  const black = new THREE.MeshBasicMaterial({ color: 0x000000 });
  const occSky = makeSky({ sun, occ: true });
  const blur = new THREE.ShaderMaterial({
    uniforms: { tIn: { value: null }, uC: { value: new THREE.Vector2() }, uDec: { value: 0.975 }, uDen: { value: 0.9 } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D tIn; uniform vec2 uC; uniform float uDec, uDen; varying vec2 vUv;
      void main(){ vec2 d = (vUv - uC) * uDen / ${samples}.0; vec2 p = vUv; float il = 1.0; vec3 s = vec3(0.0);
        for (int i = 0; i < ${samples}; i++) { p -= d; s += texture2D(tIn, clamp(p, 0.0, 1.0)).rgb * il; il *= uDec; }
        gl_FragColor = vec4(s / ${samples}.0, 1.0); }`,
    depthTest: false, depthWrite: false,
  });
  const add = new THREE.ShaderMaterial({
    uniforms: { tIn: { value: rtR.texture }, uK: { value: k }, uCol: { value: new THREE.Vector3(...col) } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: 'uniform sampler2D tIn; uniform float uK; uniform vec3 uCol; varying vec2 vUv; void main(){ gl_FragColor = vec4(texture2D(tIn, vUv).rgb * uCol * uK, 1.0); }',
    blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true,
  });
  const qs = new THREE.Scene(), qb = fsQuad(blur), qa = new THREE.Scene(), qad = fsQuad(add), qc = new THREE.Camera();
  qs.add(qb); qa.add(qad);
  const sp = V3();
  return {
    blur, add, occSky,
    render(r, scene, cam, sky, hide = []) {
      const tgt = r.getRenderTarget(), au = r.shadowMap.autoUpdate, cc = new THREE.Color(), ca = r.getClearAlpha(); r.getClearColor(cc);
      // the sun's screen position (rays fade as it leaves the frame)
      sp.copy(cam.position).addScaledVector(sun, 500).project(cam);
      blur.uniforms.uC.value.set(sp.x * 0.5 + 0.5, sp.y * 0.5 + 0.5);
      const fog = scene.fog, vis = hide.map((o) => o.visible);
      scene.fog = null; scene.overrideMaterial = black; sky.visible = false; hide.forEach((o) => { o.visible = false; });
      scene.add(occSky.mesh); r.shadowMap.autoUpdate = false;
      r.setRenderTarget(rtO); r.setClearColor(0x000000, 1); r.clear(); r.render(scene, cam);
      scene.remove(occSky.mesh); scene.overrideMaterial = null; scene.fog = fog; sky.visible = true; hide.forEach((o, i) => { o.visible = vis[i]; });
      blur.uniforms.tIn.value = rtO.texture; r.setRenderTarget(rtR); r.render(qs, qc);
      r.setRenderTarget(tgt); r.setClearColor(cc, ca); r.shadowMap.autoUpdate = au; r.shadowMap.needsUpdate = true;
      r.render(scene, cam);
      const ac = r.autoClear; r.autoClear = false; r.render(qa, qc); r.autoClear = ac;
    },
    dispose() { rtO.dispose(); rtR.dispose(); },
  };
}
