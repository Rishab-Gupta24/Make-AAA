# Bodies with weight: falling, lying, touching, solid walls

People forgive a plain wall sooner than a body that floats. Do this before more detail in skin and cloth.

**First measure, then look.** `python "${CLAUDE_SKILL_DIR}/../playtest/scripts/bodies.py" scene.csv --touch "Ann.hand_r=Ben.head@3.2-5.0" --box wall:0,0,0,20,300,250` reads the finished pose of everybody and names what hangs, sinks, tips over, snaps, twitches, misses or goes through. Being touched doesn't count as being carried: who is lifted, rides or hangs from a ledge has to be confirmed with `--carried "Ann=Ben@4-6"`, or the result stays INCOMPLETE. Everybody on one clock, or the tool refuses to compare. The format stands at the top of the file. Then watch at a quarter of the speed.

## What you see, and what it is

| In the picture | Cause | Not the cure |
| :--- | :--- | :--- |
| Body floats above the street | The **clip** ends before shoulder and head have come down. Or hips are set for another body size | Pushing the whole figure down: then the hips sink in |
| Light gap below the body, although it lies there | No short shadow at the contact, or a lamp shining through | Changing the animation |
| Falls like a board | All parts arrive at the same moment | Making it faster |
| Two people beside each other, not with each other | Two single clips started at the same time | Moving hands only |
| One stands inside the other | Places of the two don't fit their body sizes | Smaller collision shapes |
| Hands in the air near a person | No target for the hand | Turning the wrist |
| Stands like a doll, arms away from the body | Rest pose shines through, no weight on one leg | More breathing |

## A fall, in order

1. **The reason:** the push or the loss of strength arrives. The struck part goes first.
2. **Balance goes:** the weight leaves the feet. From here nobody can stop, and up to here an arm or a step still tries.
3. **The joints give in,** knees first. Or they don't, see below.
4. **First contact:** knee or hip, a hand at nearly the same time.
5. **It rolls on:** hip, side, shoulder. Each contact takes some of the speed away.
6. **Head last.** Then arms and head move on a little and come to rest.
7. **Settle:** chest and belly sink a last bit, cloth comes after. Then still.

**Not everybody drops to the knees.** In a filmed study of 42 people who fainted, about half went limp with bent knees, the others went over stiffly. Three deaths in a row on both knees look like a rule of the game. In falls that were filmed in a laboratory, hand and hips mostly touched the ground within 0.05 s of each other: people don't have time to put a hand down calmly.

| Number | Start with |
| :--- | :--- |
| From standing to the hip on the ground | 0.6 to 1.0 s when limp, longer when stiff. Under 0.45 s it is faster than gravity |
| From kneeling to the shoulder on the ground | 0.4 to 0.7 s |
| Hips when they land | About 3 m/s without braking, half of it if the legs still brake |
| Between first contact and head | 0.15 to 0.4 s |
| Until everything is still | 0.5 to 1.5 s more |

## Story moment or game?

- **Important death in a film: animated whole,** to the last hand. Physics may move cloth, hair and, weakly, the free arm. Physics decides differently each time, and the camera waits for one picture.
- **Many falls in a fight:** a clip up to the first contact, then physics takes over in 0.1 to 0.3 s and **keeps the speed of every limb.** Joint limits set, damping strong, frozen after coming to rest.
- **Alive and struck:** clip stays in charge, physics only from the struck part outward.

## Lying

- Shoulder, hip and one leg carry. The head lies down as well, unless a hand holds it. The arm below lies flat or is folded, never pressed through the floor.
- Turn the body so that it is stable: on the side it needs a bent knee or an arm in front, otherwise it rolls onto back or belly.
- Dead weight spreads: the body lies 1 to 2 cm flatter than a tense one, hands open, feet fall outward. Cloth hangs down to the ground.
- Check on the **finished person** with jacket and shoes, not only the bare skeleton. Another body size needs the hips corrected again.

## Two people

1. **One movement, two bodies.** Made together, on one timeline, from one common point on the ground. Never two clips that happen to fit.
2. **Write the contacts down:** who touches whom, with what, from when to when. Only this list is corrected with hand targets. Each line becomes one `--touch`.
3. **Places first, hands last.** Hands reach another 30 cm at most. More: move or turn a body, or take a step.
4. **Who gives way?** Every touch moves the other a little: a grabbed collar pulls the chest, a hand on the shoulder lowers it. No answer, no contact.
5. **Sizes:** tall and small, heavy and light need their own distance. Correct the smaller one.
6. **A blow:** the fist stops at the skin, the struck part moves in the **direction** of the blow within 0.05 s, the rest follows, weight falls on the other foot. A light push isn't answered like a hammer.
7. **Eyes:** they find the place before the hand goes there. While someone speaks, they rest on the face, not all the time.

**Holding somebody who lies there:** arrive too fast, the last step brakes, one knee, then the other, **beside** the body and not in it. One hand under the head, its weight pulls the arm down. The other on chest or shoulder. The head turns with the hand, as heavy as it is (about 5 kg). Back bends, head goes down to the face. Breath is uneven and pulls the shoulders.

## A thing in the hand

A bat, sword or cup that is only *near* the hand is as bad as a floating body. `bodies.py scene.csv --grip "Ann.palm_r=Bat.grip@0-3" --grip "Ann.palm_l=Bat.grip2@0-3"` finds it.

| Finding | Usual cause |
| :--- | :--- |
| DOESN'T HOLD | Attached to the wrist bone. Make a socket in the middle of the palm |
| SLIPS, TURNS IN THE HAND | The thing has its own animation. It follows **one** hand, the leading one. The other hand follows the thing with hand correction, after everything else |
| HELD ACROSS, UPSIDE DOWN | Socket turned wrong. The handle lies along the row of knuckles, slightly slanted |
| TWO HANDS IN ONE PLACE | One handle point used twice. Hands are 8 to 10 cm wide |
| NOT MEASURED | A point is missing. Without tip, side point and knuckles nobody knows whether it's upside down, so this isn't a pass |

To record, from the finished pose: palm sockets, `hand`, `index_01` and `pinky_01` of each side, and `grip`, `grip2`, `tip` and one point beside the line on the thing. In Unreal the bone `hand_r` is the **wrist,** 8 to 10 cm from the handle. Changing the hold (drawing, throwing, sliding hands on a pole) gets its own time after `@`. It can't see whether fingers close around the handle, or which way a blade's edge points: look at those from close by.

## Walls and floors that are solid

| What | How |
| :--- | :--- |
| Floors, walls | The ready-made collision profile `BlockAll` is all that is needed: solid for people, physics and looks. Physics movement off |
| Shape | Boxes for flat walls and floors, simple convex shapes for stones. **Where the wall has real relief, the box stands at the front of the bricks,** or shoulders sink in |
| Stairs | A smooth ramp for walking, the real steps for the feet |
| Body | One capsule for walking. Its mesh doesn't stop at walls by itself: animated arms go through every wall as long as nobody looks ahead |
| Body shapes for blows and physics | Head, neck, chest, hips, each limb, hands, feet. They must fill the jacket, not only the skeleton |

**Limbs near a wall:** a ball along the limb, a moment ahead of the movement.

| Situation | Answer |
| :--- | :--- |
| Runs into the wall | Stops or slides along, a hand comes up, no running on the spot |
| Punch, kick into the wall | Stops at the surface, short recoil, sound of the material, pain |
| Thrown against it | Back and shoulders first, the head after, air goes out, slides down |
| Stands or turns close to it | Elbows in, another stance. Weapon: a shorter swing |
| Falls beside it | Shoulder touches the wall and slides, a crooked end with the back against it |
| Fight in a corridor | Choose moves that fit the space before they begin |

Correcting a limb after it's already inside looks like glue. **Choose another movement early** and correct only the last few centimetres.

Floor and feet: `feet.md` in `make-aaa:keywords`. `MaxGroundPenetration` of `FAnimNode_FootPlacement` is 10 cm by default. Epic's note beside it advises to allow *some*, so that it stays soft. Start with 1 to 2 cm, not with zero, and look at stairs.

## The whole body feels it

| Feeling | Body | Breath, time |
| :--- | :--- | :--- |
| Anger | Forward, jaw and fists tight, chin low, few movements | Short, through the nose. Acts too early |
| Fear | Weight back, shoulders up, arms in front, eyes jump to ways out | Fast and flat. Starts and stops |
| Grief | Chest falls in, shoulders hang, hands don't know where to go | Catches, then a long one. Everything late |
| Shock | Still. Look goes through things | Held. Answers after 1 to 2 s |
| Pain | Hand to the place, the body closes around it, limps | Pressed, held on each step |
| Exhausted | Head forward, guard low, hands on knees, wide feet | Deep, whole back moves. Recovers later each time |

One feeling hides another. A boy who wants to look angry and is afraid keeps the chin low, but his weight stays on the back foot.

**Three parts in every action:** getting ready, doing, coming back. The third one is missing most often.

## In Unreal

- Scenes: Sequencer with both people on one common point. In play: `UContextualAnimSceneAsset` (experimental) or `UMotionWarpingComponent` to bring both to their marks.
- Hands and feet on targets: IK Rig with `UIKRigFBIKSolver`, or a Control Rig in the scene. Check it at the finished person.
- Physics on top of a clip: `UPhysicalAnimationComponent`, `UPhysicsControlComponent`.
- Blends: 0.15 to 0.25 s, and 0.05 to 0.1 for blows. If the two poses are far apart, a longer blend only makes it swim. A step in between is missing.

## Look at it, a quarter of the speed

Flat ground, slope, stairs, wall, corner, narrow corridor, beside another person. At 30 and at 120 pictures a second.

- [ ] `bodies.py` finds nothing, or you can say why it is meant like that
- [ ] Stop any picture: you can say what carries the weight
- [ ] A dark line of shadow where skin, cloth or shoe touch the ground
- [ ] Each contact is answered by the other person
- [ ] Knees and elbows bend one way only, nothing snaps
- [ ] Breath fits what just happened, eyes go first
- [ ] Sound of the fall on the picture of the contact, not at its beginning

Sources: Lempert and others 1994 (fainting on film), Hsiao and Robinovitch (hand and hips in falls), Sandler and Robinovitch 2001 (speed of the hips). Times without a source are our own starting values, checked against gravity.
