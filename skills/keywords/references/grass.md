# Grass that moves like a sea

Wide fields where you see each gust travel. The method became known through *Ghost of Tsushima* and the talk of its makers. The numbers marked * were read from the code of [GodotGrass](https://github.com/2Retr0/GodotGrass) by Ethan Truong (MIT licence), a small open rebuild for Godot. Everything here is in our own words. Nothing was copied from the game, and no code from the rebuild is in this toolkit. If you take over its code, keep its licence text.

**The idea in one line:** single blades instead of pictures of grass, and **one** noise that travels over the land and tells every blade how far to bend.

## 1. One blade

- A narrow strip that ends in a point. Near: 5 sections, 11 points*. Far: one triangle, 3 points*. In between nothing else is needed.
- Bent already without wind: 20 to 45 degrees* at the tip, 0 at the foot. A straight blade looks like a nail.
- Height between 0.4 and 2 times the middle value*, width 0.6 to 1*. A real meadow: 10 to 60 cm high, 3 to 8 mm wide. Games take 2 to 5 cm so that fewer blades fill the field.
- **Seen from the edge a blade vanishes.** Push its two sides apart in the picture when it stands sideways to the camera. This one trick makes a field look full.

## 2. Clumps: why it doesn't look like a carpet

Cell noise in three sizes over the ground: about 2, 13 and 28 m*. It decides together for neighbours:

| What | How much from the clump, how much by chance |
| :--- | :--- |
| Height | 80% clump, 20% chance* |
| Direction it faces | Half clump*, and a small turn of its own of about 50 degrees each way* |
| How far it bends | A little of both |
| Colour | A little drier or greener for each clump |

All by chance gives a lawn, all the same gives rows. The mix gives a meadow.

## 3. Wind

1. **One noise picture without seams,** soft and slightly bent. It is moved over the land in the direction of the wind.
2. Read it **large** for the direction (features of 50 m and more) and **smaller** for the strength (some 10 m).
3. **Square the strength.** Then most of the field is calm and the gust is a clear wave. Without it everything trembles evenly.
4. Strength does two things: it turns the blade into the wind and it bends it further. In calm it goes back to its own direction.
5. **The tip comes later than the foot:** read the noise for the tip about a quarter of a second* shifted. That gives the whip.
6. Neighbours differ slightly, 10 to 20%, or a wave looks like cloth.
7. Speed: the waves travel about as fast as the wind, 3 to 8 m/s. The rebuild is calmer with 2 m/s*.
8. **The same noise moves trees, bushes, cloth, dust and the sound of the wind.** That is what makes it one world.

**Look at it from a hill,** sun low and against you. If you can point at a gust and follow it with your finger, it is right.

## 4. People in it

- Around the body blades lie down, almost flat (80 degrees*) at the feet and untouched from about 0.9 m on*. In that circle wind has no effect.
- Better: remember where somebody went (a small picture around the player) and let blades rise again in 1 to 3 s, swinging once or twice past their place, not straight back.
- Shorter on paths, longer at stones and walls. Nobody walks there.

## 5. Light

| Part | How |
| :--- | :--- |
| Colour | Dark green at the foot, light and yellower at the tip, the change mostly in the upper third |
| Foot | Down to a tenth* of the brightness. This fakes the shadow between the blades and costs nothing |
| Roundness | Tilt the normals to left and right by about 20 degrees*: a flat strip looks like a rolled blade |
| Shine | Rough at the foot (1.0), smoother at the tip (0.4)*. In gusts the field then flashes silver |
| Against the sun | Warm yellow light through the blade (Leaf light) |
| Shaded side | Never black, about a quarter of the light stays* |
| Far | Normals turn to those of the ground, colours to one middle tone. Otherwise it glitters |

## 6. Cheap enough

| Distance* | Blades for each square metre* | Shape |
| :--- | :--- | :--- |
| Up to 12 m | 100 | 11 points |
| 12 to 40 m | 25 | 11 points |
| 40 to 70 m | 7 | 3 points |
| 70 to 100 m | 1 | 3 points |
| Up to 200 m | One for 25 m² | 3 points, only a hint |

- **Fewer blades, but wider ones:** twice as wide at 30 m, 16 times at 60 m*. From there the ground has to carry it: **same colour as the grass above it.** Without that you see a ring.
- Tiles of 5 m* that move with the player. Whole tiles outside the picture aren't drawn. Weak point of the rebuild: you see tiles switch. Cure: let each blade vanish at its own distance, or shrink into the ground over 5 to 10 m.
- **Shadows of single blades are the most expensive part.** Dark foot instead, thrown shadows only near, contact shadows for the rest.
- Overlapping see-through pictures cost more than real triangles. Real blades have no see-through edge.

## 7. In Unreal

1. Don't place blades one by one. Make 4 to 6 **patches** of 30 to 60 blades (0.5 to 1 m) in Blender. Write into each point: height on the blade (0 to 1) in one UV channel, foot of its blade in another. The material needs both to bend each blade by itself.
2. Spread patches with `ULandscapeGrassType` or `UPCGComponent`. Density from painted ground, so paths stay free.
3. Material `MSM_TwoSidedFoliage`, movement in World Position Offset: noise texture read at the world position of the foot, wind values from one `UMaterialParameterCollection` for the whole world.
4. Movement off in the distance: `WorldPositionOffsetDisableDistance`. Moving grass in shadow maps is expensive, look at it with `stat gpu`.
5. Ground colour under the grass with `UMaterialExpressionRuntimeVirtualTextureSample`.
6. Give the mesh larger bounds, or patches at the edge of the picture vanish when they bend.

This recipe follows the method, and the settings exist in 5.8. **It hasn't been built and measured in Unreal yet.** The first field is also the test: `make-aaa:performance`, same camera with and without.

## 8. Right when

- [ ] A gust can be followed with a finger over 50 m
- [ ] Ten seconds without a gust: tips tremble, the field rests
- [ ] No rows, no carpet, no nails
- [ ] No ring and no jump when walking 100 m
- [ ] Somebody walking leaves a trail that closes
- [ ] Beside a real film of a meadow: same speed, same calm between the gusts
- [ ] Grass costs what was planned, measured at the worst place

**Not the answer:** a city street, a lawn in front of a house, weeds in cracks. Few good plants there.
