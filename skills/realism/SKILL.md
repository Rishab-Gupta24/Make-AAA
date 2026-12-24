---
name: realism
description: Trains the eye to tell what looks real from what looks like a game, with a blind comparison against real photos, a list of giveaways and their weight, and a memory of what the owner called fake. Use before calling any picture, person, place or scene realistic, finished or AAA, when someone says it looks fake, plastic, gameish or cheap, and in every test of how a game looks.
---

# Real, or a game?

**A picture you know is yours looks better to you than it is.** You also see the mood you intended instead of what is there. And judges like you are good at comparing and bad at giving marks. So:

- **Never judge a picture alone.** Always beside real photos of the same thing in similar light, without knowing which is which.
- **"Gameish" until shown otherwise.** Realistic is a result of the test, not a feeling.
- **Beautiful isn't real.** Rain, darkness, blur, fog and warm lamps make a mood. They also hide faults. Judge a person with these switched off once.
- **The one who built it doesn't judge it.** This matters most. In our trials fresh judges told every made picture from every photo, with this guide and without it. The eye is there. What fails is that nobody fresh is asked, or that the answer isn't acted on.

## The test

1. **References.** For each kind of picture in the game two or three real photos or film stills, and one from a current big game. Same subject, distance and light: night beside night, rain beside rain, empty beside empty. The director collects them once in `docs/refs`, not in the game and not published.
2. **Mix them.** Our pictures without subtitles, names, watermarks and menus, and not the same place twice: those give the answer away before anyone has looked. `python "${CLAUDE_SKILL_DIR}/scripts/eye.py" blind <our pictures> --with <photos> --out captures/blind`. It brings all to the same size, removes names, shuffles, and puts the answers into a separate file. Don't open that file before step 5.
3. **Far first.** Look at `sheet.jpg`. For each letter within a moment: photo or made? This is what a player sees.
4. **Then near.** `eye.py crops <picture>` cuts out large pieces. Go through the zones below, always in this order. Write for each letter: *made* or *photo*, how sure (50 to 100%), and **the three strongest reasons with their place** in the picture. For photos too: what would you wrongly suspect?
5. **Solve it.** `eye.py score <answers>`. Ours recognised with a true reason? That reason is the fault.
6. **From the fault to the word:** `make-aaa:keywords`. Repair, same camera, blind again with new letters.

**All recognised at first sight?** Then one thing gave them all away, usually the faces. Test again without it (empty places alone, bodies alone), or the other faults stay hidden behind it.

Nobody can judge blind what they made themselves. Give the folder to a fresh helper who knows nothing but these steps.

## Where to look, in this order

| | Zone | Gives it away at once 🔴 | Noticed on a second look 🟠 |
| :--- | :--- | :--- | :--- |
| 1 | **Eyes, face** | Skin of one colour and one shine. Hair as a cap, hard line at the forehead. Brows, beard or wrinkles painted on. White, dry, staring eyes | Left equals right. No pores beside a lamp. Face without a thought |
| 2 | **Hands, neck, ears** | Fingers like sausages or stuck together. Holding without touching | Neck without tendons, ears without glow against light |
| 3 | **Clothes** | Skin-tight or like cardboard. No edge, no thickness | Same cloth everywhere, no crease at elbow and knee |
| 4 | **Where things touch** | Foot, wheel, post or house without a dark contact. Something floats or cuts through | Clean line between wall and ground |
| 5 | **Surfaces** | One shine for all. A repeat you can point at. Stones or bricks of wrong size | Too new, dirt without a cause, sharp beside blurry |
| 6 | **Edges and outlines** | Straight lines with corners where life is round. Paper-thin leaves, fences, roofs | Every edge knife-sharp |
| 7 | **Light** | Light without a source. Shade evenly grey. Lamp that lights nothing | Black shade close to a strong lamp. All of one warmth. Shadow with the same softness everywhere |
| 8 | **Air, rain, distance** | Rain as white lines of one length and angle over everything. Far as strong as near. World ends | Fog as an even veil, glow around everything |
| 9 | **Plants, life** | Leaves like paper, one tree many times, tufts alone on bare ground. Empty, straight, clean, symmetrical | Nobody has been here |
| 10 | **Camera** | Faces wide, floating, everything sharp, or blur to hide something | Colours stronger than in any photo |
| 11 | **In motion** (strip or video, never one picture) | Feet slide, body snaps, everyone the same | Everything moves at the same moment, cloth and hair stuck |

Details, false alarms and what to do for each zone: `${CLAUDE_SKILL_DIR}/references/giveaways.md`. Read it before the first judgement of a game.

## The verdict

| Word | Only when |
| :--- | :--- |
| **Photo** | A fresh, blind judge can't pick it out better than by guessing, over at least six pictures |
| **Big game** | No 🔴, at most two 🟠, and beside the picture of a big game nobody chooses the other for its realism |
| **Gameish** | At least one 🔴, or three 🟠. **Most pictures belong here. Say it plainly** |
| **Toy** | Three 🔴, or a 🔴 in the face of a main person |

- **Too small, dark or blurred to judge?** Write "not judged", never "fine", and ask for a nearer, lighter picture from the same place.
- **The weakest zone decides,** not the average. A wonderful street around a doll's face is a picture of a doll's face.
- A scene is as real as its worst picture, a game as its most frequent one: the player's own camera.
- Give no higher word without the reasons against it: name the three weakest places **even of the best picture.** If you find none, you haven't looked near enough.
- Only the owner's yes on their own screen makes it "realistic".

## Learn the owner's eye

Keep `docs/EYE.md`: picture, what the judge said, what the owner said, the reason in their words.

| Date | Picture | Judge | Owner | Because |
| :--- | :--- | :--- | :--- | :--- |

Read it **before** each judgement. Where the owner said fake and the judge said real, the judge was wrong: that reason moves to the top of the list for this game. After ten lines count how often you agreed. Under eight of ten: ask the owner more often, and trust yourself less.
