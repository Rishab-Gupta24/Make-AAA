---
name: unreal-notes
description: Hard-won practical notes for building a game in Unreal Engine 5 with Claude Code, including headless building, running scripts, bots and screenshots from the command line, animation and physics traps, and crashes to avoid. Use when working on an Unreal project from the terminal or when Unreal behaves strangely.
---

# Unreal notes

Learned on Unreal 5.8 on Windows. **Check each against your version.** Read the engine source on disk when the documentation is unclear, and open documentation pages for your own version.

## Project

- Keep the project **out of folders that sync to the cloud.** Files get locked and thousands of small files are uploaded.
- `Saved`, `Intermediate`, `Binaries` and `DerivedDataCache` never go into version control. `.uasset` and `.umap` go through Git LFS.
- **Before publishing a project, search `Config` for tokens.** The Android file server plugin can write a `SecurityToken` into `DefaultEngine.ini`. Turn the plugin off if you don't need it.
- Prefer assets made by a script, so they can be made again. Then never edit them by hand.

## Start from something that runs

`new_project.py --engine unreal` (in `make-game`) adds a small fight in C++ without a single asset file: rules in `Rules.h` apart from the engine, a test for them, a bot, a log, fixed cameras. Compile it first. If that works, engine, compiler and picture are proven.

- `-Shot`, `-Cam`, `-At` and `-Frames` are its own options, explained in `StarterGame.h`. `shots.json` uses them with `capture.py`.
- **Open point:** on the laptop it was made on, a frame is about 6 ms of work, but about 50 a minute were *shown* late in a window from the editor. The cause was not found. Measure your own packaged build with `pace.py` before you trust it.
- `/Engine/BasicShapes` and its material's `Color` are enough for grey blocks, and even for hills and trees far away.

## From the command line

| To | Use |
| :--- | :--- |
| Compile | `Engine/Build/BatchFiles/Build.bat <Project>Editor Win64 Development -Project=<path> -WaitMutex` |
| Run a Python script | `UnrealEditor-Cmd.exe <project> -run=pythonscript -script=<file> -unattended -nullrhi` |
| Run a script that makes levels | `UnrealEditor-Cmd.exe <project> -ExecutePythonScript=<file>` |
| Run the game without a window | `UnrealEditor-Cmd.exe <project> <map> -game -unattended -RenderOffscreen` |
| Logic only | add `-nullrhi -nosound` |
| Fixed frame rate | `-benchmark -fps=60` |
| Logic tests | `-ExecCmds="Automation RunTests <name>; Quit"` |

- Always put a time limit around it. A hidden dialog can wait for ever.
- Read the log for `Error`, `Ensure` and `Fatal`. The exit code alone is not proof.
- In Git Bash, `/Game/...` is turned into a Windows path. Set `MSYS_NO_PATHCONV=1` for that command.
- **`-benchmark` also silences the engine.** To test sound, run without it.

## Animation

- `FPoseContext Other(Source)` copies the setup, **not the pose.** Write `Other = Source;` as well.
- Smoothing between clips works best on the final pose (inertialization), not by fading one clip over another.
- Imported clips: check unit scale, root bone and frame rate first.
- To hit with a moving weapon, sample its path from the clip beforehand and sweep between steps. Reading the bone once per frame misses fast swings.

## Physics and hits

- Don't add or remove traces or hit volumes **inside a hit callback.** The list is being walked and the game can crash. Remember it and do it right after.
- Going limp: start the physics with the speed the body already has, then add the push at the bone that was hit.
- Set joint limits on the physics asset. Default limits let elbows bend backwards.

## Picture

- Square dark patches under moving characters can come from cached virtual shadow maps. Test with `r.Shadow.Virtual.Cache 0`, and measure what it costs.
- Fix the exposure while judging light.
- First-run stutter is often shader compiling. Measure the second run.

## Third-party plugins

Test one at a time, with sound and graphics on, before building on it. Write in the architecture file what to do if it dies.
