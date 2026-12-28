# From approved draft to finished 4K60 file

Measured on "Nếu loài người biến mất": 5 min 31 s, 99 shots, 84 in Blender. The 540p draft took about a day and a half, the 4K about three days, of which 22 h were lost with the lid closed.

## Before the queue starts

1. **Licence of every clip**: `python3 -I _kit/tools/mxscan.py <root>`. 17 clips had to be thrown out after the draft was approved because they were Mixkit *Restricted*. Do it while planning; see `licenses.md`.
2. **fact-check.md complete**, voice, cards, labels, description, thumbnail. A wrong number found now costs a card; found after the render it costs shots.
3. **Defect round** on the draft with `defects.md`. Repairs follow a written brief (example: `case-studies/con-nguoi-bien-mat/tools/SUA_4K.md`): keep framing, move, mood and length; change what is named; still at 50 %, then 100 %; compare with the draft; back the script up first.
4. **Cost**: `_kit/tools/cost4k.sh` on the heaviest shots. 5–18 s per 4K frame, 84 shots ≈ 38 h of pure rendering. Give the user a date with a margin, and say what it depends on.
5. **Tell the user: plug in and leave the lid open.** `caffeinate` does not help against a closed lid.
6. Other sessions share the GPU. Agree who goes first, tell them when done. Never stop their processes.
7. `df`: the 4K chunks need tens of GB (46 GB here).

## The queue

```
cd <projects> && python3 _kit/night.py <ep> --final --any --order light \
   --log <scratch>/final.log --pause <scratch>/pause --pairs <scratch>/pairs --fit <ep>/tools/ram.json <shots …>
```

- Run it as a background task, not with `nohup` or `&`. Interrupted? The same command goes on; finished frames are kept.
- Add or change shots: stop the task, run it again with the merged list.
- `--order light` gives many finished shots early. `--fit` picks the biggest shot that fits into free memory. Exit 98 / LATER = not enough memory now, it comes back.
- Force a rebuild: delete `blender/out/<shot>.sec`. Its first word is the length; read it with `split()[0]`.
- Never touch the .blend or .sec of a shot with half its frames done.
- Test pictures meanwhile only through `_kit/tools/lab.py` (it pauses the queue).
- Watch with `qwatch.sh`, `speed.py`, `remain.py`. Waiters end within 30 min.
- **Look at each shot as it comes out**: three frames, 100 % crops, `flick.py`. Note "đã xem" in NOTES.md. Do not leave all the looking to the end.
- three.js shots afterwards or between: `cshots.py`. 75–230 s each alone, 250–420 s beside Blender. After changing a scene delete `_raw/<shot>.key`, or the old picture is reused.

Keep the top of `<ep>/tools/NOTES.md` true at all times: done, running (with the exact command), left to do, waiting for the user. Sessions end without warning.

## Finish

```
python3 -I _kit/tools/clipchk.py <ep>          # nothing missing, right size, rate, length, colour tags
df -h /
zsh _kit/tools/assemble.sh <projects> <ep> <log>       # join, audio, mux, srt, review page; minutes
python3 -I _kit/tools/cutcheck.py <ep> <ep>/exports/final.mp4            # every cut on its frame
python3 -I _kit/tools/colchk.py <ep> <joined video> <ep>/shots           # colour shift, wrong clip, wrong order
python3 -I _kit/tools/flick.py <clips …>                                 # light pops
python3 S/engine/finish/check.py <ep>/exports/final.mp4 --edl <ep>/timeline.json --sheet <sheet.jpg>
python3 -I S/engine/finish/jit.py <video> <start s> <frames at 30 fps>   # only where check.py says SHAKE?
```

Then decode the whole file once, check about −14 LUFS, look at the contact sheet, watch it whole. All clips are brought to BT.709 limited in `_kit/common.py` (`TO709`, `ENC709`); mixed colour tags were the cause of a visible shift at joins.

Shorts come **after** the long join: `python3 _kit/mtn.py <ep> shorts`, then `_kit/tools/shortcut_check.py`. Shots for full-height vertical versions go to `shots/_v/<shot>.mp4`. Make two unless the user wants more; for this video four were made and two were used.

Fixing one shot later: rebuild that shot, `assemble.sh`, and the Shorts that contain it.
