---
name: places
description: Builds a scene, room, street or landscape in eight fixed steps (model, flat colour, texture, wetness and shine, light, fog, rain, picture finish) and gives it a mood with colour. Use when making or improving any place, when a scene looks flat, fake, muddy, plastic or pasted together, and for lighting, colour grading or a colour plan of a whole story.
---

# Build a place in eight steps

**One step at a time, and look at a picture after each.** A fault in step 1 costs ten times as much in step 5. Don't hide a weak step behind the next.

| | Step | Do | Go on when |
| :--- | :--- | :--- | :--- |
| 1 | **Model** | Real sizes from real references. Big shapes, then medium, then small. Edges never perfectly sharp. A person beside it | Grey, in plain light, it is already recognisable and the right size |
| 2 | **Flat colour** | One plain colour for each material. 60% quiet, 30% supporting, 10% accent | From far away, squinting, every thing is separate |
| 3 | **Texture** | Grain, cracks, stains, dirt. Each has a cause: water runs down, hands touch here, feet walk there | No repeat visible, no texture larger or smaller than in life |
| 4 | **Wet, shiny or dull** | Roughness for each material, and changes within it. Wet: darker and smoother. Puddles in the low places | With colour switched off, wood, stone, metal and cloth still look different |
| 5 | **Light** | Plan first, see below | The eye goes to the right place first |
| 6 | **Fog**, if needed | Low and thin. It separates near from far and shows beams | Far things are lighter, not hidden |
| 7 | **Rain**, if needed | Falling drops, splashes, dripping edges, rings in puddles, wetness from step 4, sound | Under a roof it's dry |
| 8 | **Finish** | Exposure, contrast, colour, slight glow, vignette, grain | Switching it off shows a small difference, not a new scene |

For procedural architecture, instanced foliage, world dressing, flow maps and mist, signed distance fields, global illumination, god rays, volumetric clouds and the cinematic finish: `${CLAUDE_SKILL_DIR}/references/techniques.md`.

**A street, house fronts, windows, rain on them:** `${CLAUDE_SKILL_DIR}/references/walls-windows-rain.md`, with starting values for shine, depth, wetness, lamps and texture memory.

## Light: map it out before placing it

1. Draw the place from above. Mark every **real** source: window, lamp, fire, sky, sign. No light without a source.
2. For each: colour, brightness, reach, and what it shows. One leads. The others are clearly weaker.
3. Try it in grey, one light at a time, in low quality. Take a picture of each, then all together.
4. Warm against cold: lamp against evening sky, fire against moon.
5. Leave darkness. Players look where the contrast is.
6. Count lights that cast shadows. They cost the most.

## Finish and mood

Set the exposure by hand first. Colour can't repair wrong light.

| Feeling | Dark parts | Bright parts | Contrast, colour |
| :--- | :--- | :--- | :--- |
| Safe, hopeful | Warm brown | Cream | Soft, warm |
| Alone, afraid, grieving | Slate blue | Silver | Clear, 15 to 25% less colour |
| Sick, wrong | Dark olive | Pale yellow-green | Slightly raised blacks |
| Danger, rage | Charcoal, dark red | Orange | Strong |

Push it until you notice it, then take 30 to 40% back. Change between moods over 3 to 5 seconds, or 4 to 10 metres.

**Colour plan for the whole story:** one strip with a small coloured field for every chapter. Quiet at the start, less colour as danger comes, strongest contrast at the climax, cool with one warm spot afterwards. If two neighbours look alike, change one.

## Tests

- **Without colour:** hero, enemy and way out still stand out by brightness.
- **Colour-blind view:** danger is never shown by red against green alone.
- **Fresh eyes:** switch the finish off and on, look away for a while, look again.
- **From the player's camera,** moving, in the worst weather, at target speed.

Something in the picture still looks wrong and you don't know why: `realism` finds the fault, `keywords` the repair. Land, forests and streaming: `worlds`. Footprints, water and mud: `surfaces`.
