// Vietnam at night from orbit, looking north. The plants round Ho Chi Minh City trip; the rest of the grid takes the load, burns too bright, stutters, then the dark rolls north to Hanoi.
import { operator } from 'lib/cam.js';
import { sky } from 'lib/space.js';
import { earth, ll } from 'lib/earth.js';
import { names } from 'lib/nhan.js';
const POWER = /* glsl */ `
uniform vec4 K; uniform vec3 PA;
float power(vec3 n){
  vec3 p = n * 60. + (vec3(vn(n * 90.), vn(n * 90. + 9.), vn(n * 90. + 23.)) - .5) * 1.6, i = floor(p), c0 = i; float b = 9., o = 0.;
  for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { vec3 c = i + vec3(x, y, z), r = c + h3(c) - p; float d = dot(r, r); if (d < b) { b = d; o = h1(c + 5.); c0 = c; } }
  float dA = distance(normalize(c0 + h3(c0)), PA) * 57.3, inA = step(dA, 1.9 + o * .9), load = (1. - inA) * smoothstep(13., 3., dA);
  float off = inA > .5 ? K.x + dA * .05 + o * .12 : K.w + max(dA - 2.2, 0.) * .050 + o * .15;
  float s = .55 + load * (1.0 * smoothstep(K.y, K.y + .45, T) + 1.3 * smoothstep(K.z - .5, K.z + .1, T));
  s *= 1. - .62 * load * smoothstep(K.z - .1, K.w, T) * step(.45, fract(T * (9. + o * 4.) + o * 7.));
  float a = T - off; if (a < 0.) return s; if (a < .20) return s * step(.5, fract(a * 11. + o * 9.)) * (1. - a / .20) * .7; return 0.;
}`;
export async function build({ THREE, renderer, W, H, dur, opt }) {
  const { k1 = .25, k2 = 1.25, k3 = 2.64, k4 = 3.36 } = opt, scene = new THREE.Scene(), s = await sky(renderer, { glow: .10, stars: .9, rot: [1.1, .4, .3] });
  const e = await earth(renderer, { moon: [-.45, .62, -.5], power: POWER, uni: { K: { value: new THREE.Vector4(k1 + .46, k2, k3, k4) }, PA: { value: new THREE.Vector3(...ll(10.9, 106.8)) } },
    clear: [14.0, 106.6, 9.5], storms: [[13.0, 115.2], [19.0, 98.6], [6.0, 102.4]], dots: [[16.83, 112.33, .5], [16.53, 111.61, .35], [8.645, 111.92, .5], [11.43, 114.33, .4], [9.55, 112.89, .35], [10.22, 103.96, .6], [8.68, 106.6, .5], [20.13, 107.73, .3]] });
  scene.add(s, e.group);
  const up = new THREE.Vector3(...ll(9, 107)).normalize(), C = opt.cam ?? { mm: [38, 39], eye: [[-1.4, 110.6, 1450], [-.4, 110, 1370]], look: [[13.7, 110.2], [14.2, 110]], roll: [.025, 0], up: [9, 109] },
    op = operator({ mm: C.mm, eye: C.eye.map(p => ll(...p)), look: C.look.map(p => ll(...p, 0)), up: C.up ? ll(...C.up) : up.toArray(), near: .002, ease: .04, roll: C.roll });
  const tn = opt.names ?? .3, N = (text, p, dx, dy, side, size = .027) => ({ text, at: ll(...p, 2), dx, dy, side, size, t: tn });
  const L = await names(THREE, opt.labels ? opt.labels.map(l => N(...l)) : [N('Quần đảo Hoàng Sa (Việt Nam)', [16.6, 112.0], .035, .085), N('Quần đảo Trường Sa (Việt Nam)', [9.6, 113.1], .035, -.085), N('Phú Quốc', [10.22, 103.96], -.03, -.10, 'l'),
    N('Hà Nội', [21.03, 105.85], .03, .10), N('TP.HCM', [10.78, 106.7], .03, -.12)], 1.5);
  scene.add(L.group);
  return { scene, camera: op.camera, update(t) { op.at(t / dur); const c = op.camera; c.aspect = W / H; c.updateProjectionMatrix(); c.updateMatrixWorld(); e.set(t); s.position.copy(c.position); L.set(c, t); },
    grade: () => ({ exposure: 1.6, bloom: .075, radius: .55, vignette: .16, distortion: .01, halation: .06 }) };
}
