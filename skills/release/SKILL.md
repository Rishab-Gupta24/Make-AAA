---
name: release
description: Finishes a game and gets it to players, including scope freeze, bug sorting, release builds, testing on a clean computer, store page, trailer, version numbers, updates and saves. Use when a game is nearly done, when making a build to share, when preparing a store page or demo, or when a project is stuck at ninety percent.
---

# Finish and release

The last tenth takes a third of the time. Plan for it.

## 1. Freeze, in this order

1. **No new features.** From now on ideas go to the list for later.
2. **No new content.**
3. **No new text,** so translation and recordings can be finished.
4. **Only repairs** with a clear reason, each one tested.

## 2. Sort the bugs

| Class | Means | Then |
| :--- | :--- | :--- |
| A | Crash, lost save, can't go on | Blocks the release |
| B | Everyone sees it, or it feels unfair | Fix |
| C | Rare or small | Fix if safe |
| D | Only you know it is there | Leave it |

Each has: what happened, how to make it happen, build number, picture. Look for causes, not signs: ten bugs often share one.

## 3. The checklist

Go through `${CLAUDE_PLUGIN_ROOT}/skills/make-game/references/finished-game.md`, in the release build.

## 4. The build

- **One written command** makes it, from a clean copy of the project.
- Version number in the title or settings, and in the log.
- Remove test keys, consoles, maps nobody can reach, and private paths. Search the build for names and keys.
- Start it on a computer, or a fresh user account, that has never had the engine. Missing system files show up only there.
- Start it from a folder with spaces and foreign letters in the name, without internet, and with a full disk.
- Keep each released build and its symbols, so crash reports can be read.

Unsigned programs can show a warning when people open them. Tell the person, and let them decide about a certificate. Never tell players to switch off their protection.

## 5. People

Three strangers play it to the end, on their own computers. You watch and say nothing. Then fix what stopped them, and ask three others.

## 6. The page

- **First sentence:** who you are and what you do. No history of the world.
- **First picture and first three seconds of the trailer:** the game being played.
- 5 to 8 pictures, each showing something different. No menus.
- Trailer of 45 to 75 seconds: what you do, how it grows, what makes it yours, name and date.
- True words only. No invented quotes, prizes or numbers.
- Languages, controller support, needed computer, age rating.

Shops have their own rules: fees, waiting times, how long the page must be public first, whether AI-made content must be declared. **Read the present rules,** and start weeks before.

**The person makes the account, signs, pays and presses the button.** You prepare everything and ask before anything becomes public.

## 7. The day, and after

- Release early in the week, with days free afterwards.
- A list of known problems and a place to report new ones.
- First update: crashes and lost saves only.
- **Never break saves.** Load saves from every released version before each update.
- Then look back: what took longest, what players loved, what to do differently. Write it into the plan for the next game.
