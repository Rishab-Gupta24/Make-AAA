---
name: game-ui
description: Designs and builds a game's screen display, menus, settings, first-minute teaching and accessibility for keyboard, mouse, controller and touch. Use when making a HUD, title screen, pause menu, settings, inventory, tutorial, subtitles or button prompts, or when a game's screen is crowded, hard to read or can't be used with a controller.
---

# Screens, menus, teaching

## During play

Ask of every element: **what does the player decide with it?** No answer, no element.

1. First try to show it in the world: a limping enemy, a cracked shield, a darker lamp.
2. Then show it only when it changes or matters.
3. Only then keep it on screen, always in the same corner.

- The middle belongs to the game.
- Health and danger are read from the corner of the eye: big shape, strong contrast, a short movement when they change.
- Never colour alone. Add shape, place or sound.
- One family of shapes, two typefaces at most, one accent colour. It comes from the game's world, not from a template.
- Leave 5% free on every edge.

## Text

- At 1080p at least 24 pixels for anything that must be read, 28 or more for subtitles. Look at it from two metres away.
- Subtitles: two lines, about 40 characters each, speaker's name when it isn't clear, a dark band behind as an option.
- Leave a third more room for other languages. No text inside pictures. All text in one table.

## Menus

```
Title     Continue (first, if there is a save) · New game · Settings · Credits · Quit
Pause     Resume · Settings · Restart from checkpoint · Title
Settings  Sound · Picture · Controls · Language and text · Help
```

- **Everything works with only a controller, and with only a keyboard.** There is always one clearly marked choice. Back always goes back.
- Show the buttons of the device used last, and switch at once.
- Reopen a menu where it was left.
- Ask before losing progress, and only then.
- Answer every press within a tenth of a second with movement and sound.
- Settings work at once, and are saved.

**Settings people expect:** four volumes, screen mode and size, quality, camera speed and direction, remapping, vibration, camera shake off, subtitles with size, hold or press, colour help.

## The first minute

- Teach **one thing at a time, at the moment it is needed,** in a place where failing costs nothing.
- Order: see it, do it safely, need it, combine it.
- Show the prompt until it was done twice, then never again. If the player fails several times, show it again.
- No wall of text. No taking away the controls to explain them.
- Test: someone new, and you say nothing.

## Prompts

A list of keys in the corner says "unfinished" more clearly than any missing texture.

- **A picture of the button** for the device used last, changed at once when the player picks up another. Show what they have mapped, never what you had in mind. Free button pictures: Kenney's input prompts were CC0 when last looked at, check the page.
- **Button, then one verb:** `[Space] Dodge`. Four words at most. A reason only if it isn't clear: "Heavy strike, while they recover".
- **At the moment it helps:** the dodge when the first blow is coming, slowed down once if it has to be. Never before the player can use it.
- **Near the action,** beside the player or the thing, always at the same height, never over an enemy.
- One at a time. In within 0.15 s, out as soon as it was done, gone after two successes. Back again after three failures.
- **Type:** one readable family, two weights, the size from the *Text* part, enough space around, a quiet dark band behind. Numbers and signs from the same family. Test on snow and at night.
- The same teaching is in the world too: a dummy with cuts at the right height, an enemy who shows the move first.

## For more people

Cheap and valued: remapping, subtitles, text size, hold or press, no fast repeated pressing, camera shake off, slower game speed, clear contrast, signs in sound **and** picture. Ask people who need them, if you can.

## Check

- [ ] Every screen used from start to end with controller only, keyboard only, and mouse
- [ ] At the smallest and widest supported screen
- [ ] In the longest language
- [ ] As a grey picture, 400 pixels wide, you still find the important thing
- [ ] Opening and closing fast, many times, breaks nothing
- [ ] In a menu the game stands still, or clearly doesn't
