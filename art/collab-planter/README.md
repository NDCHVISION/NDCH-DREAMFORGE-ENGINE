# THE MAN WHO STOLE HIMSELF (NDCH x @truecrimesbyamma, draft)

An 84 second vertical film about Robert Smalls and the *Planter*, Charleston, May 13, 1862. Every picture is an original Blender scene; textures are Poly Haven CC0, fonts are OFL, the voice and score are free and code made. Facts: `SOURCES.md`. Copy: `posts/artifacts/036_THE_MAN_WHO_STOLE_HIMSELF.json`.

Not approved, not scheduled. Gemini 7.8 on its fourth round, a tie side by side with the round 3 cut (`reviews/THE_MAN_WHO_STOLE_HIMSELF`). The finished file is not in this public repo until the owner approves it. Her handle stays on it only if she agrees.

Rebuild:
1. `python fetch.py`, then push `farm.json` to a `claude/collab-planter*` branch: the farm renders the shots.
2. `./pull.sh <run id> '<shot regex>'` collects finished parts into `parts/`.
3. `python score.py` makes `mix.wav` (with voice) and `novoice.wav` (for her to narrate).
4. `python edit.py film out.mp4 mix.wav`, `python edit.py srt collab` for the gate's captions and word timings.
5. `python cover.py` makes both covers (`_solo` has no credit line).

`PARTS=proxy python edit.py ...` cuts with rough stand-ins. Run the release gate on that before the farm finishes: it caught long holds, quiet seconds and two late captions here.
