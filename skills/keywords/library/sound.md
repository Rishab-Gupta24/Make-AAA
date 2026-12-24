# Sound

## Layered impact
also: sound layers, transient, body, tail, punch sound
wrong: punches sound thin; one single file; hits like cardboard; no power
do: Three to five layers: click, body, low thump, cloth or bone, and the room. Kept apart so each hit is mixed anew
unreal: `UMetaSoundSource`, layers with their own chance values
start: click 0 to 10 ms, body 50 to 150, low part 60 to 90 Hz, room 10 to 30 ms later
proof: Mute one layer after another: each is missed
not: It comes too late. Over 50 ms after the picture no layer helps
cost: low

## No two alike
also: sound variation, random pitch, round robin, repetition, machine gun effect
wrong: the same step again and again; sounds like a machine; annoying after a minute
do: Several recordings, never the same twice in a row, small changes in height and loudness
unreal: Random choice without repeating in `UMetaSoundSource`
start: 5 to 8 versions, height plus and minus 4%, loudness plus and minus 2 dB
proof: Twenty steps with your eyes closed: somebody walks
not: Large changes of height. Then it sounds like a cartoon
cost: free

## Room sound
also: reverb, echo, reverb zone, acoustics, convolution
wrong: cellar sounds like the street; voice sticks to the ear; sounds don't belong to the place
do: Each room answers in its own way: small, hard, damped, endless. Change over at the door
unreal: `AAudioVolume` with `UReverbEffect`, or real recorded rooms: `USubmixEffectConvolutionReverbPreset`
start: living room 0.4 seconds, staircase 1.5 to 2.5, street short echoes from the walls
proof: Clap in each room, eyes closed: which one is it?
not: More of it for drama. The words suffer
cost: low

## Sound behind walls
also: occlusion, obstruction, muffled, low pass filter
wrong: hear enemies through walls as if beside me; no idea where; door closed and nothing changes
do: What stands between takes the high tones first, then loudness. Doors and corners let more through
unreal: `bEnableOcclusion`, `OcclusionLowPassFilterFrequency` in `USoundAttenuation`
start: wall: 600 to 1,000 Hz and minus 6 to 10 dB, change in 0.2 to 0.4 seconds
proof: Radio in the next room: open the door, close the door
not: Warnings the player needs. They stay clear
cost: low

## Bed of the place
also: ambience, room tone, background sound, soundscape
wrong: silence between the actions; world is dead with eyes closed; loop can be heard
do: Quiet base sound that never stops, plus single events from different directions. Inside is different from outside
unreal: `USoundscapeSubsystem`, or two long loops of uneven length plus chance events
start: base 1 to 3 minutes long, events every 5 to 25 seconds
proof: Minute with eyes closed: you name place and time of day
not: Beneath a moment of silence that is meant
cost: free

## Distance
also: attenuation, falloff, 3D sound, spatialization, HRTF
wrong: everything equally loud; can't hear where someone is; far things sound near
do: Farther means quieter, duller and with more room. Near things get low tones
unreal: `USoundAttenuation`: `bSpatialize`, `bAttenuateWithLPF`, `bEnableReverbSend`, for headphones `SPATIALIZATION_HRTF`
start: steps heard up to 15 m, voices 25, shots 200 and more
proof: Eyes closed: point at the enemy
not: Music and menu
cost: low

## Space in the mix
also: ducking, sidechain, mix, priority, sound classes
wrong: everything loud at once; voices drown; no moment stands out; mush
do: Decide what counts now and make room for it: music lower under words, everything lower before the great blow
unreal: `USoundMix`, `USoundSubmix` with `USubmixEffectDynamicsProcessorPreset`, `USoundConcurrency`
start: music minus 6 to 9 dB under speech, 0.1 seconds down, 0.6 seconds up
proof: Every word is understood during a fight, from small speakers too
not: The sounds themselves are bad
cost: free

## Movement you can hear
also: foley, clothing sound, footsteps, breath
wrong: people move without a sound; steps like clicks; no nearness
do: Cloth, shoe, ground, breath, things in the pocket. Heel and toe, by ground and by speed
unreal: Marks in the clip start them (`UAnimNotifyState`), `UPhysicalMaterial` chooses the ground
start: cloth 15 to 20 dB below the steps
proof: Eyes closed: walking, running, limping, barefoot can be told apart
not: Everybody equally loud. The player's own quieter
cost: free

## Silence
also: dynamic range, contrast, quiet before the hit, negative space sound
wrong: loud all the time; shock doesn't shock; tiring
do: Take sound away shortly before the important moment. Quiet makes loud
unreal: `USoundMix` that lowers all but one group
start: 0.3 to 1.5 seconds, one small sound remains
proof: Somebody watching holds their breath
not: More than two or three times in a chapter
cost: free

## Believable voice
also: voice acting, dialogue, synthetic voice, speech, grunts
wrong: voices sound like a computer; read aloud; same feeling everywhere; mouth and room don't fit
do: Real people if at all possible. Say what the person wants in this sentence, not how it should sound. Breath, pauses, unfinished words. Then the sound of the room on it
unreal: Voice on its own `USoundSubmix`
start: three takes per line, choose by ear
proof: Only the voice, no picture: age, mood and distance are right
not: Bad text. Read it aloud first
cost: low

## Music that follows
also: adaptive music, layers, stems, vertical mixing, stinger
wrong: music plays on although the fight is over; music starts like a switch; same loop for an hour
do: Same piece in layers: bed, pulse, full. Change on the beat, and let the end ring out. Often no music
unreal: `UMetaSoundSource`, or the Quartz clock: `UQuartzSubsystem`
start: in within one bar, out within two to four, silence after a fight at least 20 s
proof: Eyes closed: you know when danger comes and when it's gone, and you never hear a cut
not: Music from a radio in the place. It doesn't know about the fight
cost: low

## Echo of the place
also: outdoor echo, slap back, gunshot outdoors sounds dry
wrong: shots outside sound like in a cupboard; canyon sounds like a field; no tail after a loud noise
do: One dulled copy after the time sound needs to the wall and back, several in a street, none on open land. Loud things get their own recorded tail
unreal: `USubmixEffectReverbPreset` for each kind of place, tail as an own layer picked by place
start: 0.6 s for each 100 m to the wall, 12 to 20 dB quieter, high tones gone
proof: Clap at a wall 50 m away: it comes back after a third of a second
not: Quiet sounds: nobody hears their echo
cost: free
