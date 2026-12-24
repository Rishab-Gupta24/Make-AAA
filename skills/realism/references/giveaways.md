# Giveaways, zone by zone

For each: what is true in life, how the fault shows, what fools you, and the word for `keywords.py`.

## 1. Face and eyes

- **Skin has at least four colours:** yellower forehead, redder nose, cheeks and ears, bluish round the mouth and under the eyes. One tone with soft shading is a doll. *(Skin zones, Subsurface scattering)*
- **Shine breaks up** at the pores and is stronger on nose, forehead, lower lip. One smooth spot is plastic, no spot is clay. *(Pores, Double shine)*
- **Shadow border on skin** is slightly red and soft, while small folds stay sharp. Grey and hard is stone. *(Subsurface scattering)*
- **Hairline:** single thin hairs, skin visible between. A closed dark edge is a cap, and white shiny stripes on it are a helmet. **Look here first, it is the fastest proof.** *(Strand hair)*
- **Painted beard, brows and wrinkles** don't change when the head turns towards the light, and have no hairs at the outline. *(Fine face hair, Moving wrinkles)*
- **Eyes:** white of the eye is never white, the upper lid throws a shadow, a wet line lies on the lower lid, both eyes reflect the same lamp. *(Living eyes, Gaze)*
- **Sameness:** cover one half of the face. If the other half is its mirror, it is made. Do several people share one face? *(Asymmetry)*
- **False alarm:** make-up, flash photos and phone filters smooth real skin too. Look at the hairline and the wet line of the eye then.

## 2. Hands, neck, ears

- Nails, tendons, folds over the joints, redder knuckles. Fingers curl differently, never in one row.
- At the grip skin is pressed flat and gets lighter. A gap or cutting through is a fault. *(Contact that fits)*
- Ears are thin and glow red against strong light. The neck leans forward.
- **False alarm:** motion blur, gloves.

## 3. Clothes

- Hem, cuff and collar have thickness and throw their own shadow onto the body. *(Layers of clothing)*
- Folds start where cloth is pulled: armpit, elbow, crotch, knee. Painted folds don't cast shadows.
- Leather shines, cotton doesn't. All alike is rubber. *(Cloth sheen)*
- A jumper that looks like body paint, with muscles showing through: tight cloth without its own shape. *(Cloth simulation)*

## 4. Contact

- Under each shoe a dark line, thin at the edge, no light through it. *(Contact shadows, Foot locking)*
- Where wall meets ground: dirt, weeds, small stones, damp. *(Ground that meets things, Cavity dirt)*
- **False alarm:** on a cloudy day contact shadows are soft and pale. They are still there.

## 5. Surfaces

- Turn colour off. Can you still name cloth, skin, metal, concrete? If not, the shine is one number. *(Roughness breakup noise, Metal or not)*
- Count bricks to the height of a door: about 27 to 30 courses in many countries. Cobbles 9 to 20 cm. Large errors make a toy. *(Texel density, True scale)*
- Look for one striking stain. Do you find it a second time? *(Macro variation noise, Texture bombing)*
- **Rain and night:** wet ground shows lamps as long, broken streaks towards you. Smooth like lacquer or without any streak is wrong. *(Wetness, Puddles)*
- **Ground from close by:** relief like melted wax, soft stones beside sharp ones, jagged lit edges. Real mud has grains down to the smallest size and wet points of light. *(Texel density, Displacement, Wetness)*
- **Too soft all over:** `eye.py numbers`. In our trial the surfaces of five game pictures had two to ten times less fine structure than photos of similar places. *(Detail normal, Texel density)*
- **False alarm:** new buildings, showrooms and studio photos are truly clean and even.

## 6. Edges

- Zoom to twice the size on a corner against light: a thin bright line, slightly uneven. A corner without it was made. *(Bevelled edges)*
- Fences and wires are round, sag, and vary in thickness. *(Nothing straight)*
- Rock, tree or head with corners in the outline. *(High detail models)*

## 7. Light

People are bad at finding wrong shadows by feeling. **Check it step by step:**

1. Point at every light source. Does each bright place have one?
2. Draw a line from two shadows back through their objects. Do they meet at the lamp?
3. Is the ground bright under each lamp, and darker two steps away? *(Physical light)*
4. Is there colour of the neighbour in the shade? *(Global illumination)*
5. Is the shadow sharp near and soft far away? *(Soft shadows)*
6. Do things at the back and at the front lie in the same light, or does a person look stuck on?

- **False alarm:** cameras turn deep shade fully black at night, and film does it on purpose. It is only a fault where a lamp stands near and the wall beside it should send light back.
- **False alarm:** real street lamps give hard, ugly, orange light with black shade. Ugly isn't fake.

## 8. Air

- Haze grows with distance. An even grey veil over the near things too is a filter. *(Aerial perspective, Volumetric fog)*
- Rain and snow are seen against lamps and dark, not as equal white lines over the whole picture. **Lines of one length, one angle and one brightness are a very quick giveaway.** *(Rain)*
- Glow round everything bright. *(Restrained bloom)*

## 9. Life

- **Plants:** leaves have thickness and let light through, no two trees are equal, and between tufts lie litter, dry stalks and roots. *(Leaf light, Wind, Ground that meets things)*
- **People in the background** stand in the light of the room and throw a shadow in it, or they look cut out. *(Global illumination, Contact shadows)*
- Name three traces of people. Can't? *(Set dressing)*
- Lay a straight line along kerb, shelf, fence. Hardly anything real follows it exactly. *(Nothing straight)*
- What do you see in the windows, at the end of the street, over the roofs? *(Parallax, Far layers)*

## 10. Camera

- Would a person with a camera stand there? With which lens? *(Lens, Camera weight)*
- Strong colours: most street photos are duller than you remember. Neon, coloured lamps and edited photos are the exception, so this alone proves nothing. *(Colour grade, True albedo)*
- **Strong blur, black bars, grain, rain in front of the lens: take one picture without them** and judge that one.

## 11. Motion

- Strip of 12 pictures from one second. Weight over the foot that carries? *(Weight shift)*
- Line through one hand: smooth curve, no corner. *(Inertialization)*
- Stop, turn, start: these three show more than walking. *(Motion matching)*
- After a sudden stop: what swings on? *(Overlap, Cloth simulation)*

## When several things are wrong

Repair in the order in which a player notices them: **face, movement, contact, light, surface, edges, distance, finish.** At most three words for one round, or nobody knows what helped. No finish before the first five are clear: grain over a doll is a doll with grain.
