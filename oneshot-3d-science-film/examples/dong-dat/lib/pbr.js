// Photographed materials and skies (Poly Haven CC0, assets/ → ai-video-projects/assets/polyhaven).
//  tex/<id>/{diff,nor,arm}.jpg  2k scans: colour (sRGB), OpenGL normal, AO/roughness/metal packed in r/g/b
//  sky/<id>/bg.jpg + env_2k.hdr  the 8k sky photo (background) and the HDR it was tonemapped from (lighting)
// Geometry carries UVs in metres (boxUV), so a material's `size` is the metres one texture tile covers.
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';

const TL = new THREE.TextureLoader(), cache = new Map();
const load = (url, srgb) => {
  if (!cache.has(url)) cache.set(url, TL.loadAsync(url).then((t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16;
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    return t;
  }));
  return cache.get(url);
};
const tile = (t, size) => { const c = t.clone(); c.repeat.set(1 / size, 1 / size); c.needsUpdate = true; return c; };

// pbr('painted_worn_brick', { size: 2.5, tint: 0xffffff, rough: 1, nrm: 1 }) → MeshStandardMaterial
export async function pbr(id, { size = 2, tint = 0xffffff, rough = 1, nrm = 1, metal = 0, ao = 1, arm = true, env = null, envI = 1, side = THREE.FrontSide } = {}) {
  const base = `/assets/tex/${id}/`;
  const [d, n, a] = await Promise.all([load(base + 'diff.jpg', true), load(base + 'nor.jpg', false), arm ? load(base + 'arm.jpg', false).catch(() => null) : null]);
  const m = new THREE.MeshStandardMaterial({
    map: tile(d, size), normalMap: tile(n, size), normalScale: new THREE.Vector2(nrm, nrm), color: tint,
    roughness: rough, metalness: metal, envMap: env, envMapIntensity: envI, side,
  });
  if (a) { const A = tile(a, size); m.roughnessMap = A; m.aoMap = A; m.aoMapIntensity = ao; if (metal > 0) m.metalnessMap = A; }
  return m;
}

// box-projected UVs in metres from each vertex's position under `mat` (the piece's place in the intact building), so
// a wall cut into blocks reads as one continuous surface until it breaks apart
export function boxUV(g, mat = null, off = [0, 0, 0]) {
  const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(p.count * 2), v = new THREE.Vector3(), w = new THREE.Vector3();
  const nm = mat ? new THREE.Matrix3().getNormalMatrix(mat) : null;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); w.fromBufferAttribute(n, i);
    if (mat) { v.applyMatrix4(mat); w.applyMatrix3(nm).normalize(); }
    v.x += off[0]; v.y += off[1]; v.z += off[2];
    const ax = Math.abs(w.x), ay = Math.abs(w.y), az = Math.abs(w.z);
    if (ax >= ay && ax >= az) uv.set([w.x > 0 ? -v.z : v.z, v.y], i * 2);
    else if (ay >= az) uv.set([v.x, w.y > 0 ? -v.z : v.z], i * 2);
    else uv.set([w.z > 0 ? v.x : -v.x, v.y], i * 2);
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

// sky: the 8k photo behind everything, its HDR (PMREM) for image-based light; the sun found as the brightest texel.
// rot (radians about y) turns both so the sun can be put where the shot needs it; aim: [x, z] picks rot so the sun
// stands in that compass direction (its height is the photo's).
export async function sky(renderer, scene, id, { rot = 0, aim = null, bgI = 1, envI = 1 } = {}) {
  const base = `/assets/sky/${id}/`;
  const hl = new HDRLoader(); hl.setDataType(THREE.FloatType);
  const [bg, hdr] = await Promise.all([load(base + 'bg.jpg', true), hl.loadAsync(base + 'env_2k.hdr')]);
  bg.mapping = THREE.EquirectangularReflectionMapping; bg.wrapS = THREE.RepeatWrapping; bg.wrapT = THREE.ClampToEdgeWrapping; bg.anisotropy = 16;
  bg.generateMipmaps = true; bg.minFilter = THREE.LinearMipmapLinearFilter;
  hdr.mapping = THREE.EquirectangularReflectionMapping;
  // brightest texel → sun direction (rows run top to bottom; u = 0.5 looks down +x like three's equirect lookup)
  const { data, width: w, height: h } = hdr.image;
  let best = -1, bi = 0;
  for (let i = 0; i < w * h; i++) { const l = data[i * 4] + data[i * 4 + 1] + data[i * 4 + 2]; if (l > best) { best = l; bi = i; } }
  const x = bi % w, y = Math.floor(bi / w), el = (0.5 - (y + 0.5) / h) * Math.PI, ph = ((x + 0.5) / w - 0.5) * 2 * Math.PI;
  const sun = new THREE.Vector3(Math.cos(ph) * Math.cos(el), Math.sin(el), Math.sin(ph) * Math.cos(el));
  // three looks the background up along R(−rot)·d, so the texel at s0 shows in world direction R(+rot)·s0
  if (aim) rot = Math.atan2(sun.z, sun.x) - Math.atan2(aim[1], aim[0]);
  sun.applyAxisAngle(new THREE.Vector3(0, 1, 0), rot);
  const pm = new THREE.PMREMGenerator(renderer), env = pm.fromEquirectangular(hdr).texture; pm.dispose(); hdr.dispose();
  scene.background = bg; scene.backgroundIntensity = bgI; scene.backgroundRotation.set(0, rot, 0);
  scene.environment = env; scene.environmentIntensity = envI; scene.environmentRotation.set(0, rot, 0);
  return { bg, env, sun, rot, peak: best / 3 };
}
