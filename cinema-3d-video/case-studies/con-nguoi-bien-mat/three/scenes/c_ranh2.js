
// The same groove later, seen across the grooves: one sweep of sunlight passes as the ship turns, then only the sentence keeps a faint light in the dark.
import { operator, sm } from 'lib/cam.js';
import { sky, studio } from 'lib/space.js';
import { grooves, dust, V, DUR } from 'lib/ranh.js';
export async function build({ THREE, renderer, dur, opt }) {
  const scene = new THREE.Scene(), { mesh, uni } = grooves({ x0: -20, x1: 70, rows: 24 }); const d = dust(60, 8, [-6, 40], [-18, 8]); d.geometry.attributes.normal.copy(d.geometry.attributes.position); d.geometry.normalizeNormals(); scene.add(mesh, d); const s = await sky(renderer, { glow: .30, stars: 1.2, rot: [.35, 2.3, .5] }); scene.add(s);
  scene.environment = studio(renderer, [[-3, .9, -8, 9, 1.0, .62, .66, .80], [4, 1.6, -9, 5, 1.6, .55, .38, .20]]); scene.environmentIntensity = 1.15;
  const key = new THREE.DirectionalLight(0xffc27a, 0); scene.add(key);
  uni.uX.value = DUR * V + 30; uni.uB.value = 0;
  const op = operator({ mm: [40, 36], eye: [[10, 2.6, 7.2], [17, 2.2, 6.6]], look: [[17.5, .35, -3], [21.5, .75, -6]], focus: [[14, -.2, 0], [18.5, -.2, 0]], f: 4, unit: .06, roll: [.05, -.02], ease: .12 });
  return { scene, camera: op.camera, update(t) { const k = t / dur, a = -1.25 + 2.5 * sm(-.1, 1.05, k); key.position.set(Math.sin(a) * 7, 1.15, -5 * Math.cos(a) - .6); key.intensity = 3.4 * sm(-.15, .25, k) * (1 - sm(.55, .88, k)); uni.uAfter.value = .30 + .22 * sm(.6, .9, k); scene.environmentIntensity = 1.15 * (1 - .75 * sm(.68, 1, k)); op.at(k); s.position.copy(op.camera.position); },
    grade: () => ({ ...op.lens(), exposure: 1.22, samples: opt.samples ?? 80, bloom: .12, bloomThreshold: .9, streak: .04, vignette: .34 }) };
}
