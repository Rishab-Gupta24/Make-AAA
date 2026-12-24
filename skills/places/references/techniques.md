# Nine techniques, and when each is worth it

Take the cheapest one that does the job. Measure before and after.

| Technique | Step | What it gives | Start small | Watch out |
| :--- | :--- | :--- | :--- | :--- |
| **Procedural architecture** | 1 Model | Walls, roofs, stairs, whole streets from rules: width, height, age | One house from ten numbers, then vary the numbers | Same rule everywhere looks like a machine. Break it by hand at the places players stop |
| **Instanced foliage** | 1 Model | Thousands of plants for the price of a few | 3 to 5 kinds, random turn and size, in clumps, none on paths | Overlapping leaves cost more than triangles. No shadows from grass far away |
| **World dressing** | 1 to 3 | Proof that someone lives here: tools, laundry, crumbs, tracks | Ask of every place: who was here an hour ago, and what did they leave? | Clutter in groups with empty space between. Nothing small in the way of feet |
| **Flow maps + mist** | 4, 6 | Water that runs round stones, fog that crawls along the ground | A picture whose red and green say the direction. Two copies of the ripples, half a cycle apart, blended | Keep the speed low, or the pattern stretches. Mist needs soft edges where it meets things |
| **Signed distance fields** | 1, 4, 5 | A map of how far away the nearest surface is: soft shadows, contact shadows, dirt where things meet, smooth blending of shapes, sharp letters | Unreal makes them for each model and uses them for far shadows and light | Thin things and moving people are missing in them |
| **Global illumination** | 5 Light | Light that bounces: a red wall warms the floor | Calculated live if time of day or walls change. Baked beforehand if not: far cheaper | Dark rooms get noisy. Clean colours matter: too dark a surface swallows all bounce |
| **God rays** | 5, 6 | Beams through a window, trees, dust | Only where a strong light meets a dark room with a little fog | One per picture. They need something that blocks part of the light |
| **Volumetric clouds** | 5, 6 | A sky with depth, moving shadows on land | A good painted or photographed sky is enough if nobody flies and time stands still | Among the most expensive things there are. Low quality plus a slow drift is often enough |
| **Cinematic finish** | 8 | Exposure, colour, glow, a little grain and vignette, depth of field in scenes | See the table in the skill | Never during play what belongs in films: strong blur, black bars, heavy grain |

**Order when time is short:** world dressing, light with one strong idea, fog, finish. These four change a picture most for the least cost.
