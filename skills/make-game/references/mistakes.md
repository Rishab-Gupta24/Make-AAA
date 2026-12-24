# Mistakes already made, so you don't have to

Each cost time in a real project. **Read the headings now, the lines when you get there.** Add your own project's mistakes to `docs/MISTAKES.md` in the same form: *what we saw, what it was, what we do now.* Write one down the moment it is solved, and read that file before similar work.

## Working with tokens and time

| Mistake | Instead |
| :--- | :--- |
| Six helpers at once, all stopped by the usage limit in mid-work | One to three helpers, each with a short list and a clear end. They commit or save after every part |
| Helpers polishing for ever | "Remaining, nothing beyond it: 1, 2, 3. Then stop and report in 200 words" |
| Reading whole files and logs | Search, then read the lines around. Filter output before it reaches you: errors, results, counts |
| Testing everything after each change | Test what the change touches. Everything once, before a commit |
| Ten pictures opened one by one | One contact sheet, small |
| One long command that fails at the end | Fast check first (names, missing files, syntax), long work afterwards in the background, written so that it can go on where it stopped |
| Fixing by guessing | Two failed tries: read the source or search |

## Building

| We saw | It was | Now |
| :--- | :--- | :--- |
| "Build done", but old code running | The exit code of a pipe, not of the build | Read the line that says the build succeeded |
| Wrinkles that were only dark lines | The relief picture was never drawn: the browser rejected its format without a word, and the colour hid it | Look once in clay, without colour, before tuning any detail. If a value can be doubled and nothing changes, it isn't connected |
| Every person in a checker pattern | Lists read from the engine by script are copies. The script changed the copy and never wrote it back | Write the list back, save, then **read it again** and compare |
| Trees made of white cards | The material was made before its pictures were in, so the slots were empty. Nothing complained | After an import, ask every material which picture slots are empty |
| An hour lost on a wrong suspicion | Guessing at causes: broken links, shaders still compiling | Ask the engine what it really holds: a ten-line script that prints the material, parent and pictures of one bad object |
| Saving took minutes and then blocked everything | Gigabytes of generated files went into the history | Ignore generated folders on day one. Look at the size of what will be saved before saving |
| Half the forest missing | Import stopped at its time limit without anyone noticing | Print how many are left. New things first, changed ones after |
| Floor invisible | Faces pointing down. Modelling programs show both sides, engines one | Automatic check: ground looks up, closed shapes have positive volume |
| Grey checkered clothes in pictures | Materials still compiling | Wait until the engine says it's finished, then take the picture |
| Rain, wind and wetness did nothing | The shared weather values were defined but never set by the game | After adding a value, change it to an extreme and look |
| Rooms shining like glass | Wetness pushed roughness near 0 | Lower limit in the base material |
| Two programs fighting for memory | Two copies of the engine open | A lock file, and a check for free memory before starting |
| A lock left behind after a crash | Nobody removed it | Store the process number in it, and check whether that process lives |
| Clip looks right, sword misses | Clip and attack times came from different places | Times in one data file, both read it |
| Feet slide | Speed of walking and speed of the clip differ | Measure the foot on the ground, set the speed from that |
| Crash only with sound | All tests ran silently | One run with sound after touching sound or plugins |
| Scene cuts to an empty room | A person, clip or prop in the script that doesn't exist | A list of needed things, compared with what is there, before looking at any scene |
| A tool's licence was free, its data wasn't | Code and content have separate terms | Read the licence of the code **and** of each model, picture and font, before building on it |
| The hero held a bucket instead of a weapon | Both used the same hand slot, and the bucket never gave it back | One owner for each slot. Whoever takes it puts back what was there |
| Tests said 60 fps, the player saw half | Off screen, fixed clock, no sound, other power mode | Record a real session, judge it with `pace.py` |
| The picture flew off the screen on slow machines | A spring for camera shake, calculated in one big step | Springs in small fixed steps |
| Distant trees became solid blobs | Smaller versions of the leaf picture lost their gaps | Keep the share of leaf in every smaller version, and draw wider gaps |
| Stutter at the first hit of a fight | Sounds and effects loaded when first used | Load before, play once behind the loading screen |

## Judging your own work

- **"It runs" isn't "it's good".** Look at pictures from the player's camera and compare them with a reference.
- **Say what nobody has tested.** A bot can't feel rhythm, and you can't hear.
- **One finished room beats ten started ones.** Parts were made for weeks here before the first one stood in the game. Join early.
- **A chapter was built around characters nobody had approved.** Show one finished person in one finished place first, on the player's own screen.
- Nine things a player disliked while every test was green: `../../playtest/references/weak-spots.md`.
- A pretty preview in another program proves nothing about the game.
