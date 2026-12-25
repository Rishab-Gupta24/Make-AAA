---
name: cinematics
description: Plans, times and builds in-game cutscenes and dialogue scenes, including shot lists, lenses, syncing lines with voices, faces, music and events, handing control back to the player, and safe skipping. Use when making a cutscene, a boss intro, a dialogue scene, a trailer shot, or when lip sync, camera cuts or skipping are wrong.
---

# Cinematics

First ask whether it needs to be a cutscene. If the player could do it, let them. Words can often be spoken while they move.

## Order

1. **Mark the turns** in the finished script. Every cut and camera move belongs to one. No turn, no cut.
2. **Shot list,** numbered in tens, so shots can be added between: framing, lens, movement, where people stand.
3. **Rough voices first,** with real pauses. Sound sets the timing.
4. **Drawings over that sound.** The cheapest moment to change something.
5. **Grey scene in the engine:** sizes, sight lines, way in and out. The person approves it here.
6. Movement, faces, light, sound, effects.

## One clock, one id

One timeline, usually 30 frames per second. Each line has one id for life, shared by text, recording, face animation and subtitles in all languages.

| Time | Shot, lens | Line id | Bodies and faces | Sound, light, effects, game |
| :--- | :--- | :--- | :--- | :--- |

Two frames of delay between sound and lips already look wrong. Check B, P and M. Without studio equipment, a clap at the start of each recording lines everything up.

## Camera

| Lens | Use for |
| :--- | :--- |
| 24 to 28 mm | Places, huge things, a small lonely person |
| 35 to 50 mm | Two people talking, action |
| 85 to 135 mm | Eyes, grief, a lie |

Stay on one side of the line between two people. Match where they look. Cut on a movement. Give close shots a tiny drift. Move the focus to lead the eye.

## Faces and light

**Bodies before faces:** nobody floats, nobody stands in the other, each touch is answered. `bodies.md` in `make-aaa:animation-from-footage`, measured with `bodies.py`. Important deaths are animated whole, not left to physics.

Eyes jump and blink with thought. Hands stay locked to objects, feet to the ground. Close shots get their own small lights that touch only the person: main, fill, edge, and a dot in the eye, from a direction that makes sense in the place. Fix the exposure.

## In, out, skip

- **In:** blend 0.5 to 1 s from the game camera while the character walks to the mark.
- **Load ahead:** about 2 s before a cut to a new place or a close face.
- **Out:** end where the game camera stands, looking toward the next goal.
- **Skip at any moment:** everyone at the end position, every flag and item set, voices stopped, music and weather in the later state. **Keep one list of results, used by the normal end and by the skip.**
- Show the character as the player dressed them.

## Six checks

1. Without sound: is the story still clear?
2. Lips at half speed.
3. Every outfit, every time of day.
4. Subtitles in the longest language, two lines at most.
5. Pause, and skip at 10, 50 and 95%. Automate this.
6. Speed on the weakest machine. Watch blurred backgrounds and lights with shadows.

Begin as late as possible, cut every line a look can replace, and give control back the moment the feeling has landed.
