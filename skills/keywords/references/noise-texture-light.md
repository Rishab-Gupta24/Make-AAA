# Noise, texture, bounced light, god rays: the recipes

Which of them comes first, and what each adds to the depth: [depth-and-order.md](depth-and-order.md).

The library says which word helps. Here is how the four that fail most often are really built. Numbers are starting points for photographs of real places as a target.

## 1. Noise: from grey fog to dirt

Noise straight from the generator never looks like anything. It becomes a surface in five steps:

1. **Choose the kind by the cause**

| What you want | Kind | `noise.py` |
| :--- | :--- | :--- |
| Large stains, damp, faded paint, uneven colour | Soft (Perlin or simplex in several sizes) | `soft` |
| Creases, veins, dried water lines | Ridged: soft noise folded at the middle | `ridge` |
| Pebbles, dents, orange peel, leather | Cells: distance to the nearest point | `pebble` |
| Cracks, dry mud, broken paint | Cells: distance to the border | `crack` |
| Water marks, rust runs, brushing | Lines in one direction | `streak` |
| Sand, dust, film grain | Fine grain, no large shape in it | `grain` |

2. **Stack sizes** (octaves). Each next layer is twice as fine and half as strong. Three layers are soft, five are rough, more than six nobody sees. Rougher: strength 0.6 instead of 0.5. Smoother: 0.4.
3. **Bend it** (domain warping). Shift the place where you read the noise by another noise. A little makes it natural, too much makes stars and pinches.
4. **Cut it** (levels, SmoothStep). Below one value clean, above another dirty, a soft edge between. **This step is the one people forget.** Choose how much is covered, not the value: `--cover 0.25`.
5. **Give it a cause.** Multiply by where it may be: low on walls, in hollows, below sills, where hands and feet go, on tops. Noise says *how* dirt looks, the cause says *where*.

**Where it goes:** shine first (roughness, plus and minus 0.1 to 0.2), then bumps, colour last and weakest (10 to 15%). If you see the noise as noise, halve it.

**Three sizes together:** 5 to 40 m so that repeats vanish, 0.3 to 2 m for stains, 1 to 20 mm for grain close up. If one is missing you see it at that distance.

**Cheap in a game:** never calculate it for each pixel. `noise.py pack` puts four kinds into one picture. Read it twice at sizes that don't fit into each other (3 m and 11 m), multiply, and it practically never repeats.

**Wrong tool:** a pattern somebody made (bricks, cloth, planks), a blurred photo, a wrong colour.

```
python "${CLAUDE_SKILL_DIR}/scripts/noise.py" soft Art/Made/T_Stain.png --cover 0.25 --look
python "${CLAUDE_SKILL_DIR}/scripts/noise.py" pack Art/Made/T_Noise4.png
```

## 2. Texture: build it like time did

| Layer | Changes | How much |
| :--- | :--- | :--- |
| Raw material, a scan if possible | Everything | 100% |
| How it was made: joints, saw marks, rows | Bumps, direction | Everywhere, regular |
| Paint, plaster | Colour, shine, edge has thickness | 0 or 80 to 95% |
| Wear | Edges and where people touch: raw shows, often **smoother** | 5 to 10% |
| Dirt | Hollows and low parts: darker, **rougher** | 20 to 30% |
| Water | From above down: darker, smoother when wet, chalk edge when dry | Streaks |
| One story | A burn, a poster, a patch in another colour | 1 to 3 per object |

- **Two materials meet by height,** not by a soft fade: `weight = clamp((height + paint - 0.5) / edge + 0.5)`, with an edge of 0.1 to 0.2. Then sand lies between stones, not on them like mist.
- **The same number of pixels per metre everywhere** in one picture. A sharp barrel on a blurred floor looks cut out.
- **Check in this order:** size beside a person, colour without light, shine alone, bumps with a lamp from the side, repeat from above. Fix the first that fails.
- Black and white look: can you still tell wood, metal and stone apart? If not, it's the shine and not the colour.

## 3. Bounced light: why it goes missing

A surface sends back only the share that its colour allows, and that again each time:

| Surface | Share sent back | After 2 bounces | All bounces together, in a closed room of it |
| :--- | :--- | :--- | :--- |
| White plaster 0.8 | 80% | 64% | 5 times the first light |
| Light wood, sand 0.5 | 50% | 25% | 2 times |
| Red brick, earth 0.25 | 25% | 6% | 1.3 times |
| Fresh asphalt, dark cloth 0.05 | 5% | almost 0 | 1.05 times |

So a room painted too dark **can't** glow, at any setting. The usual order to find the fault:

1. **Colours too dark?** Check with True albedo. Most frequent cause.
2. **Does the lamp hit anything?** Bounce begins with a bright patch on floor or wall. A lamp that shines into empty air sends nothing back. Turn it onto a wall.
3. **Colour travels:** a strong red wall tints the floor near it, and twice bounced red is redder still. Seen strongest within about the height of the wall. That is right, don't grade it away.
4. **Walls:** single pieces, 10 cm at the very least, better 20. One mesh for a whole room doesn't work with Lumen.
5. **Tiny glowing things** make noise instead of light. Put a real lamp there (Glow that lights).
6. **Black corner though all is right:** a weak large helper light in the colour of the wall (Bounce helper). `LumenDiffuseColorBoost` under 2 and only at the end: it makes reflections and room disagree.
7. **Quality last:** flicker and blotches in dark rooms go away with a little more direct light sooner than with higher settings.

Proof: a picture with bounce off and on. On: undersides, corners and shaded cheeks have colour from what is near.

## 4. God rays: you see the gaps, not the light

A beam is bright air **beside dark air.** Four things have to come together. If one is missing you get a glow:

| Needs | Check | Unreal |
| :--- | :--- | :--- |
| One strong light | Clearly stronger than everything else in the room | Sun or spot, `VolumetricScatteringIntensity` 3 to 10 |
| Something that cuts it | Window bars, leaves, blinds, fan. Gaps of 20 cm or more | `bCastVolumetricShadow` on |
| A little haze | You notice it only when it's off | `bEnableVolumetricFog`, thin |
| Dark behind it | Beam in front of a bright wall is invisible | Move the camera, not the light |

- **Side or against:** seen from the side the scattering has to be even (`VolumetricFogScatteringDistribution` 0 to 0.2). Looking towards the light it may be 0.6 to 0.9. The wrong one makes beams vanish.
- **Blurry beams:** the fog is worked out in coarse boxes, 16 pixels wide by default. `r.VolumetricFog.GridPixelSize 8` is sharper and costs about four times the boxes. First make the gaps larger or bring them nearer.
- **Trails and flicker:** fast lights leave trails, because the fog remembers earlier pictures. Slow the light down, or let that lamp not touch the fog.
- **Cheap ways:** `bEnableLightShaftBloom` only for the sun inside the picture. For a fixed lamp or window: a cone or sheet of soft see-through material with slow dust in it, faded out near the camera.
- Dust: a few tiny specks that shine only inside the beam sell it more than stronger fog.
- Lamps with shadow in the fog cost a multiple of those without. Two or three in a picture, the others without.
- One beam for one picture, and it points at what matters.
