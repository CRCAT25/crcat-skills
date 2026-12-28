---
name: cinema-3d-video
description: Make a cinematic Mẹ Thiên Nhiên video, from idea to delivered 4K60 file, with photoreal Blender and three.js scenes, scripts that sound like a Vietnamese storyteller, planned camera work, film grade and a frame-by-frame edit check. Use for every new MTN video ("làm video về …", "làm tập mới", "Nếu … thì sao", "viết kịch bản", "dựng cảnh 3D", "làm đẹp hơn / điện ảnh hơn"), for continuing one, and for judging or fixing shots, camera angles, colour, editing or a script. Replaces science-doc-video, oneshot-3d-science-film and oneshot-journey-film for new videos.
---

# Cinema 3D video

Reply to the user in Vietnamese. The measure is the user's eye: earlier drafts got 2, 3 and 5 out of 10 for looking like a game, being slow, and repeating themselves. The pictures come first, and one honest look at a still is worth more than an hour of rendering.

## What we make

- **4–6 minutes**, one question or one story, usually "Nếu … thì sao". On this channel those reach 100–280 thousand views; the 13–21 minute explainers did not.
- 60 real frames per second, 4K final when the budget allows, 540p drafts.
- One thread from first line to last: a thing, a house, a person's place, seen again and again as it changes.
- 60–90 shots, 2–4 s each, with a few that are allowed to stay.
- Say "video", never "phim". No "Hạt bụi" in titles. No camera shake.

## Read before doing

| Doing | Read |
|---|---|
| Idea, script, narration, titles | `references/script.md` |
| Storyboard, any camera, light, composition | `references/camera.md` |
| Any Blender scene | `references/blender.md` (sets, trees, spray, dog: import from `engine/blender/{cine,sets,vn,dog}.py`, don't rebuild them) |
| Any three.js scene | `references/three.md` |
| Cutting, text on screen, sound, music, colour, `check.py` | `references/edit-sound-grade.md` |
| Before showing anything to the user; planning time | `references/gates.md` |
| Downloading or reusing anything | `references/licenses.md` |
| `ep.json`, kit commands, review page | `<projects>/_kit/README.md` |
| Script markup and Vibi takes | `../science-doc-video/references/script-voice.md` |
| **Checking a storyboard, draft or 4K shot** | `references/defects.md`: the mistakes that really got through |
| 4K queue, joining, final checks | `references/final-4k.md` |
| Title, thumbnail, upload, delivery, cleaning | `references/publish.md` |
| How a whole video was made, with script, PLAN, fact table and scenes to copy | `case-studies/con-nguoi-bien-mat/README.md`, `engine/blender/examples/README.md` |
| Small tools (lab, queue watch, checks, footage search) | `<projects>/_kit/tools/README.md` |
| Shorts | `../oneshot-3d-science-film/references/shorts.md`; full-height vertical cuts: `'full': True`, see `shorts` in `_kit/README.md` |

## Which tool for which shot

| Kind | Tool | For |
|---|---|---|
| A | **Blender** (Eevee, scans) | anything a person could stand next to: houses, streets, forests, rooms, water at eye level, bridges |
| C | **three.js** (`engine: "cinema"`) | space, planets, Earth from orbit, cities at night from above, journeys through scale, particles, thousands of moving things |
| B | **Real clip** | living animals, crowds, surf, fire, aerials of real landscapes; graded to match its neighbours |
| D | **Text in the scene** | numbers and dates over a moving picture; never a slide |

If a shot is mostly nature or architecture and is on screen longer than 2 s, it goes to Blender. If three.js would have to fake grass, plaster or wood up close, it goes to Blender. The `explainer-video` look the user liked is for size comparisons and maps.

## Order of work

1. **Idea and script** → gate 1. Facts in `sources.md`, script in `script.md`, every number and claim in `fact-check.md` before the voice is bought. Ask for a reference picture of the hero (animal, house).
2. **Voice**: `parse_script.py`, `vibi_tts.py <ep> est`, **ask**, then `run` and `takes` → gate 2.
3. **Storyboard**: each shot in the spec form of `camera.md`, `director_review.md` → gate 3. Licence of every clip checked here; go through `defects.md`.
4. **Look**: the hardest place first. Clay preview → light → materials → air → grade. 3–5 stills → gate 4.
5. **Sample** 20–30 s with everything on → gate 5.
6. **All shots** at 540p, on the user's screen as early as possible, even rough. `check.py`, `defects.md`, fix, → gate 6. With each new draft: a list of exactly what changed.
7. **Final** as in `final-4k.md`, watch it whole → gate 7. Then `publish.md`.

Work without stopping between gates. Give the user pictures at each gate, not descriptions.

## Commands

Run kit commands from `<projects>` (`ai-video-projects/`). `S` is this folder.

```
python3 _kit/mtn.py <ep> new                                  # once
python3 <ep>/tools/parse_script.py <ep>/script.md <ep>/tools/lines.json
python3 _kit/vibi_tts.py <ep> est                             # credits: ask before run
python3 <ep>/tools/build_shots.py                             # PLAN -> ep.json
python3 _kit/mtn.py <ep> fit status --draft
python3 _kit/mtn.py <ep> shots --draft --only B,C --j 2       # A alone, afterwards
python3 _kit/mtn.py <ep> join audio mux srt --draft
python3 _kit/mtn.py <ep> review --draft --port 8797           # page for the user; --port 0 only rewrites it
python3 _kit/animatic.py <ep>                                  # voice + stills, before any long render
python3 _kit/cost.py <ep> <sid …>                              # hours of the 4K final: measure, never guess
python3 _kit/night.py <ep> [--final]                           # unattended queue: builds, renders, retries once
zsh _kit/tools/assemble.sh <projects> <ep> <log> [--draft]    # join, audio, mux, srt, review page
python3 _kit/mtn.py <ep> shorts                               # after the long join

S/engine/blender/b.sh build <shot.py> <x.blend> [seconds]     # then: still · clip
node S/engine/three/render.mjs <out.mp4> --film <film name>   # or <dir> --stills t1,t2
python3 S/engine/finish/grade.py apply <in> <out> --look jungle
python3 S/engine/finish/check.py <video> --edl <ep>/timeline.json --sheet <sheet.jpg>
guard.sh 8 <any heavy command>                                # _kit/guard.sh
```

`ep.json` for a new episode: `"engine": "cinema", "fps": 60, "out_fps": 60, "interp": false`, and `"w": 3840, "h": 2160` for the final. On a shot: `"grade"` (look) and `"scale"` (Blender at a fraction, upscaled before grain).

## Paths

Set `MTN_PROJECTS` (default `~/ai-video-projects`; holds `_kit/` and `assets/`) and `CINEMA_SKILL` (default `~/.claude/skills/cinema-3d-video`). Not bundled: the kit (`mtn.py`, `guard.sh`, voice and queue tools), Poly Haven and NASA files, and the Labrador model. Run `npm install` in `engine/three` once.

## The machine

M4, 16 GB, one heavy render at a time, always through `guard.sh` with a cap of 8 GB (9–10 for the house scene). Check `memory_pressure` and running Blenders first; another session may be working for another channel, never stop it. Background waits end by themselves within 30 minutes. macOS has no `timeout`. Work out the render hours (`gates.md`) before naming a date. A closed lid stops everything: ask the user to plug in and leave it open before a night of rendering.

## Ask first

Ask before: spending voice, ElevenLabs or vidIQ credits; publishing, commenting, pinning; deleting for good (Trash is fine for approved cleaning); any commit or push; a new binary or an unknown repository. Never open VoiceStudio, never use the YouTube API, never print the Vibi key, never untick YouTube's synthetic-content box.

## Delivery

Copy the approved file, captions, thumbnail, Shorts and `publish.md` to `videos/<Tiêu đề>/`, strip metadata, compare copies with `cmp`. Full tags on every video. Title, thumbnail and description above 80 in vidIQ. The only like/subscribe line is the last one, joined with "muốn xem gì tiếp?", which is also the pinned question.

## Afterwards

Write what the user praised or rejected into the matching file in `references/`, one line, with the reason. This skill gets better only that way.
