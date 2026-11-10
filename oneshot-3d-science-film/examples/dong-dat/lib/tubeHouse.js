// Hà Nội tube houses built from real-photo materials (pbr.js), wall by wall, so one can come apart under physics.
// House frame: width along +x (0..w), up +y, the facade's outer face at z = 0 looking +z, the plot running back to
// z = −D. place = { x, z, ry } puts that frame in the world.
// split: the front bay (z 0..−FB) above the ground floor becomes rigid pieces ('U1'), the ground-floor front
// (columns, shutter, sign) loose pieces ('gf'); everything else is static and merged per material.
// Each piece is a list of boxes whose faces carry their own material: paint outside, plaster inside, brick in the
// broken edges, tiles on top of slabs. UVs are taken from the intact building, so blocks fit back together exactly.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { pbr, boxUV } from './pbr.js';
import { rng } from './kit.js';

export const FH = 3.4, GH = 3.8, FB = 4.6, TW = 0.2;

// facade finishes: photo texture + a tint (the yellow paint of the old quarter, cream, mint, pink, grey)
export const FACADES = [
  ['painted_worn_brick', 0xffffff, 2.6], ['painted_plaster_wall', 0xf2d9a0, 2.4], ['painted_plaster_wall', 0xe9e2cf, 2.4],
  ['peeling_painted_wall', 0xffffff, 2.2], ['painted_plaster_wall', 0xcfe0c8, 2.4], ['white_stucco', 0xf6e6b8, 2.0],
  ['painted_worn_brick', 0xffe7c2, 2.6], ['painted_plaster_wall', 0xf0c9b8, 2.4], ['damaged_plaster', 0xf1dcae, 2.2],
];
const SIGNS = [
  ['TẠP HÓA', 'Bánh kẹo · Nước giải khát', '#c4161c', '#ffe14a'], ['SỬA XE MÁY', 'Thay dầu · Vá săm', '#1d4fa8', '#ffffff'],
  ['PHỞ BÒ', 'Gia truyền · 0912 xxx xxx', '#b0101a', '#fff4d0'], ['CẮT TÓC NAM', 'Gội đầu · Cạo mặt', '#0f6a4a', '#fff7e0'],
  ['ĐIỆN THOẠI', 'Sửa chữa · Phụ kiện', '#e8e8e2', '#c4161c'], ['THUỐC TÂY', 'Nhà thuốc số 8', '#1b8a3a', '#ffffff'],
  ['BÚN CHẢ', 'Nem cua bể', '#d9a51a', '#7a0f0f'], ['VẬT LIỆU XD', 'Sắt thép · Xi măng', '#23324e', '#ffd84a'],
  ['CƠM VĂN PHÒNG', 'Giao tận nơi', '#e05a1a', '#ffffff'], ['TIỆM VÀNG', 'Kim Thành', '#8a0c12', '#f6d070'],
];

function signTex(i) {
  const [a, b, bg, fg] = SIGNS[i % SIGNS.length], c = document.createElement('canvas'); c.width = 1024; c.height = 220;
  const x = c.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, 1024, 220);
  x.strokeStyle = fg; x.lineWidth = 6; x.strokeRect(14, 14, 996, 192);
  x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.font = 'bold 112px "Arial Black", Arial, sans-serif'; x.fillText(a, 512, 92, 960);
  x.font = 'bold 44px Arial, sans-serif'; x.fillText(b, 512, 172, 900);
  // weather: sun-faded top, rust streaks from the screws
  const g = x.createLinearGradient(0, 0, 0, 220); g.addColorStop(0, 'rgba(255,255,255,0.10)'); g.addColorStop(1, 'rgba(0,0,0,0.18)');
  x.fillStyle = g; x.fillRect(0, 0, 1024, 220);
  const r = rng(i + 3);
  for (let k = 0; k < 14; k++) { x.fillStyle = `rgba(90,50,20,${0.08 + 0.1 * r()})`; x.fillRect(r() * 1024, 0, 2 + r() * 4, 40 + r() * 120); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
  return t;
}

// the shared material set (async: the photo textures load first)
export async function streetMats(env) {
  const o = { env };
  const [plaster, brick, tiles, conc, rough, shutter, shutterR, roofT, metalW] = await Promise.all([
    pbr('white_stucco', { ...o, size: 2.0, tint: 0xf3efe6 }), pbr('brick_wall_001', { ...o, size: 1.6, tint: 0xe8d8cc }),
    pbr('floor_tiles_02', { ...o, size: 1.8 }), pbr('chipped_concrete', { ...o, size: 2.2, tint: 0xd8d2c8 }),
    pbr('dirty_concrete', { ...o, size: 3.0 }), pbr('painted_metal_shutter', { ...o, size: 1.6, metal: 0.4 }),
    pbr('rusted_shutter', { ...o, size: 1.8, metal: 0.3 }), pbr('clay_roof_tiles', { ...o, size: 2.0 }),
    pbr('rusty_metal_02', { ...o, size: 2.0, metal: 0.6 }),
  ]);
  const facade = await Promise.all(FACADES.map(([id, tint, size]) => pbr(id, { ...o, size, tint })));
  const std = (p) => new THREE.MeshStandardMaterial({ envMap: env, ...p });
  const phys = (p) => new THREE.MeshPhysicalMaterial({ envMap: env, ...p });
  return {
    facade, plaster, brick, tiles, conc, rough, shutter, shutterR, roofT, metalW,
    glass: phys({ color: 0x1a2226, roughness: 0.03, metalness: 0, transmission: 0, envMapIntensity: 1.6, clearcoat: 1, clearcoatRoughness: 0.02 }),
    glassG: phys({ color: 0x40584e, roughness: 0.05, envMapIntensity: 1.4, clearcoat: 1, clearcoatRoughness: 0.03 }),
    alu: std({ color: 0xc8ccca, roughness: 0.35, metalness: 0.9 }),
    iron: std({ color: 0x1e2220, roughness: 0.55, metalness: 0.7 }),
    ironG: std({ color: 0x2f5a46, roughness: 0.5, metalness: 0.5 }),
    steel: std({ color: 0xdde2e4, roughness: 0.18, metalness: 1, envMapIntensity: 1.2 }),
    ac: std({ color: 0xe6e3da, roughness: 0.45 }),
    dark: std({ color: 0x0d0c0b, roughness: 1 }),
    wood: std({ color: 0x6a4428, roughness: 0.7 }),
    rebar: std({ color: 0x5a3a28, roughness: 0.8, metalness: 0.6 }),
    leaf: std({ color: 0x35582a, roughness: 0.9, envMapIntensity: 0.6 }),
    pot: std({ color: 0x9a5236, roughness: 0.85 }),
    red: std({ color: 0xc8161c, roughness: 0.75, side: THREE.DoubleSide }),
    star: std({ color: 0xf0d020, roughness: 0.7, side: THREE.DoubleSide }),
    cloth: [0x4a5a78, 0xd8d2c6, 0x8a3a38, 0x2a2c30, 0xa08a58].map((c) => std({ color: c, roughness: 0.95, side: THREE.DoubleSide })),
    sign: SIGNS.map((_, i) => std({ map: signTex(i), roughness: 0.5 })),
    // shop stock in the dim back of the shop: cartons, sacks, crates (muted, the shelves sit out of the sun)
    goods: [0x8a6a48, 0x6e5a44, 0x9a8b70, 0x56606a, 0x7a4a38, 0xa49c84].map((c) => std({ color: c, roughness: 0.85, envMapIntensity: 0.35 })),
  };
}

// a box with a material per face (+x, −x, +y, −y, +z, −z), as non-indexed geometry with groups
const FACES = (a) => (typeof a === 'string' ? [a, a, a, a, a, a] : a);
function faceBox(sx, sy, sz, f) {
  const g = new THREE.BoxGeometry(sx, sy, sz).toNonIndexed(), keys = FACES(f);
  g.clearGroups(); for (let i = 0; i < 6; i++) g.addGroup(i * 6, 6, i);
  g.userData.keys = keys;
  return g;
}

export function makeHouse(MS, { w = 4, D = 14, floors = 4, seed = 1, place = { x: 0, z: 0, ry: 0 }, facade = 0, sign = -1, split = false, detail = 1, flag = false, tank = true } = {}) {
  const r = rng(seed), fac = `facade${facade}`;
  const Mh = new THREE.Matrix4().compose(new THREE.Vector3(place.x, place.y || 0, place.z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), place.ry), new THREE.Vector3(1, 1, 1));
  const stat = new Map(), pieces = [];
  const T = new THREE.Matrix4();
  const push = (k, g) => { if (!stat.has(k)) stat.set(k, []); stat.get(k).push(g); };
  // one geometry with groups → per-material parts placed by matrix m
  const emit = (g, keys, m, piece) => {
    // a sign face keeps the box's own 0..1 UVs (its painted board), every other face takes UVs in metres
    const uv0 = g.attributes.uv?.array.slice();
    boxUV(g, new THREE.Matrix4().multiplyMatrices(Mh, m));
    if (uv0) for (const gr of g.groups) if (/^sign/.test(keys[gr.materialIndex])) g.attributes.uv.array.set(uv0.subarray(gr.start * 2, (gr.start + gr.count) * 2), gr.start * 2);
    if (piece) { piece.parts.push({ g: g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(new THREE.Matrix4().makeTranslation(-piece.c.x, -piece.c.y, -piece.c.z), m)), keys }); return; }
    g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(Mh, m));
    if (!g.groups.length) { push(keys[0], g); return; }
    for (const gr of g.groups) {
      const s = new THREE.BufferGeometry();
      for (const a of ['position', 'normal', 'uv']) { const A = g.attributes[a]; s.setAttribute(a, new THREE.BufferAttribute(A.array.slice(gr.start * A.itemSize, (gr.start + gr.count) * A.itemSize), A.itemSize)); }
      push(keys[gr.materialIndex], s);
    }
  };
  const newPiece = (part, c, half, kind = 'wall') => { const p = { part, c: new THREE.Vector3(...c), half, kind, parts: [] }; pieces.push(p); return p; };
  // box from corner a to corner b (house coords), faces as material keys
  const box = (a, b, f, piece = null) => {
    const s = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
    const g = faceBox(Math.abs(s[0]), Math.abs(s[1]), Math.abs(s[2]), f);
    emit(g, g.userData.keys, T.clone().makeTranslation(...c), piece);
  };
  const mesh = (g, key, m, piece = null) => { g = g.index ? g.toNonIndexed() : g; g.clearGroups(); g.deleteAttribute('uv'); emit(g, [key], m, piece); };
  const at = (x, y, z, ry = 0, rx = 0) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, 0)), new THREE.Vector3(1, 1, 1));
  // a piece-or-static picker: front-bay blocks become pieces when split
  const P = (part, a, b, kind) => (split ? newPiece(part, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2], [Math.abs(b[0] - a[0]) / 2, Math.abs(b[1] - a[1]) / 2, Math.abs(b[2] - a[2]) / 2], kind) : null);
  // wall faces: outer (+z) paint, inner plaster, cut edges brick
  const WALL = ['brick', 'brick', 'brick', 'brick', fac, 'plaster'];
  const SIDE = (s) => (s < 0 ? ['plaster', 'rough', 'brick', 'brick', 'brick', 'brick'] : ['rough', 'plaster', 'brick', 'brick', 'brick', 'brick']);
  const SLAB = ['conc', 'conc', 'tiles', 'plaster', 'conc', 'conc'];
  const H = GH + floors * FH, g = 0.012; // g: hairline gaps between pieces so the solver starts them apart

  // ---------- ground floor: two columns, a shutter half up, the shop sign ----------
  const cw = 0.32, ow = w - 2 * cw;
  for (const [x0, x1] of [[0, cw], [w - cw, w]]) { const a = [x0 + g, 0.02, -0.35], b = [x1 - g, GH - 0.06, 0]; box(a, b, ['brick', 'brick', 'brick', 'brick', fac, 'plaster'], P('gf', a, b, 'col')); }
  {
    const a = [cw + g, GH - 0.75, -0.06], b = [w - cw - g, GH - 0.06, 0.18], pc = P('gf', a, b, 'sign');
    box(a, b, ['iron', 'iron', 'iron', 'iron', `sign${sign < 0 ? Math.floor(r() * SIGNS.length) : sign}`, 'iron'], pc);
    // shutter: rolled drum under the sign, the slats down to ~1.9 m
    const up = 1.5 + r() * 0.9, b2 = [w - cw - g, GH - 0.78, -0.16], a2 = [cw + g, GH - 0.78 - (GH - 0.78 - up), -0.2];
    const ps = P('gf', [a2[0], a2[1], -0.3], [b2[0], GH - 0.78, -0.02], 'shutter');
    box(a2, b2, ['iron', 'iron', 'iron', 'iron', r() < 0.5 ? 'shutter' : 'shutterR', 'iron'], ps);
    mesh(new THREE.CylinderGeometry(0.16, 0.16, ow - 0.04, 20).rotateZ(Math.PI / 2), 'iron', at(w / 2, GH - 0.95, -0.12), ps);
  }
  // shop inside: a floor, shelves of goods at the back (static, behind the front bay)
  box([0.2, 0, -D + 0.2], [w - 0.2, 0.04, -0.05], ['conc', 'conc', 'tiles', 'conc', 'conc', 'conc']);
  for (let k = 0; k < 2; k++) {
    const x = k ? w - 0.75 : 0.25, z0 = -FB - 0.6, z1 = -D + 1.5, nq = 8, dq = (z0 - z1) / nq;
    // an open rack: back board, uprights, four planks; stock stands on the planks, run from the door inward
    box([k ? x + 0.46 : x, 0.04, z1], [k ? x + 0.5 : x + 0.04, 2.4, z0], 'wood');
    for (let q = 0; q <= 2; q++) { const zq = z0 - q * (z0 - z1) / 2; box([x, 0.04, zq - 0.05], [x + 0.5, 2.4, zq], 'iron'); }
    for (let s = 0; s < 4; s++) {
      const ys = 0.4 + s * 0.55;
      box([x, ys - 0.03, z1], [x + 0.5, ys, z0], 'wood');
      for (let q = 0; q < nq; q++) {
        if (r() < 0.2) continue;
        const hh = 0.16 + r() * 0.24, za = z0 - q * dq - 0.06, zb = za - dq * (0.55 + 0.35 * r()), d = 0.3 + r() * 0.12;
        box([k ? x + 0.48 - d : x + 0.04, ys, zb], [k ? x + 0.48 : x + 0.04 + d, ys + hh, za], `goods${Math.floor(r() * 6)}`);
      }
    }
  }

  // ---------- upper floors ----------
  for (let f = 0; f < floors; f++) {
    const y0 = GH + f * FH, y1 = y0 + FH, front = (a, b, kind) => P('U1', a, b, kind);
    // slab of this floor, the front bay in 2 × 2 slabs
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      const a = [i * w / 2 + g, y0, -j * FB / 2 - g], b = [(i + 1) * w / 2 - g, y0 + 0.16, -(j + 1) * FB / 2 + g];
      box(a, b, SLAB, front(a, b, 'slab'));
    }
    box([0, y0, -FB - g], [w, y0 + 0.16, -D], SLAB);
    // rebar ends at the cut where the front bay will tear off
    if (split) for (let k = 0; k < 6; k++) mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.25 + r() * 0.35, 5).rotateX(Math.PI / 2 + (r() - 0.5) * 0.5), 'rebar', at(0.3 + r() * (w - 0.6), y0 + 0.08, -FB - 0.1));
    // balcony: slab out to 0.9 m, railing, sometimes the iron cage ('chuồng cọp') around it
    const bd = 0.85 + r() * 0.15, cage = r() < 0.35;
    {
      const a = [0.05, y0 - 0.02, 0.0], b = [w - 0.05, y0 + 0.12, bd], pb = front(a, b, 'balcony');
      box(a, b, ['conc', 'conc', 'tiles', fac, fac, fac], pb);
      const rail = [], rh = 1.05;
      rail.push(new THREE.BoxGeometry(w - 0.1, 0.05, 0.05).translate(w / 2, y0 + 0.12 + rh, bd - 0.04));
      rail.push(new THREE.BoxGeometry(w - 0.1, 0.03, 0.03).translate(w / 2, y0 + 0.22, bd - 0.04));
      for (let x = 0.12; x < w - 0.08; x += 0.12) rail.push(new THREE.BoxGeometry(0.016, rh - 0.1, 0.016).translate(x, y0 + 0.12 + (rh - 0.1) / 2 + 0.05, bd - 0.04));
      for (const s of [0.07, w - 0.07]) rail.push(new THREE.BoxGeometry(0.03, rh, 0.03).translate(s, y0 + 0.12 + rh / 2, bd / 2).scale(1, 1, 1));
      if (cage) {
        for (let x = 0.1; x < w - 0.05; x += 0.15) rail.push(new THREE.BoxGeometry(0.014, FH - rh - 0.3, 0.014).translate(x, y0 + rh + 0.2 + (FH - rh - 0.3) / 2, bd - 0.04));
        for (let y = y0 + rh + 0.5; y < y1 - 0.1; y += 0.45) rail.push(new THREE.BoxGeometry(w - 0.1, 0.02, 0.02).translate(w / 2, y, bd - 0.04));
        rail.push(new THREE.BoxGeometry(w - 0.1, 0.03, bd).translate(w / 2, y1 - 0.1, bd / 2));
      }
      const rg = mergeGeometries(rail.map((q) => q.toNonIndexed()));
      mesh(rg, cage || r() < 0.4 ? 'ironG' : 'iron', new THREE.Matrix4(), pb ? pb : null);
      // plants, washing, a flag on the national holiday
      if (detail) {
        for (let k = 0; k < 2 + Math.floor(r() * 3); k++) {
          const x = 0.3 + r() * (w - 0.6), z = 0.2 + r() * (bd - 0.4), s = 0.16 + r() * 0.12;
          mesh(new THREE.CylinderGeometry(s, s * 0.75, s * 1.4, 14), 'pot', at(x, y0 + 0.12 + s * 0.7, z), pb);
          const lg = new THREE.IcosahedronGeometry(s * 1.6, 5), lp = lg.attributes.position;
          for (let i = 0; i < lp.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(lp, i); v.multiplyScalar(0.8 + 0.12 * Math.sin(v.x * 37 + v.y * 23 + v.z * 41 + k) + 0.18 * Math.abs(Math.sin(v.x * 140 + v.y * 97 + v.z * 113))); lp.setXYZ(i, v.x, v.y * 1.2, v.z); }
          lg.computeVertexNormals();
          mesh(lg, 'leaf', at(x, y0 + 0.12 + s * 1.4 + s * 1.2, z), pb);
        }
        if (r() < 0.45) for (let k = 0; k < 3 + Math.floor(r() * 4); k++) {
          const x = 0.3 + k * 0.42 + r() * 0.1; if (x > w - 0.4) break;
          const cg = new THREE.PlaneGeometry(0.32 + r() * 0.2, 0.5 + r() * 0.4, 1, 1); cg.translate(0, -0.3, 0);
          mesh(cg, `cloth${Math.floor(r() * 5)}`, at(x, y1 - 0.25, bd * 0.55, (r() - 0.5) * 0.4), pb);
        }
      }
      if (flag && f === floors - 1) {
        const fg = new THREE.PlaneGeometry(0.9, 0.6); fg.translate(0.45, 0, 0);
        mesh(new THREE.CylinderGeometry(0.012, 0.012, 1.6, 6), 'alu', at(w - 0.25, y0 + 1.35, bd - 0.05, 0, -0.5), pb);
        mesh(fg, 'red', at(w - 0.2, y0 + 1.75, bd + 0.35, Math.PI / 2 - 0.3, 0), pb);
        const st = new THREE.ShapeGeometry(new THREE.Shape([...Array(10)].map((_, i) => { const a = Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? 0.07 : 0.17; return new THREE.Vector2(Math.cos(a) * rr, Math.sin(a) * rr); })));
        st.translate(0.45, 0, 0.004);
        mesh(st, 'star', at(w - 0.2, y0 + 1.75, bd + 0.35, Math.PI / 2 - 0.3, 0), pb);
      }
    }
    // facade wall: two piers (each in two blocks), a lintel; the opening holds a framed glass door
    const op = Math.min(2.1, w - 1.3), px = (w - op) / 2, dh = 2.5;
    for (const [x0, x1] of [[0, px], [w - px, w]]) for (const [ya, yb] of [[y0 + 0.16, y0 + 1.4], [y0 + 1.4, y1]]) {
      const a = [x0 + g, ya + g, -TW], b = [x1 - g, yb - g, 0]; box(a, b, WALL, front(a, b, 'wall'));
    }
    { const a = [px + g, y0 + 0.16 + dh + g, -TW], b = [w - px - g, y1 - g, 0]; box(a, b, WALL, front(a, b, 'wall')); }
    {
      const a = [px + g, y0 + 0.16 + g, -0.14], b = [w - px - g, y0 + 0.16 + dh - g, -0.06], pd = front(a, b, 'glass');
      const fr = [], fw = 0.05;
      fr.push(new THREE.BoxGeometry(op, fw, 0.08).translate(w / 2, y0 + 0.16 + dh - fw / 2, -0.1));
      fr.push(new THREE.BoxGeometry(op, fw, 0.08).translate(w / 2, y0 + 0.16 + fw / 2, -0.1));
      for (const x of [px + fw / 2, w / 2, w - px - fw / 2]) fr.push(new THREE.BoxGeometry(fw, dh, 0.08).translate(x, y0 + 0.16 + dh / 2, -0.1));
      fr.push(new THREE.BoxGeometry(op, 0.03, 0.06).translate(w / 2, y0 + 0.16 + dh * 0.72, -0.1));
      mesh(mergeGeometries(fr.map((q) => q.toNonIndexed())), r() < 0.5 ? 'alu' : 'wood', new THREE.Matrix4(), pd);
      mesh(new THREE.BoxGeometry(op - 0.06, dh - 0.06, 0.012), r() < 0.6 ? 'glass' : 'glassG', at(w / 2, y0 + 0.16 + dh / 2, -0.1), pd);
      // curtains inside, half drawn
      if (r() < 0.7) mesh(new THREE.PlaneGeometry(op * 0.35, dh * 0.9), `cloth${Math.floor(r() * 5)}`, at(px + op * 0.2, y0 + 0.16 + dh * 0.5, -0.3), pd);
    }
    // the AC unit hung on the pier
    if (r() < 0.75) {
      const ax = r() < 0.5 ? px * 0.5 : w - px * 0.5;
      const ag = new RoundedBoxGeometry(0.78, 0.55, 0.28, 2, 0.03);
      const pa = front([ax - 0.39, y0 + 2.6, 0.02], [ax + 0.39, y0 + 3.15, 0.3], 'ac');
      mesh(ag, 'ac', at(ax, y0 + 2.88, 0.17), pa);
      mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.02, 24).rotateX(Math.PI / 2), 'dark', at(ax + 0.12, y0 + 2.88, 0.315), pa);
    }
    // side walls of the front bay (2 × 2 blocks each side), the rest of the plot static
    for (const [s, x0, x1] of [[-1, 0, TW], [1, w - TW, w]]) {
      for (let j = 0; j < 2; j++) for (const [ya, yb] of [[y0 + 0.16, y0 + 1.75], [y0 + 1.75, y1]]) {
        const a = [x0 + (s > 0 ? g : 0), ya + g, -j * FB / 2 - TW - g], b = [x1 - (s < 0 ? g : 0), yb - g, -(j + 1) * FB / 2 + g];
        box(a, b, SIDE(s), front(a, b, 'wall'));
      }
      box([x0, y0 + 0.16, -D], [x1, y1, -FB - g], SIDE(s));
    }
    // inside: a partition with a doorway, a bed or a wardrobe, a ceiling lamp (the rear part stays standing, its rooms open)
    box([TW, y0 + 0.16, -FB - 3.6], [w * 0.55, y1, -FB - 3.75], 'plaster');
    box([w * 0.55 + 0.9, y0 + 0.16, -FB - 3.6], [w - TW, y1, -FB - 3.75], 'plaster');
    if (r() < 0.6) box([TW + 0.1, y0 + 0.16, -FB - 3.5], [TW + 1.7, y0 + 0.6, -FB - 1.4], `cloth${Math.floor(r() * 5)}`);
    else box([w - TW - 0.65, y0 + 0.16, -FB - 3.4], [w - TW - 0.05, y0 + 2.1, -FB - 1.6], 'wood');
  }
  // back wall, roof: parapet at the front, the stainless tank and solar heater on the rear
  box([0, 0, -D], [w, H, -D + TW], ['brick', 'brick', 'brick', 'brick', 'plaster', 'rough']);
  for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
    const a = [i * w / 2 + g, H, -j * FB / 2 - g], b = [(i + 1) * w / 2 - g, H + 0.16, -(j + 1) * FB / 2 + g];
    box(a, b, ['conc', 'conc', 'rough', 'plaster', 'conc', 'conc'], P('U1', a, b, 'slab'));
  }
  box([0, H, -FB - g], [w, H + 0.16, -D], ['conc', 'conc', 'rough', 'plaster', 'conc', 'conc']);
  { const a = [0 + g, H + 0.16, -TW], b = [w - g, H + 1.1, 0]; box(a, b, [fac, fac, 'conc', fac, fac, fac], P('U1', a, b, 'wall')); }
  for (const x of [0, w - TW]) box([x, H + 0.16, -D], [x + TW, H + 1.0, -FB - g], ['rough', 'rough', 'conc', 'rough', 'rough', 'rough']);
  if (tank) {
    const tx = w * (0.3 + 0.4 * r()), tz = -FB - 2.2 - r() * 3;
    box([tx - 0.7, H + 0.16, tz - 0.6], [tx + 0.7, H + 0.5, tz + 0.6], 'iron');
    mesh(new THREE.CylinderGeometry(0.52, 0.52, 1.5, 32).rotateZ(Math.PI / 2), 'steel', at(tx, H + 1.05, tz));
    for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.52, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2).rotateZ(-s * Math.PI / 2).scale(0.25, 1, 1), 'steel', at(tx + s * 0.75, H + 1.05, tz));
    if (r() < 0.6) {
      // solar water heater: a tilted rack of glass tubes under a small tank
      const sx = w * 0.5, sz = -D + 1.6;
      mesh(new THREE.CylinderGeometry(0.2, 0.2, Math.min(w - 0.6, 2.0), 20).rotateZ(Math.PI / 2), 'steel', at(sx, H + 1.35, sz - 0.4));
      for (let k = 0; k < 12; k++) mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.6, 8), 'glassG', at(sx - 0.8 + k * 0.145, H + 0.75, sz + 0.1, 0, 0.75));
    }
  }
  return { Mh, stat, pieces, H, w, D };
}

// static parts of many houses merged into one mesh per material
export function mergeStatic(MS, list) {
  const all = new Map();
  for (const h of list) for (const [k, gs] of h.stat) { if (!all.has(k)) all.set(k, []); all.get(k).push(...gs); }
  const G = new THREE.Group();
  for (const [k, gs] of all) {
    const m = new THREE.Mesh(mergeGeometries(gs), matOf(MS, k)); m.castShadow = m.receiveShadow = true; G.add(m);
  }
  return G;
}

export function matOf(MS, k) {
  const m = /^(facade|sign|cloth|goods)(\d+)$/.exec(k);
  return m ? MS[m[1]][+m[2]] : MS[k];
}

// a piece → one mesh with a material per group
export function pieceMesh(MS, p) {
  const keys = [], gs = [];
  for (const { g, keys: ks } of p.parts) {
    if (!g.groups.length) { gs.push(g); keys.push(ks[0]); continue; }
    for (const gr of g.groups) {
      const s = new THREE.BufferGeometry();
      for (const a of ['position', 'normal', 'uv']) { const A = g.attributes[a]; s.setAttribute(a, new THREE.BufferAttribute(A.array.slice(gr.start * A.itemSize, (gr.start + gr.count) * A.itemSize), A.itemSize)); }
      gs.push(s); keys.push(ks[gr.materialIndex]);
    }
  }
  // same material → one group
  const by = new Map(); gs.forEach((g, i) => { if (!by.has(keys[i])) by.set(keys[i], []); by.get(keys[i]).push(g); });
  const ks = [...by.keys()], merged = mergeGeometries(ks.map((k) => mergeGeometries(by.get(k))), true);
  const m = new THREE.Mesh(merged, ks.map((k) => matOf(MS, k))); m.castShadow = m.receiveShadow = true;
  return m;
}
