# Editing, sound, grade

## Cutting

- The cut follows the voice: a new picture lands on the word that names it, or 4–8 frames before it. Never after.
- **Cut on movement.** Both shots are moving, in directions that agree or clash on purpose.
- Straight cuts by default. A cross-fade (0.4–0.6 s) means time has passed; use it a handful of times. Fade to black once, before the last chapter at most.
- Median shot length 2.5–4 s. Three quick shots, then one that is allowed to stay. If every shot lasts the same the video reads as a slideshow, however good the shots are.
- No shot, and no near copy of a shot, appears twice, except the recurring angle, which must show a change visible in one glance.
- Before the biggest moment take things away: music out, voice silent for 0.8–1.5 s, one natural sound. Then the hit.
- A hit needs room *after* it too. When the next sentence follows at once, the crash has to be turned down or it covers the words. Put 1–2 s of silence into the take itself (`_kit/pause.py`), and let the shot grow with it.
- Match cuts worth planning in the storyboard: steam → fog, bowl → moon, root → river seen from above, sparks → stars.

## Text on screen

- Every number and every process in the voice has a sign on screen while it is spoken.
- Light text with a soft halo, never a box, never more than one card at a time, above y ≈ 900 at 1080p so captions fit.
- Numbers belong *in* the scene when possible: a water mark on a wall, a date on a gate, a ruler of depth along a cliff.
- Timelines are 3D places you travel through, not bars.
- Any map or globe that shows Việt Nam carries Hoàng Sa, Trường Sa and Phú Quốc, labelled.

## Sound

Order of work: voice, natural sound, music last. −14 LUFS, true peak −1.5 dB, one static gain over the whole mix so that silence stays silent.

- **Three layers per scene**: a bed (room tone, rain, crickets, river), one or two things you see (cooker click, drip, creak), one far away thing (a dog, a train horn, thunder). Real recordings, Mixkit or Freesound CC0.
- Sound may arrive before its picture by 0.3–0.6 s. That one habit makes cuts disappear.
- Distance is heard: thunder 2–4 s after the flash, a far collapse arrives late and dull.
- Music follows scenes: one cue per chapter or two, different colours, about 11 dB down under speech, silent at the turn. Offer the user two versions when the mood is in doubt.
- No whooshes on titles, no risers before every fact.
- Levels that worked on the house episode, next to a voice at −17 dB: music −30…−38, beds −30…−38, things you see −20…−26, one main hit per chapter above the voice. Measure clicks and cracks by their peak, not by their loudness.
- After every mix read `audio/out/levels.json`: any effect within 8 dB of the spoken words that is not the moment's hit goes down.
- Listening is still the user's: send the draft with the three loudest moments named.

## Grade

```
python3 engine/finish/grade.py measure clip.mp4
python3 engine/finish/grade.py apply raw.mp4 graded.mp4 --look jungle --grain .7
```

Looks: `dawn day jungle storm night space neutral`. One look per place and hour, kept for the whole episode. In the kit put `"grade": "jungle"` or `{"look": "jungle", "amount": 0.8}` on a shot: the ungraded render is kept, so a new grade costs seconds, not hours.

- **Measure, do not guess.** Finished daylight picture: p1 5–10, p50 75–100, p99 210–235, mean saturation .40–.50. Night: p50 30–45. Deepening the blacks pushes saturation up; the tool trims it back, look at the `sat` it prints.
- Order: exposure and black point → look → upscale to 4K → halation, vignette → grain last. Grain added before upscaling turns into worms.
- Neighbouring shots match in black level and in the colour of white things. Put them side by side as stills before rendering the sequence.
- NASA and stock clips get the same grain and halation as the renders, otherwise the joins show.
- **"The picture looks blurry" has three causes, in this order:** the 540p draft itself, haze and shallow focus in the scene, glow and grain in the grade. Fix them in that order. In the grade: `clar` (local contrast, draft .26, 4K .22), `sharp` (draft .7, 4K .5), `halo` .5, `grain` .55. The kit keeps these in `DETAIL` for every Blender shot; a shot's own `grade` dict wins. In the scene: `clear` on the shot (see `camera.md`).
- Tan fur turns orange under `day` and `dawn`. Shots with a golden dog: `neutral` with `look=dict(warm=.05, contrast=1.06)`, and a little less saturation when the room itself is warm.
- `space` with `--amount .6` for pictures that are mostly black.

## The assistant editor

```
python3 engine/finish/check.py <ep>/exports/final-540.mp4 --edl <ep>/timeline.json --sheet sheet.jpg
```

Reads every frame and lists per shot: length, camera move, speed, and flags. Run it on every draft **before** the user sees it.

| flag | do |
|---|---|
| TWIN of n | replace one of the two, unless it is the recurring angle |
| SAME MOVE | change direction, size or make it static |
| LONG | split it, or give it an event half way |
| FLASH | lengthen or drop |
| DUP | frames repeated: the shot was rendered at 30 and played at 60 |
| SHAKE? | look at it; water and leaves can fool it |
| DEAD | nothing moves: add air, water, light or a move |
| DARK / FLAT | check on a phone at half brightness |

It cannot judge taste. The contact sheet can: view it at arm's length and ask whether it looks like one film or twenty. On the black hole episode, which the user scored 5/10, this sheet shows the same black hole in the same star field over and over; that is the score explained in one picture.
