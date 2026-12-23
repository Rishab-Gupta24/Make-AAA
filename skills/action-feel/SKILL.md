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

Lock the player's movement and reach first. Tune enemies to it afterwards.
