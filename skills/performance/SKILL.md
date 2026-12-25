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
| 60 fps | 16.67 ms | 14 ms | 10 ms |
| 120 fps | 8.3 ms | 7 ms | 5 ms |

- Judge by the **95% line and the worst frame,** not the average. Players feel the hitch.
- Leave a fifth of the video memory free. The system and other programs need it.
- Use the weakest machine you promise to support, at the promised resolution.

## A test you can repeat

1. The same scene, the same path, played by a bot. Throw away the first seconds while things load.
2. Nothing else running. Compiling or another test ruins the numbers.
3. Write the result with its date in the metrics file.
4. Change one thing, measure again.

For Unreal, `${CLAUDE_SKILL_DIR}/scripts/unreal_csv_report.py` reads the engine's CSV profile and compares it with your limits. It explains how to record one at the top of the file. A file without frame times, or without a limit you named, fails: nothing measured is never a pass.

## Work and smoothness are two questions

**Measure alone.** Look first whether another game, editor or build is running, maybe from another chat. A second Unreal made the same scene go from 8 to 27 ms. Wait for it, never close it: it belongs to somebody.

- **How much work is a frame?** A bot, off screen, always the same. Good for comparing yesterday with today.
- **Does it feel smooth?** Only a real session answers that: the real window, full size, with sound, a free clock, the power setting the person uses, from the title on. `${CLAUDE_SKILL_DIR}/scripts/pace.py` judges such a recording and refuses one made with a fixed clock.

If a slow frame shows normal game, drawing and graphics times and only the whole frame and the input delay rise, the picture waits to be **shown.** Making the game lighter won't help. Look at the window mode, vertical sync, frame limit, power mode, a laptop with two graphics cards, and other programs.

The two can differ by half. Before you say "it runs at 60", have the second one. Print the size that was really drawn too: engines shrink windows without a word. And run nothing heavy yourself while the person plays.

## Who eats the time: switch one thing off

The quickest honest way to find the cause. Same camera, same path, **fixed picture size,** the worst place.

1. Measure as it is, twice. The difference between the two is your noise. Smaller gains don't count.
2. Switch off **one** thing: fog, particles, shadows, grass, bounce, reflections. Measure. Switch it on again. Next one.
3. Write the table, with "no measurable gain" where there was none. These lines are worth as much: nobody works on them for nothing.
4. Start with the largest. A share turns into speed like this: something that takes 30% of the picture's time gives 43% more pictures when it is gone (1 / 0.7), but only 18% more when you halve it (1 / 0.85).

In a published example of a night drive, the fog took 25 to 31%, flying sand 8 to 14%, shadows and grass nothing measurable. By feeling everybody would have started with the shadows.

## More pictures a second, but of what size?

**Never report a gain without the size that was drawn.** In the same example the new version ran 25% faster, and also drew 21% fewer pixels, because the automatic size had been changed too. At a fixed full size, by its own table, nothing measurable was left: 36.1 against 37.0. It is fine to win by size, if it looks as good. But say so.

- Compare versions with `r.DynamicRes.OperationMode=0` and a fixed `r.ScreenPercentage`. Then once more as the player gets it.
- Also write down the slowest 1%. It showed 29 while the average said 54.
- On the same power setting, straight after each other. Twenty minutes later a laptop is warmer and slower.

## Read the numbers carefully

- **Exactly 16.7 or 33.3 ms while the graphics card is half idle** is a frame cap, not your game. Look for vertical sync, a laptop on battery or a driver setting.
- Graphics time high: resolution, shadows, see-through layers, fog, reflections. Lower the resolution. If the time falls, it is the pixels.
- Game code high: count what runs every frame. Most of it doesn't need to.
- Hitches only the first time something happens: a sound, effect or shader is loaded at that moment. Load it before, and play each once behind the loading screen.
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
