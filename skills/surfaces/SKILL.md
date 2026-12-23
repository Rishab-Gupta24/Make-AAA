---
name: surfaces
description: Makes the world and the characters mark each other, with footsteps by ground type, mud, wetness, drying, footprints, snow tracks, ripples, bending grass and dust, inside a small performance budget. Use when a scene looks clean, dead or floaty, or when building footsteps, weather effects, wet materials, tracks or foliage interaction in any engine.
---

# Surfaces that answer

A plain model that gets muddy feels more real than a detailed one that stays clean. The world marks the character, and the character marks the world.

## One step, one message

Build this first. Everything else listens to it, so nothing can disagree.

1. **Each ground carries a tag:** dry earth, mud, shallow water, snow, dry stone, wet stone, wood, grass, metal, whatever your game has. Painted terrain and placed models both need it.
2. **The animation says when a foot lands,** and which foot.
3. **Then one short look down,** from about 25 cm above the sole to 20 cm below. Not every frame, not for every bone.
4. **One message** with ground, place, slope, speed and foot goes to sound, particles, prints, dirt and vibration.

## In this order

Each line is worth having without the next. Stop where the budget or the game ends.

| # | Effect | Cost |
| :--- | :--- | :--- |
| 1 | Step sounds and particles by ground | Tiny |
| 2 | Feet fitted to stairs and slopes, with the hips lowered to match | Small |
| 3 | Grass bends within about 90 cm and springs back | Small |
| 4 | Rain and water: darker, shinier | Small |
| 5 | Mud climbs from the soles, dries, washes off | Small |
| 6 | 4 to 8 fading prints on clean floors | Small |
| 7 | Rings and splashes, stronger with speed | Medium |
| 8 | Real tracks in snow, sand, mud | Largest |

## Dirt and water on a character

Keep a few numbers per character: how much mud, how wet the mud is, how wet the clothes are, how many dirty steps are left. Change them on each step and about four times a second. Let the material smooth it.

Starting values: +0.12 mud a step, +0.45 for a roll, −0.35 a step in water. Drying takes about a minute, and about a fifth of that beside a fire.

**In the material:**

- Height from 0 at the sole to 1 at the knee. Mud covers what is **below** the mud line, plus noise, so the edge is never a ruler line.
- Dirt fills seams first. Use the baked occlusion.
- **Wet cloth, leather, wood, soil:** 35 to 55% darker and a little more colourful. **Bare metal doesn't darken.** Mask it out.
- Roughness falls when wet: mud from 0.85 to 0.15, cloth from 0.90 to 0.35.
- Snow, ash and rain only on surfaces that face up.
- **Water line:** wet below the surface with a soft 10 cm edge. Store the highest line **relative to the body.** Compared with the world only, the clothes are dry the moment the character climbs out.

## Tracks

- Hard floors: flat prints from a pool, fading after about 20 seconds.
- Soft ground: one picture around the player, for example 1024 pixels for 20 × 20 m, holding depth and rim. Draw into it only when something touches the ground. When the player moves, scroll it by whole pixels, or the tracks swim.
- That is about 2 cm per pixel: enough for a trodden path, too coarse for the pattern of a sole. Add a flat print for close-ups.
- Tracks are a look. If they change footing or reach, everyone must see and understand it.

## Fair play

Ground may slow someone or change the sound. A random slip in the middle of a fight feels like a bug.

## Budget

About 1 ms for all of it on the graphics card at 60 fps is a good target. Measure before and after each line of the table.

- Mud and water only on the player and people close by
- 30 to 50 prints at once, from a pool
- Grass bending within 15 to 20 m of the camera. Send a short list of positions if more than the player should bend it
- Up to 5 particles for a walking step, 25 for a sprint, none far away or off screen

## The test strip

Ten metres in the grey room: mud, puddle, wooden boards, high grass, fire. Walk, sprint and roll along it.

- [ ] Soles first, no straight edge
- [ ] The puddle washes it off
- [ ] Wet prints fade on the boards
- [ ] The grass opens and closes
- [ ] The character dries beside the fire
- [ ] Every step sounds right, exactly when the foot lands
- [ ] It reads in the game's darkest light too
- [ ] The player is as easy to see as before
