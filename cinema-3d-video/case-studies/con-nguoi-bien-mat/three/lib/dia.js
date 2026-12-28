
// The gold record itself, real size in metres, lying in the XZ plane. Light on the grooves stretches along the radius, as on a real disc.
import * as THREE from 'three';
import { rng } from 'lib/cam.js';
export const R = .1524, RI = .0625, LAB = .05;
export function disc(renderer, n = 4096) {
  const g = new THREE.Group(), rnd = rng(12), M = 6000, ring = new Float32Array(M), gap = new Float32Array(M);
  for (let i = 0, a = 0; i < M; i++) { a = a * .55 + (rnd() - .5) * .45; ring[i] = a; }
  for (const f of [.143, .1335, .127, .1172, .1101, .1022, .0953, .0874, .0801, .0719]) for (let i = 0; i < M; i++) gap[i] = Math.max(gap[i], Math.exp(-((((i / M * R) - f) / .00016) ** 2)));
  const id = (cnv, srgb) => { const t = new THREE.CanvasTexture(cnv); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = renderer.capabilities.getMaxAnisotropy(); return t; };
  const cv = () => { const c = document.createElement('canvas'); c.width = c.height = n; return [c, c.getContext('2d')]; };
  const [cr, xr] = cv(), [ca, xa] = cv(), [cb, xb] = cv(), ir = xr.createImageData(n, n), ia = xa.createImageData(n, n), ib = xb.createImageData(n, n);
  for (let j = 0, k = 0; j < n; j++) for (let i = 0; i < n; i++, k += 4) {
    const x = (i + .5) / n * 2 - 1, y = 1 - (j + .5) / n * 2, q = Math.hypot(x, y), r = q * R, m = Math.min(M - 1, q * M | 0), gr = r > RI && r < .1478, v = gr ? ring[m] * (1 - gap[m]) : 0, gp = gr ? gap[m] : 1;
    const ro = gr ? 62 + v * 60 - gp * 26 : r < LAB ? 128 : 54;
    ir.data[k] = 0; ir.data[k + 1] = ro; ir.data[k + 2] = 255; ir.data[k + 3] = 255;
    ia.data[k] = 127.5 + 127.5 * x / (q || 1); ia.data[k + 1] = 127.5 + 127.5 * y / (q || 1); ia.data[k + 2] = gr ? 236 - gp * 90 : r < LAB ? 30 : 120; ia.data[k + 3] = 255;
    const h = 128 + v * 95 - (gr ? 16 : 0) - gp * (gr ? 26 : 0); ib.data[k] = ib.data[k + 1] = ib.data[k + 2] = h; ib.data[k + 3] = 255;
  }
  xr.putImageData(ir, 0, 0); xa.putImageData(ia, 0, 0); xb.putImageData(ib, 0, 0);
  const [cm, xm] = cv(), u = n / 2 / R; xm.fillStyle = '#fff'; xm.fillRect(0, 0, n, n);
  for (const x of [xm, xb]) {
    x.save(); x.translate(n / 2, n / 2); x.fillStyle = x === xm ? '#3a2410' : '#707070'; x.strokeStyle = x.fillStyle; x.textAlign = 'center'; x.textBaseline = 'middle';
    const T = (s, y, h, w = 600, ls = .0012) => { x.font = w + ' ' + h * u + 'px "Helvetica Neue", Helvetica, Arial'; x.letterSpacing = ls * u + 'px'; x.fillText(s, 0, y * u); };
    T('THE SOUNDS OF EARTH', -.0215, .0062, 700, .0004); T('SIDE 1', -.0105, .0036); T('UNITED STATES OF AMERICA', .0135, .0038); T('PLANET EARTH', .0225, .0052, 700, .001);
    x.lineWidth = .00035 * u; x.beginPath(); x.arc(0, 0, .0475 * u, 0, 7); x.stroke(); x.beginPath(); x.arc(0, 0, .0085 * u, 0, 7); x.stroke();
    x.font = 'italic 500 ' + .0044 * u + 'px "Bradley Hand", "Snell Roundhand", cursive'; x.letterSpacing = '0px'; const s = 'To the makers of music — all worlds, all times', a0 = -2.35, w = [...s].map(c => x.measureText(c).width / (.0563 * u)); let a = a0;
    [...s].forEach((c, i) => { a += w[i] / 2; x.save(); x.rotate(a + Math.PI / 2); x.fillText(c, 0, -.0563 * u); x.restore(); a += w[i] / 2; }); x.restore();
  }
  const mat = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(1.0, .70, .30), metalness: 1, roughness: 1, map: id(cm, true), roughnessMap: id(cr), bumpMap: id(cb), bumpScale: 1.1, anisotropy: 1, anisotropyMap: id(ca) });
  const top = new THREE.RingGeometry(.0036, R - .0006, 256, 24); top.rotateX(-Math.PI / 2); const d = new THREE.Mesh(top, mat); d.position.y = .0009; g.add(d);
  const e = [[R - .0006, .0009], [R - .0002, .0007], [R, .0003], [R, -.0003], [R - .0002, -.0007], [R - .0006, -.0009], [.0036, -.0009], [.0036, .0009]].map(p => new THREE.Vector2(...p));
  g.add(new THREE.Mesh(new THREE.LatheGeometry(e.reverse(), 256), new THREE.MeshStandardMaterial({ color: new THREE.Color(1.0, .70, .30), metalness: 1, roughness: .22, side: THREE.DoubleSide })));
  return { group: g, mat };
}
/** one groove that lights up along an arc: set(progress 0..1, brightness) */
export function groove(r, from, len, w = .00012) {
  const geo = new THREE.RingGeometry(r - w, r + w, 900, 1, from, len); geo.rotateX(-Math.PI / 2);
  const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { p: { value: 0 }, b: { value: 1 }, a: { value: new THREE.Vector2(from, len) } },
    vertexShader: 'varying vec3 q; void main(){ q = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform float p, b; uniform vec2 a; varying vec3 q; void main(){ float k = mod(atan(-q.z, q.x) - a.x + 12.566370, 6.2831853) / a.y, h = p - k; if (h < 0.) discard; float w = .22 + 1.6 * exp(-h * 14.) + 5. * exp(-h * 160.); gl_FragColor = vec4(vec3(1., .74, .40) * w * b, 1.); }' });
  const m = new THREE.Mesh(geo, mat); m.position.y = .00112; return { mesh: m, set(p, b) { mat.uniforms.p.value = p; mat.uniforms.b.value = b; } };
}
