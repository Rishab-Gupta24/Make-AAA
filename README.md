# Make-AAA

A plugin for [Claude Code](https://code.claude.com) that teaches it to make **complete games from scratch,** the way good studios work: plan first, test the risky parts, make it fun in grey blocks, make it beautiful, then finish it. For any genre and any engine, with extra notes for Unreal.

## Install

In Claude Code:

```
/plugin marketplace add Rishab-Gupta24/Make-AAA
/plugin install make-aaa@make-aaa
```

Start a new session in an empty folder, or in your game's folder, and say what you want:

> Make me a small game about a lighthouse keeper. Build it for me.

> I want to make a third-person action game in Unreal. Let's work together.

> Continue.

## It starts by itself

- **In a game project** Claude is told at the start of each session which stage you are in and what comes next. "Continue" is enough.
- **In an empty folder** it knows what to do when you ask for a game.
- **Anywhere else** it stays silent.

You can also call the lead skill yourself: `/make-aaa:make-game`.

## How a game gets made

| Stage | Result |
| :--- | :--- |
| 0 Plan | One page for a small game, ten short files for a big one |
| 1 Tests | The riskiest things tried once, on your computer |
| 2 Core room | The main action, in grey blocks, until it is fun |
| 3 First piece in grey | One level or chapter from start to end |
| 4 First piece finished | The same piece at final quality |
| 5 and 6 | The way to make more, then the rest |
| 7 Finish and release | Menus, settings, saving, ending, build, store page |

You choose how to work. **Together:** Claude stops at every gate. **Build it for me:** Claude decides, writes down why, and stops only when something needs you. In both, it asks before downloading, buying, publishing or deleting.

## What to expect

- A **small game** aims to be playable in the first session.
- A **large game** takes many sessions. The plan files remember everything between them.
- One person with Claude can reach a high standard in a **small space.** Not the size of a studio's game, and Claude will say so.
- Claude can't hear sound or feel a controller. It will ask you to.

## The skills

| Skill | Helps with |
| :--- | :--- |
| `make-aaa` | **Type `/make-aaa` and your idea in one line.** Claude becomes writer, director, designer and developer in turn |
| `imagine` | Stepping inside a character at one moment, and designing from what is felt there |
| `character-creator` | Our own free character creator: body, face sculpting, wrinkles, scars, expressions, rigged model |
| `places` | Building any scene in eight steps, from model to picture finish, with a mood |
| `make-game` | Leads the whole job. Engine choice, what each genre needs, templates, the list for a finished game |
| `production` | Stages, gates, decisions, staying on course |
| `game-design` | Studying other games, loop, difficulty, bosses, levels, open worlds |
| `story-and-dialogue` | Story, people, scenes, lines that don't sound false |
| `game-code` | Structure, enemies, level flow, saving, tests |
| `game-ui` | Screen, menus, settings, teaching, accessibility |
| `action-feel` | Attacks, shots and jumps that feel heavy and quick |
| `animation-from-footage` | Studying real movement frame by frame, weight, armour |
| `characters` | People, clothes, armour, weapons |
| `worlds` | Land, buildings, light |
| `surfaces` | Footsteps, mud, water, tracks, bending grass |
| `vehicles` | Cars, carts, boats, aircraft, mounts |
| `integration` | Joining all parts without chaos: contract, order, checks |
| `cinematics` | Shot lists, timing, lenses, skipping safely |
| `game-audio` | Sound, music, voices |
| `assets` | Making, finding and importing, licences |
| `performance` | Budgets and a speed test you can repeat |
| `playtest` | Bots, pictures, measurements, tests with people |
| `release` | Freeze, bugs, builds, store page, updates |
| `unreal-notes` | Practical traps in Unreal 5 |

Claude picks the right one by itself.

## Small tools

Python 3 is needed. All but the first and the last also need `numpy` or `Pillow`, and the video tools need `ffmpeg`. Without them, Claude does the same work by hand.

| Script | Does |
| :--- | :--- |
| `character-creator/scripts/creator.py` | Opens the character creator, or makes pictures and a model from a recipe. Needs Chrome or Edge |
| `make-game/scripts/new_project.py` | Puts the plan files into your project. Never overwrites |
| `animation-from-footage/scripts/fast_moments.py` | Finds the fast moments in a video |
| `animation-from-footage/scripts/strip.py` | Puts every frame of a move on one sheet |
| `playtest/scripts/contact_sheet.py` | Joins screenshots |
| `playtest/scripts/feet.py` | Measures sliding feet |
| `performance/scripts/unreal_csv_report.py` | Compares an Unreal profile with your limits |

## What runs on your computer

One small script at the start of a session, [hooks/session-start.sh](hooks/session-start.sh). It only reads: is this a game project, and what does its plan say? It sends nothing anywhere. On Windows it uses Git Bash, which comes with Git.

## Not included

No game assets, footage, engine files or music. The numbers in the guides are starting points: play, then change them. Check prices, licences and shop rules yourself, because they change.

## Thanks

The character creator stands on the [MakeHuman](https://static.makehumancommunity.org/) body, shapes, skeleton and skins, all CC0, with expressions by Mika Suominen, also CC0. [Humanoit](https://github.com/azakhary/humanoit) by Avetis Zakharyan (MIT) was the inspiration. None of its code or data is included.

## Licence

MIT. See [LICENSE](LICENSE). The games you make are yours.
