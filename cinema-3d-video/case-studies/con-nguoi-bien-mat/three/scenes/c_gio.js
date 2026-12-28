// Where a plant does not hold, the wind takes what comes out of it: 2,800 tracers followed through a wind field with four lows, 400,000 specks riding on them.
import { operator, rng } from 'lib/cam.js';
import { sky } from 'lib/space.js';
import { earth, ll } from 'lib/earth.js';
import { plants } from 'lib/lo.js';
const OUT = [[54.03, -2.91], [49.54, -1.88], [45.26, -.69], [44.33, 4.73], [51.32, 4.26], [39.81, -5.70], [48.52, 3.52], [47.55, 8.23], [57.26, 12.11], [49.09, 16.15], [46.57, 18.85], [43.75, 23.77], [51.33, 25.89], [59.85, 29.05], [51.67, 35.61], [47.51, 34.59]];
const LOW = [[56, 3, 8, 1.7], [47, 22, 7, 1.5], [62, 24, 8, -1.2], [41, 10, 7, 1.3], [53, 41, 9, 1.6]], ST = 120, TR = 170, PP = 150;
const wind = (la, lo) => { let u = .8 + .4 * Math.cos((la - 50) / 9), v = .42 * Math.sin(lo / 8 + la * .08); for (const [a, b, r, s] of LOW) { const x = (lo - b) * .64, y = la - a, d = Math.hypot(x, y) / r, k = s * 2.1 * Math.exp(-d * d); u -= y / r * k; v += x / r * k; } return [u / .64, v]; };
function paths(THREE) {
  const R = rng(41), D = new Float32Array(ST * TR * OUT.length * 4); let o = 0;
  OUT.forEach(([a, b], p) => { for (let j = 0; j < TR; j++) { let la = a, lo = b, w = 0, q = 0; const s = .9 + .2 * R(); for (let i = 0; i < ST; i++) { const [u, v] = wind(la, lo), h = 14 + 30 * (1 - Math.exp(-i / 25)) * (.6 + .8 * R() * .2); D.set(ll(la, lo, h), o); D[o + 3] = p + .9 * Math.min(1, Math.max(0, (75 - la) / 10)); o += 4; w = w * .94 + (R() - .5) * .62; q = q * .94 + (R() - .5) * .62; la += (v * s + w * .55) * .36; lo += (u * s + q * .55 / .64) * .36; } } });
  const X = new THREE.DataTexture(D, ST, TR * OUT.length, THREE.RGBAFormat, THREE.FloatType); X.needsUpdate = true; return X;
}
export async function build({ THREE, renderer, H, dur, opt }) {
  const { k1 = .35 } = opt, scene = new THREE.Scene(), s = await sky(renderer, { glow: .09, stars: .9, rot: [.4, 2.0, .8] });
  const e = await earth(renderer, { off: [-9, -8], moon: [.75, .62, .25], cloud: .75, glint: .5 }), [G] = plants(THREE); scene.add(s, e.group);
  const U = { T: { value: 0 }, k: { value: k1 }, px: { value: H / 1080 }, D: { value: paths(THREE) } }, N = TR * OUT.length * PP, I = new Float32Array(N * 3), R = rng(8);
  for (let i = 0; i < N; i++) { I[i * 3] = (Math.floor(i / PP) + .5) / (TR * OUT.length); I[i * 3 + 1] = (i % PP + R()) / PP; I[i * 3 + 2] = R(); }
  const F = new THREE.BufferGeometry(); F.setAttribute('position', new THREE.BufferAttribute(I, 3));
  const ash = new THREE.Points(F, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U,
    vertexShader: `uniform sampler2D D; uniform float T, k, px; varying vec4 c; float h(float x){ return fract(sin(x * 91.7) * 4375.5); } float n1(float x){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h(i), h(i + 1.), f); }
      void main(){ float age = (T - k + .55) * 46. - position.y * ${ST}.; if (age > 0.) age = mod(age, ${ST}.); float i = clamp(age, 0., ${ST - 1}.), f = floor(i); vec4 a = texture2D(D, vec2((f + .5) / ${ST}., position.x)), b = texture2D(D, vec2((min(f + 1., ${ST - 1}.) + .5) / ${ST}., position.x)); vec3 p = mix(a.xyz, b.xyz, i - f);
      float u = i / ${ST}., puff = smoothstep(.22, .85, n1(position.y * 26. + floor(a.w) * 13.7) * .7 + .3 * n1(position.y * 90. + floor(a.w) * 3.1)), face = smoothstep(.12, .62, dot(normalize(p), normalize(cameraPosition - p))) * fract(a.w) / .9;
      vec3 hot = vec3(1., .36, .07) * 1.5, mid = vec3(1., .66, .32) * .62, old = vec3(.62, .60, .58) * .34; c.rgb = mix(mix(hot, mid, smoothstep(0., .16, u)), old, smoothstep(.12, .8, u)) * (.25 + 1.1 * puff) * face; c.a = age > 0. && age < ${ST - 1}. ? .16 * (1. - smoothstep(.45, 1., u)) : 0.;
      gl_PointSize = px * mix(2.2, 4.6, smoothstep(0., .5, u)) * (.7 + .6 * position.z); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }`,
    fragmentShader: 'varying vec4 c; void main(){ float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(c.rgb * c.a * smoothstep(1., .1, r), 1.); }' }));
  ash.frustumCulled = false; ash.renderOrder = 6; scene.add(ash);
  const dots = new THREE.Points(G, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U,
    vertexShader: 'attribute vec2 a; uniform float T, px; varying vec3 c; void main(){ float f = max(dot(normalize(position), normalize(cameraPosition)), 0.); c = vec3(1., .16, .03) * 1.3 * (1. + .25 * sin(T * 5. + a.y * 30.)) * smoothstep(0., .22, f); gl_PointSize = px * 13.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec3 c; void main(){ float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(c * (exp(-r * r * 26.) + .08 * exp(-r * r * 4.) * smoothstep(1., .6, r)), 1.); }' }));
  dots.renderOrder = 5; dots.frustumCulled = false; scene.add(dots);
  const op = operator({ mm: [36, 38], eye: [ll(33, -6, 3900), ll(35, 1, 3500)], look: [ll(50, 13, 0), ll(51, 17, 0)], up: ll(80, 20), near: .03, ease: .04 });
  return { scene, camera: op.camera, update(t) { U.T.value = t; op.at(t / dur); e.set(t); s.position.copy(op.camera.position); }, grade: () => ({ exposure: 1.6, bloom: .09, radius: .6, vignette: .18, distortion: .01, halation: .05 }) };
}
