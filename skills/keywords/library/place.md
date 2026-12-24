# Places

## Set dressing
also: environmental storytelling, props, clutter, world dressing, lived in
wrong: rooms and streets look empty; like a stage; nobody lives here; looks like a level
do: Ask who was here an hour ago and what they left. Groups of large, middle and small, with empty space between
unreal: Same props with `UInstancedStaticMeshComponent`, turned and scaled a little
start: 3 groups in a room, each with 3 to 7 things, one thing out of place
proof: From one picture a stranger names job, wealth and time of day
not: Everywhere full. The way and the fight need space
cost: low

## Nothing straight
also: imperfection, irregularity, leaning, sagging, random rotation
wrong: everything in a grid; fences, poles and shelves perfectly straight; looks built by a computer
do: Lean, sag, shift, bend. Old things more. Roof line and kerb a little uneven
unreal: Small random turn per piece, `UMaterialExpressionPerInstanceRandom` for the colour
start: turn 1 to 4 degrees, shift 1 to 5 cm, size 3 to 8%
proof: Lay a straight line on the picture: hardly anything follows it exactly
not: New buildings of glass and steel. There it is dirt and reflections
cost: free

## True scale
also: real size, human scale, door height, proportions of a place
wrong: rooms too big; street like a runway; doors for giants; everything feels like a toy
do: Take sizes from real plans and photos, not by feel. Play spaces a little wider, never the visible things
unreal: 1 unit is 1 cm. A person 175 cm tall stands in each test picture
start: door 90 by 210 cm, step 17 by 28, ceiling 250 to 280, lane 300 to 350, kerb 12 to 15
proof: The same view as a photo with a person, side by side
not: The lens is too wide. Check that first
cost: free

## Large, medium, small
also: shape hierarchy, detail levels, visual noise, rest areas
wrong: everywhere the same amount of detail; busy picture; or large empty walls
do: 70% large quiet shapes, 25% medium, 5% fine detail where the eye should go
unreal: Look at it in grey with textures off
start: detail at doors, lamps, hands and ground edges
proof: Squint: large shapes stay. Look closer: there is something to find
not: The materials are missing altogether
cost: free

## High detail models
also: nanite, scanned assets, photogrammetry, megascans, geometry detail
wrong: rocks, rubble and walls are angular; outlines have corners; props look low quality
do: Scans of real things for what the player comes near to. Joined into one look by the same light and dirt
unreal: `r.Nanite=1` and switched on per model. Leaves: `ShapePreservation` for thin parts
start: 5 to 10 good pieces, turned and mixed, instead of 50 weak ones
proof: Outline against the sky without straight lines
not: Material and light are bad. A good model doesn't save that
cost: medium

## Ground that meets things
also: blending, skirt, intersection, contact dirt, runtime virtual texture
wrong: houses, stones and poles stand on the ground like toys; sharp line at the bottom
do: Earth, dirt, leaves, grass or a small slope at each foot. Ground colour climbs up a little
unreal: `URuntimeVirtualTexture` for colour on objects, decals, little grass and pebbles in rings
start: every object that touches the ground, 10 to 40 cm wide
proof: Camera at knee height: no clean line in the picture
not: Polished floors. There it is reflection and shadow
cost: low

## Grass and undergrowth
also: foliage, grass, ground cover, weeds, scatter
wrong: grass looks like a carpet, spikes or a football field; ground is bare between trees
do: Clumps, three heights, dry blades among them, shorter on paths, longer at walls and posts. Blades bend, and the colour at the bottom is that of the ground
unreal: `ULandscapeGrassType`, `UHierarchicalInstancedStaticMeshComponent`, `MSM_TwoSidedFoliage`
start: 3 to 5 kinds, height 5 to 40 cm, colour plus and minus 15%
proof: Photo of a real verge beside it at the same height
not: City. There weeds only in cracks and corners
cost: medium

## Far layers
also: skyline, horizon, background, vista, matte painting
wrong: world ends behind the house; empty horizon; hills like balls
do: Three layers beyond the playable place: neighbouring roofs, city or wood, hills or haze. A few lights and something moving
unreal: Simple models without shadows, haze, for the farthest a picture
start: outline uneven, brighter with each layer
proof: From every place the player can stand: no end visible
not: High walls close the view. Then save the work
cost: low

## Living background
also: ambient life, background motion, birds, traffic, world motion
wrong: world is frozen; nothing happens unless I do something; like a photo
do: Three to five small movements: paper in the wind, cat, moth at a lamp, shadow at a window, train far away, dripping
unreal: Light effects and simple paths, only while in view
start: something in the corner of the eye every 10 to 20 seconds
proof: Stand still for a minute. Were you ever bored or did nothing move?
not: During a fight or an important sentence
cost: low

## Street furniture
also: cables, pipes, gutters, meters, road markings, signs, urban detail
wrong: street is just houses and road; city looks generic; facades are bare
do: What a city needs: cables, pipes, meters, gutters, drains, patches in the asphalt, bins, lamps, bolts, stickers, aerials
unreal: Rules or `UPCGComponent` along the walls, then by hand where the player stops
start: per 10 m: 1 pipe, 2 cables, 1 drain, 3 patches, 5 small things
proof: Count in a street photo, then in your picture
not: A country and time where that didn't exist. Check references
cost: low

## Rain
also: rainfall, storm, drizzle, splashes
wrong: rain is lines on the screen; rain falls through roofs; nothing gets wet
do: Drops visible only against light, splashes on the ground, streams at roof edges, rings in puddles, wet surfaces, sound by surface
unreal: `UNiagaraSystem` around the camera, depth from above as roof mask, wetness value for the place
start: 60% thin and far, few near ones, falling 7 to 9 m a second, slanted by wind
proof: Stand under a roof: dry. Look at a lamp: rain appears
not: As decoration without wet ground. Better no rain then
cost: medium

## Water
also: river, sea, lake, flow map, foam
wrong: water is blue jelly; flows everywhere the same; hard edge at the shore
do: Colour from depth and sky, waves of several sizes, faster in narrow places, foam where it breaks, wet edge at the shore
unreal: `MSM_SingleLayerWater`, `AWaterBodyRiver`, or an own surface with a direction texture
start: clear to 30 cm depth, then green-brown
proof: Follow a leaf: it flows round the stone
not: Only a puddle
cost: high

## Clouds and sky
also: volumetric clouds, sky dome, stars, moon
wrong: sky is one colour; clouds are stickers; night sky full of glitter
do: A real captured sky is enough if time stands still. City night: brownish glow over the roofs, few stars
unreal: `USkyAtmosphereComponent`, `UVolumetricCloudComponent` only if the sky plays a part
start: captured sky, turned so that its sun fits the light
proof: Shadows, sun and brightest cloud agree
not: Hardly any sky in the picture
cost: low

## Snow cover
also: snow, winter, frost, snowdrift, powder
wrong: snow is white paint; trees and roofs have no snow; winter looks flat and grey
do: Thickness on tops, drifts against walls, holes under trees, dirt on roads. It is slightly blue in shade, glitters near and is never pure white
unreal: Slope mask for thin snow, `r.Nanite.Tessellation` or modelled drifts for deep. Skin like depth: `MSM_Subsurface`
start: colour 0.8 to 0.9, shade towards blue, glitter only within 5 m
proof: Low sun from the side: the surface has waves and steps have depth
not: Slush in a town. That is water, grey and brown
cost: medium

## Tracks
also: footprints, tyre tracks, trails, deformation, pressed ground
wrong: nobody leaves traces in mud or snow; ground stays new after a fight
do: Feet, wheels and bodies press the ground down, water fills it, wind closes it. Old tracks lie there before the player comes
unreal: `UNiagaraComponent` or a render target that lowers the ground, decals for hard floors. See the skill surfaces
start: print 2 to 4 cm deep, edge raised, stays at least until the player is back
proof: Walk in a circle and look back
not: Dry stone and asphalt. There only wet shoes leave marks
cost: medium

## Rooms behind windows
also: interior mapping, fake interiors, window parallax
wrong: windows are flat black or grey glass; every lit window shows the same yellow; buildings look like cardboard
do: A picture of a room with depth behind the glass, calculated in the material. Curtains and blinds in front of it, one light state for each window
unreal: Material on the pane: `UMaterialExpressionCameraVectorWS` and a room cube map, `UMaterialExpressionPerInstanceRandom` picks room and lamp
start: 6 to 12 rooms, 15 to 40% lit in the evening, room 3 to 5 m deep
proof: Walk past a front: ceiling and back wall move behind the frame, no two neighbours alike
not: Windows the player can look into from a metre: build a shallow real room
cost: low

## Daily clock
also: routines, schedule, time of day life
wrong: the same people stand there day and night; shops never close; the street feels frozen
do: One clock of the game drives lamps, shop shutters, number of people, traffic, sounds
unreal: One subsystem holds the hour, everything else asks it. Crowds: `UMassEntitySubsystem`, paths: `UZoneGraphSubsystem`
start: four states are enough: morning, day, evening, night
proof: Same corner at four hours: four different pictures and sounds
not: The whole game plays within one hour
cost: low

## Traffic that behaves
also: cars drive on rails, vehicle ai, queueing
wrong: cars slide along lines; nobody brakes; traffic drives through people
do: Each car keeps a gap in seconds, brakes for what is ahead, slows in bends, body pitches when braking
unreal: `UZoneGraphSubsystem` lanes, near cars with `UChaosWheeledVehicleMovementComponent`, far ones simple
start: 2 s gap, brakes at 2 to 3 m/s2, 8 to 15 real cars near the camera
proof: Step into the road: the first stops, the second stops behind it
not: Parked cars and far lights would do
cost: medium

## Things that react
also: physics props, clutter that moves, interactive props
wrong: bottles stand like glued; walking into a chair does nothing; bullets leave the table untouched
do: What a body or a shot can reach gets weight, moves, falls and sounds. It goes to sleep when still
unreal: `SetSimulatePhysics`, `SetMassOverrideInKg`, sound by `UPhysicalMaterial`
start: everything under 15 kg within reach, real weights, at most 40 awake
proof: Run through the room: chairs shift, glasses fall, each with its own sound
not: Things a level needs in their place, for example cover
cost: low

## Plants that give way
also: bending grass, foliage interaction, walking through ferns
wrong: legs go through ferns; grass stands straight around boots
do: Position of each body goes to the plants, they bend away from it and come back slowly
unreal: `UMaterialParameterCollection` for one body, a small `UTextureRenderTarget2D` for many, the bend goes into World Position Offset of the material
start: radius 0.5 to 0.8 m, back in 0.3 to 2 s, stems first
proof: Walk through: a gap opens and closes behind you, no leaf inside the leg
not: Thick branches: they need to block or break
cost: low

## Shore foam
also: hard water edge, water line, foam at rocks
wrong: water cuts land in a straight hard line; rocks stand in water like glued in
do: Where water gets shallow: clearer, foam, small moving edge. Above it a dark wet band that dries
unreal: Depth of the scene behind the surface: `UMaterialExpressionDepthFade`, `UMaterialExpressionSceneDepth`, wet band on the land by height
start: soft over 10 to 40 cm of depth, wet band 0.3 to 2 m
proof: Follow the shore: no straight line for 5 m, foam comes and goes
not: A canal or a basin with walls: only a stain line
cost: low

## Layered waves
also: ocean waves, tiling water, repeating waves
wrong: sea looks like a sliding picture; all waves the same; water like jelly
do: Three sizes at different speeds and directions: swell moves the surface, chop and ripples only the normals. Lower in shallow water
unreal: `UGerstnerWaterWaves` for the swell, two normal maps that move apart
start: swell 20 to 80 m long, chop 1 to 5 m, ripples 5 to 20 cm, directions 15 to 40 degrees apart
proof: From a cliff: no pattern repeats, long waves pass through short ones
not: A pond without wind: ripples alone
cost: medium

## Floating right
also: buoyancy, boat physics, boat stands still on waves
wrong: boat is stiff in the water; boat hovers or sinks through waves
do: Ask the wave height at several points of the hull and push up there. Damping against rocking for ever
unreal: `UBuoyancyComponent` with at least four points, or read the height yourself
start: 4 to 8 points, small boat rocks once in 2 to 3 s, large ship in 8 to 15 s
proof: Step on one side: it leans, comes back twice and rests
not: Boats in the far view: a slow curve is enough
cost: low

## Drift against things
also: snow drift, sand drift, piled by wind
wrong: snow lies equally thick everywhere; objects stand on sand like placed there
do: Behind and in front of everything that stands in the wind a slope of sand, snow or leaves, long on the lee side
unreal: Few mounds as meshes that take the ground material, `UMaterialExpressionRuntimeVirtualTextureSample` for the blend
start: lee side 3 to 7 times as long as the thing is high, all in one direction
proof: From above all drifts point the same way
not: Places without wind, a cellar or thick wood
cost: low
