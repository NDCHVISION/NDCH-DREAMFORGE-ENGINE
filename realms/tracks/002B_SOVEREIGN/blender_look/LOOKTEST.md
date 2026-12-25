# REALMS 002B · SOVEREIGN: Blender look test (2026-12-24)

![Look sheet](REALMS_002B_SOVEREIGN_blender_look_sheet.jpg)

The owner asked for Blender, probably photoreal, plus a range of looks to see what hits (2026-12-24). This is one storm
moment from the shot plan (`../mv/SHOTS.md`, shot 24 `gallery_brace`, chorus 2 at 4:20.3), built once in code and rendered
in four looks:

1. **Photoreal:** Cycles, physically lit wet iron and granite, rain, soft beam shafts, lightning on the downbeat.
2. **Painted (pick):** the photoreal frame through Blender's Kuwahara oil-paint filter with a bolder violet and gold grade.
3. **Anime cel:** toon shading, Freestyle ink lines, flat painted sky.
4. **Dream:** a swirling violet and magenta sky, gold motes rising through the beams, glow, starburst glare and colour
   fringing.

The motion test is 4 s (4:20.3 to 4:24.3, the downbeat strike, a beam sweeping over him, a slow push), rendered at
540x960, upscaled to 1080x1920 and played under the song. Photoreal, painted and dream sit side by side in
`REALMS_002B_SOVEREIGN_blender_look_test_motion_side_by_side.mp4` (in the REALMS channel's project files, not in git).

## Pick: painted

- It keeps the physically lit Blender storm the owner has been going with, and it moves the frame toward "a dream, not
  footage" in the REALMS violet and gold.
- It costs the same as photoreal (the filter adds about 1 s a frame).
- It hides what the CPU build can't clean up: grain, since this Blender build has no denoiser, and the rough edges of the
  stand-in keeper.
- The dream look's sky and rising gold motes are worth keeping as an accent for the surge on the final chorus (6:37.6),
  when the storm breaks.
- Anime cel is the weakest here: flat, and it doesn't beat the CIRCUIT engine's cel look.

## What this test does not settle

- **The keeper is a stand-in.** It's the three.js Xbot (MIT) in a coat and peaked cap built in code, with no hood. The
  production keeper is Alex (Mixamo, black jacket, peaked cap, owner's pick 2026-12-07). His files are kept out of git and
  need a Mixamo export (see `../DUET_ORDERS.md`). Photoreal and painted both need him; the mannequin won't pass.
- **One moment, not the world.** The full cut has 38 shots: woods, the cliff path, the stair, the ship and the storm arc.
  This test has the tower top, the lantern, the sea, rain and lightning.
- **Gemini has not reviewed it.** The prompt is in `GEMINI_PROMPT.md`, aiming for a 9 before the full build.

## Render cost

Measured on the REALMS cloud computer (4 CPU cores, Blender 4.0 from Ubuntu, Cycles on CPU, no denoiser), one 1080x1920
frame of this test scene:

| Look | Seconds a frame |
| --- | --- |
| photoreal (48 samples) | 99 |
| painted | 100 |
| anime cel (48 samples, ink lines) | 83 |
| dream (32 samples) | 79 |

**Frames the full song needs:**
- The 16:9 picture: 424.8 s × 24 = 10,194 frames.
- The 9:16 picture for the `_cut3m` window (4:20.3 to 7:03.4), which also covers `_short` and `_hook`: 3,914 frames.
- Total: about **14,100 frames**.

The whole storm world will be heavier than this one moment: allow about 1.5 times the time.

| Where | Photoreal or painted | Anime cel | Dream |
| --- | --- | --- | --- |
| One cloud computer (CPU) | about 24 days | about 20 days | about 19 days |
| Owner's PC, NVIDIA RTX GPU (OptiX, with the denoiser) | about 20 to 60 h (estimate) | 4 to 12 h in Eevee (estimate) | about 15 to 45 h (estimate) |

The PC figures assume the usual 10 to 20 times speed-up of a recent RTX card over these 4 cores. A 10-frame benchmark
on the PC would settle them:

```
blender -b -noaudio --python storm.py -- photo bench.png 2 100 32
```

Run it after selecting the GPU in Blender's Preferences > System, and time it.

## Dates

- 002B is set for Wed Jan 13, 7:00 AM CT at the earliest (`posts/realms/002B_SOVEREIGN.json`).
- The Dec 7 CIRCUIT render in `../mv/RENDER.md` was made, but its files were never attached anywhere: there is no
  `realms-002B` release, and the files are not in the channel's project files. So the picture still has to be made, as
  `realms/README.md` says.

Jan 13 holds only if all of these happen:
1. The owner picks the look.
2. Alex's files are exported by about Jan 1.
3. The 38-shot world is built in Blender by about Jan 5.
4. The render runs on the owner's GPU PC, or on several cloud sessions at once, by about Jan 9.
5. Captions, mark, covers and `realms:qc` are done by Jan 11.

On one cloud computer it can't make Jan 13.

## For 004 Genesis

If painted wins, it becomes the REALMS house look. 004's v3 engine renders would then be rebuilt the same way: its own
world built in Blender, the same grade, and the same PC render path. That is about another 10,000 to 14,000 frames after
002B. 002 (Dec 30) stays as scheduled.

## Files

| File | What it does |
| --- | --- |
| `storm.py` | The scene, built in code, and every look. `blender -b -noaudio --python storm.py -- LOOK OUT.png FRAME RES_PCT SAMPLES` |
| `post.py` | The painted pass (Kuwahara and grade), on one image or a folder of frames |
| `hero.sh` | The hero frame (frame 2) in each look, with the camera used for the sheet |
| `motion.sh` | The 4 s motion test, frame by frame (resumes if stopped) |
| `GEMINI_PROMPT.md` | The review prompt for Gemini |

`storm.py` imports `assets/Xbot.glb` (three.js r170 examples, MIT). Fetch it with:

```
curl -sfL -o assets/Xbot.glb https://raw.githubusercontent.com/mrdoob/three.js/r170/examples/models/gltf/Xbot.glb
```

The photoreal and dream frames get a light `ffmpeg -vf nlmeans` clean-up before the painted pass and the sheet. Free
tools only: Blender, ffmpeg and Python, with no generation credits.

## References

- Jean Guichard's 1989 photograph of La Jument in a storm (the keeper at the door as the wave hits) sets the mood:
  [Wikipedia](https://en.wikipedia.org/wiki/La_Jument), and [Snopes](https://www.snopes.com/fact-check/la-jument-lighthouse-photo/) on its history.
- Blender Studio's "Wing It!" NPR shading notes, for the painted pass (Blender 4.0's Kuwahara filter):
  [studio.blender.org](https://studio.blender.org/blog/shading-and-rendering-of-wing-it).
- Fastnet Rock lighthouse (the post kit's location) for the granite tower and the lantern's proportions. The lens
  structure follows the 002 lens research (first-order Fresnel, four bull's-eye panels, one beam a bar).
- `art/resonance-blender/README.md` lessons, used here: emission sampling off on glowing meshes, checking brightness
  frame by frame, and not filling frames across cuts.
