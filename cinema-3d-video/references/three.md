# three.js engine (engine/three, three 0.188.0)

Use it for space, planets, maps, cut-away layers, particles by the million, anything that is geometry and light more than dirt and leaves. Streets, houses, trees, people and water you stand beside go to Blender.

## Run

```
cd <skill>/engine/three
node render.mjs --film <name> --root <episode>/phim3d --w 1920 --h 1080 --fps 60 --n 16 --crf 12 out.mp4
node render.mjs --film <name> --root <episode>/phim3d --stills 1.5,4 out_dir
```

`--n` = sub-frames per frame: 8 draft, 16 normal, 32 for a wide aperture (a scene can raise it itself with `samples`). `--from --to` render a stretch, `--hevc`, `--ofps`. Files are looked up in `--root` first, then in the engine, so an episode only holds its own scenes. `/assets/…` points at `ai-video-projects/assets`. `node_modules` is installed in the engine (`npm install` there if missing).

In an episode built with the kit: `"engine": "cinema"` in `ep.json` (or on one shot) sends its C shots here.

## Scene contract

```js
import { operator } from 'lib/cam.js';
export async function build({ THREE, renderer, W, H, dur, opt }) {
  const op = operator({ mm: [35, 50], eye: [[…], […]], look: [[…], […]], focus: [[…]], f: 2.0, ease: .1 });
  return { scene, camera: op.camera,
           update(t) { op.at(t / dur); … },                 // pure function of t: no counters, no Math.random()
           grade: t => ({ ...op.lens(), exposure: 1.6, bloom: .05, vignette: .2 }) };
}
```

`update(t)` is called many times per frame at fractional times. Anything that remembers the last call breaks motion blur.

## What the engine gives

- **True motion blur, depth of field and antialiasing** by averaging sub-frames in linear light. No velocity buffers, no halos around foreground edges.
- Grade keys: `exposure tint bloom bloomThreshold radius halation streak shaft sun decay distortion chroma soft vignette flash aperture focus samples shutter`. Contrast, colour look and grain are left to `finish/grade.py` so Blender and three.js shots end up in the same film.
- `lib/cam.js` real lenses and focus pulls · `lib/space.js` star sky from NASA's Milky Way map, studio cards for metal, crumpled foil · `lib/earth.js` Earth by night with cities that go dark by district, clouds, airglow, storms · `lib/voyager.js` the probe and its golden record.
- Two finished shots to copy from: `films/demo-voyager.js`, `films/demo-blackout.js`.

## What made it stop looking like WebGL

- Metal is only as good as what it reflects. Put bright cards in the environment map at the mirror direction of the camera, and leave most of it black.
- Space is dark: star glow .085–.10, noise floor cleaned with `pow(c, 1.45)`, one hard key and one weak cool rim. Stars must be depth-tested or they shine through objects.
- Wide apertures need 48–80 samples; below that the blur turns into dots.
- Crumpled foil is flat facets with mixed directions at two or three scales, not smooth noise.
- City lights: a warm ramp, very bright only in the cores, broken up by fine grain. Never a flat glowing map. Clouds: weak warp plus ridged puffs. Airglow thin and nearly grey-green.
- Land and sea come from separate thresholds of the map, not from subtracting channels.

## Changes between 0.180 (older episodes) and 0.188

| since | what bites |
|---|---|
| r182 | `PCFSoftShadowMap` is deprecated, `PCFShadowMap` is soft now |
| r183 | `Clock` → `Timer`; `Sky` lost its gamma; `RoomEnvironment` lights differently |
| r185 | after writing `matrix` by hand set `matrixWorldNeedsUpdate = true` |
| r187 | viewport and scissor are no longer scaled by pixel ratio on a bound render target |
| r188 | ambient and hemisphere lights add specular: lower them when there is an environment map; `SSRPass` is gone |

There is no SSAO/GTAO pass in 0.188: put contact shadows in the light or bake them. On Apple GPUs `pow(x, 2.0)` of a negative number is NaN, and one NaN pixel turns into a black box after bloom. Before using an API newer than this table, read the release notes; do not write it from memory.


## Learned on "Nếu loài người biến mất"

- Files are looked up in the episode's `phim3d/` first, then in the engine: an episode can replace any engine file, and its own textures live in `phim3d/tex` → `/tex/name`.
- `earth.js`: `earth(renderer, {off, moon, cloud, storms, glow, glint, dots, clear, power})`. `off` switches city lights off region by region; `glint` is the sea shine. `earthday.js`: `earthDay(renderer, {sun, cloud, gain})` for the sunlit side. Vietnam in frame: Hoàng Sa, Trường Sa, Phú Quốc must be there and labelled when the map is the subject.
- `voyager.js`: probe and golden record. Grooves = MeshPhysicalMaterial with a radial `anisotropyMap`; without it the disc looks like plastic.
- `lib/nhan.js` (episode): names that stand inside the scene, with Vietnamese accents, from `/tex/BeVietnamPro-ExtraBold.ttf`.
- Real city map: NASA GIBS, HLS Landsat true colour, cropped and graded (`tools/hanoi.py`), river and lakes re-lit in the shader so water reacts to the light.
- Wind and smoke: particles advected by one curl-noise field, thousands of short streaks, not big soft sprites.
- Wide apertures need 48–80 samples. `pow` of a negative number gives NaN, seen as a black box.
- Ambient and hemisphere lights add specular in r188; `scene.environmentIntensity` overrides the material's own. `streak: 0` in dark scenes.
- Never use `ctx.filter = 'blur()'` on a big canvas (very slow); draw it with `{ willReadFrequently: true }` and blur in the shader.
- Labels on a map or globe: `lib/nhan.js`, `names(THREE, [{text, at, dx, dy, side, size, t}], gain)`. In `update()` set the aspect, then `updateProjectionMatrix()` and `updateMatrixWorld()` BEFORE `L.set(camera, t)`, or the labels get a ghost. Maps of Vietnam always carry Hoàng Sa, Trường Sa (Việt Nam) and Phú Quốc.
- Do not render three.js beside a heavy Blender shot (≥ 8 GB): one 4K60 clip takes 75–230 s alone, 250–420 s beside another job, and the Blender job may be killed for memory.

## Scenes to copy

`case-studies/con-nguoi-bien-mat/three/` (`scenes/`, `lib/`, `films/`, `tex/`): `c_dien` power grid going dark from orbit, with the islands · `c_lo` reactors on the globe with a counting card · `c_gio` fallout on the wind · `c_song` old river under a map of Hà Nội · `c_chan` leaving Earth · `c_voy1`, `c_voy2` Voyager · `c_dia`, `c_ranh`, `c_ranh2` golden record and its groove · `c_sao` the Sun as one star. `films/c_dien_v.js` is a vertical version. Copy the folder to `<ep>/phim3d/` and render with `--root <ep>/phim3d`.
