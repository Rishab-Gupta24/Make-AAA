---
name: keywords
description: Library of 174 build words (global illumination, noise, subsurface scattering, foot locking, hit stop and more), found by what looks wrong, each with how to build it, start values, proof, cost and when it is not the answer. Use when something doesn't look, move or sound realistic enough, when a texture or light doesn't give the right result, when a wish is vague ("make it look better"), or when a technique is named.
---

# From "it doesn't look real" to the word that fixes it

The person says what bothers them in their own words. **You** translate it. Nobody has to know what subsurface scattering is.

```
python "${CLAUDE_SKILL_DIR}/scripts/keywords.py" find "the skin looks like plastic"
```

gives the three best entries: what looks wrong, **when it is not the answer,** how to build it, settings for Unreal, start values, how to prove it, what it costs. `list` shows all names, `show noise` one of them, `--in light,texture` searches only there. The parts: light, texture, people, movement, impact, place, picture, sound, speed. No Python? Search the files in `library`.

**Noise, layered textures, bounced light or god rays?** Read `${CLAUDE_SKILL_DIR}/references/noise-texture-light.md`: the full recipes, with the reason why they usually fail. `${CLAUDE_SKILL_DIR}/scripts/noise.py` makes seamless noise for stains, cracks, streaks and grain yourself.

**A picture in front of you that isn't good enough yet?** Read `${CLAUDE_SKILL_DIR}/references/read-a-picture.md` first: imagine the photo, walk through the picture, find the loudest fault, choose the word.

**Flat picture, no depth, or several words at once?** `${CLAUDE_SKILL_DIR}/references/depth-and-order.md`: which word gives which sign of depth, the order, pairs that only work together, short lists for each kind of scene. `${CLAUDE_SKILL_DIR}/scripts/depth.py` measures near and far after each step.

**Grass that moves in waves?** `${CLAUDE_SKILL_DIR}/references/grass.md`. **Thousands of trees, or slow although little is to be seen?** `${CLAUDE_SKILL_DIR}/references/far-things.md`. **Feet that float or sink on slopes and steps?** `${CLAUDE_SKILL_DIR}/references/feet.md`.

**A whole place, before anyone builds it?** `python "${CLAUDE_SKILL_DIR}/scripts/environment.py" sheet street night rain --out docs/env/NAME.md` gives one control sheet with every factor for it. `list` shows the places and conditions, `state docs/env` what is still open.

## The way

1. **Name the fault with its place,** not the feeling: "his cheek has one even shine", not "looks fake". Can't? First the test in `make-aaa:realism`.
2. **Find,** and read "NOT the answer when" before anything else. Half of all wasted work is a good technique for another problem.
3. **Is something simpler wrong?** Check in this order and stop at the first: size and shape, material colour, light, brightness of the camera, finish. A wrong shape isn't cured by light, and wrong light isn't cured by colour grading.
4. **At most three words for one round.** One is better.
5. **Same camera, before and after.** Also switch it off again once: if nobody misses it, it goes out.
6. **Measure** the frame if the cost is medium or high.
7. Write it down in `docs/KEYWORDS.md`, or the same thing is tried again next week:

| Date | Fault and place | Word | Value, where | Before, after | Kept? |
| :--- | :--- | :--- | :--- | :--- | :--- |

**Two rounds without a clear gain: the thing itself is the limit.** Noise doesn't save a bad texture, and no light saves a doll's face. Replace it with a scan, a capture or a photo of the real thing (`make-aaa:assets`), or show less of it.

## A vague wish at the start

"Dark street, sad, realistic": the director picks eight to fifteen words for the first piece, not fifty, and gives each a value and a place. Always look at these seven, because they are missing most often: *Motivated light, Fixed exposure, Global illumination, Contact shadows, Roughness breakup noise, Set dressing, Bed of the place.* With people in it also: *Captured people, Strand hair, Living eyes, Foot locking.*

A brief to the developer then says: **word, where, start value, proof.** Example: "Contact shadows, street lamps in the yard, length 0.03, proof: camera at ankle height, no light under the shoes."

**A word in a plan is nothing.** It counts when it is switched on, seen in the running game and proven.

## Other engines, other versions

What and why are the same everywhere. The settings are for Unreal and were all found in the source of 5.8. For another version: `keywords.py engine <folder of Unreal>` lists what is called differently there. Start values come from experience, not from a law. Trust your picture beside the photo more.
