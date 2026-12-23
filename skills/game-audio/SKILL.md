---
name: game-audio
description: Guides sound effects, ambience, adaptive music, voices, mixing and sound licences for games. Use when adding, sourcing, layering, mixing or checking any game sound or music, or when hits, footsteps or places sound thin, repetitive or muddy.
---

# Sound, music, voices

**You cannot hear.** You can build, layer and measure. The person listens and decides. Say so, and ask for a listening pass at every gate.

## Effects

1. Watch the grey game and list everything that needs a sound.
2. Start from real recordings. Build important sounds from four layers:

| Layer | What |
| :--- | :--- |
| Click, first 0.05 s | Exactly on the contact |
| Body, 200 to 2,000 Hz | Says what the material is |
| Weight, 40 to 120 Hz | You feel it |
| Tail | Lets it end naturally |

3. Cut the lows (below 80 to 120 Hz) from every layer except the weight. Peaks at −1 dB at most.
4. 4 to 6 versions of anything repeated, with small random changes: pitch 3%, volume 1.5 dB.
5. 48 kHz WAV. One channel in the world, two for surroundings and menus.

## Music

- Two or three signature instruments for the whole game.
- A theme of 4 to 8 notes that works slow and sad, and fast and hard.
- **Layers** of the same length and speed for changing danger. **Sections** that change on the next bar for big turns.
- Silence. After a minute or two, let the place speak.

## Voices

One page per role with contrasting test lines. Give the actor a reason, not a feeling. Three takes. Listen to the whole cast with eyes closed. Never imitate a real person without written permission.

## In the game

- Full volume near, silence at a set distance, high tones fading first.
- Behind a wall: 6 to 12 dB quieter and dull.
- Each kind of space has its own echo.
- Separate groups with sliders: voices, action, surroundings, music.
- Speech lowers music and surroundings by 3 to 6 dB.
- Around −23 LUFS for the whole mix is a common console target. Check the platform's present rule.
- Limit how many sounds play at once. Stream long files.

## Licences

**Read the licence page on the day of the download.** Terms change, and one site can mix many licences.

- CC0: free to use. CC-BY: with credit. Anything "non-commercial" or "personal use": not in a game that is sold.
- Before a file enters the project it gets a line in `CREDITS.md`: file, link, licence, credit text, date. No line, no use.
- Ask before downloading large packs or spending credits on generated sound.

## Test

Five minutes with the screen off. You should know the ground under your feet, where the danger is, whether the action worked, and when it is over.

**Run the game once with real sound after every audio change.** Automated tests are often silent, and crashes hide there.
