---
name: characters
description: Guides making game characters, creatures, clothing, armour, hair, weapons and hand-held props, from references to a finished, efficient model. Use when designing, sculpting, texturing, dressing, rigging or budgeting a character or anything they wear or hold.
---

# Characters, clothes and weapons

Start with `imagine`: who is this, and what did life do to them? Faces and bodies are made with `character-creator`.

Bodies and faces: read `${CLAUDE_SKILL_DIR}/references/anatomy.md` first.

**One finished person first.** Before you build a chapter, a town or a crowd, finish one character in one lit place with cloth that moves, and let the person see it on their own screen. A whole game built around people they don't like is lost work.

## References before shapes

- **At least two for each piece, one of them reliable:** a museum record, an archive, a maker's documentation. Shops, replicas and fan pages come second.
- **Other games** show which shapes read from the game camera and how much detail is enough. Learn from them. Never use their files, and never make a piece people would recognise as theirs.
- Sort them: outline and proportion, how it is built, materials and wear, motifs.
- For something invented, find the real thing nearest to each part.
- Keep source and licence in `CREDITS.md`.

## Order

1. **Black outline** from front, side and three-quarter. If it doesn't read from 10 metres, detail won't save it.
2. **Plain shapes in the game,** at real size, in the character's hand or on the body.
3. **Large, medium, small.** Proportions and big folds, then eyelids and bevels, then pores and stitches. Break the symmetry after the first pass.
4. **Game model:** 3 to 5 edge loops at each joint, clean loops round eyes and mouth. Delete what is never seen.
5. **Bake** normal, occlusion, curvature and thickness, matching parts by name.
6. **Materials** with varied roughness. Wear on the ridges, dirt in the corners and at the hem, always with a cause.
7. **Stress test:** deep crouch, arms overhead, sprint, a 90° twist. Look at **every frame**.

## Clothes and armour

- **Build from the inside out:** skin layer, middle layer, outer layer. Every hard piece visibly hangs from something.
- Make cloth from flat sewing patterns and let it fall on the body, inner layers first, in a relaxed A pose at real size.
- Put hard pieces over the finished cloth. Leave room at armpits, elbows and waist.
- Give real thickness: plate 2 to 4 mm, leather 3 to 5 mm, with a rolled edge that catches light.
- **Hard pieces never bend.** Each follows one bone. Hanging plates get a small bone on a spring, so they arrive late.
- Simulate only the loose cloth, on a light model of a few thousand points at most, against a handful of simple capsules. Turn it off at a distance.

| Surface | Metal | Roughness |
| :--- | :--- | :--- |
| Polished edge | 1 | 0.15 to 0.25 |
| Steel, iron | 1 | 0.25 to 0.45 |
| Leather | 0 | 0.45 to 0.65 |
| Skin, oily to dry | 0 | 0.30 to 0.85 |
| Wool, padding, rope | 0 | 0.80 to 0.95 |

## Weapons and tools

Real scale, origin in the grip, thickness that changes along the length. Test it in the hand, moving, before any detail. Tag the material, so each contact has its own sound and sparks.

## Starting budgets

Adjust to the machine, and write the result in the metrics file.

| | Triangles | Textures |
| :--- | ---: | :--- |
| Hero, with clothes and hair | 50,000 to 100,000 | 2 or 3 sets of 2K |
| Ordinary enemy or person | 15,000 to 40,000 | one 2K |
| Crowd | 5,000 to 15,000 | shared |
| Weapon | 4,000 to 10,000 | one 2K |

A 2K face with a small repeating pore texture is sharper up close than a 4K face, and lighter.

## Character makers

This toolkit has its own free one: `character-creator`. Tools such as MetaHuman, MPFB, Character Creator or Daz save months too. Check memory needs on the real machine, the licence for a sold game, and that the result fits the skeleton your animations use.
