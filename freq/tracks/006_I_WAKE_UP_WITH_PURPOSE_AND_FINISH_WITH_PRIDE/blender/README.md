# FREQ 006 · Panathenaic Stadium in Blender

Status (Dec 22, 2026): stadium built, first stills made, waiting on owner review. Not animated yet.

- `tex.py` makes the marble, track, sand and paving textures and four painted skies into `tex/`.
- `world.py` builds the stadium at real size (33.35 x 204.07 m, two tiers of 23 rows), hills, pines, Athens, the Acropolis and Lycabettus, with four lights: dawn, noon, gold, night.
- `stills.py <wide|laps|gate|finish|city> 1080x1920 24` renders one still into `out/`. Set `GLB` to the folder with the runner clips (private, never commit them).
- `grade.py in.png out.png [day|night]` finishes it.

Needs Python 3.13 with `bpy` 5.3.1, numpy and opencv. Shape and layout were checked against photographs on Wikimedia Commons (Category: Panathenaic Stadium); no photo is used in the render.

To fix before the full render: pines look faceted up close, distant buildings too white.
