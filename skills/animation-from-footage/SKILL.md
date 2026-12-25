---
name: animation-from-footage
description: Creates believable animation by studying real footage frame by frame, measuring it, then building and checking poses, including weight, armour, tiredness and ground. Use before animating any action such as a sword swing, punch, kick, throw, climb, fall or run, or when an animation looks stiff, floaty or wrong.
---

# Animate from real footage

Never animate an action from memory. Find it, measure it, build it, compare it.

**Footage is for study only.** No frame of it goes into the game or a public repository. Credit the people who filmed it in your notes. Download only what the person allows.

## Steps

1. **Find three or more videos:** from the side, a steady camera, a sharp picture, different people. Add the hard case: armour, a load, a slope, someone tired.
2. **Find the fast moments:** `python "${CLAUDE_SKILL_DIR}/scripts/fast_moments.py" video.mp4`
3. **Make strips,** one picture per frame with its number: `python "${CLAUDE_SKILL_DIR}/scripts/strip.py" video.mp4 --start 12.4 --out cut.jpg --cols 8 --rows 4`. Look at every picture.
4. **Measure and write down:**
   - when each foot leaves and lands, compared with the contact
   - when the hands start, contact, stop
   - which part moves first, and how far hips and chest turn
   - where hands and hips end, and how long the body stays still
   - time between two actions in a row
5. **Say the order in one sentence** before touching a key. For a diagonal sword cut it is: the foot steps while the sword is behind the head, the foot lands, the hands go forward and the blade trails, the blade whips over, the arms come down, then nothing moves.
6. **Key the few poses** that carry the action. Solve the rest: hands on the grip, feet on the ground, joints inside human limits.
7. **Check with numbers:** joint angles, feet that slide, hands that leave the grip, speed of the tip, order of landing and contact, against step 4.
8. **Look at it** from the side and front as a strip, next to the footage strip.
9. **Let the person play it.** They decide.

Most common faults: the foot lands after the hit, the whole body moves at once, the blade is faster than any person can move it, the body never comes to rest, a thrust comes out sideways instead of the way it went in.

## Weight and situations

Think through what changes the movement: load, tiredness, wet or soft ground, heavier tool, high or low target, a miss, a block, one hand, a slope.

A simple way that works: take the mass of each body part from published tables, add the load where it sits, compute the force the light motion needs, and stretch time until the loaded body needs no more force than before. Turning force grows with the square of speed, so time grows with the square root of the load.

Then change the pose too, because a loaded body moves **differently**, not only slower: hands lower, stance wider, trunk late and swinging past. Let trunk and hips follow the light motion like a mass on a damped spring.

**Work all this out beforehand** and store clips and multipliers. In play it costs almost nothing.

## Moving between moves

Players see the joins more than the clips.

- **Start, stop, turn, pivot** are movements of their own. Without them the walk begins like a slide. Weight goes over the foot before the first step.
- **Blend with memory:** keep the speed of each limb and let the difference fade out in 0.15 to 0.25 s (inertial blending). Don't cross-fade a walk into a stop with other feet in front.
- Walk, jog and run change length and rhythm of the step with speed. The clip follows the real speed of the body.
- The body turns a little late: eyes, head, chest, hips. Lean into curves and against braking.
- **Feet on the ground (foot IK):** one look down per foot, move the foot, tilt it with the slope, and **lower the hips** to the lower foot. Off while the foot is in the air, eased in when it lands. Hold a planted foot until the body has really left.
- **Cloth and loose things:** coat, sleeves, belt ends, hair, sheath. Real cloth simulation for the hero's large pieces, small spring bones for the rest. Give it wind, weight at the hem, and capsules for legs. Look at run, sudden stop, crouch and roll. Pieces that never move make a good body look like a doll.
- Still is not frozen: breath, a shift of weight every 4 to 8 s, eyes.

Test strip: start, run, sharp turn, stop, stairs, slope. Take a picture every 0.05 s and look at each. `feet.py` in `playtest` measures sliding.

## Falling, lying, touching, walls

**Read `${CLAUDE_SKILL_DIR}/references/bodies.md` before a fall, a death, two people who touch, or a fight in a narrow place.** It has the order of a fall, contacts, solid walls and how feelings sit in the body. `bodies.py` in `make-aaa:playtest` measures it: hanging, sinking, tipping, snapping, missing hands, arms in walls. A body that floats is a fault, however good the skin looks.

## Keep speed adjustable

Store the times as data, separate from the clip. Offer live control in the test room, 50 to 150%, with the value on screen.

## No footage exists

For dragons, robots or magic, study the nearest real thing for each part (a bird's landing, a crane's stop, a cat's turn) and write down which one you used.

The scripts need Python, `ffmpeg`, `numpy` and `Pillow`.
