// The first night: from 430 km up, over the sea off Ho Chi Minh City, looking north along Vietnam. The grid dies patch by patch until only lightning is left.
import { operator } from 'lib/cam.js';
import { sky } from 'lib/space.js';
import { earth, ll } from 'lib/earth.js';
export async function build({ THREE, renderer, dur }) {
  const scene = new THREE.Scene(), s = await sky(renderer, { glow: .10, stars: .9, rot: [1.1, .4, .3] }), e = await earth(renderer, { off: [dur * .22, dur * .86], moon: [-.45, .62, -.5], storms: [[13.2, 111.5], [17.5, 101.2], [20.2, 113.2], [9.4, 103.0]] }); scene.add(s, e.group);
  const up = new THREE.Vector3(...ll(8, 107)).normalize(), op = operator({ mm: [28, 30], eye: [ll(5.0, 109.4, 430), ll(6.8, 108.7, 410)], look: [ll(17.6, 106.6, 0), ll(18.4, 106.3, 0)], up: up.toArray(), near: .002, ease: .05, roll: [.05, -.01] });
  return { scene, camera: op.camera, update(t) { op.at(t / dur); e.set(t); s.position.copy(op.camera.position); }, grade: () => ({ exposure: 1.5, bloom: .07, radius: .55, vignette: .16, distortion: .01, halation: .06 }) };
}
