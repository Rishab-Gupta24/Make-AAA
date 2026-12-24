# Choosing and driving an engine

Commands change between versions. Check them with `--help` or the documentation of the installed version, and write the ones that work into the project's `CLAUDE.md`. Read the present licence terms yourself before the person relies on them.

## Which one

| Engine | Good for | From the command line | Watch out |
| :--- | :--- | :--- | :--- |
| **Web** (plain canvas, Phaser, three.js) | Small 2D, simple 3D, playing at once from a link | Easiest. Everything is text, tests run in a headless browser | Heavy 3D, consoles |
| **Godot 4** | 2D, small and medium 3D | Very good. Scenes are text files you can write yourself | The most realistic look |
| **Unity** | 2D and 3D, phones | Good. Scenes are text but fragile, so build them with editor scripts | The person must sign in for the licence |
| **Unreal 5** | Realistic 3D, action, large land | Possible. C++ and Python, long builds | Heavy: wants a strong graphics card and over 100 GB of disk. Assets are binary |
| **Others** (Bevy, LOVE, Pygame, GameMaker) | When the person knows it | Mostly good | Smaller libraries |

- **For the AAA standard take Unreal 5** if the computer can carry it.
- **What the person already has and knows beats this table.**
- A laptop with 8 GB of graphics memory runs Unreal, with limits. With less, or an older machine, choose Godot or web.
- If two fit, take the one you can test without the person at the keyboard.

## Web

- Smallest: one `index.html` with a canvas, no install. Bigger: Vite with Phaser or three.js.
- Test: Playwright opens the page, presses real keys, takes screenshots and collects console errors. For rules, run plain modules in Node.
- Put the game state on one object the test can read, for example `window.__game`, in development builds only.
- Use a fixed step for the rules and `requestAnimationFrame` for drawing. Sound starts only after the first key or click.
- Build: `npm run build`, then serve the `dist` folder and test **that,** not the development server.

## Godot 4

| To | Command |
| :--- | :--- |
| Import assets | `godot --headless --path . --import` |
| Run | `godot --path .` |
| Rules without a window | `godot --headless --path . --script res://tests/run.gd` |
| Fixed frame rate | add `--fixed-fps 60` |
| Pictures of a run | `godot --path . --write-movie out/frame.png --fixed-fps 30 --quit-after 300` (needs a window) |
| Release | `godot --headless --path . --export-release "<preset>" build/<file>` |

A release needs export templates and an `export_presets.cfg`. A test script must call `quit(code)` itself. Write `.tscn` and `.gd` as text, then import and read every warning.

## Unity

| To | Command |
| :--- | :--- |
| New project | `Unity -batchmode -quit -createProject <path>` |
| Run an editor script | `Unity -batchmode -quit -projectPath . -executeMethod Class.Method -logFile -` |
| Tests | `Unity -batchmode -projectPath . -runTests -testPlatform PlayMode -testResults results.xml` (without `-quit`) |

Create scenes, prefabs and builds with static editor methods, so they can be made again. Commit the `.meta` files. Leave out `Library`.

## Unreal 5

Read the `unreal-notes` skill first. Packaging:

```
Engine/Build/BatchFiles/RunUAT.bat BuildCookRun -project=<full path to .uproject> -platform=Win64 -clientconfig=Shipping -build -cook -stage -pak -archive -archivedirectory=<out>
```

Rules in C++, tuning in data assets, levels and imports by Python where possible.

## The first proof

Before any design depends on the engine:

- [ ] An empty project builds from the command line
- [ ] It runs and closes by itself, with a time limit
- [ ] You have a picture of it that you looked at
- [ ] A test can press a button and read the result
- [ ] A release build starts outside the engine. Do this in week one, not in the last
