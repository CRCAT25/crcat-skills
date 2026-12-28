// The film chain. Every frame is an average of N sub-frames that share one shutter and one lens, so motion blur, depth of
// field and edges are the real thing and never a screen-space guess; then bloom, halation, streak, sun shafts, lens and AgX.
// Grain, contrast and the colour look are NOT here: engine/finish/grade.py gives them to every shot of the video alike.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';

const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
const mat = (fs, u = {}, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 vUv;\n' + fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, toneMapped: false, ...o });
const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(Math.max(1, Math.round(w)), Math.max(1, Math.round(h)), { type: THREE.HalfFloatType, depthBuffer: false, ...o });

const ADD = 'uniform sampler2D t; uniform float w, m; void main(){ vec3 c = max(texture2D(t, vUv).rgb, 0.0); float k = max(max(c.r, c.g), c.b); c *= k > 0.0 ? m * (1.0 - exp(-k / m)) / k : 1.0; gl_FragColor = vec4(min(c, vec3(m)) * w, w); }';
const DOWN = `uniform sampler2D t; uniform vec2 px; uniform float karis, th;
  vec3 s(vec2 o){ return texture2D(t, vUv + o * px).rgb; } float kw(vec3 c){ return karis > 0.5 ? 1.0 / (1.0 + max(max(c.r, c.g), c.b)) : 1.0; }
  void main(){ vec3 c = vec3(0.0); float W = 0.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec3 a = s(vec2(float(x), float(y)) * 1.5); if (th > 0.0) { float l = max(max(a.r, a.g), a.b); a *= smoothstep(th * 0.6, th * 1.6, l); }
      float w = (2.0 - abs(float(x))) * (2.0 - abs(float(y))) * kw(a); c += a * w; W += w; }
    gl_FragColor = vec4(c / W, 1.0); }`;
const UP = 'uniform sampler2D t, b; uniform vec2 px; uniform float r; void main(){ vec3 c = vec3(0.0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += texture2D(t, vUv + vec2(float(x), float(y)) * px).rgb * (2.0 - abs(float(x))) * (2.0 - abs(float(y))); gl_FragColor = vec4(mix(texture2D(b, vUv).rgb, c / 16.0, r), 1.0); }';
const STREAK = 'uniform sampler2D t; uniform float px; void main(){ vec3 c = vec3(0.0); float W = 0.0; for (int i = -24; i <= 24; i++) { float x = float(i), w = exp(-abs(x) * 0.13); c += texture2D(t, vUv + vec2(x * px, 0.0)).rgb * w; W += w; } gl_FragColor = vec4(c / W, 1.0); }';
const SHAFT = 'uniform sampler2D t; uniform vec2 sun; uniform float decay; void main(){ vec2 d = (sun - vUv) / 48.0 * 0.9; vec2 p = vUv; float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); p += d * j; vec3 c = vec3(0.0); float w = 1.0; for (int i = 0; i < 48; i++) { c += texture2D(t, p).rgb * w; w *= decay; p += d; } gl_FragColor = vec4(c / 48.0, 1.0); }';
const FILM = `uniform sampler2D t, bl, st, sh; uniform vec2 res; uniform float expo, bloom, hal, streak, shaft, dist, ca, soft, vig, time; uniform vec3 tint; uniform vec4 flash;
  // AgX (Troy Sobotka), polynomial fit by Benjamin Wrensch: the same film curve Blender uses, so shots from both engines cut together
  vec3 agx(vec3 v){ const mat3 I = mat3(0.842479062253094, 0.0423282422610123, 0.0423756549057051, 0.0784335999999992, 0.878468636469772, 0.0784336, 0.0792237451477643, 0.0791661274605434, 0.879142973793104);
    v = I * v; v = clamp(log2(max(v, 1e-10)), -12.47393, 4.026069); v = (v + 12.47393) / 16.5; vec3 x2 = v * v, x4 = x2 * x2;
    return 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + 0.4298 * x2 + 0.1191 * v - 0.00232; }
  vec3 agxOut(vec3 v){ const mat3 O = mat3(1.19687900512017, -0.0528968517574562, -0.0529716355144438, -0.0980208811401368, 1.15190312990417, -0.0980434501171241, -0.0990297440797205, -0.0989611768448433, 1.15107367264116); return O * v; }
  float tri(vec2 p){ float a = fract(sin(dot(p, vec2(12.9898, 78.233)) + time) * 43758.5453), b = fract(sin(dot(p, vec2(39.346, 11.135)) + time * 1.7) * 24634.6345); return a - b; }
  void main(){ vec2 a = vec2(res.x / res.y, 1.0), d = (vUv - 0.5) * a; float r2 = dot(d, d) / dot(a * 0.5, a * 0.5);
    vec2 uv = 0.5 + (vUv - 0.5) * (1.0 - dist * (1.0 - r2)), q = uv - 0.5; float k = ca * r2; vec3 c;
    c.r = texture2D(t, 0.5 + q * (1.0 - k)).r; c.g = texture2D(t, uv).g; c.b = texture2D(t, 0.5 + q * (1.0 + k)).b;
    if (soft > 0.0) { vec2 e = soft * r2 * r2 / res; vec3 s = texture2D(t, uv + e * vec2(1., .4)).rgb + texture2D(t, uv - e * vec2(1., .4)).rgb + texture2D(t, uv + e * vec2(-.4, 1.)).rgb + texture2D(t, uv + e * vec2(.4, -1.)).rgb; c = mix(c, s * 0.25, min(1.0, r2 * 1.2) * 0.8); }
    vec3 b = texture2D(bl, uv).rgb; c = mix(c, b, bloom); c += vec3(1.0, 0.33, 0.12) * max(b - 0.6, 0.0) * hal + texture2D(st, uv).rgb * vec3(0.55, 0.75, 1.0) * streak + texture2D(sh, uv).rgb * shaft;
    c = max(c * expo * tint, 0.0); c = mix(c, flash.rgb * 8.0, flash.a); c *= 1.0 - vig * r2; c = agx(c); float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = pow(max(c, 0.0), vec3(1.12)); c = l + (c - l) * 1.12; c = clamp(agxOut(c), 0.0, 1.0);
    gl_FragColor = vec4(c + tri(gl_FragCoord.xy) / 255.0, 1.0); }`;

const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const DEF = { exposure: 1, tint: [1, 1, 1], bloom: 0.045, bloomThreshold: 0, radius: 0.62, halation: 0.10, streak: 0, shaft: 0, sun: null, decay: 0.965,
  distortion: 0.02, chroma: 0.0016, soft: 1.2, vignette: 0.10, flash: [1, 1, 1, 0], hdrMax: 80, aperture: 0, focus: 10, samples: 0, shutter: 0.5 };

export function makePost(renderer, W, H) {
  const N0 = globalThis.SAMPLES || 16, FPS = globalThis.FPS || 60, q = new FullScreenQuad();
  const scene = rt(W, H, { depthBuffer: true, samples: 0 }), acc = rt(W, H, { type: THREE.FloatType }); renderer.getContext().getExtension('EXT_float_blend');
  const L = 7, dn = [], up = []; for (let i = 0; i < L; i++) { dn.push(rt(W >> (i + 1), H >> (i + 1))); up.push(rt(W >> (i + 1), H >> (i + 1))); }
  const st = rt(W >> 2, H >> 2), sh = rt(W >> 2, H >> 2);
  const M = { add: mat(ADD, { t: null, w: 1, m: 80 }, { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true }),
    down: mat(DOWN, { t: null, px: new THREE.Vector2(), karis: 0, th: 0 }), up: mat(UP, { t: null, b: null, px: new THREE.Vector2(), r: 0.6 }), streak: mat(STREAK, { t: null, px: 0 }), shaft: mat(SHAFT, { t: null, sun: new THREE.Vector2(), decay: 0.965 }),
    film: mat(FILM, { t: null, bl: null, st: null, sh: null, res: new THREE.Vector2(W, H), expo: 1, bloom: 0, hal: 0, streak: 0, shaft: 0, dist: 0, ca: 0, soft: 0, vig: 0, time: 0, tint: new THREE.Vector3(1, 1, 1), flash: new THREE.Vector4() }) };
  const pass = (m, to) => { q.material = m; renderer.setRenderTarget(to); q.render(renderer); }, v = new THREE.Vector3(), pos = new THREE.Vector3(), proj = new THREE.Matrix4();
  return {
    render(S, tl) {
      const g0 = { ...DEF, ...(S.grade ? S.grade(tl) : {}) }, N = g0.samples || N0; renderer.autoClear = true;
      renderer.setRenderTarget(acc); renderer.setClearColor(0, 0); renderer.clear();
      for (let k = 0; k < N; k++) {
        const dt = (halton(k + 1, 5) - 0.5) * g0.shutter / FPS; S.update(Math.max(0, tl + dt)); const g = S.grade ? { ...DEF, ...S.grade(Math.max(0, tl + dt)) } : g0, c = S.camera;
        c.updateProjectionMatrix(); proj.copy(c.projectionMatrix); pos.copy(c.position); const e = c.projectionMatrix.elements;
        // jitter inside the pixel, then a point on the lens: shift the eye and shear the frustum so the plane of focus stays still
        e[8] += (halton(k + 1, 2) - 0.5) * 2 / W; e[9] += (halton(k + 1, 3) - 0.5) * 2 / H;
        if (g.aperture > 0) { const r = Math.sqrt((k + 0.5) / N) * g.aperture, a = k * 2.399963, dx = Math.cos(a) * r * 0.78, dy = Math.sin(a) * r; c.translateX(dx); c.translateY(dy); e[8] -= e[0] * dx / g.focus; e[9] -= e[5] * dy / g.focus; }
        c.projectionMatrixInverse.copy(c.projectionMatrix).invert(); c.updateMatrixWorld(true);
        renderer.setRenderTarget(scene); renderer.setClearColor(0, 1); renderer.clear(); S.draw ? S.draw(renderer, scene) : renderer.render(S.scene, c);
        c.projectionMatrix.copy(proj); c.projectionMatrixInverse.copy(proj).invert(); c.position.copy(pos); c.updateMatrixWorld(true);
        M.add.uniforms.t.value = scene.texture; M.add.uniforms.w.value = 1 / N; M.add.uniforms.m.value = g.hdrMax; const ac = renderer.autoClear; renderer.autoClear = false; pass(M.add, acc); renderer.autoClear = ac;
      }
      let src = acc.texture, w = W, h = H; const D = M.down.uniforms, U = M.up.uniforms;
      for (let i = 0; i < L; i++) { D.t.value = src; D.px.value.set(1 / w, 1 / h); D.karis.value = i ? 0 : 1; D.th.value = i ? 0 : g0.bloomThreshold; pass(M.down, dn[i]); src = dn[i].texture; w = dn[i].width; h = dn[i].height; }
      U.r.value = g0.radius; for (let i = L - 2; i >= 0; i--) { const lo = i === L - 2 ? dn[L - 1] : up[i + 1]; U.t.value = lo.texture; U.b.value = dn[i].texture; U.px.value.set(1 / lo.width, 1 / lo.height); pass(M.up, up[i]); }
      if (g0.streak > 0) { M.streak.uniforms.t.value = dn[2].texture; M.streak.uniforms.px.value = 6 / dn[2].width; pass(M.streak, st); }
      let on = 0; if (g0.shaft > 0 && g0.sun) { v.copy(g0.sun).project(S.camera); on = v.z < 1 ? 1 : 0; M.shaft.uniforms.t.value = dn[1].texture; M.shaft.uniforms.sun.value.set(v.x * .5 + .5, v.y * .5 + .5); M.shaft.uniforms.decay.value = g0.decay; pass(M.shaft, sh); }
      const F = M.film.uniforms; F.t.value = acc.texture; F.bl.value = up[0].texture; F.st.value = st.texture; F.sh.value = sh.texture; F.expo.value = g0.exposure; F.bloom.value = g0.bloom; F.hal.value = g0.halation; F.streak.value = g0.streak; F.shaft.value = g0.shaft * on;
      F.dist.value = g0.distortion; F.ca.value = g0.chroma; F.soft.value = g0.soft * H / 1080; F.vig.value = g0.vignette; F.time.value = tl % 7; F.tint.value.set(...g0.tint); F.flash.value.set(...g0.flash); pass(M.film, null);
    },
  };
}
