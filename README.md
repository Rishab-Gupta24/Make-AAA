# Make-AAA

A game studio inside [Claude Code](https://code.claude.com). You bring one idea. A **director** turns it into a vision and shares it with a **writer,** a **designer** and a **developer,** who work at the same time. A **tester** plays every build like a stranger and sends back what to fix. You play, and say what you think.

**The standard is AAA: realistic, and hard to make.** Small games in length, never in quality. One finished person in one finished place comes first, on your screen, and only when you say yes the rest is built. ([The bar](skills/make-aaa/references/aaa-standard.md))

**Ask it to build a AAA game, and the game must be realistic. Ask anything else, and it only helps you think:** story, rules, size, what is hard. It builds nothing until you say "build it".

It works the way good studios do: plan first, try the risky parts, make it fun in grey blocks, make it beautiful, then finish it. For any genre and any engine, with extra help for Unreal and the web.

## Install

In Claude Code:

```
/plugin marketplace add Rishab-Gupta24/Make-AAA
/plugin install make-aaa@make-aaa
```

Start a new session in an empty folder, or in your game's folder, and say what you want:

> /make-aaa a lighthouse keeper who must not let the light go out

> Build a small AAA game about a lighthouse keeper. You can use Unreal on my laptop.

> I have an idea for a game about a lighthouse keeper. What do you think? *(only thinking, nothing is built)*

> Continue.

## It starts by itself

- **In a game project** Claude is told at the start of each session which stage you are in and what comes next. "Continue" is enough.
- **In an empty folder** it knows what to do when you ask for a game.
- **Anywhere else** it stays silent.

You can also call the lead skill yourself: `/make-aaa:make-game`.

## The studio

| Role | Does |
| :--- | :--- |
| Director: Claude itself, talking to you | Vision, decisions, joining the parts |
| `writer` | Story, people, every line |
| `designer` | Rules, numbers, levels, enemies |
| `developer` | The running game |
| `maker` | Makes exactly one part and nothing else, as many at the same time as there are parts |
| `scout` | Works through long lists on a cheaper model: factors of a place, facts, checks |
| `tester` | Plays from start to end, tries to break it, measures, ranks what to fix |

- **At the same time, one step apart:** while the tester plays piece 1, the developer builds piece 2 and the writer is at piece 3. Each file has one owner.
- **Careful with tokens:** a small game is made by one Claude with the tester at the end. Never more than three studio roles at once. Makers as many as there are parts, each with one part, on a smaller model. Short briefs, short reports, and scripts that read logs and pictures. More helpers cost more, not less, so they are used only where they pay.
- **In rounds:** eleven marks, each with a proof, and the lowest is worked on next. That is how a working game becomes a good one.
- Most roles run on the smaller model `sonnet`: designer, tester, maker, scout. Only writer and developer ask for `opus`, since a false line or a wrong foundation costs more than it saves. Change `model:` in [agents](agents) if you want another.

What this is based on, with sources: [what works](skills/make-aaa/references/what-works.md).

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
- One person with Claude can work towards AAA quality in a **small space,** in many rounds. Not at the size of a studio's game. Lifelike faces and acting are the hardest part, and Claude will say what falls short.
- Claude can't hear sound or feel a controller. It will ask you to.

## The skills

| Skill | Helps with |
| :--- | :--- |
| `make-aaa` | **Type `/make-aaa` and your idea in one line.** Leads the studio from the idea to the finished game |
| `imagine` | Stepping inside a character at one moment, and designing from what is felt there |
| `character-creator` | Our own free character creator: body, face sculpting, wrinkles, scars, expressions, rigged model |
| `places` | Building any scene in eight steps, from model to picture finish, with a mood |
| `make-game` | Leads the whole job. Engine choice, what each genre needs, templates, the list for a finished game |
| `production` | Stages, gates, decisions, staying on course |
| `game-design` | Studying other games, loop, difficulty, bosses, levels, open worlds |
| `story-and-dialogue` | Story, people, scenes, lines that don't sound false |
| `game-code` | Structure, enemies, level flow, saving, tests |
| `game-ui` | Screen, menus, settings, teaching, accessibility |
| `action-feel` | Attacks, shots and jumps that feel heavy and quick, the camera in a fight. With a **playable room** to feel the difference |
| `keywords` | **180 build words, found by what looks wrong:** "skin looks like plastic" leads to subsurface scattering, with how to build it, start values, proof and cost |
| `realism` | **Real or a game?** Blind comparison with real photos, 11 zones to check, and a memory of what you called fake |
| `enemies` | Who may attack, distance, flanking, warnings, groups, bosses |
| `effects` | Fire, smoke, embers, hits, weather |
| `animation-from-footage` | Studying real movement frame by frame, weight, armour |
| `characters` | People, clothes, armour, weapons |
| `worlds` | Land, buildings, light |
| `surfaces` | Footsteps, mud, water, tracks, bending grass |
| `vehicles` | Cars, carts, boats, aircraft, mounts |
| `integration` | Joining all parts without chaos: contract, order, checks |
| `cinematics` | Shot lists, timing, lenses, skipping safely |
| `game-audio` | Sound, music, voices |
| `workshop` | **One helper, one part:** a building from parts made at the same time that fit. And the asset tree: House 1, Room 2, Sofa 2.1, where the curtain of room 5 knows the colour of that sofa |
| `assets` | Making, finding and importing, licences. With 15 free materials and a sky |
| `performance` | Budgets and a speed test you can repeat |
| `playtest` | Bots, pictures, measurements, tests with people, nine weak spots every first version has |
| `release` | Freeze, bugs, builds, store page, updates |
| `unreal-notes` | Practical traps in Unreal 5 |

Claude picks the right one by itself.

## Try something now

Open [skills/action-feel/room/index.html](skills/action-feel/room/index.html) in a browser: a small fight with switches for weight, spacing, camera, fire, movement, sound, prompts and retry. Turn one off and feel what it did.

New web and Unreal projects start from a **small game that already runs,** with rules apart from the picture, a bot, a log, tests and fixed cameras. The Unreal one uses only the engine's own shapes, so there is nothing to download.

## Small tools

Python 3 is needed. Those with a star also need `pip install -r requirements.txt`, and the video tools need `ffmpeg`. If something is missing, they say what. Without them, Claude does the same work by hand.

| Script | Does |
| :--- | :--- |
| `character-creator/scripts/creator.py` | Opens the character creator, or makes pictures and a model from a recipe. Needs Chrome or Edge |
| `make-game/scripts/new_project.py` | Puts the plan files and a first running game into your project. Never overwrites |
| `playtest/scripts/capture.py` * | **Photographs the real game from fixed cameras,** compares with the pictures you approved, reports the frame time |
| `playtest/scripts/fight_report.py` | Reads the log of a fight: weight, warning, spacing, camera, retry |
| `keywords/scripts/keywords.py` | From a plain complaint to the word that fixes it. Also checks your Unreal version for the settings |
| `realism/scripts/eye.py` * | Mixes your pictures with photos for a blind test, cuts out details, counts the result |
| `performance/scripts/pace.py` | Does it feel smooth in a real session? |
| `assets/scripts/library.py` | The free materials, each with source, licence and checksum |
| `assets/scripts/stock.py` * | What the game already has, what uses it, what is broken, heavy or there twice. Reads Unreal files without Unreal |
| `workshop/scripts/kit.py` | One sheet for a kit of parts: plan, grey blocks, briefs, checks, the finished whole |
| `assets/scripts/recipes.py` | Every made file knows how it was made: only what changed is made again, proven files needn't be stored. Shows where the gigabytes are, packs resting files (Windows) |
| `worlds/scripts/land.py` * | Land from one small sheet: mountains, hills, plains, dunes, coast, cut by water, with river, roads, level places, tiles, masks and trees |
| `workshop/scripts/tree.py` | The asset tree: add, find, change one or all, compare with the running game |
| `workshop/scripts/relief.py` *, `relief_mesh.py` | **Bumps and ridges for walls and wood:** brick, broken plaster, boards, hewn posts, first as height pictures, then as real shape (needs Blender) |
| `workshop/scripts/shot.py` | Three views of a model in one picture (needs Blender) |
| `keywords/scripts/environment.py` | One control sheet for each place: every factor, its value, its state |
| `keywords/scripts/pixels.py` * | Splits any picture into areas and measures what happens in the pixels: grain, shine, burnt, flat, repeats, hard or soft edges |
| `keywords/scripts/depth.py` * | What a step changed near and far, in numbers |
| `keywords/scripts/noise.py` * | Seamless noise for stains, cracks, streaks and grain |
| `assets/scripts/credits.py` | Finds files without a source, and placeholders left behind |
| `animation-from-footage/scripts/fast_moments.py` * | Finds the fast moments in a video |
| `animation-from-footage/scripts/strip.py` * | Puts every frame of a move on one sheet |
| `playtest/scripts/contact_sheet.py` * | Joins screenshots |
| `playtest/scripts/feet.py` * | Measures sliding feet |
| `playtest/scripts/bodies.py` * | **Finds bodies that float, sink, tip over or snap,** hands that miss, weapons that slip or sit wrongly in the hand, and arms in walls or in other people |
| `performance/scripts/unreal_csv_report.py` | Compares an Unreal profile with your limits |

## What runs on your computer

One small script at the start of a session, [hooks/session-start.sh](hooks/session-start.sh). It only reads: is this a game project, and what does its plan say? It sends nothing anywhere. On Windows it uses Git Bash, which comes with Git. Without it, say `/make-aaa continue`.

Other coding tools can use the same knowledge: see [AGENTS.md](AGENTS.md).

## Not included

No footage, engine files or music. The only assets are 15 materials and a sky from [Poly Haven](https://polyhaven.com), all CC0, with their makers in [CREDITS](skills/assets/library/CREDITS.md). The numbers in the guides are starting points: play, then change them. Check prices, licences and shop rules yourself, because they change.

## Thanks

The character creator stands on the [MakeHuman](https://static.makehumancommunity.org/) body, shapes, skeleton and skins, all CC0, with expressions by Mika Suominen, also CC0. [Humanoit](https://github.com/azakhary/humanoit) by Avetis Zakharyan (MIT) was the inspiration. None of its code or data is included. The numbers in the [grass guide](skills/keywords/references/grass.md) come from studying [GodotGrass](https://github.com/2Retr0/GodotGrass) by Ethan Truong (MIT). None of its code is included.

## Licence

MIT. See [LICENSE](LICENSE). One file, [uasset.py](skills/assets/scripts/uasset.py), is adapted from [Lexicon](https://github.com/MakersWorkbench/lexicon) by TheMakersWorkbench and stays under the [Apache License 2.0](skills/assets/scripts/licences/Lexicon-Apache-2.0.txt). The games you make are yours.
