// The shared world for the tornado film: a flat Vietnamese delta plain (rice paddies on a jittered grid, dykes,
// canals, village tree islands, a road through a small town) ray-marched as a heightfield, and, in a second pass, the
// sky volume over it: fair-weather cumulus, a rotating supercell (striated base, updraft tower, anvil, wall cloud,
// rain shaft) and the tornado funnel with its dust skirt. The volume pass reads the depth of the first pass, so the
// funnel and the rain curtains cover the rasterised houses and trees correctly.
// Units are metres, y is up, the plain sits at y = 0. The town is centred on the origin, the road runs along x.
import * as THREE from 'three';
import { NOISE, RAY_VS } from './glsl.js';
import { clamp, lerp, smooth, fsQuad } from './kit.js';

export const SUN0 = new THREE.Vector3(0.35, 0.62, -0.7).normalize();
// the town block (no paddies inside): centre x, z, half sizes
export const TOWN = { x: 0, z: 0, hx: 260, hz: 70 };
export const ROAD_Z = 0;
export const groundY = () => 0.25;

// monotone cubic through the keys [t, a, b, ...]: velocity stays continuous, no overshoot
export const track = (K) => {
  const n = K.length, m = K[0].length - 1, T = K.map((k) => k[0]), Sl = [];
  for (let c = 0; c < m; c++) {
    const v = K.map((k) => k[c + 1]), d = [], s = [];
    for (let i = 0; i < n - 1; i++) d[i] = (v[i + 1] - v[i]) / (T[i + 1] - T[i]);
    s[0] = d[0] * 0.3; s[n - 1] = 0;
    for (let i = 1; i < n - 1; i++) s[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 / (1 / d[i - 1] + 1 / d[i]);
    Sl.push(s);
  }
  return (t) => {
    t = clamp(t, T[0], T[n - 1]);
    let i = 0; while (i < n - 2 && t > T[i + 1]) i++;
    const h = T[i + 1] - T[i], u = (t - T[i]) / h, u2 = u * u, u3 = u2 * u;
    const h00 = 2 * u3 - 3 * u2 + 1, h10 = u3 - 2 * u2 + u, h01 = -2 * u3 + 3 * u2, h11 = u3 - u2;
    return Sl.map((s, c) => h00 * K[i][c + 1] + h10 * h * s[i] + h01 * K[i + 1][c + 1] + h11 * h * s[i + 1]);
  };
};

const HELP = /* glsl */ `
  float hash13(vec3 p3){ p3 = fract(p3 * 0.1031); p3 += dot(p3, p3.zyx + 31.32); return fract((p3.x + p3.y) * p3.z); }
  float vn2(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
    float a = hash12(i), b = hash12(i + vec2(1.0, 0.0)), c = hash12(i + vec2(0.0, 1.0)), d = hash12(i + vec2(1.0, 1.0));
    return mix(mix(a, b, u.x), mix(c, d, u.x), u.y) * 2.0 - 1.0; }
  float fbm2(vec2 p, int oct){ float a = 0.5, s = 0.0; for (int i = 0; i < 10; i++){ if (i >= oct) break; s += a * vn2(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + vec2(3.1, 1.7); a *= 0.5; } return s; }
  float vn3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), f.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), f.x), f.y),
               mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), f.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), f.x), f.y), f.z) * 2.0 - 1.0; }
  float fbmV(vec3 p, int oct){ float a = 0.5, s = 0.0; for (int i = 0; i < 6; i++){ if (i >= oct) break; s += a * vn3(p);
    p = mat3(0.0, 0.8, 0.6, -0.8, 0.36, -0.48, -0.6, -0.48, 0.64) * p * 2.03 + vec3(1.7, 9.2, 3.1); a *= 0.5; } return s; }
  vec3 vor2(vec2 x){ vec2 p = floor(x), f = fract(x); float d1 = 8.0, d2 = 8.0, id = 0.0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){ vec2 b = vec2(float(i), float(j)); vec2 r = b + hash22(p + b) - f; float d = dot(r, r);
      if (d < d1){ d2 = d1; d1 = d; id = hash12(p + b + 17.31); } else if (d < d2) d2 = d; }
    return vec3(sqrt(d1), sqrt(d2), id); }
  float sm(float a, float b, float x){ float k = clamp((x - a) / (b - a), 0.0, 1.0); return k * k * (3.0 - 2.0 * k); }
  // distance to the nearest Voronoi border (two-pass), cell id out
  float vEdge(vec2 x, out vec2 cid){
    vec2 n = floor(x), f = fract(x), mg = vec2(0.0), mr = vec2(0.0); float md = 8.0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){ vec2 g = vec2(float(i), float(j)); vec2 r = g + hash22(n + g) - f; float d = dot(r, r); if (d < md){ md = d; mr = r; mg = g; } }
    md = 8.0;
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++){ vec2 g = mg + vec2(float(i), float(j)); vec2 r = g + hash22(n + g) - f;
      if (dot(mr - r, mr - r) > 0.00001) md = min(md, dot(0.5 * (mr + r), normalize(r - mr))); }
    cid = n + mg; return md;
  }
  // which paddies died how in the drought, by growth stage: 0 bare baked mud, 1 withered standing rice, 2 stubble
  float dryKind(float st){ return st < 0.16 ? 0.0 : (st < 0.5 ? 1.0 : (st < 0.93 ? 0.0 : 2.0)); }
`;

// shared by both passes: the sky dome, the storm shading of the ground, the fog
const COMMON = /* glsl */ `
  uniform vec3 uCam, uSun, uSunC, uZen, uHor, uAmb, uFogC, uStormC;
  uniform float uT, uFogK, uStorm, uDry;
  uniform vec4 uSC;     // supercell: centre x, z, amount 0..1 (grown), rotation speed
  uniform float uSCR;   // supercell footprint scale: shelf and anvil radius (1 = full size)
  vec3 sky(vec3 rd){
    float y = max(rd.y, 0.0);
    vec3 c = mix(uHor, uZen, pow(y, 0.55));
    float sd = max(dot(rd, uSun), 0.0);
    c += uSunC * (0.06 * pow(sd, 6.0) + 0.25 * pow(sd, 60.0)) * (1.0 - uStorm);
    c += uSunC * 8.0 * sm(0.99965, 0.9998, sd) * (1.0 - uStorm);
    // under the storm: a low, dark green-grey dome, a brighter band on the horizon where the sun still reaches
    vec3 st = mix(uStormC * 1.6, uStormC * 0.7, sm(0.0, 0.4, y));
    st += vec3(0.5, 0.45, 0.32) * 0.35 * sm(0.12, 0.0, y) * (0.6 + 0.4 * max(dot(normalize(rd.xz + 1e-5), normalize(uSun.xz + 1e-5)), 0.0));
    c = mix(c, st, uStorm);
    if (rd.y < 0.0) c = mix(c, uFogC, sm(0.0, -0.05, rd.y));
    return c;
  }
  vec3 fogC(vec3 rd){ vec3 c = mix(uFogC, uSunC * vec3(0.34, 0.28, 0.22), pow(max(dot(rd, uSun), 0.0), 5.0) * 0.5 * (1.0 - uStorm));
    c = mix(c, uStormC * 2.2, uStorm * 0.8);
    // aerial perspective: the far haze takes the colour of the horizon sky in that direction
    return mix(c, sky(normalize(vec3(rd.x, 0.015, rd.z))), 0.55); }
  // exponential height fog integrated along the ray from height y0 to y1
  vec3 fog(vec3 col, vec3 rd, float t, float y0, float y1){
    float a = max(y0, 0.0), b = max(y1, 0.0), dy = b - a;
    float od = abs(dy) > 1.0 ? 1600.0 * (exp(-a / 1600.0) - exp(-b / 1600.0)) / dy : exp(-a / 1600.0);
    float f = 1.0 - exp(-t * od * uFogK / 9000.0);
    return mix(col, fogC(rd), f);
  }
`;

// ---------- pass 1: the plain ----------
const GROUND_FS = /* glsl */ `
  #include <packing>
  ${NOISE}${HELP}${COMMON}
  varying vec3 vDir;
  uniform mat4 uVP, uSMat; uniform float uFpK, uSMon, uSMtx, uWave, uCuS, uStageB;
  uniform vec4 uTown;   // x, z, half sizes
  uniform vec4 uScarA;  // damage path: start x, z, end x, z
  uniform vec2 uScarW;  // half width, amount
  uniform vec2 uWd;
  uniform sampler2D uSM;
  uniform vec4 uCut;    // the near zone (a segment a→b in xz) where real trees and rice clumps replace the shader's
  uniform vec2 uCutR;   // its radius for trees, for rice (0 = off)

  // paddy grid, rotated off the road: xy = metres inside the cell, z = cell hash, w = distance to the nearest dyke
  const float PA = 0.33;
  vec4 paddy(vec2 xz, out float row){
    vec2 q = mat2(cos(PA), sin(PA), -sin(PA), cos(PA)) * xz;
    // hand-dug dykes are never ruler-straight: bend the grid gently
    q += vec2(vn2(xz * 0.0022 + 2.0), vn2(xz * 0.0022 + 9.0)) * 22.0 + vec2(vn2(xz * 0.006 + 6.0), vn2(xz * 0.006 + 1.0)) * 5.0 + vec2(vn2(xz * 0.02), vn2(xz * 0.02 + 4.0)) * 0.8;
    row = floor(q.y / 26.0);
    float off = hash11(row * 1.37 + 0.2) * 60.0, cw = 30.0 + 26.0 * hash11(row * 7.13 + 0.7);
    float col = floor((q.x + off) / cw);
    vec2 lc = vec2(fract((q.x + off) / cw) * cw, fract(q.y / 26.0) * 26.0);
    float e = min(min(lc.x, cw - lc.x), min(lc.y, 26.0 - lc.y));
    // some holdings are split in two by a footpath dyke
    if (hash12(vec2(col, row) + 8.7) > 0.55){ float sx = cw * (0.35 + 0.3 * hash12(vec2(col, row) + 1.9)); e = min(e, abs(lc.x - sx)); col += step(sx, lc.x) * 0.5; }
    return vec4(lc, hash12(vec2(col, row) + 3.1), e);
  }
  // growth stage: neighbouring paddies are planted together, so the stage follows the region with a little spread
  // a few paddies break from their neighbours: one just flooded for transplanting, another already ripening gold
  float stage(vec2 xz, float h){
    float s = clamp(0.5 + uStageB + 0.9 * fbm2(xz / 1100.0 + 4.0, 3) + 0.4 * (h - 0.5), 0.0, 1.0);
    float k = hash11(h * 57.3 + 1.7);
    if (k > 0.88 && s < 0.9) s = 0.08; else if (k < 0.08 && s > 0.25 && s < 0.8) s = 0.86;
    return s;
  }
  // signed distance to the canal's water edge (negative = in the water); canals sit on every 7th row line
  float canalD(vec2 xz, float ly, float row){
    float r7 = mod(row, 7.0);
    float s = r7 < 0.5 ? ly : (r7 > 5.5 ? ly - 26.0 : 1e3);
    return abs(s + 2.5 * vn2(xz * 0.02) + 0.6 * vn2(xz * 0.13)) - (3.0 + 0.9 * vn2(xz * 0.045 + 5.0));
  }
  float cutD(vec2 xz){ vec2 a = uCut.xy, ab = uCut.zw - a; float h = clamp(dot(xz - a, ab) / max(dot(ab, ab), 1e-3), 0.0, 1.0); return length(xz - a - ab * h); }
  // 1 inside the near zone of radius R (soft edge), 0 outside or when off
  float cutK(vec2 xz, float R){ return R > 0.0 ? sm(R, R - 25.0, cutD(xz)) : 0.0; }
  float inTown(vec2 xz){ vec2 d = abs(xz - uTown.xy) - uTown.zw; return sm(6.0, -6.0, max(d.x, d.y)); }
  float roadM(vec2 xz){ return sm(5.5, 4.0, abs(xz.y - uTown.y)); }
  float scar(vec2 xz){
    if (uScarW.y <= 0.0) return 0.0;
    vec2 a = uScarA.xy, b = uScarA.zw, ab = b - a; float h = clamp(dot(xz - a, ab) / dot(ab, ab), 0.0, 1.0);
    float d = length(xz - a - ab * h) + 260.0 * vn2(xz * 0.0022) + 70.0 * vn2(xz * 0.011);
    return uScarW.y * sm(uScarW.x, uScarW.x * 0.6, d) * sm(0.0, 0.02, h) * step(h, 0.999);
  }
  // m: x = dyke, y = tree canopy, z = standing water (paddy flood / canal), w = town or road
  float ground(vec2 xz, float fp, out vec4 m){
    m = vec4(0.0);
    float row; vec4 pc = paddy(xz, row);
    float town = max(inTown(xz), roadM(xz));
    // canals on every 7th row line; the centreline wanders and the width breathes, earth banks slope out on both sides
    float cd = canalD(xz, pc.y, row);
    float canal = sm(0.8, -1.2, cd);
    float bank = sm(4.5, 2.0, cd) * (1.0 - canal);
    float st = stage(xz, pc.z);
    float flood = step(st, 0.16), stub = step(0.93, st);
    float rice = (1.0 - flood) * (1.0 - stub);
    float lod = sm(0.04, 0.25, fp);
    // rice: rows of clumps ~0.25 m apart, blurred out by distance
    float rh = 0.6 + 0.05 * vn2(xz * 0.7) * (1.0 - lod);
    // near the camera the rice is real clumps: the shader keeps only the wet mud between them
    rh *= 1.0 - 0.92 * cutK(xz, uCutR.y);
    // drought: the bare paddies sink to baked mud, the withered rice stands thin and low, the stubble is cut short
    if (uDry > 0.0){ float dk0 = dryKind(st); rh *= mix(1.0, dk0 > 0.5 ? 0.5 : 0.0, uDry); }
    float h = 0.08 + rice * rh + stub * 0.12 * (1.0 - 0.6 * uDry);
    // flattened by the tornado
    float sc = scar(xz);
    h = mix(h, 0.12, sc * rice);
    // dykes: low grassy banks, 0.6 m
    float dk = sm(1.1, 0.35, pc.w + 0.15 * vn2(xz * 0.5));
    h = max(h, 0.6 * dk); m.x = dk;
    // the canal runs nearly full; lumpy earth banks with clumps of weeds (soft mounds, no spikes)
    float weed = sm(0.45, 0.95, vn2(xz * 0.45) * 0.5 + 0.5 + 0.1 * vn2(xz * 1.3)) * sm(-0.3, 1.2, cd) * (1.0 - lod * 0.7);
    float bh = 0.12 + 0.45 * sm(-0.5, 3.5, cd) + 0.15 * vn2(xz * 0.35) + 0.22 * weed;
    h = mix(h, bh, bank); h = mix(h, -0.35, canal);
    m.x = max(m.x * (1.0 - canal), bank); m.z = max(flood * (1.0 - dk) * (1.0 - bank), canal); m.y = max(m.y, 0.0);
    // village tree islands: bamboo and fruit trees around the hamlets
    vec3 v = vor2(xz / 380.0 + 3.0);
    float isl = sm(0.3, 0.18, v.x + 0.08 * vn2(xz * 0.01) + 0.07 * vn2(xz * 0.04)) * step(v.z, 0.33) * (1.0 - town);
    if (isl > 0.0){
      vec3 cr = vor2(xz / 6.0);
      float ch = 5.0 + 9.0 * cr.z * cr.z;
      float th = fp < 1.5 ? ch * (0.55 + 0.45 * sqrt(max(1.0 - cr.x * cr.x * 1.3, 0.0))) + 0.6 * vn2(xz * 0.7) : 8.5;
      float can0 = sm(0.0, 0.5, isl * (0.6 + 0.6 * fbm2(xz * 0.03 + 7.0, 3))) * (1.0 - sc * 0.8);
      can0 *= 1.0 - cutK(xz, uCutR.x);
      float can = can0; h = mix(h, max(h, th), can); m.y = max(m.y, can); m.z *= 1.0 - sm(0.0, 0.3, can0);
    }
    // broken lines of trees along the canal banks, and a lone tree here and there on a dyke corner
    float lt = sm(3.2, 4.2, cd) * sm(9.5, 7.5, cd) * sm(0.2, 0.45, vn2(xz * 0.009 + 3.0)) * (1.0 - town);
    lt = max(lt, sm(3.5, 1.5, length(pc.xy - vec2(1.5))) * step(0.93, hash11(pc.z * 41.0)) * (1.0 - town));
    if (lt > 0.0){
      vec3 cr = vor2(xz / 6.0);
      float cc = lt * sm(0.95, 0.6, cr.x) * step(0.3, hash11(cr.z * 17.0 + 2.0)) * (1.0 - cutK(xz, uCutR.x));
      float th = (4.0 + 7.0 * cr.z) * sqrt(max(1.0 - cr.x * cr.x * 1.3, 0.0)) + (fp < 1.5 ? 0.5 * vn2(xz * 0.7) : 0.0);
      h = mix(h, max(h, th), cc); m.y = max(m.y, cc); m.z *= 1.0 - cc; m.x *= 1.0 - cc;
    }
    // town and road: flat, a little raised
    h = mix(h, 0.25 + 0.35 * roadM(xz) * (1.0 - inTown(xz)), town);
    m.x *= 1.0 - town; m.z *= 1.0 - town; m.w = town;
    return h;
  }
  float groundH(vec2 xz, float fp){ vec4 m; return ground(xz, fp, m); }

  float meshShadow(vec3 p){
    if (uSMon < 0.5) return 1.0;
    vec4 sc = uSMat * vec4(p, 1.0); sc.xyz /= sc.w;
    if (sc.x < 0.0 || sc.x > 1.0 || sc.y < 0.0 || sc.y > 1.0 || sc.z > 1.0) return 1.0;
    float s = 0.0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++){
      float dd = unpackRGBAToDepth(texture2D(uSM, sc.xy + vec2(float(i), float(j)) * uSMtx * 1.5));
      s += step(sc.z - 0.0006, dd);
    }
    return s / 9.0;
  }
  // soft shadow of the tree islands (the only tall things on the plain)
  float shadow(vec3 p, float fp){
    float res = 1.0, t = max(fp * 2.0, 0.1);
    for (int i = 0; i < 24; i++){
      vec3 q = p + uSun * t;
      if (q.y > 16.0) break;
      float dh = q.y - groundH(q.xz, max(fp, t * 0.01));
      res = min(res, 6.0 * dh / t);
      if (res < 0.0) break;
      t += clamp(dh * 0.6, fp + 0.1, 12.0);
    }
    return smoothstep(0.0, 1.0, res);
  }
  // the shadow of the clouds on the plain: fair-weather cumulus patches and the dark footprint of the supercell
  float cloudShade(vec3 p){
    vec3 q = p + uSun * (1200.0 / max(uSun.y, 0.1));
    float c = fbm2(q.xz / 2400.0 + vec2(uT * 0.004, 0.0), 5) + uCuS - 0.5;
    float s = 1.0 - 0.75 * sm(0.0, 0.25, c) * sm(0.0, 0.05, uCuS);
    float r = length(q.xz - uSC.xy);
    s *= 1.0 - 0.85 * uSC.z * sm(12000.0 * uSCR, 7000.0 * uSCR, r);
    return s;
  }
  // baked paddy mud (drought): plates ~0.7 m that curl up at the rims, dark fissures between them, finer cracks inside
  // the plates, a bloom of white salt where the sea crept in; tone 0..1 varies it per paddy. hgt out: relief for the normal
  vec3 dryMud(vec2 p, float fp, float tone, out float hgt){
    vec2 cid, cid2;
    vec2 w = p / 0.7 + 0.35 * vec2(vn2(p * 0.8), vn2(p * 0.8 + 5.0)) + 0.08 * vec2(vn2(p * 4.0), vn2(p * 4.0 + 2.0));
    float e = vEdge(w, cid) * 0.7;
    float aa = fp * 1.2, a1 = sm(0.17, 0.035, fp), a2 = sm(0.05, 0.012, fp);
    float pw = 0.006 + 0.03 * hash12(cid + 2.0) * (0.6 + 0.4 * vn2(p * 2.0)) + 0.008 * vn2(p * 6.0);
    float cr = (1.0 - sm(pw, pw + aa + 0.003, e)) * a1;
    float wall = (1.0 - sm(pw, pw + 0.02 + aa, e)) * a1;      // the shaded wall just inside the gap
    float curl = sm(0.045, 0.0, e) * a1;                      // a thin crisp lip, not a rounded cushion
    float e2 = vEdge(p / 0.2 + 0.4 * vec2(vn2(p * 3.1), vn2(p * 3.1 + 3.0)) + 37.0, cid2) * 0.2;
    float cr2 = (1.0 - sm(0.002, 0.004 + aa, e2)) * a2 * step(0.45, hash12(cid2 + 4.0)) * sm(0.04, 0.1, e) * sm(-0.2, 0.3, vn2(p * 2.3));
    // per paddy: pale grey-beige silt, warm ochre, a darker clay
    vec3 base = mix(vec3(0.4, 0.36, 0.3), vec3(0.42, 0.32, 0.21), sm(0.3, 0.65, tone));
    base = mix(base, vec3(0.27, 0.22, 0.17), sm(0.7, 0.95, tone));
    base *= 0.9 + 0.3 * (hash12(cid) - 0.5) * a1 + 0.1 * vn2(p * 2.5) + 0.16 * fbm2(p * 0.05 + tone * 7.0, 3);
    // each plate dishes: paler sun-dried rims, a darker, still-damp heart
    base *= mix(1.0, 1.08, curl) * mix(1.0, 0.95, sm(0.12, 0.3, e) * a1);
    // grit: silt grains, pits and dust, so the plate tops read as dry earth rather than glazed clay
    float gr = (vn2(p * 23.0) * 0.6 + vn2(p * 61.0 + 7.0) * 0.4) * a2;
    base *= 0.93 + 0.14 * gr + 0.06 * (hash12(floor(p * 140.0)) - 0.5) * a2;
    // flecks of straw and dark organic stains
    base = mix(base, vec3(0.5, 0.42, 0.24), sm(0.72, 0.85, vn2(p * 9.0 + 3.0) * 0.5 + 0.5) * a2 * 0.5);
    base *= 1.0 - 0.18 * sm(0.3, 0.7, fbm2(p * 0.4 + 11.0, 3)) * a1;
    // salt: a white crust along the plate rims and in drifts
    float salt = sm(0.2, 0.6, fbm2(p * 0.08 + tone * 9.0, 4) + 0.35 * tone - 0.15);
    salt *= 0.3 + 0.7 * max(curl, sm(0.3, 0.7, vn2(p * 1.7) * 0.5 + 0.5));
    base = mix(base, vec3(0.66, 0.63, 0.56), salt * 0.5);
    vec3 col = base * (1.0 - 0.45 * wall);
    col = mix(col, vec3(0.025, 0.018, 0.012), max(cr, cr2 * 0.7));
    col *= mix(1.0, 0.8, sm(0.08, 0.4, fp));   // the cracks, averaged when too small to see
    vec2 tilt = hash22(cid + 9.0) - 0.5;
    hgt = curl * 0.012 - cr * 0.05 - cr2 * 0.006 + dot(w - cid - hash22(cid), tilt) * 0.025 * a1 + gr * 0.0035;
    return col;
  }
  vec3 shadeGround(vec3 p, vec3 rd, float fp, float t){
    vec4 m; float h = ground(p.xz, fp, m);
    float e = max(fp, 0.05);
    vec4 mm;
    vec3 n = normalize(vec3(ground(p.xz - vec2(e, 0.0), fp, mm) - ground(p.xz + vec2(e, 0.0), fp, mm), 2.0 * e,
                            ground(p.xz - vec2(0.0, e), fp, mm) - ground(p.xz + vec2(0.0, e), fp, mm)));
    float row; vec4 pc = paddy(p.xz, row);
    float st = stage(p.xz, pc.z), n1 = fbm2(p.xz * 0.02, 3), n2 = fp < 0.3 ? vn2(p.xz * 1.7) : 0.0;
    // rice: young bright green, mature green, ripening gold; per-paddy tint so the grid reads from the air
    vec3 green = mix(vec3(0.07, 0.15, 0.03), vec3(0.12, 0.2, 0.04), 0.5 + 0.3 * (hash11(pc.z * 91.0) - 0.5) + 0.35 * fbm2(p.xz * 0.004 + 1.0, 2));
    green = mix(green, vec3(0.16, 0.21, 0.05), sm(0.5, 0.78, st));
    vec3 gold = mix(vec3(0.33, 0.26, 0.07), vec3(0.42, 0.31, 0.09), hash11(pc.z * 13.0));
    vec3 alb = st < 0.8 ? green : (st < 0.93 ? gold : vec3(0.27, 0.22, 0.13) * (0.8 + 0.4 * sm(0.3, 0.7, 0.5 + 0.5 * sin(pc.y * 6.2832 / 0.25))));
    alb *= 0.85 + 0.25 * n1 + 0.12 * n2;
    alb = mix(alb, alb * vec3(0.55, 0.5, 0.42) + vec3(0.03, 0.025, 0.012), cutK(p.xz, uCutR.y) * step(st, 0.92) * step(0.16, st));
    // inside a paddy: patchy growth, a low wet corner, transplanting rows seen from the air
    float lodC = sm(0.02, 0.6, fp);
    float patchy = fbm2(p.xz * 0.11 + pc.z * 17.0, 3), corner = sm(0.55, 1.0, hash11(pc.z * 3.3)) * sm(14.0, 0.0, length(pc.xy - vec2(2.0)));
    alb *= (0.86 + 0.28 * patchy) * (1.0 - 0.3 * corner);
    alb = mix(alb, alb * vec3(0.8, 0.95, 0.75), 0.4 * sm(0.2, 0.6, fbm2(p.xz * 0.035 + 5.0, 2)));
    float rows = 0.5 + 0.5 * sin(pc.y * 6.2832 / 1.4 + 1.5 * vn2(p.xz * 0.05));
    alb *= 1.0 + 0.09 * (rows - 0.5) * (1.0 - lodC) * step(st, 0.9);
    // wind running over the rice: bright bands as the stalks bend and show their pale undersides
    float wv = sin(dot(p.xz, uWd) * 0.06 - uT * 2.6 + 3.0 * vn2(p.xz * 0.01)) * 0.5 + 0.5;
    alb *= 1.0 + uWave * 0.22 * pow(wv, 3.0) * step(st, 0.9);
    // dykes: trodden earth on top, grass on the sides
    vec3 dyke = mix(vec3(0.1, 0.15, 0.045), vec3(0.21, 0.18, 0.12), sm(0.45, 0.6, h) * sm(0.35, 0.1, pc.w + 0.2 * vn2(p.xz * 0.8)));
    dyke *= 0.8 + 0.35 * vn2(p.xz * 0.6);
    alb = mix(alb, dyke, m.x * (1.0 - 0.55 * sm(0.04, 0.5, fp)));
    // tree islands: bamboo and fruit-tree canopy, darker in the hollows
    vec3 leaf = mix(vec3(0.04, 0.09, 0.025), vec3(0.13, 0.2, 0.05), sm(5.0, 14.0, h) * (0.6 + 0.4 * n1));
    if (m.y > 0.0){
      // each crown its own shade (bamboo yellow-green, mango and jackfruit dark), lit tops, dark gaps between crowns
      vec3 cr = vor2(p.xz / 6.0);
      vec3 ct = cr.z < 0.3 ? vec3(0.15, 0.21, 0.06) : (cr.z < 0.7 ? vec3(0.07, 0.13, 0.035) : vec3(0.1, 0.16, 0.05));
      float dome = sqrt(max(1.0 - cr.x * cr.x * 1.3, 0.0));
      leaf = ct * (0.55 + 0.6 * dome) * (0.85 + 0.3 * vn2(p.xz * 1.3)) * (0.75 + 0.25 * sm(0.0, 0.25, cr.y - cr.x));
    }
    // drought: the paddies bake into cracked, salt-streaked mud; withered rice stands in thin straw patches, stubble in
    // cut rows; the dykes' grass dries brown; the canopies only fade a little (the orchards were watered)
    vec3 dMud = vec3(0.0), dryN = vec3(0.0); float dCov = 0.0;
    if (uDry > 0.0){
      float kd = dryKind(st), tone = hash11(pc.z * 23.0 + 0.4), hh, hx, hz;
      dMud = dryMud(p.xz, fp, tone, hh);
      if (fp < 0.05){ const float E = 0.008;
        dryMud(p.xz + vec2(E, 0.0), fp, tone, hx); dryMud(p.xz + vec2(0.0, E), fp, tone, hz);
        dryN = vec3(hh - hx, 0.0, hh - hz) / E * sm(0.05, 0.015, fp); }
      vec3 straw = mix(vec3(0.5, 0.41, 0.23), vec3(0.36, 0.27, 0.14), clamp(fbm2(p.xz * 0.05 + pc.z * 3.0, 3) + 0.5, 0.0, 1.0));
      straw *= 0.8 + 0.3 * n1 + 0.15 * n2;
      float far = sm(0.02, 0.12, fp);
      dCov = kd == 1.0 ? 0.45 + 0.4 * sm(-0.3, 0.4, fbm2(p.xz * 0.06 + pc.z * 5.0, 3))
           : kd == 2.0 ? mix(0.5 * sm(0.55, 0.85, 0.5 + 0.5 * sin(pc.y * 25.13)) * sm(0.3, 0.7, 0.5 + 0.5 * sin(pc.x * 31.4)), 0.22, far) : 0.0;
      dCov *= 1.0 - 0.85 * cutK(p.xz, uCutR.y);
      vec3 dalb = mix(dMud, straw, dCov);
      alb = mix(alb, dalb, uDry * (1.0 - m.w) * (1.0 - m.x));
      // dykes: dead grass, a pale trodden path on top
      vec3 dd = mix(vec3(0.3, 0.25, 0.14), vec3(0.42, 0.35, 0.22), sm(0.45, 0.6, h) * sm(0.35, 0.1, pc.w + 0.2 * vn2(p.xz * 0.8)));
      dd *= 0.78 + 0.4 * vn2(p.xz * 0.6) * 0.5 + 0.2 * n2;
      alb = mix(alb, dd, uDry * m.x * (1.0 - m.w));
      leaf = mix(leaf, vec3(leaf.g * 1.45, leaf.g * 1.25, leaf.g * 0.55), uDry * 0.35);
    }
    alb = mix(alb, leaf, m.y);
    // town ground and road
    vec3 road = vec3(0.16, 0.16, 0.16) * (0.9 + 0.15 * n2);
    // packed earth, worn concrete, grass in the yards
    vec3 yard = mix(vec3(0.2, 0.18, 0.15), vec3(0.26, 0.23, 0.18), sm(-0.3, 0.3, n1));
    yard = mix(yard, vec3(0.1, 0.16, 0.05), sm(0.1, 0.4, fbm2(p.xz * 0.07 + 3.0, 3)) * sm(9.0, 14.0, abs(p.z - uTown.y)));
    yard = mix(yard, vec3(0.3, 0.29, 0.27), sm(8.5, 7.0, abs(p.z - uTown.y)));   // pavement in front of the shops
    yard *= 0.85 + 0.2 * vn2(p.xz * 0.9);
    float rm = sm(5.5, 4.0, abs(p.z - uTown.y));
    alb = mix(alb, mix(yard, road, rm), m.w);
    if (rm > 0.5 && abs(p.z - uTown.y) < 0.12 && fract(p.x / 6.0) < 0.5) alb = mix(alb, vec3(0.8, 0.78, 0.7), m.w);
    // the damage path: flattened rice combed in swirls, mud and scattered wreckage
    float sc = scar(p.xz);
    if (sc > 0.0){
      vec3 mud = mix(vec3(0.16, 0.1, 0.05), vec3(0.27, 0.18, 0.09), sm(-0.4, 0.4, fbm2(p.xz * 0.05, 3)));
      float comb = 0.5 + 0.5 * sin(dot(p.xz, vec2(0.7, 0.7)) * 0.4 + 6.0 * vn2(p.xz * 0.004));
      alb = mix(alb, mix(mud, vec3(0.34, 0.28, 0.12), comb * 0.4), sc * 0.85 * (1.0 - m.w));
      // the wreckage specks read from the air; up close they would be flat pale squares, so they fade out near the camera
      alb = mix(alb, vec3(0.55, 0.52, 0.48), sc * step(0.965, hash12(floor(p.xz * 1.3))) * 0.45 * sm(60.0, 250.0, length(p.xz - uCam.xz)));
    }
    float wet = m.z * (1.0 - uDry);
    if (uDry > 0.0 && m.z > 0.0){
      // the emptied canals: the same baked mud, darker clay on the bed
      float cnB = sm(0.5, -0.8, canalD(p.xz, pc.y, row));
      alb = mix(alb, dMud * mix(1.0, 0.72, cnB), m.z * uDry);
    }
    float rc = (1.0 - m.x) * (1.0 - m.y) * (1.0 - m.w) * (1.0 - wet) * sm(0.06, 0.01, fp) * (1.0 - uDry);
    if (uDry > 0.0) n = normalize(n + dryN * uDry * (1.0 - m.x) * (1.0 - m.y) * (1.0 - m.w) * (1.0 - dCov));
    if (rc > 0.0){
      float bl = vn2(vec2(p.x * 14.0 + 3.0 * vn2(p.xz * 2.0), p.z * 14.0)) * 0.5 + vn2(p.xz * 37.0) * 0.5;
      alb *= 1.0 + rc * (0.35 * bl);
      n = normalize(n + rc * 0.45 * vec3(vn2(p.xz * 5.0), 0.0, vn2(p.xz * 5.0 + 9.0)));
    }
    // light
    float sh = (fp < 3.0 ? shadow(p + n * 0.05, fp) : 1.0) * meshShadow(p) * cloudShade(p);
    float dif = max(dot(n, uSun), 0.0);
    vec3 col = alb * (uSunC * dif * sh + uAmb * (0.45 + 0.55 * n.y) * 0.65);
    // rice in back light glows a little
    col += alb * uSunC * 0.12 * pow(max(dot(rd, uSun), 0.0), 4.0) * (1.0 - m.w) * (1.0 - wet);
    if (wet > 0.0){
      // flooded paddies and canals: brown water mirroring the sky, rice seedlings poking through
      vec3 wn = normalize(vec3(0.03 * vn2(p.xz * 2.0 + uT * 0.6), 1.0, 0.03 * vn2(p.xz * 2.3 - uT * 0.5)));
      vec3 R = reflect(rd, wn);
      float fr = 0.25 + 0.75 * pow(1.0 - max(dot(-rd, wn), 0.0), 5.0);
      float fr2 = 0.45 + 0.55 * pow(1.0 - max(dot(-rd, wn), 0.0), 4.0);
      vec3 rs = sky(R);
      // the cumulus overhead mirrored in the still water
      vec2 cq = R.xz / max(R.y, 0.08) * 0.7 + vec2(0.0, uT * 0.01);
      rs = mix(rs, uSunC * 0.25 + uAmb * 0.8, 0.45 * sm(0.0, 0.45, fbm2(cq * 0.9 + 2.0, 3)) * sm(0.04, 0.2, R.y));
      vec3 wc = vec3(0.17, 0.13, 0.075) * (uSunC * 0.25 * sh + uAmb * 0.7) * (1.0 - fr2 * 0.6) + rs * fr2 * (0.6 + 0.4 * cloudShade(p));
      wc += uSunC * pow(max(dot(R, uSun), 0.0), 300.0) * 6.0 * sh * sm(0.4, 0.05, fp);
      float rip = fbm2(p.xz * 0.06 + uT * vec2(0.05, 0.02), 3);
      wc = mix(wc, vec3(0.17, 0.13, 0.075) * (uSunC * 0.3 * sh + uAmb * 0.8), sm(-0.2, 0.5, rip) * 0.45);
      float seed = step(0.5, sin(pc.x * 25.0) * sin(pc.y * 25.0)) * sm(0.1, 0.02, fp) * 0.35 * step(0.7, hash12(floor(pc.xy * 4.0))) * step(1.5, canalD(p.xz, pc.y, row));
      // from afar: rows of new seedlings green most of the water, thicker in some patches
      float cnl = sm(1.5, -0.5, canalD(p.xz, pc.y, row));
      seed = max(seed, (1.0 - cnl) * sm(0.03, 0.4, fp) * (0.35 + 0.45 * sm(-0.3, 0.4, fbm2(p.xz * 0.05 + pc.z * 9.0, 2))));
      col = mix(col, wc, wet * (1.0 - seed));
    }
    return col;
  }

  void main(){
    vec3 rd = normalize(vDir), ro = uCam;
    float t = 0.0, tHit = -1.0; bool hit = false;
    vec3 col;
    float top = 16.0;
    if (ro.y > top){ if (rd.y < 0.0) t = (ro.y - top) / -rd.y; else t = 1e9; }
    if (t < 1e8){
      float lt = t;
      for (int i = 0; i < 260; i++){
        vec3 p = ro + rd * t;
        if (t > 45000.0 || (p.y > top + 1.0 && rd.y >= 0.0)) break;
        float fp = t * uFpK;
        float dh = p.y - groundH(p.xz, fp);
        if (dh < fp * 0.5){ hit = true; break; }
        lt = t;
        t += max(dh * 0.5, fp * 0.8 + 1e-3 + t * 0.003);
      }
      if (hit){
        float ta = lt, tb = t;
        for (int i = 0; i < 6; i++){ float tm = 0.5 * (ta + tb); vec3 p = ro + rd * tm; if (p.y - groundH(p.xz, tm * uFpK) < 0.0) tb = tm; else ta = tm; }
        t = tb; tHit = t;
        vec3 p = ro + rd * t;
        col = fog(shadeGround(p, rd, t * uFpK, t), rd, t, ro.y, p.y);
      }
    }
    if (!hit && rd.y < 0.0){
      // grazing rays the march gave up on: a flat field at that distance, fogged
      float tf = ro.y / -rd.y;
      vec3 fl = vec3(0.08, 0.11, 0.04) * (uSunC * max(uSun.y, 0.0) * cloudShade(ro + rd * tf) + uAmb * 0.4);
      col = fog(fl, rd, tf, ro.y, 0.0);
    } else if (!hit) col = sky(rd);
    gl_FragColor = vec4(col, 1.0);
    if (tHit > 0.0){ vec4 cc = uVP * vec4(ro + rd * tHit, 1.0); gl_FragDepth = clamp(cc.z / cc.w * 0.5 + 0.5, 0.0, 1.0); }
    else gl_FragDepth = 0.999999;
  }`;

// ---------- pass 2: the sky volume over the rendered plain ----------
const VOL_VS = /* glsl */ `
  varying vec3 vDir; varying vec2 vUv;
  uniform vec2 uTan; uniform mat4 uCamWorld;
  void main(){ vUv = uv; vDir = mat3(uCamWorld) * vec3(position.x * uTan.x, position.y * uTan.y, -1.0); gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const VOL_FS = /* glsl */ `
  ${NOISE}${HELP}${COMMON}
  varying vec3 vDir; varying vec2 vUv;
  uniform sampler2D tCol, tDep; uniform vec2 uNF; uniform vec3 uFwd;
  uniform float uCu, uCuH, uWall, uRainK, uHaze, uSteps, uFlash, uHazeLow;
  uniform float uFunLift, uCuBase;   // uCuBase: heavier, darker undersides on the fair-weather cumulus   // seen from right under it a wedge is a grey-brown curtain of rain and dust, not a black wall
  uniform vec2 uWC;     // wall cloud centre (under the supercell's updraft)
  uniform vec2 uRainC;  // rain/hail shaft centre
  uniform vec4 uFun;    // funnel base x, z, radius at the ground, amount (0 = none)
  uniform vec4 uFun2;   // radius at the cloud base, descent 0..1, dust 0..1, rope bend (m)
  uniform vec4 uFun3;   // peak wind (m/s), darkness 0..1, -, -
  uniform vec3 uHazeC;
  uniform vec4 uTube;   // horizontal vortex tube (axis along z): centre x, z, half length, amount
  uniform vec4 uTube2;  // axis height, radius, lift 0..1 (the updraft bends the middle up into an arch), spin
  uniform float uTubeW; // the arch's width as a share of the half length: narrow = the legs stand upright
  const float CB = 1200.0;

  // supercell coarse shape (no noise): used for the light and the masks
  // returns density; kind: x = cloud, y = rain, z = funnel, w = dust
  vec2 rot(vec2 v, float a){ float c = cos(a), s = sin(a); return vec2(c * v.x - s * v.y, s * v.x + c * v.y); }
  float scShape(vec3 p, out float base){
    vec2 l = p.xz - uSC.xy, y0 = vec2(p.y / 4000.0, -p.y / 3000.0);
    // a broad domain warp so no outline is a clean circle
    l += 1600.0 * vec2(vn2(l / 5500.0 + y0), vn2(l / 5500.0 + 7.1 + y0.yx));
    float r = length(l), y = p.y + 260.0 * vn2(l / 2200.0);
    float k = uSC.z;
    // k grows the storm in order: a cumulus tower swelling and climbing (0..0.75), then the base shelf (0.5..1)
    // and the anvil (0.6..1): the cloud builds up, it does not fade in whole
    float kS = sm(0.5, 1.0, k), kA = sm(0.6, 1.0, k);
    // the mesocyclone's base: a broad round shelf, stepped in tiers that rise outward ("mothership")
    float Rm = 9000.0 * (0.6 + 0.4 * k) * uSCR;
    float tier = 1.0 - abs(fract(r / 1500.0) - 0.5) * 2.0;
    base = CB + 900.0 * pow(r / Rm, 2.0) + 120.0 * tier + 160.0 * vn2(l / 1300.0) + 70.0 * vn2(l / 420.0);
    float shelf = kS * sm(Rm, Rm * 0.82, r) * sm(base, base + 120.0, y) * sm(base + (2400.0 + 600.0 * tier) * uSCR, base + 1400.0 * uSCR, y);
    // updraft tower and the overshooting top: narrow and low at first, its top a rounded dome while it climbs
    float topH = mix(CB + 600.0, 12500.0, sm(0.02, 0.75, k));
    // a towering cumulus is a few km across, not a disc: narrow while it climbs, widening only as the storm matures
    float Rt = (1400.0 + 3600.0 * sm(0.15, 0.95, k)) * (0.3 + 0.7 * uSCR) * (1.0 - 0.2 * sm(3000.0, 12000.0, y));
    // lumpy outline: turrets bulging out at different heights round the tower
    float lt = length(l - vec2(-1500.0, 0.0) * sm(0.0, 12000.0, y));
    Rt *= 1.0 + 0.3 * vn2(vec2(atan(l.y, l.x) * 2.0, y / 1400.0));
    float dx = sm(0.0, min(2600.0, 0.7 * (topH - CB)), topH - y);
    float dome = mix(sqrt(dx * (2.0 - dx)), 1.0, sm(0.85, 1.0, k));   // a round cap, not a point
    float tower = sm(Rt * dome, Rt * dome * 0.55, lt) * sm(CB, CB + 400.0, y) * sm(topH, topH - 1500.0 * sm(0.85, 1.0, k) - 1.0, y);
    // anvil: thin wide plate, blown downwind (+x)
    vec2 la = l - vec2(9000.0 * uSCR, 0.0) * sm(9000.0, 12000.0, y);
    float anv = kA * sm(20000.0 * kA * uSCR + 1.0, 14000.0 * kA * uSCR, length(la * vec2(0.7, 1.0))) * sm(9500.0, 10500.0, y) * sm(12600.0, 11600.0, y);
    // wall cloud: a lowered, rotating block of cloud under the updraft
    float wr = length(p.xz - uWC) + 500.0 * vn2((p.xz - uWC) / 900.0 + 2.3);
    float wb = CB - 500.0 * uWall + 140.0 * vn2(p.xz / 450.0) + 80.0 * vn2(p.xz / 160.0);
    float wR = max(2600.0, uFun2.x * 1.35 * step(0.0, uFun.w - 0.001));
    float wall = uWall * sm(wR, wR * 0.73, wr) * sm(wb, wb + 80.0, y) * sm(CB + 200.0, CB, y);
    return sm(0.0, 0.06, k) * max(max(shelf, tower), max(anv, wall));
  }
  // funnel axis at height y: from the ground point to the wall cloud, bowed in the middle like a rope
  vec2 funAxis(float y){
    float s = clamp(y / CB, 0.0, 1.0);
    vec2 a = mix(uFun.xy, uWC, s * s * (3.0 - 2.0 * s));
    vec2 d = normalize(uWC - uFun.xy + 1e-3);
    return a + vec2(-d.y, d.x) * uFun2.w * sin(3.14159 * s);
  }
  // radius: from the ground radius up to the top radius, flaring out into the wall cloud
  float funR(float y){ float s = clamp(y / CB, 0.0, 1.0); return mix(uFun.z, uFun2.x, pow(s, 1.6)) + min(uFun2.x * 0.3, 350.0) * uFun2.y * uFun2.y * (1.0 - 0.75 * sm(300.0, 1200.0, uFun.z)) * pow(sm(0.45, 1.0, s), 2.0); }

  // the radius of what has actually come down: a cone narrowing to its tip while it descends, 0 below the tip
  float funRT(float y){ float sN = clamp(y / CB, 0.0, 1.0), tip = 1.0 - uFun2.y; return 1.0 + step(tip - 0.01, sN) * funR(y) * sqrt(sm(tip - 0.01, tip + 0.35, sN)) * (1.0 - sm(0.55, 0.9, sN)); }   // and gone where it melts into the wall cloud

  // the tube's axis height along z, and the distance from p to the axis (slope-corrected)
  float tubeY(float s){ return uTube2.x + uTube2.z * 2600.0 * exp(-pow(s / (uTube.z * uTubeW), 2.0)); }
  float tubeD(vec3 p, out float th){
    float s = p.z - uTube.y, y = tubeY(s);
    float sl = (tubeY(s + 20.0) - tubeY(s - 20.0)) / 40.0;
    vec2 q = vec2(p.x - uTube.x, (p.y - y) / sqrt(1.0 + sl * sl));
    th = atan(q.y, q.x);
    return length(q);
  }


  // ---- the tornado, in detail ----
  // Differential rotation: air inside the core turns like a solid wheel, outside it the speed falls off as 1/r, so the
  // noise that rides on it is sheared into spiral streaks. V is the peak wind (m/s, uFun3.x).
  float omega(float r, float R){ float V = uFun3.x; return V / max(R, 30.0) * (r < R ? 1.0 : pow(R / r, 2.0)); }
  // the ground radius of the debris cloud at height y
  float debR(float y, float R0, float hd){ return (R0 * 1.1 + 40.0) * (1.0 + 0.55 * sm(0.0, hd, y)); }
  float debH(float R0){ return mix(30.0, min(0.35 * R0 + 120.0, 320.0), uFun2.z); }
  float inR(float R0){ return R0 * 2.5 + 100.0; }
  // returns the extinction (per metre) at p and its colour
  vec3 torn(vec3 p, out float dOut){
    dOut = 0.0;
    vec2 ax = funAxis(p.y); vec2 dl = p.xz - ax; float rr = length(dl);
    float R = funR(p.y), R0 = uFun.z, s = p.y / CB;
    float hd = debH(R0);
    float Rd = debR(p.y, R0, hd);
    float reach = max(R * 1.5, max(Rd * 1.6, uFun2.z * inR(R0) + 20.0));
    if (rr > reach) return vec3(0.0);
    float wide = sm(300.0, 1500.0, R);
    float th = atan(dl.y, dl.x);
    float w = omega(rr, max(R, R0));
    // phase that the air at this radius has turned through; wrapped every 40 s with a cross-fade so the shear never
    // winds the noise into hair-thin threads
    float ph = fract(uT / 40.0), wA = w * ph * 40.0, wB = w * fract(ph + 0.5) * 40.0, xf = abs(ph * 2.0 - 1.0);
    vec3 col = vec3(0.0); float d = 0.0;

    // 1. condensation funnel: a smooth, sharp-edged tube, helical striations wound round it, ragged only near the base
    // while it descends the funnel is a cone narrowing to a point at its tip (a growing spike, never a cut-off stub)
    float tip = 1.0 - uFun2.y, taper = sqrt(sm(tip - 0.01, tip + 0.35, s));
    float desc = step(tip - 0.01, s);
    if (desc > 0.0 && rr < R * 1.5){
      float tA = th - wA, tB = th - wB;
      float pitch = max(R, 60.0) * 5.0;
      float nA = fbmV(vec3(cos(tA), sin(tA), 0.0) * 3.2 + vec3(0.0, p.y / pitch * 7.0, 0.0), 5);
      float nB = fbmV(vec3(cos(tB), sin(tB), 0.0) * 3.2 + vec3(5.3, p.y / pitch * 7.0, 0.0), 5);
      float n = mix(nA, nB, xf);
      float lobA = fbmV(vec3(cos(tA) * 7.0, sin(tA) * 7.0, s * 9.0), 3), lobB = fbmV(vec3(cos(tB) * 7.0, sin(tB) * 7.0, s * 9.0 + 3.0), 3);
      float lob = mix(lobA, lobB, xf);
      float rough = mix(0.04, 0.16, sm(0.45, 0.0, s)) * (1.0 - 0.5 * wide) + 0.03 * wide;
      // fine scud and vertical fibres on the skin
      float nd = fbmV(vec3(cos(tA) * 11.0, sin(tA) * 11.0, p.y / pitch * 26.0), 3);
      // finer still: thin vertical fibres (rain and cloud drawn down the skin) and horizontal scud bands
      float fib = fbmV(vec3(cos(tA) * 24.0, sin(tA) * 24.0, p.y / pitch * 3.0), 3);
      float scud = fbmV(vec3(cos(tB) * 6.0, sin(tB) * 6.0, p.y / pitch * 40.0 - uT * 0.15), 3);
      float edge = R * taper * (1.0 + rough * n + 0.035 * wide * lob + 0.03 * nd + 0.018 * fib);
      float c = desc * sm(edge, edge * mix(0.94, 0.88, wide), rr);
      // a tattered veil of torn cloud just outside the skin
      float veil = desc * sm(0.75, 0.5, s) * sm(edge * 1.32, edge, rr) * (1.0 - sm(edge, edge * 0.97, rr)) * sm(0.45, 0.85, scud) * 0.55;
      c = max(c, veil) * (0.82 + 0.36 * fib);
      // striations: a helix of tighter and looser cloud
      // (bent and broken by the noise, so they read as torn cloud bands, not stacked rings)
      float hel = 0.5 + 0.5 * sin(th * mix(1.0, 2.0, sm(150.0, 400.0, R)) - p.y / pitch * 6.2832 - uT * w * 0.6 + 3.5 * n + 2.5 * lob);
      hel = mix(hel, nd, 0.35);
      c *= 0.8 + 0.4 * hel;
      // a wide funnel melts into the base instead of ending in a cap
      c *= 1.0 - 0.8 * wide * sm(0.6, 1.0, s);
      // any funnel fades up into the cloud base instead of flaring out as a pale collar
      c *= 1.0 - 0.95 * sm(0.55, 0.9, s);
      d += c * 0.02;
      vec3 fc = mix(mix(vec3(0.36, 0.33, 0.3), vec3(0.52, 0.54, 0.56), sm(0.05, 0.6, s)), vec3(0.3, 0.32, 0.34), sm(0.7, 1.0, s)) * (0.85 + 0.25 * hel);
      fc = mix(fc, mix(vec3(0.09, 0.085, 0.08), vec3(0.2, 0.22, 0.24), sm(0.0, 0.6, s)) * (0.6 + 0.8 * hel), 0.85 * wide);
      fc = mix(fc, fc * vec3(0.5, 0.48, 0.46), uFun3.y);
      fc *= 0.86 + 0.28 * sm(0.3, 0.8, scud) - 0.2 * sm(0.55, 0.85, fib);   // pale scud, dark rain streaks   // uFun3.y: a darker, rain-wrapped funnel (backlit from the clear sky behind it)
      col += fc * c * 0.02;
    }

    // 2. the debris cloud: soil, water and wreckage torn up and flung outward and up round the foot, churning
    if (uFun2.z > 0.0 && p.y < hd * 1.6){
      float hh = p.y / hd;
      float sc = max(R0 * 0.3, 16.0);
      float wd = omega(R0, R0) * 0.5, dA = wd * ph * 40.0, dB = wd * fract(ph + 0.5) * 40.0;
      vec2 qA = vec2(cos(th - dA), sin(th - dA)) * rr, qB = vec2(cos(th - dB), sin(th - dB)) * rr;
      vec3 rise = vec3(0.0, uT * (10.0 + 0.02 * R0), 0.0);
      float nA = fbmV((vec3(qA.x, p.y, qA.y) - rise) / sc, 5), nB = fbmV((vec3(qB.x, p.y, qB.y) - rise) / sc + 7.7, 5);
      float n = mix(nA, nB, xf);
      // a second, finer churn layer so the cloud boils at two scales
      float n2 = fbmV((vec3(qA.x, p.y * 1.4, qA.y) - rise * 1.6) / (sc * 0.32) + 3.1, 3);
      n = n + 0.35 * (n2 - 0.5);
      float rc = Rd * (1.0 + 0.3 * n);
      float body = sm(rc * (1.15 + 0.35 * n), rc * 0.55, rr) * sm(hd * (1.1 + 0.6 * n), hd * 0.2, p.y);
      // hollow above the ground in the core: the debris rides on the wall, not the eye
      body *= mix(1.0, 0.45, sm(R * 0.9, R * 0.3, rr) * sm(0.15, 0.6, hh));
      float c = uFun2.z * body * clamp(0.45 + 1.6 * n, 0.0, 1.0);
      d += c * 0.025;
      vec3 dc = mix(vec3(0.4, 0.34, 0.27), vec3(0.52, 0.47, 0.41), sm(0.0, 1.2, hh)) * (0.8 + 0.4 * n) * (1.0 - 0.4 * wide);
      // clods of soil and wreckage: sparse darker knots in the churn
      dc *= 1.0 - 0.45 * sm(0.62, 0.8, n2) * sm(1.0, 0.2, hh);
      dc = mix(dc, dc * 0.7, uFun3.y);
      col += dc * c * 0.025;
    }

    // 3. inflow: dust and spray dragged in along the ground in spiral arms
    if (uFun2.z > 0.0 && p.y < 60.0 + 0.06 * rr){
      float rin = inR(R0);
      float arm = th + 1.8 * log(max(rr, 1.0) / max(R0, 1.0)) - uT * omega(rr, R0) * 0.35;
      float sp = pow(0.5 + 0.5 * sin(arm * 5.0 + 2.0 * fbmV(vec3(cos(th) * 2.0, sin(th) * 2.0, rr / 90.0), 2)), 3.0);
      float hgt = 15.0 + min(0.025 * rr, 70.0) + 25.0 * sp;
      float c = uFun2.z * sp * sm(rin, rin * 0.5, rr) * sm(Rd * 0.8, Rd * 1.05, rr) * sm(hgt, 0.0, p.y);
      c *= clamp(0.5 + fbmV(vec3(dl.x / 60.0, p.y / 15.0, dl.y / 60.0) + vec3(0.0, -uT * 0.4, 0.0), 3), 0.0, 1.0);
      d += c * 0.002;
      col += vec3(0.4, 0.35, 0.29) * c * 0.002;
    }

    // 4. suction vortices: on a big tornado, smaller, faster whirls ride round the rim (multiple-vortex wedge)
    if (wide > 0.0 && p.y < CB * 0.55){
      for (int i = 0; i < 4; i++){
        float fi = float(i);
        float a = fi * 1.5708 + uT * omega(R0, R0) * 1.1 + 0.4 * sin(uT * 0.3 + fi);
        float rv = R0 * (0.92 + 0.08 * sin(uT * 0.21 + fi * 2.0));
        vec2 cv = ax + vec2(cos(a), sin(a)) * rv + vec2(cos(a + 1.57), sin(a + 1.57)) * p.y * 0.35;
        float dv = length(p.xz - cv), rs = R0 * 0.09 * (1.0 + 0.6 * p.y / CB);
        float ns = fbmV(vec3((p.xz - cv) / (rs * 0.7), p.y / (rs * 1.5) - uT * 2.0), 3);
        float c = wide * sm(rs * (1.3 + 0.4 * ns), rs * 0.4, dv) * sm(CB * 0.55, CB * 0.2, p.y);
        d += c * 0.03;
        col += vec3(0.28, 0.25, 0.22) * c * 0.03;
      }
    }
    dOut = d;
    return d > 0.0 ? col / d : vec3(0.0);
  }


  float torCheap(vec3 p){
    vec2 dl = p.xz - funAxis(p.y); float rr = length(dl), R = funR(p.y), R0 = uFun.z;
    float hd = debH(R0);
    // same descending cone as torn(): only the part that has come down casts shade
    float sN = p.y / CB, tip = 1.0 - uFun2.y, Rt = R * sqrt(sm(tip - 0.01, tip + 0.35, sN));
    float c = step(tip - 0.01, sN) * sm(Rt * 1.45 + 40.0, Rt * 0.8, rr);
    c = max(c, uFun2.z * sm(debR(p.y, R0, hd) * 1.6, debR(p.y, R0, hd) * 0.8, rr) * sm(hd * 1.6, hd, p.y));
    c = max(c, uFun2.z * sm(inR(R0), inR(R0) * 0.75, rr) * sm(90.0 + 0.06 * rr, 40.0, p.y) * 0.5);
    return c;
  }
  // full density with noise; c returns the scattering colour of the mix
  float dens(vec3 p, out vec3 alb, out float coarse){
    float d = 0.0; alb = vec3(1.0); coarse = 0.0;
    // fair-weather cumulus
    if (uCu > 0.0){
      float top = 900.0 + 2400.0 * uCuH;
      if (p.y > 850.0 && p.y < top + 300.0){
        float yy = (p.y - 900.0) / (top - 900.0);
        float cov = fbm2(p.xz / 2400.0 + vec2(uT * 0.004, 0.0), 5) + uCu - 0.5;
        float prof = sm(0.0, 0.08, yy) * sm(1.0, 0.45, yy);
        float sh = cov * 1.6 * prof - yy * 0.35;
        if (sh > -0.25){
          float n = fbmV(p / 380.0 + vec3(0.0, -uT * 0.01, 0.0), 4);
          float c = clamp((sh + 0.35 * n) * 3.0, 0.0, 1.0);
          d += c * 0.012; coarse += clamp(sh * 3.0, 0.0, 1.0) * 0.012;
        }
      }
    }
    // the rolling tube of air: thin mist wound in a helix round the axis, spinning; frayed at the ends
    if (uTube.w > 0.0 && abs(p.z - uTube.y) < uTube.z){
      float th, rr = tubeD(p, th), R = uTube2.y;
      if (rr < R * 1.5){
        float s = (p.z - uTube.y) / uTube.z;
        float a = th - uT * uTube2.w;
        float hel = pow(0.5 + 0.5 * sin(a * 3.0 + s * 40.0), 3.0);
        float n = fbmV(vec3(cos(a) * 1.7, sin(a) * 1.7, s * 9.0) + vec3(0.0, 0.0, uT * 0.05), 4);
        float shell = sm(R * (1.15 + 0.25 * n), R * 0.75, rr) * sm(R * 0.15, R * 0.55, rr);
        float c = uTube.w * shell * (0.08 + 0.92 * hel) * clamp(0.3 + n, 0.0, 1.0) * sm(1.0, 0.45, abs(s) + 0.15 * n);
        d += c * 0.03; coarse += c * 0.01;
        alb = mix(alb, vec3(0.95, 0.97, 1.0), clamp(c * 3.0, 0.0, 1.0));
      }
    }
    // supercell
    if (uSC.z > 0.0){
      float base;
      float s = scShape(p, base);
      if (s > 0.0){
        vec2 l = p.xz - uSC.xy; float r = length(l);
        // the whole storm turns slowly; the wall cloud faster
        float spin = uT * uSC.w * (0.02 + 0.12 * exp(-r / 2500.0));
        vec3 q = vec3(rot(l, spin), p.y).xzy;
        float n = fbmV(q / 1300.0 + vec3(0.0, uT * 0.004, 0.0), 5);
        // cauliflower towers above the base, smoother striated base below
        n = mix(n, 0.6 - abs(n) * 1.6, sm(1700.0, 3500.0, p.y));
        // small billows on the towers so the surface is cauliflower, not a smooth shell
        n += 0.25 * (0.5 - abs(fbmV(q / 500.0 + vec3(3.1, uT * 0.006, 0.0), 2)) * 2.0) * sm(1500.0, 2800.0, p.y);
        // striations: horizontal bands wrapping round the rotating base
        float str = (abs(sin(p.y / 90.0 + r / 1100.0 + 0.8 * n)) - 0.5) * 0.35 * sm(4200.0, 1500.0, p.y) * sm(0.5, 0.9, uSC.z);   // only once the base shelf has formed
        // up in the towers the noise carves the outline (crisp cauliflower edges); low down the shape rules
        float hT = sm(1700.0, 3500.0, p.y);
        float c = clamp((s - mix(0.55, 0.62, hT) + mix(0.75, 1.15, hT) * n + str) * mix(2.6, 4.0, hT), 0.0, 1.0);
        d += c * 0.009; coarse += s * 0.02;
        // the base sits in its own shadow and is wet: darker blue-grey than the sunlit towers
        alb = mix(vec3(0.6, 0.65, 0.7), vec3(0.86, 0.9, 0.93), sm(base + 200.0, base + 1600.0, p.y));
      }
      // rain and hail shaft under the forward flank: a grey-green curtain reaching to the ground
      float rr = length(p.xz - uRainC);
      if (uRainK > 0.0 && rr < 5500.0 && p.y < CB + 500.0){
        float n = fbmV(vec3(p.xz / 1400.0, p.y / 3000.0 - uT * 0.03), 3);
        float c = uRainK * sm(4500.0, 1200.0, rr + 1500.0 * n) * sm(CB + 500.0, CB - 200.0, p.y);
        c *= 0.6 + 0.4 * sin(dot(p.xz, vec2(0.0012, 0.0008)) + n * 3.0);
        d += c * 0.0016; coarse += c * 0.0016;
        alb = mix(alb, vec3(0.5, 0.56, 0.54), clamp(c, 0.0, 1.0));
      }
    }
    // the tornado
    if (uFun.w > 0.0 && p.y < CB + 150.0){
      float tor; vec3 ta = torn(p, tor);
      if (tor > 0.0){ alb = mix(alb, ta, tor / (d + tor)); d += tor; coarse += tor; }   // colour weighted by density: a wisp of funnel does not repaint the wall cloud
    }
    return d;
  }
  float densC(vec3 p){ vec3 a; float c; dens(p, a, c); return c; }
  float cheap(vec3 p){
    float c = 0.0;
    if (uSC.z > 0.0){ float b; c += scShape(p, b) * 0.02; }
    if (uTube.w > 0.0 && abs(p.z - uTube.y) < uTube.z){ float th; c += sm(uTube2.y * 1.6, uTube2.y * 1.2, tubeD(p, th)) * 0.02; }
    if (uFun.w > 0.0 && p.y < CB + 150.0){ c += uFun.w * torCheap(p) * 0.05; }
    // same octaves as dens(): a coarser coverage lets the skip step jump over real cloud and leaves a straight cut
    if (uCu > 0.0 && p.y > 850.0 && p.y < 3500.0){
      float yy = (p.y - 900.0) / (2400.0 * uCuH + 1.0);
      c += clamp((fbm2(p.xz / 2400.0 + vec2(uT * 0.004, 0.0), 5) + uCu - 0.5) * 3.0, 0.0, 1.0) * sm(1.0, 0.45, yy) * 0.012;
    }
    return c;
  }

  void main(){
    vec3 rd = normalize(vDir), ro = uCam;
    vec3 col = texture2D(tCol, vUv).rgb;
    float z = texture2D(tDep, vUv).x;
    float zn = z * 2.0 - 1.0;
    float zv = 2.0 * uNF.x * uNF.y / (uNF.y + uNF.x - zn * (uNF.y - uNF.x));
    float tEnd = z >= 0.99999 ? 1e9 : zv / max(dot(rd, uFwd), 1e-3);
    // rain haze in the gale: the air near the ground goes milky
    if (uHaze > 0.0){ float tt = min(tEnd, 30000.0); col = mix(col, uHazeC * (1.0 - uHazeLow * (1.0 - sm(0.03, 0.35, rd.y))), (1.0 - exp(-tt * uHaze)) * sm(-0.5, 0.05, rd.y + 0.02)); }   // darkest low on the horizon: the wall
    // the volume slab y in [0, 13 km]
    float t0 = 0.0, t1 = 80000.0;
    if (abs(rd.y) > 1e-4){
      float ta = (0.0 - ro.y) / rd.y, tb = (13000.0 - ro.y) / rd.y;
      t0 = max(min(ta, tb), 0.0); t1 = min(max(ta, tb), t1);
    }
    t1 = min(t1, tEnd);
    if (t1 > t0){
      float j = hash12(gl_FragCoord.xy + fract(uT * 7.3) * 31.0);
      vec3 acc = vec3(0.0); float tr = 1.0;
      float tt = t0 + clamp(t0 * 0.01, 4.0, 400.0) * j;
      for (int i = 0; i < 300; i++){
        if (float(i) >= uSteps || tt > t1) break;
        float dt = clamp(tt * 0.007, 3.0, 260.0);
        vec3 p = ro + rd * tt;
        float ck = cheap(p);
        if (ck <= 0.0){ tt += clamp(tt * 0.03, 10.0, 1500.0) * (0.6 + 0.8 * hash12(gl_FragCoord.xy + float(i) * 7.1)); continue; }
        if (uFun.w > 0.0 && p.y < CB + 150.0 && torCheap(p) > 0.0){
          // fine steps on the funnel and debris; the wide inflow around them is thin, so the step grows with the gap
          float fine = clamp(min(funR(p.y), uFun.z * 1.3 + 40.0) * 0.035, 1.0, 30.0);
          float core = max(funR(p.y), debR(p.y, uFun.z, debH(uFun.z))) * 1.15;
          dt = clamp(max(fine, (length(p.xz - funAxis(p.y)) - core) * 0.3), fine, 160.0);
          dt *= 0.6 + 0.8 * hash12(gl_FragCoord.yx + float(i) * 3.7);   // jittered: no step rings on a dense, close funnel
          // up in the wall cloud the funnel has melted away: back to the normal step, so the cloud there is not drawn
          // differently inside a cone-shaped region (a pale "V" round the top of the funnel)
          dt = mix(dt, clamp(tt * 0.007, 3.0, 260.0), sm(CB * 0.5, CB * 0.75, p.y));
        }
        tt += dt;
        vec3 alb; float coarse;
        float d = dens(p, alb, coarse);
        if (d <= 0.0) continue;
        // light: two taps toward the sun through the coarse shapes, ambient from the open sky above
        vec3 a2; float c2;
        float ls = dens(p + uSun * 70.0, a2, c2) * 70.0 + dens(p + uSun * 260.0, a2, c2) * 190.0
                 + cheap(p + uSun * 1000.0) * 740.0 + cheap(p + uSun * 3000.0) * 2000.0;
        float sunT = exp(-ls * 0.9) + 0.12 * exp(-ls * 0.08);
        float above = dens(p + vec3(0.0, 120.0, 0.0), a2, c2) * 120.0 + cheap(p + vec3(0.0, 400.0, 0.0)) * 280.0 + cheap(p + vec3(0.0, 1500.0, 0.0)) * 1100.0 + cheap(p + vec3(0.0, 4000.0, 0.0)) * 2500.0;
        float ambT = exp(-above * 0.4);
        float ph = 0.6 + 0.9 * pow(max(dot(rd, uSun), 0.0), 6.0);
        // multiple scattering keeps a storm base grey, not black: light from the horizon gap leaks in under the base
        float under = sm(CB + 900.0, CB - 100.0, p.y);
        // inside the tornado (condensation + debris): no leak light, the core reads as a dark mass
        vec2 tdl = p.xz - funAxis(p.y); float trr = length(tdl);
        float inF = uFun.w > 0.0 && p.y < CB + 150.0 ? uFun.w * sm(funRT(p.y) * 1.4 + 40.0 * step(0.5, funRT(p.y)), funRT(p.y) * 0.85, trr) : 0.0;
        under *= 1.0 - inF;
        // the tornado and its debris skirt are lit as a solid body: sun on one flank, sky light all round
        float hdT = debH(uFun.z);
        float inS = uFun.w > 0.0 ? max(inF, uFun2.z * uFun.w * sm(debR(p.y, uFun.z, hdT) * 1.3, debR(p.y, uFun.z, hdT) * 0.8, trr) * sm(hdT * 1.4, hdT * 0.5, p.y)) : 0.0;
        vec3 lc = uSunC * sunT * ph * 0.55 + uAmb * (0.2 + 0.8 * ambT) * 0.9 + uHor * 0.35 * under * (0.12 + 0.88 * exp(-above * 0.06)) + uFlash * vec3(0.8, 0.85, 1.0) * 4.0 * exp(-ls * 0.2);
        if (inS > 0.0){
          float lam = max(dot(vec3(tdl.x, 0.0, tdl.y) / max(trr, 1.0), uSun), 0.0);
          float wd = sm(300.0, 1500.0, uFun.z), wdk = (1.0 - 0.45 * wd) * mix(1.0, mix(0.45, 1.0, sm(0.0, 700.0, p.y)), wd);  // a wedge is a mass of rain and dirt: darker than the sky behind
          // the flank catches the pale horizon light: a rim that draws the outline against the dark storm
          float rim = sm(funRT(p.y) * 0.55, funRT(p.y) * 1.05, trr) * (1.0 - 0.5 * wd);
          lc = mix(lc, (uSunC * (0.08 + 0.32 * lam) * exp(-ls * 0.02) + uAmb * (0.55 + 0.28 * ambT) + uHor * (0.2 + 0.35 * rim)) * wdk, inS * 0.85);
          lc = max(lc, (uAmb * 0.45 + uHor * 0.2) * inS);   // never a hole of pure black in the core
        }
        // under the storm's base the funnel and its torn veil get only the dim light that reaches below the cloud: a grey
        // body, not a glow (the sun slanting in under the shelf otherwise turns the veil white)
        if (uFun.w > 0.0 && p.y < CB + 150.0){
          float inV = uFun.w * sm(funRT(p.y) * 1.7 + 80.0 * step(0.5, funRT(p.y)), funRT(p.y) * 1.1, trr);
          lc *= mix(1.0, 0.36 + 0.64 * exp(-above * 0.12), max(inV, inS));
        }
        if (uCuBase > 0.0 && uFun.w <= 0.0) lc *= 1.0 - uCuBase * sm(1700.0, 950.0, p.y) * (1.0 - 0.6 * sunT);
        vec3 c = alb * lc;
        if (inS > 0.0) c = mix(c, vec3(0.2, 0.23, 0.29) * (0.7 + 0.3 * ambT) * (0.75 + 0.5 * alb.r), uFunLift * inS);   // lead-grey, keeps the texture of the rain bands
        float a = 1.0 - exp(-d * dt);
        acc += tr * a * fog(c, rd, tt, ro.y, p.y); tr *= 1.0 - a;
        if (tr < 0.01) break;
      }
      col = col * tr + acc;
    }
    gl_FragColor = vec4(col, 1.0);
  }`;

export function makePlain({ W, H, fov = 40, near = 0.2, far = 60000, steps = 300 }) {
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(fov, W / H, near, far);
  const v3 = (a) => new THREE.Vector3(...a);
  const u = {
    uTan: { value: new THREE.Vector2() }, uCamWorld: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() },
    uVP: { value: new THREE.Matrix4() }, uFpK: { value: 0.0006 }, uT: { value: 0 },
    uSun: { value: SUN0.clone() }, uSunC: { value: v3([1.0, 0.92, 0.8]).multiplyScalar(3.2) },
    uZen: { value: v3([0.08, 0.2, 0.5]) }, uHor: { value: v3([0.58, 0.68, 0.78]) }, uAmb: { value: v3([0.34, 0.42, 0.55]) },
    uFogC: { value: v3([0.62, 0.68, 0.74]) }, uFogK: { value: 1 }, uStorm: { value: 0 }, uStormC: { value: v3([0.12, 0.14, 0.13]) },
    uSC: { value: new THREE.Vector4(0, -20000, 0, 1) }, uWave: { value: 0.5 }, uCuS: { value: 0 }, uStageB: { value: 0 }, uDry: { value: 0 },
    uTown: { value: new THREE.Vector4(TOWN.x, TOWN.z, TOWN.hx, TOWN.hz) },
    uScarA: { value: new THREE.Vector4(0, 0, 1, 0) }, uScarW: { value: new THREE.Vector2(400, 0) },
    uWd: { value: new THREE.Vector2(0.8, 0.6) },
    uCut: { value: new THREE.Vector4(0, 0, 0, 0) }, uCutR: { value: new THREE.Vector2(0, 0) },
    uSM: { value: null }, uSMat: { value: null }, uSMon: { value: 0 }, uSMtx: { value: 1 / 4096 },
  };
  const mat = new THREE.ShaderMaterial({ uniforms: u, vertexShader: RAY_VS, fragmentShader: GROUND_FS, depthTest: true, depthWrite: true });
  const quad = fsQuad(mat); quad.renderOrder = -1;
  scene.add(quad);

  // the volume pass reads the plain + props from this target
  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  rt.depthTexture = new THREE.DepthTexture(W, H);
  rt.depthTexture.type = THREE.UnsignedIntType;
  const vu = {
    uTan: u.uTan, uCamWorld: u.uCamWorld, uCam: u.uCam, uT: u.uT, uSun: u.uSun, uSunC: u.uSunC, uZen: u.uZen, uHor: u.uHor,
    uAmb: u.uAmb, uFogC: u.uFogC, uFogK: u.uFogK, uStorm: u.uStorm, uStormC: u.uStormC, uSC: u.uSC,
    tCol: { value: rt.texture }, tDep: { value: rt.depthTexture }, uNF: { value: new THREE.Vector2(near, far) }, uFwd: { value: new THREE.Vector3() },
    uCu: { value: 0 }, uCuH: { value: 0.3 }, uWall: { value: 0 }, uSCR: { value: 1 }, uRainK: { value: 0 }, uHaze: { value: 0 }, uHazeLow: { value: 0 }, uSteps: { value: steps }, uFlash: { value: 0 }, uFunLift: { value: 0 }, uCuBase: { value: 0 },
    uWC: { value: new THREE.Vector2(0, -20000) }, uRainC: { value: new THREE.Vector2(6000, -20000) },
    uTube: { value: new THREE.Vector4(0, 0, 3000, 0) }, uTube2: { value: new THREE.Vector4(500, 250, 0, 0.5) }, uTubeW: { value: 0.42 },
    uFun: { value: new THREE.Vector4(0, 0, 100, 0) }, uFun2: { value: new THREE.Vector4(300, 1, 0, 0) }, uFun3: { value: new THREE.Vector4(90, 0, 0, 0) },
    uHazeC: { value: v3([0.3, 0.33, 0.32]) },
  };
  const vmat = new THREE.ShaderMaterial({ uniforms: vu, vertexShader: VOL_VS, fragmentShader: VOL_FS, depthTest: false, depthWrite: false });
  const vscene = new THREE.Scene(); vscene.add(fsQuad(vmat));
  const ocam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  // ---------- lights for the rasterised props, matched to the ray-marched sun and sky ----------
  const sunL = new THREE.DirectionalLight(0xffffff, 1);
  sunL.castShadow = true;
  sunL.shadow.mapSize.set(4096, 4096);
  sunL.shadow.bias = -0.0003; sunL.shadow.normalBias = 0.03;
  scene.add(sunL, sunL.target);
  u.uSMat.value = sunL.shadow.matrix;
  const hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, Math.PI);
  scene.add(hemi);
  // the shadow box centre is snapped to whole shadow-map texels in light space, so the shadow edges stay put
  // while the camera moves (unsnapped, thin things like shop signs crawl and flicker)
  const _f = new THREE.Vector3(), _rt = new THREE.Vector3(), _up = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0);
  const aimShadow = (cx, cz, r) => {
    r = Math.ceil(r);
    const tx = (2 * r) / sunL.shadow.mapSize.x;
    _f.copy(u.uSun.value).negate().normalize();
    _rt.crossVectors(_f, _Y); if (_rt.lengthSq() < 1e-6) _rt.set(1, 0, 0); _rt.normalize();
    _up.crossVectors(_rt, _f).normalize();
    // move (cx, 0, cz) along the ground so its light-space right/up coordinates land on the texel grid
    const a = cx * _rt.x + cz * _rt.z, b = cx * _up.x + cz * _up.z;
    const da = Math.round(a / tx) * tx - a, db = Math.round(b / tx) * tx - b;
    // ground offset d = (dx, 0, dz) with d·rt = da and d·up = db (the sun direction is ⟂ both, so the light moves with it)
    const det = _rt.x * _up.z - _rt.z * _up.x;
    if (Math.abs(det) > 1e-4) { cx += (da * _up.z - db * _rt.z) / det; cz += (db * _rt.x - da * _up.x) / det; }
    sunL.target.position.set(cx, 0, cz);
    sunL.position.set(cx, 0, cz).addScaledVector(u.uSun.value, 600);
    const c = sunL.shadow.camera; c.left = -r; c.right = r; c.top = r; c.bottom = -r; c.near = 1; c.far = 1300; c.updateProjectionMatrix();
  };
  // the storm footprint dims the props like the ground (cloudShade in the shader, without the cumulus)
  let shade = 1;
  const syncLights = () => {
    const s = u.uSunC.value, a = u.uAmb.value;
    sunL.color.setRGB(s.x, s.y, s.z).multiplyScalar(1 / Math.max(s.x, s.y, s.z));
    sunL.intensity = Math.max(s.x, s.y, s.z) * Math.PI * shade;
    hemi.color.setRGB(a.x * 0.6, a.y * 0.6, a.z * 0.6);
    hemi.groundColor.setRGB(0.1 * s.x / 3, 0.11 * s.y / 3, 0.07 * s.z / 3);
    hemi.intensity = Math.PI;
  };

  const propU = { uCam: u.uCam, uSun: u.uSun, uSunC: u.uSunC, uFogC: u.uFogC, uFogK: u.uFogK, uT: u.uT, uStorm: u.uStorm };
  const PROP_HEAD = /* glsl */ `uniform vec3 uCam, uSun, uSunC, uFogC; uniform float uFogK, uT, uStorm;`;
  const PROP_FOG = /* glsl */ `{
    vec3 rdF = normalize(vWP - uCam); float tF = length(vWP - uCam);
    float dens = exp(-max(uCam.y, 0.0) / 1600.0);
    float fF = 1.0 - exp(-tF * dens * uFogK / 9000.0);
    vec3 fcF = mix(uFogC, uSunC * vec3(0.34, 0.28, 0.22), pow(max(dot(rdF, uSun), 0.0), 5.0) * 0.5 * (1.0 - uStorm));
    gl_FragColor.rgb = mix(gl_FragColor.rgb, fcF, fF); }`;

  const setCam = (pos, look, fovDeg = fov, roll = 0) => {
    cam.fov = fovDeg; cam.position.set(...pos); cam.up.set(Math.sin(roll), Math.cos(roll), 0);
    cam.lookAt(...look); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  };
  // the sky state, all optional: cu (cumulus cover 0..1), cuH (tower height 0..1), sc [x, z, amount, spin], wall,
  // wc [x, z], rain, rainC [x, z], fun [x, z, r0, amount], fun2 [rTop, descent, dust, bend], haze, flash, storm
  const setSky = (o) => {
    if (o.cu !== undefined) { vu.uCu.value = o.cu; u.uCuS.value = o.cu; }
    if (o.cuH !== undefined) vu.uCuH.value = o.cuH;
    if (o.sc) u.uSC.value.set(...o.sc);
    if (o.wall !== undefined) vu.uWall.value = o.wall;
    if (o.wc) vu.uWC.value.set(...o.wc);
    if (o.scR !== undefined) vu.uSCR.value = o.scR;
    if (o.rain !== undefined) vu.uRainK.value = o.rain;
    if (o.rainC) vu.uRainC.value.set(...o.rainC);
    if (o.fun) vu.uFun.value.set(...o.fun);
    if (o.tube) vu.uTube.value.set(...o.tube);
    if (o.tube2) vu.uTube2.value.set(...o.tube2);
    if (o.tubeW !== undefined) vu.uTubeW.value = o.tubeW;
    if (o.fun2) vu.uFun2.value.set(...o.fun2);
    if (o.fun3) vu.uFun3.value.set(...o.fun3);
    if (o.haze !== undefined) vu.uHaze.value = o.haze;
    if (o.hazeC) vu.uHazeC.value.set(...o.hazeC);
    if (o.hazeLow !== undefined) vu.uHazeLow.value = o.hazeLow;
    if (o.flash !== undefined) vu.uFlash.value = o.flash;
    if (o.funLift !== undefined) vu.uFunLift.value = o.funLift;
    if (o.cuBase !== undefined) vu.uCuBase.value = o.cuBase;
    if (o.storm !== undefined) u.uStorm.value = o.storm;
    if (o.shade !== undefined) shade = o.shade;
    if (o.scar) u.uScarA.value.set(...o.scar);
    if (o.scarW) u.uScarW.value.set(...o.scarW);
    if (o.cut) u.uCut.value.set(...o.cut);
    if (o.cutR) u.uCutR.value.set(...o.cutR);
  };
  // the light: sun direction [x, y, z], sun colour [r, g, b] (× intensity), ambient, horizon, zenith, fog colour + amount
  const setLight = (o) => {
    if (o.sun) u.uSun.value.set(...o.sun).normalize();
    if (o.sunC) u.uSunC.value.set(...o.sunC);
    if (o.amb) u.uAmb.value.set(...o.amb);
    if (o.hor) u.uHor.value.set(...o.hor);
    if (o.zen) u.uZen.value.set(...o.zen);
    if (o.fogC) u.uFogC.value.set(...o.fogC);
    if (o.fogK !== undefined) u.uFogK.value = o.fogK;
    if (o.stormC) u.uStormC.value.set(...o.stormC);
    if (o.wave !== undefined) u.uWave.value = o.wave;
    if (o.wd) u.uWd.value.set(...o.wd);
    if (o.stage !== undefined) u.uStageB.value = o.stage;
  };
  function sync(t) {
    u.uT.value = t;
    const ty = Math.tan((cam.fov * Math.PI) / 360);
    u.uTan.value.set(ty * cam.aspect, ty); u.uCamWorld.value.copy(cam.matrixWorld); u.uCam.value.copy(cam.position);
    u.uVP.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    u.uFpK.value = ty / 540;
    cam.getWorldDirection(vu.uFwd.value);
    syncLights();
  }
  let firstDraw = true;
  function draw(renderer) {
    const out = renderer.getRenderTarget();
    renderer.setRenderTarget(rt);
    renderer.setClearColor(0x000000, 1); renderer.clear(true, true, true);
    const au = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = true;
    if (firstDraw && !sunL.shadow.map) { renderer.render(scene, cam); renderer.shadowMap.needsUpdate = true; renderer.clear(true, true, true); }
    firstDraw = false;
    u.uSM.value = sunL.shadow.map ? sunL.shadow.map.texture : null;
    u.uSMon.value = sunL.shadow.map ? 1 : 0;
    renderer.render(scene, cam);
    renderer.shadowMap.autoUpdate = au;
    renderer.setRenderTarget(out);
    renderer.render(vscene, ocam);
  }
  const dispose = () => {
    scene.traverse((o) => { o.geometry?.dispose(); o.material?.dispose?.(); });
    vmat.dispose(); rt.dispose(); rt.depthTexture.dispose(); sunL.shadow.map?.dispose();
  };
  return { scene, cam, u, vu, sunL, hemi, aimShadow, setCam, setSky, setLight, sync, draw, dispose, propU, PROP_HEAD, PROP_FOG, depth: rt.depthTexture };
}

// a humid daylight grade for the plain
export const plainGrade = (o = {}) => ({
  exposure: 0.95, bloom: 0.22, bloomThreshold: 0.9, bloomRadius: 0.4, hdrMax: 6, vignette: 0.36, sat: 1.05, contrast: 1.07,
  chroma: 0.0, grain: 0.03, lift: [0.004, 0.004, 0.006], gain: [1.0, 0.99, 0.96], flash: [1, 1, 1, 0], ...o,
});
export { lerp, clamp, smooth };

// the plain's ground function on its own (paddies, dykes, canals, tree islands, town) for lib/fieldKit.js, which reads
// it back on the GPU to put real rice clumps and trees exactly where the shader has them
export const GROUND_GLSL = NOISE + HELP + `
  uniform float uStageB, uDry; uniform vec4 uTown, uScarA, uCut; uniform vec2 uScarW, uCutR;
` + GROUND_FS.slice(GROUND_FS.indexOf('  // paddy grid, rotated'), GROUND_FS.indexOf('  float meshShadow'));
