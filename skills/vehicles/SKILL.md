---
name: vehicles
description: Models, rigs, simulates and tunes vehicles for games, including cars, bikes, trucks, carts, boats, aircraft and rideable mounts, from blueprints to handling, camera, effects and sound. Use when a game needs something to drive, ride, sail or fly, when a vehicle flips, jitters, slides or feels floaty, or when making racing or traffic.
---

# Vehicles

## Take the lowest level that does the job

1. **Stands still.** A prop.
2. **Follows a path.** Trains, ferries, traffic far away, scenes. Always works, costs almost nothing.
3. **Simple driving.** One body that hovers over the ground on four measured points, turned by simple rules. Right for most games that aren't about driving.
4. **Full simulation.** Springs, tyres, engine. For games where driving is the point.

**First test:** one grey box, one flat field, one corner. When that is fun for ten minutes, make the model.

## The model

- Four-view drawings and photographs, set to real size in metres before the first point is placed. Wheelbase, track, overhang, and height decide whether it looks right.
- Shiny bodies: build one smooth shell first, look at it with a **black and white stripe material,** and correct every kink in the stripes. Only then cut doors and panels, with 4 to 6 mm gaps and small bevels.
- Separate parts: each wheel with its centre exactly on the axle, brake calipers (they steer and move up and down but never spin), doors, lights, steering wheel.
- Paint is a material, not one huge texture: base colour with fine flakes, and a clear layer on top with roughness 0.04 to 0.08.
- A real brand's design and name need permission. Make your own.

## Ready for the engine

Most physics trouble starts here.

- Centre at the origin, wheels touching the ground plane, scale applied.
- Front along the direction the engine's **vehicle system** calls forward: +X in Unreal, +Z in Unity. In Godot most things look along −Z, but `VehicleBody3D` drives along +Z. Check with a test drive.
- One bone for the body, one for each wheel directly under it. Every part belongs fully to one bone.

## Physics

Wheels aren't rolling cylinders. **One solid body stands on a spring per wheel, measured with a ray or a ball straight down.**

| Part | Start with | Too much | Too little |
| :--- | :--- | :--- | :--- |
| **Collision** | One smooth convex shape, underside slightly raised | Detailed: catches on edges | |
| **Centre of weight** | About axle height, lower than in reality | High: tips over | Very low: no lean, feels like a toy |
| **Springs** | Push = stiffness × compression − damping × speed. Held up at about a third to half of the travel | Stiff: hops | Soft: hits the ground |
| **Damping** | 25 to 35% of critical | Dead, jumps on bumps | Bounces on and on |
| **Anti-roll** | Links left and right springs | Lifts the inner wheel | Leans over |
| **Tyres** | Most grip at 6 to 10° of slip, then less | On rails | On ice |
| **Rear grip** | A little more than the front: stable | Won't turn | Spins |
| **Engine** | Torque curve and gears as a table | | |

Physics in fixed steps, 120 to 240 a second for the player, 60 for others. Never pull a spring: its push is never below zero.

## Feel

- **Steering depends on speed:** 35 to 40° when parking, 6 to 10° at 200 km/h. A stick is not a wheel, so smooth it going in and quicker coming back.
- **Help, quietly:** steer gently into a slide, limit how fast it can spin round, a little extra grip when the player corrects.
- **Upside down or stuck:** back on the road within a few seconds.
- **Show the forces.** A debug picture with springs, slip and speed. You can't tune what you can't see.
- **Camera:** follows late, lets the vehicle swing out of the middle, opens by 8 to 15° with speed, a little trembling from the road. Both strengths can be set by the player.

## Life

- Slip decides smoke, marks and tyre noise. The ground tag decides dust, spray or gravel, as in `surfaces`.
- Dirt climbs from the wheels.
- Engine sound: several recordings at different speeds, with and without load, blended by the engine's speed. Add gear changes, wind, knocks. Speed is heard more than seen.

## Not a car

| | What is different |
| :--- | :--- |
| **Bike** | Leans into the turn. Balance is done for the player |
| **Cart, wagon** | No springs, knocks and tilts. Whoever pulls it leads, the cart follows late |
| **Boat** | Several points on the hull measure the water and push up. Turns late, stops late, sinks where someone steps |
| **Aircraft** | Lift grows with speed squared. Most players want level flight to come back by itself |
| **Hover, spaceship** | Without drag nobody can steer it. Add some |
| **Horse, creature** | An animal: footage and animation first. It has a will: it slows before a cliff |

Standing on something that moves is its own problem. Test early that a person can walk on it, jump and land.

## Budget to start from

| | Player's | Others |
| :--- | :--- | :--- |
| Triangles | 60,000 to 150,000 | 10,000 to 25,000 |
| Simpler versions | 3 more, inside becomes a dark shell | 2 more |
| Collision | One shape of 20 to 40 triangles | A box with cut edges |

## Test ground

A long straight, a circle of 40 m, a row of cones, a strip of bumps, a 15 cm kerb, a jump, a wall.

- [ ] Same behaviour at 30, 60 and 120 fps
- [ ] Over the kerb at full speed without catching or flipping
- [ ] Full braking: the nose dips and comes back once
- [ ] Standing still, it stands still, on a slope too
- [ ] Wheels don't slide or sink into the ground
- [ ] A new player gets round the course on the second try
