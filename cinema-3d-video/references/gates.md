# Gates: when to stop and look

The earlier drafts that scored 2, 3 and 5 out of 10 were all fully rendered before anyone looked hard. Each gate below is cheaper than the next one. Do not skip forward.

| # | Gate | What exists | Who | Passes when |
|---|---|---|---|---|
| 1 | Script | `script.md` + `sources.md` | user | they say so; the eight questions in `script.md` are answered |
| 2 | Voice | Vibi takes, after a yes to the credit estimate | user listens | no wrong word, pace feels like talking |
| 3 | Storyboard | `director_review.md` | you, then user | ten checks below |
| 4 | Look | 3–5 finished stills, one per kind of place, at final resolution, graded | user | "đẹp" about the stills, not "ok" |
| 5 | Sample | 20–30 s with voice, sound, music, grade | user | this is the quality of the whole video |
| 6 | Draft | everything at 540p, voice and music | `check.py` first, then user | notes fixed |
| 7 | Final | 4K60 or 1080p60 | `check.py`, metadata, your own full watch | delivered |

Voice after script and before storyboard, because shot lengths come from the real voice.

Also closed at these gates: **1** `fact-check.md` (claim, source, verdict; later also cards, labels, description, thumbnail) · **3** licence of every clip (`licenses.md`) · **3, 6, 7** the list in `defects.md`, above all what changes across each cut. On "Nếu loài người biến mất" these came after the approved draft and cost 42 repairs and 17 replaced clips.

## The ten checks (storyboard, stills, draft)

Ask for every shot. One "yes" is a defect to fix or a shot to replace.

1. Is this angle the one everybody uses for this subject?
2. Is the frame flat: subject centred, horizon in the middle, nothing leading in?
3. Does the camera do something no real camera rig could do pleasantly, or shake? (The user does not want shake, not even a little.)
4. Are there fewer than three layers of depth?
5. Is the light coming from nowhere in particular?
6. Does it look generated or like a game: clean surfaces, equal spacing, no air, even light?
7. With the sound off, does the shot fail to say what the voice says?
8. Has the video already said this in a picture?
9. Is there a better place to stand: at the water line, straight up, on the ground, very close, through something, in silhouette, from far with a long lens?
10. Would a real clip do it better? Living animals, crowds, surf, fire close up: usually yes. (Free to use without credit only.)

`director_review.md` is in Vietnamese: a table **Cảnh / Hiện tại / Lỗi / Quyết định (giữ, sửa, thay, cắt)**, then every changed shot rewritten in the shot-spec form of `camera.md`.

Whole-video conditions:

- No shot fails 6 or 10.
- Every chapter has one wide shot that shows the place, one close shot, and one with a real foreground.
- No two neighbours share both move and size. Nothing sits still for more than 8 s.
- Everything counted or explained by the voice is visible while it is said.
- In a disaster video the damage is seen from the ground, in Việt Nam or a place the viewer can picture, within the first 30 s, and it grows.
- Maps and globes: Hoàng Sa, Trường Sa, Phú Quốc.
- People, if any: from the side or behind, in moody light, no front close-ups of generated faces.

## Looking honestly

- Crop to 100% in four places before showing a still: corners, contact points with the ground, the edge between subject and sky, the darkest area.
- Compare with a photograph of the same kind of place, side by side. Name three differences. Fix the largest.
- Watch the clip once at normal speed without stopping. The first thing that pulls the eye away from the subject is the defect.
- Tell the user what is still wrong. They will see it anyway.

## Render budget

Write this down before promising a date. Measured seconds per frame are in `blender.md` (Cost) and `three.md`.

`hours = seconds of picture × 60 × s/frame ÷ 3600`

Ways to fit, in this order: fewer Blender shots but the right ones · lighter settings from `bench.py` · render at two thirds and upscale (`scale` on the shot, only for naturally soft shots: rain, fog, underwater) · a three.js version. Never by dropping to 30 fps with doubled frames, never by stretching a shot.

Only one heavy job at a time on this machine, always through `_kit/guard.sh`. Another session may be rendering for another channel: look first, never stop it.
