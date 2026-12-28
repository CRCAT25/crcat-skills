// A billion years of drifting: the ship hardly moves, the whole galaxy turns behind it, faster and faster, and the stars nearby slide past.
import { fov, lerp, rng, sm } from 'lib/cam.js';
import { sky, studio } from 'lib/space.js';
import { voyager } from 'lib/voyager.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
// truss between the bus and a ring on the back of the dish: ten struts in pairs, every end in a fitting; a hub closes the middle of the dish
function mount(THREE, v) {
  const M = v.userData.M, P = (i, r, y) => { const a = i / 10 * Math.PI * 2; return new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r); }, up = new THREE.Vector3(0, 1, 0), alu = [], back = [];
  const cyl = (a, b, r0, r1, n = 20) => { const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), n); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, d.clone().normalize())); const c = a.clone().add(b).multiplyScalar(.5); return g.translate(c.x, c.y, c.z); };
  v.children[v.children.findIndex(o => o.geometry?.type === 'SphereGeometry') - 1].visible = false;
  const R = .70, y = .62 + R * R / 4.96 - .035;
  for (let i = 0; i < 10; i += 2) {
    const a = P(i, .80, .235); alu.push(cyl(a, a.clone().setY(.262), .040, .036, 28)); a.y = .275; alu.push(new THREE.SphereGeometry(.026, 24, 16).translate(a.x, a.y, a.z));
    for (const s of [-1, 1]) { const b = P(i + s * .90, R - .004, y - .046), e = b.clone().sub(a).normalize(); alu.push(cyl(a, b, .0135, .0135), cyl(a, a.clone().addScaledVector(e, .07), .019, .019), cyl(b.clone().addScaledVector(e, -.06), b, .019, .019)); }
    const n = P(i + 1, 1, 0), q = P(i + 1, R, y - .046), g = new THREE.BoxGeometry(.17, .052, .046); g.rotateY(Math.PI / 2 - Math.atan2(n.z, n.x)); g.translate(q.x, q.y, q.z); alu.push(g);
  }
  back.push(new THREE.TorusGeometry(R, .020, 20, 160).rotateX(Math.PI / 2).translate(0, y - .012, 0));
  const hub = [[0, .535], [.215, .535], [.225, .541], [.225, .572], [.262, .576], [.270, .582], [.270, .612]].map(q => new THREE.Vector2(...q));
  for (const [g, m] of [[mergeGeometries(alu), M.alu], [mergeGeometries(back), M.back], [new THREE.LatheGeometry(hub, 96), M.back]]) { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; v.add(o); }
}
export async function build({ THREE, renderer, W, H, dur, opt }) {
  const scene = new THREE.Scene(), v = voyager(), s = await sky(renderer, { glow: .46, stars: 1.0, rot: [0, 0, 0] }), holder = new THREE.Group(); holder.add(s); holder.rotation.set(1.15, .35, .95); scene.add(holder, v); mount(THREE, v);
  scene.environment = studio(renderer, [[-6, 5, -4, 7, 5, 5, 4.4, 3.8], [3.6, 1.6, 7.5, 3.4, 7, .5, .5, .6], [0, -7, 2, 9, 3, .10, .14, .26]]); scene.environmentIntensity = 1.1;
  const key = new THREE.DirectionalLight(0xe6ecff, 4.2); key.position.set(-6, 3.6, .8); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); key.shadow.bias = -.0004; scene.add(key);
  const R = rng(12), N = 700, A = new Float32Array(N * 3), C = new Float32Array(N * 4); for (let i = 0; i < N; i++) { A.set([(R() - .5) * 260, (R() - .5) * 130, -40 - R() * 180], i * 3); const k = R(), m = Math.pow(R(), 5) * 3.2 + .22; C.set([lerp(1, .68, k) * m, lerp(.80, .80, k) * m, lerp(.62, 1.1, k) * m, 1.3 + 2.6 * Math.pow(R(), 6)], i * 4); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(A, 3)); G.setAttribute('c', new THREE.BufferAttribute(C, 4)); const U = { D: { value: 0 }, px: { value: H / 1080 } };
  const near = new THREE.Points(G, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U, vertexShader: 'attribute vec4 c; uniform float D, px; varying vec3 k; void main(){ vec3 p = position; p.x = mod(p.x + D + 130., 260.) - 130.; float e = smoothstep(130., 108., abs(p.x)); k = c.rgb * e; gl_PointSize = max(c.a * px * 1.9, 1.4); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); }', fragmentShader: 'varying vec3 k; void main(){ float r = length(gl_PointCoord - .5) * 2.; gl_FragColor = vec4(k * exp(-r * r * 5.) * smoothstep(1., .7, r), 1.); }' })); near.frustumCulled = false; scene.add(near);
  const cam = new THREE.PerspectiveCamera(fov(40), W / H, .05, 6000);
  return { scene, camera: cam, update(t) { const k = t / dur, a = Math.pow(k, 2.1); U.D.value = 5 + 62 * a; s.rotation.set(.10 * a, .95 * a, .22 * a); cam.position.set(lerp(1.6, -.6, k), lerp(-1.3, -.7, k), lerp(14.6, 17.0, k)); cam.lookAt(lerp(1.9, 1.5, k), .15, 0); cam.updateMatrixWorld(); v.rotation.set(.35 + .5 * a + t * .02, -.55 + .9 * a, .42 + .06 * t); holder.position.copy(cam.position); },
    grade: () => ({ exposure: 1.5, samples: opt.samples ?? 24, bloom: .06, vignette: .24 }) };
}
