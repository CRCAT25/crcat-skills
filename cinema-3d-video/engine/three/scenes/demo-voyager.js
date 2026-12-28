// Voyager, a million years out. 50 mm slides along the bus, focus settles on the record. opt.end = where the push stops.
import { operator } from 'lib/cam.js';
import { sky, studio } from 'lib/space.js';
import { voyager } from 'lib/voyager.js';
export async function build({ THREE, renderer, dur }) {
  const scene = new THREE.Scene(), v = voyager(), s = await sky(renderer, { glow: .085, stars: 1.1, rot: [.5, 1.9, .9] }); scene.add(s, v);
  scene.environment = studio(renderer, [[-6, 5, -4, 7, 5, 9, 7.2, 5], [3.6, 1.6, 7.5, 3.4, 7, 3.4, 2.7, 1.9], [6.4, 1.0, 6.5, 3, 9, .5, .42, .34], [0, -7, 2, 9, 3, .16, .22, .4], [-5, 1, 7, 3, 6, .22, .25, .32]]); scene.environmentIntensity = .8;
  const key = new THREE.DirectionalLight(0xffe6c8, 9); key.position.set(-6, 5.2, 2.4); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); Object.assign(key.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); key.shadow.bias = -.0004; key.shadow.normalBias = .006; scene.add(key);
  const rim = new THREE.DirectionalLight(0x7fa8ff, 2.4); rim.position.set(5, 1, -6); scene.add(rim);
  const op = operator({ mm: [35, 50], eye: [[-3.9, -1.35, 5.4], [-1.5, -.55, 3.0], [-.34, -.10, 1.62]], look: [[.35, .55, 0], [.1, .16, .5], [.02, .0, .87]], focus: [[0, 0, .87], [0, 0, .87]], f: 2.0, roll: [-.10, .02], ease: .1 });
  return { scene, camera: op.camera, update(t) { v.rotation.set(.05 + t * .004, t * .012, .10); op.at(t / dur); s.position.copy(op.camera.position); }, grade: () => ({ ...op.lens(), exposure: 1.6, samples: 80, bloom: .05, streak: .05, vignette: .22 }) };
}
