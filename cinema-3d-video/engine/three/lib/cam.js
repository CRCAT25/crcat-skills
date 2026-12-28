// The camera operator. Lenses in millimetres (full frame), moves in metres, speed nearly constant so a cut lands mid-motion.
import * as THREE from 'three';
export const fov = (mm) => 2 * Math.atan(12 / mm) * 180 / Math.PI;                       // 24 mm = 53, 35 = 38, 50 = 27, 85 = 16, 135 = 10
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
// 0..1 at constant speed, with a soft start and end of length s (0 = pure linear). Integral of a trapezoid.
export const glide = (x, s = 0.12) => { x = clamp(x); if (s <= 0) return x; const v = 1 / (1 - s); if (x < s) return v * x * x / (2 * s); if (x > 1 - s) return 1 - v * (1 - x) * (1 - x) / (2 * s); return v * (x - s / 2); };
export const v3 = (a) => new THREE.Vector3(...a);
/** operator({mm, eye:[[..],[..]], look:[[..],[..]], focus:[[..],[..]]|null, f: 2.8, unit: metres per scene unit}) gives {camera, at(k), grade()}. Two or more points = a spline. */
export function operator(o) {
  const mm = [].concat(o.mm), c = new THREE.PerspectiveCamera(fov(mm[0]), o.aspect || 16 / 9, o.near || 0.01, o.far || 5000), path = (p) => p.length > 2 ? new THREE.CatmullRomCurve3(p.map(v3), false, 'centripetal') : { getPointAt: (k) => v3(p[0]).lerp(v3(p[p.length - 1]), k) };
  const E = path(o.eye), L = path(o.look), F = o.focus ? path(o.focus) : L, d = new THREE.Vector3(); let dist = 10, now = mm[0]; c.up.set(...(o.up || [0, 1, 0]));
  return { camera: c, at(x) { const k = glide(x, o.ease ?? 0.12), l = L.getPointAt(k); c.position.copy(E.getPointAt(k)); c.lookAt(l); if (o.roll) c.rotateZ(lerp(o.roll[0], o.roll[1], k)); now = lerp(mm[0], mm[mm.length - 1], k); c.fov = fov(now); c.getWorldDirection(d); dist = Math.max(0.01, F.getPointAt(k).sub(c.position).dot(d)); },
    lens: () => ({ aperture: o.f ? now / 1000 / o.f / 2 / (o.unit || 1) : 0, focus: dist }) };
}
export const load = async (url, srgb = true, renderer) => { const t = await new THREE.TextureLoader().loadAsync(url); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = renderer ? renderer.capabilities.getMaxAnisotropy() : 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
export const rng = (s) => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
