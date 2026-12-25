# Relief: why a wall with a good texture still looks flat

**The test in one sentence:** put a lamp beside the wall. If nothing throws a shadow, it is a printed picture, however sharp the texture is. The same goes for a wooden post: a smooth cylinder with a photo of wood round it is a pipe with wallpaper.

A real wall is uneven at three sizes, and each needs its own means:

| Size | Brick wall | Wood | Made with |
| :--- | :--- | :--- | :--- |
| **Large,** 5 to 30 cm | Plinth, window reveal, ledge, pillar, a wall that bulges | Beam ends, overlapping boards, bent post | Model it. Always |
| **Medium,** 2 to 30 mm | Joints 5 to 10 mm deep, each brick 1 to 4 mm further out or in and slightly tilted, broken corners | Gaps, cupped boards, long drying cracks, axe marks | **Real relief** near the player. This is what is missing most often |
| **Small,** under 2 mm | Creases, pores, grit | Raised grain | Bump picture (normal map) |

## Which means where

| Means | Shadow in the joints | Outline | Cost | Take it for |
| :--- | :--- | :--- | :--- | :--- |
| Colour only | None | Flat | Nothing | Never near |
| **Bumps** (normal map) | **None.** It only turns the light on the slopes | Flat | Low | From about 10 m, and small things |
| **Parallax occlusion mapping** | Yes, if its own shadow is switched on too | **Flat.** Bricks at the corner of a house are cut off straight, a post stays a smooth tube | Medium to high for each pixel it fills | Large even walls and floors at 2 to 10 m, seen at an angle, without a visible edge |
| **Real shape** (Nanite, or Nanite displacement) | Yes | **Uneven** | Memory, little for each pixel | Corners, posts, beams, reveals, everything within 5 m or in side light |

Measured, same wall, lamp and camera, close to a lamp at the side: joints that lie in clear shadow covered 5% of the picture with colour only, 11% with bumps, **21% with real shape.** With bumps the bricks look round, but none throws a shadow on the joint beside it.

**Usual mix for a house:** real shape for ground floor, corners, posts and frames. Parallax for the wide wall between. Bumps from the second floor up. All three from **the same height picture,** or the change is seen.

## Make it

```
python "${CLAUDE_SKILL_DIR}/scripts/relief.py" brick   art/relief/wall --age .6      also: plaster, boards, timber
blender -b --factory-startup -P "${CLAUDE_SKILL_DIR}/scripts/relief_mesh.py" -- wall art/relief/wall wall.glb --w 2.7 --h 2.7
blender -b --factory-startup -P "${CLAUDE_SKILL_DIR}/scripts/relief_mesh.py" -- post art/relief/post post.glb --w .2 --h 2.6
```

The first makes height, bumps, colour and shine from one height with real millimetres, seamless, about 20 seconds each. The second turns it into shape, with bricks that run round the corner. A photo texture from `make-aaa:assets` has no height of its own that fits: use its colour on top only if joints lie on joints.

**In Unreal**

- **Shape:** import the piece, Nanite on. Many copies of three or four pieces, turned and mirrored, instead of one large wall.
- **Displacement in the material:** `r.Nanite.Tessellation=1`, `bEnableTessellation`, height into Displacement, size from the `.json` (`depth_m`, middle from `middle`). Measure it, it isn't free.
- **Parallax:** material function `ParallaxOcclusionMapping`. Height ratio = `depth_m / size_m`, for example 0.016 / 1.35 = 0.012. 8 to 32 steps, more at a flat angle. Fade it out by distance. Turn its shadow part on for the main lamp only.
- Bumps from `relief.py` point up as in OpenGL. For Unreal make them with `--dx`, or switch green on import.

## Age has reasons

- **Bricks:** edges break where people, carts and frost reach, most up to 1 m and at corners. Joints wash out under a leaking gutter. Some bricks are burnt dark. Lime runs down white.
- **Plaster:** falls off at the bottom (damp), at corners (knocks) and below windows (water), not evenly over the wall.
- **Wood:** posts split lengthwise, one or two long cracks, not many small ones. Soft grain wears away, hard grain stands. Ends split most. Polished where hands go, grey where rain hits.
- **Then light it from the side.** A lamp straight in front wipes out all relief, even real relief. Lamps on walls belong 10 to 50 cm from the wall.

## Right when

- [ ] Without colour (grey material) one still knows: brick, boards, hewn post
- [ ] Beside a lamp every joint has a dark and a bright side
- [ ] Along the corner of the house, against the light, the line is uneven
- [ ] No two neighbouring bricks at the same height, but no brick looks as if it falls out
- [ ] A repeat can't be found within ten seconds
- [ ] Speed measured at the worst wall, with and without

**Not the answer:** glass fronts, fresh smooth plaster, painted metal. They need reflections and dents, not relief. And relief everywhere at full strength looks like a rock wall in a theme park: 16 mm is a lot for brick.
