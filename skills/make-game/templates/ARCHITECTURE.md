# Architecture

## Engine and version

Why this one. Which version is pinned.

## Parts of the code

| Part | Does | Knows about |
| :--- | :--- | :--- |

Keep rules (who hits whom, who wins, what is allowed) apart from pictures and engine objects, so they can be tested without starting the game.

## Data, not code

Actions, enemies, lines and levels are data. Which file holds each?

## Time

Rules that must be fair run in fixed steps, whatever the frame rate.

## Saving

Write to a new file, check it, then swap. Keep the previous one. Store a version number.

## Plugins and tools

| Name | For | Licence | Risk | Way out |
| :--- | :--- | :--- | :--- | :--- |

## Generated assets

What is made by scripts, and what must never be edited by hand.

## Tests

| Test | Checks | Time |
| :--- | :--- | :--- |

## Choices

| Choice | Instead of | Why |
| :--- | :--- | :--- |
