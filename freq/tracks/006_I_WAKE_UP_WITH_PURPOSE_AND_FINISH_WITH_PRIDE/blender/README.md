# FREQ 006 · Panathenaic Stadium in Blender

Status (Dec 23, 2026): stadium look approved by the owner Dec 22. Bedroom, street and kaleidoscope drop built as stills. Not animated yet.

- `tex.py` makes the marble, track, sand and paving textures and four painted skies into `tex/`.
- `world.py` builds the stadium at real size (33.35 x 204.07 m, two tiers of 23 rows), hills, pines, Athens, the Acropolis and Lycabettus, with four lights: dawn, noon, gold, night.
- `stills.py <wide|laps|gate|finish|city> 1080x1920 24` renders one still into `out/`. Set `GLB` to the folder with the runner clips (private, never commit them).
- `grade.py in.png out.png [day|night]` finishes it.

Needs Python 3.13 with `bpy` 5.3.1, numpy and opencv. Shape and layout were checked against photographs on Wikimedia Commons (Category: Panathenaic Stadium); no photo is used in the render.

- `scenes.py` and `stills2.py <room|street|over>`: his bedroom, the Athens street under the Acropolis, and the overhead night view.
- `kaleido.py` folds the overhead view into the gold drop. It runs on finished frames, so that section costs very few Blender frames.

Render time, measured on 2 CPU cores at 1080x1920, 6 samples: first build 58 s a frame, now 44 to 55 s. Trees as one merged mesh helped; light sampling is the rest. Plan for reused plates, not fewer samples. Time it on the owner's PC before the full render.
