---
name: character-creator
description: Makes realistic people for games with our own free character creator (body, face, sculpting, wrinkles, scars, skin, expressions) and exports a rigged GLB with textures. Runs in a browser for people and from the command line for Claude. Use when a game needs a human character, a face, a sculpted or older or scarred look, a MetaHuman alternative, or variations of people for a crowd.
---

# Character creator

A person is **one small JSON file,** the recipe. Everything else is made from it: body, wrinkles, scars, skin, model. Free for any game, also sold ones: the body, shapes, skeleton and skins are CC0 from MakeHuman.

```
python "${CLAUDE_SKILL_DIR}/scripts/creator.py" open <recipe.json>             the person shapes it in the browser, saved into the file
python "${CLAUDE_SKILL_DIR}/scripts/creator.py" make <recipe.json> <folder>    pictures and a GLB, without clicking
```

Useful: `--shots three,front:angry,close:calm:side,body,back,torso,arm,hand,legs`, `--level 0|1|2|-1`, `--texture 2048`, `--textures`. Needs Python 3 and Chrome, Edge or Chromium. People without Python open `studio/index.html` by double-click.

## Work like this

1. **`imagine` first.** The life comes before the face. Its sheet goes into `why` and `life`.
2. Write the recipe. Family, age, build. Then `life`. Only then `shape`, for what makes this face theirs: three or four strong features, not twenty.
3. Make pictures: `three,front,side` and `close:calm:side`. **Look at them.** Grey clay with side light shows the shape without make-up.
4. Correct, two or three rounds. Compare with a reference photo at the same angle, never copy a real person.
5. Try `angry` and `smile`: wrinkles must deepen where they should.
6. For fine sculpting, let the person use `open`.
7. Export. Level 0 with 2048 textures for ordinary people, level 1 for heroes.

## Built like a body

Four layers, in the order of life: **bone** gives marks that never move, **muscle** gives volume, **fat** softens and sinks with age, **skin** folds, reddens and shows veins. About 150 named forms sit on the skeleton, so every person has the same anatomy at a different strength. `studio/anatomy.js` holds them, one line each.

- `muscle`, `weight`, `years` and `gender` decide how much of each layer shows. Lean shows ribs and tendons, heavy hides them under fat, old lets fat pads slide.
- Push a layer: `"anatomy": { "bone": 1.2, "muscle": 0.8, "tendon": 1, "fat": 1, "plane": 1.2, "age": 1, "vein": 1.3, "uneven": 0.5 }`. 1 is natural.
- Push one form: `"anatomy": { "forms": { "collarbone": 1.6, "neck strap": 1.3 } }`. All names: `node "${CLAUDE_SKILL_DIR}/scripts/names.js" --forms`.
- Left and right always differ a little. `seed` changes how.
- **Check in clay:** `body:calm:side:clay,back:calm:side:clay,torso:calm:side:clay,legs:calm:side:clay,hand`. Collarbones, kneecaps, knuckles and ankles must be readable, but nobody ordinary looks like an anatomy chart.

## The recipe

```json
{ "name": "Tomas", "why": "I mended nets for forty years and buried two sons.",
  "body": { "gender": 1, "years": 61, "height": 0.1, "muscle": 0.55, "weight": 0.45, "race": { "asian": 0, "african": 0, "caucasian": 1 } },
  "life": { "worry": 0.6, "grief": 0.7, "weather": 0.8, "tired": 0.4 },
  "shape": { "nose/nose-hump": 0.6, "eyes/eye-scale@l": -0.2 },
  "skin": { "tone": 0.3, "stubble": 0.45, "browColour": "#4b453f", "hairColour": "#6b6660" },
  "eyes": { "colour": "#5d7480", "red": 0.3 },
  "marks": [ { "type": "scar", "kind": "deep", "width": 1.8, "depth": 0.5, "age": 0.7, "why": "a snapped rope, never stitched",
               "path": [[1.1, 0.52], [1.3, 0.2], [1.55, -0.35]] } ] }
```

| Part | Values |
| :--- | :--- |
| `body` | `gender` 0 woman to 1 man, `years` 12 to 90, `height` −1 to 1, the others 0 to 1 |
| `life` | 0 to 1: `worry anger laughter grief contempt tired hunger weather`. They set wrinkles, bags, hollow cheeks, resting face |
| `lines` | Only to overrule life: `forehead frown crow under fold mouth lips cheek neck sneer` |
| `shape` | −1 to 1. Names: `node "${CLAUDE_SKILL_DIR}/scripts/names.js" nose`. `@l` or `@r` changes one side |
| `skin` | `tone` light to dark, `warmth`, `red`, `spots`, `pores`, `oil`, `stubble`, `brow`, `photo` (`auto young_man man old_man young_woman`) |
| `marks` | `scar` (`cut deep torn stitched fresh burn`), `wrinkle`, `patch` (`bruise burn mole dirt blood red pock`). Millimetres. `age` 0 new to 1 old |
| Places | `[a, b]` seen from the front: a = 1 is the middle of their left eye, −1 the right. b = 0 the line of the eyes, −1 where the lips meet, 0.3 the brows, 1 the hairline. Or a name: `"left cheek"`, `chin`, `"right brow"` |
| Body marks | Add `on` and `side`: `{ "type": "scar", "kind": "deep", "on": "forearm", "side": "left", "width": 3, "path": [[0.2, 110], [0.7, 118]] }`. On `upperarm forearm thigh shin neck` a place is [0 upper joint to 1 lower joint, angle: 0 front or palm, 90 outside or thumb, 180 back]. On `front back` it is [x, y] in decimetres, hips 0.5, shoulders 5 |
| `sculpt` | Written by the brush. Don't edit |

## What it can't do

**No hair, clothes, eyelashes, teeth or tongue.** Make hair and clothes in Blender or the engine. Muscles don't swell when they work. Child faces are weaker than adult ones. In the engine, give the skin a real skin material: the GLB brings only colour, roughness and normals, and moving wrinkles stay as they are at rest.

After changing the code: `node scripts/test.js`. Data is rebuilt with `scripts/pack.py`.

Humanoit by Avetis Zakharyan (MIT) showed how far a browser can go. No code or data of it is used here, because its people need Epic's terms.
