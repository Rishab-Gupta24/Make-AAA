# Hits and effects

## Hit stop
also: hitstop, freeze frame, impact pause
wrong: hits feel light; weapon goes through people like air; no power
do: At the moment of the hit both stop for a tiny time, the rest of the world goes on. Longer for heavy blows
unreal: `CustomTimeDilation` of the two, not of the world
start: light 0.04 to 0.06, heavy 0.08 to 0.14 seconds
proof: `fight_report.py`, weight. And off and on with your own hands
not: Frame rate stutters. Then it feels like a fault
cost: free

## Camera kick
also: camera shake, screen shake, impact camera
wrong: hit doesn't reach the player; or camera shakes until you feel sick
do: One short push in the direction of the blow that dies out at once. Not random trembling
unreal: `UCameraShakeBase`, strength by distance, with a switch in the menu
start: 0.3 to 1 degree, over within 0.2 seconds
proof: Horizon is steady again before the next blow
not: The hit itself has no picture and no sound
cost: free

## Smoke and fire from pictures
also: flipbook, subUV, fluid simulation, realistic fire, flame
wrong: fire looks like orange balls; smoke is a grey ring; effects look cartoonish
do: Play recorded or simulated picture series with movement between them. Several layers: core, flames, smoke, sparks, hot air, light
unreal: `UNiagaraSystem` with `UMaterialExpressionParticleSubUV` and movement vectors. For one hero shot a volume: `USparseVolumeTexture`
start: 8 by 8 pictures, 3 to 5 large ones instead of 100 small ones
proof: Two seconds beside a real clip of the same size
not: Fire doesn't light anything. Add the light first, it does more
cost: medium

## Soft particles
also: depth fade, particle intersection
wrong: smoke or fog has hard lines on walls and floor; flat cards visible
do: Fade out where they meet something, and near the camera
unreal: `UMaterialExpressionDepthFade`
start: 30 to 100 cm
proof: Smoke at a wall: no line
not: It is one flat card in the middle of the room. More layers then
cost: low

## Lit smoke
also: particle lighting, smoke shading, volumetric lighting on particles, volumetric smoke, tyre smoke
wrong: smoke is the same grey everywhere; smoke glows in the dark; doesn't belong to the scene
do: Smoke takes light and shadow from the place: bright towards the lamp, dark behind, orange over fire
unreal: Particle material with volumetric lighting and bumps for roundness
start: brightness 0.3 to 0.6 of white, never white itself
proof: Switch the lamp off: smoke disappears in the dark
not: Very thin mist. Volumetric fog does that better
cost: medium

## Embers and sparks
also: glowing particles, spark, ember
wrong: sparks are dots or lines like fireworks; float evenly; metal hit without an answer
do: Fast and white at first, then slower, orange, dark. They fall, bounce, draw a line as long as their speed. Embers rise in swirls and flicker
unreal: `UNiagaraComponent` with stretched pieces, curl noise and collision with the ground
start: metal hit 8 to 20, 0.2 to 0.5 seconds. Embers 1 to 3 a second
proof: Slowed down: different lengths and speeds, all from the point of contact
not: Fist on body. There is dust, sweat, cloth. No sparks
cost: low

## Dust with a cause
also: impact dust, footstep dust, debris, dirt burst
wrong: wall is hit and nothing falls; car or body lands clean; explosion leaves no trace
do: Each material gives its own answer: concrete dust and crumbs, wood splinters, glass pieces, earth clods. A little stays on the ground
unreal: `UPhysicalMaterial` decides effect, sound and mark together
start: a quick burst 0.1 seconds, a slow cloud 1 to 3 seconds
proof: Same blow on four materials, four different pictures
not: Wet ground. There it splashes
cost: low

## Breaking things
also: destruction, chaos destruction, fracture, breakable, voronoi fracture, shatter
wrong: furniture survives everything; crate bursts into equal cubes; glass vanishes
do: Break where the blow lands: small pieces there, large ones farther away. Splinters along wood, stars in glass
unreal: `UGeometryCollection`, prepared pieces, recorded for large events
start: 10 to 40 pieces, the small ones disappear after 5 to 10 seconds
proof: Slowed down: the crack runs from the point of the hit
not: Things players could mistake for a way through
cost: medium

## Heat haze
also: heat distortion, refraction, shockwave
wrong: air over fire is still; explosion has no pressure
do: Weak, small bending of the picture above the flame, rising. For a shock one quick ring
unreal: Translucent card with bending, `r.Refraction.OffsetQuality`
start: so weak that you see it only at straight lines behind it
proof: Straight pole behind the fire trembles slightly
not: Across the whole screen, or for longer than 0.2 seconds as a shock
cost: medium

## Blood that behaves
also: blood splatter, gore, blood decal
wrong: blood sprays like a hose; bright red like paint; same stain each time
do: Little, dark, from the right place in the right direction, with drops that run on walls and soak into cloth. Later darker and duller
unreal: Few pieces, a decal where they land, a stain on the clothes
start: 3 to 6 different stains, dark red about 90 10 10 of 255
proof: Direction on the wall fits the blow
not: The moment is stronger without it. Often it is
cost: low

## Marks where it hits
also: bullet holes, impact decal, sparks by material, surface response, scratches
wrong: wall is untouched after shots; every surface gives the same puff; blade passes through a door without a trace
do: Ask what was hit: wood splinters, concrete dusts, metal sparks and rings, flesh neither. Mark, dust, sound and pieces belong together
unreal: `UPhysicalMaterial` with `EPhysicalSurface`, `UGameplayStatics::SpawnDecalAttached`
start: one mark, 3 to 8 pieces, dust under a second, marks stay for the whole fight
proof: Hit five materials with closed eyes and again without sound: you know which
not: Training weapons, bare hands on stone
cost: low

## Flash that lights
also: muzzle flash, explosion light, lightning, spark light
wrong: shot or blast has fire but the walls stay dark; explosion looks like a sticker
do: For a moment a real light stands there and reaches walls, smoke and faces, then the eye needs a moment
unreal: `UPointLightComponent` for one to three frames, a Niagara light renderer for many
start: muzzle 0.03 to 0.05 s, blast 0.1 s bright and 0.5 s falling, warm
proof: Step frame by frame: in one the shadows jump, in the next it's over
not: Silenced weapons, far away shots
cost: low
