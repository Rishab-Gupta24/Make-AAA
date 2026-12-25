# Movement

## Motion capture
also: mocap, captured animation, real movement data
wrong: movement looks like a robot, puppet or floating; every step the same; no weight
do: Start from recorded people. If you make it yourself, copy real footage picture by picture first
unreal: Epic's Game Animation Sample for walking and climbing. Bring onto your person with `UIKRetargeter`
start: walking, starts, stops, turns, hits, falls before anything rare
proof: Beside the real clip as black outlines, at the same speed
not: Clips are good but change badly. See inertialization and motion matching
cost: low

## Motion matching
also: pose search, locomotion database
wrong: walking feels like switching between clips; turns on the spot are stiff; starts and stops snap
do: Choose the best fitting moment from many recorded clips, many times a second, by pose and way ahead
unreal: `UPoseSearchDatabase`, `UPoseSearchSchema`, `FAnimNode_MotionMatching`
start: a full set of starts, stops and turns. With gaps in the set it slides
proof: Run a figure eight, stop, turn: no visible change of clip
not: Less than about 100 clips. Then a clean hand-built change is better
cost: medium

## Inertialization
also: smooth transition, dead blending, animation blend
wrong: body snaps from one movement to the next; arm jumps; double image while fading
do: Switch at once and let the old speed fade out, instead of showing two clips on top of each other
unreal: `FAnimNode_Inertialization`, `FAnimNode_DeadBlending`
start: 0.15 to 0.25 seconds, 0.05 to 0.1 for blows and hits
proof: Follow the hand as a line: no corner at the change
not: The two poses are far apart. A step in between is missing
cost: free

## Foot locking
also: foot IK, foot sliding, planted feet, foot placement
wrong: feet slide like on ice; feet float over steps or sink in; knees jitter on slopes
do: Match playing speed to walking speed first. Then hold the foot that carries weight, and put it on the ground under it: ray down, foot up by the difference, tilt, hips down to the lower foot. In order, with limits: `feet.md` in references
unreal: `FAnimNode_FootPlacement`, `FAnimNode_StrideWarping`, `FAnimNode_OrientationWarping`
start: speed may differ 10 to 15%, the rest is made with stride length
proof: `feet.py`: less than 5% slide. Camera at ankle height
not: As a patch for a speed that is quite wrong. The legs twist
cost: low

## Weight shift
also: hips, centre of mass, balance, heaviness
wrong: person has no weight; floats; blow comes only from the arm; stands like a pole
do: Hips go over the carrying foot before the other one lifts. Force starts in the foot, then hips, chest, shoulder, hand
unreal: In the clip itself. Small corrections with `UControlRigComponent`
start: hips 3 to 6 cm to the side when walking, 2 to 4 cm down when landing a step
proof: Stop any picture: could a real person stand like that?
not: Clothes and camera give no answer to it. Add those afterwards
cost: free

## Anticipation and follow through
also: windup, wind up, overshoot, recovery, animation principles
wrong: action begins from nothing and stops dead; hit has no force; movement at one even speed
do: A pull back, a fast middle, past the target, back to rest. Uneven in time
unreal: Speed curve on the clip, `UAnimMontage` sections
start: player blow 0.1 to 0.2 seconds before, 0.05 to 0.1 fast part, 0.3 to 0.5 after
proof: As a line of single pictures: many at start and end, few in the middle
not: The answer to the button gets late. Shorten the start, lengthen the end
cost: free

## Overlap
also: secondary motion, drag, lag, follow
wrong: everything moves at the same moment; body turns like a block; bag, hair and coat are stuck
do: Head, chest, hips, arms, clothes start one after another and stop one after another
unreal: Shifted layers, `FAnimNode_RigidBody` for hanging things
start: 0.03 to 0.1 seconds between neighbouring parts
proof: Quick turn seen from above: eyes, head, chest, hips, feet
not: Fast self-defence. There it all goes at once
cost: low

## Breath and idle life
also: idle animation, breathing, additive, fidget
wrong: standing people are statues; everybody breathes in step; idle clip visibly repeats
do: Breath on top of every pose, faster after effort. Shifts of weight, small glances, a hand that finds something. A purpose for each
unreal: Extra layer that adds on top, start times shifted by chance
start: 12 to 16 breaths a minute at rest, 30 to 40 after a fight
proof: Watch a group for 30 seconds: no two alike, no repeat
not: While someone waits tensely to strike. Stillness is right
cost: free

## Contact that fits
also: motion warping, hand IK, grab, reach, alignment, inverse kinematics, IK, tentacle
wrong: hand goes through the handle or stops before it; fist misses the face; holding air
do: Bend the last part of the movement towards the real target. Fingers close around things
unreal: `UMotionWarpingComponent`, `FAnimNode_TwoBoneIK`, for pairs `UContextualAnimSceneAsset`
start: correct up to 30 cm and 20 degrees, otherwise take a step
proof: Close-up on the hand, stopped at the touch
not: Distance is quite wrong. Position the bodies first
cost: low

## Hit reaction
also: flinch, stagger, impact response, directional hit
wrong: enemy doesn't react; every hit looks the same; body takes the blow like a wall
do: The struck part goes first, in the direction of the blow, the rest follows. Three strengths, four directions
unreal: Short clip on top plus `UPhysicalAnimationComponent` from the hit bone
start: first picture of the reaction within 0.05 seconds
proof: Sound off, enemy alone in the picture: where was the hit, and how hard?
not: Reaction is there but not felt. See hit stop
cost: low

## Living fall
also: ragdoll, active ragdoll, physics death, falling body
wrong: dead body drops like a sack or twitches; falls through the floor; everyone dies the same way
do: Begin with a recorded fall, hand over to physics as it hits the ground, keep the speed. Hands reach, the head lands last. About half of all people go limp at the knees, the others tip over stiffly: use both. `bodies.md` in `make-aaa:animation-from-footage`
unreal: `UPhysicsAsset` with real joint limits, physics mixed in over 0.1 to 0.3 seconds
start: weight 75 kg, spread over the parts, strong damping in the joints
proof: Ten deaths: no elbow backwards, no twitching after two seconds
not: In an important story moment. Animate it whole
cost: low

## Wind
also: tree sway, moving leaves, flags, gust, waving grass, grass in the wind
wrong: trees and grass stand still; everything sways in step; dead world
do: Gusts travel across the place: one large noise moves over the land and everything reads it. Square its strength, then there is calm between the gusts. Trunk slow, branch faster, leaf trembles, tips later than the foot. Papers, cables, clothes and smoke take the same direction
unreal: `AWindDirectionalSource`, one wind value in a `UMaterialParameterCollection` for all
start: gust every 5 to 12 seconds, trunk 1 to 3 cm, leaf 5 to 10 cm
proof: Ten seconds from a fixed camera: you see the gust come
not: Indoors, except draught at an open door
cost: low

## Root motion
also: animation drives movement, capsule drives animation, sliding attacks
wrong: attack slides forward like on ice; character moves before the foot pushes; stop has no step
do: For single actions such as attacks, dodges, vaults and falls the clip decides the path. For walking the game decides and the clip follows
unreal: `bEnableRootMotion` in the clip, `UAnimMontage`. Aim it at a target: `UMotionWarpingComponent`
start: turn it towards the target by at most 30 degrees, stretch the way by at most 20%
proof: Mark one foot on the ground in the side view: it stays while it carries
not: The game needs instant control. Then short clips and foot locking
cost: free

## Out of step
also: crowd offset, desynchronise, animation variation, same time loop
wrong: guards breathe together; crowd moves like one; every enemy walks in step
do: Each starts at another moment, at slightly another speed, with another small habit
unreal: Start position by chance: `UAnimInstance` or `UAnimSequenceBase` play position, rate by person
start: start anywhere, speed plus and minus 6%, three or more idle clips
proof: Eight people in a row, ten seconds: no wave, no twin
not: Soldiers on parade
cost: free

## Resting weight
also: lying body, dead weight, floating body, settle, body on the ground
wrong: dead body floats above the street; torso hangs in the air; lying person looks weightless; head hovers over the ground
do: Shoulder, hip and a leg press on the ground, the head lies down last, then everything sinks a little. Correct the end of the clip, not the height of the whole figure. More: `bodies.md` in `make-aaa:animation-from-footage`
unreal: Hips and targets in the clip with `UControlRigComponent`, checked on the dressed person
start: no large part more than 2 cm above or below the ground, still after 0.5 to 1.5 s
proof: `bodies.py`: nothing lies on nothing, nothing would tip over
not: It does touch, but looks pasted on. Then the shadow at the contact is missing
cost: free

## Paired movement
also: paired animation, two person animation, synced takedown, contextual animation, grab, hug
wrong: two people fight beside each other; characters go through each other; hands miss the other person; grab has no answer
do: One movement for two bodies, made together from one common point. A list of touches with times, places first, hands last, and each touch moves the other one
unreal: Sequencer for scenes, `UContextualAnimSceneAsset` or `UMotionWarpingComponent` in play
start: both within 2 cm and 2 degrees of their marks before the first touch
proof: `bodies.py --touch`: under 2 cm of air, under 3 cm deep, for the whole time
not: A single blow on an enemy who moves freely. Hit reaction and contact that fits
cost: medium

## Limbs stop at walls
also: wall collision, arm through wall, penetration, limb collision, solid walls
wrong: arm goes through the wall; fist disappears in the brick; back sinks into the wall; walking on the spot against a wall
do: Look ahead with a ball along the limb and choose another movement in time. Correct only the last centimetres, a hit wall answers with recoil and sound
unreal: `SweepSingleByChannel`, walls with the profile `BlockAll`, then `UIKRigFBIKSolver`. The mesh of a person doesn't stop at walls by itself
start: look 0.15 s ahead, elbows in from 50 cm, shorter moves below an arm's length
proof: Corner and corridor of 1.2 m: every attack, stopped at the furthest point
not: The whole person walks through. Then the collision of the wall is missing
cost: low
