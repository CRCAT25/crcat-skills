// Earth by day, seen from orbit out to deep space. Radius 1 = 6371 km (scale and move the group freely). Ground = NASA Blue Marble, clouds = NASA Blue Marble clouds, both public domain.
import * as THREE from 'three';
import { load } from 'lib/cam.js';
const V = 'varying vec3 o, n, w; void main(){ o = normalize(position); n = normalize(mat3(modelMatrix) * position); vec4 q = modelMatrix * vec4(position, 1.); w = q.xyz; gl_Position = projectionMatrix * viewMatrix * q; }';
const N = `uniform sampler2D tD, tC; uniform vec3 S; uniform vec4 E; uniform float cl, gain; varying vec3 o, n, w;
float h1(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vn(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h1(i), h1(i + vec3(1,0,0)), f.x), mix(h1(i + vec3(0,1,0)), h1(i + vec3(1,1,0)), f.x), f.y), mix(mix(h1(i + vec3(0,0,1)), h1(i + vec3(1,0,1)), f.x), mix(h1(i + vec3(0,1,1)), h1(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
vec4 tex(sampler2D t, vec3 q){ q = normalize(q); vec2 g = vec2(atan(-q.z, q.x) / 6.2831853 + .5, asin(clamp(q.y, -1., 1.)) / 3.14159265 + .5), a = dFdx(g), b = dFdy(g); a.x -= floor(a.x + .5); b.x -= floor(b.x + .5); return textureGrad(t, g, a, b); }
float cloud(vec3 q){ float c = tex(tC, q).g; c = smoothstep(.0, .72, c) * cl; float d = fbm(q * 90. + fbm(q * 40.) * 2.); return clamp(c * (.62 + .76 * d) + (d - .5) * .5 * c * (1. - c), 0., 1.); }
vec3 beam(float m){ return smoothstep(-.06, .10, m) * exp(-vec3(.016, .052, .125) / (max(m, 0.) + .055)) * 1.06; }`;
/** earthDay(renderer, {sun:[x,y,z] towards the sun, cloud, gain}) -> {group, set(), U}. Turn group.rotation.y to choose the face; call set() each frame after moving or scaling the group. */
export async function earthDay(renderer, { sun = [1, .3, .4], cloud = 1, gain = 1 } = {}) {
  const [tD, tC] = await Promise.all([load('/assets/nasa/day_8k.jpg', true, renderer), load('/assets/nasa/clouds_4k.jpg', true, renderer)]); tD.anisotropy = tC.anisotropy = 16;
  const U = { tD: { value: tD }, tC: { value: tC }, S: { value: new THREE.Vector3(...sun).normalize() }, E: { value: new THREE.Vector4(0, 0, 0, 1) }, cl: { value: cloud }, gain: { value: gain } }, group = new THREE.Group(), ball = new THREE.SphereGeometry(1, 512, 256);
  const toObj = 'uniform mat4 modelMatrix; ';
  const ground = new THREE.Mesh(ball, new THREE.ShaderMaterial({ uniforms: U, vertexShader: V, fragmentShader: N + `
    varying vec3 so; void main(){ vec3 m = normalize(n), q = normalize(o), v = normalize(cameraPosition - w), c = tex(tD, q).rgb; float mu = dot(m, S), f = max(dot(m, v), 0.), sea = smoothstep(.0, .02, c.b - c.r * 1.25) * smoothstep(.30, .16, c.g);
      c = mix(c * vec3(1.10, 1.02, .92) * (.8 + .4 * fbm(q * 420.)), c * vec3(.45, .62, .80) + vec3(.0008, .003, .008), sea); vec3 L = beam(mu); float sh = cloud(q + so * .0035);
      vec3 b = c * L * max(mu, 0.) * 3.0 * (1. - .62 * sh); vec3 h = normalize(v + S); float hn = max(dot(m, h), 0.); b += sea * L * (pow(hn, 420.) * 1.6 + pow(hn, 60.) * .22) * (.03 + .97 * pow(1. - max(dot(v, h), 0.), 5.)) * 7. * (1. - sh);
      float a = pow(1. - f, 3.2); b = mix(b, vec3(.17, .36, .85) * L * (.35 + max(mu, 0.)) * .9, clamp(a * .85 + .07, 0., 1.)); gl_FragColor = vec4(b * gain, 1.); }` }));
  const veil = new THREE.Mesh(ball, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: U, vertexShader: V, fragmentShader: N + `
    varying vec3 so; void main(){ vec3 m = normalize(n), q = normalize(o), v = normalize(cameraPosition - w); float c = cloud(q), mu = dot(m, S), f = max(dot(m, v), 0.); if (c < .004) discard; float rel = clamp((c - cloud(q + so * .0022)) * .9, -.35, .4);
      vec3 L = beam(mu + .02), b = vec3(.86, .88, .90) * L * (max(mu, 0.) * .92 + .05) * 2.5 * (1. + rel) * (.72 + .28 * c); float a = pow(1. - f, 3.4); b = mix(b, vec3(.22, .42, .88) * L * (.35 + max(mu, 0.)) * .9, clamp(a * .75, 0., 1.)); gl_FragColor = vec4(b * gain, pow(c, .8) * .97); }` })); veil.scale.setScalar(1.0019); veil.renderOrder = 1;
  for (const k of [ground, veil]) { k.material.vertexShader = 'uniform vec3 S; varying vec3 so; ' + V.replace('gl_Position', 'so = normalize(transpose(mat3(modelMatrix)) * S); so = normalize(so - o * dot(so, o)); gl_Position'); }
  const air = new THREE.Mesh(new THREE.SphereGeometry(1.06, 256, 128), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U, vertexShader: V, fragmentShader: `uniform vec3 S; uniform vec4 E; uniform float gain; varying vec3 w;
    void main(){ vec3 c = (cameraPosition - E.xyz) / E.w, d = normalize(w - cameraPosition); vec3 p = c - d * dot(c, d); float r = length(p), h = max((r - 1.) * 6371., 0.); if (r < .996) discard; float mu = dot(p / r, S), day = smoothstep(-.20, .30, mu), g = exp(-h / 9.) * 1.0 + exp(-h / 26.) * .42 + exp(-h / 60.) * .05;
      vec3 k = mix(vec3(1.0, .34, .08) * .55, vec3(.20, .46, 1.) * 1.05, smoothstep(-.10, .20, mu)); float ph = 1. + 2.6 * pow(max(dot(d, S), 0.), 10.); gl_FragColor = vec4(k * g * day * ph * gain * smoothstep(1.06, 1.045, r) * smoothstep(.996, 1., r), 1.); }` })); air.renderOrder = 2;
  group.add(ground, veil, air); const c = new THREE.Vector3(), s = new THREE.Vector3();
  return { group, U, set() { group.updateMatrixWorld(true); c.setFromMatrixPosition(group.matrixWorld); s.setFromMatrixScale(group.matrixWorld); U.E.value.set(c.x, c.y, c.z, s.x); } };
}
