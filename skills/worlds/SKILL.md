---
name: worlds
description: Guides building game environments, including terrain and open worlds, buildings, interiors, towns, foliage, lighting, weather and backgrounds, with modular kits and performance budgets. Use when making or reviewing a level's look, a landscape, a house, a village, a city, a dungeon or the lighting of a scene.
---

# Worlds

**References first:** real places and buildings decide how it stands up and decays. Other games decide what works for the camera. Use measured drawings, archives, open-air museums, street-level photos. No generated pictures as a source for how things are built.

## Order of work

1. **Plan from above, in 2D.** Landmark, paths, water, places for action, views.
2. **Grey blocks at real size.** Walk it with the real camera. Time it.
3. **Big shapes.** One landmark seen from almost everywhere. Hills, walls and trees split the space, so each place is a reveal and hidden parts cost nothing.
4. **Lock the layout.** After this the map doesn't move.
5. **Light,** before detail.
6. **Ground, buildings, plants, small things,** in that order.

## Land

**Don't start with noise.** Real land is cut by water, and that is what the eye knows. There is a tool for it:

```
python "${CLAUDE_SKILL_DIR}/scripts/land.py" example art/land/valley/land.json      then change it: kind, size, height, river, roads, villages
python "${CLAUDE_SKILL_DIR}/scripts/land.py" make  art/land/valley/land.json        about half a minute
python "${CLAUDE_SKILL_DIR}/scripts/land.py" view  art/land/valley/land.json --from 850,1500 --to 1000,300
```

The ground rises, every stream cuts down to the river, side valleys join it, rain makes gullies, loose stone slides, and only then come the road and the level places. The land makes room for them, and the road looks for the least steep way between its points. Out come a height map in 16 bit, tiles that meet, masks for ground and woods, places for trees, the lines of river, streams and roads (`paths.json`), and pictures from eye height.

- **The sheet is the source,** some hundred bytes. The land comes from it again at any time, always the same. So change the sheet, never the picture.
- **`check` must be clean:** tiles meet, river runs downhill, road can be driven, village is level, not too steep.
- **A lot of land?** One sheet for a region of 2 to 8 km and cut it with `tiles`. Never make neighbours separately, their edges won't meet. Several regions: a mountain or the sea between them, or one sheet with more points.
- **Points:** 1 to 2 m each where one walks, 4 to 8 m for what is only seen. 1009, 2017 and 4033 fit Unreal. `info.json` has the scale to type in.
- **It is the base, not the finished place.** Cliffs, stones, plants, water and materials come on top, and those decide how close to real it looks. Its pictures show shape and light only.
- **How good is it?** Judges who didn't know the maker gave its valley 5.7 of 10, and 4.7 to one a helper programmed in eight minutes without it. What they still missed: fans of rubble where side valleys meet the floor, old river beds, ridges of clearly different size. Put fans and gravel banks there as models and materials, and look at every ridge that repeats.
- Many regions: one maker for each, all with the same numbers for sun, treeline, snow and trees. See `make-aaa:workshop`.

- Height maps in **16 bit**. In 8 bit slopes turn into steps. Add erosion: water cuts channels, rubble gathers under cliffs.
- Ground material by rule: rock on steep slopes, soil and grass on flat ground. Four to six layers. Mix by height, never by a soft fade.
- Cliffs as models. Stretched ground looks wrong above about 50°.
- Rules place 80% of plants and stones. The 20% people remember is placed by hand.
- One wind for grass, trees, cloth and smoke.

## When land looks unfinished

Take three pictures from the player's eye height: down the path, across the open, back where they came from. Then go down this list. The first missing line is the one to fix.

| Missing | Do |
| :--- | :--- |
| **Far** | Three rows behind the last place anyone can go: wooded hill, ridge, mountains. Each paler, cooler and softer than the one before. Simple models or pictures, no collision. The outline has one highest point and is never even |
| **Middle** | Groups of trees with gaps between, not a carpet. Thick edges, open inside. The tops at three heights |
| **Near** | Grass right up to the edge of the path, taller at stones, walls and trunks where no foot goes. Four sizes: tall grass, low plants, litter, pebbles |
| **Joins** | No line between two grounds. Mix by height with noise, so that earth lies in the gaps of the stones. Models that stand in the ground take its colour at the foot |
| **Against repeats** | Change of brightness and colour over 20 to 50 m, a second scale of the same texture far away, one large feature every few steps |
| **Reasons** | Wet and green where water gathers, bare where people walk, rubble below cliffs, moss on the shaded side |

- **Dense where it is seen:** full within 20 to 30 m, half to 60 m, then ground colour that matches the grass. Leave places empty on purpose, or nothing stands out.
- Leaf pictures need gaps as wide as the shoots, and smaller versions that **keep the same share of leaf.** Otherwise distant trees turn into solid blobs or vanish. Forests of thousands: `${CLAUDE_SKILL_DIR}/../keywords/references/far-things.md`.
- Check in the darkest mood of the game. A dark picture hides an unfinished land from you, not from the player.

## Buildings

- **Never model a house. Model a kit** of 10 to 30 pieces on a strict grid, with the pivot in the same corner. Doors and ceilings are larger than in life, because the camera needs room.
- First test: **three different buildings from grey pieces,** walked through and fought in.
- Corner pieces hide the seams. The roof edge is modelled, so the outline is not a straight line.
- Repeating materials for large surfaces, one shared sheet of strips for beams, frames and hinges, painted masks for damage, moss and damp, projected stains.
- **Inside:** who lives here, and what do they do all day? Place large, then medium, then small things. Save good groups and reuse them.
- Nothing is perfectly straight. Ridges sag, posts lean 1 to 2°.
- **A texture is not a wall.** Bricks, boards, posts and beams get real bumps and ridges: joints 5 to 10 mm deep, each brick at its own height, long cracks in posts, an uneven line at the corner. Put a lamp beside it: no shadow in the joints means wallpaper. Which means where, and two scripts that make it: `${CLAUDE_PLUGIN_ROOT}/skills/workshop/references/relief.md`.
- Dirt follows water, damp and hands. Never random.
- Hide the line where a wall meets the ground: stones, grass, leaves, clutter.
- Streets curve, houses step forward and back, roof directions change.

## Light

Build it in layers and look at a screenshot after each. A flat scene is missing a layer, not detail.

| Layer | Fixes |
| :--- | :--- |
| Sky | Flat, even light |
| Sun or moon | No shape, no time of day |
| Bounce light | Dead black shadows |
| Contact shadows | Things that float |
| Haze and fog | No distance |
| Roughness | Everything like plastic |
| Camera: tone, bloom, exposure | Burnt whites |

- Warm against cool. One main direction.
- Three depths: near is dark and sharp, middle is where you play, far is pale and soft.
- **Read test:** make a screenshot grey and 200 pixels wide. Can you still see the player, the danger and the way?

## Budget habits

- Draw repeated pieces together (instancing or Nanite).
- Simple collision, never the detailed model.
- Small things disappear at 30 to 50 m. Whole buildings become one simple model at 150 to 250 m.
- Test the full place, not one house.
- Stream in pieces, and measure the worst frame while travelling, not the average.
