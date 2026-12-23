---
name: playtest
description: Tests a game without a person at the controls, using bots, logic tests, screenshots, film strips and measurements, and prepares and reads tests with real players. Use before saying a game feature works, when hunting a bug that only shows while playing, or when planning a playtest.
---

# Test the game

**"It compiles" is not "it works".** You often cannot play, but you can make the game play itself, take pictures and measure.

## Four levels

| Level | Finds | Time |
| :--- | :--- | :--- |
| **Logic test,** without the game | Wrong rules, damage, wins, saves | Seconds |
| **Bot without graphics** | Crashes, broken steps, different results at another frame rate | A minute |
| **Bot with pictures** | Wrong poses, light, camera, text | A minute, plus looking |
| **People** | Whether it is any good | Only this one counts for fun |

## The bot

- A start option gives it a script: walk here, press this, wait for that.
- It presses the **same buttons** as a player. A bot that calls functions directly tests something else.
- It writes one line per event: time, hit, damage, end. Then two runs can be compared by a script.
- Run it at **30, 60 and 120 fps.** The results must match.
- Give it a skill setting, and a way to jump to a checkpoint.
- Run once **with sound and graphics on.** Automated modes often turn sound off, and crashes hide there.
- It never writes over the player's save.

## Look at the pictures

Take one every 0.05 to 0.1 s in the moment that matters, from the side, the front and the game camera. Join them with `${CLAUDE_SKILL_DIR}/scripts/contact_sheet.py` and really look at each one: hands on the grip, feet on the ground, nothing passing through anything, text readable.

## Doubt your measurements

If a number is terrible but the picture is fine, check the measurement first. If a number is perfect, check that the test really ran. A test with no events must **fail,** not pass.

`${CLAUDE_SKILL_DIR}/scripts/feet.py` measures sliding feet from a simple table, and only counts steady walking. Starting, stopping and turning give false alarms.

## With people

1. Say what you want to learn, in one question.
2. Give no help. Write down when you wanted to.
3. Note where they stop, look around, die, skip or smile, with the time.
4. Afterwards: "What were you trying to do there?" Not "Did you like it?"
5. Three people find most of the big problems. Fix those, then ask three others.

## Say what you know

Report what you ran, what you saw and what you couldn't check. You can't judge sound, rhythm in the hands or fun. The person can. Tell them exactly what to try.
