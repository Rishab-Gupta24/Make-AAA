# Walls, windows and rain at night

Three things decide whether a street front looks built or drawn: the wall has depth, the window is a **built thing,** and water behaves differently on each surface.

## Walls

Real depth, bricks, plaster and wood: `make-aaa:workshop`, `relief.md`. In short: large shapes are modelled, middle ones come from height, the finest from a second bump texture. **A lamp close to the wall that shines along it** shows all of it. Light from the front wipes it out.

| Material | Depth as shape | Bumps | The finest, seen from 50 cm |
| :--- | :--- | :--- | :--- |
| Quarry stone | Much, 2 to 6 cm | Strong | Pores, grains |
| Brick | 10 to 16 mm with joints | Strong | Sand in the surface |
| Old boards | Each board on its own, cracks | Middle, **along** the grain | Fibres |
| Concrete | Edges, broken corners, traces of boards | Weak | Tiny air holes |
| Asphalt | Tracks, holes, patches | Strong | Gravel |
| Rusty steel | Dents, blisters at the edge | Middle | Pits |
| Glass | None, only slightly wavy | Hardly any | Drops, scratches, finger marks |

**Shine** (roughness), as a start. Never one number for a whole wall: plus and minus 0.1 to 0.2 through a texture.

| | Dry | Wet |
| :--- | :--- | :--- |
| Brick | 0.75 to 0.95 | 0.25 to 0.5 |
| Concrete | 0.65 to 0.9 | 0.2 to 0.45, in patches |
| Painted wall | 0.35 (gloss) to 0.7 (matt) | A little lower |
| Bare steel, metal = 1 | 0.2 to 0.5 | 0.1 to 0.3, **not darker** |
| Rust, paint on metal, metal = 0 | 0.7 to 0.9 | 0.3 to 0.5 |
| Clean glass | 0.02 to 0.08 | Drops on it |

## A window is a small building

From outside to inside. Leave one out and you see it, even if you can't name it.

1. **Opening** set back 8 to 20 cm. The reveal has its own edge, dirt at the bottom, shadow at the top.
2. **Lintel** above: stone, steel or bricks standing up. Something has to carry the wall.
3. **Sill** slopes outward and sticks out 3 to 5 cm, with a drip edge below. From its ends run the two dark stripes on the wall.
4. **Frame** 5 to 8 cm wide, sash inside it with a gap. Old wood: paint flakes below, where water stands.
5. **Seal** or putty, dark, 3 to 5 mm. Without it glass looks glued in.
6. **Pane,** in old houses slightly wavy, each tilted a tiny bit differently. **That breaks the reflection from pane to pane** and is the strongest sign of a real front.
7. **Handle, hinges, screws,** only near the player.
8. **Curtain or blind** 5 to 15 cm behind the pane. Hung differently each time, one crooked.
9. **Room** behind it: a real shallow one where people look in, a false one elsewhere (Rooms behind windows).

**Lived in:** 15 to 40% lit, each with its own warmth and brightness, one with a television, one dark with a half-open curtain. A plant, a bottle, cardboard instead of a pane. A figure behind a curtain once in the street, not in every house.

**Glass, three kinds:**

| Where | What | Cost |
| :--- | :--- | :--- |
| Far, or nobody looks in | Opaque, smooth, with false room | Almost nothing |
| Near, you see through | `MSM_ThinTranslucent`, lighting mode Surface ForwardShading (`TLM_SurfacePerPixelLighting`), colour of the light passing through nearly white | Each layer over the whole pane |
| Shop window in a close shot | The same with the extra reflection on: `r.Lumen.TranslucencyReflections.FrontLayer.EnableForProject=1`. It works for the front layer only | Measure it |

Nanite is for solid parts: frame, sill, wall. Not for the pane. Dirt decals don't stick on see-through glass, so dirt belongs in its material: corners, lower edge, wiping traces.

## Rain on each surface

One number for the place, `Wetness` 0 to 1, and for every surface its own answer. A **mask from above** says where rain arrives at all: dry below roofs, balconies, cars and in doorways, with a wet edge blown in.

| Surface | Answer |
| :--- | :--- |
| Brick, plaster | Drinks: darker in patches, first below sills and at the foot. Hardly shines |
| Concrete, asphalt | Darker, then a film, then puddles in the low places |
| Metal | Beads and runs, sharper reflections, not darker |
| Painted wood | Beads on the paint, dark where it has flaked off |
| Glass | Drops stand, grow, take others with them and leave a trail (Rain on glass) |
| Sill, gutter, sign | Collects, then drips from **one** place at the edge, with a splash ring below |
| Ground | Splashes, rings, a stream along the kerb to the drain |

It starts within half a minute and dries in many. Walls dry from the top, joints and corners last.

## Light for it

Sodium lamp 2,000 to 2,200 K, warm windows 2,700 to 3,200, old white street LED 4,000, factory 4,000 to 5,000, night sky 6,500 to 9,000 as the weakest of all. Two families are enough, one clearly smaller. Relief needs light from the side, wet ground needs light from **behind** it, towards the camera.

## Traces need a reason

| Trace | Where, and only there |
| :--- | :--- |
| Dark stripes | Below the ends of sills, below broken gutters |
| Dirt | Foot of the wall to 30 or 50 cm, splashed up by rain |
| Rust | Below screws, brackets and pipes, runs down |
| Broken corners | At the height of cars, carts, bins |
| Plaster gone | Damp foot, corners, below windows |
| Posters | At eye height, layers on top of each other, corners torn |
| Clean spot | Where a sign hung, where hands touch the door |

Each brick a slightly different colour, 5 to 10%, some burnt dark. Nothing completely clean, completely even or completely sharp, **but also not everything dirty:** a new lock on an old door tells more than rust everywhere.

## What it costs in memory

A compressed texture takes about 22 MB at 4K, 5.6 at 2K, 1.4 at 1K. A material has three of them: 67, 17 and 4 MB.

| Thing | Start with, on 8 GB |
| :--- | :--- |
| One or two walls for close shots | 4K |
| Other walls | 2K, plus one shared fine bump texture. Up close that beats 4K alone |
| Window frames, doors | 1K, or one trim sheet for all |
| Far houses, small things | 1K, 512 |

Everything from a few base materials with variants, not a new material for each house.

## Right when

- [ ] Lamp along the wall: joints, boards and flaws throw their own small shadows
- [ ] Walk past the front: reflections break from pane to pane, rooms move behind the frames
- [ ] Cover the lower half of the picture: you still see that it's raining
- [ ] A dry place below every roof
- [ ] For every stain you can say where it comes from
- [ ] Time and memory measured before and after, same camera
