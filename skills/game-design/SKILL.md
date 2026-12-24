---
name: game-design
description: Designs how a game plays for any genre, including studying reference games, pillars, core loop, difficulty, enemies and bosses, levels, open worlds, progression and guidance. Use when designing or reviewing a mechanic, level, boss, world map or progression, or when someone names a game theirs should feel like.
---

# Design the game

## Study other games properly

1. Pick 3 to 5 games and one question for each. "What makes it good" is not a question. "How long is an enemy's warning before it hits?" is.
2. Watch full playthroughs, not trailers. Take a picture every few seconds, then every frame around the moment that matters.
3. Write three columns: **seen** (with a time stamp), **read** (with a link), **what we take or leave, and why**.
4. Measure: warning times, hits to win, distance between points of interest, seconds without anything to do, length of a first win.
5. Take the reason, not the surface. Copying a feature without its reason makes a worse version of someone else's game.

## The frame

- **Pillars:** three sentences that decide arguments. Each must rule something out.
- **Core loop:** what the player does every 30 seconds, every 5 minutes, every hour. If the 30 seconds aren't fun in grey blocks, nothing above them helps.
- **What the player is good at after five hours** that they couldn't do in the first. That is the real progression.
- **What the game will not have.** As important as what it will.

## Fair difficulty

- Every threat gives a warning a person can react to. Human reaction takes about 0.3 s, so 0.5 to 1 s for a first threat and less only inside a known pattern.
- Danger from off screen is announced by sound first.
- Signs differ by shape and sound, not only by colour.
- After failing, the player can say why.
- Harder means more to read and decide. More health only means longer.

## Dying and trying again

The player should be thinking about the enemy, not about the walk.

- **Moving again within 3 s, back at the danger within 15 s.** Fade, set back, fade. No menu, no loading screen: keep the level in memory and reset only what changed.
- A checkpoint **before every fight** that can be lost, after every talk or scene, and at the door of a boss. Never before a scene that can't be skipped.
- Kept: what was found, learned, opened and heard. Set back: enemies, health, the tools the fight needs. Never bring someone back without what they need to win.
- Say in one short line what killed them, if it wasn't plain to see.
- After several losses at one place offer help, openly: more time to react, a hint, a shorter fight.
- A long way back is only right when the way itself is the game.
- Test it: let the bot lose ten times in a row at each place, and measure the seconds.

## Enemies and bosses

Who attacks when, distance and warnings are in `enemies`. Each enemy asks **one question** the others don't. A group is a mix of questions. A boss tests everything learned, in phases that change the question, and shows its story through how it moves.

## Levels

1. The path as grey blocks, at the real size of the player and camera.
2. A landmark visible from most of it. Paths curve, so something new appears often.
3. Teach a thing in safety, test it, combine it, then twist it.
4. Tension needs rest. Mark both on a line over time, and look for flat stretches.
5. Time it on a recording. More than about 30 seconds with nothing to do, see or decide needs a reason.

## Open worlds

- Small and full beats big and empty. Decide the size from what you can fill by hand, not from what the engine can load.
- From any road there is one near thing and one far thing worth going to.
- Guide in this order: view, landmark, smoke or light, wind or animals, sound. Markers last.
- Each region has its own colour, landmark, danger and reason to go.
- What happened there stays changed.

## Other genres

| Genre | The 30 seconds to get right first |
| :--- | :--- |
| Melee action | One attack, one defence, one enemy. See `action-feel` |
| Shooter | Aim, recoil, hit answer, cover |
| Platformer | Run, jump, land, edge forgiveness |
| Racing | One car, one corner |
| Horror | Walking through one dark room with sound |
| Role-playing | One talk that changes one thing |
| Strategy | One interesting choice with a visible result |
| Puzzle | One rule, then its first surprise |

## Before you call a design finished

- [ ] It fits the pillars
- [ ] Someone can explain it in one sentence
- [ ] It was fun in grey
- [ ] Its numbers are in the metrics file
- [ ] Something was removed to make room for it
