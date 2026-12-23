---
name: performance
description: Measures and improves game speed and memory, with frame budgets, a repeatable speed test, and common traps in reading the numbers. Use after adding anything to a game, when it stutters or runs out of video memory, or when setting budgets for a target machine.
---

# Speed

**Measure after every addition.** A slowdown found the same day has one cause. Found in the last month, it has forty.

## Set the limits first

| Target | Whole frame | Plan the graphics part for | Plan game code for |
| :--- | ---: | ---: | ---: |
| 30 fps | 33.3 ms | 28 ms | 20 ms |
| 60 fps | 16.6 ms | 14 ms | 10 ms |
| 120 fps | 8.3 ms | 7 ms | 5 ms |

- Judge by the **95% line and the worst frame,** not the average. Players feel the hitch.
- Leave a fifth of the video memory free. The system and other programs need it.
- Use the weakest machine you promise to support, at the promised resolution.

## A test you can repeat

1. The same scene, the same path, played by a bot. Throw away the first seconds while things load.
2. Nothing else running. Compiling or another test ruins the numbers.
3. Write the result with its date in the metrics file.
4. Change one thing, measure again.

For Unreal, `${CLAUDE_SKILL_DIR}/scripts/unreal_csv_report.py` reads the engine's CSV profile and compares it with your limits. It explains how to record one at the top of the file.

## Read the numbers carefully

- **Exactly 16.7 or 33.3 ms while the graphics card is half idle** is a frame cap, not your game. Look for vertical sync, a laptop on battery or a driver setting.
- Graphics time high: resolution, shadows, see-through layers, fog, reflections. Lower the resolution. If the time falls, it is the pixels.
- Game code high: count what runs every frame. Most of it doesn't need to.
- Both low, but it still stutters: loading, shader compiling, memory clean-up.
- Editor numbers are worse than the finished game. Compare like with like.

## Cheapest first

1. Don't do it at all. Is it ever seen?
2. Do it beforehand: baked light, simulated cloth, calculated tables.
3. Do it less often, or only near the player.
4. Share it: same material, same model drawn many times, shared texture sheets.
5. Make it simpler far away.
6. Only then, make the code faster.

Usual suspects: too many lights that cast shadows, overlapping leaves and smoke, 4K textures nobody gets close to, physics on small debris, everything ticking every frame, detailed collision.

## Then look at it

Every saving is checked with a picture before and after, from the game camera. If nobody sees the difference, keep it.
