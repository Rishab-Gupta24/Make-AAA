---
name: action-feel
description: Makes attacks, shots, jumps and other player actions feel heavy, quick and fair. Covers timing, input buffering, cancel windows, hit-stop, hit detection, target assist, reactions, camera and sound. Use when combat or movement feels slow, choppy, floaty, weak or unresponsive, or when building a combat system in any engine.
---

# Action feel

**Heavy is not slow.** Weight is contrast: a clear windup, a very fast action, a long slowing down. Behind that, the game accepts the next press early.

All times are **seconds**, never frames, so they mean the same at 30 and 120 fps. The values are starting points to tune by playing.

## One action, as data

```
Id, clip
Windup, Active, Recover        seconds in the game
ClipWindup, ClipActive, ...    seconds in the animation
ChainAt, MoveAt, DefendAt      part of the recovery after which that is allowed
Damage, HitStop, Push, Reach, StepStretch, Next
```

The game's times lead and the animation is stretched to fit, phase by phase. If the animation leads, every art change alters the balance. Stretching more than about 20% looks wrong: make a new clip.

| | Light | Heavy |
| :--- | :--- | :--- |
| Windup | 0.17 to 0.27 | 0.33 to 0.55 |
| Active | 0.05 to 0.14 | 0.05 to 0.15 |
| Recovery | 0.30 to 0.45 | 0.45 to 0.60 |
| Slow-down on a hit | 0.04 to 0.06 | 0.09 to 0.14 |

- Something visible moves on the first frame. Never add a delay to fake weight.
- Hips, then chest, then arms, then weapon.
- The action peaks just before contact and goes on past the target.
- The second attack starts from the end pose of the first. The last of a chain is the biggest.

## The seams

- **Buffer:** remember the newest press for 0.15 to 0.25 s. A newer one replaces it.
- **Point of no return:** once the weapon moves forward, it finishes.
- **Exits open one after another:** defend at 20 to 35% of the recovery, next attack at 35 to 50%, moving at 65 to 80%.
- **Blend** 0.10 to 0.18 s and keep the speed of each limb.

## Reaching the target

- Pick the target from the stick first, then the camera.
- Turn only in the first half of the windup, then lock the direction.
- Stretch the step within a small limit (up to about 1 m). More looks like sliding.

## Hits

- Trace the weapon **between its last and its present position**, at several points along it. A single overlap check misses fast weapons.
- Count each body once per swing.
- One function decides miss, dodged, parried, blocked, hit or kill. It uses only its inputs, so it can be tested without the game.
- Run fight logic in fixed steps (60 per second), whatever the frame rate.
- **The weapon that hits must be the weapon you see.** Measure the distance between them during every swing. A few centimetres are fine, half a metre is a bug you will feel and not find.

## The answer to a hit

Within a tenth of a second: a short slow-down to about 5 to 15% speed and smoothly back (not a dead stop), sparks or dust that keep moving, the body reacting in the direction of the hit on the same frame, a small camera nudge along the hit that springs back, and a layered sound. Nothing at all on a miss. If a hit feels weak, fix these before touching damage.

Push distance and the next step must match, or the second hit of a chain misses.

**Give it weight:** a hit is a short argument between two bodies. The slow-down grows with the blow (0.05 s light, 0.11 s heavy, half as long again for the last one). The one who is hit leans, steps and is pushed the way the weapon went. The weapon itself is slowed by what it meets. If all hits stop for the same time, heavy and light feel the same.

## The camera in a fight

The walking camera is wrong for a fight. Blend to another one within about 0.5 s when it begins, back within 1.5 s after it ends.

- **Pull back** until the player, the target and every enemy within about 8 m fit, up to a limit. Out fast, in slowly, or it pumps.
- **Lean to the group:** look at a point 30 to 40% of the way from the player to their middle, not at the player's back.
- **Wider view:** 5 to 10° more for groups. More bends the edges and makes everything small.
- **Soft lock:** help the aim, turn gently towards the target, let go at once when the player moves the stick. A hard lock only by button, for duels, with left and right to change target.
- Raise it a little with many enemies, so that the first doesn't hide the second.
- Walls: slide in quickly, out slowly, never through. What stands between camera and player fades.
- An attack from outside the picture needs a sound from that side and a small mark at the edge.
- Nudges are along the blow, die within 0.2 s, and can be switched off.

Test: five enemies, back to a wall. `fight_report.py` in `playtest` counts how often someone near is out of the picture.

## Shooters, platformers, driving

- **Shooting:** shot on the frame of the press, recoil that recovers by itself, a different sound and mark for hit, armour and kill.
- **Jumping:** a jump still works about 0.1 s after leaving the edge, and a press 0.1 s before landing counts. Faster down than up.
- **Driving:** weight moves before the car turns. Sound tells the grip. See `vehicles`.

## Five tests, after every change

1. **Quarter speed:** stiff arcs, sliding feet, flips.
2. **No sound:** does the picture alone sell it?
3. **Eyes closed:** is the rhythm even?
4. **Press 0.1 s early and late:** nothing gets lost.
5. **30 fps:** same hits and same results as at 60 and 120.

Then measure a fight with `fight_report.py` from the `playtest` skill.

**Feel the difference:** open `${CLAUDE_SKILL_DIR}/room/index.html` in a browser. A small fight with switches for weight, spacing, camera, fire, movement, sound, prompts and retry. The rules are in `core.js`, `node test.js` checks them. How enemies choose their moment is in `enemies`.

Lock the player's movement and reach first. Tune enemies to it afterwards.
