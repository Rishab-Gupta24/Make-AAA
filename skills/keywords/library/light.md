# Light

## Global illumination
also: GI, bounce light, indirect light, Lumen, light bouncing, colour bleeding, radiosity
wrong: light is flat; shadows are black holes; objects look pasted in; a red wall doesn't colour the floor; rooms look dead
do: Let light bounce from surfaces to others. Live if doors, lamps or time change, otherwise baked beforehand. Keep base colours true, or nothing bounces
unreal: `r.DynamicGlobalIlluminationMethod=1` and `r.GenerateMeshDistanceFields=1`. Quality: `LumenFinalGatherQuality`, `LumenSceneLightingQuality`. Outdoors `sg.GlobalIlluminationQuality 2` is often enough
start: quality 1, bounce strength `IndirectLightingIntensity` 1. Raising it means something else is wrong, usually surfaces painted too dark. How much comes back: references/noise-texture-light.md
proof: `ShowFlag.GlobalIllumination 0` and 1: undersides, corners and faces in shade get colour from what is near them
not: The scene has no strong light at all. Bounce of nothing is nothing
cost: high

## Contact shadows
also: contact shadow, grounding, small shadows
wrong: things float; body or person floats above the ground; feet and furniture don't touch the ground; small things have no shadow; pasted on
do: Short, dark shadows exactly where two things meet
unreal: On the light `ContactShadowLength`. With `r.Lumen.ScreenProbeGather.ShortRangeAO` soft darkening in corners too
start: 0.02 to 0.05 of the picture height, only on the lights that lead
proof: `ShowFlag.ContactShadows 0` and 1, camera low on the feet or a cup: the light gap under it is gone
not: It really floats. Measure the height first
cost: low

## Ambient occlusion
also: AO, SSAO, corner darkening, soft occlusion
wrong: corners as bright as open walls; folds and gaps look flat; grass has no depth
do: Darken what the open sky or room can't reach. Baked into the models for small folds, live for large corners
unreal: Material occlusion input for baked, `r.Lumen.ScreenProbeGather.ShortRangeAO` live
start: Barely visible. If you see a dark outline, it is too much
proof: Off and on in grey: cracks and folds read better
not: In places with direct light. There it looks like dirt
cost: low

## Soft shadows
also: penumbra, area light, source radius, shadow softness, soft directional shadows
wrong: shadows are razor sharp or blurred everywhere the same; lamps feel like laser points
do: Give each light its true size. Sharp near the object, softer with distance
unreal: `r.Shadow.Virtual.Enable=1`, sun `LightSourceAngle`, lamps `SourceRadius`, windows and tubes `ARectLight`. Smoothness `r.Shadow.Virtual.SMRT.RayCountLocal`
start: sun 0.54 degrees, bulb 3 to 5 cm, window its true size, cloudy sky no sharp shadow at all
proof: Shadow of a pole: hard at the foot, soft at the tip
not: The shadow is missing. See contact shadows
cost: medium

## Motivated light
also: practical light, light source, lamp in picture, believable light
wrong: light comes from nowhere; everything evenly bright; night looks like blue day
do: Every light has a source the player could point at: lamp, window, screen, fire, sky, car. Then take away every light that has none
unreal: Lamp model with glowing part plus a light in it. For faces in scenes a weak extra light from the same direction
start: one leads, one or two help, the rest is darkness
proof: List every light with its source. No empty line
not: The source exists but is too weak. See physical light
cost: free

## Key, fill and rim
also: three point light, rim light, edge light, backlight, separation, fresnel rim light
wrong: person disappears in the background; face is flat; dark clothes on dark ground; no shape
do: Key from the side and above, fill as bounce or weak light, rim from behind so the outline leaves the background. Light the wall behind instead, if that does it
unreal: `LightingChannels` for scene lights that shall touch only the person. Use rarely, it breaks truth
start: key to fill 4:1 calm, 8:1 or more for danger. Rim narrow, only on the side of a real light, never all around. An edge glow from the material (fresnel) without a light behind it looks like a toy
proof: In grey, at 200 pixels, the person can still be cut out
not: In play the player turns everywhere. Light the place instead
cost: low

## Colour temperature
also: warm light, cold light, kelvin, white balance
wrong: all light has the same colour; scene looks grey or like orange paint; no mood
do: Real lamps have a warmth in kelvin. Set two against each other, one clearly smaller: warm window in a cold street
unreal: `bUseTemperature`, `Temperature`. Camera balance `WhiteTemp`
start: candle 1,900, old street lamp 2,100, bulb 2,700, office tube 4,000, sun 5,500, shade 7,500
proof: Two clear areas of colour, about 80 to 20
not: The materials are too colourful. Take that out first
cost: free

## Physical light
also: lux, candela, lumens, light units, inverse square falloff
wrong: lamp lights the whole street evenly; bright bulb with no light on the wall; brightness has to be guessed anew in every room
do: True units and true falloff. A quarter of the light at twice the distance. Then set the camera once
unreal: `bUseInverseSquaredFalloff`, `IntensityUnits` in candela or lumens, sun in lux
start: sun 100,000 lux, cloudy day 1,000 to 10,000, office 300 to 500, street under a lamp 5 to 30, full moon under 1. Sources differ, take them as a beginning
proof: Bright under the lamp, clearly darker two steps away
not: You only want one quick picture. For a whole game it pays
cost: free

## Fixed exposure
also: exposure, auto exposure, eye adaptation, EV
wrong: picture gets brighter and darker by itself; night looks like day; burnt sky or black room; moods all look alike
do: Set the brightness by hand for each place. In play allow only a small automatic range
unreal: `AutoExposureMethod` to `AEM_Manual`, or a narrow range for the automatic one. `AutoExposureBias` to adjust. In the project `r.DefaultFeature.AutoExposure`
start: brightest important thing just under white, darkest important thing just above black
proof: Turn from the wall to the lamp: the wall doesn't change
not: The lights are wrong to each other. Exposure moves all of them together
cost: free

## True reflections
also: reflection, Lumen reflections, screen space reflection, ray traced reflection, planar reflection, dynamic reflections, water mirror
wrong: metal and wet ground look dead; reflections vanish at the edge of the screen; mirror shows nothing
do: Let smooth things show what is really around them, also what is outside the picture
unreal: `r.ReflectionMethod=1`, `LumenReflectionQuality`. With a strong card `r.Lumen.HardwareRayTracing=1`
start: quality 1, and only smooth surfaces get their own rays
proof: Look down so the lamp leaves the picture. Its reflection stays
not: Everything is rough. Nobody sees the difference
cost: high

## Volumetric fog
also: haze, atmosphere, dust in air, foggy light, light cone
wrong: air looks empty; lamps have no glow in the night; no depth in rooms and streets
do: Thin haze that catches light. Lamps get cones, far things lift from near ones
unreal: `UExponentialHeightFogComponent` with `bEnableVolumetricFog`, per light `VolumetricScatteringIntensity`. Shadow in the fog: `bCastVolumetricShadow`. Clouds of it in one place: `ALocalFogVolume`
start: so thin that you notice it only when it's off
proof: Switch off: the street loses depth. On: no grey veil over the near things
not: To hide an empty place. It becomes an empty grey place
cost: medium

## God rays
also: god ray, light shafts, sun beams, volumetric rays, crepuscular rays, light beams
wrong: strong light through a window or trees leaves no trace; big moment has no focus; rays are blurry, flicker or can't be seen
do: One strong light, something with gaps in front of it, a little haze, dark behind. You don't see the beam but the difference between lit and shaded air, so without shadows in the haze there is only a glow
unreal: `bEnableVolumetricFog`, on the light `bCastVolumetricShadow` and `VolumetricScatteringIntensity`, `VolumetricFogScatteringDistribution` near 0 from the side and to 0.9 against the light. Finer: `r.VolumetricFog.GridPixelSize`. Cheap, only with the sun in the picture: `bEnableLightShaftBloom`
start: one per picture. Light 3 to 10 times its normal share in the haze, haze itself thin. Gaps of 20 cm or more
proof: The beam points at what matters
not: In every room. Then it's an effect, not light
cost: medium

## Aerial perspective
also: distance haze, atmospheric perspective, height fog, depth layers
wrong: far hills or houses as strong as near ones; world looks like a model; no sense of size
do: With distance: lighter, bluer or the colour of the sky, less contrast
unreal: `USkyAtmosphereComponent` with `r.SupportSkyAtmosphereAffectsHeightFog=1`, thin height fog
start: three layers you can tell apart: near, middle, far
proof: In grey, from far to near, each layer is darker
not: Clear mountain air or inside. Less there
cost: low

## Sky light
also: HDRI, image based light, ambient light, skylight
wrong: shade is pure black or plain grey; outdoor scene has no colour in the shadows; model looks cut out from another picture
do: The sky is a large, weak, coloured lamp. Use a real captured sky or one that is calculated
unreal: `USkyLightComponent` with `bRealTimeCapture` if the time changes, otherwise a captured picture once
start: by day the shade is 5 to 10 times darker than the sun, and bluish
proof: Hide the sun: the place looks like shade or a cloudy day
not: In closed rooms. Light there comes in through windows
cost: low

## Lamp pattern
also: IES profile, light cookie, gobo, light function, light texture
wrong: lamp makes a perfect round spot; light on walls looks artificial; empty walls
do: Real lamps throw uneven light. Use measured profiles, and shadows of blinds, leaves, fences, fans
unreal: `IESTexture`, `LightFunctionMaterial`
start: a different profile for street lamp, spotlight and desk lamp
proof: The spot on the wall has an uneven edge and brighter rings like a photo
not: The light is never seen on a surface
cost: low

## Glow that lights
also: emissive, neon, screen light, sign
wrong: neon sign glows but the street stays dark; screen without light on the face; bulbs look like stickers
do: Whatever shines also lights: put a real light of the same colour beside it. The glowing part is almost white inside and coloured at the edge
unreal: Emissive value plus `ARectLight` or point light. Lumen carries large glowing surfaces, small ones are noisy
start: the core so bright that the camera just burns it out
proof: Cover the sign: its light on the ground can still be explained
not: Tiny lights far away. The glow alone is enough
cost: medium

## Flicker with a cause
also: light flicker, broken lamp, fire light, moving light
wrong: fire or broken tube shines steadily; night scene is dead still; a light flashes for a moment without reason
do: Fire: three uneven waves of different speed, small shifts of place. Tube: long steady, then a few hard drops with a click. Never plain random every frame. A light that follows a state (brake, reverse gear, alarm) switches only when the state has lasted 0.2 to 0.3 s, or it flashes with every short change
unreal: Curve or `LightFunctionMaterial`, and the same value drives the sound
start: fire plus and minus 10 to 20%, 2 to 8 times a second
proof: Film five seconds, sound off: you say "fire" without seeing it
not: More than one broken lamp in view. And offer a switch for flashing light
cost: free

## Many shadowed lights
also: MegaLights, many lights, night city light
wrong: only two lamps have shadows; light shines through walls; night street too expensive
do: Let the engine pick which lights matter for each pixel. Or shadows only for the near ones, and short reach for all
unreal: `r.MegaLights.EnableForProject=1`, per light `bAllowMegaLights`. Otherwise `AttenuationRadius` small, `CastShadow` off far away
start: reach only as far as the light can be seen
proof: Walk behind a wall: no light comes through. Measure the frame before and after
not: Three lamps. The normal way is cleaner
cost: medium

## Darkness
also: negative space, low key, contrast ratio, shadow shape
wrong: night is evenly blue; everything can be seen; no tension; looks like a game with the brightness up
do: Decide what is NOT shown. Large connected dark shapes, small bright ones. The way and the danger stay readable by outline
unreal: Take lights out before you add any. `FilmToe` for the depth of the blacks
start: at night 50 to 70% of the picture dark, though not plain black
proof: Squint: two or three large shapes are left
not: Players can't find the way. Light the goal, not the room
cost: free

## Bounce helper
also: fill light, bounce card, fake bounce, reflector, light bouncing
wrong: face or corner stays black although a bright wall is near; bounced light is too weak or noisy; indirect light flickers
do: First give the bounce something: a strong patch of light on a bright floor or wall. Only if that isn't enough, a large weak light without a visible source, in the colour of the surface it pretends to be
unreal: `URectLightComponent`, large, `SetCastShadows` off or soft, `SpecularScale` 0 so that nobody sees its reflection
start: 5 to 15% of the main light, colour taken from the wall
proof: Switch it off: the shape gets lost. On: nobody asks where it comes from
not: The surfaces are too dark to send light back. Look at True albedo first
cost: low

## Light leaks
also: light leaking, light bleeding, bright seams, glowing corners
wrong: light shines through walls or under floors; closed room is not dark; bright line where wall and ceiling meet
do: Walls with real thickness, every wall, floor and ceiling a piece of its own, no gaps at the joints, a black block behind
unreal: Lumen can only see objects with a simple inside. `LumenSkylightLeaking` 0, `LumenSceneDetail` and `LumenMaxTraceDistance` up in caves. Look with `r.Lumen.Visualize`
start: walls 20 cm, never under 10
proof: All lamps off, sky on: the closed room is black
not: The light comes through a door or a window that should let it in
cost: free

## Negative fill
also: flags, black card, light blocking, taking light away, shadow side
wrong: face is flat although the lamps are right; bright room without mood; everything has the same brightness
do: Take light away on one side: a dark curtain, wall or person beside the face, or one lamp fewer
unreal: A dark object with `bAffectDynamicIndirectLighting`, off camera. No light with negative strength
start: shadow side two to three stops under the bright side
proof: Squint: one bright side, one dark side, an edge between
not: It's already too dark to read the face
cost: free

## Caustics
also: water light, light through glass, dancing light, refraction light
wrong: walls beside water are dead; pool, glass or bottle in the sun leaves only a dark shadow
do: Bright moving lines where water throws light, a bright spot in the shadow of glass
unreal: A moving light function or an animated decal in a light material. Under water: `UMaterialExpressionNoise` twice, multiplied
start: lines 10 to 40 cm, slow, two layers moving against each other
proof: Off and on: you know there is water without seeing it
not: No strong single light reaches the water
cost: low

## Cloud shadows
also: moving shadows, sky shadows, landscape light, patches of sun
wrong: wide land has the same light everywhere; far hills are flat; daylight looks dead
do: Large soft shadows wander over the land. The place that matters lies in the sun
unreal: `UVolumetricCloudComponent` with `bCastCloudShadows`, or a light function on the sun
start: patches of 200 to 800 m, speed of real wind, 20 to 40% darker
proof: Three pictures over a minute look different
not: Covered sky, night, inside
cost: medium

## Shadows near and far
also: cascaded shadow maps, virtual shadow maps, shadow distance, far shadows, shadow draw distance
wrong: far trees and houses stand in light without shadow; shadows pop up while walking; the wood is one bright green mass
do: The sun's shadow has to reach to the horizon: fine near the player, coarse far away, without a visible border. Large far things may use cheaper shadows
unreal: `r.Shadow.Virtual.Enable=1`, `r.Shadow.Virtual.ResolutionLodBiasDirectional`. Without it `DynamicShadowDistanceMovableLight` and `DynamicShadowCascades`
start: near: shadow of a twig readable at 5 m. Far: every tree and house up to the last visible layer has one
proof: Walk 100 m in a straight line and watch one far tree: its shadow never appears or jumps
not: Cloudy sky or inside. There bounce and Ambient occlusion do the work
cost: high
