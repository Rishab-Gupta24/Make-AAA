---
name: story-and-dialogue
description: Helps plan and write a game's story, characters, scenes and dialogue without cliche, and turns scenes into buildable scripts. Use when working on plot, characters, cutscenes, barks, item texts, dialogue, or when lines sound cringe, stiff or generic.
---

# Story and dialogue

**The story belongs to the person.** Ask, offer choices, point out holes. Don't quietly fill in their answers. Mark any example line as an example.

## Story

- **It grows from what the player does.** If the player spends the game climbing, the story is about what climbing costs. A theme that has nothing to do with the play feels glued on.
- **Premise in one line:** who, with which flaw + what the player does + what is at stake.
- **One question with no easy answer.** Every important person answers it differently.
- **Few, hard rules for the world.** Limits make tension.
- **History** only where it causes trouble today.
- **Objects that return** and tell the story without words.

**Five lines for each person:** role, want, need, the lie they believe, voice. Villains too.

### Shape

| Part | Share | What happens |
| :--- | :--- | :--- |
| Start | 15 to 20% | Normal life through play, the threat, no way back |
| Rise | 30% | They do it their way. An early win, too easy |
| Middle | at half | Something changes what we thought we knew |
| Fall | 30% | It gets worse, the lie fails |
| End | 15 to 20% | The last test uses everything learned, then a quiet scene |

Linear, branching, or a hub with separate stories: choose by what you can finish. A few choices that are remembered beat many that are forgotten. Give control within the first two minutes.

### Three ways to tell it

Scenes that take control: only for turning points. Talk while moving: who people are. The place itself: what happened here. If a scene shows something exciting, ask why the player isn't doing it.

## Dialogue

A line sounds false when we hear the writer trying. Look for:

1. The feeling said out loud
2. People telling each other what both know
3. Piles of big words (darkness, destiny, blood)
4. A joke in the middle of grief
5. Explaining what just landed
6. Textbook grammar from people who aren't stiff
7. Everyone sounding the same

**To write one:** decide what they say and what they want from the other person. If both are the same, rewrite. Come in late, leave early, then cut a third. Hide facts inside an argument. Things, not ideas. The strongest word goes last. If a hand can do it, cut the line.

**To find a voice:** sentence length, what they talk about, how they hide, and **how they say no**. Write the "no" first. Cover the names: you should still know who speaks.

| Where | Longest line |
| :--- | :--- |
| In a fight | 8 words |
| While moving | 18 words |
| Heard on every retry | It must survive twenty times. 4 to 6 versions |

## A scene that can be built

```
SCENE     id and name            KIND  cutscene | walk and talk | choice | in action
WHERE     place, time, weather   CONTROL  none | walk only | full
NEEDS     flags that must be true         SETS  flags changed
STAGE     where everyone stands, the light, the objects that matter
[LD] [ANIM] [CAM] [SFX] [MUS] [VFX] [UI] [LOGIC]   one line each, only if needed

NAME (how it is said)
[Under it: what they really want]
"Line."

IF THE PLAYER  walks away / waits / attacks / skips  ->  what happens
HAND BACK      where the player stands, and what they see that shows where to go
```

The last two are the ones people forget. Lines live in a data table with an id, never in code.

## Five passes

Truth (everyone wants something) → under it (rewrite lines that name a feeling) → scissors (cut a quarter) → voice (read one person's lines in a row) → out loud. Then put it in the grey level with a robot voice, before recording anything.
