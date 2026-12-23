# 036 SOUNDING, full cut (30.4 s)

Built Dec 22 to 23, 2026 on free routes, 0 credits. The owner asked for the fixes, "consider use of Blender", and left the picks to the agent.

File: `036_SOUNDING_ndch_reel.mp4`, SHA-256 `392aad45da3c72ceb98a06d44093defecca39fc5418480d419b13efd330f2c61` (over 50 MB, not committed).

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
| Edit | `film.py` | Every ring starts on a footfall read from the frames, or on a click. `python3 film.py snap out.jpg 1.0 2.5` for stills |
| Voice | `voice.py` | Chatterbox takes from release `free-ndch-042-sounding-voice`, same narrator as 037 |
| Score and sound | `score.py` | Handpan, drone, bowed bass, steps, water, clicks and a cave reverb in code, C sharp minor, one note on each footfall |
| Captions, master | `caps.py`, `fin.sh` | Captions on the spoken words; -14 LUFS |

Paths point at the machine it ran on.

**Song:** the six Suno takes were not used. Suno's download allowance was at 0 until Dec 26, and the code score lands on the footfalls.

## Fixes from Gemini's round 3 notes

Opens on the overhead ring; ends on steady eyes; passage used once; overhead and exit trimmed; rings run along floor and walls; short-boot close-ups gone.

## Checks

Release gate: pass. Loop check: pass (picture 0.76). Dark check: pass. -13.9 LUFS, true peak -2.2 dBTP, 14.1 Mbps.
The gate first failed on hook text, voice gap, hold and stall, and the cut was fixed, not waived.
Gemini review of this cut: not done yet; the app returned errors on Dec 23.

## Lessons

- A relight beats a drawn ring: brighten the rock the wave has reached, and never draw a line on top.
- Take her out of the depth map before lighting the rock, or a halo follows her.
- Keep captions off the mouth: in a close-up, frame the lips above the caption line.
