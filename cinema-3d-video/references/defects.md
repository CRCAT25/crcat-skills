# Defects that got through, and how to catch them

From the finished drafts of "Nếu loài người biến mất" (99 shots, 42 findings after the user had already said yes to the draft, plus those of the second round). Every line happened. Go through the list with the storyboard, again with the 540p draft, again with the 4K shots. Full list with fixes: `case-studies/con-nguoi-bien-mat/tools/findings_4k.md`, `findings_vong2.md`.

## Across a cut (look at the last frame of A beside the first frame of B)

| Seen | Rule |
|---|---|
| Traffic light counts 45, 44, 43, next shot shows 45 again | A clock, counter or phase carries on over the cut |
| Trees green in one shot, bare or beige in the next | Same street = same leaf material, same haze tint |
| City already dark, next shot opens with a lit display and goes dark again | An event happens once. Decide in which shot |
| Bridge falls, two shots later all spans stand | Keep a "state after" list: what is broken, wet, overgrown, dead from which shot on |
| Dense old forest, next shot a trimmed lawn with young trees | Same place and year = same vegetation |
| Table burnt pale in one shot, brown wood in the next; one shot much paler than its warm neighbour | Same prop = same material and sun; compare grades side by side |
| Model repaired in one shot, old version still in two others | After a repair, grep every shot that uses the thing |
| Lamps on in a real clip days after the power cut | Clips obey the story's state too |

## Picture against voice

- A number on screen says exactly what the voice says: "hơn bốn trăm" = "Hơn 400", never "400". The prefix must survive the count-up animation, in every card.
- "Đêm lặng gió" is a night picture. "Đàn chó ngủ" is dogs lying down. "Bằng cổ tay" is a wrist-thick jet. Read each line again beside the still, word by word.
- A clip shows the thing named, not something near it: a yellow-vented bulbul is not a chào mào, a cooling tower is not a stadium. Vietnamese viewers know their birds, trees, street signs and pots.
- People, clothes and tools fit the year on screen; after people vanish nobody is left in the picture.
- Old things look old: no clean sandals after thirty years.

## Physics

- Steel does not sag like rubber: it bends a little, snaps at a joint, rigid pieces fall, torn members and a gap stay.
- A wall or tree does not tip as one flat plate: bricks break off, dust, the mass sags, hits, settles (`wreck.py`: `ride()`, `plate()`). Cut at the impact. If the result is dark, put the lightning flash just after it.
- A crumbling ceiling is plaster flakes, not floor tiles (`vua()` in `examples/trong.py`).
- Broken pieces contain only what was in the thing before. No disc of soil out of an empty bowl.
- Floating things sit half in the water, with a waterline.
- Jumping animals: a real arc with moving legs, or cut as the feet leave.
- Nothing begins in mid-air: roots, vines, struts, ropes. Follow both ends of every long thin thing. No trunk cut flat against the sky.
- Nothing appears from nowhere in the picture. Step through any growth or collapse at 15 fps.

## Light and surface

- Light that pops in the last or first frames, haze that switches on: haze and lamps are constant from frame 1 or ramp over the whole shot. Run `_kit/tools/flick.py` on every finished clip.
- Burnt white on tables, bowls, animal legs: lower the sun on the thing, not the exposure of everything.
- The brightest spot belongs to the subject. Look for stray white blobs and pale props at the edge.
- Steam and mist: soft, thin, no grille shadow printed on it, no cones. A fog box that ends at a height cuts the sunbeam in a straight line.
- Foam and boiling water: no thread-like scribbles, no hard flakes.
- Glass of water near the lens: test it at 100 % or move it away.
- Plastic look: glossy leaves, two-colour sprouts, droppings like cream, toy-yellow walls. Raise roughness, add veins and dirt, lower saturation.
- Clean boxes, flat green strips, straight-edged black slabs read as unfinished. Every surface over about 5 % of the frame gets texture, edge wear and something lying on it.
- Rows of equal mounds read as graves; vary size, height, overlap.
- Far facades flicker black when a plane lies a few cm behind another: move the camera's near clip out (12 m, 60 m) or make the gap a real strip.

## The dog (or any hero animal)

- Eyes carry the shot: open lids, amber iris, one catch-light, no fur across the opening. Check 100 % crops at four frames, not one.
- Ears: thick, soft edge, small lifts. No serrated hair seam at ear root, neck or throat.
- Sleeping = curled, breathing. A pack = different poses, some far or half hidden, hair count lower at the back (memory).
- The user picked the look himself: Labrador by kenchoo (CC BY 4.0, credit line needed). Ask for a reference picture of a hero animal *before* building one.

## Text

- Labels never touch the frame edge during a push-in: fade them first.
- One mark for one thing: a pointer ends in a thin ring on the object, not in a second dot beside it.
- Readable on a phone: check the 540p frame at 25 % size.

## A repair can make it worse

Compare each repair with the approved draft, same frame, side by side. In round two the dog's eyes had become worse than before. Verdicts are only "đạt" or "chưa", with the frame number.
