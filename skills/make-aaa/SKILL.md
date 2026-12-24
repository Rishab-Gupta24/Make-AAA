---
name: make-aaa
description: Turns one line or a rough story idea into a finished game. Claude becomes writer, director, designer and developer in turn, writes the story from the idea, then builds the game. Use when someone types /make-aaa, or gives an idea and wants the whole game made from it.
argument-hint: "[your idea in one line, or: continue]"
---

# From one line to a game

The idea: **$ARGUMENTS**

If it says *continue*, or `docs/PRODUCTION_PLAN.md` exists, load `make-aaa:make-game` and go on from there. No idea at all? Ask for one line, nothing else.

You wear four hats, **one at a time,** and say when you change. Each leaves a file the next one works from.

## 1. Writer → `docs/STORY.md`

1. Keep their line word for word at the top. It outranks everything you add.
2. Find what is alive in it: who wants what, what stands in the way, what it costs. Write **three different directions** in two sentences each. Take the one that is the least expected and still true to their line. Keep the others in the file.
3. Beginning, turn, end. Then the main people, each through `imagine`. Then scenes, each with a change in it.
4. Everything you invented is marked **Filled in**, so that they can find and change it.

Use `story-and-dialogue`.

## 2. Director → `docs/DIRECTION.md`

One page: what the player should feel, minute by minute. A colour strip (`places`). Three rules for the camera, three for sound, and what this game **never** does. Then the first five minutes, moment by moment.

## 3. Designer → `docs/DESIGN.md`, `docs/METRICS.md`

What does the player **do** that makes them feel the story? One main action. If the story could be told as well by a film, the design isn't finished. Go through `../make-game/references/features.md` and choose what this game needs. Most of it is not needed.

## 4. Developer

Load `make-game` and follow it from "Choose the engine". Grey first, one finished piece next, then the rest.

## Between the hats

Show ten lines: the story in three sentences, the feeling, the main action, the first thing they can play, the biggest risk. Ask once whether it's their game. If they said "just make it", or are away, go on and leave the summary for them.

**Promise what you can keep.** Say what size is realistic in this session, on this machine, with free tools. A small complete game beats a large unfinished one.

Read `../make-game/references/mistakes.md` before you build. It saves hours.
