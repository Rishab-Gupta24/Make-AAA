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

- Height maps in **16 bit**. In 8 bit slopes turn into steps. Add erosion: water cuts channels, rubble gathers under cliffs.
- Ground material by rule: rock on steep slopes, soil and grass on flat ground. Four to six layers. Mix by height, never by a soft fade.
- Cliffs as models. Stretched ground looks wrong above about 50°.
- Rules place 80% of plants and stones. The 20% people remember is placed by hand.
- One wind for grass, trees, cloth and smoke.

## Buildings

- **Never model a house. Model a kit** of 10 to 30 pieces on a strict grid, with the pivot in the same corner. Doors and ceilings are larger than in life, because the camera needs room.
- First test: **three different buildings from grey pieces,** walked through and fought in.
- Corner pieces hide the seams. The roof edge is modelled, so the outline is not a straight line.
- Repeating materials for large surfaces, one shared sheet of strips for beams, frames and hinges, painted masks for damage, moss and damp, projected stains.
- **Inside:** who lives here, and what do they do all day? Place large, then medium, then small things. Save good groups and reuse them.
- Nothing is perfectly straight. Ridges sag, posts lean 1 to 2°.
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
