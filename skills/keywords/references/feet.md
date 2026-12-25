# Feet that stand on the ground

For slopes, stairs, stones. First the playing speed has to fit the walking speed ("Foot locking"), or you nail down a foot that ought to slide.

## The order, every frame, after the animation

1. **Ray** from about knee height above each foot straight down, to a little below the deepest step allowed. Better a small ball (radius 5 cm) than a line: a line falls into every gap.
2. **Difference** for each foot: height of the ground there minus height of the ground the animation believes in (where the character stands).
3. **Raise or lower the foot by this difference.** Don't simply *set* it to "ground plus ankle height": the foot that is swinging forward would stick to the ground too, and walking turns into shuffling. If you do set it, only with the weight of the foot that is standing.
4. **Hips** down by the lowest difference of both feet, never up by it. Otherwise the leg on the lower side is too short and that foot hangs in the air. On stairs up the higher leg bends.
5. **Bend the leg** to the new place (two bones: thigh, shin). The knee keeps the direction it had in the animation.
6. **Tilt the foot** to the slope of the ground: from straight up to the direction the ground faces, turned in front of the foot's own rotation. A standing foot fully, a swinging foot hardly.

## Limits, or it looks worse than before

| What | Start with |
| :--- | :--- |
| Hips down | At most 25 cm. The step height the character can climb is the upper limit |
| Foot tilt | At most 30 degrees. Steeper ground: the character should slide or climb |
| Softness | Hips over 0.1 to 0.2 s, feet faster. Straight on stairs it jerks at each edge |
| In the air | Off, and back within 0.1 s after landing |
| Attacks, falls, climbing | Off or weaker, with a curve in the animation |
| Far from the camera | Off beyond about 15 to 20 m. Each foot costs a ray |

Hands off moving things: on a lift or boat measure against the moving floor, not the world.

## In Unreal

`FAnimNode_FootPlacement` (plugin Animation Warping) does all of it. Its defaults in 5.8: ball of 5 cm, from 75 cm above to 100 cm below the bone, hips at most 50 cm, off in the air. It needs the hips, for each leg the real foot bone and a helper bone for the target, one common root for the helpers on the ground, and best a speed curve for each foot, so that it knows which one stands. `FAnimNode_LegIK` only bends the leg, the rest is yours.

## Right when

- [ ] Standing across a stair or slope: both soles touch, one knee is bent more, the body is a little lower
- [ ] Walking on flat ground: **no difference** to the animation. Compare with it switched off
- [ ] Walking up and down 20 degrees: the swinging foot lifts clear of the ground
- [ ] Hips move smoothly over stairs, camera at hip height
- [ ] `make-aaa:animation-from-footage`, `feet.py`: less than 5% slide
