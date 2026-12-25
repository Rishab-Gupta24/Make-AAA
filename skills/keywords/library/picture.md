# Camera and finish

## Filmic tone
also: tonemapper, film curve, ACES, highlight rolloff, ACES filmic tone mapping
wrong: bright parts are hard white patches; colours scream when bright; picture looks like video or a cheap game
do: Bright things lose colour slowly and end softly. Keep the engine's film curve and fix the lights first
unreal: `FilmSlope`, `FilmShoulder`, `FilmToe`. Change in steps of 0.05 at most
start: engine values
proof: A lamp goes from colour to white in a soft ring, not at a line
not: Everything is too bright. That is exposure
cost: free

## Colour grade
also: colour grading, LUT, look, split toning, desaturate
wrong: colours too strong; every place has its own look; looks like a phone game; no mood
do: One small set of colours for each place. Less colour in the shadows, and skin stays skin. Push it, then take a third back
unreal: `ColorSaturation`, `ColorContrastShadows`, `WhiteTemp`. A table `ColorGradingLUT` only for the last touch
start: colour strength 0.8 to 0.95 for realism, never over 1.05
proof: Six pictures of the game side by side look like one film
not: A single thing is too colourful. Fix its texture
cost: free

## Local exposure
also: tone compression, shadow lift, HDR look
wrong: window burnt out and room black at the same time; dark clothes lose all folds
do: Brings dark and bright areas nearer to each other without flattening small contrast. Only a little
unreal: `LocalExposureHighlightContrastScale`, `LocalExposureShadowContrastScale`
start: 0.8 to 0.9 each. Under 0.6 it looks like a phone filter
proof: Folds in the coat are visible, and the picture isn't greyer
not: Darkness is meant
cost: low

## Lens
also: focal length, field of view, FOV, camera lens, cinematic camera
wrong: faces look wide and round; rooms look like halls; scene feels like a game camera; close-up is ugly
do: Choose a real lens and move the camera instead of zooming: people 35 to 50 mm, faces 65 to 85 mm, narrow street 28 to 35 mm
unreal: `UCineCameraComponent`: `CurrentFocalLength`, `SensorWidth`. In play a field of view between 65 and 85 degrees
start: 50 mm on a 36 mm wide sensor
proof: Nose and ears have true sizes to each other. Beside a portrait photo
not: The face itself is wrong. Longer lenses hide it only a little
cost: free

## Depth of field
also: focus, bokeh, background blur, DOF, aperture
wrong: everything equally sharp in a close-up; the eye doesn't know where to look; background shouts
do: Only in scenes. Focus on the eye that is nearer, change it when the thought changes
unreal: `CurrentAperture`, `FocusSettings`, `r.DepthOfFieldQuality`
start: f/2.8 to f/4 for faces, f/5.6 to f/8 for two people
proof: Hair and glasses have clean edges in front of the blur
not: In play. There it hides what the player needs
cost: medium

## Motion blur
also: shutter, smear, per-object motion blur
wrong: fast swings look like single pictures; scene in 30 pictures a second stutters; or everything smears when turning
do: As long as half the time of a picture, like film. For play little or none, and a switch in the menu
unreal: `MotionBlurAmount`, `MotionBlurTargetFPS`, `r.MotionBlurQuality`
start: scenes 0.5 with target 24 or 30, play 0 to 0.25
proof: One paused picture of a blow: weapon smeared, face sharp
not: The frame rate jumps. Blur doesn't cure that
cost: low

## Restrained bloom
also: glow, bloom, halation, lens dirt, emissive bloom
wrong: everything glows; dreamy or misty picture; looks like Unreal; lamps are fluffy balls
do: Only what is really bright glows, and little. Strong glow everywhere gives a game away at once
unreal: `BloomIntensity`, `BloomMethod` to `BM_FFT` for scenes only
start: 0.1 to 0.3 instead of the usual 0.675
proof: White shirts and sky don't glow. A bare bulb does, slightly
not: Fog around lamps is wanted. That is volumetric fog
cost: low

## Film grain
also: noise, camera noise, sensor noise, dithering
wrong: dark areas show steps or bands; picture looks sterile and computer clean; blurry parts look like plastic
do: Fine moving grain, stronger in the dark than in the bright. It also hides steps in dark skies
unreal: `FilmGrainIntensity`, `r.FilmGrain`
start: 0.1 to 0.25 in scenes, half in play
proof: Nobody notices it, but without it the fog shows bands
not: Surfaces lack detail. That needs texture noise, not grain
cost: low

## Lens faults
also: chromatic aberration, vignette, lens distortion, colour fringe
wrong: scene looks too perfect; or coloured edges and dark corners jump at you
do: Traces only. Dark corners guide the eye, coloured edges only at the very border and only in scenes
unreal: `VignetteIntensity`, `SceneFringeIntensity`
start: corners 0.2 to 0.4, colour fringe 0 to 0.3
proof: You find it only when you search for it
not: As a replacement for composition
cost: free

## Steady edges
also: anti aliasing, TSR, TAA, jagged edges, shimmer, ghosting
wrong: edges look like stairs; wires and fences flicker; moving things leave a trail
do: Gather several pictures over time. Things that move must tell the engine that they move
unreal: `r.AntiAliasingMethod=4` (TSR), `r.ScreenPercentage`, `r.TSR.ShadingRejection.Flickering`
start: 67 to 75% inner size at 1080p, `r.Tonemapper.Sharpen` 0.3 to 0.5
proof: Video, not a still: walk slowly past a fence
not: Sparkling shine. See specular antialiasing
cost: medium

## Composition
also: framing, leading lines, rule of thirds, silhouette, focal point
wrong: picture has no centre; hero stands in front of clutter; scene looks random; pretty but says nothing
do: One thing first, everything else leads there or keeps quiet. Something near, middle and far. Head never on an edge line
unreal: Fixed cameras in `shots.json`, and test pictures small and in grey
start: subject on a third, free space where it looks
proof: Shrunk to 200 pixels you still see who and what
not: In free play. There the place is built so that it frames itself at doors and corners
cost: free

## Camera weight
also: handheld, camera operator, camera inertia, steadicam
wrong: camera floats like a ghost; scenes feel dead; camera starts and stops like a machine
do: It weighs 5 to 15 kg and someone carries it: starts late, overshoots a little, breathes. Height for a reason: eye, chest, ground
unreal: `UPerlinNoiseCameraShakePattern` with small slow waves, `ACineCameraRigRail` for rides
start: turning 0.2 to 0.5 degrees, 0.3 to 1 times a second
proof: Beside a real handheld clip with the sound off
not: Strong shaking as excitement. People feel sick
cost: free

## Colour bands
also: banding, dithering, blue noise, stripes in the sky, gradient steps
wrong: dark sky, fog or walls show steps and rings; glow has visible edges
do: Add a trace of noise before the picture is rounded to steps, and never save such pictures small
unreal: `r.BackbufferQuantizationDitheringOverride`. Gradient textures without compression, `TC_HDR` for skies
start: noise half a step strong
proof: Dark fog on the real screen: no rings
not: The video or screenshot is compressed, and the game itself is clean
cost: free

## Honest sharpness
also: sharpening, oversharpened, halo, crispy picture, soft picture
wrong: white lines around dark edges; picture looks like a phone filter; everything looks a bit soft
do: Repair the cause first: resolution, upscaling, texture size. Then sharpen by a trace or not at all
unreal: `r.Tonemapper.Sharpen`, `r.ScreenPercentage`
start: 0 to 0.5
proof: Dark branch before the sky at 200%: no white border
not: Softness is blur from movement or focus and meant so
cost: free
