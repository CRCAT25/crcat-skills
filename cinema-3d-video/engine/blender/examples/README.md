# Scene scripts to copy from

Taken from the video "Nếu loài người biến mất" (12/2026). Each one runs as it is in an episode folder:
`Blender -b --factory-startup --python-exit-code 3 -P blender/<script>.py -- blender/out/<shot>.blend <seconds>`.
They import `common.py` (written by `_kit/new.py`) and pick the scene from the name of the output file.

| Script | Shots | Worth copying |
|---|---|---|
| `pri.py` | Pripyat street, bus in the forest, dogs in Fukushima | `forest_kit()`, `plant()`, `grow()`, `leafy()`, `bark()`, `litter()` (trees that hold up in 4K), `rbox()`, `rr()`, `prisms()`, `carve()` (car and bus bodies), `bus()`, `block()` (Soviet flats), `lamp_post()`, `cracks()`, `goer()`, `stayer()` (dogs), `rod()` (tubes in metres) |
| `sieu.py` | rooster in an abandoned supermarket | the rooster (feathers, wings, neck, legs), shelves, tins, bottles, bags, trolley |
| `chim.py` | sparrow on a balcony rail | a small bird with single feathers, hop and head turns |
| `si.py` | strangler fig on a roof | roof terrace, clothes on a line (`vai, treo, ao, quan, khan`), wet floor, cracks, seedling, roots |
| `trong.py` | rooms and stairs of a Hanoi house | `floor()`, dusty light, curtain, staircase, dog at the door |
| `bep.py` | kitchen | rice cooker, table, window light, dog jumping |
| `dien.py` | power station desk | `hammer()`, `enamel()`, gauges, lamps, rotary switches, lettering |
| `cong.py` | street drain in a downpour | running water with depth, leaves carried by the stream, bubbles |
| `cau.py` | Long Biên bridge | river, truss, rust, vines, a span that breaks, paint brush and tin |
| `pho.py` | the city from above | roofs in mist, window lights going out, near and far houses |
| `sanh.py` | dogs asleep in a hotel lobby | sleeping and walking dogs, dusty sun |
| `trai.py` | chicken shed, pig pen behind a gate, trough row, farm in the hills | white hens and pigs that breathe and look up, slatted light, `keo()` + `rung()` = Vietnamese acacia trees and plantation |
| `prip.py` | Pripyat: hotel, town, unfinished reactor, collapsed room | `khoi()` = panel block with real windows, balconies and joints, far blocks that hold up from the air |
| `ngoi.py` | – | the dog sits: `exec` it inside `dog`, then `DG._down = DG._sit` and `dog(…, lie=True)` |
| `thumb.py` | thumbnail bench | the dog as thumbnail hero, every value from the command line |
| `ngo.py` | the lane and house no. 12 through a thousand years (ngo01–12) | the most important example: one corner, one `CORNER` camera, states added on top. `house()`, `twin()`, `row()`, `wild()`, `land()`, `shell()` (ruined house), `rubble()`, `giant()` (fig), flood, falling wall with `wreck.py` |
| `nha.py` | look test of the house after twenty years | small and simple, good first scene to read; imports `vn` directly |
| `de.py` + `bed04.py` | Red River dyke: rain, termite nest, leak, breach, dynasties | flood in the street from `flood.py` (in the case study's `tools/`), soil cut open, growing dyke with labels |
| `dat.py` | soil section, bowls dug out, bowl breaking, rock of our own time | `tint()`, `layers()`, `over()`, `chunk()` |
| `lop.py` | Hà Nội and New York pressed into one layer | `facade()`, `tower()`, `rua()` (Turtle Tower), `crumb()`; runs part of `dat.py`, keep both together |
| `bun.py` | bowls sinking in flood mud | wet and dried mud |
| `be.py` | spent-fuel pool, blue, boiling, falling | `caustic()`, `surface()`, `rack()`, light in deep water |
| `den.py` | Ta Prohm, tree on the roof | sandstone blocks, moulding, vault, `flow()` roots over stone |
| `nga.py` | crossroads with traffic lights | `lines()`, `led()`, `digit()` countdown, `mast()`, `street_tree()` |
| `tram.py` | ward loudspeaker, pumping station, cooling pump | rows of machines, one part running down |

`common_episode.py` is that episode's `common.py`, kept for reference; a new episode gets its own from `_kit/new.py`, and all its helpers are in `engine/blender/sets.py`.
Scenes read labels and signs from `<ep>/assets/paint/`: make them first with the `paint*.py` scripts in `case-studies/con-nguoi-bien-mat/tools/`.
