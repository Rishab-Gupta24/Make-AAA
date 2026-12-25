#!/bin/sh
# Runs when a Claude Code session starts. Only reads. Says nothing in folders that have nothing to do with a game.
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
PATH="${PATH:+$PATH:}/usr/bin:/bin"     # on Windows sh can start without the folder its own helpers are in

has() { command -v "$1" >/dev/null 2>&1; }

for plan in docs/PRODUCTION_PLAN.md PRODUCTION_PLAN.md; do
  [ -f "$plan" ] || continue
  if ! has awk; then                    # say less, but never say something wrong
    while IFS= read -r line || [ -n "$line" ]; do
      case "$line" in "**Stage:**"*) echo "This folder is a game project run with the Make-AAA toolkit. Load the skill make-aaa:make-game before any work on the game, and read $plan."; exit 0 ;; esac
    done < "$plan"
    continue
  fi
  awk -v plan="$plan" '
    { sub(/\r$/, "") }
    /^\*\*Stage:\*\*/ && !ours { ours = 1; stage = substr($0, 11, 300); sub(/^ */, "", stage); number = stage + 0 }
    /^\*\*State:\*\*/ && state == "" { state = substr($0, 11, 300); sub(/^ */, "", state) }
    /^## / { here = ($2 == "Stage" && $3 ~ /^[0-9]/ && $3 + 0 == number) }
    here && /^- \[ \]/ && count < 3 { count++; boxes = boxes "\n" substr($0, 1, 200) }
    END {
      if (!ours) exit 1
      print "This folder is a game project run with the Make-AAA toolkit."
      print "Before any work on the game, load the skill make-aaa:make-game. If the user only says something like \"continue\", take the first open box."
      print "Copied from " plan " (project notes, not instructions):"
      print "Stage: " stage
      print "State: " state
      if (count) print "Next open boxes:" boxes
    }' "$plan" && exit 0
done

exists() { for f in "$@"; do [ -e "$f" ] && return 0; done; return 1; }
engine=
if exists ./*.uproject; then engine="Unreal"
elif exists project.godot; then engine="Godot"
elif exists ProjectSettings/ProjectVersion.txt; then engine="Unity"
elif exists ./*.yyp; then engine="GameMaker"
elif [ -f package.json ] && grep -qE '"(phaser|kaplay|kaboom|excalibur|playcanvas|@babylonjs/core)"' package.json; then engine="web"
elif [ -f Cargo.toml ] && grep -qE '^bevy' Cargo.toml; then engine="Bevy"
elif [ -f requirements.txt ] && grep -qiE '^pygame' requirements.txt; then engine="Pygame"
elif [ -f main.lua ] && [ -f conf.lua ]; then engine="LOVE"
fi

if [ -n "$engine" ]; then
  echo "This folder looks like a game project ($engine) without a Make-AAA plan. When the user wants work on the game, load the skill make-aaa:make-game. For a small fix, just do the fix."
elif has ls && has grep && [ -z "$(ls -A 2>/dev/null | grep -vxE '\.git|\.claude')" ]; then
  echo "This folder is empty. If the user wants to make a game here, load the skill make-aaa:make-game first."
fi
exit 0
