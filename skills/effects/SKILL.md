---
name: effects
description: Makes fire, smoke, embers, sparks, dust, impacts, explosions, magic, rain and wind look alive and stay cheap, in any engine. Use when fire or smoke looks fake, when hits need sparks and dust, when a scene needs moving air, or when effects cost too much speed.
---

# Effects

Study a real one first, in slow motion: what comes first, how long does each part live, where does it go? An effect has **a birth, a peak and an end,** and it always changes something around it.

## Fire, in six layers

Look at a picture after each. A fire that looks fake is missing a layer, usually the last.

| # | Layer | Starting values |
| :--- | :--- | :--- |
| 1 | **Bed:** glowing wood or coal that pulses slowly | Bright only in the cracks |
| 2 | **Flames:** 20 to 40 soft pictures, born wide, getting narrow, torn off at the top | Live 0.4 to 0.8 s, rise 1.5 to 2 m/s, each with another start frame, size and spin |
| 3 | **Embers:** few, small, bright, on a wavering path | 5 to 15 a second, live 1 to 2.5 s, cool from yellow to dark red |
| 4 | **Smoke:** begins **above** the flames, dark and thin, grows to 3 or 4 times its size | Lives 2 to 4 s, at most 15 to 20% visible, lit by the fire from below |
| 5 | **Air:** heat haze over the flames, and everything leans with the world's wind | Small. If people notice it, halve it |
| 6 | **Light:** warm, about 1,900 K, low, in the flames | Brightness wavers 10 to 20% from two or three slow waves plus a little noise, and the light **moves** a few centimetres |

- The middle of a flame is nearly white-yellow, the edge orange, the tip dark red. Even orange looks like plastic.
- No hard line where a flame picture meets the ground: soft edges against depth.
- One light with shadows per fire at most, and only for near ones. Shadows that move on the wall do more than any flame. The rest get a light without shadows, far ones none.
- **Volume fog and smoke** catch the light and give a night its depth. Keep the fog thin, and low resolution is fine.
- Around it: soot on the stones, melted snow, a warm face, crackling with rare pops from its place, embers when a body falls near.
- **Test:** hide the flames. The light on the walls must still say *fire.*

## A hit

All on the frame of contact, at the place of contact, thrown along the direction of the blow:

- a flash of 0.03 to 0.06 s, very small
- 8 to 20 sparks for metal on metal, chips for wood, dust for cloth and earth. **By material,** never one effect for everything
- a puff that stays 0.5 to 0.8 s, and dust from the feet
- a mark that remains for a while
- a heavy hit has more, larger and longer. A miss has nothing

They run on while the fighters are slowed. Never cover the enemy's next warning.

## Rain, dust, leaves, magic

- Weather needs three parts: near drops, far haze, and **answers on surfaces.** Without the third it is a filter on the screen. See `surfaces`.
- Every scene gets something small that moves: dust in a beam, ash, insects, leaves. Few of them.
- Magic follows the same rules as fire: gather, release, leave a trace. One shape and one colour per kind.

## Cheap enough

- The cost is **see-through layers on top of each other,** not the number of particles. Few large soft pictures over the whole screen cost more than a thousand sparks. Use the overdraw view.
- Cut the empty corners of the pictures. Work out fog at the corners of small particles, not at every pixel, and don't draw those too faint to see. Fewer, better pictures with 8 × 8 frames.
- Nearer than 15 m everything, then no haze and half the smoke, far away one flat moving picture.
- Pools: nothing is made or loaded at the moment of the first hit. **Play each effect once behind the loading screen,** or the first one stutters.
- Springs and shakes run in small fixed steps. With one big step at a low frame rate they fly off the screen.
- All of it in the busiest fight: about 2 ms at 60 fps.
