---
name: enemies
description: Builds enemies that are fair, readable and dangerous, including who may attack, spacing, flanking, warnings, hearing and seeing, group roles and bosses, for any engine. Use when enemies crowd the player, attack all at once, feel unfair or stupid, or when building or tuning enemy behaviour.
---

# Enemies

**An enemy exists to make the player feel something, not to win.** Stupid but readable beats clever and invisible.

## Who may attack: tickets

The group shares a few tickets. No ticket, no attack.

1. One small manager per fight, not a brain in each enemy. It holds the tickets: **1 on easy, 2 normally, 3 at the most.** Heavy attacks cost two. Shooters have a ticket of their own.
2. An enemy asks. It gets one only if the player isn't already on the ground, it is near enough, and at least 0.5 s has passed since the last start.
3. Prefer someone the player can **see.** From behind only after a shout or a step.
4. The ticket goes back when the attack ends, **and** when its holder is hit, dies, falls or gets stuck. Give it a time limit too. A lost ticket makes everybody stand still for ever.
5. After an attack that enemy waits 1 to 2 s, a little different each time.

## Where the others stand

| Ring | Distance | Who |
| :--- | :--- | :--- |
| Attack | weapon reach, about 1.5 m | Ticket holders only |
| Waiting | 3 to 4 m | The rest. Facing the player, walking slowly round |
| Far | 6 to 10 m | Shooters, newcomers |

- Keep them at least 1.5 m apart. Push softly, never teleport.
- If the player comes closer, they **step back.** If they don't, "waiting" looks like a wall of bodies.
- **Flanking:** give each a place on the ring, for example 60° apart. The one with the widest gap to the next moves there. Two in front, one at the side is a good picture. Three behind is a mistake.
- Waiting is acting: shift weight, raise the weapon, call out, start and stop. Never stand still in a row.

## The warning

| | Time from first movement to danger |
| :--- | :--- |
| First blow of a normal enemy | 0.5 to 0.8 s |
| Second and third of a chain | from 0.3 s, always in the same rhythm |
| Heavy or deadly | 0.9 to 1.4 s |
| Boss, late, after the player has learned it | from 0.4 s |

- **Outline first.** Weapon up, body turned away, a short stop at the top. If a black figure at fighting distance doesn't show which attack comes, change the pose, not the effect.
- Then sound: a breath or a shout, a different one for each attack. Then a small light or glint. Never only colour.
- It turns towards the player in the first two thirds of the warning, then **locks.** An attack that follows to the end can't be dodged and feels like cheating.
- Afterwards it is open for 0.6 to 1.2 s. That is the player's turn. Without it, "they swing faster than me", whatever the table says.
- A light hit may stop the first half of the warning. In the second half only a heavy one does. So hits matter, and hammering one button doesn't win.

## Roles

Three or four that ask different questions: one that presses, one that blocks, one that shoots, one that calls others. Mix them. Never more than two new questions in one fight.

## Seeing, hearing, losing

- See in a cone, with a second of doubt before the alarm. Hear steps and fights at a distance.
- They say aloud what they know: "Who's there?", "Behind the cart!" It makes simple rules look clever.
- They lose the player too: walk to the last place, look round, go back.
- They walk the path mesh and check it before a step back. Look at every door.

## Build and test

- States as data: *wait, come, warn, strike, open, hurt, down.* Draw the state above the head in test mode, and the tickets on screen.
- Fixed steps, a fixed seed. Same fight at 30, 60 and 120 fps.
- Ten enemies, one player who does nothing: they still come one or two at a time.
- `fight_report.py` in the `playtest` skill checks tickets, distance, warning and what is off screen.
- See it work in `${CLAUDE_SKILL_DIR}/../action-feel/room`: switch 2.
- Then the person plays. Ask: "Did you know why you were hit?" Yes every time, or it isn't done.
