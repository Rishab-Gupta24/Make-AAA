---
name: integration
description: Joins finished parts (land, houses, characters, clothes, weapons, vehicles, enemies, sound, light) into one working game without chaos, with a shared contract, a fixed order, test rooms and automatic checks. Use when importing many assets, when parts don't fit together, when things float, have the wrong size, vanish, look pasted in or clash, or when a project has become hard to find your way in.
---

# Putting the parts together

**One part at a time, in a small room, until it runs at target speed with no warnings. Then commit. Then the next.**

## The contract: write it before two parts meet

Put these in one short file that every maker and every script follows.

- **Size.** Real units: 1 unit is 1 cm in Unreal, 1 m in Unity and Godot. Note the height of the hero, a door, a weapon.
- **Front and up.** +X and Z up in Unreal, +Z and Y up in Unity. Check vehicles and characters with a test, conventions differ inside one engine.
- **Centre of a model.** Characters and vehicles: on the ground. Weapons: the grip. Kit walls: a grid corner. Doors: the hinge.
- **Names** that begin with the kind of asset, and folders by purpose, not by date or author.
- **One skeleton** for everybody who shares movement and clothes.
- **Numbers in tables or data files,** never spread over fifty scripts.

## The order

| | Part | Typical mistake | Way out |
| :--- | :--- | :--- | :--- |
| 1 | Land, roads | Hundreds of props moved again | Lock the land first. Place by rule or script on top of it, so that a change carries everything along |
| 2 | Houses, props | Light through seams, corners in the air | Snap to the grid. Foundations 30 to 50 cm into the ground |
| 3 | Characters, clothes, weapons | Sword beside the hand, clothes lagging | Named points on the skeleton. Clothes follow the body's pose directly |
| 4 | Vehicles | Tips over, spins | Smooth simple collision, low centre of weight, right front axis |
| 5 | Enemies, triggers, sound | Stuck in doors, a fire heard through walls | Look at the path mesh in every doorway. Walls muffle sound |
| 6 | Light, weather, picture | Parts look pasted in | See below |

## Test rooms

Three small maps that load in seconds: fighting, vehicles, and light with materials. A part enters the real map only after it has passed its room.

## One world, not a collection

- One sun, one sky, one fog, one picture setting. No light painted into colour pictures.
- Look at colour and roughness alone, with the engine's debug views. Keep colours between coal and fresh snow, about 0.02 to 0.85 linear.
- Rain, wind, dirt and snow reach every material through **one shared set of values.** Then test that the game really sets them.

## Let a script look first

Write a check that runs in seconds after every import, without the engine if possible:

- every model, clip and sound that a level or scene names exists
- nothing in the engine is older than its source file
- names, sizes and centres follow the contract
- colours stay in range, every picture can be read
- points where characters stand are on the ground

Then read the log of a real run. Zero warnings is the goal, because the one that matters hides among the ones you're used to.

## When something looks wrong

| You see | Look for |
| :--- | :--- |
| Holes, or sky through a floor | Faces pointing the wrong way. Modelling programs show both sides, engines one |
| Grey or checkered surfaces | A material that failed or is still compiling. Wait, then read the log |
| Models missing in one area | An import that stopped halfway |
| Giant or tiny | Units of the export |
| Mirror-like floors | Wetness or roughness out of range |
| Weather does nothing | The shared values are never set by the game |
