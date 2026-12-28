# Camera, light, composition

Every shot is chosen the way a photographer chooses one: where do I stand, what is in front of me, where does the light come from, what will change while I hold. Write that down before opening Blender or three.js.

## Shot spec (one per shot, in the storyboard)

```
A08  4.5 s  19 mm f/2.8, camera 0.95 m, 11.6 m from the house, push 1.4 m
     fg fern leaves, soft · mid lane with puddles, power pole · bg row of five houses, trees behind the roofs
     sun raking from the right, 36° up, 4300 K; shadow side stays open
     change: curtain of roots sways, light reaches the third floor
     says: "Hai mươi năm sau, hạt si đã thành cây."
```

Millimetres, metres, degrees, kelvin, seconds. Words like *epic, stunning, cinematic, beautiful* are banned in a spec because nobody can render them.

## Lens and height

| job | lens (full frame) | vertical fov | camera height |
|---|---|---|---|
| a place, a street, a storm above roofs | 18–24 mm | 67–53° | 0.35–1.2 m, or far above |
| a person or an object in its place | 28–35 mm | 46–38° | eye level of the subject |
| an object that matters | 50–85 mm | 27–16° | level with the object |
| texture, seed, crack | 85–135 mm close, f/2–2.8 | 16–10° | millimetres off the surface |
| far range, moon, flock, compression | 135–200 mm | 10–7° | anywhere with clear air |

- **Low is grand.** Below one metre a lane becomes a canyon. Eye-level 1.6 m is what a phone sees; use it only when the shot *is* a person looking.
- Keep verticals vertical on architecture: tilt less, step back, or crop.
- **Shallow focus is for faces and small things.** On a street, a bridge or a square, f/2–2.8 reads as a toy model, and viewers call it blurry. Exteriors: f/5.6–11. Inside a room with one subject: f/3.5–5.6. Only one kind of softness per shot: haze or shallow focus, not both.
- A finished scene can be cleared up without a new build: `"clear": [f, haze, air]` on the shot multiplies the f-number, the haze and the density of the air volumes (`[2.5, .6, .6]` = much deeper focus, thinner haze and air).
- From orbit: 28–30 mm, horizon in the upper third, curve visible. That is how station footage looks.

## Composition

1. **Three depths in every wide**: something dark and soft within two metres, the subject, something pale far away. One of the three moves against the others.
2. **Look along things, never straight at them.** A house facing the lens between two blank walls looked like a game level; the same house seen three-quarter along a row of neighbours looked like Hà Nội. This single change did more than any material work.
3. One subject. It sits where the light is, on a third or dead centre, never "somewhere in the middle".
4. A size cue people know: a bowl, a door, a scooter, a person about 24 px tall for grandeur.
5. Break symmetry between neighbours: floor heights, paint, age, clutter. Things that lean, sag and miss.
6. Leave room for text in the storyboard, not afterwards.

## Movement

- Move because something is revealed, reached or left. The end frame must be better than the first one.
- 1–5 m over a shot on ground level, close to constant speed, `ease` 0.10–0.15. **Cut while it still moves.**
- The camera never shakes: no hand-held noise, no gate weave. Weight comes from slow starts, parallax and motion blur.
- Never the same move twice in a row, never the same move and size twice in a chapter. `check.py` flags it.
- One locked-off wide with something large moving inside it is worth more than a third push-in.
- No zooming into photographs.
- **One curve from start to end.** Sample a speed profile (fast rise, long soft landing) at 13–19 evenly spaced marks and give camera, target and focus the same marks. Hand-placed marks at uneven times make the camera overshoot and spring back; viewers feel the lurch even when they cannot name it.
- Probe a long drop or crane before rendering: `blender -b shot.blend -P engine/blender/campath.py -- "(x,y,z)"` prints speed per frame. After rendering, measure every SHAKE? flag of `check.py` with `engine/finish/jit.py`: moving subjects raise false alarms, a sign change in mid-move is real.
- A focus pull has its own clock: `rack_at=(.3, .65)` = start and end as fractions of the shot. Hold the first subject sharp for at least a second, and let the pull finish before the cut.

| move (`shot(move=…)`) | use |
|---|---|
| push | attention grows; record, seed, face of the house |
| pull | the subject turns out to be tiny or alone |
| truck | long things: a street, a bridge, a dyke; foreground sweeps past |
| reveal | start behind a wall, trunk or wreck and slide out |
| crane / rise | from one lane to the whole city |
| drop | through a floor, soil, water |
| orbit (≤ 25°) | one sculptural object; more degrees look like a product demo |
| follow | rigid with a moving subject: a drifting pot, a boat |
| rack | two ideas in one frame; focus travels, camera does not |
| static | something else does the moving |

**The recurring angle.** A video with one place in it has one signature angle. It returns, to the centimetre, at each time mark, and the changes do the talking. Save eye, look and lens as constants and import them in every scene file.

## Light

| look | sun | colour | notes |
|---|---|---|---|
| early morning, interior | 15–21° through a window | 3700 K | room fog 0.013, fill low, one patch of sun on the subject |
| golden | 12–26°, behind or beside the hero | 3500–4300 K | rim light on edges, pale blue haze far away |
| clear day | 34–48°, behind the camera to one side | 5400 K | never flat frontal |
| under leaves | 48–60° | 4900 K | dapples, backlit leaves |
| storm | soft, low | 7500 K | one warm practical (a bulb, a window) to hold the eye |
| night rain | 28°, behind the subject | 8800 K | silhouettes, sun glitter on water; lightning for one or two frames |

- Light from the side or behind. Light from the camera kills form.
- Something in frame is near black and something is near white, both small.
- Two colours, warm against cool, one of them clearly the owner.
- Air is a material: far things paler and bluer. Too much and everything is soup. Working densities are in `blender.md`.
- Avoid the sepia sunset, thick orange fog, uniform blue night, neon rims.

## Sequence

Wide → close → detail, or the reverse to hide what it is. Give each chapter one establishing wide, one real close-up, one frame you would print. Between chapters use a match: circle to circle (bowl to moon), line to line (root to river), the same angle in another year.

Shot length 2–4 s, up to 6 s for the frame you would print, 8 s only when something is happening all the way through. One action per shot.
