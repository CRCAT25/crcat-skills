# Case study: "Nếu loài người biến mất thì sao?" (21–26/12/2026)

The first video made completely with this skill, and the model for the next ones. 5 min 31 s, 4K60, 99 shots: 84 Blender, the rest three.js, cards and clips. Public 26/12 11:00, with two Shorts.

## How it went

| Day | What |
|---|---|
| 21–22/12 | Script v1 rejected: "nghe chán lắm", sounds like AI. v2, written as a storyteller around one house and one dog: "duyệt". Voice about 5,300 Vibi credits, asked first |
| 22/12 | Skill and engine built, first pictures: "tôi thấy cũng đẹp rồi đó". 540p first, then 4K |
| 23/12 | User asked why there was still no draft. Then: dog must look like the reference picture; picture looks blurred. Labrador model, sharper detail settings. Draft 5: "làm bản cuối đi, tôi thấy ổn rồi" |
| 23–25/12 | 42 defects found in the approved draft and repaired; 17 restricted clips replaced by own scenes; 4K queue; 22 h lost with the lid closed |
| 26/12 | Joined, checked, "tôi thấy đẹp đó", scheduled the same morning, own thumbnail from the user |

## Why it worked (repeat)

- **One house, one dog, one meal.** Căn nhà số 12 is seen from the first minute to a thousand years later; the rice cooker opens and closes the story. Big facts always return to that kitchen.
- **Vietnamese things**: Long Biên bridge, the Red River dyke, strangler fig on a roof terrace, loudspeaker on the post, chicken bowls, a calendar on the wall.
- **Time jumps grow**: minutes, days, years, dynasties, millions of years, then back to a dinner.
- **A quiet end**: people come home, the dog wags its tail. The disaster makes the ordinary evening precious.
- Blender for all that a person could stand beside, three.js for orbit, map, Voyager.

## What to do differently

1. Show a draft within the first day. A rough 540p with voice stops the "bao lâu nữa".
2. Ask for the picture of the hero (animal, house) before modelling it.
3. Licence check and `fact-check.md` during planning, not after the draft.
4. Defect list (`references/defects.md`) on the storyboard and on draft 1. Most of the 42 could be seen in stills.
5. One sharpness test at full size on day one: haze + depth of field + upscaling + grain add up to "mờ mờ".
6. Fewer Blender shots, or more per setup: 84 shots cost 38 h. Three shots from one set are cheaper than three sets.
7. Plugged in, lid open, before every long render.

## Files here

| File | Use as |
|---|---|
| `script.md` | model of the voice and markup |
| `fact-check.md` | model of the fact table |
| `director_review.md` | model of the review and of "what changed since the last draft" |
| `tools/build_shots.py` | PLAN → ep.json: shots, cues, cards, sound, music, publish text |
| `tools/lines.json`, `tools/parse_script.py` | voice lines and the parser |
| `tools/flood.py` | shallow-water flood (numpy), read by `examples/de.py` (de04) with `examples/bed04.py` as the ground |
| `tools/hanoi.py` | satellite map of Hà Nội for `three/scenes/c_song.js` |
| `tools/paint.py`, `paint86.py`, `paint_wall86.py` | labels, signs, calendar, posters for the sets → `<ep>/assets/paint/` |
| `tools/SUA_4K.md` | repair brief |
| `tools/findings_*.md` | all defects with fixes |
| `three/` | scenes: grid going dark, reactors on the globe, fallout on the wind, old river under Hà Nội, leaving Earth, Voyager, golden record, groove; `films/c_dien_v.js` is a vertical version |

Blender scenes: `engine/blender/examples/`. Paths inside these files point to this episode's folder; change them when copying.
