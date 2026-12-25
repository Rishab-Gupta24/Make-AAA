# Smooth and sharp

## Prepared shaders
also: PSO precaching, shader stutter, shader compilation
wrong: first shot, first explosion or new room stutters; second time it is smooth
do: Prepare everything before it is seen for the first time, behind the loading picture
unreal: `r.PSOPrecaching=1`, `r.ShaderPipelineCache.Enabled=1`
start: show every effect once unseen while loading
proof: `pace.py` after clearing the card's own shader store
not: Stutters again and again at the same place. That is loading or your own code
cost: free

## Even pace
also: frame pacing, frame time, vsync, frame limit, choppy
wrong: many pictures a second but still choppy; turning jerks; feels heavy
do: Even is more important than many. Hold a rate the computer always reaches
unreal: `t.MaxFPS`, `r.VSync`, `rhi.SyncInterval`
start: 60 if 95% of the pictures stay under 14 ms, otherwise a clean 30 or 40
proof: `pace.py` on a real session, full screen, with sound
not: The average itself is too low
cost: free

## Upscaling
also: TSR, DLSS, FSR, resolution scale, screen percentage
wrong: beautiful but too slow; runs only at low resolution; blurry picture
do: Calculate smaller and let the engine enlarge it. Text and screens always full size
unreal: `r.ScreenPercentage`, `r.TemporalAA.Upsampling`, `r.DynamicRes.OperationMode`
start: at 1080p 67 to 75%, at 1440p 58 to 67, at 4K 50
proof: Moving pictures beside the full size
not: The game code is the brake. Fewer pixels don't help
cost: free

## Light budget
also: shadow cost, draw calls, GPU cost, LOD
wrong: slow as soon as many lamps, trees or smoke appear; drops in one direction of view
do: Find the most expensive thing first and change only that. Usually shadows, bounce, leaves over leaves, large smoke
unreal: Profile first. Then `CastShadow` for small and far things, `sg.ShadowQuality`, `sg.GlobalIlluminationQuality`, `r.ViewDistanceScale`
start: at 60: shadows 3 ms, bounce and reflection 4, everything else 7
proof: Same camera before and after, nothing else running
not: Guessing. Without measuring, no change
cost: free

## Baked light
also: lightmaps, static lighting, precomputed light, light baking
wrong: light bounce costs too much; laptop is slow in rooms with many lamps; still place, still expensive light
do: What never changes is worked out beforehand and only read while playing. Moving people get light from stored points
unreal: `ULightmassPortalComponent`, GPU Lightmass, stationary and static lights, `r.AllowStaticLighting=1`. Then Lumen off
start: 20 to 40 texels per metre near the player
proof: Frame time before and after, with the same picture beside it
not: Doors, lamps, daytime or walls change
cost: free

## Instances
also: instancing, draw calls, batching, merged meshes, GPU instancing
wrong: many small things make it slow; processor waits for drawing; hundreds of same props
do: Same model, same material: drawn as one group. Few materials for each object
unreal: `UHierarchicalInstancedStaticMeshComponent`, Nanite does it by itself. Look with `stat RHI`
start: one to three materials for each object
proof: Draw calls and frame time before and after in the worst place
not: The graphics card is the limit, not the processor
cost: free

## Hidden things
also: occlusion culling, culling, frustum culling, draw distance, visibility
wrong: slow although hardly anything is in the picture; slow when looking at a wall
do: What nobody sees isn't drawn, moved or thought about. Build corners and doors so that views end: a wall hides only if it is large, closed and has no gaps. Unreal hides by itself, other engines have to be told, so look first whether it is on
unreal: `stat InitViews`, `CullDistanceVolume` for small things, `r.HZBOcclusion`. Lower animation and AI rates far away
start: things under 30 cm gone at 30 m, never something that is moving
proof: Freeze the view with `FreezeRendering` and fly out: only what was in view is there
not: Light and shadow are the dear part. See Light budget
cost: free

## Tree pictures
also: impostor, imposter, octahedral impostor, billboard, distant trees, forest LOD
wrong: forest is slow; far trees jump or pop when you come closer; distant trees look like cardboard; trees turn with the camera
do: Far away a tree is one picture. Photograph it from many sides into one sheet, show the nearest three mixed, cut the card close to the outline. Which method when: `far-things.md` in references
unreal: Nanite trees: `ENaniteShapePreservation::Voxelize` on the mesh. Without Nanite: plugin ImpostorBaker (experimental, ships with 5.8), last detail step of the tree
start: 8 × 8 to 12 × 12 views. Upper half only, unless somebody looks from below. From where the tree is under a tenth of the picture height
proof: Walk and fly past slowly: you can't point at the moment it changes. `stat gpu` before and after
not: Ten trees in a yard. Or the shadows are the dear part, then the pictures save little
cost: medium

## See-through layers
also: overdraw, alpha cards, masked leaves, transparent layers, quad overdraw
wrong: slow as soon as smoke, sand or leaves fill the picture; big smoke cloud makes it stutter; looking into the treetops is slow
do: Every empty corner of a card is still worked out and thrown away, once for each layer. Cut the card close to the outline, fewer and fuller cards, faint particles not drawn at all, fog on them only at the corners
unreal: `UNiagaraSpriteRendererProperties` with `bUseMaterialCutoutTexture`, `bComputeFogPerPixel` off in the material, real leaf shapes instead of masks for Nanite. Look with the quad overdraw view
start: under a third of a card empty, at most 4 layers over most of the picture
proof: The same camera, in the thickest smoke, with and without the effect
not: Many small sparks. They touch few pixels
cost: free

## Adaptive resolution
also: dynamic resolution, automatic resolution, resolution scaling
wrong: picture gets blurry and stays blurry; sharpness jumps in a fight; smooth when calm but drops in the busy moment
do: The engine draws fewer pixels only while it's heavy. Small steps down, small steps up again, with a lower limit. Text and screens stay full size
unreal: `r.DynamicRes.OperationMode=2`, `r.DynamicRes.FrameTimeBudget` (is 33.3, for 60 pictures set 16.6), `r.DynamicRes.MinScreenPercentage`, `r.DynamicRes.MaxScreenPercentage`
start: 60 to 100% of the planned size, with TSR
proof: Write the size that was drawn beside the time of each picture. It must climb back after the heavy moment
not: The processor is the brake. And never while comparing two versions: fix the size first
cost: free
