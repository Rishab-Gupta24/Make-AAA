# People

## Captured people
also: metahuman, face scan, digital human, photogrammetry person
wrong: face looks like a doll or clay; nobody believes the person; proportions are off; looks homemade
do: Begin with people made from scans of real ones and change them until they are yours. Building a lifelike face by script doesn't work
unreal: `UMetaHumanCharacter` in the editor. Needs the core data from the Epic launcher
start: One person finished, seen in the game's own light, before the next
proof: Close-up for five seconds beside a real portrait, shown to somebody who doesn't know
not: People seen only from far or behind. Simple ones are enough
cost: high

## Subsurface scattering
also: SSS, skin shader, light through skin, translucency, skin glow
wrong: skin looks like plastic, wax or clay; ears dark against the light; hard grey shadow edge on the face
do: Light goes into skin, spreads and comes out reddish. Shadow borders on the face get a soft warm edge, and ears glow against the light
unreal: `MSM_SubsurfaceProfile` with a `USubsurfaceProfile`: `MeanFreePathColor`, `MeanFreePathDistance`. On the light `bTransmission`
start: the engine's skin values. Red travels farthest
proof: `ShowFlag.SubsurfaceScattering 0` and 1. With it soft, but pores are still sharp
not: Skin too even in colour and shine. That comes from skin zones and pores
cost: medium

## Pores
also: skin detail, micro normal, skin noise, pore detail, noise
wrong: skin is smooth like porcelain; close-up looks blurry; face looks airbrushed
do: Fine bumps, different on nose, cheek, forehead, lips. Beside it a noise in the shine
unreal: Detail normal in the skin material plus roughness noise of 0.05 to 0.1
start: 8 to 15 repeats across the face, strength 0.3 to 0.5
proof: Light from the side at 60 cm: fine structure in the highlight on forehead and nose
not: Seen from over 3 m. There it only flickers
cost: low

## Double shine
also: dual lobe specular, oily skin, skin specular
wrong: skin either matte like chalk or oily like a doll; no life in the highlight
do: Two highlights over each other: a wide soft one and a small sharper one. Nose, forehead and lips shinier than cheeks
unreal: In the skin profile `Roughness0`, `Roughness1`, `LobeMix`
start: 0.75, 1.3 and 0.85, the engine's own values
proof: One lamp, face turns slowly: the highlight changes from cheek to nose
not: Sweat and rain. Those need their own wet layer
cost: free

## Skin zones
also: blood colour, skin tone variation, blush, redness, blotches
wrong: face has one colour; person looks dead or made up
do: Forehead a little yellower, cheeks, nose and ears redder, chin and beard area bluer. Spots, veins, shadows under the eyes
unreal: Colour texture times a soft mask. While angry or cold raise the red a little
start: shift of 3 to 8%, visible only side by side
proof: Colour strength doubled for a test: zones like in a photo
not: The light is coloured so strongly that nobody sees it
cost: free

## Living eyes
also: eye shader, cornea, tear line, eye wetness, catchlight, eye occlusion
wrong: eyes look dead, glassy or like stickers; white of the eye glows; stare
do: Clear dome over a deeper iris, white of the eye greyish with veins, a wet line at the lower lid, a soft shadow from the upper lid, a small lamp reflected in each
unreal: `MSM_Eye`, plus separate surfaces for wetness and lid shadow. Take a finished eye, don't build one
start: white of the eye about 180 of 255, lid covers the top of the iris
proof: Close-up without the reflection and with it: the second one is alive
not: The eyes don't look at anything. That is gaze
cost: low

## Gaze
also: eye movement, saccades, blinking, look at, eye contact
wrong: looks through people; never blinks or blinks like a clock; creepy face
do: Eyes jump first, head follows 0.1 to 0.2 seconds later, body last. Small jumps while listening. Blink on big jumps and when a thought ends
unreal: `FAnimNode_LookAt` or the face rig. Target points: one eye, other eye, mouth
start: 10 to 20 blinks a minute, uneven. A jump lasts 0.03 to 0.08 seconds
proof: Sound off: you know what the person is looking at and when they understood
not: Eyes themselves look wrong. See living eyes
cost: free

## Strand hair
also: groom, hair strands, flyaways, hairline, hair cards
wrong: hair is a helmet or a plate; hard line at the forehead; hair looks like straw or plastic
do: Single hairs, thin at the hairline, some that stick out, shine in bands. Far away flat strips
unreal: `UGroomComponent`, `UGroomBindingAsset`, `r.HairStrands.Strands=1` for close ones, `r.HairStrands.Cards=1` for the rest, `MSM_Hair`
start: strands only for one or two people in the shot
proof: Against the light at the forehead: single hairs, no edge
not: The colour is one tone. Mix darker roots and lighter ends first
cost: high

## Fine face hair
also: peach fuzz, vellus hair, stubble, eyebrows, lashes
wrong: outline of the face is cut with scissors; beard looks painted on; brows are stripes
do: Tiny pale hairs at cheek and jaw that light up from behind. Stubble as short real hairs, brows with single hairs
unreal: A short, thin `UGroomAsset`, close-ups only
start: 1 to 2 mm long, nearly invisible from the front
proof: Rim light: a thin soft border on the cheek
not: In play from 3 m
cost: medium

## Moving wrinkles
also: wrinkle map, expression lines, blendshape, corrective shape
wrong: forehead stays smooth when shouting; smile doesn't reach the eyes; face stretches like rubber
do: Folds appear with the muscle: forehead, between the brows, beside eyes and nose. Skin slides over bone
unreal: Morph shapes drive extra bump textures. `UMLDeformerComponent` for the body
start: 5 to 8 areas, coming with the face values
proof: Neutral, angry and shouting side by side: folds only where they belong
not: The face hardly moves. Then acting is missing
cost: medium

## Face acting
also: facial animation, performance capture, lip sync, micro expression
wrong: only the mouth moves; lips don't fit the words; face without a thought; robot acting
do: Record a real face. The expression comes before the word, stays after it, and left differs from right. Breath before a sentence
unreal: `UMetaHumanPerformance` from a phone video or from sound alone
start: Expression 0.2 to 0.4 seconds before the word
proof: Sound off: can somebody name the feeling?
not: The text is weak. No face can save that
cost: medium

## Asymmetry
also: uneven, imperfect, not mirrored
wrong: face is too perfect; mirrored; person looks like a mannequin; both arms move the same
do: One eye lower, nose slightly bent, parting to one side, weight on one leg, sleeve pushed up on one arm only
unreal: Shape the halves separately. Shift idle poses of the two arms against each other
start: 1 to 3 mm in the face, 5 to 10 degrees in the shoulders
proof: Mirror the picture: it should look strange
not: Overdone. Then it's a caricature
cost: free

## Cloth simulation
also: chaos cloth, moving clothes, fabric physics, sail, flag in the wind
wrong: jacket is painted on the body; coat doesn't move; clothes are stiff as cardboard
do: Loose large parts follow with delay: coat hem, sleeves, hood. Tight parts stay on the body. Real thickness and folds from flat patterns
unreal: `UChaosClothComponent`, `UChaosClothAsset`. Heavier cloth: more weight, less wind
start: only near people, only loose parts, others baked
proof: Sudden stop: cloth swings on, then rests within a second
not: Folds are missing while standing. That is modelling
cost: medium

## Layers of clothing
also: thickness, seams, stitching, hems, buttons, wear
wrong: clothes have no edge; collar goes into the neck; everything the same thickness; uniform like new
do: Hem with 2 to 5 mm thickness, seams as real raised lines, creases at elbow and knee, stretched pockets, dirt at cuffs and knees
unreal: Model edges, put the weave in a detail texture
start: three layers: skin or shirt, jacket, thing worn on top
proof: Close at the collar: air, shadow and edge between cloth and neck
not: The body beneath is wrong
cost: medium

## Traces on the body
also: sweat, blood, dirt, bruises, wet clothes, damage states
wrong: clean after a fight; blood looks like paint; rain leaves clothes dry
do: Signs grow with the story: dust on knees, sweat on forehead, burst knuckles. Blood dries darker and duller. Wet shoulders first
unreal: Masks in the material driven by values, `CustomPrimitiveData`
start: three stages: before, during, after
proof: Four pictures without text can be put in the right order
not: More blood for more effect. Less is stronger and more real
cost: low

## True proportions
also: anatomy, body shape, posture, head size
wrong: head too big, hands too small, arms too long; person looks like a toy; shoulders like a hanger
do: Measure against a real body. Neck leans forward, shoulders have width at the back, weight sinks into the feet
unreal: Reference person beside it in the scene
start: height 7 to 7.5 heads, hand as long as chin to hairline, fingertips at the middle of the thigh
proof: Black outline beside the outline of a real person
not: Clothes make the shape. Check without them
cost: free

## Living hands
also: hands, fingers, knuckles, nails, tendons
wrong: fingers like sausages; hands are stiff or flat; fist looks like a mitten
do: Nails, folds over joints, tendons that show when the hand spreads, redder knuckles. Each finger curls differently, little finger most
unreal: MetaHuman hands or a scan. Curl by finger in the animation, `UPoseAsset` for grips
start: resting: index finger straightest, little finger most bent
proof: Close picture of the grip: no gap, no cutting through, skin pressed flat
not: Hands are never nearer than 5 m
cost: medium

## Inside the mouth
also: teeth, tongue, gums, mouth shading, saliva
wrong: teeth glow white; open mouth is a black hole; speaking looks like a puppet
do: Teeth yellowish and wet, darker towards the back, tongue that moves with the sounds, lips that stick a moment before they open
unreal: Darken by depth in the mouth material, own occlusion mesh, `MSM_Subsurface` for gums and tongue
start: teeth colour 0.5 to 0.6, never white
proof: Say "la, th, oh" in a close shot with lamp from above
not: The mouth is always closed or far away
cost: medium

## Body acting
also: posture, emotional acting, body language, physical performance
wrong: only the face shows the feeling; stiff acting; everyone stands the same way although they are afraid
do: The feeling sits in weight, shoulders, hands and breath: fear leans back, anger forward, grief falls in, shock stands still. A second feeling hides below the first
unreal: Posture as a layer on top of each clip, breath with its own speed, `UControlRigComponent` in the scene
start: chest 5 to 15 degrees, shoulders 2 to 4 cm, an answer after 0.3 s, in shock after 1 to 2 s
proof: Face covered, sound off: three people name the same feeling
not: The scene doesn't need it. Somebody hiding a feeling moves less, not more
cost: free
