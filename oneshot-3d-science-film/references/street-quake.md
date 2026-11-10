# Photoreal street scenes (Tập 7, Động đất: the q_pho2 kit)

The user scored the collapsing phở-shop street 8.5/10 and called it "rất thật và rõ nét": the look to reach for
whenever a scene is at ground level among buildings, people and trees. Code: `examples/dong-dat/` (copy `lib/` into
the episode's `phim3d/lib/`, the scene is `scenes/q_pho2.js`, the dev film `dev_q_pho2.js`).

## 1. Light and materials: photographs, not shaders

- **PBR + HDRI, no fog.** Every surface is a Poly Haven CC0 scan (`pbr.js`): colour, OpenGL normal, packed
  AO/rough/metal. The sky is a real 8k photo as background and its HDR as the environment light
  (`sky(renderer, scene, id, { rot, aim, bgI, envI })`), plus one shadow-casting sun aimed from the photo's sun.
  Fog flattened everything into a "game" look (2/10 on Tập 5); depth comes from the HDR's haze and the grade.
- Assets: `python3 -I $SKILL/scripts/fetch_polyhaven.py <assets_dir> tex <id>…` / `sky <id>…` downloads into
  `assets/polyhaven/{tex/<id>/{diff,nor,arm}.jpg, sky/<id>/{bg.jpg, env_2k.hdr}}` (keep one shared folder and
  symlink it as `phim3d/assets`). Used for Hà Nội: asphalt_02, road_damaged, brick_pavement, painted_worn_brick,
  peeling_painted_wall, painted_plaster_wall, white_stucco, damaged_plaster, chipped_concrete, concrete_debris,
  brick_wall_001, painted_metal_shutter, rusted_shutter; sky kloofendal_48d_partly_cloudy_puresky.
- **UVs in metres** (`boxUV(g)`), so `size` is the metres one tile covers (brick ≈ 2.5, plaster ≈ 3). Never let
  a texture stretch: a smeared wall reads as fake at once.
- Non-photo materials (`fogMat` in `streetKit.js`, `physical: true`) get a grit noise so nothing is perfectly
  smooth; cloth gets sheen + weave + crease lines (below).

## 2. Buildings that can break: `tubeHouse.js`

`makeHouse(MS, { w, D, floors, seed, place: { x, z, ry }, facade, sign, split, detail, flag, tank })`
- Wall by wall, each box face with its own material: paint outside, plaster inside, brick on broken edges, tiles on
  slabs. Details: balconies with railings, shutters, AC units, signs, water tanks, flags, wires.
- `split: true` turns the front bay above the ground floor into rigid pieces (`U1`) and the shop front into loose
  pieces (`gf`); the rest is merged static per material (`mergeStatic`) to keep draw calls low.
- **Signs:** the sign texture is drawn on a canvas with its own UVs (0..1 on the front face only); the sides use
  the metal. Vietnamese text in bold sans (Arial Black + Arial), name line + address/phone line like a real shop sign.

## 3. The collapse: Rapier, simulated once, played back

`collapse({ pieces, statics, pivot, axis, tF, tEnd, release, shatterAngle, accel, seed, hz, gfKick, density })`
(`collapseSim.js`, `@dimforge/rapier3d-compat` 0.21.0 imported from `/node_modules/…`). Ground floor gives way at
`tF`, the bay hinges out over the street, lets go past `release`, shatters into its wall blocks on contact. The
record is sampled per frame, so stills and every render chunk agree. Shaking = tilted gravity.
- **Debris seating:** small chunks fly on ballistic arcs and land on `GND(x)` (kerb height on the sidewalk),
  half buried (`y = GND + s*0.3`), then slide a little and stop. **Bounce off walls:** the flight is stepped at
  120 Hz against the solid house fronts (`solid(x, z)`, with the open gap left by the fallen house), reflecting
  the normal velocity ×0.35 and keeping 0.6 tangential. One-shot reflection at the first crossing is not enough:
  pieces that start outside the wall or leave the gap sideways still passed through (60 of them).
- Contact shadow blobs under every chunk and under the rubble so nothing floats.
- Dust: `makePuffs({ list, sun })`: each puff has a birth time, launch velocity bled by drag, a slow rise,
  swelling size. q_pho2 spawns ~150: a burst out of the shop front at `tF`, trails along the falling edge, a
  ground-hugging surge at the impact time (rolling toward the camera), small puffs where each spall chunk lands.

## 4. Cables: `ropeSim.js`

Verlet ropes between moving pins (poles, house fronts), pushed out of the falling blocks and the ground, snap when
a segment stretches past `snap`, the halves whip down. Simulated at build time (240 Hz), recorded at 60 Hz.
Draw as tubes with a sag; an electric arc (flash + sparks) at each power-line `events[]` entry, and a snapped
live line lying on the road keeps spitting at its broken end for a few seconds.

## 5. Trees

`Q.makeStreetTree(M, { seed, trunkH, r0, nLeaf, leafS, dust, plateR, clip, spread, toward })`
- Leaves are clusters of real leaf cards, tilted toward the light, darker inside the crown.
- **No branch or leaf inside a building:** `clip = Q.crownClip(boxes, pos, s)` removes every leaf and twig
  whose sphere touches a balcony, sign or wall box; `toward` grows the crown away from the houses (over the
  street). The user caught a crown through a balcony on the first version.
- Trunk on a tree grate (`plateR`), dusted (`dust`) after the collapse.

## 6. People: `dan.js` + `quakeFolk.js`

- Vietnamese city people, jointed; poses are pure functions of time (no state, chunks agree).
  `run(path, o)`, `duck(x, z, ry, o)`, `stand(x, z, ry, o)`.
- **Paths are polylines** (`a`, `via`, `b`); heading looks ±0.9 m along the path so corners are rounded. Runners
  stay on the road at explicit speeds (`o.v`) so the timing of who is where at the impact is designed, not random.
- **Injury:** a runner the collapse reaches gets `o.down = { t, yaw }`: pitch forward over 0.55 s, slide 0.6 m,
  a small bounce, then lie face down with one arm out and stir weakly. Set `t` from the clash log (the first
  frame a block reaches them), never by eye.
  Legs stay nearly straight on the ground (bent knees lift the shins into the air and the body reads as stuck
  head-first in the road: the user caught it) and the body is seated by its real lowest point (`Box3` of the
  posed figure, head/helmet/hands/toes), never by a fixed lift. Check each injured person in a full-res crop
  during the fall and after it.
- **Every pose sets the whole root rotation** (`rotation.set(0, yaw, 0)`), not just `.y`: the clash check runs the
  shot to its end first, so a runner struck later kept the lying pitch while still running in the next frames and
  showed as a body flat in the road with one leg up (the user caught it). Runners are also lifted by their lowest toe.
- **Candid opening, nobody pops in:** the shot must look like a camera that happened to be rolling. Everyone is
  already there at frame 0, going about their day: `o.calm = { dir, v, tq }` makes a runner stroll along `dir`
  (or idle without one) so they arrive at their run start exactly at `tq` (staggered 0.9–1.5 s per person), then
  blend into the brace over 0.35 s and turn toward their escape over 0.7 s; `duck`/`stand` take `calm: {}` the same
  way. The user rejected people who appeared and set off only when the shot began. After adding strolls, rerun
  the clash check from t = 0 (two strollers met head-on at the first frame).
- Clothes: finish `w` (MeshPhysical, sheen 0.8) with a weave noise, crease lines and fine fibre noise in object
  space; `folk.dust.value` 0→0.5 greys all clothes as the dust settles.

## 7. Nothing passes through anything: `clash.js`

`checkClash({ update, people: folk.pts, fixed: [{ name, x, z, r }], blocks, t0, t1, dt, r })` samples the shot at
build time and prints `clash <t>s <a> ↔ <b>` for every overlap: person ↔ person, person ↔ trunk/pole/scooter/car,
person ↔ falling block. Keep it in the scene: a clean shot prints only the intended hits (the injured runners).
Also check by script: debris vs house fronts, crowns vs boxes, ropes vs walls.

## 8. Review routine that got 8.5/10

1. Stills at the hard moments (before, first crack, mid-fall, impact, dust peak, settled) at 960×540, then
   **full-resolution crops** of the busy areas (balconies, tree crowns, feet on the ground, rubble edge): read
   them yourself, as a viewer hunting for fakes would.
2. Clash log clean; debris/crown/rope checks print 0.
3. 1080p60 clip (`--fps 69 --ofps 60 --hevc 1 --mb 5`) on the review page, then the user.
Cost: the physics runs once at build (a few seconds); the 16 s shot rendered at 1080p in 160 s (165 ms/frame,
966 frames at 69 fps → 60 fps), so a whole film of such shots fits in an evening.

## 9. Reusing the street after the shaking: `opt.after`

`street({ ...opt, after: true, sky, aim, envI, bgI })` builds the q_pho2 street already collapsed (the physics
settles at build, `S.update(TS)` freezes it) and returns its parts (`sun, env, dl, hemi, GND, PM, DEB, TS, fixed,
folk, cars, trees …`) so rescue, night and golden-hour scenes share the same wreck (q_cuuho, q_dem, q_hoanghon).
- Clear room for people: set `c.td = Infinity` on DEB chunks whose rest position `c.L` is near them, then
  `S.update(TS)` and `m.computeBoundingSphere()` on each DEB mesh.
- Ground under a person: `groundProbe([...PM, ...DEB meshes], GND)(x, z)` (lib/rescue.js); seat a posed figure
  with `seat(F, x, y, z)` by its real lowest point (meshes with `userData.noBox`, e.g. torch beams, ignored).
- Aftershock: `coverDown(F, k, t)` + `duckK(F, TA)` give each person a slightly late drop to cover and get-up.
- Night: swap to a dark env (`nightEnv`), turn emissive shop signs off, cap `envMapIntensity` at 0.5, and keep
  **`hemi.intensity` ≤ 0.6**: at 1.4 every light concrete slab glowed white. To find a too-bright pixel, raycast it
  once in `update` (a `globalThis.__dbg` one-shot) and print the hit mesh and material.
- Golden hour: `qwantani_late_afternoon_puresky`, aim the sun down the street, warm `dl` (1, .7, .42), hemi .3,
  backlit haze puffs + motes, grade gain [1.12, .96, .78]. A blanket capsule on a sitting figure read as a white
  sack; give her a jacket (`kind: 'office'`, grey) instead. Purple tops read female from afar.
- Crawling out from cover: move in the cover pose first, stand only once clear of the desk; a direct blend from
  the horizontal cover torso to standing lays the body across the desktop for half a second.

## 10. Bringing older scenes up to the same look

The user approves only when EVERY scene has the q_pho2 look, not just the hero street. For each older scene:

- Swap the procedural sky for `sky(renderer, scene, '<hdri>', {aim, bgI, envI})` from `pbr.js`. The HDRI
  environment now lights materials that had no env before (terrain, sand), so lower `envI` (0.2–0.35), the
  hemisphere light (~0.75) and exposure (~0.96–1.02) until the stills match the old brightness.
- Fog colour must match the HDRI horizon (sample it), or distant boxes turn into white blocks.
- Photo textures in a custom shader: divide by the texture's own mean, taken from the top mip
  (`texture2D(T, uv).rgb / max(texture2D(T, vec2(0.5), 20.0).rgb, vec3(0.02))`), then
  `col *= mix(vec3(1.0), t, k)`: real grain and detail without changing the scene's colour.
- Texture mean colours (sRGB) to pick by: damp_sand 125,94,56 (too orange for river sand); brown_mud 95,86,77
  (river sand, tint ×2.5); gravel 81,62,45; grass_ground 110,96,62; red_dirt_mud_01 126,83,54 (landslide);
  concrete_debris 147,134,121.
- Interior walls: painted_plaster_wall at size 1 m, colour ×1.5 so they are not dark; peeling_painted_wall for
  an old neighbour's wall.
- Check each scene with 2–3 stills at 960×540 before the full render; the final 1080p60 render ran about
  6 s per film second for light scenes, much longer for the Rapier street scenes.
- Adding narration lines after the HUD is keyed by line index: append them at the END of lines.json (new
  indexes) and sort the caption cues (make_srt.py does `cues.sort()`).
