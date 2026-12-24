# Is it a finished game?

Tick each line only after seeing it in the **release build,** not in the editor. Not needed for this game? Write why.

## Around the game

- [ ] Starts to a title within a few seconds. No engine text, no debug text
- [ ] New game, continue, settings, credits, quit
- [ ] Pause stops everything: enemies, timers, sound
- [ ] Settings are kept: volume by group, screen size, quality, camera speed, controls, subtitles
- [ ] Keyboard and controller both work in **every** menu, and the shown buttons fit the device
- [ ] Losing the window, unplugging the controller and changing the screen size do no harm

## The game itself

- [ ] The first minute teaches by doing. A new player needs no help
- [ ] Every action answers with movement, sound and picture
- [ ] Losing is clear and fair, and trying again takes a few seconds
- [ ] It gets more interesting, not only harder
- [ ] There is an ending, and something happens after it: credits, a result, a reason to play again
- [ ] No dead ends. The bot can finish it from every save point

- [ ] The nine weak spots in the `playtest` skill are checked, all red ones closed
- [ ] After dying: moving again within 3 s, back at the danger within 15 s

## Saving

- [ ] Saves at the right moments and shows it
- [ ] Turning the power off while saving never destroys the last save
- [ ] An old or broken save gives a message, not a crash

## Look and sound

- [ ] No placeholder left. Search the project for the names you used for them
- [ ] Text readable from a sofa, at the smallest supported size
- [ ] Danger is never shown by colour alone
- [ ] Every sound has a volume group. Music has a start and an end
- [ ] The person has listened to all of it

## Under the surface

- [ ] Frame time holds in the worst place, on the weakest promised machine
- [ ] One hour of running doesn't eat more and more memory
- [ ] Ten full bot runs in a row without a crash, with sound and picture on
- [ ] No errors in the log
- [ ] Every file from outside has its line in `CREDITS.md`, and the credits screen shows what the licences ask for

## The build

- [ ] Made by one command that is written down
- [ ] Has its own name, icon and version number
- [ ] Starts on a computer that never had the engine
- [ ] No passwords, keys, private paths or development menus inside

## The last question

- [ ] Three people played it to the end without you speaking. What they stumbled over is fixed
