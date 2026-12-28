// Voyager, alone. The camera comes in along the bus and settles on the golden record, which stops right of centre so that a number fits on the left.
import { operator } from 'lib/cam.js';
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
export async function build({ THREE, renderer, dur, opt }) {
  const scene = new THREE.Scene(), v = voyager(), s = await sky(renderer, { glow: .085, stars: 1.1, rot: [.5, 1.9, .9] }); mount(THREE, v); scene.add(s, v);
  scene.environment = studio(renderer, [[-6, 5, -4, 7, 5, 9, 7.2, 5], [3.6, 1.6, 7.5, 3.4, 7, 3.4, 2.7, 1.9], [6.4, 1.0, 6.5, 3, 9, .5, .42, .34], [0, -7, 2, 9, 3, .16, .22, .4], [-5, 1, 7, 3, 6, .22, .25, .32]]); scene.environmentIntensity = .8;
  const key = new THREE.DirectionalLight(0xffe6c8, 9); key.position.set(-6, 5.2, 2.4); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); key.shadow.bias = -.0004; key.shadow.normalBias = .006; scene.add(key);
  const rim = new THREE.DirectionalLight(0x7fa8ff, 2.4); rim.position.set(5, 1, -6); scene.add(rim);
  const op = operator({ mm: [35, 50], eye: [[-3.3, -1.25, 4.9], [-1.35, -.55, 2.7], [-.23, -.10, 1.67]], look: [[.25, .5, .1], [.02, .14, .55], [-.128, -.012, .87]], focus: [[0, 0, .87], [0, 0, .87]], f: 2.2, roll: [-.09, .02], ease: .16 });
  return { scene, camera: op.camera, update(t) { v.rotation.set(.05 + t * .004, t * .012, .10); op.at(t / dur); s.position.copy(op.camera.position); }, grade: () => ({ ...op.lens(), exposure: 1.6, samples: opt.samples ?? 64, bloom: .05, streak: .05, vignette: .22 }) };
}
