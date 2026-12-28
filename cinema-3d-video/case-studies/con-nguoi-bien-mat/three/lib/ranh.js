
// The grooves of the record seen from inside. 1 unit = one groove width (about 0.06 mm). Groove 0 carries the real loudness and pitch of the greeting; the neighbours carry other voices.
import * as THREE from 'three';
import { LOUD, PITCH } from 'lib/loichao.js';
import { rng, clamp } from 'lib/cam.js';
export const V = 13, P = 2.05, N = LOUD.length, DUR = N / 100; const PH = []; { let p = 0; for (const f of PITCH) { PH.push(p); p += f / 100 / 34 * Math.PI * 2; } }
const at = (A, i) => { const k = clamp(i, 0, N - 1.001), j = k | 0; return A[j] + (A[j + 1] - A[j]) * (k - j); };
export const loud = s => s < 0 || s > DUR ? 0 : at(LOUD, s * 100);
export const voice = s => { const p = at(PH, s * 100); return loud(s) * (.86 * Math.sin(p) + .2 * Math.sin(p * 2 + .8)); };
const other = (i, s) => { const w = ((s * (.86 + .05 * (i % 5)) + i * 7.31) % (DUR * 2) + DUR * 2) % (DUR * 2), q = w > DUR ? DUR * 2 - w : w; return .8 * voice(q) + .12 * Math.sin(s * 12 + i * 2.1) * Math.sin(s * 1.3 + i); };
const U = [-1.025, -.72, -.60, -.53, -.485, -.44, -.30, -.15, -.07, 0, .07, .15, .30, .44, .485, .53, .60, .72, 1.025], H = [0, 0, .008, .012, -.006, -.05, -.20, -.355, -.42, -.44, -.42, -.355, -.20, -.05, -.006, .012, .008, 0, 0];
export function grooves({ x0 = -46, x1 = 130, dx = .09, rows = 15, amp = .42, cols = {} } = {}) {
  const nx = Math.round((x1 - x0) / dx) + 1, nu = U.length, ng = rows * 2 + 1, pos = new Float32Array(nx * nu * ng * 3), nor = new Float32Array(pos.length), aG = new Float32Array(nx * nu * ng), idx = new Uint32Array((nx - 1) * (nu - 1) * ng * 6); let q = 0, o = 0;
  const su = U.map((u, i) => { const a = Math.max(0, i - 1), b = Math.min(nu - 1, i + 1); return (H[b] - H[a]) / (U[b] - U[a]); });
  for (let g = -rows; g <= rows; g++) { const base = q; for (let i = 0; i < nx; i++) { const x = x0 + i * dx, f = g ? s => other(g, s) : voice, d = f(x / V) * amp, dd = (f((x + .05) / V) - f((x - .05) / V)) * amp / .1;
      for (let j = 0; j < nu; j++, q++) { const w = Math.abs(U[j]) > .9 ? 0 : 1; pos[q * 3] = x; pos[q * 3 + 1] = H[j]; pos[q * 3 + 2] = g * P + U[j] + d * w; const sx = -su[j] * dd * w, L = Math.hypot(sx, 1, su[j]); nor[q * 3] = -sx / L; nor[q * 3 + 1] = 1 / L; nor[q * 3 + 2] = -su[j] / L; aG[q] = g ? 0 : clamp((-H[j] + .02) * 3, 0, 1); } }
    for (let i = 0; i < nx - 1; i++) for (let j = 0; j < nu - 1; j++) { const a = base + i * nu + j, b = a + nu; idx[o++] = a; idx[o++] = a + 1; idx[o++] = b; idx[o++] = b; idx[o++] = a + 1; idx[o++] = b + 1; } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setAttribute('aG', new THREE.BufferAttribute(aG, 1)); geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const uni = { uX: { value: -99 }, uB: { value: 0 }, uAfter: { value: .1 }, uEnd: { value: DUR * V } }, mat = new THREE.MeshStandardMaterial({ color: new THREE.Color(1.0, .70, .30), metalness: 1, roughness: .27, side: THREE.DoubleSide });
  mat.onBeforeCompile = s => { Object.assign(s.uniforms, uni);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aG; varying float vG; varying vec3 vQ;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvG = aG; vQ = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vG; varying vec3 vQ; uniform float uX, uB, uAfter, uEnd;\nfloat hh(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }\nfloat nn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hh(i), hh(i + vec2(1,0)), f.x), mix(hh(i + vec2(0,1)), hh(i + vec2(1,1)), f.x), f.y); }')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nfloat fd = 1. - smoothstep(.02, .3, fwidth(vQ.x) + fwidth(vQ.z)); float n1 = nn(vQ.xz * vec2(1.4, 9.)), n2 = nn(vQ.xz * vec2(3., 34.)); roughnessFactor = clamp(roughnessFactor + fd * ((n1 - .5) * .10 + (n2 - .5) * .10), .08, 1.);')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nvec3 bn = vec3(0., 0., (nn(vQ.xz * vec2(1.1, 60.)) - .5) * .035 + (nn(vQ.xz * vec2(.35, 17.)) - .5) * .02) * fd; normal = normalize(normal + (viewMatrix * vec4(bn, 0.)).xyz);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nfloat h = uX - vQ.x, on = smoothstep(-.35, .12, h) * smoothstep(-.2, 2.2, vQ.x) * smoothstep(uEnd, uEnd - 1., vQ.x); totalEmissiveRadiance += vG * on * vec3(1., .56, .20) * (.25 + .75 * smoothstep(-.1, -.42, vQ.y)) * (uAfter * (.55 + .45 * smoothstep(9., 0., h)) + uB * (.55 * exp(-max(h, 0.) * .22) + 6. * exp(-max(h, 0.) * 1.9)));'); };
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; return { mesh, uni, mat };
}
/** grains of dust lying on the lands: they give the scale */
export function dust(n, seed, [x0, x1], [z0, z1]) {
  const r = rng(seed), g = new THREE.IcosahedronGeometry(1, 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = .85 + .16 * Math.sin(p.getX(i) * 3.1 + 1) * Math.cos(p.getY(i) * 2.7) + .07 * Math.sin(p.getZ(i) * 6); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k * .8, p.getZ(i) * k); } g.computeVertexNormals();
  const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ color: 0x8d7f70, roughness: .95 }), n), o = new THREE.Object3D(); for (let i = 0; i < n; i++) { const s = .035 + .2 * r() ** 4; o.position.set(x0 + (x1 - x0) * r(), s * .5, (Math.round((z0 + (z1 - z0) * r()) / P) + .5) * P + (r() - .5) * .3); o.rotation.set(r() * 6, r() * 6, r() * 6); o.scale.set(s * (.7 + r()), s, s * (.7 + r() * .6)); o.updateMatrix(); m.setMatrixAt(i, o.matrix); } m.castShadow = m.receiveShadow = true; return m;
}
