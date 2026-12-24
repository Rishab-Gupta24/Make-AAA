# Nine weak spots of a first playable

These nine came back from a real playtest of a finished-looking game whose automatic tests were all green. **Read the list before stage 2, before every playtest, and when a player says one of these things.** Order: red first. Never start on a yellow one while a red one is open.

| | The player says | Usually it is | Do this | It is fixed when |
| :--- | :--- | :--- | :--- | :--- |
| 🔴 1 | "Hits feel light" | Nothing changes at the moment of contact, or everything answers the same way | `action-feel`: slow-down, body reaction, sparks, camera nudge, layered sound, all within 0.1 s, bigger for heavy | `fight_report.py`: at least 95% of hits have a slow-down and a reaction. With the sound off you still see light and heavy apart |
| 🔴 2 | "They all jump on me", "they are faster than me" | Every enemy walks to the player and attacks when ready | `enemies`: at most two attack, the rest hold a ring and walk round, clear warning | Never more than the limit at once. Every first blow warns for 0.5 s or more. Off screen it warns with sound |
| 🔴 3 | "I can't see who hits me" | A fixed distance made for walking, or a hard lock on one enemy | `action-feel`, part *The camera in a fight*: pull back, lean to the group, soft lock | Enemies within 8 m are outside the picture in at most 10% of the looks |
| 🔴 4 | "The land looks unfinished" | One ground texture, even spacing, nothing behind the last hill | `worlds`, part *When land looks unfinished* | Three fixed views show near, middle and far. No straight edge between two grounds. No visible repeat |
| 🟠 5 | "The fire looks fake" | A flat flame that lights nothing | `effects`: flame, smoke, embers, light that moves | Hide the flame: the light on walls and faces alone still says *fire* |
| 🟠 6 | "Movement is stiff" | Hard cuts between clips, feet that ignore the ground, clothes made of wood | `animation-from-footage`, part *Moving between moves* | `feet.py` under 20%. Start, stop, turn and stairs looked at frame by frame |
| 🟠 7 | "It sounds thin" | One sound per event, no voices, silence between | `game-audio`, part *When a fight sounds thin* | Eyes closed: how many enemies, where, and who is winning |
| 🟠 8 | "The tutorial is basic" | A list of keys as plain text at the start | `game-ui`, part *Prompts* | A new player finishes the first fight. The prompt shows the device in their hands |
| 🟡 9 | "I have to walk all the way again" | One checkpoint at the start of the level | `game-design`, part *Dying and trying again* | Moving again within 3 s, back at the danger within 15 s |

## Try them in a minute

`action-feel/room/index.html` opens in any browser: a small fight with a switch for eight of the nine. Let the person switch one off, fight, and switch it on again. They feel in ten seconds what a page can't explain. `core.js` beside it holds the rules, ready to be read and carried into another engine.

## Measure your own game

Let the game write one line per event (the format is at the top of the script), then:

```
python "<playtest skill>/scripts/fight_report.py" fight.jsonl
```

It says `ok` or `FIX` for weight, reach, warning, spacing, camera and retry. It fails when the log holds too little to judge.

## Why green tests missed all nine

- The bot started at a **checkpoint.** A person starts at the title. One prop took the place of the weapon in the hand, early in the game, and no picture ever showed it. **Look at one run that goes from the title to the end without a cut.**
- Speed was measured **off screen, with a fixed clock, without sound.** On the player's screen, in their power mode, it was half as fast. Record a real session and use `pace.py`.
- Each part was judged alone and passed. Nobody had approved **one finished character in one finished place** before the whole chapter was built around them.
- "Enemy warning 0.53 s, player's blow 0.24 s" looked fair on paper. The player still felt outpaced. **A number is a question to the player, not an answer.**
