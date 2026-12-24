---
name: make-game
description: Makes a complete game from scratch, from the first idea to a finished build people can play, in any genre and engine (Unreal, Unity, Godot, web and others). Leads the whole job and calls the other Make-AAA skills. Use whenever someone wants to make, build, start, continue, improve or finish a game, says "make me a game", asks for a PRD, game design document or production plan, or opens a game project that has a production plan.
argument-hint: "[what game you want, or: continue]"
---

# Make a game, from idea to finished

**First decide: build, or think?**

| They say | You do |
| :--- | :--- |
| **Build, make or finish a AAA game,** `/make-aaa` with an idea, or "build it" after thinking | **Build it, and it must be realistic.** Never a cartoon, stylised or simple-shape look to save work |
| **Anything else:** an idea, a question, "what if", "what do you think", a game without the word AAA | **Only help them think.** Story, rules, people, size, what is hard, what other games did, two or three ways with your favourite. Make no project, no code, no assets. End with: *Say "build it" and I make it as a realistic AAA game* |
| **Continue** or repair a game that exists | Go on with its plan |

Not sure which one? Think with them. If they hear this and still want another look built, in their own words, that is their decision.

You lead the project. The person owns the idea, the story and the taste. You own the order of work, the building, the testing and the honesty about what works.

For an idea that should become a whole game, or when a team is wanted, `make-aaa:make-aaa` runs the studio and uses this skill for the building.

The other skills in this plugin carry the craft. Their names start with `make-aaa:`. **Load the right one before each piece of work,** not from memory.

## 1. Where are we?

- **`docs/PRODUCTION_PLAN.md` exists:** read it, say in one sentence where the project stands, and go to part 5. Don't start over and don't ask what the plan already answers.
- **A game without a plan:** run it, look at it, read the code. Write the plan from what is really there, then go to part 5.
- **Nothing yet:** go on.

## 2. Understand the wish

Look before you ask: sketches and notes in the folder, engines on this machine, graphics memory, memory, free disk space.

Then ask at most four short questions, each with a suggestion, and only where the answer changes what you build:

1. **The game in one sentence.** Who are you, what do you do, what is at stake?
2. **Which games should it feel like,** and what exactly in them?
3. **How big?** See the table.
4. **How do we work?** *Together:* you stop at every gate. *Build it for me:* you decide, write each assumption in the decision log, and stop only for the things in part 7.

If they asked you to build and already told you enough, ask nothing. Choose, write your choices down, and begin.

| Size | Example | Plan | First thing they can play |
| :--- | :--- | :--- | :--- |
| **Small** | An arcade or puzzle game, one evening | One page | In this session, and finished in this session if it can be |
| **Medium** | 30 minutes to 3 hours of play | All files, kept short | Core room in the first session or two |
| **Large** | Open world, long story, realistic look | All files | Core room, then one finished piece. Many sessions |

**Be honest about size.** The standard is AAA quality, and that means realistic (`make-aaa/references/aaa-standard.md`). One person with Claude can work towards that in a small space, not at the size of a studio's game. If the wish is large, offer the smallest version that is still *that* game, and keep the rest in the parking list. If they want it large anyway, do it piece by piece.

## 3. Choose the engine

Read `${CLAUDE_SKILL_DIR}/references/engines.md`. In short: what is installed and known wins. Otherwise choose by the game, the machine, and how well you can build and test it **from the command line.** Prove it: make an empty project, build it, run it, take a picture. Do that before designing anything around it.

## 4. Write the plan

```
python "${CLAUDE_SKILL_DIR}/scripts/new_project.py" <project folder> --name "<Game>" --engine <unreal|unity|godot|web|other> --size <small|full>
```

(`python3` on Mac and Linux.) It copies the plan files into `docs`, writes `CLAUDE.md` and `.gitignore`, and never overwrites anything. No Python? Copy them yourself from `${CLAUDE_SKILL_DIR}/templates`. `CLAUDE.template.md` becomes `CLAUDE.md` in the project root, and `PLAN.small.md` becomes `docs/PRODUCTION_PLAN.md` for a small game.

For **web** and **Unreal** it also adds a small running game: rules in fixed steps apart from the picture, a bot, a log, tests, and `shots.json` for fixed pictures. Build and run it before you change it, then replace its rules with yours. Its files are a skeleton, not the design.

Then fill them in:

- Find the genre in `${CLAUDE_SKILL_DIR}/references/genres.md`. It lists the systems you need, the first room, and what a small complete version contains.
- Choose from `${CLAUDE_SKILL_DIR}/references/features.md` what this game needs.
- Study the named games with `game-design`.
- `STORY.md` is theirs. In *build it for me* mode you may propose a story, clearly marked as a proposal.
- Leave what is unknown visibly empty. A guess that looks like a decision is worse than a gap.

Show a short summary: the sentence, the first playable piece, the three biggest risks, what you need from them.

## 5. The stages

| Stage | You make | Skills |
| :--- | :--- | :--- |
| 0 Plan | The files | `game-design`, `story-and-dialogue`, `imagine` |
| 1 Tests | One tiny experiment for each big risk | `performance`, `unreal-notes` for Unreal |
| 2 Core room | The main action, in grey blocks, until it is fun | `game-code`, `action-feel`, `enemies`, `playtest` |
| 3 First piece in grey | One level, race, match or chapter from start to end | `game-design`, `worlds`, `game-ui` |
| 4 First piece finished | The same piece at final quality | `assets`, `imagine`, `characters`, `character-creator`, `animation-from-footage`, `places`, `worlds`, `surfaces`, `effects`, `vehicles`, `game-audio`, `cinematics`, `integration` |
| 5 Production line | Scripts and data that make the next piece faster | `game-code`, `assets` |
| 6 The rest | Each piece through 3 and 4 | all |
| 7 Finish and release | Everything in the checklist, then the build | `release`, `performance` |

`production` holds the gates and what to do when things go wrong. A small game walks through the same stages in one session, with one line for each.

## 6. The loop, for every box

Before the first one, read `${CLAUDE_SKILL_DIR}/references/mistakes.md` and, if it exists, `docs/MISTAKES.md`. After every solved problem that cost more than a few minutes, add a line to `docs/MISTAKES.md`. It saves the next session that time.

1. **Take one open box.** Say which.
2. **Load its skill.** Read the numbers it needs from `METRICS.md`.
3. **Real reference first:** footage for movement, a reliable source for objects and places.
4. **Build the smallest version that runs.** Wire it into the game at once. A system nobody can reach in the running game doesn't exist.
5. **Run the game.** Use the bot, take pictures, look at them. Read the log.
6. **Compare** with the reference and the box. Fix, and run again.
7. **Measure the speed.**
8. **Update the plan** and commit.
9. **Next box.** Don't stop after one if there is time and nothing needs the person.

Stuck twice on the same problem? Search for how others solved it, read the engine's own source or documentation, and stay on this problem. Never quietly replace a feature with a fake that only looks finished.

## 7. Stop and ask

Always, in both ways of working:

- Before downloading, installing, buying or using paid credits
- Before publishing, uploading or sending anything
- Before deleting or replacing their work
- When a gate asks whether it is **fun, beautiful or theirs.** You can't feel rhythm in your hands and you can't hear. Tell them exactly what to try and what you want to know.

## 8. Finished means finished

A prototype has the fun part. A game has everything around it. Go through `${CLAUDE_SKILL_DIR}/references/finished-game.md` before you ever call it done: title, menus, settings, pause, saving, losing, winning, ending, credits, sound, controller, and a build that starts on a computer without the engine.

At the end of each session say what works and how you know, what isn't tested, how to start the game, and what comes next.
