### F1-1 nga02 @32.6 (should)
What: The red-light countdown goes 45, 44, 43 in nga01 and is still at 43 on the last frame. After the cut, the lights in nga02 show 45 again, so the clock jumps backwards in the same continuous moment.
Verifier: The countdown reads 43 at the end of nga01, then the lights in nga02 read 45, so time runs backwards across the cut.
Fix: Start the nga02 countdown at 42.

### F1-2 phong01 @12.6 (should)
What: In the last 0.4 s before the cut the lighting changes by itself: the window washes out behind grainy haze, the curtains turn from near black to pale grey, and the wall brightens. It looks like a render light popping on, not sunrise.
Verifier: At about 12.55 s (phong01) the curtains go from black to grey within 0.3-0.4 s and a grainy haze covers window and wall; it reads as a pop.
Fix: Keep haze and lighting constant from the first frame, or ramp them over the whole shot.

### F1-3 phong01 @12.85 (should)
What: The water glass on the bedside table (lower left, in focus) looks broken. The upper half is opaque grey and the lower half has hard-edged, burnt-white blocks, so it does not read as clear glass with water.
Verifier: The in-focus glass in phong01 has a grey opaque top and a burnt-white blocky lower half, hard to read as a glass of water.
Fix: Use proper clear glass and water refraction with softer light on it.

### F1-4 be03 @94.2 (should)
What: The boiling pool surface is covered with tangled, thread-like white scribbles and hard-edged white flakes. It looks like a game texture rather than foam and bubbles, and it fills the whole frame.
Verifier: At about 1.3 s the surface shows tangled white thread-like scribbles and hard white flakes, not a natural surface.
Fix: Remove or strongly soften the scribble-like highlights.

### F1-5 bep06 @68.6 (should)
What: After leaving the sill the dog hangs in the air with its legs dangling in one nearly fixed pose. It then shrinks, turns pale and slides down to the lower right behind the window, so it looks like a floating cut-out rather than a jump.
Verifier: In bep06 after about 68.3 s the dog hangs in nearly the same pose with dangling legs, shrinks, pales and slides to the lower right of the window; the kitchen is empty from about 68.9 s.
Fix: Give it a real jump arc with leg motion, or cut as it leaves the sill.

### F1-6 thang02 @15.7 (should)
What: In this dog close-up the ears stick out sideways as stiff triangular flaps with a dark serrated edge, and the eyes look smudged and half closed. The dog looks like a toy in a key emotional shot.
Verifier: In thang02 the ears flare sideways as flat triangles with a dark serrated edge, and the eyes are small and smudged. The ear lift itself is motivated by the narration.
Fix: Smaller ear lift, thickness and soft fur at the ear edge, and a catchlight in the eyes.

### F1-7 bep05 @62.6 (nice)
What: While the dog eats, its head goes into the rice cooker with the ear and neck cut off by the rim (centre right), and there is a sharp crease at the neck. The dog appears to pass through the cooker wall.
Verifier: The head going into the tipped cooker is natural and the rim covers it cleanly, but a zoom at 62.6 s shows a hard fold where the neck fur ends and the head looks tucked under it.
Fix: Smooth the neck bend or lay fur over the crease; no change to the cooker.

### F1-8 mx47107 @77 (should)
What: The chicken barn has full rows of ceiling lamps lit and the birds are feeding at a red dispenser. This comes days after the power cut, when the troughs should be empty.
Verifier: The barn clip at about 76-77 s shows rows of ceiling lamps lit, which contradicts the power cut. The red object is only a hanging drinker, not a problem.
Fix: Use an unlit or daylight barn clip, or crop out or darken the lamps.

### F1-9 nga02 @32.62 (should)
What: Street trees are green and leafy in nga01 but bare and whitish along both sides of the same street in nga02, one cut later. It reads as a different season.
Verifier: Trees in nga01 are green and leafy, while in nga02, seconds later, the trees on both sides are bare and pale.
Fix: Use the same leafy trees in nga02.

### F1-10 c_lo @85.7 (should)
What: The card settles on "400 lò phản ứng / đang chạy trên thế giới", while the narration says "hơn bốn trăm" and the script asks for "hơn 400". The number on screen is less than what is spoken.
Verifier: The card says '400 lò phản ứng / đang chạy trên thế giới' while the narration says 'hơn bốn trăm'.
Fix: Write 'Hơn 400 lò phản ứng'.

### F1-11 bep04 @46.9 (nice)
What: pho02 already shows the whole city fully dark for about two seconds. bep04 then opens with the cooker display still lit at 6:00 and goes off again, so the power seems to fail twice.
Verifier: The city is fully dark at about 45.2-46.77 s, then bep04 opens with 6:00 lit and an orange street light for about 0.6 s before they go off.
Fix: Open bep04 already dark, or put the clock going off before the city blackout.

### F1-12 ngo02 @26.9 (nice)
What: Behind the "Căn nhà số 12" title, the right edge of the yellow house wall against the sky is visibly wavy and bulging instead of straight. The very saturated yellow and blue also make the house look like a toy model.
Verifier: A zoom at 26.9 s (ngo02) shows the right edge of the yellow wall under the title curved and bulging against the sky.
Fix: Straighten the wall edge and slightly lower its saturation.

### F1-13 thang01 @13.6 (nice)
What: A small, flat, burnt-white blob sits beside the dog's muzzle at the edge of the second step, just right of the head. It looks like a stray object or a render error.
Verifier: A zoom at 13.6 s (thang01) shows a small burnt-white egg-like blob on the step beside the dog's neck.
Fix: Remove the object or the light leak.

### F1-14 ngo03 @53.6 (nice)
What: A shapeless black object stands at the bottom centre of the Milky Way shot and cannot be identified. It draws the eye away from the sky.
Verifier: In ngo03 at 53.6 s a black flat-topped stump or pole shape stands against the stars at about x 370, y 400-530; it cannot be identified and leaves the frame as the camera moves.
Fix: Hide it or make it a readable pole or tree.

### F2-1 cau05 @202 (must)
What: The steel span sags into a smooth curve like rubber: both chords stay whole and it is still joined to the pier at the right. Narration says it buckles and then falls, but nothing snaps or drops; cau06 (203.9) shows the same hanging rubber span.
Verifier: In cau05 the span droops as a smooth rubber curve with unbroken chords, still attached at the right pier, and cau06 shows the same curved span. Steel does not fail like this and it is a key moment.
Fix: Break the truss at a joint so rigid sections fall with torn members and a visible gap, and match that state in cau06.

### F2-2 sanh01 @157.5 (must)
What: The labradors in the centre foreground look like clay or plastic models with stubby bodies, right after the real dogs of mx32376. Narration says the pack sleeps in the lobby but they stand and walk, and the left dog's coat turns from dark brown to orange as it crosses the light.
Verifier: Five labradors stand facing the camera like stubby plastic toys while the narration says they sleep.
Fix: Use varied lying or curled sleeping poses, fewer dogs, farther from the camera, with real fur.

### F2-3 phong02 @152 (should)
What: Narration says 'Những đêm lặng gió' (still nights) but the bedroom is lit by bright daylight with sunbeams. The ceiling fall itself works.
Verifier: phong02 shows bright daylight and sunbeams while the narration says 'Những đêm lặng gió', and it has the same haze pop at about 152.6 s as phong01. The panel fall at about 153.8 s works.
Fix: Relight as moonlit night with the panel still readable, and keep the haze constant from the first frame.

### F2-4 mx24925 @170.5 (should)
What: Narration says trees have filled the stadium, but the picture is the inside of an unfinished cooling tower with bare concrete and water.
Verifier: From about 169.8 s the clip looks into an unfinished cooling tower with bare concrete and water while the narration says trees filled the stadium.
Fix: Use a clip of the overgrown Pripyat stadium, or an aerial of forest over the buildings.

### F2-5 mx20656 @126 (should)
What: Narration says a chào mào lands on a third-floor balcony. The bird shown is a different bulbul (yellow vent, no red cheek, no tall crest) in a tree against the sky, with no balcony.
Verifier: The bird is a yellow-vented bulbul with no red cheek and no tall crest, on a small tree with no balcony, for the full 4 s. Many Vietnamese viewers know what a chào mào looks like.
Fix: Use a red-whiskered bulbul clip, ideally on a railing.

### F2-6 de05 @214.1 (should)
What: At the 'nay' stage, porters with conical hats and shoulder poles still work on the dyke beside modern apartment blocks. The river is purple-pink rather than silty red-brown, and the water cross-section at the left goes black; the upper dynasty labels are small for a phone.
Verifier: In de05 porters in conical hats are still on the dyke beside modern blocks at 'nay'; the river is pale purple, the water section fades to black at the left, and the upper labels are small.
Fix: Remove the porters before the last stage, make the river red-brown, lift the black area and enlarge the labels.

### F2-7 de01 @206.5 (should)
What: Directly after the collapse, the bridge at the left stands intact and ends abruptly at a pier in the water before reaching the bank. Two driftwood logs also appear to hover above the river.
Verifier: In de01, right after the collapse, the bridge at the left stands with all visible spans intact, and two logs have no waterline or reflection so they seem to hover.
Fix: Show the broken span or keep the bridge out of frame, and sink the logs halfway into the water.

### F2-8 de03 @218.8 (should)
What: Clean pale-yellow, almost glowing sandals on a bare round patch at lower right are the brightest thing in frame and pull the eye from the leak; they look new after decades. The water jet also looks much thicker than the narrated 'bằng cổ tay' (wrist-thick).
Verifier: In de03 clean pale-yellow sandals are the brightest thing in frame and look new; next to them the jet is clearly wider than a wrist.
Fix: Remove the sandals or bury and muddy them, and make the jet thinner at first.

### F2-9 cau03 @189.5 (should)
What: Smooth untextured grey boxes with green tops, right behind the bucket and at the left edge, look unfinished and seem to float among the rusty girders.
Verifier: In cau03 plain smooth light-grey boxes with green tops sit behind the bucket and at the left edge for the whole shot and look like untextured placeholders.
Fix: Give them weathered wood or concrete sleeper texture and seat them on the girders, or hide them.

### F2-10 ngo08 @236.5 (should)
What: Aerial roots on the right half end in blunt cut tops that are not joined to the trunk. The house wall is a thin flat red slab with bright yellow stepped bricks and reads as a cut-out standing alone.
Verifier: In ngo08 the right-hand roots end in rounded blunt tops not joined to the trunk, and the wall is a flat red slab with a bright yellow stepped brick edge.
Fix: Join or taper the root tops, weather the wall with brick relief and tone down the edges.

### F2-11 si04 @143.2 (should)
What: Thin rootlets under the main root begin with blunt ends in mid-air in front of the bricks, not attached to anything.
Verifier: In the si04 close-up several rootlets start with blunt ends in mid-air just under the main root, with a visible gap.
Fix: Snap the rootlet start points into the main root, or delete those rootlets.

### F2-12 de04 @222.5 (nice)
What: Plain, flat, clean green strips along both house fronts look like artificial turf or untextured slabs.
Verifier: In de04 clean flat green strips along both house fronts look like turf carpet.
Fix: Replace with weeds, mud and dirt texture, or remove.

### F2-13 si03 @135.9 (nice)
What: The sprout looks like plastic, with one leaf golden-yellow and the other green. The thick white droppings around it read as paint or cream.
Verifier: In si03 one leaf is shiny golden and the other green, both with a glossy plastic look, and the droppings look like thick white paint.
Fix: Matte green leaves with veins, and thinner, uneven droppings.

### F2-14 c_song @230.5 (nice)
What: Dark vertical sticks, like tree trunks without crowns, stand in the re-flooded lower channel left of centre.
Verifier: In c_song about a dozen dark vertical sticks stand in the re-flooded channel around x 300-350, y 360-450 and near Hồ Gươm.
Fix: Remove trees wherever the water mask covers the ground.

### F3-1 ngo09 @251.5 (must)
What: The strangler fig and the last wall tip to the right as one rigid flat plate, like a tilted picture. No bricks break loose, and the piece ends as a stiff slab of parallel roots standing on edge, then barely moves until the cut. The narration says the wall comes down with the tree.
Verifier: In ngo09 tree and wall rotate as one rigid flat plate with no loose bricks and no dust, end as a stiff slab on edge, and stay practically still from about 252 s to the cut at 253.9 s.
Fix: Break off bricks and dust, let the mass sag and settle on impact, and cut to ngo10 at the impact.

### F3-2 bep12 @326 (should)
What: The dog, left of centre in the 11-second closing shot, looks like a game model: smooth coat with almost no hair, eyes that read as closed dark slits, thick blunt tail. No leg sliding was seen.
Verifier: In the long closing shot bep12 the dog looks like a game model: smooth coat, slit eyes and a thick blunt tail.
Fix: Open eyes with a highlight, short fur, a tapered wagging tail, or place the dog farther away or partly behind the table.

### F3-3 bep11 @318 (should)
What: The steam above the rice cooker is a bright, hard-edged fan with the window-grille shadow printed on it, so it looks like a paper cut-out. The plumes over the rice bowls are solid narrow cones.
Verifier: In bep11 the steam over the cooker is a bright hard-edged fan with the grille shadow on it, like cut paper, for the whole shot; the bowl plumes are solid cones.
Fix: Lower the density, fade the edges with noise and remove the grille shadow from the steam.

### F3-4 ngo11 @260 (should)
What: From above, the house mounds read as two tidy rows of garden beds or graves: near-identical loaves with hard black gaps and no trees on them. This does not match the tall forest of ngo10 one shot earlier, and the scale is unclear.
Verifier: In ngo11 two tidy rows of same-size rectangular mounds read as garden beds or graves, with no trees although ngo10 is dense forest. 'Vuông vắn quá' justifies the square shape but not the bare ground.
Fix: Put tree crowns, trunks and ferns over the mounds, and make them lower, softer and more varied while still squarish.

### F3-5 c_voy1 @294.6 (should)
What: The struts between Voyager's body and its dish do not meet the dish. Several rods end in mid-air in front of it, clearly visible as the camera pushes in (centre of frame, above the body).
Verifier: In c_voy1 at 294.6 and 295.8 s several struts pass in front of the dish and end in mid-air as cut rods.
Fix: Move the strut ends onto the back of the dish or shorten them to the hub ring.

### F3-6 bat03 @274.8 (should)
What: The bowl is clean and empty until the pebble hits; as it breaks, a thick dark disc of soil suddenly sits where it stood. The pebble also bounces away and drops past the left of the frame, close to the lens.
Verifier: In bat03 the bowl is clean and empty until impact, then a thick dark soil disc sits among the shards; the pebble flies out past the lower left of the frame.
Fix: Remove the disc or show the bowl filled with soil beforehand, and keep the pebble near the shards.

### F3-7 lop01 @276.6 (should)
What: A huge flat black slab with straight clean edges hangs over Hà Nội and New York and comes down like a press. It reads as a ceiling or set piece, not as layers of earth.
Verifier: In lop01 a huge flat black slab with straight edges hangs over both cities from the first frame and comes down like a press.
Fix: Lit soil and rock texture with an irregular edge and falling dirt, or keep it out of frame at first.

### F3-8 ngo09 @249.8 (should)
What: Long green roots appear within a few frames on the empty ground at the lower left, just as the tree starts to tip, and then swing up as a long, nearly straight pole across the left of the frame.
Verifier: A 15 fps strip of ngo09 shows long green roots appear on empty ground within about 0.2 s at about 249.8 s, then swing up as a long straight pole.
Fix: Hide or shorten these roots, or let them break out through moving soil.

### F3-9 ngo09 @253 (should)
What: Between lightning flashes the picture is very dark. The fallen tree and wall merge into the forest behind them, so on a phone the result of the fall is hard to read.
Verifier: At 253 s ngo09 is very dark and the fallen tree and wall merge with the forest, hard to read on a phone.
Fix: Raise exposure and rim light, or place a lightning flash just after impact.

### F3-10 c_sao @310 (should)
What: The "Mặt Trời" pointer ends in its own white dot right beside the real Sun dot (right of centre), so two dots are visible and it is unclear which one is the Sun.
Verifier: A zoom on c_sao shows two dots, the pointer's white dot beside the real Sun dot, so it is unclear which one is the Sun.
Fix: Anchor the pointer exactly on the Sun, or use a thin ring instead of a dot.

### F3-11 bep12 @326 (nice)
What: The sunlit half of the table is burnt almost to white, so the white rice bowls and the soup bowl partly vanish into it. The shot is also much paler than the warm bep11 before it.
Verifier: In bep12 the sunlit half of the table is almost burnt white and the white bowls lose their edges; it is also paler than the warm bep11.
Fix: Lower the sun strength and match the grade to bep11.

### F3-12 ngo10 @255.5 (nice)
What: Besides the known trunk at the right, a thinner trunk about x=680, y=120 ends in a flat cut against the sky, another cut end shows just behind the known trunk, and thin vines at about x=750, y=60 start in empty sky.
Verifier: A zoom on ngo10 shows a second trunk ending in a flat cut against the sky at about x 680, y 120, another cut end behind the known trunk, and two thin vines starting in empty sky.
Fix: Cover the cut ends with foliage and delete the two vines.

### F3-13 dat01 @261.8 (nice)
What: The surface above the soil section is a trimmed-looking strip of short grass with a few small young trees, though the two shots before show a tall old forest at the same place and time.
Verifier: The first 0.5 s or so of dat01 shows a trimmed short grass strip with small young trees, right after old tall forest.
Fix: Add large trunks, ferns and leaf litter, or start below the grass line.

### F3-14 lop01 @278.5 (nice)
What: The 3D labels HÀ NỘI and NEW YORK are cut by the frame edge as the camera pushes in.
Verifier: In lop01 the labels HÀ NỘI and NEW YORK are cut by the frame edge from about 278 s during the push-in.
Fix: Fade the labels out before the push-in reaches them.
