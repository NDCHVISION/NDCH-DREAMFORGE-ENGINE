# RESONANCE: Hold Your Note (Blender film, 9:16, 30 s)

![Contact sheet](sheet.jpg)

The Y in the NDCH mark is already a tuning fork. The fork is struck, gold sand forms vibration patterns, then the fork goes molten, opens into the Y, and the arch closes over it. The last frame dissolves into the first.

Made 2026-12-22, free and code only: Blender (Cycles) on two CPU cores, no GPU, no generation credits. Posts as **STRUCK** (`posts/artifacts/014_STRUCK.json`). Status: approved for scheduling by the owner 2026-12-22, **not scheduled or posted yet**. Gemini PASS 9.3 in round 3 (`reviews/STRUCK/rounds.md`). Release gate: hook-text, caption-copy, hold, stall and loop pass; **voice-gap waived**: the film has no voice, and the 8.73 s without a line (15.87 to 24.60 s) is the fork becoming the mark, carried by drums. The owner was told of the gap and went ahead; Gemini says the stretch holds. The MP4 is 102 MB, so it is not in this folder; it belongs on a release if the owner wants it stored here.

## Files

| File | What it does |
| --- | --- |
| `timeline.py` | The one clock: strikes, shots, camera moves, ripples, the fork-to-emblem morph. Picture and sound both read it. |
| `scene.py` | The Blender scene, built in code: fork, emblem, velvet and marble sea, polished plate, five sound arches, lights. |
| `bake.py` | Marble, velvet and stone textures. |
| `fx.c` | 300,000 grains of sand, fog, light shaft, in-between frames, final grade. |
| `comp.py` | Finishes each frame and sets the captions (Cormorant Garamond Bold, cream with one gold word). |
| `cover.py` | The cover, made from the emblem frame. |
| `audio.py` | The score, built on `assets/sound/tuning_fork_A440_cc0.ogg`. |
| `build.sh` | Runs all of it. |

## Run

Needs Python 3.13, Node, gcc and ffmpeg.

```sh
pip install -r art/resonance-blender/requirements.txt
bash art/resonance-blender/build.sh          # about 2.5 h on 2 CPU cores; resumes if stopped
FULL=1 bash art/resonance-blender/build.sh   # every frame rendered, about 1 h longer
```

Output lands in `renders/resonance-blender/` (git-ignored). To open the scene in Blender, save any frame as a `.blend`:

```sh
cd renders/resonance-blender && python3 ../../art/resonance-blender/scene.py blend 760 resonance.blend
```

## Reuse it for a FREQ episode

1. **Timing.** Move the strikes in `STR` and the shots in `SHOTS` (`timeline.py`) onto the song map's downbeats. The ripples, arches, sand, shake and flashes follow. The caption and score cue frames in `comp.py` and `audio.py` are typed in and need moving too.
2. **Length.** `N` in `timeline.py`, `T` in `audio.py`, and the 450, 866 and 900 frame marks in `comp.py` and `build.sh` assume 30 s.
3. **Patterns.** Each strike's sand pattern is one line in `MODES` (`comp.py`). The number multiplying `Th` is the petal count.
4. **Words.** `CAPS` in `comp.py`.
5. **Music.** For a song, skip `audio.py` and lay in the episode's binaural master.
6. **Stills first.** Render six to twelve frames into `ren/`, then `comp.py still "[...]"`. Even-numbered frames work alone; an odd one needs itself or both neighbours.

## Lessons

- **Dim the last image before a loop dissolve,** and give the opening shot at least a second of lead-in to dissolve into. The first line lands on the loop point, never during the dissolve.
- **Things that grow must grow from something.** The arch looked broken until it came out of the Y.
- **Break the end hold.** The gate caught the emblem held 4.87 s. A close-up at 25.67 to 27.40 s fixed it, with the camera driving in before the cut and easing out after it.
- **Turn off emission sampling on glowing meshes** (`emission_sampling='NONE'`). Cycles was treating every glowing triangle as a lamp, which made frames far slower.
- **Bake the noise.** Textures read from an image cost much less than noise worked out per sample.
- **Three samples at full 1080x1920, denoised, looked sharper than five at 720p.**
- **Check brightness frame by frame.** It caught a wave swallowing the camera at 17 s, which a contact sheet missed. The camera now rides over it.
- **Never fill a frame across a cut.** The last or first frame of a shot must be a real render (285, 509).
- **Exposure is part of the sand.** 300,000 additive grains hide the subject unless the gain drops once they lift.
