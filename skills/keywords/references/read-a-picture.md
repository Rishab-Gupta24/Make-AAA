# Read any picture: what happens in each pixel, what is missing, which word brings it

For the director before any order to a helper, and for the tester before any judgement. It holds for a kitchen, a spaceship or a forest floor, because it asks for **causes,** not for scenes you have seen before.

## How do you know what is real?

Not by feeling, and not because it is beautiful, sharp or full of detail. A picture is realistic when all five hold. For each one **point at the place that proves it.**

| | Question | Proof | It fails when |
| :--- | :--- | :--- | :--- |
| 1 | **Has every pixel a cause?** | You can say for each area: this material, this shape, this light, this air, this camera | An area is only "blue" or "grey" |
| 2 | **Do the causes agree?** | One sun for all shadows, one scale for all things, one weather, one hour, one camera | Shadows left, highlight left too. Golden sky, white light. Wet street, dry car |
| 3 | **Does each thing answer the others?** | It throws a shadow, dims the corner, gives colour, is mirrored, presses into the ground | It could be cut out and nobody would notice at the place where it stood |
| 4 | **Has the irregular a reason?** | Worn where hands go, wet where water runs, dust where nobody wipes. No two are alike | All new, all even, or dirt by dice |
| 5 | **Can a stranger pick it out from photos?** | Blind test, `make-aaa:realism` | He finds it, with a reason |

1 to 4 you can check alone. 5 needs somebody fresh, and the owner's own eye has the last word. **One "no" makes it not real yet,** however good the rest is. And the "no" tells you what to do next.

## 1. Imagine first

Before you study ours, describe **the photo of the same place:** same weather, hour and camera. Eight short lines from near to far: ground at the feet, main thing, what it touches, what it mirrors, middle, far, light and sky, what moves. Whoever looks first sees only what is there. What is missing is seen only by somebody who knows what should be there.

## 2. Look at the pixels

```
python "${CLAUDE_SKILL_DIR}/scripts/pixels.py" shot.png --out captures/px     areas with numbers, map.jpg, zoom.jpg
python "${CLAUDE_SKILL_DIR}/scripts/pixels.py" shot.png --at .4,.6            one place, and whether the edge beside it is shadow or material
```

Look at the picture, then at `map.jpg` and `zoom.jpg`. Every pixel is the product of five things. Write one line for each area:

> **pixel = material x shape x light x air x camera**

| Factor | What it does to the pixels | Take it away in your head |
| :--- | :--- | :--- |
| **Material** | Its own colour, how sharp the highlight is, whether light goes in or through | Same grey for everything: would I still know wood from metal by the shine? |
| **Shape** | Light and dark change with the direction of the surface, large and small | One flat tone over a round thing: shape doesn't reach the light |
| **Light** | Bright side, dark side, edge of the shadow, colour from the lamp and from the neighbours | Where is the lamp? Follow three shadows back. They must meet |
| **Air, water, glass between** | With distance lighter or darker, softer, one common colour | Is far as crisp as near? |
| **Camera** | Range from black to white, glow, blur, grain, over **everything** alike | One thing is sharp and clean in a soft, grainy picture: it was put in |

**Then these six checks, for every picture, also when it looks fine at first.** Quiet faults hide behind a nice mood. Answer each with a place, not with "ok":

1. **Touch:** the last centimetre below three things. Dark?
2. **Thrown shadow:** follow it from the thing to the light. There, and in the right direction?
3. **Side light:** the surface right beside a lamp or in low sun. Does each joint, crack and board have a dark and a bright edge? If not, it is a printed picture
4. **Far:** the darkest spot of the farthest thing beside the darkest spot near. In open air, from about 100 m on, black must have become grey or blue. Black windows in a house far away mean: no air
5. **Shine:** two different materials side by side. Do they answer the lamp differently?
6. **Again:** the same stain, crack, tuft or barrel a second time?

## 3. The same pixels, different causes

Most wrong repairs start here. Never name a word before you have ruled out the neighbour.

| I see | Could be | How to tell |
| :--- | :--- | :--- |
| **A dark patch** | Shadow | Same colour, only darker. Structure goes on inside. Edge ignores the pattern of the material |
| | Dark material, dirt, damp | Another colour or another shine. Edge follows the thing or the way water runs |
| | A corner light can't reach | Soft, no edge, darkest in the crack |
| | Burnt to black | No structure at all, numbers under 6 |
| **A bright patch** | Highlight | Moves with the camera, has the colour of the lamp. On metal the colour of the metal |
| | Light from a window or lamp | Has the shape of the opening, lies over several things |
| | Light coming through | Stronger in colour than the front, thin places brightest |
| | Burnt to white | Flat, edge eaten away |
| **One flat tone** | Not made yet | Things around it have grain, this has none |
| | Truly smooth: glass, still water, clear sky, fresh paint | Then it **must** mirror or run from light to dark |
| | No light with a direction | Everything in the picture is flat, not one thing |
| | Wiped away by blur, fog or a filter | Edges are soft too |
| **Right shape, empty surface** (smooth white stone, brown board) | No material yet | Outline and size are right. Then it needs a word for **surface**: Material layers, Shaped noise, Detail normal. Not one for shape |
| **Wrong shape,** good surface | Lumps, balls, boxes | Only then a word for **shape**: Rock from volumes, High detail models, Buildings from rules |
| **Everything shines like foil** | Same shine for all materials | Stone, cloth and rubber have the same highlight |
| | Really wet | Then it is darker as well, and water stands in the low places |
| | Bumps too strong | Glitter in tiny points everywhere |
| **Looks like plastic** | One shine, no variation | Highlight runs on without a break |
| | Edges without rounding | No thin bright line on any edge |
| | Bumps missing, or no light inside skin, wax, leaf | Look at a place where light meets shadow |
| **Sharp texture, still flat** | No relief: nothing throws a shadow at joints, boards, cracks | Lamp from the side, joint has no dark edge. Outline at the corner is a ruler line |
| | Light from straight in front, or from everywhere | Other things have no shadow side either |
| | Only bumps, no shape | Bricks look round, yet no shadow falls into the joint |
| **Looks small, like a model** | Pattern too large, bevels too large | Compare brick, plank, grain with a hand |
| | Everything sharp or far too much blur | Camera, not things |
| | No air | Far contrast equals near contrast |
| **Floats** | No dark line at the touch | Look only at the last centimetre |
| | No thrown shadow | Look where the lamp says it should lie |
| | Ground doesn't answer | Clean line, no dust, no dent, no ring in water |
| **Cut out, doesn't belong** | Light from another side or of another colour | Compare its bright side with the neighbour's |
| | Sharper, cleaner, more colourful than the rest | Zoom: compare the grain |
| **Dead metal** | Nothing around it to mirror | Mirror picture is one colour |
| | Not set as metal | Highlight white, own colour dull |
| **Shaded side is black or grey** | No bounced light | Colour of the floor doesn't show on the underside |
| | No sky light | Outside: shade should be bluish |

## 4. Choose the loudest fault

1. **The odd one out wins.** All others are finished and one thing is raw or wrong: that one. The eye goes to the difference, not to the average.
2. **All equally raw?** Take the first step missing in [depth-and-order.md](depth-and-order.md): shape, colour, noise, bumps with shine, contact, light with shadow, light through things, mirror, air, weather, finish.
3. **There, but wrong,** is another word than **not there.** "Shadow too hard" is Soft shadows. "No shadow" is not.
4. **The wish names something you can't find?** Storm without rain, speed without blur. That comes as soon as nothing is raw any more.
5. **Nothing stands out?** Go through the six checks again with `pixels.py`. Still nothing? Say so. An invented fault costs as much as a real one. Then only the blind test helps.
6. **Three at most, in order.** The first is the order to the helper. After it the picture is another one: look again.

Translate the cause into a word: `keywords.py find "<fault in plain words>"`, then `show "<word>"` and read **NOT the answer when** first.

| Cause | Words to look at |
| :--- | :--- |
| Thing isn't made yet | The word for that thing: Falling water, Clouds and sky, Lightning, Lit smoke, Smoke and fire from pictures, Water, Rock from volumes, Buildings from rules, High detail models, Grass and undergrowth |
| Material | True albedo, Metal or not, Roughness breakup noise, Shaped noise, Material layers, Cavity dirt, Car paint, Real glass, Wetness, Subsurface scattering |
| Pattern | Macro variation noise, Texture bombing, World aligned texture, Texel density, Grain direction, True scale |
| Shape, small | **Real relief** (walls, wood), Detail normal, Displacement, Parallax, Bevelled edges, Weighted normals, Nothing straight |
| Touch | Ambient occlusion, Contact shadows, Ground that meets things, Water that answers, Floating right |
| Light | Motivated light, Soft shadows, Shadows near and far, Global illumination, Sky light, Glow that lights, Colour temperature |
| Through | Leaf light, Light through cloth, Water that swallows light, Caustics |
| Mirror | True reflections, Puddles |
| Air | Aerial perspective, Volumetric fog, God rays, Rain |
| Camera | Filmic tone, Restrained bloom, Fixed exposure, Local exposure, Depth of field, Motion blur, Steady edges |
| Force, movement | Wind, Cloth simulation, Whitecaps, Dust with a cause, Marks where it hits |

## 5. Say why. "Looks bad" isn't a finding, "looks fine" isn't either

Every judgement has four parts. One missing, and it goes back:

> **Where** (thing, place in the picture) + **what the pixels show** (a number or something one can point at) + **why that can't be in the real world** + **what a photo would show there**

| Useless | Good |
| :--- | :--- |
| "The wall looks fake" | "Wall right of the door: the lamp hangs 40 cm beside it, but no joint has a dark side. A lamp from the side must throw a shadow at every edge. In a photo each brick has one bright and one dark edge. Real relief" |
| "Not good enough yet" | "Post left: outline is a ruler line over 2 m, grain runs on without a crack. Wood dries and splits, so a real post has at least one long crack and an uneven edge. Real relief" |
| "Lighting could be better" | "Under the crate: light 118, one metre beside it 120. A thing that stands on the ground takes light away from it. A photo is nearly black in the last centimetre. Contact shadows" |
| "Looks good" | "Looked at contact, shadow side, joints, far. All four have a cause. Weakest: the far wall repeats every 2 m, seen only when one looks for it" |

**Good, but not good enough** has a reason too: name the one thing that a photo has and this hasn't. If you can't name it, ask for the photo and lay them side by side.

## 6. Write it down like this

| Place | Pixels show | Cause, and what I ruled out | A photo would show | Word | Sure? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Below the wheels | Same sand and light 129 as one metre beside | Light: no thrown shadow. Not the contact, that is dark | A long shadow away from the sun | Soft shadows | 90% |

Then one order: **word, where, start value, proof.** After it: same camera, `depth.py`, and a photo beside it. Did the fault you named go away? If not, the cause was wrong, not the strength. Don't turn it up.

## What this has shown

Tried blind on 28 rendered pictures of four places (kitchen, storage yard, cellar, meadow), 24 with one hidden fault, 4 without, judged by helpers on `sonnet`:

- Fresh judges without this guide named a right word first for 20 of 24, with it for 19 of 24 (8 of 12 before the six checks were added, 11 of 12 after, on other pictures). **So it doesn't prove a better eye.** Loud faults are seen by anyone who looks fresh.
- No false alarm on the four clean pictures, with or without it.
- What it does change: quiet faults such as missing thrown shadows in a dim cellar were found only with the checks, and only by one of two judges. And each finding comes with a cause a maker can act on.
- Hardest of all: bumps missing on a dirty wall. Two judges, neither noticed. Put a lamp close beside the wall for one test picture, then it shows.
