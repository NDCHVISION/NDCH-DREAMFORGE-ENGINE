# FREQ 005 "I Prioritize Myself": Machu Picchu (THE CIRCUIT, code only)

One page, `machu.html`, draws the whole song: one man, one night-to-night day at Machu Picchu. Plan and shot list: `freq/tracks/005_I_PRIORITIZE_MYSELF/TREATMENT.md`.

**Status (Dec 9):** written and syntax-checked, not yet run. The song file and lyrics have not arrived, so the page runs on the treatment's estimated timing (119 BPM) and a synthetic beat grid. Never render plates on the estimates.

## His day (song time, estimated)

| Time | Where | What |
| --- | --- | --- |
| 178 to 193, 0 to 36 | Urubamba footbridge and the stone stair | Night. He crosses the river and climbs through the cloud; palm on the tall wall at about 0:29. The end of the song is the start: the last frame loops into the first. |
| 36 to 52 | Inti Punku | Blue hour. He walks through the Sun Gate and stops to look down at the citadel. |
| 52 to 64 | Trail down from the gate | Hook 1: the sun comes up behind him through the gate; a gold ring runs out across the sea of cloud. |
| 64 to 76 | Agricultural terraces | Sprints along the treads. |
| 76 to 92 | The doorway axis | Walks through eight trapezoid doors, one per bar. |
| 92 to 104 | Intihuatana | Climbs the mound and stands at the stone. |
| 104 to 132 | Huayna Picchu | Climbs from the saddle, then out of the cloud band on the drop; a gold ring at his feet on every beat. |
| 132 to 148 | Summit | Alone above the cloud, then starts down. |
| 148 to 164 | Montage | Four cuts, two bars each: stair, tread, doorways, terrace stair. |
| 164 to 178 | Lowest terraces | Dusk, past the llamas. |

No dancing and no soft poses: every move is a walk, climb, jog, sprint or a halt. The stand-in rig is the three.js Xbot (skinned brown) until the hero's own rig is converted as `hero005.glb` (kept out of git, like all Mixamo files).

## Files

- **`machu.html`:** the world, his day, 21 shots, post (ink prepass and line pass, outline, bloom, grade with tailored transitions, FXAA), `window.renderAt(t)`, `META` and `window.QC`.
- **`fx.js`:** the beat layer. It reads `env_song.json` when it exists; until then it builds an even grid at the estimated tempo and flags itself `synthetic`.
- **`song005.example.json`:** the shape of `song005.json`. After songprep, copy it to `song005.json` with the real `bpm`, `bar0`, `dur`, `down` (downbeats) and section `anchors`. Anchors snap to the nearest downbeat.

## Run (once three.js r170 is installed here)

1. Run `npm install three@0.170.0` in this folder, and copy `Xbot.glb` from the three.js r170 examples (see `../setup.sh`).
2. Serve this folder on port 8765.
3. Run `node ../qc_circuit.mjs` against `machu.html` before any render.
4. Make look-test stills in both shapes (1920×1080 and 1080×1920) with `renderAt(0, 's01_stair_night')` and so on; `META.STILLS` lists them.
5. When the song is in, make the 360×640 8 fps preview before the full render.
