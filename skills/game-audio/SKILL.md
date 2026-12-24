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

## When a fight sounds thin

Go through one blow in order. Each line is its own sound with its own versions:

1. **Before:** breath or shout, cloth, the foot that is set down.
2. **Air:** the swing, lower and longer for heavy. It ends at the hit.
3. **Contact, by material:** click, body, weight. Blade on blade, on wood, on padding, on flesh are four different things.
4. **Answer:** the voice of the one who is hit, armour, the step back.
5. **After:** ring, debris, body on the ground, a short gap.

- **Voices make a battle.** 6 to 10 short efforts, 6 hurt, 3 deaths and a few calls for each voice type, at least three types. Not on every blow: about one in three. Only two people shout at once.
- **Contrast makes it loud.** Lower the surroundings and music by 3 dB for 0.2 s at a heavy hit. If everything is loud, nothing is.
- Enemies outside the picture are a little **louder,** from their side, with a step and a call before they attack.
- **The place never stops:** a bed of wind or room tone, plus single sounds from real points around the player every 4 to 15 s, never from nowhere. It thins out when the fight begins.
- Load all fight sounds **before** the fight. A sound loaded at the first hit makes the picture stutter.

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
