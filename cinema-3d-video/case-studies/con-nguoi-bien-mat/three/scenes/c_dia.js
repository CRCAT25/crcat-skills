
// The gold record turning under a raking light. opt.close: nearer, and a light runs along one groove: one sentence takes 0.69 of a turn at 16 2/3 rpm.
import { operator, sm, clamp, rng } from 'lib/cam.js';
import { studio } from 'lib/space.js';
import { disc, groove, R } from 'lib/dia.js';
export async function build({ THREE, renderer, dur, opt }) {
  const scene = new THREE.Scene(), { group } = disc(renderer), near = opt.close; scene.add(group);
  scene.environment = studio(renderer, [[-5, 2.6, -6, 6, 2.2, 3.4, 2.6, 1.75], [6, 3.4, -3, 1.6, 6, 1.2, 1.5, 2.2], [0, 8, 1, 5, 5, .20, .19, .20], [4, 1.2, 7, 5, 1.2, .55, .40, .24]]); scene.environmentIntensity = near ? .24 : .75;
  const L = (c, k, p) => { const l = new THREE.DirectionalLight(c, k); l.position.set(...p); scene.add(l); return l; }, key = L(0xffdcb0, 4.4, [-3.2, 1.5, -4]); L(0x9fbcff, near ? .8 : 2.2, [4.2, 1.7, -2.4]);
  const g = groove(.1068, -2.45, .69 * Math.PI * 2, .00036), gm = g.mesh.material; if (near) group.add(g.mesh);
  gm.fragmentShader = gm.fragmentShader.replace('* w * b', '* w * b * smoothstep(0., .006, h) * smoothstep(1., .3, abs(length(q.xz) - .1068) / .00036)');      // soft tip and sides: a hard edge breaks up in the out-of-focus part
  const px = new Uint8Array(32 * 32 * 4).map((_, i) => i % 4 < 3 ? 255 : 255 * Math.exp(-5 * ((((i >> 2) % 32) / 15.5 - 1) ** 2 + ((i >> 7) / 15.5 - 1) ** 2))), dot = new THREE.DataTexture(px, 32, 32); dot.magFilter = dot.minFilter = THREE.LinearFilter; dot.needsUpdate = true;
  const r = rng(5), pts = new Float32Array(240 * 3).map((_, i) => (r() - .5) * (i % 3 === 1 ? .22 : .7) + (i % 3 === 1 ? .10 : 0)), dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(pts, 3));
  const dust = new THREE.Points(dg, new THREE.PointsMaterial({ map: dot, size: .0008, color: 0xffd9a8, transparent: true, opacity: .5, depthWrite: false, blending: THREE.AdditiveBlending })); scene.add(dust);
  const op = near
    ? operator({ mm: [44, 50], eye: [[.075, .235, .275], [.045, .225, .235]], look: [[.004, 0, .012], [.0, 0, .016]], focus: [[0, 0, .06], [0, 0, .06]], f: 4, near: .005, roll: [.05, .02], ease: .2 })
    : operator({ mm: [58, 46], eye: [[.150, .052, .225], [.050, .110, .315], [-.012, .165, .365]], look: [[.045, 0, .040], [.0, .004, .010], [-.062, .0, .004]], focus: [[.05, 0, .05], [0, 0, .035], [0, 0, .02]], f: 6.3, near: .005, roll: [-.05, 0], ease: .2 });
  return { scene, camera: op.camera, update(t) { group.rotation.y = (near ? .35 : .55) - t * .5; dust.position.y = t * .004; key.intensity = near ? 1.1 : 4.4 * sm(-.3, .5, t); if (near) g.set(clamp((t - (opt.k ?? .2)) / 1.15, 0, 1), sm(0, .1, t - (opt.k ?? .2)) * 2.6); op.at(t / dur); },
    grade: () => ({ ...op.lens(), exposure: near ? .9 : 1.0, samples: opt.samples ?? (near ? 224 : 96), bloom: .09, bloomThreshold: 1.1, streak: .06, vignette: .3 }) };
}
