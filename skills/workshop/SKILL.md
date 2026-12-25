---
name: workshop
description: Builds large things from parts that several helpers make at the same time, each helper only one part and nothing else, and keeps the asset tree that gives everything in the game one place and one name (House 1, Room 2, Sofa 2.1). Use when someone asks for a building, street, vehicle, weapon, interior, set of props, animations, sounds or screens that is too big for one go, when work should be split among agents, when parts don't fit together, or when it must be clear which object is meant.
---

# Workshop: one helper, one part

**The idea:** a building is a few parts that repeat. Each part gets its own maker. All work at the same time, and know nothing else. The director writes the sheet before and judges the whole after. The developer puts the parts in place.

```
director    cuts it into parts, writes the kit sheet, checks the plan
            └─ grey blocks stand in the game at once: size and place are tested before anyone makes detail
makers      ├─ part 1     ├─ part 2     ├─ part 3     ├─ part 4        at the same time, one each
            each checks its own part until it says "fits"
developer   puts them in place, joins materials and light, adds them to the asset tree
director    looks at the whole in the running game, sends back ONE part with ONE sentence
tester      knows none of this and says what looks wrong
```

## When it pays

- **Yes:** three or more parts, each at least half an hour of work, and most of them used several times.
- **No:** one small thing, or parts so entwined that every change touches all of them (one face, one fight between two people). One developer does that better.
- Each maker costs its own tokens. Measured on a house front, see below. **There is no fixed number:** as many makers as there are independent parts. Only the computer sets a limit: a maker with Blender or a game engine open needs 1 to 2 GB of memory. Look at the free memory, start what fits, and start the next as soon as one is done. Two that need the game engine never run together.

## 1. Cut it

Cut where the real thing has a joint. Never through something one looks at.

| To make | Parts, one maker each | What must fit |
| :--- | :--- | :--- |
| Building outside | Wall with window, ground floor or door, corner, roof edge | Size, joint profile, rows of bricks |
| Room | Shell, large furniture, small things, lamps | Metres, one style, one wear |
| Street | Road and kerb, house fronts, street furniture, signs | Height of kerb, distances, ground line |
| Vehicle | Body, wheels and axles, inside, lamps and glass | Axle positions, wheel arches, glass edge |
| Weapon | Each part that moves by itself | Pivot points, travel, one metal |
| Clothing | Each layer: shirt, coat, belt, shoes | The same body, gaps between layers |
| Moves of a fighter | One attack each, or one direction of walking each | Skeleton, first and last pose, frames per second |
| Sound of an action | One surface or one layer each | Loudness, length, start without silence |
| Screens | One screen each | Grid, letters, colours, how one goes back |
| Level | One room or arena each | Doors, sight lines, height of steps |

Two makers would argue over something? Then it belongs to the sheet, or both parts belong to one maker.

## 2. Write the sheet

**For everything that has a shape** use the tool. It turns one sheet into briefs, grey blocks, checks and the finished whole:

```
python "${CLAUDE_SKILL_DIR}/scripts/kit.py" example art/kits/house/kit.json     a filled-in example, change it
python "${CLAUDE_SKILL_DIR}/scripts/kit.py" plan  art/kits/house/kit.json       rows equally long, joints agree, nothing inside something else
python "${CLAUDE_SKILL_DIR}/scripts/kit.py" grey  art/kits/house/kit.json       blocks for all parts, then "place": walk past it in the game NOW
python "${CLAUDE_SKILL_DIR}/scripts/kit.py" brief art/kits/house/kit.json door  the complete brief for one maker
python "${CLAUDE_SKILL_DIR}/scripts/kit.py" check art/kits/house/kit.json       does each part fit?
python "${CLAUDE_SKILL_DIR}/scripts/kit.py" place art/kits/house/kit.json       whole.glb and placed.json
```

- **What the makers share is decided before:** size of a brick, roundness of edges, depth of glass, names of materials, metres for one texture. What the sheet leaves open, every maker decides in another way.
- **Materials belong to nobody.** Makers give surfaces the right names. The developer makes each material once, for all.
- **Corners need their own part.** Two walls that simply meet stand inside each other. The plan says so.
- **Sizes that fit the texture:** a multiple of half a texture, or bricks break at each joint.
- **Used more than four times?** Order a second version as its own part (`window_b`), or let the developer change curtain, dirt and lamp each time.

**For moves, sounds, screens and levels** the same brief by hand, in this order: *You make only X. Not: ... It belongs to: ... Fixed (what must fit, in numbers): ... The look all share: ... Your files: ... Done means (a command or a thing one can see): ... Report in 80 words.*

## 2b. Two ways to share

Makers don't talk to each other. They share in two ways, both written in the sheet, both of fixed size:

| | Who with | What | Where |
| :--- | :--- | :--- | :--- |
| **Sideways** | The parts that touch | The joint: exact profile, size, rows that run on | `joints`, `left`, `right`, `bottom`, `top` |
| **Vertical** | **Any** part, however far away | One fact it needs: height of a lintel, colour of a sofa, a scar on a cheek | `card` and `reads` |

- **A card says what others may need to know of a thing.** At most five short facts, no description. `"card": {"lintel": "lower edge 2.85 m, upper edge 3.075 m"}`
- **A part reads the facts it needs and no more,** at most six: `"reads": {"shop": ["lintel"]}`. The brief then carries that one line, not the other part. So briefs stay short, however large the game gets.
- **Cards are written before the makers start.** So nobody waits for anybody and no extra round is needed.
- In the asset tree the same goes for the whole game: the curtain in room 5 reads the colour of the sofa in room 2, the boss in the last level reads the wound from the first.

```
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" card  "Sofa 2.1" "colour: red leather" "height: 0.82 m"
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" link  "Curtain 5.1" "Sofa 2.1" colour
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" brief "Curtain 5.1"      own card + room + house + what it reads: all its maker must know
```

**A fact changes?** Everything that reads it says so at once, and `tree.py check` stays red until each was looked at again and linked again. That is the whole point: change the sofa, and the curtain three rooms away reports itself.

How to find what to share: look at the whole and ask of each thing "what would look wrong beside it, or later, if its maker had never seen it?" Mostly heights in one line, colours, wear, light direction, size of letters, a person's marks and habits.

**Walls and wood get relief, not only a texture.** Write it into the sheet before the makers start: depth of joints, how far bricks and boards stand out, age. `${CLAUDE_SKILL_DIR}/references/relief.md` says which means where, `relief.py` and `relief_mesh.py` beside `kit.py` make it with real millimetres. All makers use the same height pictures.

## 3. Start the makers

Start `make-aaa:maker` once for each part, **all in one message,** each with its brief from the tool (`kit.py brief`, or `tree.py brief` for a single thing) and nothing more. Not the vision, not the story, not the other briefs. A short brief is why this is cheap and why nobody wanders off.

**You do this one task and nothing else** is the first line of the role. If a maker reports that the sheet can't work, stop all, change the sheet, start again. Never let one maker bend a joint.

## 4. Put it together

1. `check` for all parts, then `place`. A part that is missing stays grey, nobody waits.
2. The developer brings the parts in as **instances**: one model, many places. `placed.json` has the position of each.
3. Director and tester look at the whole from where the player stands. Typical faults now: every part is nice but all are equally loud, one is cleaner than the rest, the same window eight times. Send back one part with one sentence, or change it in the shared material.
4. All of it into the asset tree.

## 5. The asset tree: a must

**Everything in the game has one place in `docs/TREE.md` and one name.** Then "make Sofa 2.1 red" can only mean one thing, for people and for helpers.

```
- House 1 = SM_House                 big node: a building, a street, a vehicle, also "People", "Sounds", "Screens"
  - Room 2                           small node
    - Sofa 2.1 = SM_Sofa | torn      single thing: first sofa of room 2, made from the asset SM_Sofa
      - Cushion 2.1.1 = SM_Cushion
  - Corridor 1
    - Lamp 1.1 = SM_Lamp
```

```
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" add "House 1/Room 2/Sofa" SM_Sofa     gives it the next free number
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" find "sofa 2.1"                       where, from what, what is in it, who shares its asset
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" uses SM_Sofa                          everywhere it stands
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" set "sofa 2.1" SM_Sofa_Red            this one. With --all every one made from the same asset
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" take art/kits/house/placed.json "House 1"
python "${CLAUDE_SKILL_DIR}/scripts/tree.py" check --game . --seen names.txt       nothing missing, in both directions
```

- **Into the tree first, then into the game.** What isn't in the tree isn't finished.
- **The object in the engine carries the same name:** `tree.py names` prints `House_1/Room_2/Sofa_2.1`. In Unreal use it as the label and folders of the actor, in a web game as the name of the node. Let the game write out all its names once (`names.txt`), and `check --seen` finds what only one side knows.
- **One or all?** "Change the sofa" can mean the thing (`set "sofa 2.1"`) or the asset that stands in five rooms (`--all`). `find` shows how many share it. Ask when it isn't clear.
- A number is never given to something else later. After `drop` it stays free until somebody adds again, so say the name and the room for things that were taken out.
- Many tiny things of one kind (grass, stones, bottles in a pile) are **one** node with a note: `Bottles 2.1 = SM_Bottle | 40, thrown by data`.
- Asked about a thing by name? `find` first. It costs a few words, reading the level costs thousands.

## What this has shown

One trial with the example kit: the front of a row house, 7.2 x 9.6 m, four makers on `sonnet` at the same time.

- Each part took one maker 2.5 to 3.5 minutes and about 125,000 tokens, as the app counts them. All four said "fits".
- 16 pieces, 43,600 triangles. No joint visible, the rows of bricks run on over all pieces.
- **One fault showed only in the whole:** the window sills were inside out, so bricks shone through. The maker's own picture hid it. `check` now looks at each piece, and `shot.py` shows such holes.
- **Vertical sharing, tried on the door:** its lintel sat 75 mm lower than the shop's beside it, since neither maker knew of the other. One fact on the shop's card, read by the door, and one maker changed one thing in 74 seconds. Now both lintels are one line. Next time the card is there before the makers start.
- What was still weak after that: the same dark stain below every window, since all bays share one brick picture, and the stone and wood are plain colours. That is the developer's work on the shared materials (keywords `Macro variation noise`, `No two copies`, `Marks from running water`), not a reason to send parts back.

So: four parts that fit are the beginning. Look at the whole, always.
