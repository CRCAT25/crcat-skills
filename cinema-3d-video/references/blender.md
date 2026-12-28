# Blender engine (engine/blender, Blender 5.3, Eevee)

Use it for everything a person could stand next to: kitchens, lanes, houses, trees, rain, floods, bridges, people from behind.

## Run

```
B=<skill>/engine/blender/b.sh
$B build shot.py shot.blend 4            # 4 seconds
$B still shot.blend 50 60 200            # half size, frames 60 and 200
$B clip  shot.blend 50 draft.mp4 1 240 2 # half size, every second frame
```

All rendering goes through the 8 GB memory guard, one Blender at a time. If another Blender is running (another channel's session), wait for it; never stop it.

## A shot file

```python
import sys; sys.path.insert(0, '<skill>/engine/blender')
from vn import *                                   # vn imports everything in cine
from sets import *                                 # optional: rain, dust, water, woods, collapse (last section)
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; SEC = float(a[1]) if len(a) > 1 else 4
new(SEC, 60, samples=32)
light('jungle', PH + '/hdri/qwantani_morning_puresky.hdr', rot=60, elev=36, azim=122, k=4300, fog=.0038)
h = tube_house(age=1.0, seed=3)
…
shot('push', 19, 2.8, eye=(-4.1, -11.6, .95), look=(.15, 0, 4.75), travel=1.4, focus=(0, -.6, 3.2))
done(OUT, 1536, 768)                               # colour textures ≤ 1536 px, data maps ≤ 768 px
```

Azimuth 0 = +Y, 90 = +X. Working examples: `con-nguoi-bien-mat/blender/` `bep.py` (interior dawn), `nha.py` (street taken by roots), `cau.py` (bridge falling, rain, lightning).

| group | functions |
|---|---|
| scene | `new light world sun lamp fog lens_look done` · presets `dawn golden day overcast jungle storm moon` |
| camera | `shot cam keys pull_focus` |
| geometry | `box mesh lathe tube tubes bev put` · scans: `model protos scatter surface_points dye` (recolour a scan) |
| surface | `pbr` (tint, wet, puddle, moss, grime, streaks, sat…) `plain picture water` |
| nature | `roots leaf_mat leaf_spray rain splash steam birds motes` |
| Việt Nam (`vn.py`) | `tube_house facade shutter bars corrugated pole wires fig_crown curtain bowl chopsticks rice_cooker long_bien` |

Scans and skies: Poly Haven, CC0, in `assets/ph` and `assets/polyhaven`. Fetch more with `oneshot-3d-science-film/scripts/fetch_polyhaven_blend.py`.

## Values that worked

- **Interior, early morning:** sun 21° at 3700 K through the window, sky 1.5, fill .9, exposure .22, room fog .008, sun `soft=1.8`, 35 mm f/2, steam density about 9. Steam shows only where the beam crosses it, and window bars print on it like on a sheet of card: for steam in full view set the sun's `volume_factor` to 0 and light it with a shadowless AREA lamp from behind (volume 1, diffuse 0, spec 0), `swirl=1.7`.
- **Lane by day:** raking sun 36° at azimuth 122, fog .0038–.0065. At .018 the street turns to soup.
- **Bark** dark and grey, tint (.31, .285, .24), saturation .55. Pale bark looks like noodles.
- **Night rain:** storm or moon light behind the subject, rain streaks 0.8–1.8 mm wide at 8.5 m/s, muddy water roughness .05–.07, one or two frames of lightning.
- **Falling into water:** ballistic drops starting at the hit, small and dark; mist that rises only after the hit.
- **Trees:** `pick='small_02_LOD1'`; the LOD0 tree has 1.8 million vertices and breaks the memory cap.

## Mistakes already paid for

- A thin dark line or a hard vertical edge across fog, tiles and table: the camera sits in the shadow plane of a window bar or jamb, so that plane is seen edge-on. Compare the sun azimuth with the bearing from the window edge to the camera and keep them at least 8° apart; `soft=1.8` helps too.
- `noise.noise_vector` gives other numbers in every process, so roots moved at each rebuild. Use `nvec(p)`.
- Roots that start in mid-air: give `roots(…, lead=(x, y, z))` so each one first climbs out of the trunk.
- Wires and curtain roots need a real end: a second pole, a real underside.
- Light leaking under walls: interiors need `light(…, leak=True)`; put real ground under and behind everything.
- A texture that is already yellow cannot be tinted teal. Start painted walls from `white_plaster_02`.
- `root_cluster_01` is a clod of orange soil. `overgrown_concrete_pavers` is red-orange, tint and desaturate it.
- Identical neighbours look generated: change floors, floor height, paint, texture, age, clutter for each.
- Drivers only accept simple expressions in background mode: `fmod()` works, `%` does not.
- Fixed white specks on a glossy table or tiles that do not move with the picture: too few samples (6). Interiors need 12 or more in drafts, 16–24 in finals; exteriors are fine with 6 and 8.
- A lightning flash above ~3 burns spray and mist to a flat white blob. Peak 2.9 was enough at the bridge.
- A rain drop at the lens is a thick white bar: start the rain box 3 m or more in front of the camera.
- Texture count × size is the memory bill. `done(OUT, 1536, 768)` took the house from 8.1 to about 7 GB.

## Fur and other hair-thin things

Learned on con Vàng (23/12). The first dogs looked like a grey, see-through sponge at every size and sample count.

- **Cause: every strand takes light with its own normal**, so neighbouring strands go bright and black at random. More samples, double size, shorter hair, no translucency, ray tracing off: none of it cures that.
- **Cure (built into `dog.py`): hair takes the normal of the skin under it.** `_body_maps()` writes the world normal of the deformed body into a byte-colour layer (`n_col`) with a Geometry Nodes modifier that sits after Subdivision and before the particle systems; `_coat()` decodes it and mixes it into the strand's normal (`follow` .88; .7 = visible tufts, 1 = velvet). Use the same two functions for any other animal.
- **Particle hair in Eevee 5.3 receives byte-colour corner attributes, but no UV map** (it reads zero) and no float attributes. Pass everything you want the hair to know through `BYTE_COLOR` + `CORNER`.
- One material for the whole coat, blended by a second layer (`c_col`: 0 back, .35 coat, 1 belly) that is blurred over the mesh. Two hair systems in two colours leave whitish patches along the border.
- Look at the body with the hair switched off first: if the bare body reads well and the furry one does not, the fault is in the hair shader and not in the light.
- Short coat: `fluff=.32`. `kids` 22–26 is enough even at 1080p; 70 broke an 8 GB cap.
- Translucency .15, strand-to-strand brightness .9–1.1, no emission.
- A soft lamp near the camera axis (within ~30°, one side a little darker) shows the form; a rim lamp behind lifts the edge.
- A glossy floor mirrors a bright tail as a white crescent: under a pale animal use `rough=.55, coat=0`.
- A visible sunbeam in front of the animal makes it look transparent: `bpy.data.objects['Key'].data.volume_factor = .4`.
- Coat colours: default `(.30, .20, .105) → (.60, .43, .24)`; `(.36, .245, .125) → (.67, .485, .270)` with belly `(.53, .41, .275) → (.81, .70, .53)` in a warm kitchen. Fox orange is wrong for a chó ta.
- Yellow or tan fur lit only by blue light turns green: add a small warm fill.

## A dog that acts (`dog.py`)

The dog is a real-looking Labrador ("Labrador Dog" by kenchoo, Sketchfab, **CC BY 4.0**, approved by the channel owner on 23/12/2026). **Every video and Short that shows it carries the credit line in its description** (key `credits` in `PUBLISH`, key `credit` on a Short; text in `con-nguoi-bien-mat/tools/build_shots.py`). The first dog, a CC0 low-poly Shiba, is kept as `dog_shiba.py`: the owner called it a toy next to a scanned dog, do not go back to it.

- **Files:** `assets/dog/labrador.blend` + `labrador.npz`, made by `make_labrador.py` (mesh, rig, clips) and then `make_fur.py` (300,000 strands, 32 whiskers). The first script writes the file from scratch, so the second always follows it.
- **Call:** `dog(loc, rot, clip, start, speed, size=.17, pose, coat, belly, lie, kids=24, then, blink, tail, jaw, breath, lids, …) → arm, body`. It faces −Y at `rot=0`; with `rot=r` it faces (sin r, −cos r). Its nose is about .5 m in front of its root. Clips: Idle Idle_2 Idle_2_HeadLow Walk Gallop Gallop_Jump Jump_ToIdle Eating Attack Death.
- **Bending bones on top of a clip:** `pose={'Head': lambda t: (x, y, z)}` in degrees. Neck1/2/3/Head: +x looks up, −x down, +z turns to its own left, +y tilts the head (the "hả?" look). Tail1/Tail2: z wags; `26*sin(t*15)` is a happy wag. A bend of more than ~25° goes over several neck bones: Head alone gives a crease behind the ears. Sniffing the floor: `Neck1 −24, Neck2 +14, Neck3 +24, Head +12` on `Eating` (head down around clip frame 30, up at 0 and 60).
- **Mouth:** `jaw` −20 shut (default), −5…+1 panting with the tongue (`-2 + 3*sin(t*19)`), +10 a bark. Seen from the front with the head thrown back, a half-open mouth looks sad: lower the head to about +12.
- **Eyes:** `lids` −.45 awake (default), −.8 wide, 0 sleepy. Clear eyes need a brown iris, a black pupil and one sharp catch light: no base specular, a thin glossy coat layer. A rough specular in a bright room turns the pupils milky, like an old dog's.
- **Ears:** lifted = `Ear1.L (0, -42, -14)`, `Ear1.R (0, 42, 14)`; laid back = z +25 / −25. Ears that go up in .3 s while the mouth closes say "it heard something".
- **Acting:** three small actions in one shot (pants → sees the food, shuts its mouth, ears up → turns back to the viewer) read as alive; one looping clip reads as a game. From a camera above it the dog must look up (`Neck3 +8, Head +12`), or its eyes are two dark holes.
- **Clips in a row:** `then=[('Gallop_Jump', 1.65, 5, 1.0, .12)]` = from second 1.65 play that clip from its frame 5, blend .12 s. Gallop_Jump: 5–8 crouch, 10–11 launch, 12–18 in the air, 20–22 front feet land. Never a negative `start`: the dog stands frozen in the first pose.
- **Blinks:** `blink=(1.5, 4.6, 4.95)` seconds; two close together look natural. Default = its own irregular pattern.
- **Light decides whether it is a dog or clay.** A soft lamp next to the camera flattens it. Put the key 45–60° to the side, above it, on the side of the window (30 W, .5 × .4 m, 5000 K at 1.2 m), a stronger rim lamp behind the other shoulder (44 W), and only a hint of fill from the camera (4 W). `link_light(lamp, [other things])` keeps them off the set; dim a lamp the dog runs past with `knob`, or the dog burns white.
- **Coat:** `((.36, .245, .125), (.67, .485, .270))`, belly `((.53, .41, .275), (.81, .70, .53))` = golden Labrador. The colour replaces only the tan pixels of the photo texture; nose, lips and eyes stay.
- **Eating, digging, drinking: stage it in profile.** Seen from the front or three-quarters a head pointing at the floor is a lump: only the crown shows. Give the head something to go into (a pot tipped on its side, mouth towards the dog, camera at the height of the pot, 35 mm), let the thing move with the licking (four small rocks of 3–6°), then let the dog raise its face to the camera and lick its lips. That last second is what people remember ("bep05" in `con-nguoi-bien-mat/blender/bep.py`).
- **Asleep on its flank:** `lie='SL'` / `'SR'` = flat on the left / right side. With the camera at −Y: `rot` +40…+90 with 'SL', or −40…−90 with 'SR'. The other way round shows only the back and reads as a sausage. Curled up: `lie='L'`/`'R'` with `lids=1`. Chin on the paws: `{'Neck1': (-46,0,0), 'Neck2': (-26,0,0), 'Neck3': (4,0,0), 'Head': (42,0,12)}`.
- **Close-ups at 4K:** `iris=` (size), `trim=` (hair fades out around the eyes), `iron=(frames)` smooths folded skin at neck and chest. In direct sun use a coat about half as bright; a black coat in the sun looks like grey clay, keep black dogs in the shade.
- **Lying** (`lie=True`): film it at its eye height, 90 mm, f/3.2, or from behind over its shoulder. The tail pose is ignored.
- **Grade:** the `day` and `dawn` looks push tan fur to orange. Use `neutral` with `look=dict(warm=.05, contrast=1.06)`.
- **Test the dog alone** with `dogbench.py` (views facea/b/c, bodya/b/c, liep/s/q on a grey card; env `DOG`, `POSE`, `KIDS`, `EXTRA="dict(clip='Walk', jaw=-3)"`): 8 s per picture. `snap.py` = one frame, or a border crop of it, with changed material values; `bigs.py` = the 16 heaviest objects of a set.

- **Spilled cooked rice** is not a smooth mound (that reads as sand). It is small lumps (30–50 noisy icospheres of 1–2.5 cm) covered with grains, plus several hundred loose grains around them. After an animal has eaten, leave only remnants, or the voice ("liếm sạch") and the picture disagree.
- **No power means no lights on anything.** `rice_cooker(led='off')` = blank display, no lamps. Check every screen, standby lamp and clock in a set once the voice has said that the power went out.

Traps met while putting a downloaded animal on this rig (they come back with the next animal):

- **Hair curves have no usable world normal in the shader** (Vector Transform object→world gives a constant): fur goes dark with golden specks as soon as the animal is turned. Store the skin's world normal as a point attribute in Geometry Nodes (`skin_w`) and read that.
- **Thin parts and a shrunken shadow copy:** the helper mesh that casts the fur's shadow is the body pulled inward. On an ear thinner than the pull it turns inside out and paints a dark patch: limit the pull with a vertex group (`Thin`).
- **Muzzle, jaw and ears hang on the neck, not on the head.** Bending `Head` alone opens the mouth. `_solve` moves `SKULL` as one piece.
- **Wet lip edges** that face down mirror the floor as a silver thread: fade the specular by the world normal's z.
- **Fur density by 1/length**, thinner strands on the face, else the muzzle looks shaved and frosted.
- Modifier inputs of a Geometry Nodes group in 5.3: `md.properties.inputs.Socket_N.value = …`; `md['Socket_N'] = …` raises TypeError.
- COPY_ROTATION with `target_space='LOCAL'` on an object without a parent always returns zero: no error, no movement. Use `'WORLD'`.

## 5.3 notes

`noise` output is called `Factor`; the compositor is a node group on the scene; curve resolution is honoured on import; screen-trace thickness was reworked in 5.2, so scenes tuned before that look darker at contacts; the Sky Texture sun disc now lights the scene by itself, do not add a second sun to it. `use_nodes` still works and disappears in 6.0.

## Cost

House at full 1080p, one frame, M4 with 10 GPU cores and 16 GB (`bench.py` prints this table for any scene):

| setting | seconds | error against 64 samples |
|---|---|---|
| 64 samples | 29.6 | 0 |
| 32 samples | 16.8 | .0019 |
| 24 samples | 13.1 | .0025 |
| **16 samples** | **9.5** | **.0035** |
| 32 samples rendered at 67% | 13.9 | .0132 |
| 24 samples rendered at 50% | 10.1 | .0161 |

- **Render finals at full size with 16 samples** (`"samples": 16` on the shot). Fewer samples lose far less than fewer pixels; `scale` is only for shots that are soft by nature (night rain, fog, underwater).
- Measured through the kit on real clips, 22/12: house 1080p60 at 16 samples 7.2 s per frame (240 frames, 29 min), kitchen at `scale` .75 2.3 s per frame. No flicker at 16 samples in either. A 540p draft at 12 samples costs 1–4 s per frame.
- One minute at 1080p60 is about 7–8 hours for a scene as heavy as the house and 2–4 for a room; 4K is about four times that. Plan which shots deserve it, render at night, and tell the user the hours before starting.
- Memory: kitchen 4.9 GB, house 7–8 GB, bridge 2.3 GB. For the house use a guard cap of 9–10 GB.

`guard.sh 9 blender -b shot.blend -P bench.py -- <percent> <frame> <out dir>`


## 4K finals

- `night.py <ep> --final` rebuilds every blend with the environment variable `FINAL_W=3840` and then renders JPEG frames in chunks; a stopped queue goes on where it was. It compares a small still with the approved draft and writes `DIFFERS` when the picture changed (`--any` = render all the same).
- **Textures:** `done(OUT, colour, data)` shrinks pictures to the given caps. In a `FINAL_W` build `closeup.need()` measures how near the camera comes to each surface and raises the caps only there. Soft walls at 4K = caps too low, not too few samples.
- **Memory:** fog is what fills a 16 GB machine at 4K. `volumetric_tile_size '4'` costs about 2 GB more than `'8'`: use `if os.environ.get('FINAL_W'): S(bpy.context.scene.eevee, 'volumetric_tile_size', '8')` in scenes near the cap. Give a shot its own cap with `ram=` in the plan.
- **Measured at 3840×2160, 8 samples:** 1.7–3.3 s per frame for open scenes, 6–9 s for rooms with fog and fur, 13 s for the heaviest kitchen; peak 5–10 GB. A video of 5.5 minutes with 70 Blender shots needs about 38 hours.
- **Every trial through `tools/lab.py`** (a lock plus a pause of the queue, one builder at a time, the shot's own grade on the still). When it answers BUSY, the pictures on disk are the old ones.
- **Look at motion before the 4K render**, in a 540p draft of each new or changed shot. Stills hide a jump, a frozen animal, a flicker.

## Old, broken and overgrown things

| need | use |
|---|---|
| brick wall with fallen plaster | `masonry(name, u0, u1, z0, z1, keep, at, brick, plaster, mortar, axis, bare, holes, damp, gaps, bats)`; `bats` + course noise against an edge like a ladder, `gaps` for windows |
| a thing that falls over, pieces that fly and land | `wreck.topple`, `wreck.fly` (keeps a sandpile slope), `wreck.tear` for a trunk that rips |
| textures on moving meshes | `wreck.stick(mat, o)` or `wreck.ride(mat)`; world-space moss and grime swim otherwise. `ShaderNodeVectorTransform` WORLD→OBJECT returns zeros: use Texture Coordinate 'Object' |
| old bark | `pbr('japanese_camphor_bark', .95, tint=(.235, .262, .225), bump=1.5, moss=.52, sat=.34, grime=.75, lichen=.45, streaks=.3, rag=1.9, mossy=(.034, .050, .014))`; `rag` breaks the straight line where moss ends, a bright `mossy` looks like green socks |
| strangler fig | `strangle(heart, crest, feet, …)` for the roots, then `skin([roots, crown limbs], .022–.028)` melts them into one body; without `skin` the roots look like sausages. Crown wider than the roots |
| rough, twisted wood | `gnarl(o, amp, flutes, seed)`; roots that must stay out of an area: `roots(…, shun=…)` |
| rain close to the lens | `rain()`: `loc[2]` is the BOTTOM of the box. Streaks are .22–.45 m long: shorten the mesh to 5–16 % and use about eight times as many |
| falling water | many fine streaks with a little emission (.10), a low thin crown, small beads; never one smooth sheet |
| overgrown mounds | super-Gaussian exponent 6–7, little warp, hardly any ferns on top, or a ruin under soil reads as a round hill |

## Whole episodes: the draft queue

`python3 tools/draftq.py --log q.log --pause pause [--build-only] [shot …]` (example: `con-nguoi-bien-mat/tools/`) builds and renders every Blender shot one after another as 540p clips, checks the length against `timeline.json` before each shot and retries failures in a second pass.

- A blend is rebuilt when its note `blender/out/<shot>.sec` is missing or the shot's length changed. Changed a script? Delete the note.
- Every episode can use `_kit/night.py` (same idea, reads `sets` from ep.json, also `--final`, resumable); `_kit/cost.py` measures what a final will take.
- Touch the pause file to free the GPU for a still: the queue waits before the next shot (30 minutes at most) and writes `PAUSED`.
- Build with ABSOLUTE paths. A blend built with a relative path loses its textures (magenta).
- Never leave a script half edited while the queue runs: one atomic edit.
- After changing which shots a line has, or a voice take, run `mtn.py <ep> fit` before anything else.
- `--ids a b c` takes spaces, not commas.
- Pace on the M4: 65 shots in one night at 540p, 1.5–5 minutes each. Exteriors with woods took 10–35 minutes; `"fast": true` on a shot (6 samples, half shadow resolution, draft only) cuts a third and looks the same at 540p.

## Set helpers (`engine/blender/sets.py`)

`from sets import *` brings `cine`, `vn`, `dog` and everything below; it reads `OUT`, `SHOT`, `SEC` from the command line. Written for "Nếu loài người biến mất"; look there (`con-nguoi-bien-mat/blender/*.py`) for each one in use.

| need | use |
|---|---|
| start / finish | `start(samples)` … `haze(…)` last … `done(OUT, 1536, 768)` |
| a light or value that changes at a given second | `knob(obj, prop, [(sec, value), …])`; two keys at the same second must be .01–.03 s apart |
| a lamp for one thing only | `link_light(lamp, [things], only=True)`; without `only` the lamp leaves these things alone. `no_sun(things)` does the same for the sun |
| fog with a direction | `haze(reach, h, color, eye, z0, to=(elev, azim), glow, p, base, patch, strength)`, one volume with noise. `reach` = METRES until things sink (`haze(60, 3)` = light morning mist, `haze(.004)` = a white-out). Separate puffs look like grey eggs |
| dust, spray or smoke from one place | `billow(base, size, t0, density, color, life, scale)`: one still box with a torn front that spreads and thins, plus its own soft lamp. Not `puff()` for anything near the camera |
| dust in the light | `motes(center, size, n, …)`. A mote close to the lens turns into a white ball for a few frames; `done()` takes such motes away (`clear_lens`). Older blends: `blender -b shot.blend -P dustscan.py -- --fix` |
| water, cloth or a crowd simulated elsewhere | `cached(name, frames, faces, mat, rate)` streams a shape for every step from disk (`blender/cache`) |
| night sky | `starry(center, tilt, strength, fill, tint)` |
| forest, far trees | `woods()`, `light_tree()`, `backwoods`. Never the scanned tree by the dozen |
| grass and weeds that grow | `blades(…)`, scale animated from .0001 in all three axes; `tufts(ground, n, where=lambda p, n: …)` takes point AND normal |
| paint, stains, mud, drips | `paintv` + `stain`, `muddy`, `drops` |
| breaking things | `chunk`, `ragged_slab`, `crumble` (and `shatter` for a bowl, in `con-nguoi-bien-mat/blender/dat.py`); the pieces wait hidden, the whole object hides on the frame of the break |
| soil in section | `layers(D, L)` + `over(C, m, c)` + `soil`, `tint`, `bone` |
| a dog | `dog(loc, rot, clip, start, speed, size, hair, pose, coat, belly, lie, kids, then, blink, tail, jaw, breath, lids)`: a real-looking Labrador, credit line required; see "A dog that acts" |

- `boxes()` takes DEGREES, everything else radians.
- `pbr(rough=…)` is a pair (offset, factor).
- HDRI rotation for the wanted sun: `rot = 182 − azimuth` (`SUNNY`, `DAWN`). Check with one still.
- Water and glass: `visible_shadow = False`, or they darken everything below.
- Moss on roofs ≤ .10. Yellow walls under pure blue light turn green: add a little warm fill.
- Count triangles of wide sets before rendering. Above about 8 million the guard kills the render near the last frames; make far houses lighter.
- **Flood:** a height field that rises (`bed04.py` + `tools/flood.py`), shoreline from the terrain itself, wet band above it.
- **Slow growth or collapse:** keep the camera slow and let ONE thing happen per shot, with its moment noted in seconds so the sound can land on it.
- **Scenes to copy from:** `engine/blender/examples/` (index in its README): forest, car and bus bodies, rooster, sparrow, kitchen, stairs, clothes on a line, running water, power station desk, Long Biên bridge, city roofs.
- **Memory of a 4K frame is the real limit on 16 GB.** Fog tile `volumetric_tile_size '8'` saves about 2 GB against `'4'`. "Shadow buffer full" → `shadow_pool_size '1024'` and no shadows on small fill lamps. Let `night.py --fit <ram.json>` choose the order: it takes the heaviest shot that fits the free memory and learns every shot's peak.
- `fog()` puts the BOTTOM of its box at `loc z − 1`: for a room pass z ≈ .95, or a level fog edge shows. An area lamp standing inside a bush burns its leaves white → place it in front.
- **Black patches that wander over far walls while the camera moves** = two planes a few cm apart (z-fighting). The camera's default near plane (`clip_start` .02) leaves no depth precision beyond about 200 m. Set it: .3 at ground level, 12 for a drone shot, 60 for a far skyline. Close open joints with narrow strips, never with one dark plane behind the whole wall: it also hides glass and window frames. One still does not show this: run `_kit/tools/flick.py` on the clip.
- `haze(far=N)` with N beyond `clip_end` shows a grey polygon in the sky. Raise `clip_end` too.
- `stain(…)` works on a COPY of the material unless `new=False`. A tint that seems to do nothing is usually this.
- Hazy daylight outside: grade 'neutral' plus a small contrast `look`. 'dawn' and 'day' turn it orange or milky.
- Many thousand separate objects make every frame slow to start (18,000 objects: 7 s a frame even at 540p). Join what never moves.
- Clothes, flags and rags: closed rings of vertices with folds, turned 35–55° to the camera, keyed every 5 frames. Flat sheets look like icons. A low sun exaggerates `bump` (.9 looks like sand, .22 is right for concrete).
