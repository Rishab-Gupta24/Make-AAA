# Texture and material

## Macro variation noise
also: noise, large noise, tiling breakup, colour variation, texture variation, procedural noise
wrong: texture repeats; you see tiles; ground or wall is one even colour; looks like wallpaper; texture doesn't give the right result
do: Multiply the colour and the roughness with soft noise at two or three much larger sizes than the texture, for example 3, 11 and 37 m. Take world position, not the model's own layout, so neighbours differ
unreal: `UMaterialExpressionNoise` is dear, so bake the noise into one small grey texture and read it with `UMaterialExpressionWorldPosition`. Per object: `UMaterialExpressionPerInstanceRandom`
start: colour plus and minus 10 to 15%, roughness plus and minus 0.1
proof: Same view from 20 m, off and on. Nobody can point at the repeat any more, and nobody sees clouds either
not: The texture itself is blurry, wrong in size or a bad picture. Noise hides nothing there, replace it
cost: low

## Roughness breakup noise
also: noise, roughness variation, smudges, gloss variation, grunge, roughness map
wrong: surface looks like plastic; wall or floor smooth like plastic; everything shines the same; material looks clean and new; floor looks like a mirror or like chalk
do: Add fine noise, smears and stains to the roughness only, and leave the colour. Reason for each: hands on handles, feet on floors, water below edges
unreal: Roughness input: texture, then plus noise times amount, then clamp. Look at it in the roughness buffer view
start: dry concrete 0.75 to 0.95, worn wood 0.45 to 0.7, skin 0.35 to 0.55, painted metal 0.3 to 0.6, always with a range and never one number
proof: Turn the camera past a lamp. The highlight breaks up and travels, it doesn't slide as one smooth spot
not: There is no light or reflection that could show it. Fix the light first
cost: low

## Detail normal
also: noise, micro detail, detail texture, bump noise, fine grain, normal mapping, normal map
wrong: surface looks smooth or blurry up close; no grain in stone, cloth or leather; low quality from near
do: Blend a second, small repeating bump texture over the large one. Fade it out with distance
unreal: Blend with the engine function BlendAngleCorrectedNormals. Lower quality: only within 3 to 5 m
start: repeats every 10 to 30 cm, strength 0.3 to 0.6
proof: Camera at 50 cm, light from the side. There is something to see, and at 5 m nothing flickers
not: Large shape is missing. Bumps can't replace a real edge or crack in the outline
cost: low

## Texture bombing
also: stochastic tiling, hex tiling, cell bombing, voronoi tiling, random rotation, noise
wrong: repeat still visible after noise; the same stone or leaf again and again; grass or gravel in rows
do: Cut the surface into random cells and shift or turn the texture in each. Turn the bumps the same way, or the light on them is wrong
unreal: Engine functions Texture_Bombing or TextureVariation, or three reads weighted by a hexagon grid
start: Only for irregular things: earth, gravel, bark, plaster
proof: From above over 30 m no row can be found
not: Bricks, planks, tiles, cloth. Their pattern is meant to be regular. Swap single pieces instead
cost: medium

## Domain warping
also: noise, warped noise, distorted noise, organic pattern, fbm, fractal noise, perlin
wrong: noise looks like clouds or static; dirt looks computer made; borders between two materials are straight or round
do: Shift the place where the noise is read by a second noise. Stack three to five sizes, each half as strong as the one before
unreal: Bake it outside the game to a texture. Live noise on a full screen costs a lot
start: shift by 0.2 to 0.5 of the pattern's size
proof: The stain has thin arms and islands like a real one beside it in a photo
not: The real thing has a direction, like rain streaks. Use drips along the wall then
cost: low

## Edge wear
also: worn edges, chipped paint, curvature mask, damage
wrong: objects look brand new; edges as clean as in a catalogue; metal or painted wood without scratches
do: Lighter or bare material on edges that hands, feet and other things touch, dirt in the corners they don't. Break the line with noise
unreal: Curvature baked into a texture channel or vertex colour, `UMaterialExpressionVertexColor`
start: On a tenth to a quarter of the edges, never on all
proof: You can say who or what wore it down there
not: Things nobody touches, such as a roof edge. That weathers from above
cost: low

## Cavity dirt
also: ambient dirt, grime, dust in corners, occlusion mask
wrong: corners as clean as open surfaces; walls meet the floor without a trace; looks sterile
do: Dark, dull dirt where things meet and where water stands. Dust only on surfaces that face up
unreal: Baked occlusion as mask. For joints between objects `UMaterialExpressionDistanceToNearestSurface` (needs distance fields)
start: 10 to 40 cm up a wall, strongest at the bottom, broken with noise
proof: Off and on from 3 m: the object stands in the place instead of on it
not: Everything is already dark. Then light is missing, not dirt
cost: low

## Decals
also: stickers, stains, cracks, posters, leaks, graffiti, tyre marks
wrong: walls and roads look empty; every house has the same wall; no traces of life or damage
do: Place single stains, cracks, drips, posters and tracks where a cause exists. Turn and scale each differently
unreal: `ADecalActor`, `UDecalComponent`, `r.DBuffer=1`. `FadeScreenSize` lets small ones go in the distance
start: 5 to 15 per 10 m of street, three sizes, in groups
proof: For each you can say what happened there
not: The surface itself is wrong. Repair that first
cost: low

## Height blend
also: material blend, vertex paint, terrain blend, transition
wrong: grass ends in a hard line; road meets earth like cut paper; soft airbrushed border between two materials
do: Let the deeper material fill the gaps of the higher one: sand between stones, moss in joints. The height texture decides who wins: weight = clamp((height + paint - 0.5) / edge + 0.5)
unreal: Engine function HeightLerp with `UMaterialExpressionVertexColor`. For objects standing on land `URuntimeVirtualTexture`
start: transition 5 to 20 cm wide and never straight
proof: A picture from 1 m shows single stones with sand between them
not: In reality there is a sharp border, like a kerb
cost: medium

## Real relief
also: bumps and ridges, relief, real depth, brick depth, wood grain depth, raised bricks, uneven wall
wrong: wall looks flat even with a texture; brick or wood looks like wallpaper; post is a cylinder with a picture on it; lamp beside a wall and no shadow in the joints; building looks like cardboard
do: Give each brick, board and post its own height: joints 5 to 10 mm deep, bricks 1 to 4 mm in or out, broken corners, long cracks in posts. Real shape near and at every corner, parallax on wide walls, bumps only far away. All from one height picture
unreal: Pieces with Nanite on, or `bEnableTessellation` with `r.Nanite.Tessellation=1`. `relief.py` and `relief_mesh.py` in `make-aaa:workshop` make them, `relief.md` there says which means where
start: 10 to 16 mm deep for brick, 20 to 27 mm for boards and hewn posts, a point every 3 to 4 mm
proof: Lamp close to the wall at the side: each joint has a dark and a bright edge, and the corner of the house is an uneven line
not: The light comes from straight in front or from everywhere. Then no relief is seen, move the lamp first
cost: medium

## Displacement
also: tessellation, nanite displacement, height map
wrong: bricks and stones look painted on; ground is flat as a table from the side; outline is a straight line
do: Push the surface out for real where the player comes near or sees it against the light. Otherwise a finely modelled piece
unreal: `r.Nanite.Tessellation=1`, `bEnableTessellation` and displacement in the material. Measure on your card
start: 1 to 4 cm for brick and paving
proof: From the side the outline is uneven, and feet stand on it, not in it
not: Seen only from far or straight on. A bump texture is enough
cost: high

## Parallax
also: bump offset, parallax occlusion, interior mapping, fake rooms, parallax occlusion mapping
wrong: windows show nothing behind them; all windows look the same; brick joints have no depth when you walk past
do: Shift the texture with the angle of view. For windows draw a cheap false room behind the glass
unreal: `UMaterialExpressionBumpOffset`, or the ParallaxOcclusionMapping function. Interiors: a cube map read with a shifted ray
start: depth of 2 to 5 cm in walls, 2 to 4 m in windows
proof: Walk past sideways. Near and far move differently
not: The outline matters. It stays flat
cost: medium

## True albedo
also: base colour, albedo range, pbr values, diffuse colour
wrong: colours like a toy or cartoon; black clothes are a hole; white walls glow; light seems weak whatever you do
do: Take shadows and highlights out of the colour texture. Keep it in the range that exists in nature, and less colourful than you think
unreal: Look at the base colour buffer view with everything else off
start: coal about 50, dry earth 90 to 130, skin 140 to 210 by tone, white paint 230, never under about 40 or over 240 (of 255)
proof: The colour view looks like a boring photo on a cloudy day
not: Glowing things and metals. They have their own rules
cost: free

## Metal or not
also: metallic, metalness, pbr metal, PBR materials
wrong: metal looks like grey plastic; armour, knife or car looks painted; strange dark halo on rust
do: Metal is 1, everything else is 0. Paint, rust and dirt on metal are not metal. Metal needs something to reflect
unreal: `r.ReflectionMethod=1`, and a room or sky around it
start: base colour of iron about 200, steel 215, brass 235 210 150 (of 255)
proof: Beside a photo with the same lamp: bright streak, dark rest
not: The place around it is empty. Then nothing can shine in it
cost: free

## Wetness
also: wet surface, damp, rain soaked, wet asphalt
wrong: it rains and the street stays dry; night street looks dull; wet ground looks like lacquer
do: Wet things get darker and smoother, porous ones most. Water collects low, and vertical walls have streaks. Under a roof it stays dry
unreal: One value for the whole place in `UMaterialParameterCollection`. Base colour times 0.5 to 0.8, roughness towards 0.1 to 0.3, bumps weaker where water stands
start: 60% wet, not 100%
proof: Lamps draw long broken streaks to the camera, and dry spots under cars and roofs are still there
not: As a trick on every night scene. Without a reason it looks like a showroom
cost: low

## Puddles
also: standing water, rain rings, reflective puddle
wrong: wet road has the same shine everywhere; reflections missing at night
do: A height mask with noise fills the low places. Flat, mirror smooth, muddy edge, rings while it rains, a splash under a foot
unreal: `r.Lumen.Reflections.MaxRoughnessToTrace` decides what still gets a true reflection. Flat normal where the mask is full
start: 5 to 15% of the ground, 0.5 to 3 m large, along kerbs and in wheel tracks
proof: A person walking past is upside down in it at the right place
not: On slopes or on ground that drains
cost: medium

## Bevelled edges
also: bevel, rounded edges, weighted normals, chamfer
wrong: edges are razor sharp; things look like boxes from a computer; no highlight on corners
do: Round every edge the light can catch. Nothing in life is perfectly sharp
unreal: Model it: with `r.Nanite=1` a few more triangles cost little. Otherwise put it into the normal map
start: 1 to 3 mm on furniture, 3 to 10 mm on concrete and stone
proof: A thin bright line runs along edges towards the light
not: Far background
cost: low

## Texel density
also: texture resolution, pixels per metre, texture size
wrong: one thing sharp beside a blurry one; bricks as large as a head; wood grain of a giant
do: Same number of pixels per metre everywhere. Measure one real brick, plank or leaf in the texture and scale to that
unreal: Editor view mode for texture density. Pool: `r.Streaming.PoolSize`
start: 512 to 1,024 pixels per metre near the player, 2,048 for hands and faces, 128 to 256 far away
proof: A person stands beside it, and a door, brick and step have true sizes
not: Blurry only for the first seconds. That is loading, see texture streaming
cost: free

## Specular antialiasing
also: sparkle, shimmering highlights, normal to roughness, flicker
wrong: wet or bumpy surfaces glitter and flicker when you move; far roofs sparkle
do: Bumps that become too small to see turn into roughness, so the shine spreads instead of flashing
unreal: `bNormalCurvatureToRoughness` in the material, or the composite texture setting of the roughness texture with its normal map
start: on for everything wet and metallic
proof: Slow camera movement, looked at as video. A still picture doesn't show it
not: Thin wires and fences flicker. That is antialiasing
cost: low

## Cloth sheen
also: fabric shader, fuzz, velvet, microfibre
wrong: clothes look like rubber or paper; jacket has a hard highlight
do: A soft light edge from tiny fibres, high roughness, and the weave as a detail bump. Leather and nylon are different: they do shine
unreal: `MSM_Cloth` with a fuzz colour, or the fuzz layer when `r.Substrate` is on
start: cotton roughness 0.8 to 0.95, fuzz colour a little lighter than the cloth
proof: Against the light the shoulder has a soft bright border
not: Missing folds and thickness. That is modelling and cloth simulation
cost: low

## Leaf light
also: translucency, two sided foliage, backlit leaves
wrong: leaves are black against the sun; trees look like plastic; grass looks like paper
do: Let light through thin leaves. They glow warm yellow-green from behind
unreal: `MSM_TwoSidedFoliage` with a subsurface colour from the leaf texture
start: half as bright as the front, more yellow
proof: Camera against the sun: leaves are brighter than the trunk
not: Thick leaves and needles. Only a little there
cost: low

## Real glass
also: window, transparent, refraction, bottle
wrong: windows are grey boards or holes; glass has no reflection; bottle looks like jelly
do: Almost clear, strong reflection at a flat angle, dirt at the edges, slight unevenness that bends the reflection. By day dark from outside, by night bright
unreal: Thin translucent or, for windows nobody looks through, opaque and smooth with a false room. `r.Lumen.TranslucencyReflections.FrontLayer.EnableForProject=1`
start: reflection 4% straight on, nearly all at the edge
proof: Walk past: the reflection of the street slides over it
not: There is nothing bright to reflect
cost: medium

## Texture streaming
also: blurry textures, low resolution texture, pop in, mip
wrong: textures are blurry for seconds; faces are mush in a cut; textures get worse over time
do: Load what the next shot needs beforehand. Smaller textures in unimportant places. Keep the pool within the card's memory
unreal: `r.Streaming.PoolSize`, stat streaming in the console, preload before cuts
start: 1,500 to 3,000 MB on a card with 8 GB, measured with everything else running
proof: First frame after each cut is sharp
not: Still blurry after ten seconds. Then the texture is too small
cost: medium

## Shaped noise
also: noise, noise contrast, levels, remap, threshold, noise mask, noise manipulation, smoothstep
wrong: noise looks like grey fog over everything; dirt is evenly spread; stains have no edge; noise is there but does nothing
do: Raw noise is all middle grey. Cut it: everything below one value is clean, above another is dirty, a short soft edge between. Then multiply by a cause, such as low down, in corners, below windows
unreal: `UMaterialExpressionNoise` with `OutputMin` and `OutputMax`, or a baked texture, then the node SmoothStep. Recipe: references/noise-texture-light.md
start: clean below 0.55, dirty above 0.7, so about a quarter is covered
proof: Show the mask alone in black and white: clear islands of different sizes, with calm areas between
not: The surface is evenly dirty in life too, such as dusty earth
cost: low

## Cell noise
also: noise, worley, voronoi, cellular noise, cracked, pebbles, scales
wrong: cracks look like scribbles; dried mud, leather or pebbles look like clouds; soft noise where there should be pieces
do: Noise from random points: distance to the nearest gives pebbles and dents, the difference between nearest and second gives cracks. Bend it with soft noise, or the cracks are straight as glass
unreal: `NOISEFUNCTION_VoronoiALU` in `UMaterialExpressionNoise` is dear. Bake it with scripts/noise.py
start: cracks 1 to 3% of the cell size wide, two sizes, only in a third of the surface
proof: Beside a photo of dried mud: pieces of different sizes, no straight lines, cracks end somewhere
not: Wood grain, cloth and smears. They run in one direction
cost: low

## Material layers
also: layered material, texture layers, smart material, ageing, substance layers, texturing
wrong: texture looks like one flat picture; material has no history; everything was made yesterday
do: Build it in the order in which it happened: raw material, how it was made, paint, wear on edges, dirt in hollows, water from above, one single event such as a stain. Each layer changes colour, shine and bumps together
unreal: One base material with masks in one packed texture. `UMaterialExpressionMaterialAttributeLayers`, or simple blends
start: raw 100%, wear 5 to 10%, dirt 20 to 30%, single events 1 to 3 per object
proof: Hide one layer at a time: each tells something, and no layer covers all of another
not: Seen only from far. Colour and shine are enough there
cost: medium

## World aligned texture
also: triplanar, box projection, world space uv, stretched texture, texturing
wrong: texture is stretched on slopes or cliffs; bricks change size from wall to wall; seam between two pieces
do: Lay the texture on from three sides by position in the world, not by the model. All pieces share one scale and join without a seam
unreal: Engine functions WorldAlignedTexture and WorldAlignedNormal
start: same number of metres per repeat as the texture was photographed, blend zone sharp
proof: Put two pieces side by side and scale one: the pattern runs through
not: Things that move or turn: the texture would swim through them
cost: medium

## Trim sheet
also: trims, trim texture, edge texture, moulding, border texture, texturing
wrong: window frames, kerbs and pipes are blurry; edges have no detail; every small part needs its own texture
do: One texture with stripes: edges, mouldings, seams, rivets, worn borders. Every long narrow part takes its stripe
unreal: Second texture layout or a second material slot. One sheet for the whole street
start: 10 to 14 stripes, no single striking mark, because it would repeat
proof: Ten different props share one sheet and nobody notices
not: Large flat walls and organic things
cost: low

## Weighted normals
also: face weighted normals, smooth shading fault, shading gradient, hard surface shading
wrong: flat sides look swollen or shaded like a pillow; strange dark gradients on boxes and walls
do: Round the edge a little and let the large flat faces decide the direction of the light at every corner
unreal: In Blender the modifier Weighted Normal, export with normals. Import with `FBXNIM_ImportNormals`
start: bevel 0.5 to 2 cm, one or two steps
proof: Plain grey material, lamp from the side: flat is flat, and only the edge catches a line of light
not: The object is truly round
cost: free

## Grain direction
also: wood grain, fibre direction, uv direction, texture orientation, texturing
wrong: wood grain runs across the plank; bricks stand upright; cloth threads run wrong; all planks show the same knots
do: Turn the layout so that grain runs along the length, threads follow the cut of the cloth and rows of bricks lie level. Shift every plank to another place in the texture
unreal: Turn the layout in Blender, or by object: `UMaterialExpressionPerInstanceRandom` shifts it
start: every plank shifted at random, every third one mirrored
proof: You can say how the piece was sawn or sewn
not: Cast things: concrete, metal, plastic
cost: free

## Brushed metal
also: anisotropy, anisotropic highlight, brushed steel, satin, hair like shine
wrong: steel looks like grey plastic; pans, lifts and records have a round highlight; satin looks like cotton
do: Fine scratches in one direction pull the highlight into a line across them
unreal: Material inputs Anisotropy and Tangent, `r.AnisotropicMaterials=1`
start: 0.5 to 0.8, roughness 0.25 to 0.4
proof: Walk round it: the highlight is a band that turns with you
not: Cast, painted or rusty metal
cost: low

## Slope mask
also: moss on top, dust on top, snow on top, up facing mask, world normal mask
wrong: dust, moss or snow lies on walls and undersides; tops are as clean as the sides
do: Take the direction of the surface: what lies down falls on tops, what drips runs down sides, undersides stay dry and dark. Break the border with noise
unreal: Engine function SlopeMask, or `UMaterialExpressionPixelNormalWS`, then shaped noise
start: starts at 50 degrees, full at 20 degrees from level
proof: Turn the object: the dust stays on top
not: Things that are used or wiped every day
cost: low

## No two copies
also: instance variation, random tint, per object variation, clones, colour variation
wrong: all barrels, trees or cars look the same; you see copies in a row
do: Each copy gets another turn, size, colour and dirt by chance, decided by its place so that it stays the same tomorrow
unreal: `UMaterialExpressionPerInstanceRandom`, `UHierarchicalInstancedStaticMeshComponent`
start: turn free where life allows, size plus and minus 8%, brightness plus and minus 10%, colour plus and minus 3%
proof: Ten in one picture, and nobody finds a pair in five seconds
not: Things from one machine in one box. There one or two stand crooked
cost: free

## Baked detail
also: normal bake, high to low, curvature bake, baked normals, texturing
wrong: model has no small shape; edges, screws and folds are painted; low polygon model looks cheap
do: Model it finely once, then write its small shapes, hollows and edges into textures for the simple model
unreal: Not needed for static things with Nanite: use the fine model. For people, clothes and moving things yes
start: 2K for a person's clothes, a cage of 1 to 2 cm
proof: Light from the side moves over the folds, and no lines show at seams
not: The outline is wrong. Bumps never change an outline
cost: free

## Worn paths
also: wear map, foot traffic, walking lines
wrong: floor is equally dirty everywhere; new carpet in an old house; grass grows on the path
do: Paint where people really walk: door to table, round the bar, before the sink. There smoother or bare, beside it dirt
unreal: Vertex paint or one mask for the room, `UMaterialExpressionVertexColor`
start: path 40 to 70 cm wide, 30% paler or barer, strongest at doors and steps
proof: Picture from above without furniture: you can read who walks where
not: New buildings
cost: free

## Marks from running water
also: run off streaks, leaks, stains below windows, drips
wrong: walls are clean below sills; rust sits in the middle of a plate; walls look new
do: Dark or pale streaks begin at a cause: sill end, pipe, screw, gutter joint. Wide on top, thin below
unreal: `UDecalComponent` or a mask from above, one picture with 4 to 6 streaks
start: 20 cm to 2 m long, below about half of all sills, darker and smoother than the wall
proof: Every streak has something above it
not: Dry rooms and deserts
cost: low

## Car paint
also: clearcoat, clear coat flake shader, metallic paint, lacquer, varnish
wrong: car looks like painted plastic; paint has one dull shine; polished wood or lacquer looks flat
do: Two shines on top of each other: a soft one from the coloured layer with tiny metal flakes, a sharp one from the clear layer above. The sharp one mirrors the surroundings
unreal: `MSM_ClearCoat`, flakes as a fine normal only in the lower layer with `UMaterialExpressionClearCoatNormalCustomOutput`
start: clear layer roughness 0.02 to 0.08, layer below 0.3 to 0.5, flakes under 1 mm and gone beyond 3 m. Old paint: scratches and dust only in the clear layer
proof: Walk round it: the sharp mirror picture slides over the body, the soft shine stays broad
not: Nothing stands around it to be mirrored. Build sky and True reflections first, or it only turns milky
cost: low

## Light through cloth
also: thin cloth translucency, backlit flag, subsurface scattering of a flag, curtain, lampshade, sail, tent
wrong: flag or curtain is black against the sun; sail looks like sheet metal; lampshade doesn't glow
do: Thin cloth lets light through: against the light it is brighter and stronger in colour than from the front. Folds lie double and stay darker, seams and dirt show as dark lines
unreal: `MSM_TwoSidedFoliage` for cloth too, with the colour of the cloth, darker where it is double
start: thin flag or curtain 0.4 to 0.6, sail or tent 0.2 to 0.3, jacket 0
proof: Turn it from front light to back light: it lights up, and the shadow of the pole shows through
not: Thick or lined cloth. Also needs a strong light behind it and working shadows
cost: low

## Rain on glass
also: raindrops on window, droplets, condensation, windscreen rain, water trails
wrong: it rains and the window stays dry; drops on the glass look like bubbles; all drops run down at the same speed
do: Small drops stand still, big ones run in jerks, swallow others and leave a trail that breaks up into beads. Each drop shows the lamps behind it upside down
unreal: In the material: two layers of cells with their own time, `UMaterialExpressionFrac` for the way down, bumps only where a drop is. Near the camera only
start: drops 1 to 4 mm, one in ten runs, in jerks of 2 to 10 cm
proof: Film ten seconds against a street lamp: no repeat, no two trails alike
not: Glass below a deep roof, or seen from more than 5 m. A slight blur is enough
cost: low
