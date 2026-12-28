// Looking back from interstellar space: a field of stars, and one of them, small and slightly yellow, is the Sun. opt.x, opt.y = where it ends in the frame (0..1), used by the label.
import { fov, lerp, rng } from 'lib/cam.js';
import { sky } from 'lib/space.js';
export async function build({ THREE, renderer, W, H, dur, opt }) {
  const { x = .60, y = .43 } = opt, scene = new THREE.Scene(), s = await sky(renderer, { glow: .22, stars: .8, rot: opt.rot ?? [2.1, 2.7, .4] }); scene.add(s); const cam = new THREE.PerspectiveCamera(fov(45), W / H, .05, 6000), ty = Math.tan(cam.fov * Math.PI / 360), tx = ty * W / H;
  const sun = new THREE.Vector3((x * 2 - 1) * tx, (1 - y * 2) * ty, -1).multiplyScalar(300), R = rng(77), N = 1500, A = new Float32Array(N * 3), C = new Float32Array(N * 4);
  for (let i = 0; i < N; i++) { const d = 60 + Math.pow(R(), .6) * 900, k = R(), m = Math.pow(R(), 6) * 2.4 + .16; let p; do { p = [(R() * 2 - 1) * tx * 1.15 * d, (R() * 2 - 1) * ty * 1.15 * d, -d]; } while (Math.hypot(p[0] / d - sun.x / 300, p[1] / d - sun.y / 300) < .045); A.set(p, i * 3); C.set([lerp(1, .66, k) * m, lerp(.78, .80, k) * m, lerp(.56, 1.12, k) * m, 1.3 + 3.2 * Math.pow(R(), 7)], i * 4); }
  A.set(sun.toArray(), 0); C.set([5.2, 3.9, 1.9, 9.5], 0);
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(A, 3)); G.setAttribute('c', new THREE.BufferAttribute(C, 4));
  const P = new THREE.Points(G, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: { value: H / 1080 } }, vertexShader: 'attribute vec4 c; uniform float px; varying vec3 k; void main(){ k = c.rgb; gl_PointSize = max(c.a * px * 2.6, 1.5); gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 k; void main(){ float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(k * (exp(-r * r * 9.) + .08 * exp(-r * r * 2.) * smoothstep(1., .5, r)), 1.); }' })); P.frustumCulled = false; scene.add(P);
  const e = sun.clone().normalize(), dir = new THREE.Vector3();
  return { scene, camera: cam, update(t) { const q = 1 - t / dur; cam.position.set(-7.5 * q, 1.4 * q, -26 * q); cam.quaternion.setFromUnitVectors(e, dir.copy(sun).sub(cam.position).normalize()); cam.updateMatrixWorld(); s.position.copy(cam.position); }, grade: () => ({ exposure: 1.5, bloom: .10, streak: .03, vignette: .24, distortion: 0 }) };
}
