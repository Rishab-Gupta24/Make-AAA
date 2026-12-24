# What is known about making whole games with AI

Read in December 2026. Small studies, early days: hints, not laws. Check for newer ones before you rely on a number.

| Found | Where | So the studio |
| :--- | :--- | :--- |
| 630 generated games: objects scored about 81 of 100, rules about 46, goals and endings about 44, answers to the player about 32. Only about 6 in 10 kept running and closed cleanly, though 99 in 100 started | [Spec2Game](https://arxiv.org/abs/2610.04253) | writes rules as sentences that can be tested, endings first, and checks the nine weak spots |
| A builder is too kind to its own work. A separate, strict tester who uses the running program found real faults. It needed examples and several corrections before it was strict enough | [Anthropic, long-running work](https://www.anthropic.com/engineering/harness-design-long-running-apps) | has a tester who never sees the builder's excuses |
| One game maker, same line of text: alone 20 minutes and 9 dollars, but the core didn't work. With planner, builder and tester 6 hours and 200 dollars, and it did | the same | uses the team for what one alone can't do, not for everything |
| With a newer model parts of that machinery became unnecessary | the same | stays small. If a rule here no longer helps, drop it |
| Ready skeletons and a growing list of known errors raised results clearly. Repairs helped most in the first three rounds and hardly after five | [OpenGame](https://arxiv.org/abs/2604.18394) | starts from a skeleton, keeps `MISTAKES.md`, stops after three rounds |
| 133 small games made in one go: 15% didn't open, things stood where nobody could reach them, code didn't fit pictures it had never seen, results were shallow | [Play My Way](https://ceur-ws.org/Vol-4248/paper8.pdf) | looks at pictures of the running game, plays from start to end, works in rounds |
| A five-agent game team finished 9 of 17 tasks: some waited, late changes spoiled finished work | [a field report](https://dev.to/yurukusa/i-ran-a-5-agent-game-studio-with-claude-code-teams-2lpk) | fixes names first, one owner per file, one step apart |
| 49 agents for a game studio: a lot to maintain, and reviewers with the same model share its blind spots | [a review](https://www.productionalchemist.com/p/claude-code-game-studios-49-agents) | has four helpers, and the person as judge |

**What nobody has shown:** a whole big-budget game from one sentence, without a person. What does work is one sentence that starts a process in which a person looks, plays and says "no, more like this" every few hours.
