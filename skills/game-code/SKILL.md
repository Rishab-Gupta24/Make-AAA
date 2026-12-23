---
name: game-code
description: Structures and writes game code in any engine, including game loop, input, state machines, camera, enemy and opponent behaviour, spawning, level flow, saving, data files and tests. Use when creating a game project's code, adding a gameplay system or enemy AI, writing a save system, or when game code is tangled, behaves differently at other frame rates or breaks when something is added.
---

# Game code that survives the whole project

## Layout

```
Rules      who hits whom, who wins, what is allowed.   Knows nothing about pictures
Actors     player, enemies, doors.                     Ask the rules, move the bodies
Show       animation, effects, sound, camera, screen.  Listens, never decides
Flow       title, level, pause, end, save.             Starts and stops the others
Data       numbers, enemies, levels, lines of text.    No code
Test       bot, logic tests.                           Uses the same buttons as a player
```

**The arrow goes one way.** Show listens to actors, actors ask rules. If a sound decides whether a hit counts, it is in the wrong place. A small game keeps the same layers in a few files.

## From the first day

- **Fixed steps for the rules** (usually 60 a second), drawing as often as the screen can. In frame-based code, multiply by the frame time, and never smooth with a plain `x += (goal - x) * 0.1`. Use `1 - exp(-speed * time)`.
- **Random numbers from one source with a seed you can set.** Then a bug can be played again.
- **Actions, not keys.** Code asks for "jump", a table says which key or button that is.
- **All tuning in data,** changeable while the game runs.
- **One way to start at any place** in the game, with any equipment, from the command line.
- **A log line for each important event:** hit, death, door, save.

## The player

A state machine with few states: free, acting, hurt, down, in a scene. Each state says what may interrupt it. Presses go into a short memory (0.15 to 0.25 s). See `action-feel`.

**Camera:** follows late and softly, never goes through walls, looks where the player is going, and lets the player win every argument. Shake is small and can be switched off.

## Opponents

1. **Sense:** sight with distance, angle and walls. Hearing. Being hit. A moment of doubt before full alarm.
2. **Decide:** a small state machine or behaviour tree: idle, search, approach, attack, retreat. Decide a few times a second, not every frame.
3. **Act** with the same rules as the player.

What makes them seem clever is being **readable:** they show what they are about to do, react to what the player just did, and use the place.

- **Taking turns:** only one or two attack at once. The others move, threaten and wait for a free turn.
- Keep them apart, so they don't stand inside each other.
- They give up the chase at a border and go home, healed or not. Decide which.
- They never attack from outside the picture without a sound first.
- They miss on purpose sometimes, above all with the first shot.
- Stuck for two seconds? Choose another way. The bot should report it.

**Strategy opponents:** give each possible order a score, take the best, add a little randomness. Show a debug picture of the scores.

## Level flow

A level is a list of beats: scene, goal, fight, rest. A director plays it and must survive a player who leaves early, comes back, dies, or arrives from the wrong side. Every beat can be started directly for testing.

## Saving

- Save **what happened,** not whole objects: ids, positions, flags, numbers. With a version number.
- Write to a new file, read it back, then swap. Keep the previous one.
- Load an old save in a test, after every change to the format.
- Settings live in their own file.

## Speed, simply

Reuse shots, sparks and enemies instead of creating them all the time. Things far away think less often. Nothing searches the whole world each frame. Measure before making clever code. See `performance`.

## Online

The server decides, the player's own actions show at once, and corrections are smoothed. Test with a delay of 150 ms and lost packets from day one. Adding it to a finished game means writing the game again.

## Before you say it works

- [ ] The rules have tests that run in seconds
- [ ] Same result at 30, 60 and 120 fps
- [ ] It can be reached by playing, not only from a test
- [ ] Dying, pausing, saving and leaving in the middle of it do no harm
- [ ] No new warnings in the log
- [ ] Next month's reader finds the number to change in the data, not in the code
