// Canvas textures for the new district (khuPho.js): wall plaster, brick, breeze blocks, wood slats, louvres, roof tiles,
// pavers, asphalt, lawn, granite, tower facades, shop signs, striped awnings, shop interiors and the leaf/flower atlas.
// All drawn once at build time, no image files. Normal maps come from height canvases.
import * as THREE from 'three';
import { rng } from './kit.js';

const cache = new Map();
const once = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
// metres-per-tile textures: the geometry carries UVs in metres, so repeat = 1 / tile size
const T = (c, tile = 1, srgb = true) => {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16;
  if (Array.isArray(tile)) t.repeat.set(1 / tile[0], 1 / tile[1]); else t.repeat.set(1 / tile, 1 / tile);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
};
const A = (c, srgb = true) => { const t = new THREE.CanvasTexture(c); t.anisotropy = 16; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };

// normal map from a grey height canvas (white = high)
function normalOf(hc, k = 2, tile = 1) {
  const w = hc.width, h = hc.height, src = hc.getContext('2d').getImageData(0, 0, w, h).data;
  const [c, x] = cv(w, h), out = x.createImageData(w, h), d = out.data;
  const H = (i, j) => src[(((j + h) % h) * w + ((i + w) % w)) * 4] / 255;
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const dx = (H(i + 1, j) - H(i - 1, j)) * k, dy = (H(i, j + 1) - H(i, j - 1)) * k;
    const l = Math.hypot(dx, dy, 1), o = (j * w + i) * 4;
    d[o] = (0.5 - 0.5 * dx / l) * 255; d[o + 1] = (0.5 + 0.5 * dy / l) * 255; d[o + 2] = (0.5 + 0.5 / l) * 255; d[o + 3] = 255;
  }
  x.putImageData(out, 0, 0);
  return T(c, tile, false);
}
const speck = (x, r, w, h, n, a, lo = 0, hi = 255, s0 = 1, s1 = 3) => {
  for (let i = 0; i < n; i++) {
    const v = Math.floor(lo + r() * (hi - lo)); x.fillStyle = `rgba(${v},${v},${v},${a * (0.3 + 0.7 * r())})`;
    const s = s0 + r() * (s1 - s0); x.fillRect(r() * w, r() * h, s, s);
  }
};
const blot = (x, r, w, h, n, col, r0, r1) => {
  for (let i = 0; i < n; i++) {
    const cx = r() * w, cy = r() * h, R = r0 + r() * (r1 - r0);
    for (const [ox, oy] of [[0, 0], [w, 0], [-w, 0], [0, h], [0, -h]]) {
      const g = x.createRadialGradient(cx + ox, cy + oy, 0, cx + ox, cy + oy, R);
      g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(cx + ox - R, cy + oy - R, 2 * R, 2 * R);
    }
  }
};

// ---------- walls ----------
// painted render, near-white so the vertex colour sets the paint; soft mottling, fine grain, faint trowel strokes. 4 m tile.
export const plaster = () => once('plaster', () => {
  const S = 1024, r = rng(3), [c, x] = cv(S, S);
  x.fillStyle = '#e9e9e9'; x.fillRect(0, 0, S, S);
  blot(x, r, S, S, 90, 'rgba(255,255,255,0.10)', 40, 160);
  blot(x, r, S, S, 70, 'rgba(120,115,105,0.07)', 30, 140);
  for (let i = 0; i < 260; i++) {   // trowel arcs
    x.strokeStyle = `rgba(${r() < 0.5 ? '255,255,255' : '90,88,84'},0.035)`; x.lineWidth = 6 + r() * 14;
    const cx = r() * S, cy = r() * S, R = 30 + r() * 70; x.beginPath(); x.arc(cx, cy, R, r() * 6, r() * 6 + 1.2); x.stroke();
  }
  speck(x, r, S, S, 26000, 0.10, 60, 255, 1, 2.2);
  // faint rain streaks from above
  for (let i = 0; i < 70; i++) {
    const sx = r() * S, L = 60 + r() * 260, g = x.createLinearGradient(0, 0, 0, L);
    g.addColorStop(0, 'rgba(70,66,60,0.08)'); g.addColorStop(1, 'rgba(70,66,60,0)');
    x.fillStyle = g; x.save(); x.translate(sx, r() * S); x.fillRect(0, 0, 2 + r() * 8, L); x.restore();
  }
  const [hc, hx] = cv(512, 512); hx.drawImage(c, 0, 0, 512, 512); speck(hx, r, 512, 512, 9000, 0.25, 0, 255, 1, 2);
  return { map: T(c, 4), nrm: normalOf(hc, 1.2, 4) };
});

// exposed red brick, running bond, 1 m tile (8 courses × 4 bricks)
export const brick = () => once('brick', () => {
  const S = 1024, r = rng(5), [c, x] = cv(S, S), [hc, hx] = cv(S, S);
  x.fillStyle = '#8f8a80'; x.fillRect(0, 0, S, S); hx.fillStyle = '#202020'; hx.fillRect(0, 0, S, S);
  const rows = 14, bw = S / 4, bh = S / rows;
  for (let j = 0; j < rows; j++) for (let i = -1; i < 5; i++) {
    const ox = (j % 2) * bw / 2, X = i * bw + ox + 5, Y = j * bh + 4, w = bw - 10, h = bh - 8;
    const l = 30 + r() * 16, hue = 10 + r() * 12, s = 45 + r() * 20;
    x.fillStyle = `hsl(${hue},${s}%,${l}%)`; x.fillRect(X, Y, w, h);
    const g = x.createLinearGradient(X, Y, X, Y + h); g.addColorStop(0, 'rgba(255,230,210,0.12)'); g.addColorStop(1, 'rgba(0,0,0,0.15)');
    x.fillStyle = g; x.fillRect(X, Y, w, h);
    for (let k = 0; k < 40; k++) { x.fillStyle = `rgba(${r() < 0.5 ? '40,20,10' : '230,190,160'},${0.15 * r()})`; x.fillRect(X + r() * w, Y + r() * h, 2 + r() * 6, 2 + r() * 4); }
    hx.fillStyle = `rgb(${200 + r() * 40},${200},${200})`; hx.fillRect(X + 2, Y + 2, w - 4, h - 4);
  }
  speck(x, r, S, S, 9000, 0.12, 0, 255, 1, 2);
  return { map: T(c, 1), nrm: normalOf(hc, 3.5, 1) };
});

// gạch bông gió: cement breeze blocks, 25 cm square, a quatrefoil cut-out with the dark void behind. 1 m tile.
export const breeze = () => once('breeze', () => {
  const S = 1024, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(9), n = 4, b = S / n;
  x.fillStyle = '#efece4'; x.fillRect(0, 0, S, S); hx.fillStyle = '#ffffff'; hx.fillRect(0, 0, S, S);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const X = i * b, Y = j * b, m = b * 0.1;
    x.strokeStyle = 'rgba(80,76,70,0.5)'; x.lineWidth = 6; x.strokeRect(X + 3, Y + 3, b - 6, b - 6);
    const hole = (ctx, col) => {
      ctx.fillStyle = col; ctx.beginPath();
      for (const [qx, qy] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) { ctx.moveTo(X + b / 2 + qx * b * 0.2 + b * 0.17, Y + b / 2 + qy * b * 0.2); ctx.arc(X + b / 2 + qx * b * 0.2, Y + b / 2 + qy * b * 0.2, b * 0.17, 0, 7); }
      ctx.fill();
      for (const [qx, qy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { ctx.beginPath(); ctx.moveTo(X + b / 2 + qx * (b / 2 - m), Y + b / 2 + qy * (b / 2 - m)); ctx.lineTo(X + b / 2 + qx * (b / 2 - m), Y + b / 2 + qy * b * 0.12); ctx.lineTo(X + b / 2 + qx * b * 0.12, Y + b / 2 + qy * (b / 2 - m)); ctx.fill(); }
    };
    hole(x, '#15130f'); hole(hx, '#000000');
  }
  speck(x, r, S, S, 12000, 0.1, 60, 255, 1, 2);
  return { map: T(c, 1), nrm: normalOf(hc, 2.5, 1) };
});

// vertical timber slats (lam gỗ) with dark gaps, 1 m tile
export const slats = () => once('slats', () => {
  const S = 1024, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(13), n = 10, w = S / n;
  x.fillStyle = '#1a120c'; x.fillRect(0, 0, S, S); hx.fillStyle = '#000'; hx.fillRect(0, 0, S, S);
  for (let i = 0; i < n; i++) {
    const X = i * w + w * 0.18, ww = w * 0.64, l = 38 + r() * 12;
    x.fillStyle = `hsl(${24 + r() * 8},${45 + r() * 15}%,${l}%)`; x.fillRect(X, 0, ww, S);
    for (let k = 0; k < 90; k++) { x.strokeStyle = `rgba(${r() < 0.5 ? '60,35,20' : '210,170,120'},${0.12 + 0.12 * r()})`; x.lineWidth = 1 + r() * 2; const px = X + r() * ww; x.beginPath(); x.moveTo(px, 0); x.bezierCurveTo(px + 6 * (r() - 0.5), S / 3, px + 6 * (r() - 0.5), S * 0.66, px + 4 * (r() - 0.5), S); x.stroke(); }
    const g = x.createLinearGradient(X, 0, X + ww, 0); g.addColorStop(0, 'rgba(255,240,220,0.18)'); g.addColorStop(0.5, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.25)');
    x.fillStyle = g; x.fillRect(X, 0, ww, S);
    const gh = hx.createLinearGradient(X, 0, X + ww, 0); gh.addColorStop(0, '#888'); gh.addColorStop(0.5, '#fff'); gh.addColorStop(1, '#888'); hx.fillStyle = gh; hx.fillRect(X, 0, ww, S);
  }
  return { map: T(c, 1), nrm: normalOf(hc, 4, 1) };
});

// louvres (shutters, AC grilles, roll-up doors): horizontal blades, near-white for tinting. 0.5 m tile
export const louvre = () => once('louvre', () => {
  const S = 512, [c, x] = cv(S, S), [hc, hx] = cv(S, S), n = 8, h = S / n;
  x.fillStyle = '#4a4a4a'; x.fillRect(0, 0, S, S);
  for (let j = 0; j < n; j++) {
    const g = x.createLinearGradient(0, j * h, 0, j * h + h); g.addColorStop(0, '#ffffff'); g.addColorStop(0.65, '#d6d6d6'); g.addColorStop(0.9, '#8a8a8a'); g.addColorStop(1, '#3a3a3a');
    x.fillStyle = g; x.fillRect(0, j * h, S, h);
    const gh = hx.createLinearGradient(0, j * h, 0, j * h + h); gh.addColorStop(0, '#fff'); gh.addColorStop(1, '#000'); hx.fillStyle = gh; hx.fillRect(0, j * h, S, h);
  }
  return { map: T(c, 0.5), nrm: normalOf(hc, 2, 0.5) };
});

// terracotta roof tiles (ngói), rows of curved tiles, 1 m tile
export const rooftile = () => once('rooftile', () => {
  const S = 1024, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(17), cols = 5, rows = 6, w = S / cols, h = S / rows;
  x.fillStyle = '#5a2a18'; x.fillRect(0, 0, S, S); hx.fillStyle = '#000'; hx.fillRect(0, 0, S, S);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const X = i * w, Y = j * h, l = 34 + r() * 14, hue = 12 + r() * 10;
    const g = x.createLinearGradient(X, 0, X + w, 0);
    g.addColorStop(0, `hsl(${hue},55%,${l * 0.6}%)`); g.addColorStop(0.45, `hsl(${hue},58%,${l * 1.15}%)`); g.addColorStop(1, `hsl(${hue},55%,${l * 0.55}%)`);
    x.fillStyle = g; x.beginPath(); x.roundRect(X + 3, Y, w - 6, h + 8, 18); x.fill();
    const gs = x.createLinearGradient(0, Y + h - 20, 0, Y + h + 6); gs.addColorStop(0, 'rgba(0,0,0,0)'); gs.addColorStop(1, 'rgba(0,0,0,0.45)'); x.fillStyle = gs; x.fillRect(X, Y + h - 20, w, 26);
    for (let k = 0; k < 30; k++) { x.fillStyle = `rgba(${r() < 0.6 ? '30,20,15' : '200,140,100'},${0.2 * r()})`; x.fillRect(X + r() * w, Y + r() * h, 3 + r() * 10, 2 + r() * 8); }
    const gh = hx.createLinearGradient(X, 0, X + w, 0); gh.addColorStop(0, '#333'); gh.addColorStop(0.5, '#fff'); gh.addColorStop(1, '#333');
    hx.fillStyle = gh; hx.fillRect(X + 3, Y, w - 6, h);
  }
  blot(x, r, S, S, 30, 'rgba(40,50,30,0.12)', 30, 120);   // lichen
  return { map: T(c, 1), nrm: normalOf(hc, 3, 1) };
});

// flat concrete roof seen from the air, years in the sun and rain: grey-beige slabs with cast joints, dark ponding rings
// where water stood, black mould along the joints, pale patches of fresh screed and bitumen-filled cracks. 8 m tile.
export const roofConcrete = () => once('roofConcrete', () => {
  const S = 1024, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(91);
  x.fillStyle = '#9a958b'; x.fillRect(0, 0, S, S); hx.fillStyle = '#808080'; hx.fillRect(0, 0, S, S);
  blot(x, r, S, S, 40, 'rgba(120,112,100,0.35)', 60, 220);   // uneven cure
  blot(x, r, S, S, 25, 'rgba(170,165,152,0.35)', 40, 160);
  speck(x, r, S, S, 9000, 0.25, 40, 200, 1, 3);
  // slab joints every 2 m with mould creeping out of them
  for (let k = 0; k < 4; k++) {
    const p = k * S / 4;
    for (const v of [0, 1]) {
      x.fillStyle = 'rgba(40,38,34,0.55)'; v ? x.fillRect(p - 2, 0, 4, S) : x.fillRect(0, p - 2, S, 4);
      hx.fillStyle = '#303030'; v ? hx.fillRect(p - 2, 0, 4, S) : hx.fillRect(0, p - 2, S, 4);
      for (let q = 0; q < 26; q++) {
        const a = r() * S, R = 6 + r() * 26, cx = v ? p : a, cy = v ? a : p;
        const g = x.createRadialGradient(cx, cy, 0, cx, cy, R); g.addColorStop(0, 'rgba(30,34,26,0.45)'); g.addColorStop(1, 'rgba(30,34,26,0)');
        x.fillStyle = g; x.fillRect(cx - R, cy - R, 2 * R, 2 * R);
      }
    }
  }
  // ponding rings: dried puddles leave a darker centre and a sharper tide line
  for (let i = 0; i < 9; i++) {
    const cx = r() * S, cy = r() * S, R = 50 + r() * 120, sx = 0.6 + r() * 0.8;
    x.save(); x.translate(cx, cy); x.scale(sx, 1);
    const g = x.createRadialGradient(0, 0, 0, 0, 0, R); g.addColorStop(0, 'rgba(70,66,58,0.22)'); g.addColorStop(0.8, 'rgba(70,66,58,0.12)'); g.addColorStop(0.93, 'rgba(50,46,40,0.16)'); g.addColorStop(1, 'rgba(50,46,40,0)');
    x.fillStyle = g; x.beginPath(); x.arc(0, 0, R, 0, 6.283); x.fill(); x.restore();
  }
  // pale patches of newer screed
  for (let i = 0; i < 6; i++) { x.fillStyle = `rgba(200,196,186,${0.25 + r() * 0.2})`; x.fillRect(r() * S, r() * S, 40 + r() * 140, 30 + r() * 110); }
  // bitumen-sealed cracks
  x.lineCap = 'round';
  for (let i = 0; i < 16; i++) {
    let px = r() * S, py = r() * S, a = r() * 6.283; x.strokeStyle = `rgba(22,20,18,${0.5 + r() * 0.4})`; x.lineWidth = 1.5 + r() * 3;
    hx.strokeStyle = '#202020'; hx.lineWidth = 3;
    x.beginPath(); x.moveTo(px, py); hx.beginPath(); hx.moveTo(px, py);
    for (let k = 0; k < 10; k++) { a += (r() - 0.5) * 1.1; px += Math.cos(a) * 18; py += Math.sin(a) * 18; x.lineTo(px, py); hx.lineTo(px, py); }
    x.stroke(); hx.stroke();
  }
  // rust drips from old tank stands
  blot(x, r, S, S, 10, 'rgba(120,60,25,0.22)', 10, 40);
  return { map: T(c, 8), nrm: normalOf(hc, 3, 8) };
});

// corrugated metal sheet (tôn): ribs every 0.25 m across a 2 m tile, near-white so the vertex colour sets the paint,
// with faded sun-bleached bands, rust at the laps and dirt runs down the fall
export const tonSheet = () => once('tonSheet', () => {
  const S = 512, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(63), n = 8, p = S / n;
  for (let i = 0; i < n; i++) {
    const g = x.createLinearGradient(i * p, 0, (i + 1) * p, 0);
    g.addColorStop(0, '#9a9a9a'); g.addColorStop(0.3, '#f4f4f4'); g.addColorStop(0.55, '#d8d8d8'); g.addColorStop(1, '#8a8a8a');
    x.fillStyle = g; x.fillRect(i * p, 0, p, S);
    const gh = hx.createLinearGradient(i * p, 0, (i + 1) * p, 0); gh.addColorStop(0, '#000'); gh.addColorStop(0.4, '#fff'); gh.addColorStop(1, '#000');
    hx.fillStyle = gh; hx.fillRect(i * p, 0, p, S);
  }
  for (let i = 0; i < 40; i++) { x.fillStyle = `rgba(${r() < 0.5 ? '110,60,30' : '40,36,30'},${0.08 + r() * 0.18})`; x.fillRect(r() * S, r() * S, 2 + r() * 8, 20 + r() * 160); }
  x.fillStyle = 'rgba(120,64,28,0.35)'; x.fillRect(0, 0, S, 6); x.fillRect(0, S / 2 - 3, S, 6);
  blot(x, r, S, S, 8, 'rgba(255,255,255,0.18)', 40, 120);
  return { map: T(c, 2), nrm: normalOf(hc, 2.5, 2) };
});

// ---------- ground ----------
// pavement: modern rectangular pavers in grey and warm sand, herringbone bands. 2 m tile
export const pavers = () => once('pavers', () => {
  const S = 1024, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(21), PX = S / 2;   // 512 px per metre
  x.fillStyle = '#6a6660'; x.fillRect(0, 0, S, S); hx.fillStyle = '#000'; hx.fillRect(0, 0, S, S);
  const bw = 0.3 * PX, bh = 0.15 * PX;
  const cols = [[188, 182, 172], [168, 162, 154], [196, 176, 150], [150, 146, 140], [178, 160, 140]];
  for (let j = 0; j < S / bh + 1; j++) for (let i = -1; i < S / bw + 1; i++) {
    const X = i * bw + (j % 2) * bw / 2, Y = j * bh, cc = cols[Math.floor(r() * (r() < 0.75 ? 2 : cols.length))], k = 0.9 + r() * 0.15;
    x.fillStyle = `rgb(${cc[0] * k},${cc[1] * k},${cc[2] * k})`; x.fillRect(X + 3, Y + 3, bw - 6, bh - 6);
    for (let q = 0; q < 26; q++) { const v = Math.floor(r() * 255); x.fillStyle = `rgba(${v},${v},${v},${0.18 * r()})`; x.fillRect(X + 3 + r() * (bw - 8), Y + 3 + r() * (bh - 8), 2, 2); }
    hx.fillStyle = '#e0e0e0'; hx.fillRect(X + 4, Y + 4, bw - 8, bh - 8);
  }
  blot(x, r, S, S, 25, 'rgba(40,36,30,0.12)', 30, 130);
  return { map: T(c, 2), nrm: normalOf(hc, 2.5, 2) };
});

// asphalt: dark, fine aggregate, tyre-polished lanes, sealed cracks. 8 m tile
export const asphalt = () => once('asphalt', () => {
  const S = 1024, [c, x] = cv(S, S), [hc, hx] = cv(S, S), r = rng(25);
  x.fillStyle = '#3a3a39'; x.fillRect(0, 0, S, S);
  blot(x, r, S, S, 160, 'rgba(78,76,72,0.25)', 20, 120);
  blot(x, r, S, S, 90, 'rgba(18,18,18,0.3)', 15, 80);
  speck(x, r, S, S, 90000, 0.22, 30, 110, 1, 2);
  speck(x, r, S, S, 4000, 0.12, 120, 190, 1, 1.6);
  for (let i = 0; i < 18; i++) {   // sealed cracks
    x.strokeStyle = 'rgba(12,12,12,0.55)'; x.lineWidth = 3 + r() * 3; x.beginPath();
    let px = r() * S, py = r() * S, a = r() * 6.3; x.moveTo(px, py);
    for (let k = 0; k < 30; k++) { a += (r() - 0.5) * 0.8; px += Math.cos(a) * 8; py += Math.sin(a) * 8; x.lineTo(px, py); } x.stroke();
  }
  hx.fillStyle = '#808080'; hx.fillRect(0, 0, S, S); speck(hx, r, S, S, 60000, 0.4, 0, 255, 1, 3);
  hx.filter = 'blur(1.5px)'; hx.drawImage(hc, 0, 0); hx.filter = 'none';
  return { map: T(c, 8), nrm: normalOf(hc, 1.5, 8) };
});

// lawn: short tropical grass with clover patches. 3 m tile
export const lawn = () => once('lawn', () => {
  const S = 1024, [c, x] = cv(S, S), r = rng(29);
  x.fillStyle = '#4a7a2a'; x.fillRect(0, 0, S, S);
  blot(x, r, S, S, 70, 'rgba(120,150,50,0.22)', 30, 140);
  blot(x, r, S, S, 70, 'rgba(25,60,20,0.25)', 30, 120);
  for (let i = 0; i < 60000; i++) {
    const px = r() * S, py = r() * S, L = 4 + r() * 9, a = -1.57 + (r() - 0.5) * 1.2, l = 22 + r() * 30;
    x.strokeStyle = `hsl(${78 + r() * 30},${45 + r() * 25}%,${l}%)`; x.lineWidth = 1 + r() * 1.2;
    x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * L, py + Math.sin(a) * L); x.stroke();
  }
  return { map: T(c, 3) };
});

// granite / concrete kerbs and cladding, grey speckle. 1 m tile
export const granite = () => once('granite', () => {
  const S = 512, [c, x] = cv(S, S), r = rng(33);
  x.fillStyle = '#b4b2ae'; x.fillRect(0, 0, S, S);
  speck(x, r, S, S, 30000, 0.35, 30, 255, 1, 3);
  blot(x, r, S, S, 20, 'rgba(60,58,55,0.1)', 20, 80);
  return { map: T(c, 1) };
});

// ---------- tower and far-house facades ----------
// residential tower: 8 floors × 16 bays on a 24 m tile, near-white walls for tinting; glass bands, balcony slabs,
// curtains and AC units vary per window
export const towerFace = (kind = 0) => once('tower' + kind, () => {
  const S = 1024, [c, x] = cv(S, S), r = rng(41 + kind), F = 8, B = 16, fh = S / F, bw = S / B;
  x.fillStyle = '#ecebe7'; x.fillRect(0, 0, S, S);
  for (let f = 0; f < F; f++) for (let b = 0; b < B; b++) {
    const X = b * bw, Y = f * fh;
    if (kind === 1) {   // office: full-height glass with thin spandrels
      const g = x.createLinearGradient(X, Y, X + bw, Y + fh);
      const l = 30 + r() * 14; g.addColorStop(0, `hsl(205,30%,${l + 18}%)`); g.addColorStop(1, `hsl(210,35%,${l}%)`);
      x.fillStyle = g; x.fillRect(X + 2, Y + fh * 0.12, bw - 4, fh * 0.84);
      if (r() < 0.3) { x.fillStyle = 'rgba(255,255,240,0.25)'; x.fillRect(X + 3, Y + fh * 0.2, bw - 6, fh * 0.5); }
      continue;
    }
    const gy = Y + fh * 0.22, gh = fh * 0.58;
    const g = x.createLinearGradient(X, gy, X, gy + gh); const l = 26 + r() * 16;
    g.addColorStop(0, `hsl(205,25%,${l + 22}%)`); g.addColorStop(1, `hsl(212,30%,${l}%)`);
    x.fillStyle = g; x.fillRect(X + bw * 0.12, gy, bw * 0.76, gh);
    if (r() < 0.45) { x.fillStyle = `hsla(${r() < 0.5 ? 40 : 200},${20 + r() * 30}%,${78 + r() * 15}%,0.85)`; x.fillRect(X + bw * 0.12, gy, bw * 0.76 * (0.3 + 0.5 * r()), gh); }
    x.fillStyle = 'rgba(30,30,30,0.5)'; x.fillRect(X + bw * 0.49, gy, 2, gh);
    x.fillStyle = 'rgba(0,0,0,0.18)'; x.fillRect(X + bw * 0.1, gy, bw * 0.8, 5);   // reveal shadow
    // balcony slab + railing every other bay
    if (b % 2 === 0) { x.fillStyle = '#f8f8f6'; x.fillRect(X, Y + fh * 0.84, bw * 2, fh * 0.06); x.fillStyle = 'rgba(0,0,0,0.25)'; x.fillRect(X, Y + fh * 0.9, bw * 2, fh * 0.03); x.fillStyle = 'rgba(200,215,225,0.55)'; x.fillRect(X, Y + fh * 0.62, bw * 2, fh * 0.22); }
    if (r() < 0.18) { x.fillStyle = '#d8d8d4'; x.fillRect(X + bw * 0.6, Y + fh * 0.66, bw * 0.3, fh * 0.16); x.fillStyle = '#8a8a88'; x.beginPath(); x.arc(X + bw * 0.72, Y + fh * 0.74, fh * 0.05, 0, 7); x.fill(); }
    if (r() < 0.12) { x.fillStyle = `hsl(${r() * 360},50%,60%)`; for (let k = 0; k < 4; k++) x.fillRect(X + bw * (0.15 + 0.17 * k), Y + fh * 0.66, bw * 0.1, fh * 0.12); }
  }
  speck(x, r, S, S, 20000, 0.08, 40, 255, 1, 2);
  return { map: T(c, 24) };
});
// far shophouse rows: 4 floors of 3.3 m on a 13.2 m tall × 12 m wide tile; shop band at the bottom with colourful signs
export const rowFace = () => once('rowFace', () => {
  const S = 1024, [c, x] = cv(S, S), r = rng(47), fh = S / 4, PX = S / 12;
  x.fillStyle = '#efeeea'; x.fillRect(0, 0, S, S);
  let X = 0;
  while (X < S) {
    const w = (4 + r() * 3) * PX, ww = Math.min(w, S - X);
    x.fillStyle = 'rgba(0,0,0,0.12)'; x.fillRect(X, 0, 3, S);
    for (let f = 0; f < 3; f++) {
      const Y = f * fh, n = Math.max(1, Math.round(ww / (1.8 * PX)));
      for (let k = 0; k < n; k++) {
        const wx = X + (k + 0.15) * ww / n, wW = ww / n * 0.7, l = 22 + r() * 18;
        x.fillStyle = `hsl(208,25%,${l}%)`; x.fillRect(wx, Y + fh * 0.25, wW, fh * 0.55);
        if (r() < 0.4) { x.fillStyle = 'rgba(240,235,220,0.8)'; x.fillRect(wx, Y + fh * 0.25, wW * 0.4, fh * 0.55); }
        x.fillStyle = 'rgba(0,0,0,0.3)'; x.fillRect(wx, Y + fh * 0.25, wW, 4);
      }
      if (r() < 0.5) { x.fillStyle = '#e8e8e4'; x.fillRect(X, Y + fh * 0.84, ww, fh * 0.06); x.fillStyle = 'rgba(40,40,40,0.6)'; for (let q = X; q < X + ww; q += 8) x.fillRect(q, Y + fh * 0.64, 2, fh * 0.2); }
    }
    // shop band
    const Y = 3 * fh;
    x.fillStyle = `hsl(${r() * 360},${50 + r() * 30}%,${40 + r() * 15}%)`; x.fillRect(X + 4, Y + fh * 0.08, ww - 8, fh * 0.2);
    x.fillStyle = '#2a2622'; x.fillRect(X + 6, Y + fh * 0.3, ww - 12, fh * 0.7);
    x.fillStyle = `hsla(${r() * 360},40%,60%,0.6)`; x.fillRect(X + 10, Y + fh * 0.55, ww - 20, fh * 0.45);
    X += w;
  }
  // weathering: rain runs from every sill and from the top edge, damp mould at the corners, sun-faded patches
  for (let i = 0; i < 260; i++) {
    const sx = r() * S, sy = Math.floor(r() * 3) * fh + fh * (0.8 + r() * 0.05), L = fh * (0.2 + r() * 0.9), wd = 2 + r() * 7;
    const g = x.createLinearGradient(0, sy, 0, sy + L); g.addColorStop(0, `rgba(60,58,50,${0.12 + r() * 0.2})`); g.addColorStop(1, 'rgba(60,58,50,0)');
    x.fillStyle = g; x.fillRect(sx, sy, wd, L);
  }
  for (let i = 0; i < 120; i++) {
    const sx = r() * S, L = fh * (0.3 + r() * 1.2), wd = 3 + r() * 12;
    const g = x.createLinearGradient(0, 0, 0, L); g.addColorStop(0, `rgba(50,50,44,${0.15 + r() * 0.25})`); g.addColorStop(1, 'rgba(50,50,44,0)');
    x.fillStyle = g; x.fillRect(sx, 0, wd, L);
  }
  blot(x, r, S, S, 30, 'rgba(60,66,50,0.16)', 20, 90);
  blot(x, r, S, S, 16, 'rgba(255,250,240,0.12)', 60, 160);
  return { map: T(c, [12, 13.2]) };
});

// ---------- atlases (UV rects, not metres) ----------
const SHOP = [
  ['CÀ PHÊ MUỐI', 'Rang xay mỗi ngày'], ['TRÀ SỮA', 'Trân châu • Kem cheese'], ['PHỞ BÒ', 'Gia truyền từ 1985'], ['BÁNH MÌ', 'Pa-tê • Chả lụa'],
  ['NHÀ THUỐC', 'Tư vấn miễn phí'], ['ĐIỆN MÁY', 'Quạt • Máy lạnh'], ['THỜI TRANG', 'Hàng mới về'], ['HOA TƯƠI', 'Giao tận nơi'],
  ['NƯỚC MÍA', 'Sầu riêng • Tắc'], ['TẠP HÓA', 'Gạo • Nước đá'], ['NHA KHOA', 'Răng đẹp • Nụ cười tươi'], ['SPA', 'Gội đầu dưỡng sinh'],
  ['CƠM TẤM', 'Sườn bì chả'], ['BÚN CHẢ', 'Hà Nội'], ['KEM TƯƠI', 'Mát lạnh mùa hè'], ['ĐIỆN THOẠI', 'Sửa chữa lấy liền'],
  ['GIÀY DÉP', 'Giảm 30%'], ['MẮT KÍNH', 'Đo mắt miễn phí'], ['HỦ TIẾU', 'Nam Vang'], ['SINH TỐ', 'Trái cây tươi'],
  ['TIỆM BÁNH', 'Bông lan trứng muối'], ['SỮA CHUA', 'Nếp cẩm'], ['VĂN PHÒNG PHẨM', 'Sách • Vở • Bút'], ['NÓN LÁ', 'Quà lưu niệm'],
  ['LẨU NƯỚNG', 'Mở cửa 16:00'], ['BÚN BÒ HUẾ', 'Chuẩn vị cố đô'], ['TIỆM TÓC', 'Cắt • Uốn • Nhuộm'], ['XE MÁY', 'Thay nhớt • Vá xe'],
  ['NƯỚC ĐÁ', 'Giao tận nhà'], ['GẠO NGON', 'ST25 • Tám thơm'], ['CHÈ', 'Chè khúc bạch'], ['BÁNH XÈO', 'Miền Tây'],
  ['CÀ PHÊ', 'Không gian xanh'], ['HẢI SẢN', 'Tươi sống'], ['ĐỒ GỖ', 'Nội thất'], ['QUẠT MÁY', 'Bảo hành 2 năm'],
  ['GỐM SỨ', 'Bát Tràng'], ['TRÁI CÂY', 'Xoài • Vải • Chôm chôm'], ['NƯỚC ÉP', 'Cam • Dưa hấu'], ['MÌ QUẢNG', 'Quảng Nam'],
];
const PAL = [['#c8102e', '#ffffff', '#ffd23f'], ['#0b5394', '#ffffff', '#ffe082'], ['#1b7a4b', '#ffffff', '#ffe082'], ['#ffd23f', '#7a1020', '#7a1020'],
  ['#f4f1ea', '#1b3a5c', '#c8102e'], ['#2b2b2b', '#ffd23f', '#ffffff'], ['#e86a33', '#ffffff', '#fff3c4'], ['#6a2c91', '#ffffff', '#ffd23f'],
  ['#0e8a8a', '#ffffff', '#ffe9a8'], ['#f7c8d0', '#8a1c3a', '#5a1028'], ['#d9eadf', '#1b5e3a', '#2b2b2b'], ['#7a4a2a', '#f6e7c8', '#ffd23f']];
export const SIGN_N = SHOP.length;
// 4 × 10 signs, 4:1 each; returns {tex, rect(i)}
export const signAtlas = () => once('sign', () => {
  const W = 2048, H = 2048, cw = W / 4, ch = H / 10, [c, x] = cv(W, H), r = rng(51);
  x.fillStyle = '#ddd'; x.fillRect(0, 0, W, H);
  SHOP.forEach(([t, s], i) => {
    const X = (i % 4) * cw, Y = Math.floor(i / 4) * ch, [bg, fg, ac] = PAL[(i * 7 + 3) % PAL.length];
    x.save(); x.beginPath(); x.rect(X, Y, cw, ch); x.clip();
    const g = x.createLinearGradient(X, Y, X, Y + ch); g.addColorStop(0, bg); g.addColorStop(1, shade(bg, -0.12)); x.fillStyle = g; x.fillRect(X, Y, cw, ch);
    const style = i % 3;
    if (style === 0) { x.fillStyle = ac; x.fillRect(X, Y + ch - 14, cw, 14); }
    if (style === 1) { x.strokeStyle = ac; x.lineWidth = 6; x.strokeRect(X + 10, Y + 10, cw - 20, ch - 20); }
    if (style === 2) { x.fillStyle = ac; x.beginPath(); x.arc(X + 70, Y + ch / 2, 46, 0, 7); x.fill(); x.fillStyle = bg; x.font = 'bold 54px Arial'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(t[0], X + 70, Y + ch / 2 + 2); }
    const x0 = style === 2 ? X + 130 : X + 24, wAvail = style === 2 ? cw - 150 : cw - 48;
    x.fillStyle = fg; x.textAlign = style === 2 ? 'left' : 'center'; x.textBaseline = 'alphabetic';
    let fs = 92; x.font = `900 ${fs}px Arial`; while (x.measureText(t).width > wAvail && fs > 30) { fs -= 4; x.font = `900 ${fs}px Arial`; }
    const tx = style === 2 ? x0 : X + cw / 2;
    x.shadowColor = 'rgba(0,0,0,0.25)'; x.shadowOffsetY = 3; x.shadowBlur = 4; x.fillText(t, tx, Y + ch * 0.62); x.shadowColor = 'transparent';
    x.fillStyle = ac === bg ? fg : ac; x.font = `600 ${30}px Arial`; x.fillText(s, tx, Y + ch * 0.88);
    x.restore();
  });
  // no pixel speckle (it shimmered at a distance); mipmaps + an inset so neighbouring cells never bleed in
  const tex = A(c); tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; void r;
  return { tex, rect: (i) => { i = ((i % SIGN_N) + SIGN_N) % SIGN_N; const u0 = (i % 4) / 4, v1 = 1 - Math.floor(i / 4) / 10; return [u0 + 0.006, v1 - 0.1 + 0.006, u0 + 0.25 - 0.006, v1 - 0.006]; } };
});
function shade(hex, k) {
  const n = parseInt(hex.slice(1), 16), f = (v) => Math.max(0, Math.min(255, Math.round(v * (1 + k))));
  return `rgb(${f(n >> 16)},${f((n >> 8) & 255)},${f(n & 255)})`;
}

// striped awnings, 4 × 4 colour pairs; each cell has stripes running vertically (down the slope)
export const awningAtlas = () => once('awning', () => {
  const S = 1024, n = 4, cs = S / n, [c, x] = cv(S, S), r = rng(55);
  const P = [['#c8102e', '#f6f1e7'], ['#1b6b9a', '#f6f1e7'], ['#1f7a4f', '#f6f1e7'], ['#f2b632', '#f6f1e7'], ['#e86a33', '#fff'], ['#2a3d66', '#e9dfc8'],
    ['#7a2a5a', '#f6e6ee'], ['#3a8a7a', '#e8f2ee'], ['#d04a4a', '#f2d34a'], ['#4a4a4a', '#e0e0e0'], ['#9a5a2a', '#f2e2c8'], ['#2f6fd0', '#ffffff'],
    ['#e0607a', '#ffffff'], ['#5a8a2a', '#f4f0d8'], ['#c06030', '#2a2a2a'], ['#118888', '#ffd23f']];
  P.forEach(([a, b], i) => {
    const X = (i % n) * cs, Y = Math.floor(i / n) * cs, k = 8;
    for (let s = 0; s < k; s++) { x.fillStyle = s % 2 ? b : a; x.fillRect(X + s * cs / k, Y, cs / k, cs); }
    const g = x.createLinearGradient(X, Y, X, Y + cs); g.addColorStop(0, 'rgba(0,0,0,0.0)'); g.addColorStop(1, 'rgba(0,0,0,0.12)'); x.fillStyle = g; x.fillRect(X, Y, cs, cs);
    speck(x, r, cs, cs, 0, 0);
  });
  speck(x, r, S, S, 20000, 0.06, 0, 255, 1, 2);
  return { tex: A(c), rect: (i) => { i %= 16; const u0 = (i % n) / n, v1 = 1 - Math.floor(i / n) / n; return [u0 + 0.004, v1 - 1 / n + 0.004, u0 + 1 / n - 0.004, v1 - 0.004]; } };
});

// shop interiors seen through the open fronts: 4 × 2 scenes (café, grocery, pharmacy, fashion, phones, bakery, florist, eatery)
export const interiorAtlas = () => once('interior', () => {
  const W = 2048, H = 1024, cw = W / 4, ch = H / 2, [c, x] = cv(W, H), r = rng(61);
  const rect = (X, Y, w, h, col) => { x.fillStyle = col; x.fillRect(X, Y, w, h); };
  const shelf = (X, Y, w, h, rows, prod) => {
    rect(X, Y, w, h, '#e8e2d6');
    for (let j = 0; j < rows; j++) {
      const y = Y + (j + 1) * h / (rows + 0.3);
      rect(X, y, w, 6, '#9a8a72');
      let px = X + 4; while (px < X + w - 10) { const pw = 8 + r() * 18, ph = 20 + r() * (h / rows - 34); rect(px, y - ph, pw, ph, prod[Math.floor(r() * prod.length)]); px += pw + 2; }
    }
  };
  const PROD = ['#c8102e', '#ffd23f', '#0b5394', '#1b7a4b', '#f4f1ea', '#e86a33', '#6a2c91', '#2a9fd6', '#f5a3b8', '#3a3a3a', '#d9c79a'];
  for (let i = 0; i < 8; i++) {
    const X = (i % 4) * cw, Y = Math.floor(i / 4) * ch;
    x.save(); x.beginPath(); x.rect(X, Y, cw, ch); x.clip();
    const wall = ['#d8c3a5', '#efeae0', '#f4f7f6', '#efe6e9', '#e9eef3', '#f3e3c8', '#e8efe2', '#e8d2b8'][i];
    rect(X, Y, cw, ch, wall);
    rect(X, Y + ch * 0.78, cw, ch * 0.22, ['#6a4a32', '#bdb6aa', '#d6dcdc', '#c9b7a8', '#a8b0b8', '#c9a27a', '#b7a58a', '#7a3a2a'][i]);   // floor
    const lamp = (lx, ly) => { const g = x.createRadialGradient(lx, ly, 0, lx, ly, 90); g.addColorStop(0, 'rgba(255,240,200,0.65)'); g.addColorStop(1, 'rgba(255,240,200,0)'); x.fillStyle = g; x.fillRect(lx - 90, ly - 90, 180, 180); rect(lx - 12, ly - 6, 24, 10, '#f8f0d8'); };
    if (i === 0) {   // café: menu board, counter, pendant lamps, plants
      rect(X + 40, Y + 60, 200, 120, '#2a2a28'); x.fillStyle = '#f0e6c8'; x.font = 'bold 26px Arial'; x.fillText('MENU', X + 100, Y + 95);
      for (let k = 0; k < 5; k++) rect(X + 60, Y + 110 + k * 13, 150, 4, '#cfc6b0');
      rect(X + 260, Y + ch * 0.5, 240, ch * 0.28, '#8a5a3a'); rect(X + 260, Y + ch * 0.5, 240, 12, '#d8b890');
      for (let k = 0; k < 3; k++) { rect(X + 300 + k * 70, Y, 2, 120, '#333'); lamp(X + 301 + k * 70, Y + 125); }
      x.fillStyle = '#2f6a3a'; for (let k = 0; k < 30; k++) { x.beginPath(); x.ellipse(X + 20 + r() * 30, Y + 200 + r() * 160, 14, 6, r() * 3, 0, 7); x.fill(); }
    } else if (i === 1) { shelf(X + 10, Y + 30, cw - 20, ch * 0.72, 5, PROD); }
    else if (i === 2) {   // pharmacy
      shelf(X + 10, Y + 70, cw - 20, ch * 0.66, 5, ['#ffffff', '#e8f0f8', '#2a9fd6', '#1b7a4b', '#f4f1ea', '#c8102e', '#d9e8e0']);
      rect(X + cw / 2 - 40, Y + 10, 80, 26, '#1b9a5a'); rect(X + cw / 2 - 13, Y - 17 + 10, 26, 80, '#1b9a5a');
    } else if (i === 3) {   // fashion: racks of clothes
      for (let k = 0; k < 3; k++) {
        const rx = X + 30 + k * 160; rect(rx, Y + 120, 140, 5, '#555');
        for (let q = 0; q < 12; q++) { x.fillStyle = `hsl(${r() * 360},${40 + r() * 40}%,${40 + r() * 35}%)`; x.beginPath(); x.moveTo(rx + q * 11, Y + 125); x.lineTo(rx + q * 11 + 16, Y + 125); x.lineTo(rx + q * 11 + 20, Y + 260 + r() * 60); x.lineTo(rx + q * 11 - 4, Y + 260 + r() * 60); x.fill(); }
      }
      lamp(X + 120, Y + 40); lamp(X + 380, Y + 40);
    } else if (i === 4) {   // phone shop: glass counters, bright posters
      rect(X + 30, Y + 40, 180, 220, '#2f6fd0'); rect(X + 250, Y + 40, 230, 220, '#e86a33');
      x.fillStyle = '#fff'; x.font = 'bold 40px Arial'; x.fillText('SALE', X + 70, Y + 160);
      rect(X + 20, Y + ch * 0.55, cw - 40, ch * 0.23, '#cfe3ee'); for (let k = 0; k < 14; k++) rect(X + 40 + k * 32, Y + ch * 0.6, 18, 34, '#1a1a1a');
    } else if (i === 5) {   // bakery: glass display of bread
      shelf(X + 10, Y + 40, cw - 20, ch * 0.4, 3, ['#c98a40', '#e0a860', '#b06a2a', '#f0d090']);
      rect(X + 20, Y + ch * 0.55, cw - 40, ch * 0.23, '#f0e0c0'); for (let k = 0; k < 16; k++) { x.fillStyle = '#c98a40'; x.beginPath(); x.ellipse(X + 50 + k * 28, Y + ch * 0.62, 12, 6, 0, 0, 7); x.fill(); }
      lamp(X + 150, Y + 30); lamp(X + 360, Y + 30);
    } else if (i === 6) {   // florist: buckets of flowers
      for (let k = 0; k < 9; k++) {
        const bx = X + 20 + k * 54, by = Y + ch * 0.6; rect(bx, by, 40, 60, '#888');
        for (let q = 0; q < 26; q++) { x.fillStyle = `hsl(${[350, 50, 300, 20, 0, 270, 40, 330, 10][k]},${70}%,${50 + r() * 20}%)`; x.beginPath(); x.arc(bx + 20 + (r() - 0.5) * 50, by - 10 - r() * 70, 6 + r() * 6, 0, 7); x.fill(); }
      }
      x.fillStyle = '#3a7a3a'; for (let k = 0; k < 60; k++) { x.beginPath(); x.ellipse(X + r() * cw, Y + 40 + r() * 140, 16, 6, r() * 3, 0, 7); x.fill(); }
    } else {   // eatery: tables, stools, a big pot, menu sign
      rect(X + 20, Y + 30, cw - 40, 70, '#c8102e'); x.fillStyle = '#ffd23f'; x.font = 'bold 40px Arial'; x.fillText('PHỞ • BÚN • MIẾN', X + 50, Y + 80);
      for (let k = 0; k < 3; k++) { rect(X + 40 + k * 160, Y + ch * 0.58, 120, 10, '#e8e2d6'); rect(X + 90 + k * 160, Y + ch * 0.6, 8, 60, '#888'); for (let q = 0; q < 2; q++) rect(X + 40 + k * 160 + q * 90, Y + ch * 0.68, 26, 36, '#2f6fd0'); }
      lamp(X + 130, Y + 130); lamp(X + 380, Y + 130);
    }
    const v = x.createLinearGradient(X, Y, X, Y + ch); v.addColorStop(0, 'rgba(0,0,0,0.25)'); v.addColorStop(0.5, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.2)'); x.fillStyle = v; x.fillRect(X, Y, cw, ch);
    x.restore();
  }
  return { tex: A(c), rect: (i) => { i %= 8; const u0 = (i % 4) / 4, v1 = 1 - Math.floor(i / 4) / 2; return [u0 + 0.002, v1 - 0.5 + 0.004, u0 + 0.25 - 0.002, v1 - 0.004]; } };
});

// ---------- foliage atlas: 4 × 2 cells of 512² on transparent ----------
// 0 dense broadleaf, 1 fine fern-like (flame tree foliage), 2 flame tree in flower (red-orange), 3 crape myrtle (purple),
// 4 bougainvillea (magenta), 5 golden shower (yellow), 6 palm frond (pinnate, along the cell's diagonal), 7 hedge with flowers
export const LEAF = { broad: 0, fine: 1, phuong: 2, banglang: 3, giay: 4, vang: 5, frond: 6, hedge: 7 };
export const leafAtlas = () => once('leaf', () => {
  const S = 512, W = S * 4, H = S * 2, [c, x] = cv(W, H), r = rng(71);
  const hsl = (h, s, l, a = 1) => `hsla(${h},${s}%,${l}%,${a})`;
  const leaf = (px, py, len, wid, ang, h, s, l) => {
    x.save(); x.translate(px, py); x.rotate(ang);
    x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(len * 0.3, -wid * 0.6, len * 0.75, -wid * 0.55, len, 0); x.bezierCurveTo(len * 0.75, wid * 0.55, len * 0.3, wid * 0.6, 0, 0);
    const g = x.createLinearGradient(0, -wid / 2, 0, wid / 2); g.addColorStop(0, hsl(h, s, Math.min(85, l * 1.25))); g.addColorStop(1, hsl(h, s, l * 0.8));
    x.fillStyle = g; x.fill();
    x.strokeStyle = hsl(h - 8, s * 0.7, Math.min(85, l * 1.35), 0.55); x.lineWidth = Math.max(1, wid * 0.06); x.beginPath(); x.moveTo(0, 0); x.lineTo(len * 0.95, 0); x.stroke();
    x.restore();
  };
  const blob = (X, Y, cx, cy, R, n, f) => {   // n items inside a soft disc
    for (let i = 0; i < n; i++) { const a = r() * 6.283, d = R * Math.sqrt(r()); f(X + cx + Math.cos(a) * d, Y + cy + Math.sin(a) * d * 0.9, d / R, a); }
  };
  const cell = (i) => [(i % 4) * S, Math.floor(i / 4) * S];
  // 0 dense broadleaf
  { const [X, Y] = cell(0); blob(X, Y, S / 2, S / 2, S * 0.43, 520, (px, py, d) => leaf(px, py, 46 + r() * 30, 20 + r() * 12, r() * 6.28, 95 + r() * 25, 45 + r() * 20, 22 + r() * 18 * (1 - d * 0.5))); }
  // 1, 2 fine pinnate foliage, the second with flame-red flower heads
  for (const k of [1, 2]) {
    const [X, Y] = cell(k);
    blob(X, Y, S / 2, S / 2, S * 0.42, 140, (px, py) => {
      const a = r() * 6.28, L = 60 + r() * 50, hh = 85 + r() * 25, l = 26 + r() * 18;
      for (let q = 0; q < 14; q++) { const t = q / 14, ex = px + Math.cos(a) * L * t, ey = py + Math.sin(a) * L * t; leaf(ex, ey, 10, 5, a + 1.3, hh, 50, l); leaf(ex, ey, 10, 5, a - 1.3, hh, 50, l * 0.9); }
    });
    if (k === 2) blob(X, Y, S / 2, S / 2 - 20, S * 0.42, 70, (px, py) => {
      for (let q = 0; q < 9; q++) { const a = r() * 6.28, d = 6 + r() * 16; x.fillStyle = hsl(4 + r() * 18, 90, 45 + r() * 15); x.beginPath(); x.ellipse(px + Math.cos(a) * d, py + Math.sin(a) * d, 9, 6, a, 0, 7); x.fill(); }
      x.fillStyle = hsl(45, 90, 70, 0.8); x.fillRect(px - 2, py - 2, 4, 4);
    });
  }
  // 3 crape myrtle: leaves + upright purple panicles
  { const [X, Y] = cell(3);
    blob(X, Y, S / 2, S / 2 + 20, S * 0.42, 360, (px, py, d) => leaf(px, py, 34 + r() * 20, 16 + r() * 8, r() * 6.28, 100 + r() * 20, 45, 24 + r() * 16));
    blob(X, Y, S / 2, S / 2 - 30, S * 0.4, 40, (px, py) => { for (let q = 0; q < 22; q++) { x.fillStyle = hsl(272 + r() * 20, 55 + r() * 20, 52 + r() * 18); x.beginPath(); x.arc(px + (r() - 0.5) * 22, py - q * 3.2 + (r() - 0.5) * 6, 5 + r() * 3, 0, 7); x.fill(); } }); }
  // 4 bougainvillea: papery magenta bracts in dense sprays
  { const [X, Y] = cell(4);
    blob(X, Y, S / 2, S / 2, S * 0.44, 160, (px, py) => leaf(px, py, 26, 13, r() * 6.28, 105, 45, 26 + r() * 10));
    blob(X, Y, S / 2, S / 2, S * 0.44, 900, (px, py) => { x.fillStyle = hsl(318 + r() * 18, 70 + r() * 20, 46 + r() * 18); x.beginPath(); x.moveTo(px, py); for (let q = 0; q < 3; q++) { const a = q * 2.09 + r(); x.lineTo(px + Math.cos(a) * 9, py + Math.sin(a) * 9); } x.fill(); }); }
  // 5 golden shower: hanging chains of yellow blossom over green
  { const [X, Y] = cell(5);
    blob(X, Y, S / 2, S / 2 - 30, S * 0.4, 300, (px, py) => leaf(px, py, 36, 15, r() * 6.28, 95, 45, 26 + r() * 14));
    for (let i = 0; i < 45; i++) { const px = X + 60 + r() * (S - 120), py = Y + 60 + r() * S * 0.5, L = 60 + r() * 120; for (let q = 0; q < L; q += 5) { x.fillStyle = hsl(48 + r() * 8, 95, 52 + r() * 15); x.beginPath(); x.arc(px + Math.sin(q * 0.05) * 4, py + q, 4.5 + 2 * (1 - q / L), 0, 7); x.fill(); } } }
  // 6 palm frond: rachis along the cell diagonal from the bottom-left, leaflets both sides, drooping
  { const [X, Y] = cell(6);
    x.strokeStyle = hsl(70, 35, 35); x.lineWidth = 7; x.beginPath(); x.moveTo(X + 10, Y + S - 10); x.quadraticCurveTo(X + S * 0.55, Y + S * 0.35, X + S - 14, Y + 14); x.stroke();
    for (let q = 0; q < 70; q++) {
      const t = q / 70, bx = (1 - t) * (1 - t) * 10 + 2 * (1 - t) * t * S * 0.55 + t * t * (S - 14), by = (1 - t) * (1 - t) * (S - 10) + 2 * (1 - t) * t * S * 0.35 + t * t * 14;
      const L = 150 * Math.sin(Math.PI * Math.min(1, t * 1.15 + 0.08)) + 20;
      for (const sd of [-1, 1]) leaf(X + bx, Y + by, L, 10, -0.785 + sd * 1.15 + 0.25, 92 + r() * 18, 50, 28 + r() * 14);
    } }
  // 7 hedge: small dark leaves with ixora-red and yellow flower heads
  { const [X, Y] = cell(7);
    blob(X, Y, S / 2, S / 2, S * 0.45, 700, (px, py) => leaf(px, py, 22 + r() * 10, 10 + r() * 4, r() * 6.28, 100 + r() * 25, 50, 18 + r() * 16));
    blob(X, Y, S / 2, S / 2, S * 0.42, 50, (px, py) => { const hh = r() < 0.6 ? 2 + r() * 10 : 48; for (let q = 0; q < 12; q++) { x.fillStyle = hsl(hh, 85, 50 + r() * 12); x.beginPath(); x.arc(px + (r() - 0.5) * 18, py + (r() - 0.5) * 18, 4, 0, 7); x.fill(); } }); }
  const tex = A(c); tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
  return { tex, rect: (i) => { const u0 = (i % 4) / 4, v1 = 1 - Math.floor(i / 4) / 2; return [u0, v1 - 0.5, u0 + 0.25, v1]; } };
});

// ---------- tree bark ----------
// near-white so the vertex colour sets the species tint: corky plates split by a braided network of deep vertical
// fissures, horizontal cracks across the plates, lichen and old scars. 0.7 m around × 1.4 m tall per tile.
export const BARK_TILE = [0.7, 1.4];
export const bark = () => once('bark', () => {
  const Wd = 512, Ht = 1024, r = rng(81), [c, x] = cv(Wd, Ht), [hc, hx] = cv(Wd, Ht);
  x.fillStyle = '#e4ded3'; x.fillRect(0, 0, Wd, Ht); hx.fillStyle = '#c8c8c8'; hx.fillRect(0, 0, Wd, Ht);
  blot(x, r, Wd, Ht, 60, 'rgba(255,250,240,0.18)', 30, 110);
  blot(x, r, Wd, Ht, 60, 'rgba(90,80,66,0.12)', 30, 120);
  // fissures: wandering vertical lines that wrap in x, drawn dark on the colour and deep on the height map
  const fiss = (x0, w, dark) => {
    // random walk with its drift removed, so the line ends where it started and the tile is seamless in y
    let px = 0; const pts = [];
    for (let y = 0; y <= Ht; y += 16) { pts.push([px, y]); px += (r() - 0.5) * 14; }
    const drift = pts[pts.length - 1][0];
    pts.forEach((p) => { p[0] = x0 + p[0] - drift * (p[1] / Ht); });
    pts.unshift([pts[pts.length - 2][0], -16]); pts.push([pts[1][0], Ht + 16]);
    for (const ox of [-Wd, 0, Wd]) {
      for (const [ctx, col, lw] of [[x, `rgba(40,32,24,${dark})`, w], [hx, '#000', w * 1.3], [x, `rgba(255,250,240,0.10)`, w * 2.6]]) {
        ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineJoin = ctx.lineCap = 'round';
        ctx.beginPath(); pts.forEach(([a, b], i) => (i ? ctx.lineTo(a + ox, b) : ctx.moveTo(a + ox, b))); ctx.stroke();
      }
    }
  };
  // the light rims go under the dark cores: draw the wide pale strokes first
  const xs = []; for (let i = 0; i < 16; i++) xs.push((i + r() * 0.6) * Wd / 16);
  for (const px of xs) fiss(px, 5 + r() * 7, 0.55 + r() * 0.25);
  for (let i = 0; i < 22; i++) fiss(r() * Wd, 2 + r() * 2.5, 0.35);
  // horizontal cracks across the plates
  for (let i = 0; i < 260; i++) {
    const px = r() * Wd, py = r() * Ht, L = 10 + r() * 34;
    for (const [ctx, col] of [[x, 'rgba(50,40,30,0.45)'], [hx, 'rgba(0,0,0,0.8)']]) { ctx.strokeStyle = col; ctx.lineWidth = 1.5 + r() * 2; ctx.beginPath(); ctx.moveTo(px, py); ctx.lineTo(px + L, py + (r() - 0.5) * 6); ctx.stroke(); }
  }
  // plate relief on the height map
  blot(hx, r, Wd, Ht, 160, 'rgba(255,255,255,0.25)', 12, 40);
  // lichen and scars
  blot(x, r, Wd, Ht, 26, 'rgba(200,210,180,0.35)', 8, 30);
  blot(x, r, Wd, Ht, 14, 'rgba(240,236,220,0.4)', 10, 26);
  speck(x, r, Wd, Ht, 14000, 0.12, 30, 230, 1, 2.5);
  speck(hx, r, Wd, Ht, 9000, 0.25, 0, 255, 1, 2);
  return { map: T(c, BARK_TILE), nrm: normalOf(hc, 3.0, BARK_TILE) };
});

// a single fallen leaf: yellow to ochre with a brown rim and a midrib, on transparent
export const fallLeaf = () => once('fallLeaf', () => {
  const [c, x] = cv(128, 64);
  x.translate(6, 32);
  x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(30, -30, 90, -26, 116, 0); x.bezierCurveTo(90, 26, 30, 30, 0, 0);
  const g = x.createLinearGradient(0, -26, 0, 26); g.addColorStop(0, '#f2c43a'); g.addColorStop(0.6, '#e0a525'); g.addColorStop(1, '#b87a1c');
  x.fillStyle = g; x.fill(); x.strokeStyle = 'rgba(120,70,20,0.8)'; x.lineWidth = 3; x.stroke();
  x.strokeStyle = 'rgba(150,95,30,0.9)'; x.lineWidth = 2.5; x.beginPath(); x.moveTo(0, 0); x.lineTo(112, 0); x.stroke();
  x.lineWidth = 1.2; for (let i = 1; i < 7; i++) { const px = i * 15; for (const sg of [-1, 1]) { x.beginPath(); x.moveTo(px, 0); x.lineTo(px + 12, sg * 14); x.stroke(); } }
  const t = A(c); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; return t;
});

// roll-up shutter, AC grille, solar panel cells: small helper canvases
export const solar = () => once('solar', () => {
  const S = 512, [c, x] = cv(S, S); x.fillStyle = '#c8ccd0'; x.fillRect(0, 0, S, S);
  for (let j = 0; j < 6; j++) for (let i = 0; i < 4; i++) { const g = x.createLinearGradient(0, j * S / 6, 0, (j + 1) * S / 6); g.addColorStop(0, '#2a3f6a'); g.addColorStop(1, '#14223f'); x.fillStyle = g; x.fillRect(i * S / 4 + 3, j * S / 6 + 3, S / 4 - 6, S / 6 - 6); }
  return { map: T(c, [1, 1.6]) };
});
