// Deep space: NASA's Deep Star Maps Milky Way (public domain), point stars with real brightness steps and colours, soft studio light for hardware.
import * as THREE from 'three';
import { load, rng } from 'lib/cam.js';
/** sky(renderer, {glow, stars, rot}) : a group to add to the scene; keep it centred on the camera. */
export async function sky(renderer, { glow = 0.5, stars = 1, n = 9000, rot = [0, 0, 0], seed = 3, radius = 2000 } = {}) {
  const g = new THREE.Group(), t = await load('/assets/nasa/milkyway.jpg', true, renderer);
  const m = new THREE.Mesh(new THREE.SphereGeometry(radius, 96, 48), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { t: { value: t }, k: { value: glow } }, vertexShader: 'varying vec2 u; void main(){ u = vec2(1.0 - uv.x, uv.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D t; uniform float k; varying vec2 u; void main(){ vec3 c = max(texture2D(t, u).rgb - 0.004, 0.0); gl_FragColor = vec4(pow(c, vec3(1.45)) * k, 1.0); }' })); m.renderOrder = -10; g.add(m);
  const R = rng(seed), P = [], C = [], S = [], T = [[.62, .74, 1], [.82, .89, 1], [1, .97, .92], [1, .86, .68], [1, .72, .48]];
  for (let i = 0; i < n; i++) { const z = R() * 2 - 1, a = R() * 6.2832, r = Math.sqrt(1 - z * z), mag = Math.pow(R(), -0.72) * 0.05, c = T[Math.min(4, Math.floor(R() * R() * 6))]; P.push(r * Math.cos(a) * radius * .98, z * radius * .98, r * Math.sin(a) * radius * .98); const b = Math.min(mag, 14) * stars; C.push(c[0] * b, c[1] * b, c[2] * b); S.push(1.5 + Math.min(1.4, mag * .22)); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); G.setAttribute('s', new THREE.Float32BufferAttribute(S, 1));
  const p = new THREE.Points(G, new THREE.ShaderMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, uniforms: { px: { value: globalThis.PXF || 1 } }, vertexShader: 'attribute float s; uniform float px; varying vec3 c; void main(){ c = color; gl_PointSize = max(1.0, s * px * 1.4); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying vec3 c; void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; gl_FragColor = vec4(c * exp(-r * r * 3.5), 1.0); }' })); p.renderOrder = -9; p.frustumCulled = false; g.add(p); g.rotation.set(...rot); return g;
}
/** studio(renderer, cards): an environment map made of glowing cards on black. card = [x,y,z, w,h, r,g,b]. This is what gives metal its long clean reflections. */
export function studio(renderer, cards, ambient = 0.01) {
  const s = new THREE.Scene(); s.background = new THREE.Color(ambient, ambient, ambient * 1.2);
  for (const [x, y, z, w, h, r, g, b] of cards) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(r, g, b), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); }
  const p = new THREE.PMREMGenerator(renderer), t = p.fromScene(s, 0.02).texture; p.dispose(); return t;
}
/** foil(size): normal map of crumpled insulation blanket: flat facets meeting in sharp creases, on three scales. Tileable. */
export function foil(n = 512, cells = 150, seed = 4, k = 1.0) {
  const R = rng(seed), h = new Float32Array(n * n), d = new Uint8Array(n * n * 4), B = 16;
  for (const [m, amp] of [[Math.round(cells / 9), .9], [cells, -.5], [cells * 6, .14]]) {
    const P = Array.from({ length: m }, () => [R() * n, R() * n, (R() - .5) * 2, (R() - .5) * 2, R()]), L = n / Math.sqrt(m), G = Array.from({ length: B * B }, () => []);
    P.forEach((p) => { const r = Math.min(7, Math.ceil(L * 3.6 / (n / B))), a = Math.floor(p[0] / n * B), b = Math.floor(p[1] / n * B); for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const c = G[((b + j + B * 8) % B) * B + (a + i + B * 8) % B]; if (!c.includes(p)) c.push(p); } });
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let b = -1e9; for (const [px, py, gx, gy, o] of G[Math.floor(y / n * B) * B + Math.floor(x / n * B)]) { let dx = x - px, dy = y - py; dx -= Math.round(dx / n) * n; dy -= Math.round(dy / n) * n; const v = o * .35 + (gx * dx + gy * dy) / L * .9 - (dx * dx + dy * dy) / L / L * .22; if (v > b) b = v; } h[y * n + x] += Math.max(b, -2) * L * amp * .55; }
  }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const a = (i, j) => h[((y + j + n) % n) * n + (x + i + n) % n], dx = (a(-1, 0) - a(1, 0)) * .5 * k, dy = (a(0, -1) - a(0, 1)) * .5 * k, l = 1 / Math.hypot(dx, dy, 1), i = (y * n + x) * 4; d[i] = (dx * l * .5 + .5) * 255; d[i + 1] = (dy * l * .5 + .5) * 255; d[i + 2] = (l * .5 + .5) * 255; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
