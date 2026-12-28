
// The groove that holds the greeting. A light starts with the first word (opt.v0 seconds) and runs along it as fast as the voice, brighter where the voice is louder: the sentence draws its own wave.
import { operator, sm, clamp } from 'lib/cam.js';
import { studio } from 'lib/space.js';
import { grooves, dust, loud, V, DUR } from 'lib/ranh.js';
export async function build({ THREE, renderer, dur, opt }) {
  const scene = new THREE.Scene(), { mesh, uni } = grooves({ x0: -30, x1: 72, rows: 26 }); const d = dust(90, 3, [-14, 46], [-16, 7]); d.geometry.attributes.normal.copy(d.geometry.attributes.position); d.geometry.normalizeNormals(); scene.add(mesh, d); const v0 = opt.v0 ?? .85;
  scene.environment = studio(renderer, [[-3, 1.5, -8, 9, 1.1, .50, .42, .40], [7, 2.2, -5, 2, 1.4, .30, .40, .62], [0, 8, 0, 4, 4, .05, .06, .08]]); scene.environmentIntensity = .75;
  const key = new THREE.DirectionalLight(0xffc27a, .55); key.position.set(-3, 1.5, -5); scene.add(key);
  const p = new THREE.PointLight(0xffa850, 0, 15, 1.5); scene.add(p);
  const op = operator({ mm: [30, 27], eye: [[-3.6, 5.2, 9.4], [-2.6, 5.9, 10.6]], look: [[.2, -.3, -1.0], [-1.0, -.3, -1.2]], focus: [[0, -.2, 0], [-1, -.2, 0]], f: 4, unit: .06, roll: [-.05, .02], ease: .12 });
  const follow = s => { const w = .22, g = q => w * Math.log(1 + Math.exp(q / w)); return V * (g(s) - g(s - DUR)); };
  return { scene, camera: op.camera, update(t) { const s = t - v0, x = clamp(s, 0, DUR) * V, l = loud(s); uni.uX.value = s < 0 ? -9 : x; uni.uB.value = (.3 + 1.1 * l) * sm(0, .05, s) * (1 - sm(DUR - .05, DUR + .4, s)); uni.uAfter.value = .42; p.position.set(x, .45, 0); p.intensity = 13 * uni.uB.value; op.at(t / dur); op.camera.position.x += follow(s - .02); },
    grade: () => ({ ...op.lens(), exposure: 1.1, samples: opt.samples ?? 80, bloom: .13, bloomThreshold: .95, streak: 0, vignette: .3 }) };
}
