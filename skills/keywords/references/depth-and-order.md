# Which word gives which depth, and in what order

"Make it realistic" does nothing. A picture gets deep because the eye finds **signs of distance and contact** in it. Each keyword gives one or two of these signs. So first look which sign is missing, then take the word for it.

## 1. The nine signs

| Sign | The eye says | Words that give it |
| :--- | :--- | :--- |
| **Grain gets finer** with distance | "the ground runs away from me" | Shaped noise, Macro variation noise, Detail normal, Displacement |
| **Light turns round a form** | "this is a body, not a sticker" | Global illumination, Key, fill and rim, Soft shadows, Large, medium, small |
| **It touches the ground** | "it stands there" | Ambient occlusion, Contact shadows, Soft shadows, Ground that meets things |
| **It mirrors what is around it** | "it is in this place" | Roughness breakup noise, True reflections, Puddles, Car paint |
| **Light goes through** | "this is thin, this is deep" | Leaf light, Light through cloth, Subsurface scattering, Water that swallows light, Caustics |
| **Air lies between** | "that is far away" | Aerial perspective, Volumetric fog, God rays, Far layers |
| **Something stands in front of something** | "there is a near, a middle and a far" | Set dressing, Grass and undergrowth, Composition, Shadows near and far |
| **It moves by its own rule** | "it has weight" | Layered waves, Floating right, Wind, Cloth simulation, Motion blur |
| **One camera saw all of it** | "somebody filmed this" | Filmic tone, Restrained bloom, Depth of field, Film grain |

**How to use it:** go down the list with your picture. The first sign you can't find is the next word. A picture with seven signs weakly present looks more real than one with a single sign at full strength.

## 2. The order

Each step makes the fault of the next one visible. In the wrong order you repair the same thing twice.

| Step | What it brings | If it comes too early or alone |
| :--- | :--- | :--- |
| 1. Shape and size | Outline, overlap | No later step hides a wrong outline |
| 2. True colour, one flat tone each | Order in the picture, rest for the eye | Strong toy colours survive every light |
| 3. Noise, wear, layers | Grain, age | With no light it looks like a print |
| 4. Bumps **together with** shine | Form in the small | **Bumps without a shine map: stone, sand and tyres all look wet, like foil** |
| 5. Things in the hollows, contact | Weight | Without a sun it is only a dirty edge, the car still floats |
| 6. One strong light with shadow | Form, time of day. The biggest single jump | The sky has to match it. A flat blue sky beside a low sun gives it away |
| 7. What light does inside: leaves, cloth, water | Life, colour | **Leaves that glow without shadows: one bright green mass** |
| 8. Mirror and clear coat | The place in the thing | Clear coat with nothing to mirror turns milky |
| 9. Air | Distance | Before the lamps there is nothing to see in it. Too thick: the picture is gone |
| 10. Weather, fire, spray | Event | Rain on dry ground, fire that lights nothing |
| 11. Glow, then film tone | One camera | **Glow without film tone burns the sky white. Film tone takes it back** |

**Pairs, never alone:** bumps + shine, leaf light + shadows, clear coat + surroundings, rain + wet ground, fire + its light + glow, glow + film tone, waves + floating + foam.

**A sea shows best how one word calls the next:** waves (now the ships cut through them), floating (now the crests are bare), foam (now it is blue plastic), light swallowed by depth (now the sky is wrong), storm clouds, rain, lightning that lights everything for a moment.

## 3. Measured: an alley in eight steps

The same camera after each step. *Fine* is the strength of small structure, *range* the distance between dark and light in that part of the picture (0 to 255).

| Step | Ground near: range, fine | House far: light, fine | What happened |
| :--- | :--- | :--- | :--- |
| Flat colour | 2, 0.1 | 123, 8.3 | Near is empty, far is sharp. The wrong way round, that is why it looks like a toy |
| Texture | 16, 1.1 | 94, 10.5 | Grain near, but still dull |
| **Shine, puddles** | **186**, 2.5 | 110, 9.8 | The ground suddenly holds the whole street. Largest jump near |
| Night with one lamp | 71, 1.9 | 34, 4.5 | Mood, but far is swallowed and a third of the picture is black |
| **Fog** | 59, 1.4 | **93, 1.1** | Far gets brighter **and** softer. Largest jump in distance |
| Rain | 68, 2.0 | 95, 2.4 | Structure in the air itself |
| Glow, tone, grain | 55, 1.4 | 90, 2.6 | Changes little in the numbers. It joins, it doesn't build |

Three rules follow:

1. **Near needs range, far needs softness.** Fine structure far away should be clearly weaker than near. If it is stronger, air is missing or the ground is empty.
2. **Shine gives more depth near than any texture,** fog more in the distance than any model.
3. **Finish comes last and does least.** If it has to save the picture, a step before it is missing.

Measure your own steps, same camera, no text in the frames:

```
python "${CLAUDE_SKILL_DIR}/scripts/depth.py" 0.png 1.png 2.png --names before,shine,fog --near 0,.75,1,1 --far .4,.3,.6,.55 --look steps.jpg
```

It says what changed near and far, and warns of burnt white and empty black. **It doesn't say whether it is good.** That is for a real photo beside it.

## 4. Don't be fooled by before and after

In films that show "one keyword, before and after" much more is usually switched than the one word: the model is replaced, the sky, the sun, the camera. So:

- "Noise" that turns flat ground into desert was a **new material**. Noise alone only breaks up an even surface.
- "Soft shadows" that make a day golden were a **new sun and a new sky**.
- "Global illumination" that rescues a white building was mostly **sun with shadow**. The bounce is the soft light on the shaded side.
- A new car body or scanned trees did more than the four words after them.

So test one word at a time, switch it off again, and give the credit to the right one. Otherwise the next scene gets the wrong medicine.

## 5. Short lists for the first try

| Scene | Words, in this order |
| :--- | :--- |
| Desert, canyon, chase | Rock from volumes, Shaped noise, Roughness breakup noise, Ambient occlusion, Soft shadows, Light through cloth, Aerial perspective, Filmic tone |
| Sea, storm | Layered waves, Floating right, Whitecaps, Water that swallows light, Clouds and sky, Rain, Lightning, Water that answers |
| Road, car | High detail models, Displacement or Parallax, Car paint, True reflections, Leaf light with Shadows near and far, Lit smoke, Motion blur |
| Wet street at night | True albedo, Wetness, Puddles, Motivated light, Volumetric fog, Rain, Restrained bloom, Filmic tone |
| Grand building by day | Buildings from rules, Rock from volumes, Grass and undergrowth, Set dressing, Falling water, Soft shadows, Global illumination, Clouds and sky, God rays |
| Meadow, hills | Grass and undergrowth (`grass.md` here), Wind, Leaf light, Shadows near and far, Cloud shadows, Aerial perspective |
