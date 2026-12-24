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
