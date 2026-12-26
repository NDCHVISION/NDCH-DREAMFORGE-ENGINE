# FREQ 006 · Panathenaic Stadium in Blender

Status (Dec 23, 2026): stadium look approved by the owner Dec 22. All 49 shots animated. Rough full-song cut v1 made (270x480, 8 fps), waiting on owner review before any full render (P2).

- `tex.py` makes the marble, track, sand and paving textures and four painted skies into `tex/`.
- `world.py` builds the stadium at real size (33.35 x 204.07 m, two tiers of 23 rows), hills, pines, Athens, the Acropolis and Lycabettus, with four lights: dawn, noon, gold, night.
- `stills.py <wide|laps|gate|finish|city> 1080x1920 24` renders one still into `out/`. Set `GLB` to the folder with the runner clips (private, never commit them).
- `grade.py in.png out.png [day|night]` finishes it.

Needs Python 3.13 with `bpy` 5.3.1, numpy and opencv. Shape and layout were checked against photographs on Wikimedia Commons (Category: Panathenaic Stadium); no photo is used in the render.

- `scenes.py` and `stills2.py <room|street|over>`: his bedroom, the Athens street under the Acropolis, and the overhead night view.
- `kaleido.py` folds the overhead view into the gold drop. It runs on finished frames, so that section costs very few Blender frames.

Render time, measured on 2 CPU cores at 1080x1920, 6 samples: first build 58 s a frame, now 44 to 55 s. Trees as one merged mesh helped; light sampling is the rest. Plan for reused plates, not fewer samples. Time it on the owner's PC before the full render.

## The film

- `film.py <room|street|dawn|noon|gold|night|tunnel> <WxH> <spp> <fps> <outdir> [shots] [mid]`: every shot as a function of song time. Feet move at each clip's measured ground speed; the sprint lands a foot on every eighth note at 120 BPM.
- `edit.py <frames> <fps> <WxH> <out.mp4> <font>`: grade, beat pulse, light leaks, the kaleidoscope drop, captions. Set `SONG`.
- `qc_climb.py`: checks both feet on the marble steps, every frame (Dec 23: 384 samples, 0 inside the marble).
- `RUN_TIMING.bat` with `time_test.py`: times the real scenes on the owner's PC.

Changed from the treatment: the stairwell became two street shots and the sled push became noon sprints and a boxing guard, because no clip exists for either and a faked one would slide or cut through the set.

Still open: captions checked by ear, 16:9 framing, final render, QC gate, Gemini review.

## Owner notes on rough v1 (Dec 23)

- Kaleidoscope: liked. Keep.
- Stair sprint read as unrealistic. Fixed: half the speed, one 19 cm half step per eighth note, a foot on every step (`qc_climb.py`: 384 samples, 0 inside the marble, joint step 0.28 m a frame, was 0.41).
- Asked for more quality. Added: the runner's own skin and fabric textures under the silhouette, knit and pore detail, and real motion blur (`BLUR=1`).

## Final render (Dec 23)

Timed on the owner's PC with blur and fabric, 6 samples: 9 to 15 s a frame (`time_result.txt`). `START_RENDER.bat` runs `render_final.py` for 96 jobs (48 shots, vertical then wide) at 10 samples, about 36 hours. It resumes, keeps the PC awake, pauses under 1 GB free, and packs each finished shot to an MP4 in `shots/` before deleting that shot's frames. The kaleidoscope (1:54 to 2:10) is made in the edit.

Dec 25: the PC slept twice (2:08 to 10 AM both nights) and the render hung after waking. `render_final.py` now quits a job with no new frame for 10 minutes and `RESTART_RENDER.bat` comes back to it. Widescreen lowered from 10 to 6 samples to protect the Dec 28 release.
