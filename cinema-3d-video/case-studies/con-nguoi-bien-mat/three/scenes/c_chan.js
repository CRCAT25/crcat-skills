// Leaving home: from the edge of the air above Florida, back past the Moon, back past Voyager, until the Earth is a small blue sickle.
import { fov, sm, lerp, glide, load } from 'lib/cam.js';
import { sky, studio } from 'lib/space.js';
import { ll } from 'lib/earth.js';
import { earthDay } from 'lib/earthday.js';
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
  const V3 = (a) => new THREE.Vector3(...a), scene = new THREE.Scene(), s = await sky(renderer, { glow: .10, stars: 1.1, rot: opt.rot ?? [1.9, .5, .4] }), cam = new THREE.PerspectiveCamera(fov(35), W / H, .02, 6000);
  const out = V3(ll(17, -58)).normalize(), side = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), out).normalize(), up = new THREE.Vector3().crossVectors(out, side).normalize(), at = (d, x, y) => out.clone().multiplyScalar(d).addScaledVector(side, x).addScaledVector(up, y);
  const sun = side.clone().multiplyScalar(-.80).addScaledVector(up, .42).addScaledVector(out, .16).normalize(), e = await earthDay(renderer, { sun: sun.toArray(), gain: 1 }); scene.add(s, e.group);
  const mt = await load('/assets/nasa/moon_4k.jpg', true, renderer); mt.anisotropy = 16; const moon = new THREE.Mesh(new THREE.SphereGeometry(.62, 192, 96), new THREE.ShaderMaterial({ uniforms: { m: { value: mt }, S: { value: sun } }, vertexShader: 'varying vec2 u; varying vec3 n; void main(){ u = uv; n = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform sampler2D m; uniform vec3 S; varying vec2 u; varying vec3 n; void main(){ vec3 c = texture2D(m, u).rgb; float l = max(dot(normalize(n), S), 0.); gl_FragColor = vec4(c * c * vec3(1., .98, .95) * pow(l, .7) * 1.5, 1.); }' })); moon.position.copy(at(8.6, 1.75, -.35)); moon.rotation.set(.2, 2.2, .1); scene.add(moon);
  const v = voyager(); mount(THREE, v); v.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), out.clone().negate().addScaledVector(side, .28).addScaledVector(up, .18).normalize()); v.rotateY(2.35); scene.add(v);
  scene.environment = studio(renderer, [[-6, 5, -4, 7, 5, 9, 7.2, 5], [3.6, 1.6, 7.5, 3.4, 7, 2.4, 1.9, 1.4], [0, -7, 2, 9, 3, .16, .22, .4], [-5, 1, 7, 3, 6, .22, .25, .32]]); scene.environmentIntensity = .55;
  const key = new THREE.DirectionalLight(0xfff5e8, 7); key.target = v; key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 26 }); key.shadow.bias = -.0006; scene.add(key);
  const from = V3(ll(9, -50)).normalize(), P = new THREE.Vector3(), L = new THREE.Vector3(), l0 = V3(ll(27, -96, 0)), l1 = at(0, 0, 0), q0 = new THREE.Quaternion();
  return { scene, camera: cam, update(t) {
    const k = t / dur, g = sm(0, 1, Math.pow(k, .92)) * .62 + glide(k, .3) * .38, r = Math.exp(lerp(Math.log(1.62), Math.log(57), g)), a = sm(0, .55, k);
    P.copy(from).lerp(out, a).normalize().multiplyScalar(r).addScaledVector(side, -.4 * sm(.4, 1, k)); L.copy(l0).lerp(l1, sm(.05, .6, k)).addScaledVector(side, -.25 * r * sm(.35, .9, k)).addScaledVector(up, -.045 * r * sm(.4, .95, k));
    cam.position.copy(P); cam.up.copy(up).applyAxisAngle(out, lerp(-.42, .06, sm(0, 1, k))); cam.lookAt(L); cam.updateMatrixWorld(); const q = 1 - Math.pow(1 - sm(2.15, 3.55, t), 1.6), f = L.clone().sub(P).normalize(), x = new THREE.Vector3().crossVectors(f, cam.up).normalize(), y = new THREE.Vector3().crossVectors(x, f); v.position.copy(P).addScaledVector(f, lerp(3.4, 7.6, q) + (t - 3) * .25).addScaledVector(x, lerp(-7.5, -2.35, q)).addScaledVector(y, lerp(-2.6, -.55, q)); key.position.copy(v.position).addScaledVector(sun, 12); s.position.copy(P); e.set(); },
    grade: (t) => ({ exposure: 1.35, bloom: .07, radius: .6, streak: .04, vignette: .2, samples: opt.samples ?? 24, distortion: .01 }) };
}
