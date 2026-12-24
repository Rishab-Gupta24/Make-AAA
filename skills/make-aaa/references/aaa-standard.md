# The standard: AAA

**AAA here means realistic and hard to make.** **When someone asks to build a AAA game, it must be realistic,** however small it is. Without a wish to build, only help them think. Simple shapes, cartoon looks and "stylised" are never chosen to make the work easier. Grey blocks are a stage on the way. They are never shown as a result.

How to reach it with one computer: **small and complete, not large and thin.** Ten excellent minutes in two places with one hero, two kinds of enemy and one boss. When something doesn't reach the bar, cut the amount, not the quality.

## The bar

Put a picture from a current big game and a real photograph beside each of yours, same kind of place, same light. The tester does that, not the one who built it, and **blind:** `make-aaa:realism`. For each row that fails, `make-aaa:keywords` has the words that repair it.

| | At the bar when | Usually fails because |
| :--- | :--- | :--- |
| **People** | A close face holds for five seconds: skin with pores and light in it, wet eyes that look at something, single hairs at the hairline, breath | Skin like plastic, dead eyes, hair like a helmet |
| **Clothes** | They have thickness, seams and wear, and move after the body | Painted on, or stiff |
| **Movement** | Start, stop, turn, stairs, being hit: weight goes over the foot, nothing slides, nobody snaps | A few clips and hard changes between them |
| **Acting** | With the sound off you know what each person wants | People stand and talk |
| **Materials** | Colour switched off, you still tell cloth, skin, concrete, metal, wood. Scratches, dirt and damp have causes | One roughness for everything |
| **Place** | Someone lived here yesterday. Large, medium and small things, near, middle and far | Empty rooms, straight edges, repeats |
| **Light** | Every light has a source. Bounce, contact shadows, haze, one thing that leads | Even brightness, black holes, everything glowing |
| **Camera** | Like a real one: a lens, weight, focus, a height for a reason | Floating, too wide, cuts without cause |
| **Impact** | `playtest`, nine weak spots, all red and orange ones closed | Numbers on paper |
| **Sound** | Layers, a place that breathes, real voices or none | Single sounds, robot voices |
| **Smooth** | The limit holds in a real session, in the worst place, on the owner's computer | Measured off screen |

## The way there, in this order

1. **Reference board:** for each row above two pictures or clips, real ones first. Written into `DIRECTION.md` with links.
2. **The hero shot. Nothing else is built before it passes.** One finished person, in finished clothes, in one finished corner of the game, in the game's light: standing, breathing, walking, turning, one attack and one close-up. **The owner sees it running on their own screen and says yes.** If it can't be reached, you find out in week one instead of after the whole game.
3. **One complete minute** at that quality, with sound, played by the owner.
4. Only then the rest, one piece at a time, each at the same bar. Never "we make it pretty later" for the whole game.

## Don't model by hand what the best already give away

Realism comes from scanned, captured and measured things. Generated or hand-scripted people and clips are for tests. **Check the licence page on the day, write it into `CREDITS.md`, ask before downloading or signing in.** Seen in December 2026:

| For | Look at | Notes |
| :--- | :--- | :--- |
| People | **MetaHuman,** part of Unreal | Free below a yearly revenue limit named in the licence, more can be needed above it. Needs its own core data from the Epic launcher, memory and disk. Make one at a time. Faces from recorded performance with MetaHuman Animator |
| Walking, running, climbing | Epic's **Game Animation Sample,** over 500 captured clips with motion matching | On Fab. Read which engines and uses are allowed. It moves in a way no small set of clips can |
| Fights, falls, acting | Captured clips with a clear licence, or the owner's phone video through a capture tool | Study real footage first: `animation-from-footage` |
| Clothes | Cloth simulation in the engine, from flat patterns | Only the large loose parts of people close to the camera |
| Materials, skies | Poly Haven, ambientCG (CC0), scans on Fab | Same number of pixels per metre everywhere, 512 to 1,024 for what the player comes near |
| Props, houses, plants | Scans and kits with a clear licence, joined into one look | `assets`, *One look from many sources* |
| Voices | People. Next best, a licensed voice service, chosen by ear | A bad voice ruins the best picture. Subtitles and breath alone are better |

What the owner must do themselves (sign in, accept terms, install through a launcher) comes as **one short list at the start,** not one question a day.

## In Unreal

- Full light with bounce and reflections (Lumen), very detailed models (Nanite) for places, virtual shadow maps, skin and eye materials made for people, hair strands only for close people, cards for the rest.
- Exposure by hand, a real lens (35 to 50 mm for people, 85 for faces), filmic tone, very little of everything else.
- On 8 GB of graphics memory: 1080p with the engine's upscaling, textures streamed with a fixed pool, 2K for most and 4K for the face and hands of the hero, two or three realistic people close at once. Measure in the hero shot already.
- Switch effects off one by one. Whatever nobody misses stays off.

## Be honest about it

- Say which row is **not** at the bar, with the picture beside the reference. "Close" isn't a mark.
- Lifelike faces, acting and hands are the hardest. If they fall short, use the camera like a film maker: from behind, against the light, hands, a shadow on a wall, sound without a picture. That is direction, not a trick, as long as the owner knows.
- Violence and grief gain from what isn't shown. A cut away at the right moment is stronger than the blow, and reaches the bar more easily.
