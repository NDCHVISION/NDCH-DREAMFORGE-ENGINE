# 036 SOUNDING, full cut (31.4 s, cut 6)

Built Dec 22 to 23, 2026 on free routes, 0 credits. The owner asked for the fixes, "consider use of Blender", and left the picks to the agent.

File: `036_SOUNDING_ndch_reel.mp4`, SHA-256 `382100f38ced82b86469ae81e3ad2400d3d306aee0248d87bab954d0dd87611f` (over 50 MB, not committed).

## Script

Clarity doesn't come first. Movement does. / You've been standing in the dark, waiting for a light to come on. It doesn't come that way. / Some people cross caves
with no light at all. They make a sound, and the walls answer. / Every step is a question. The map draws itself behind the one who moves. / So make a sound.
Take the next step. You'll learn what everyone in the dark learns...

## How it was made

| Step | Script | What it does |
| --- | --- | --- |
| Depth | `depth.py` | Depth Anything V2 on each clip: the rock as 3D points |
| Cut-out | `cutout.py` | ISNet matte of her, so light passes behind her and catches her edges |
| Cave | `cave/cave.py` | Blender (`pip install bpy`, Cycles on CPU, about 48 s a frame at 720x1280): one 80 m cavern, a camera at walking pace, a position pass |
| Ring on the cave | `cave/comp.py` | Lights only the rock the wavefront has reached; rock grain fixed to the 3D surface; her cut-out walks in it |
| Skin | `skin.py` | Pores, creases and tone built once in face space and carried by the face's motion; cuts the waxy shine of the 480p source |
| Edit | `film.py` | Every ring starts on a footfall read from the frames, or on a click. `python3 film.py snap out.jpg 1.0 2.5` for stills |
| Voice | `voice.py` | Chatterbox takes from release `free-ndch-042-sounding-voice`, same narrator as 037 |
| Score and sound | `score.py` | Handpan, drone, bowed bass, steps, water, boot strikes and a cave reverb in code, C sharp minor, one note on each footfall |
| Captions, master | `caps.py`, `fin.sh` | Captions on the spoken words; -14 LUFS |

Paths point at the machine it ran on.

**Song:** the six Suno takes were not used. Suno's download allowance was at 0 until Dec 26, and the code score lands on the footfalls.

## Fixes from Gemini's round 3 notes

Opens on the overhead ring; ends on her walking into the light; passage used once; overhead and exit trimmed; rings run along floor and walls; short-boot close-ups gone.

## Checks

Release gate: pass. Loop check: pass (picture 0.84). Dark check: pass. -13.9 LUFS, true peak -3.0 dBTP, 14.3 Mbps.
The gate first failed on hook text, voice gap, hold and stall, and the cut was fixed, not waived.
Gemini review: see the end of this file.

## Lessons

- A relight beats a drawn ring: brighten the rock the wave has reached, and never draw a line on top.
- Take her out of the depth map before lighting the rock, or a halo follows her.
- Keep captions off the mouth: in a close-up, frame the lips above the caption line.
- Never let AI lips move under a narrator: the owner saw it at once. Pick frames where the lips are still, frame above the mouth, or show the
  sound another way (here, her boots).
- A 480p face blown up to 1080p looks like plastic. Add skin detail that tracks with the face, lower the shine and the orange, and hold fewer faces.

## Cut 3 (owner's notes on cut 2, Dec 23)

"her mouth movements threw me off a lil, and her skins plasticy". The two tongue-click shots are now boot strikes, three face shots remain, all with
still lips, and skin detail is added.

## Gemini reviews (Gemini app, Neon, Dec 23)

| Round | Cut | Hook | Picture | Pace | Story | Sound | Ending | Overall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 3 | 7.5 | 7.0 | 7.0 | 8.0 | 7.5 | 6.0 | 7.2 |
| 2 | 4 | 7.5 | 7.5 | 7.0 | 7.5 | 7.0 | 6.0 | 7.2 |
| 3 | 5 | 7.5 | 7.0 | 6.5 | 8.0 | 8.5 | 7.0 | 7.4 |

Three rounds is the cap, so cut 6 was not sent; it answers round 3. All rounds: her face reads as real, not plastic, but still.

| Finding | Decision |
| --- | --- |
| Last caption and title on screen together | Fixed in cut 4: the caption ends before the title |
| Footprint circles look like flat graphics | Fixed in cut 4: glowing bootprints lit into the stone, new camera from the prints up to her |
| Slow beat between the two hook lines | Fixed in cut 4: "Movement" comes 0.35 s sooner, on a footfall |
| Strikes swallowed by the low boom | Fixed in cut 4: a sharp slap with a slapback, about 11 dB over the bed |
| Eye close-up frozen, 6 to 9 s | Cut 4 plays the real source motion, with a blink; cut 5 ends it at 7.9 s and goes to a wide of the light dying |
| Same face at the end, no change | Cut 5: the step lights the whole cavern, then she walks into the glow; no face at the end |
| Open on a dynamic footstep, not the overhead | Cut 6: a boot strikes water in the first frame, then the overhead |
| Eye close-up at 6 s slightly plastic | Cut 6: half as long, one side in shadow |
| The same cave wide comes back too often | Cut 6: two new Blender cameras, low to the floor and rising (`cave.py ... low` / `crane`) |
| Nothing happens on "draws" | Cut 6: the bootprints flare on the word |
| The title needs a longer tail | Cut 6: 2.1 s of title |
