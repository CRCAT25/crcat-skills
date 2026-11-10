// Dust puffs that are born at a time and live their own life (makeBillows' shading, but each puff has a birth time,
// a launch velocity that the air soon takes out, a slow rise, a size that swells and an alpha that fades in and out).
//  list: [{ o: [x, y, z], v: [vx, vy, vz], t0, s0, s1, a, k = 1.6 (drag 1/s), rise = 0.15 (m/s), grow = 1.2 (s), life = 6 (s),
//          dark = 0.3, rot }]
// → { mesh, u }   set u.uT.value = t (scene time) each frame; u.uK scales every alpha
import * as THREE from 'three';
import { puffTex } from './quake.js';

export function makePuffs({ list, sun, sunCol = [1, 0.85, 0.7], amb = [0.3, 0.28, 0.26], fogD = 0.01 }) {
  const N = list.length, g = new THREE.InstancedBufferGeometry().copy(new THREE.PlaneGeometry(1, 1));
  const A = (n) => new Float32Array(N * n), aO = A(4), aV = A(4), aS = A(4), aL = A(4);
  list.forEach((p, i) => {
    aO.set([...p.o, p.t0], i * 4);
    aV.set([...p.v, p.k ?? 1.6], i * 4);
    aS.set([p.s0, p.s1, p.grow ?? 1.2, p.rot ?? i * 2.39], i * 4);
    aL.set([p.a, p.life ?? 6, p.rise ?? 0.15, p.dark ?? 0.3], i * 4);
  });
  for (const [k, a] of [['aO', aO], ['aV', aV], ['aS', aS], ['aL', aL]]) g.setAttribute(k, new THREE.InstancedBufferAttribute(a, 4));
  g.instanceCount = N;
  const u = { tP: { value: puffTex() }, uSun: { value: sun.clone().normalize() }, uSunC: { value: new THREE.Vector3(...sunCol) }, uAmb: { value: new THREE.Vector3(...amb) }, uT: { value: 0 }, uFog: { value: fogD }, uK: { value: 1 } };
  const m = new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false,
    vertexShader: /* glsl */ `
      attribute vec4 aO, aV, aS, aL; uniform float uT; varying vec2 vUv; varying float vA, vZ, vDk; varying vec3 vW;
      void main(){
        float t = uT - aO.w;
        if (t <= 0.0) { gl_Position = vec4(0.0, 0.0, 2.0, 1.0); vA = 0.0; return; }
        float k = aV.w, d = (1.0 - exp(-k * t)) / k;
        vec3 c = aO.xyz + aV.xyz * d + vec3(0.0, aL.z * t, 0.0)
          + vec3(0.3 * sin(t * 0.4 + aS.w * 3.0), 0.0, 0.25 * cos(t * 0.33 + aS.w * 2.0)) * min(t, 3.0) * 0.3;
        c.y = max(c.y, 0.25 * aS.x);
        float s = mix(aS.x, aS.y, 1.0 - exp(-t / aS.z));
        vec4 mv = viewMatrix * vec4(c, 1.0);
        float a = aS.w + t * 0.12 * (fract(aS.w * 7.3) - 0.5); mat2 R = mat2(cos(a), sin(a), -sin(a), cos(a));
        mv.xy += R * position.xy * s;
        vUv = uv; vZ = -mv.z; vW = c; vDk = aL.w;
        vA = aL.x * smoothstep(0.0, 0.18, t) * exp(-t / aL.y);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */ `
      uniform sampler2D tP; uniform vec3 uSun, uSunC, uAmb; uniform float uFog, uK; varying vec2 vUv; varying float vA, vZ, vDk; varying vec3 vW;
      void main(){
        float a = texture2D(tP, vUv).a * vA * uK;
        if (a < 0.003) discard;
        vec3 v = normalize(vW - cameraPosition);
        float cs = dot(v, uSun), g = 0.6;
        float hg = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * cs, 1.5) / 12.566;
        // the top of a puff takes the sun, its underside and thick core stay in the dust's own shade
        float top = 0.55 + 0.45 * (vUv.y - 0.5) * 2.0 * uSun.y;
        vec3 col = uAmb * (1.0 - 0.5 * vDk) + uSunC * (hg * 2.6 + 0.35 * top) * (1.0 - 0.6 * vDk) * (0.45 + 0.55 * (1.0 - a));
        float f = 1.0 - exp(-uFog * vZ);
        gl_FragColor = vec4(col, a * (1.0 - 0.4 * f));
      }`,
  });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 5;
  return { mesh, u };
}
