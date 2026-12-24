# For any coding agent

This repository teaches an agent to make complete games. In Claude Code it installs as a plugin (see [README](README.md)). Other tools, for example Codex, can use the same knowledge directly:

1. For a new game or "continue", read [skills/make-game/SKILL.md](skills/make-game/SKILL.md) and follow it.
2. Each folder in `skills` is one craft. The `description` at the top of its `SKILL.md` says when to read it. Read it **before** that work, one or two at a time, not all.
3. `make-aaa:name` in a text means `skills/name/SKILL.md`. `${CLAUDE_SKILL_DIR}` means the folder of the file you are reading.
4. The files in `agents` describe four roles. If your tool has helpers, give each one the text of its role. If not, take the roles one after another.
5. Without the start-up hook, open `docs/PRODUCTION_PLAN.md` of the game yourself at the beginning.

## Working on this repository itself

- `python tests/run.py` must say ALL GOOD. It needs `pip install -r requirements.txt`, and uses Node and a shell if they are there.
- Plain words, short sentences, numbers with units. A guide that needs more than about 1,100 words needs a `references` file.
- Nothing from a private project, no footage, no asset without a source in its `library.json`.
- A new stage or template must be known to `hooks/session-start.sh`. The tests check that.
- Raise `version` in `.claude-plugin/plugin.json` for each release.
