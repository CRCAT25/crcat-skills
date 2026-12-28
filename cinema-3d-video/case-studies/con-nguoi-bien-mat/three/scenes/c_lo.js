// Every reactor in service, seen from 9,000 km over the North Atlantic. Then the grid is gone: the cities die, the plants stop, and what is left of them is a dull red.
import { operator } from 'lib/cam.js';
import { sky } from 'lib/space.js';
import { earth, ll } from 'lib/earth.js';
import { plants } from 'lib/lo.js';
const POWER = /* glsl */ `
uniform vec2 K;
float power(vec3 n){ vec3 p = n * 34. + (vec3(vn(n * 60.), vn(n * 60. + 9.), vn(n * 60. + 23.)) - .5) * 1.6, i = floor(p); float b = 9., o = 0.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { vec3 c = i + vec3(x, y, z), r = c + h3(c) - p; float d = dot(r, r); if (d < b) { b = d; o = h1(c + 5.); } }
  float a = T - mix(K.x, K.y, o); if (a < 0.) return 1.; if (a < .18) return step(.5, fract(a * 12. + o * 9.)) * .7; return 0.; }`;
export async function build({ THREE, renderer, H, dur, opt }) {
  const { k1 = .95, k2 = 2.61, k3 = 3.37 } = opt, scene = new THREE.Scene(), s = await sky(renderer, { glow: .09, stars: .9, rot: [.4, 2.0, .8] });
  const e = await earth(renderer, { moon: [.1, .75, .65], cloud: .8, glint: .3, power: POWER, uni: { K: { value: new THREE.Vector2(k2 + .05, k2 + .62) } } }), [G, n] = plants(THREE); scene.add(s, e.group);
  const U = { T: { value: 0 }, K: { value: new THREE.Vector3(k1, k2, k3) }, px: { value: H / 1080 } };
  const dots = new THREE.Points(G, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U,
    vertexShader: `attribute vec2 a; uniform vec3 K; uniform float T, px; varying vec3 c; varying float on; void main(){
      float t0 = K.x - .55 + a.x * 1.35, u = T - t0, stop = smoothstep(K.z - .1 + a.y * .25, K.z + .3 + a.y * .25, T), f = max(dot(normalize(position), normalize(cameraPosition)), 0.);
      on = step(0., u) * smoothstep(.0, .22, f); float pop = 1. + 2.2 * exp(-u * 7.); vec3 hot = vec3(.55, .80, 1.) * 5.5 * pop, red = vec3(1., .16, .03) * 1.7 * (1. + .25 * sin(T * 5. + a.y * 30.)); c = mix(hot, red, stop);
      gl_PointSize = px * mix(13.5, 12., stop) * (1. + .5 * exp(-u * 7.)); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: 'varying vec3 c; varying float on; void main(){ float r = length(gl_PointCoord - .5) * 2.; float k = exp(-r * r * 26.) + .10 * exp(-r * r * 4.) * smoothstep(1., .6, r); gl_FragColor = vec4(c * k * on, 1.); }' }));
  dots.renderOrder = 5; dots.frustumCulled = false; scene.add(dots);
  const op = operator({ mm: [40, 41], eye: [ll(30, -44, 8600), ll(31.5, -34, 8300)], look: [ll(37, -42, 0), ll(38, -35, 0)], up: ll(89, 0), near: .05, ease: .04 });
  return { scene, camera: op.camera, n, update(t) { U.T.value = t; op.at(t / dur); e.set(t); s.position.copy(op.camera.position); }, grade: () => ({ exposure: 1.55, bloom: .09, radius: .6, vignette: .18, distortion: .01, halation: .06 }) };
}
