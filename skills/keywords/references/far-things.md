# Thousands of trees, and other things you pay for without seeing

A picture is slow for one of four reasons. Find out which one first (`make-aaa:performance`, "Who eats the time"), because each has another cure.

| You pay for | Sign | Cure |
| :--- | :--- | :--- |
| Things **behind** something | As slow in front of a wall as in the open | Hidden things: large closed walls, corners, doors |
| Things **outside** the picture | As slow looking at the sky | Tiles that aren't drawn when they are outside. But their **shadows** may fall into the picture: keep the shadow, not the thing |
| **Empty** parts of cards | Slow in smoke and treetops, faster at once with a smaller picture | See-through layers: cut close to the outline |
| Detail too **small** to see | Slow with a wide view, hills full of trees | Tree pictures, fewer and wider blades of grass, small things gone in the distance |

## Trees by distance

| Distance | What | Watch |
| :--- | :--- | :--- |
| Near | The real tree, leaves move | |
| Middle | Fewer leaves, but **the same share of leaf,** so the crown stays as full | A thinner crown lets the sky through: the wood gets paler |
| Far | One picture, chosen by direction | Same light as the real one: store colour, normals and depth, not a lit photo |
| Horizon | Whole edges of wood as one simple shape in haze | Never a hard line between two kinds |

## From one card to a good one

1. **One card that turns to the camera.** Cheap, and good from one side only. From above it lies there like cardboard.
2. **Close to the outline.** A palm or a bare tree fills only a small part of its square. The rest is still worked out for each tree and thrown away. Divide the square into 6 to 8 strips, each only as wide as the tree there, or a many-sided shape around it. A few more triangles are nearly free, the empty area isn't.
3. **Many sides in one sheet** (octahedral impostor). The tree is photographed from a half ball of directions, 8 × 8 to 12 × 12. While playing, the three nearest are mixed. With depth stored, each picture is shifted a little before mixing, or you see double branches.
4. **Hide the change.** Fade with a fine pattern over some metres, never by a jump. Compare height, brightness and colour of both at that distance.

What it costs: a sheet of 2,048 for each kind of tree, not for each tree. Therefore few kinds, turned and scaled differently.

What it can't: wind in the leaves (a light sway of the whole card is enough far away), somebody walking close, a tree that burns or falls.

## In Unreal 5.8

- **Nanite trees:** leaves as real shapes instead of masks, and `Shape Preservation` set to `Voxelize` on the mesh: far leaves turn into tiny blocks as small as a pixel, so the crown stays full. The project setting `r.Nanite.Foliage` is marked experimental, and people report flicker with moving leaves. Try one tree on the target machine first.
- **Without Nanite:** the plugin `ImpostorBaker` comes with the engine (experimental). It makes the sheet and the cut card and can put it in as the last detail step.
- Don't do both for the same tree.
- Unreal leaves out what is hidden or outside by itself. Check with `FreezeRendering`. In Unity this has to be set up for the scene.

**None of this has been measured by this toolkit yet.** The first forest is the test: same camera, before and after.

## Right when

- [ ] Fly from the ground over the wood and back: no cardboard, no jump
- [ ] Turn quickly by 180 degrees: nothing appears late, no shadow is missing
- [ ] Film the hill, play it backwards and forwards: no ring where the kind of tree changes
- [ ] The time for the wood was measured before and after, at a fixed picture size
