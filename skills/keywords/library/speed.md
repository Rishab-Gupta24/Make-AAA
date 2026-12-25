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
also: shadow cost, overdraw, draw calls, GPU cost, LOD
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
also: occlusion culling, culling, draw distance, visibility
wrong: slow although hardly anything is in the picture; slow when looking at a wall
do: What nobody sees isn't drawn, moved or thought about. Build corners and doors so that views end
unreal: `stat InitViews`, `CullDistanceVolume` for small things, `r.HZBOcclusion`. Lower animation and AI rates far away
start: things under 30 cm gone at 30 m, never something that is moving
proof: Freeze the view with `FreezeRendering` and fly out: only what was in view is there
not: Light and shadow are the dear part. See Light budget
cost: free
